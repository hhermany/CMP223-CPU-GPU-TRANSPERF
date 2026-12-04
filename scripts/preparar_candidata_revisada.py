#!/usr/bin/env python3
"""Snapshot completo dos arquivos Git rastreados + extração/reexecução verificadas."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path)
    a=p.parse_args();root=Path(__file__).resolve().parents[1]
    def git(*args):return subprocess.check_output(['git','-C',str(root),*args])
    if git('status','--porcelain','--untracked-files=all').strip():
        raise SystemExit('O pacote exige fontes registradas em commit e árvore limpa')
    commit=git('rev-parse','HEAD').decode().strip()
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    out=(a.out or root.parent/'entregas'/('CMP223-Etapa2-revisada-'+stamp)).resolve()
    if out==root or root in out.parents:raise SystemExit('Gerar o pacote fora do checkout de fontes')
    out.mkdir(parents=True,exist_ok=False)
    tracked=[Path(x.decode()) for x in git('ls-files','-z').split(b'\0') if x]
    for rel in tracked:
        src=root/rel
        if src.is_symlink() or not src.is_file():raise ValueError('Tipo de entrada não permitido: '+str(rel))
        dst=out/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
    state=json.loads((out/'workflow/entrega-etapa2.json').read_text())
    project=json.loads((out/'historico/PROJETO.json').read_text()) if (out/'historico/PROJETO.json').exists() else None
    source=dict(schema_version=2,source_commit=commit,source_branch=git('branch','--show-current').decode().strip(),
        source_tree_clean=True,tracked_project_files=len(tracked),generated_utc=datetime.now(timezone.utc).isoformat(),
        scope_platforms=11,formal_campaign_status=state['formal_campaign_status'],human_review='PENDING',
        presentation=project['presentation']['path'] if project else 'presentation/etapa2/CMP223-Etapa2-Parcial-revisada.pptx',
        scientific_summary='docs/historico/COMPARATIVO-ETAPAS-1-2-3.md',
        dependency_note='Python/library dependencies and historical R environment are declared; execution runtimes and Git object database are not vendored.',
        status='CANDIDATE_REQUIRES_EXTRACTION_AND_ANALYTICAL_VALIDATION')
    (out/'bundle-source.json').write_text(json.dumps(source,ensure_ascii=False,indent=2)+'\n')
    files=sorted(f for f in out.rglob('*') if f.is_file())
    (out/'bundle-checksums.sha256').write_text(''.join(sha(f)+'  '+str(f.relative_to(out))+'\n' for f in files))
    archive=out.parent/(out.name+'.tgz')
    with tarfile.open(archive,'w:gz') as t:t.add(out,arcname=out.name)
    (out.parent/(archive.name+'.sha256')).write_text(sha(archive)+'  '+archive.name+'\n')
    # Validate the archived bytes, not just the source worktree.
    with tempfile.TemporaryDirectory(prefix='cmp223-candidate-verify-') as tmp:
        tmp=Path(tmp)
        with tarfile.open(archive) as t:
            for m in t.getmembers():
                rel=Path(m.name)
                if rel.is_absolute() or '..' in rel.parts or m.issym() or m.islnk():
                    raise ValueError('Entrada não permitida no pacote')
                dest=tmp/rel
                if m.isdir():dest.mkdir(parents=True,exist_ok=True)
                elif m.isfile():dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(t.extractfile(m).read())
        extracted=tmp/out.name
        # Verificação com biblioteca padrão (o PCAD não tem matplotlib); a reprodução a partir dos brutos
        # por job fica no pacote de dados (scripts/empacotar_dados_etapa3.py).
        cmd=[sys.executable,str(extracted/'scripts/verificar_pacote_etapa2.py'),'--root',str(extracted),'--out',str(tmp/'replay')]
        r=subprocess.run(cmd,capture_output=True,text=True)
        log=out.parent/(out.name+'-validation.log');log.write_text(r.stdout+'\n'+r.stderr)
        if r.returncode:raise SystemExit('Falha na verificação do pacote extraído; ver '+str(log))
        validation=json.loads((tmp/'replay/validation.json').read_text())
    result=dict(status='VALIDATED_CANDIDATE_READY_FOR_AUTHOR_REVIEW',archive=str(archive),sha256=sha(archive),bytes=archive.stat().st_size,
        source_commit=commit,archived_files=len(files)+1,analytical_validation=validation,
        human_review='PENDING',presentation_rehearsal='PENDING',moodle_submission='NOT_EXECUTED',
        formal_campaign_status=state['formal_campaign_status'],
        scope='Stage2 partial delivery; pilot P20 and the Stage3 formal campaign are included and separately identified')
    receipt=out.parent/(out.name+'-validation.json');receipt.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    (out.parent/'ultima-candidata-revisada.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['status','archive','sha256','bytes','source_commit','archived_files']},ensure_ascii=False,indent=2))


if __name__=='__main__':main()
