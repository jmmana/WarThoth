"""The shared vectors against the fake server: python -m unittest discover -s tests."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
import urllib.request
from collections import Counter
from decimal import Decimal
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parents[1]))
from warthoth_client import (RequestRefusedError, RequestTimeoutError, ServiceUnavailableError,  # noqa: E402
                             WarThothError, check_health, extract_document, read_decimal)

VECTORS = Path(__file__).parents[2] / "vectors"
CASES = json.loads((VECTORS / "cases.json").read_bytes())
ERROR_TYPES = {"request_refused": RequestRefusedError, "service_unavailable": ServiceUnavailableError,
               "timeout": RequestTimeoutError, "service": WarThothError}


class VectorTest(unittest.TestCase):
    """Every client must pass the same cases."""

    @classmethod
    def setUpClass(cls):
        cls.server = subprocess.Popen([sys.executable, str(VECTORS / "run_fake_server.py")],
                                      stdout=subprocess.PIPE, text=True)
        cls.port = int(cls.server.stdout.readline())

    @classmethod
    def tearDownClass(cls):
        cls.server.terminate()
        cls.server.wait()
        cls.server.stdout.close()

    def call(self, case):
        options = {"token": case["token"], "port": self.port, "timeout": case["timeout_seconds"]}
        if case["operation"] == "health":
            return check_health(**options)
        return extract_document(VECTORS / "sample.xml", country=case["country"], **options)

    def count_requests(self):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/_counts") as response:
            return Counter(json.load(response))

    def test_vectors_and_single_request(self):
        before = self.count_requests()
        for case in CASES:
            with self.subTest(case["name"]):
                expected = case["expected_error"]
                if expected is None:
                    self.assertEqual(self.call(case), case["expected_result"])
                    continue
                with self.assertRaises(WarThothError) as raised:
                    self.call(case)
                error = raised.exception
                self.assertIs(type(error), ERROR_TYPES[expected["type"]])
                for field in ("code", "status", "stage", "retry_after"):
                    self.assertEqual(getattr(error, field), expected[field], field)
        self.assertEqual(self.count_requests() - before, Counter(case["name"] for case in CASES))

    def test_token_file_and_decimals(self):
        with tempfile.TemporaryDirectory() as home, mock.patch.dict(os.environ, {"HOME": home}):
            with self.assertRaisesRegex(WarThothError, "token_not_found"):
                check_health(port=self.port)
            Path(home, ".warthoth").mkdir()
            Path(home, ".warthoth", "api-token").write_text(CASES[0]["token"] + "\n")
            self.assertEqual(check_health(port=self.port)["status"], "ok")
        self.assertEqual(read_decimal("12345678901234567.89"), Decimal("12345678901234567.89"))
        self.assertIsNone(read_decimal(None))
        self.assertRaises(TypeError, read_decimal, 0.1)


if __name__ == "__main__":
    unittest.main()
