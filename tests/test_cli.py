import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from env_sentinel.cli import inspect

class EnvSentinelTest(unittest.TestCase):
    def test_detects_missing_extra_and_risky(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: shutil.rmtree(tmp))
        (tmp / ".env.example").write_text("APP_PORT=\nAPI_TOKEN=\n", encoding="utf-8")
        (tmp / ".env").write_text("APP_PORT=8080\nDEBUG=true\nAPI_TOKEN=live-token\n", encoding="utf-8")
        report = inspect(tmp / ".env.example", tmp / ".env")
        self.assertEqual(report["extra"], ["DEBUG"])
        self.assertEqual(report["missing"], [])
        self.assertEqual(report["risky"], ["API_TOKEN"])

if __name__ == "__main__":
    unittest.main()
