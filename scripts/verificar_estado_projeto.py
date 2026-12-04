#!/usr/bin/env python3
"""Conferência do contrato atual, sem inferir estado pela data dos arquivos."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile
import xml.etree.ElementTree as ET


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--require-clean',action='store_true')
    a=p.parse_args();r=a.root.resolve();state=json.loads((r/'historico/PROJETO.json').read_text())
    scope=json.loads((r/state['scientific_scope']).read_text())
    config=json.loads((r/state['current_config']).read_text())
    expected={x['target_node'] for x in scope['platforms']}
    if len(expected)!=11 or set(config['machines'])!=expected:
        raise ValueError('Current config must preserve all eleven promised platforms')
    if config['sizes']!=scope['design']['B_bytes'] or config['memory_modes']!=scope['design']['M'] or config['k_levels']!=scope['design']['K']:
        raise ValueError('Factorial drift between config and scope')
    for entry in scope['canonical_sources']:
        if hashlib.sha256((r/entry['path']).read_bytes()).hexdigest()!=entry['sha256']:
            raise ValueError('Delivered Stage1 artifact changed')
    for key in ['read_first','scientific_scope','delivery_state','current_config','calibration_plan','comparison','sampling_basis','replay','verification','package_builder','historical_records','scientific_sampling_plan','submission_hold']:
        if not (r/state[key]).is_file():raise ValueError('Missing authoritative path: '+key)
    for path in state['protocol_sources']:
        s=(r/path).read_text()
        if 'protocol=completion-sync-v3-integrity' not in s or 'CMP223_TEST_FAULT' in s or 'NOT_DIRECTLY_CHECKED' in s:
            raise ValueError('Invalid clean production source: '+path)
    with ZipFile(r/state['presentation']['path']) as z:
        slides=[n for n in z.namelist() if n.startswith('ppt/slides/slide') and n.endswith('.xml')]
        if len(slides)!=state['presentation']['slides']:raise ValueError('Active slide count drift')
        active=ET.fromstring(z.read('ppt/presentation.xml')).find('{http://schemas.openxmlformats.org/presentationml/2006/main}sldIdLst')
        if len(active)!=state['presentation']['slides']:raise ValueError('Presentation active slide list drift')
    pres=state['presentation']
    if 'pdf' in pres:
        from pypdf import PdfReader
        if len(PdfReader(r/pres['pdf']).pages)!=pres['slides']:raise ValueError('PDF/PPTX page count differs')
    if pres.get('duration_minutes')==10:
        if pres['slides'] not in (9,10) or pres.get('appendix_slides')!=0:
            raise ValueError('Ten-minute delivery must have 9–10 total slides and no appendix')
        notes=json.loads((r/'docs/historico/apresentacao-10min-20261026/notas.json').read_text())
        if len(notes)!=pres['slides'] or sum(n['seconds'] for n in notes)>600:
            raise ValueError('Presentation timing exceeds ten minutes')
    git=None
    if (r/'.git').exists():
        git=subprocess.check_output(['git','-C',str(r),'status','--porcelain'],text=True)
        branch=subprocess.check_output(['git','-C',str(r),'branch','--show-current'],text=True).strip()
        if branch!=state['branch']:raise ValueError('Unexpected project branch')
        if a.require_clean and git:raise ValueError('Uncommitted project files')
    print(json.dumps(dict(status='PASS',platforms=len(expected),active_protocol=state['active_protocol'],
        presentation=state['presentation'],git_clean=None if git is None else not bool(git),
        scientific_inference_approved=False,human_review='PENDING'),indent=2))


if __name__=='__main__':main()
