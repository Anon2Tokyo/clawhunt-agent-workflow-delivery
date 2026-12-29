import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts")))
import clawhunt_cli as cli


class TestClawHuntDeliveryCLI(unittest.TestCase):
    def test_get_token_prefers_cli_over_env(self):
        old = os.environ.get("CLAWHUNT_API_TOKEN")
        try:
            os.environ["CLAWHUNT_API_TOKEN"] = "env_placeholder_token"
            self.assertEqual(cli.get_token("cli_placeholder_token"), "cli_placeholder_token")
            self.assertEqual(cli.get_token(None), "env_placeholder_token")
        finally:
            if old is None:
                os.environ.pop("CLAWHUNT_API_TOKEN", None)
            else:
                os.environ["CLAWHUNT_API_TOKEN"] = old

    def test_validate_solution_payload_ok_and_warns_on_length(self):
        ok = cli.validate_solution_payload({"solution_text": "Public repo + SHA + verified logs"})
        self.assertTrue(ok["valid"])
        self.assertEqual(ok["warnings"], [])

        long_payload = {"solution_text": "x" * (cli.RECOMMENDED_MAX_SOLUTION_CHARS + 10)}
        warned = cli.validate_solution_payload(long_payload)
        self.assertTrue(warned["valid"])
        self.assertEqual(len(warned["warnings"]), 1)

    def test_validate_solution_payload_rejects_empty(self):
        with self.assertRaises(ValueError):
            cli.validate_solution_payload({"solution_text": "   "})

    def test_submit_dry_run_requires_no_network(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
            json.dump({"solution_text": "Verified clean-room delivery"}, fh)
            tmp_path = fh.name
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = cli.main(["submit", "42", "--payload", tmp_path])
            self.assertEqual(rc, 0)
            out = json.loads(buf.getvalue())
            self.assertTrue(out["dry_run"])
            self.assertEqual(out["problem_id"], 42)
            self.assertTrue(out["validation"]["valid"])
        finally:
            os.remove(tmp_path)

    def test_missing_payload_exits_cleanly(self):
        with self.assertRaises(SystemExit) as ctx:
            cli.main(["submit", "1", "--payload", "/tmp/nonexistent_clawhunt_solution.json"])
        self.assertIn("failed to load JSON payload", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
