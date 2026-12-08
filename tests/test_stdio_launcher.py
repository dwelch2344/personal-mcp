import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


class LauncherTests(unittest.TestCase):
    def test_startup_keeps_build_output_out_of_protocol_stream(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "scripts").mkdir()
            launcher = root / "scripts/mcp-stdio.sh"
            shutil.copy2(Path(__file__).resolve().parents[1] / "scripts/mcp-stdio.sh", launcher)
            binaries = root / "bin"
            binaries.mkdir()
            commands = {
                "python3": '#!/bin/sh\n[ "$1" != "configure.py" ] || echo "Configured test account"\nexit 0\n',
                "docker": '''#!/bin/sh
case " $* " in
  *" run "*)
    case " $* " in
      *" --quiet-build "*) printf '%s\\n' '{"jsonrpc":"2.0","id":1,"result":{}}' ;;
      *) echo 'Docker build progress' ;;
    esac ;;
  *) echo 'Docker startup progress' ;;
esac
''',
            }
            for name, contents in commands.items():
                command = binaries / name
                command.write_text(contents)
                command.chmod(0o700)
            result = subprocess.run(
                [str(launcher)],
                env={**os.environ, "PATH": str(binaries) + os.pathsep + os.environ["PATH"]},
                capture_output=True, text=True, check=True,
            )
            self.assertEqual(result.stdout, '{"jsonrpc":"2.0","id":1,"result":{}}\n')
            self.assertIn("Configured test account", result.stderr)
            self.assertIn("Docker startup progress", result.stderr)


if __name__ == "__main__":
    unittest.main()
