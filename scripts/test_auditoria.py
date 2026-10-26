"""Invariantes de validade dos dados prometidas na Etapa 1."""
import copy
import csv
import io
import json
import math
import unittest
import auditar_continuidade as audit

def rows(n=2):
 return [dict(bytes=b,host_memory=m,direction=d,k=k,repetition=rep,condition_order=i,
  operation_status='OK',integrity_status='PASS' if d=='D2H' else 'NOT_DIRECTLY_CHECKED',
  elapsed_ms=1+rep/100,GBps=b/((1+rep/100)*1e6),gpu_name='Tesla K20m')
  for rep in range(1,n+1) for i,(b,m,d,k) in enumerate(sorted(audit.CONDITIONS),1)]

def csvdata(rs):
 f=io.StringIO();w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
 return f.getvalue().encode()

def campaign(rs,complete=True):
 data=csvdata(rs)
 source=b'static Measurement measure_copy_chunked() { copies(); } completion_sync(); const auto stop = now();'
 manifest=dict(parameters=dict(repetitions=max(r['repetition'] for r in rs),warmup=5,seed=1),
  files={'transfer.csv':{'sha256':audit.sha(data)},'benchmark_source.cu':{'sha256':audit.sha(source)}},
  commands=[{'returncode':0 if complete else 4,'stdout_file':'transfer.csv','stderr_file':'benchmark.stderr'}])
 return audit.audit_campaign('pcad-draco3-job832013_example',data,json.dumps(manifest).encode(),
  b'benchmark_status=PASS' if complete else b'verification=FAIL',source,['fixture'])

class ContractTests(unittest.TestCase):
 def test_complete_factorial_is_accepted(self):
  self.assertEqual(audit.validate_rows(rows(),2),[])

 def test_balanced_totals_do_not_hide_missing_cell_in_one_replication(self):
  rs=rows();a=rs[0];b=rs[161]
  for field in ('bytes','host_memory','direction','k'):
   a[field],b[field]=b[field],a[field]
  failures=audit.validate_rows(rs,2)
  self.assertNotIn('condition_counts',failures)
  self.assertIn('repetition_conditions:1',failures)
  self.assertIn('repetition_conditions:2',failures)

 def test_duplicate_execution_order_is_rejected(self):
  rs=rows();rs[1]['condition_order']=rs[0]['condition_order']
  self.assertIn('repetition_order:1',audit.validate_rows(rs,2))

 def test_failed_integrity_or_nonpositive_time_is_rejected(self):
  rs=rows();rs[0]['direction']='D2H';rs[0]['integrity_status']='FAIL';rs[0]['elapsed_ms']=0
  failures=audit.validate_rows(rs,2)
  self.assertIn('d2h_integrity',failures);self.assertIn('invalid_elapsed',failures)

 def test_h2d_rows_need_successful_completion_record(self):
  record,_=campaign(rows(),complete=False)
  self.assertIn('process_completion_not_demonstrated',record['technical_errors'])

 def test_source_hash_mismatch_is_rejected(self):
  data=csvdata(rows(10));source=b'changed source'
  manifest=dict(parameters=dict(repetitions=10,warmup=5,seed=1),
   files={'transfer.csv':{'sha256':audit.sha(data)},'benchmark_source.cu':{'sha256':'0'*64}},
   commands=[{'returncode':0,'stdout_file':'transfer.csv','stderr_file':'benchmark.stderr'}])
  record,_=audit.audit_campaign('pcad-draco3-job832013_example',data,json.dumps(manifest).encode(),b'benchmark_status=PASS',source,['fixture'])
  self.assertIn('source_manifest_sha256',record['technical_errors'])

 def test_inventory_command_success_does_not_validate_failed_benchmark(self):
  data=csvdata(rows(10));source=b'source'
  manifest=dict(parameters=dict(repetitions=10),files={'transfer.csv':{'sha256':audit.sha(data)},'benchmark_source.cu':{'sha256':audit.sha(source)}},commands=[{'returncode':0,'stdout_file':'uname.txt'},{'returncode':4,'stdout_file':'transfer.csv','stderr_file':'benchmark.stderr'}])
  record,_=audit.audit_campaign('pcad-draco3-job832013_example',data,json.dumps(manifest).encode(),b'benchmark_status=PASS',source,['fixture'])
  self.assertFalse(record['process_completed'])

 def test_failure_marker_wins_over_terminal_pass(self):
  data=csvdata(rows(10));source=b'source'
  manifest=dict(parameters=dict(repetitions=10),files={'transfer.csv':{'sha256':audit.sha(data)},'benchmark_source.cu':{'sha256':audit.sha(source)}},commands=[{'returncode':0,'stdout_file':'transfer.csv','stderr_file':'benchmark.stderr'}])
  record,_=audit.audit_campaign('pcad-draco3-job832013_example',data,json.dumps(manifest).encode(),b'verification=FAIL\nbenchmark_status=PASS',source,['fixture'])
  self.assertFalse(record['process_completed'])

 def test_projection_uses_actual_degrees_of_freedom_and_latency(self):
  for n in (10,30):
   record,summary=campaign(rows(n))
   self.assertEqual(record['technical_errors'],[])
   r=summary[0]
   expected=100*audit.T975[n]*r['cv_latency']/math.sqrt(n)
   self.assertAlmostEqual(r['conditional_iid_halfwidth_pct'],expected)
   if n==30:
    wrong=100*audit.T975[10]*r['cv_latency']/math.sqrt(n)
    self.assertNotAlmostEqual(expected,wrong)

if __name__=='__main__':unittest.main()
