"""Testes de proteção científica e fechamento do pacote; sem acesso ao cluster."""
import sys
import csv
import hashlib
import itertools
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
import fluxo_etapa2 as flow
from validar_campanha import validate

class ProtectionTests(unittest.TestCase):
    def fixture(self,p):
        params={'sizes_bytes':[1024], 'memory_modes':['pageable','pinned'],'k_levels':[1,4],'repetitions':2}
        conditions=list(itertools.product([1024],params['memory_modes'],[1,4],['H2D','D2H']))
        fields=['gpu_name','pci_bus_id','host_memory','bytes','k','direction','repetition','condition_order','elapsed_ms','GBps','operation_status','integrity_status']
        with (p/'transfer.csv').open('w') as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
            for rep in [1,2]:
                for order,(b,m,k,d) in enumerate(conditions,1):
                    w.writerow(dict(zip(fields,['GPU','0000:01:00.0',m,b,k,d,rep,order,.1,b/(.1*1e6),'OK','PASS' if d=='D2H' else 'NOT_DIRECTLY_CHECKED'])))
        (p/'manifest.json').write_text(json.dumps({'parameters':params,'commands':[{'returncode':0}]}))
        (p/'benchmark.stderr').write_text('benchmark_status=PASS\n')
        self.hashes(p)
    def hashes(self,p):
        (p/'checksums.sha256').write_text(''.join(f'{hashlib.sha256((p/n).read_bytes()).hexdigest()}  {n}\n' for n in ['transfer.csv','manifest.json','benchmark.stderr']))
    def test_missing_condition_and_late_failure(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); self.fixture(p); self.assertEqual(validate(p)['rows'],16)
            lines=(p/'transfer.csv').read_text().splitlines();(p/'transfer.csv').write_text('\n'.join(lines[:-1])+'\n');self.hashes(p)
            with self.assertRaises(ValueError):validate(p)
            self.fixture(p);(p/'benchmark.stderr').write_text('verification=FAIL\n');self.hashes(p)
            with self.assertRaises(ValueError):validate(p)
    def test_corruption_and_empty_hash_inventory(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);self.fixture(p);(p/'transfer.csv').write_text('alterado')
            with self.assertRaises(ValueError):validate(p)
            self.fixture(p);(p/'checksums.sha256').write_text('')
            with self.assertRaises(ValueError):validate(p)
    def test_package_excludes_live_worker_and_verifies_all_files(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'run';p.mkdir();(p/'data.txt').write_text('dados');(p/'worker-1.out').write_text('ainda ativo')
            flow.pack(p);archive=p.with_suffix('.tar.gz')
            (p/'worker-1.out').write_text('alteração após fechar o pacote')
            with tarfile.open(archive) as a:
                self.assertNotIn('run/worker-1.out',a.getnames())
                for line in a.extractfile('run/package-checksums.sha256').read().decode().splitlines():
                    h,n=line.split('  ',1);self.assertEqual(hashlib.sha256(a.extractfile('run/'+n).read()).hexdigest(),h)
    def test_command_outputs_and_failure_are_preserved(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            code='import sys; print("input-result"); print("diagnostic",file=sys.stderr); sys.exit(3)'
            self.assertEqual(flow.run([sys.executable,'-c',code],p,'probe',check=False),3)
            self.assertIn('input-result',(p/'probe.stdout').read_text())
            self.assertIn('diagnostic',(p/'probe.stderr').read_text())
            events=[json.loads(x) for x in (p/'journal.jsonl').read_text().splitlines()]
            self.assertEqual(events[-1]['returncode'],3)
            self.assertGreater(events[-1]['end_monotonic_ns'],events[0]['start_monotonic_ns'])
    def test_pcie_coding_and_unknown_formats(self):
        from analisar_contexto_pcie import payload_capacity
        self.assertEqual(payload_capacity('5.0 GT/s PCIe','16'),8)
        self.assertAlmostEqual(payload_capacity('16.0 GT/s PCIe','16'),31.5076923076923)
        self.assertIsNone(payload_capacity('64.0 GT/s PCIe','16'))
        self.assertIsNone(payload_capacity('16.0 GT/s PCIe','unknown'))
    def test_formal_requires_decision(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'plan.json';p.write_text(json.dumps({'phase':'formal','analysis_engine':'guix','usage_authorized':True}))
            with self.assertRaisesRegex(ValueError,'decisão'):flow.submit(t,p,[])
    def test_pending_and_incompatible_formal_decisions_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t); path=root/'decision.json'
            d={'status':'pending-diagnostic-investigation'}
            flow.save(path,d)
            plan={'n_decision':{'path':'decision.json','sha256':flow.sha(path)},
                  'collection':{'nodelist':'node','repetitions':30,'warmup':5}}
            with self.assertRaisesRegex(ValueError,'pendente'):flow.validate_formal_decision(root,plan)
            d.update(status='approved-for-formal',protocol='completion-sync-v2',
                     anomalies_reviewed=True,controls_reviewed=True,platform_coverage_reviewed=True,
                     platforms={'node':{'status':'approved','within_job_repetitions':30,
                                       'warmup':5,'planned_jobs':9,'evidence':['pilot-hash']}})
            flow.save(path,d);plan['n_decision']['sha256']=flow.sha(path)
            self.assertEqual(flow.validate_formal_decision(root,plan),path)
            plan['collection']['repetitions']=10
            with self.assertRaisesRegex(ValueError,'aprovados'):flow.validate_formal_decision(root,plan)
            plan['collection']['repetitions']=30;path.write_text('{}')
            with self.assertRaisesRegex(ValueError,'Hash'):flow.validate_formal_decision(root,plan)
    def test_state_snapshot_reports_missing_paths_without_changing_system(self):
        from coletar_campanha import state_snapshot
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'snapshot.json';state_snapshot(p,'unit-test')
            d=json.loads(p.read_text())
            self.assertIn('/proc/sys/kernel/numa_balancing',d['system_context'])
            self.assertTrue(d['scope_limitations'])
            self.assertTrue(all(isinstance(v,(str,dict)) for v in d['system_context'].values()))
    def test_runtime_corruption_and_added_file_rejected(self):
        from analisar_com_Guix_pack import verify_runtime
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);(p/'code').write_text('original');(p/'link').symlink_to('code')
            records={'code':{'type':'file','sha256':flow.sha(p/'code')},'link':{'type':'symlink','target':'code'}}
            verify_runtime(p,records)
            (p/'code').write_text('changed')
            with self.assertRaises(ValueError):verify_runtime(p,records)
            (p/'code').write_text('original');(p/'extra').write_text('injected')
            with self.assertRaises(ValueError):verify_runtime(p,records)
            (p/'extra').unlink();(p/'link').unlink();(p/'link').symlink_to('/etc/passwd')
            with self.assertRaises(ValueError):verify_runtime(p,records)
    def test_guix_descriptor_must_be_pinned(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'plan.json';p.write_text(json.dumps({'phase':'pilot','analysis_engine':'guix-pack','usage_authorized':True}))
            with self.assertRaisesRegex(ValueError,'pinned'):flow.submit(t,p,[])
    def test_changed_snapshot_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);(p/'source').mkdir();(p/'source/code').write_text('original')
            flow.save(p/'source-hashes.json',{'code':flow.sha(p/'source/code')});flow.verify_snapshot(p)
            (p/'source/code').write_text('mutado')
            with self.assertRaises(ValueError):flow.verify_snapshot(p)

if __name__=='__main__':unittest.main()
