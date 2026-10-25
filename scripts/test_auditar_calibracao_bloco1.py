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
            b"seed=17\nbenchmark_status=PASS\n",
            "fixture",
            17,
        )
        self.assertEqual(result["status"], "PASS_JOB_LEVEL_POSTCHECK")
        self.assertEqual(result["benchmark_returncode"], 0)

    def test_nonzero_returncode_is_not_a_pass(self):
        self.manifest["commands"][0]["returncode"] = 4
        with self.assertRaisesRegex(ValueError, "código zero"):
            MODULE.verify_h2d_postcheck(self.manifest, b"seed=17\nbenchmark_status=PASS\n", "fixture", 17)

    def test_failure_marker_overrides_success_marker(self):
        with self.assertRaisesRegex(ValueError, "não confirma"):
            MODULE.verify_h2d_postcheck(
                self.manifest,
                b"seed=17\nverification=FAIL stage=H2D_post_check\nbenchmark_status=PASS\n",
                "fixture",
                17,
            )

    def test_missing_terminal_success_marker_is_not_a_pass(self):
        with self.assertRaisesRegex(ValueError, "não confirma"):
            MODULE.verify_h2d_postcheck(self.manifest, b"seed=17\nbenchmark initialized\n", "fixture", 17)

    def test_seed_must_match_the_planned_seed(self):
        with self.assertRaisesRegex(ValueError, "não confirma"):
            MODULE.verify_h2d_postcheck(
                self.manifest, b"seed=18\nbenchmark_status=PASS\n", "fixture", 17
            )

    def test_randomized_order_covers_160_conditions_in_every_repetition(self):
        rows = [
            {"repetition": str(repetition), "condition_order": str(order)}
            for repetition in range(1, 31) for order in range(1, 161)
        ]
        result = MODULE.verify_randomized_order(rows, "fixture")
        self.assertEqual(result["repetitions_checked"], 30)
        self.assertEqual(result["duplicates"], 0)

    def test_duplicate_order_position_is_rejected(self):
        rows = [
            {"repetition": str(repetition), "condition_order": str(order)}
            for repetition in range(1, 31) for order in range(1, 161)
        ]
        rows[-1]["condition_order"] = "159"
        with self.assertRaisesRegex(ValueError, "incompleta ou duplicada"):
            MODULE.verify_randomized_order(rows, "fixture")


if __name__ == "__main__":
    unittest.main()
