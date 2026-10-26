import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile
import verificar_escopo_etapa2 as guard

class ScopeTests(unittest.TestCase):
 def fixture(self,root):
  names=['beagle','saude','cidia','poti','tupi','grace','lunaris','sirius','hype5','draco','blaise']
  aliases={'poti':'poti2','tupi':'tupi4','grace':'grace2','draco':'draco3'}
  pdf=root/'proposal/etapa1/CMP223-Etapa1-Proposta-ACM2_14.pdf';pdf.parent.mkdir(parents=True);pdf.write_bytes(b'pdf fixture')
  ppt=root/'presentation/etapa1/CMP223-Etapa1-PPT.pptx';ppt.parent.mkdir(parents=True)
  xml='<r xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'+''.join('<a:t>'+n+'</a:t>' for n in names)+'</r>'
  with ZipFile(ppt,'w') as z:z.writestr('ppt/slides/slide4.xml',xml)
  return dict(canonical_sources=[dict(path=str(p.relative_to(root)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in [pdf,ppt]],
   platforms=[dict(stage1_name=n,target_node=aliases.get(n,n),required=True) for n in names])

 def test_all_eleven_promised_platforms_pass(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);scope=self.fixture(root);self.assertEqual(guard.validate(scope,root),[])

 def test_removing_draco_fails(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);scope=self.fixture(root);scope['platforms']=[p for p in scope['platforms'] if p['stage1_name']!='draco']
   self.assertTrue(guard.validate(scope,root))

 def test_sirius_cannot_be_marked_optional_due_to_same_model(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);scope=self.fixture(root)
   next(p for p in scope['platforms'] if p['stage1_name']=='sirius')['required']=False
   self.assertTrue(guard.validate(scope,root))

 def test_partial_global_plan_fails_but_individual_jobs_are_outside_guard_scope(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);scope=self.fixture(root)
   proposal={'coverage_platforms':[p['target_node'] for p in scope['platforms'] if p['stage1_name'] not in ('draco','sirius')]}
   errors=guard.validate(scope,root,proposal)
   self.assertTrue(any('draco3,sirius' in e for e in errors))

 def test_changed_stage1_artifact_fails(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);scope=self.fixture(root)
   (root/scope['canonical_sources'][0]['path']).write_bytes(b'changed artifact')
   self.assertTrue(guard.validate(scope,root))

if __name__=='__main__':unittest.main()
