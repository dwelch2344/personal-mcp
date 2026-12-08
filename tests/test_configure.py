import pathlib
import tempfile
import unittest
from mcp import types
from configure import render
from gateway import allowed, namespaced


class ConfigTests(unittest.TestCase):
    def test_multiple_accounts_and_isolation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            accounts = {}
            for alias in ("work", "personal"):
                (root / (".env." + alias)).touch()
                accounts[alias] = {"provider":"mastodon", "enabled":True,
                                   "env_file":".env." + alias, "tools":["mastodon_home"]}
            accounts["disabled"] = {"enabled":False}
            compose, config = render({"accounts": accounts}, root)
            self.assertEqual(set(config), {"work", "personal"})
            self.assertEqual(compose["services"]["account_work"]["networks"], ["net_work"])
            self.assertEqual(compose["services"]["account_personal"]["networks"], ["net_personal"])
            self.assertNotIn("env_file", compose["services"]["gateway"])
            for service in compose["services"].values():
                self.assertTrue(service["read_only"])
                self.assertNotIn("ports", service)
                self.assertEqual(service["cap_drop"], ["ALL"])

    def test_fail_closed(self):
        with self.assertRaises(ValueError):
            render({"accounts":{"bad__alias":{"enabled":True}}})
        with self.assertRaises(ValueError):
            render({"accounts":{"test":{"enabled":True,"provider":"mastodon","tools":["delete"]}}})

    def test_read_only_and_namespaces(self):
        read = types.Tool(name="read", inputSchema={"type":"object"},
                          annotations=types.ToolAnnotations(readOnlyHint=True))
        write = types.Tool(name="write", inputSchema={"type":"object"},
                           annotations=types.ToolAnnotations(readOnlyHint=False))
        self.assertTrue(allowed(read, ["read"]))
        self.assertFalse(allowed(read, []))
        self.assertFalse(allowed(write, ["write"]))
        self.assertEqual(namespaced("first", read).name, "first__read")
        self.assertEqual(namespaced("second", read).name, "second__read")


if __name__ == "__main__":
    unittest.main()
