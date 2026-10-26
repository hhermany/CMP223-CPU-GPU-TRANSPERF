import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import dimensionar_n
from test_auditoria import rows,csvdata

class SizingTests(unittest.TestCase):
 def fixture(self,root):
  p=root/'pcad-draco3-job832013_example';p.mkdir();data=csvdata(rows(30));source=b'static Measurement measure_copy_chunked() { copies(); } completion_sync(); const auto stop = now();'
  (p/'transfer.csv').write_bytes(data);(p/'benchmark_source.cu').write_bytes(source)
  (p/'benchmark.stderr').write_text('benchmark_status=PASS')
  manifest=dict(parameters=dict(repetitions=30,warmup=5,seed=1),commands=[{'returncode':0,'stdout_file':'transfer.csv','stderr_file':'benchmark.stderr'}],files={k:{'sha256':hashlib.sha256(v).hexdigest()} for k,v in [('transfer.csv',data),('benchmark_source.cu',source)]})
  (p/'manifest.json').write_text(json.dumps(manifest));return p/'transfer.csv'

 def test_n30_changes_df_and_never_produces_job_approval(self):
  with tempfile.TemporaryDirectory() as t:
   result=dimensionar_n.analyze(self.fixture(Path(t)))
   self.assertEqual(result['response'],'elapsed_ms');self.assertEqual(result['degrees_of_freedom'],29)
   self.assertAlmostEqual(result['t_critical_975'],2.045229642132703)
   self.assertIsNone(result['planned_formal_jobs']);self.assertIs(result['formal_authorized'],False)
   self.assertNotIn('n_sugerido',result)

 def test_corrupted_csv_does_not_enter_projection(self):
  with tempfile.TemporaryDirectory() as t:
   p=self.fixture(Path(t));p.write_text(p.read_text().replace('1.01','9.01',1))
   with self.assertRaisesRegex(ValueError,'sha256'):dimensionar_n.analyze(p)

if __name__=='__main__':unittest.main()
