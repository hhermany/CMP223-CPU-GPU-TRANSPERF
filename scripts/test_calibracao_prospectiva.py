"""Valida retomada/contagem do controlador sem submeter jobs reais."""
import contextlib, io, json, os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import submeter_calibracao_prospectiva as controller

class CalibrationTests(unittest.TestCase):
    def test_multigpu_link_fallback_uses_measured_bus_not_first_gpu(self):
        from analisar_contexto_pcie import observed_link, payload_capacity
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            (p/'pcie_query.txt').write_text('Other GPU, GPU-a, 00000000:D8:00.0, 1, 3, 16, 16\nMeasured GPU, GPU-b, 00000000:AF:00.0, 3, 3, 16, 16\n')
            link=observed_link(p,{'pcie_confirmed':[{'bus_id':'0000:AF:00.0','sysfs_path':'unavailable'}]},'0000:af:00.0')
            self.assertEqual(link['current_link_speed'],'8.0 GT/s PCIe')
            self.assertAlmostEqual(payload_capacity(link['current_link_speed'],link['current_link_width']),15.75384615384615)
            self.assertEqual(observed_link(p,{},'0000:FF:00.0'),{})
    def test_fixed_blocks_resume_without_duplicate_submissions(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);(root/'runs').mkdir();(root/'workflow').mkdir()
            (root/'workflow/etapa2-guix-pack-cuda.json').write_text(json.dumps({'collection':{},'phase':'pilot'}))
            cfg={'phase':'pilot','formal_approved':False,'label':'test-cohort','jobs_per_node':2,
                 'randomization_seed':123,'nodes':[['a','a'],['b','b']], 'max_active_pairs':1,
                 'max_total_user_jobs':9,'source_hashes':{},'purpose':'test','analysis_node':'offline',
                 'collection_time':'00:01:00','repetitions':30,'warmup':5}
            protocol=root/'protocol.json';protocol.write_text(json.dumps(cfg));calls=[]
            def submit(project,plan,unused):
                calls.append(json.loads(Path(plan).read_text()))
                folder=root/'runs'/('fake-'+str(len(calls)));folder.mkdir()
                (folder/'submission.json').write_text(json.dumps({'collection_job':str(len(calls)*2),'analysis_job':str(len(calls)*2+1)}))
                campaign=folder/'source/campaigns/fake';campaign.mkdir(parents=True)
                (campaign/'manifest.json').write_text(json.dumps({'clock_preflight':{'returncode':0}}))
                (folder/'status.json').write_text(json.dumps({'status':'ANALYSIS_COMPLETE_REVIEW_PENDING','campaigns':['source/campaigns/fake']}))
                folder.with_suffix('.tar.gz').write_bytes(b'fake-worker-package')
                print('RUN',folder)
            old=Path.cwd()
            try:
                os.chdir(root)
                with patch.dict(os.environ,{'SLURM_JOB_ID':'1','USER':'test'}), patch('sys.argv',['controller','--protocol',str(protocol)]), patch.object(controller,'submit',submit), patch.object(controller.subprocess,'check_output',return_value='1\n'), patch.object(controller.time,'sleep'), contextlib.redirect_stdout(io.StringIO()):
                    controller.main();controller.main()
                self.assertEqual(len(calls),4)
                records=json.loads((root/'runs/calibration-test-cohort.json').read_text())
                self.assertEqual({(r['node'],r['block']) for r in records},{('a',1),('b',1),('a',2),('b',2)})
                self.assertTrue(all(x['state']=='COMPLETE' for x in records))
                self.assertTrue(all(x['clock_preflight'] and not x['formal_sizing_eligible'] for x in calls))
            finally:
                os.chdir(old)

if __name__=='__main__':unittest.main()
