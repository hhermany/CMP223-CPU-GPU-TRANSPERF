import importlib.util
import csv
import math
from pathlib import Path
import unittest
from types import SimpleNamespace
import tempfile

spec=importlib.util.spec_from_file_location('planning',Path(__file__).resolve().parents[1]/'analysis/dimensionar_v3.py')
p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)


class Quantiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location('basis',Path(__file__).resolve().parents[1]/'analysis/fundamentar_campanha.py')
        import sys
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'analysis'))
        cls.basis=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.basis)

    def test_pilot_criterion(self):
        self.assertGreater(self.basis.pilot_sigma_factor(18),1.4)
        self.assertLessEqual(self.basis.pilot_sigma_factor(19),1.4)
        self.assertAlmostEqual(self.basis.pilot_sigma_factor(20),1.3704103976822322)

    def test_payload_counts(self):
        w=self.basis.workload()
        self.assertEqual(w['observations'],4800)
        self.assertEqual(w['measured_copy_calls'],102000)
        self.assertEqual(w['measured_bytes'],171798528000)
        self.assertEqual(w['total_api_payload_bytes'],2147481600000)
        self.assertEqual(sum(w[k] for k in ['measured_copy_calls','warmup_copy_calls','prefill_copy_calls','post_h2d_copy_calls']),157200)

    def test_walltime_is_prediction_plus_reserve(self):
        self.assertEqual(self.basis.walltime([918,919,919])['requested_seconds'],1200)
        self.assertEqual(self.basis.walltime([235,236,235])['requested_seconds'],600)
        self.assertIsNone(self.basis.walltime([1212])['requested_seconds'])

    def test_slurm_time_matches_measured_budget(self):
        spec=importlib.util.spec_from_file_location('dispatcher',Path(__file__).resolve().parents[1]/'pcad/submeter_restante_v3.py')
        d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)
        self.assertEqual(d.scheduler_time(1800),'00:30:00')
        for invalid in [0,59,90000,None]:
            with self.assertRaises(ValueError):d.scheduler_time(invalid)

    def test_t_against_reference_values(self):
        for df,value in [(1,12.7062047361747),(2,4.30265272969614),(7,2.36462425159278),(29,2.0452296421327)]:
            self.assertAlmostEqual(p.qt(.975,df),value,places=8)

    def test_chisquare_reference(self):
        self.assertAlmostEqual(p.qchisq(.05,2),-2*math.log(.95),places=10)
        self.assertAlmostEqual(p.qchisq(.05,7),2.16734990929806,places=8)

    def test_integer_solution(self):
        for cv in [.01,.05,.1,.5,1.]:
            j=p.needed(cv)
            self.assertLessEqual(p.qt(.975,j-1)*cv/math.sqrt(j),.05)
            if j>2:self.assertGreater(p.qt(.975,j-2)*cv/math.sqrt(j-1),.05)

    def test_nonfinite_not_approved(self):
        self.assertIsNone(p.needed(float('inf')))

    def test_historical_R_projections(self):
        path=Path(__file__).resolve().parents[1]/'manuscript/scientific-review-20261024/planejamento/planning-latency.csv'
        with path.open() as stream:rows=list(csv.DictReader(stream))
        self.assertEqual(len(rows),960)
        for row in rows:
            self.assertEqual(p.needed(float(row['cv_jobs'])*math.sqrt(1.2)),int(row['projected_J']))

    def test_current_project_blocks_implicit_legacy_submit(self):
        file=Path(__file__).resolve().parents[1]/'pcad/executar_campanha_pcad.py'
        spec=importlib.util.spec_from_file_location('legacy_submit',file)
        legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(legacy)
        with tempfile.TemporaryDirectory() as folder:
            Path(folder,'historico/PROJETO.json').write_text('{}')
            with self.assertRaisesRegex(SystemExit,'Entrada histórica'):
                legacy.submit(SimpleNamespace(project_root=folder))

    def test_coordinator_holds_unacknowledged_failure(self):
        file=Path(__file__).resolve().parents[1]/'pcad/coordenar_lote_v3.py'
        spec=importlib.util.spec_from_file_location('coordinator',file)
        c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
        records=[dict(node='draco3',returncode=0,stdout='10'),dict(node='draco3',returncode=0,stdout='11',previous_job='10')]
        self.assertEqual(c.failed_nodes(records,'10_1|TIMEOUT|0:0\n11_1|RUNNING|0:0'),{})
        self.assertIn('draco3',c.failed_nodes(records,'10_1|TIMEOUT|0:0\n11_1|FAILED|1:0'))


if __name__=='__main__':unittest.main()
