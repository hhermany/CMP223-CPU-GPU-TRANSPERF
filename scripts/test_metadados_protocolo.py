import unittest

from coletar_campanha import protocol_metadata


class ProtocolMetadataTests(unittest.TestCase):
    def test_v3_is_read_from_executed_output(self):
        result = protocol_metadata("protocol=completion-sync-v3-integrity\n"
                                   "integrity=position-generation-pattern\n"
                                   "timed_operation=K cudaMemcpy plus final cudaDeviceSynchronize\n"
                                   "warmup_semantics=full-B-pairs-H2D-D2H-before-v3-preparation\n")
        self.assertEqual(result['protocol'], 'completion-sync-v3-integrity')
        self.assertIn('final cudaDeviceSynchronize', result['timed_operation'])
        self.assertIn('before-v3-preparation', result['warmup_semantics'])

    def test_legacy_is_not_renamed_v3(self):
        self.assertEqual(protocol_metadata('protocol=completion-sync-v2\n')['protocol'],
                         'completion-sync-v2')

    def test_missing_metadata_is_not_guessed(self):
        result = protocol_metadata('benchmark_status=PASS\n')
        self.assertEqual(result['protocol'], 'UNREPORTED_INSPECT_PRESERVED_SOURCE')
        self.assertNotIn('v2', result['timed_operation'])

    def test_conflicting_metadata_fails(self):
        with self.assertRaises(ValueError):
            protocol_metadata('protocol=v2\nprotocol=v3\n')


if __name__ == '__main__':
    unittest.main()
