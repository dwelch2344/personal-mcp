import os
import unittest
from unittest.mock import patch

import server


class ToolTests(unittest.TestCase):
    def test_limit(self):
        self.assertEqual(server.limit(-1), 1)
        self.assertEqual(server.limit(100), 30)

    @patch("server.call")
    def test_public_feed_encodes_handle(self, call):
        server.bluesky_author_feed("example.bsky.social&limit=99", 100)
        self.assertIn("%26limit%3D99", call.call_args.args[0])
        self.assertTrue(call.call_args.args[0].endswith("limit=30"))

    @patch.dict(os.environ, {"MASTODON_ORIGIN": "http://example.com", "MASTODON_ACCESS_TOKEN": "fake"})
    @patch("server.call")
    def test_reject_insecure_origin(self, call):
        with self.assertRaises(RuntimeError):
            server.mastodon_home()
        call.assert_not_called()

    @patch.dict(os.environ, {"MASTODON_ORIGIN": "https://example.com", "MASTODON_ACCESS_TOKEN": "fake"})
    @patch("server.call")
    def test_notifications(self, call):
        server.mastodon_notifications(100)
        call.assert_called_once_with("https://example.com/api/v1/notifications?limit=30", "fake")


if __name__ == "__main__":
    unittest.main()
