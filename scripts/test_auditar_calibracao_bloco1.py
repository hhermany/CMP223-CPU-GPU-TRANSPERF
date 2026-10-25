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


class PairedMemoryContrastTests(unittest.TestCase):
    def setUp(self):
        self.rows = []
        for node in MODULE.EXPECTED_STATUS:
            for size in MODULE.SIZES:
                for direction in MODULE.DIRECTIONS:
                    for k in MODULE.K_LEVELS:
                        for memory, value in (("pageable", 1.0), ("pinned", 2.0)):
                            self.rows.append({
                                "node": node,
                                "bytes": size,
                                "direction": direction,
                                "k": k,
                                "host_memory": memory,
                                "sum_bytes_over_sum_time_gbs": value,
                            })

    def test_all_cells_are_paired_with_descriptive_ratio(self):
        contrasts, summary = MODULE.paired_memory_contrasts(self.rows)
        expected_pairs = len(MODULE.EXPECTED_STATUS) * len(MODULE.SIZES) * len(MODULE.DIRECTIONS) * len(MODULE.K_LEVELS)
        self.assertEqual(len(contrasts), expected_pairs)
        self.assertEqual(summary["pairs_total"], expected_pairs)
        self.assertTrue(all(row["pinned_to_pageable_ratio"] == 2.0 for row in contrasts))
        pairs_per_size = len(MODULE.EXPECTED_STATUS) * len(MODULE.K_LEVELS)
        self.assertTrue(all(row["pairs"] == pairs_per_size and row["pinned_higher_count"] == pairs_per_size
                            for row in summary["summary_by_direction_and_size"]))

    def test_unpaired_cell_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "incompleto"):
            MODULE.paired_memory_contrasts(self.rows[:-1])


if __name__ == "__main__":
    unittest.main()
