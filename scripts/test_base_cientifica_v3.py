"""Numeric fixtures below test the analyser; never enter the experimental outputs."""
import importlib.util
from pathlib import Path
import math
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'analysis'))
spec=importlib.util.spec_from_file_location('base_v3',Path(__file__).resolve().parents[1]/'analysis/validar_base_v3.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)


class ScientificAnalysisTests(unittest.TestCase):
    def test_interval_is_between_job_means(self):
        mean,half=base.interval([1.,2.,3.])
        self.assertEqual(mean,2.)
        self.assertAlmostEqual(half,4.30265272969614/math.sqrt(3),places=8)

    def test_full_factorial_has_unique_160_conditions(self):
        self.assertEqual(len(base.GRID),160)
        self.assertEqual(base.SIZES,[1024*4**i for i in range(10)])

    def test_paired_contrast_retains_shared_job_variation(self):
        jobs=[]
        for index,offset in enumerate((1.,4.,7.),1):
            groups={c:[offset+(1 if c[1]=='pinned' else 0)+c[3]*.1]*30 for c in base.GRID}
            jobs.append(dict(meta=dict(node='fixture',job_id=str(index),index=index,csv_sha256='fixture',source_sha256='fixture'),
                             manifest=dict(parameters=dict(seed=index)),start='fixture-'+str(index),duration=1.,
                             groups=groups,means={c:sum(x)/len(x) for c,x in groups.items()},link={},capacity=None,
                             stale_manifest=False))
        with tempfile.TemporaryDirectory() as folder:
            _,contrasts,_,_=base.analyse(jobs,Path(folder))
        memory=[r for r in contrasts if r['contrast']=='pinned_minus_pageable']
        self.assertEqual(len(memory),80)
        for row in memory:
            self.assertAlmostEqual(row['mean_difference_ms'],1.,places=12)
            self.assertAlmostEqual(row['half95_ms'],0.,places=12)

    def test_bus_id_match_does_not_select_gpu_index_zero(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)
            (path/'pcie_query.txt').write_text('GPU-A,uuid-a,00000000:11:00.0,1,3,8,16\n'
                                             'GPU-B,uuid-b,00000000:AF:00.0,3,3,16,16\n')
            link=base.observed_link(path,{},'0000:af:00.0')
            self.assertAlmostEqual(base.payload_capacity(link['current_link_speed'],link['current_link_width']),
                                   8*16*(128/130)/8)


if __name__=='__main__':unittest.main()
