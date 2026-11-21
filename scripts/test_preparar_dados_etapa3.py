"""Proteções relevantes: rejeitar corrupção técnica e preservar uma medição lenta válida."""
import copy
import unittest
from preparar_dados_etapa3 import validate_rows


class InputContract(unittest.TestCase):
    def setUp(self):
        self.expected = {(1024, 'pinned', 'H2D', 1)}
        self.row = dict(bytes='1024', host_memory='pinned', direction='H2D', k='1',
                        repetition='1', condition_order='1', elapsed_ms='0.010000', GBps='0.102400',
                        operation_status='OK', integrity_status='PASS')

    def test_keep_slow_valid_measurement(self):
        r = dict(self.row, elapsed_ms='1000.000000', GBps='0.000001')
        self.assertEqual(validate_rows([r], 1, self.expected)[next(iter(self.expected))][0][1], 1000.)

    def test_missing_condition_is_not_silently_removed(self):
        with self.assertRaises(ValueError): validate_rows([], 1, self.expected)

    def test_duplicate_position_is_invalid(self):
        with self.assertRaises(ValueError): validate_rows([self.row, self.row], 1, self.expected)

    def test_integrity_failure_is_invalid(self):
        with self.assertRaises(ValueError): validate_rows([dict(self.row, integrity_status='FAIL')], 1, self.expected)

    def test_nonfinite_time_is_invalid(self):
        with self.assertRaises(ValueError): validate_rows([dict(self.row, elapsed_ms='nan')], 1, self.expected)

    def test_wrong_volume_rate_is_invalid(self):
        with self.assertRaises(ValueError): validate_rows([dict(self.row, GBps='6.5536')], 1, self.expected)


if __name__ == '__main__': unittest.main()
