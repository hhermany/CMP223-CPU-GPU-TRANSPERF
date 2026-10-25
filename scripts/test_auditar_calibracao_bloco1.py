"""Regressões para a classificação job-level dos pós-checks H2D."""
import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().with_name("auditar_calibracao_bloco1.py")
SPEC = importlib.util.spec_from_file_location("auditar_calibracao_bloco1", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class H2DPostcheckTests(unittest.TestCase):
    def setUp(self):
        self.manifest = {
            "commands": [{
                "stdout_file": "transfer.csv",
                "stderr_file": "benchmark.stderr",
                "returncode": 0,
            }]
        }

    def test_job_pass_requires_successful_complete_benchmark_log(self):
        result = MODULE.verify_h2d_postcheck(
            self.manifest,
            b"benchmark_status=PASS\n",
            "fixture",
        )
        self.assertEqual(result["status"], "PASS_JOB_LEVEL_POSTCHECK")
        self.assertEqual(result["benchmark_returncode"], 0)

    def test_nonzero_returncode_is_not_a_pass(self):
        self.manifest["commands"][0]["returncode"] = 4
        with self.assertRaisesRegex(ValueError, "código zero"):
            MODULE.verify_h2d_postcheck(self.manifest, b"benchmark_status=PASS\n", "fixture")

    def test_failure_marker_overrides_success_marker(self):
        with self.assertRaisesRegex(ValueError, "não confirma"):
            MODULE.verify_h2d_postcheck(
                self.manifest,
                b"verification=FAIL stage=H2D_post_check\nbenchmark_status=PASS\n",
                "fixture",
            )

    def test_missing_terminal_success_marker_is_not_a_pass(self):
        with self.assertRaisesRegex(ValueError, "não confirma"):
            MODULE.verify_h2d_postcheck(self.manifest, b"benchmark initialized\n", "fixture")


if __name__ == "__main__":
    unittest.main()
