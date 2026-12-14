import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOW = '2026-01-01T12:05:00Z'


class CLITests(unittest.TestCase):
    def invoke(self, raw=None, missing=False):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'snapshot.json'
            if not missing:
                path.write_bytes(raw)
            proc = subprocess.run(
                [sys.executable, '-I', '-B', str(ROOT / 'hzc.py'),
                 '--policy', str(ROOT / 'examples/policy.json'),
                 '--snapshot', str(path), '--now', NOW],
                capture_output=True, text=True, timeout=10,
            )
            self.assertEqual(proc.stderr, '')
            return proc.returncode, json.loads(proc.stdout)

    def assert_hold(self, raw=None, missing=False):
        code, result = self.invoke(raw, missing)
        self.assertEqual(code, 2)
        self.assertEqual(result['state'], 'HOLD')

    def test_valid_cli(self):
        code, result = self.invoke((ROOT / 'examples/snapshot.json').read_bytes())
        self.assertEqual(code, 1)
        self.assertEqual(result['state'], 'DEGRADE')

    def test_malformed_json(self):
        self.assert_hold(b'{')

    def test_duplicate_json(self):
        self.assert_hold(b'{"schema":1,"schema":1,"metrics":{}}')

    def test_oversized_json(self):
        self.assert_hold(b' ' * (1024 * 1024 + 1))

    def test_deep_json(self):
        self.assert_hold(b'[' * 20000 + b'0' + b']' * 20000)

    def test_invalid_utf8(self):
        self.assert_hold(b'\xff')

    def test_missing_file(self):
        self.assert_hold(missing=True)

    def test_nonstandard_number(self):
        raw = (ROOT / 'examples/snapshot.json').read_bytes().rstrip()
        self.assert_hold(raw[:-1] + b',"extra":NaN}')

    def test_oversized_integer(self):
        raw = (ROOT / 'examples/snapshot.json').read_bytes().rstrip()
        self.assert_hold(raw[:-1] + b',"extra":' + b'9' * 31 + b'}')
