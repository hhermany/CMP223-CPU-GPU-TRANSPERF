#!/usr/bin/env python3
"""Cria o snapshot de execução de uma campanha v3 (piloto P20 ou confirmação) a partir do commit atual.

Copia fontes de medição v3, worker, rastreio, coletor, submetedor, estado, plano, liberação e,
se o plano usar, as janelas medidas; copia as validações de backend (mesmos SHA256 de fonte) e
grava source.json e CAMPANHA.json. Sem --plan/--release, monta o piloto P20 de 27/10.
Uso: preparar_snapshot_piloto_v3.py <repo> <destino-novo> [--plan P --release R]
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

BASE = ['benchmark/v3/gpu_transfer_benchmark.cu', 'benchmark/v3/gpu_transfer_benchmark_hip.cpp',
        'benchmark/v3/README.md', 'scripts/executar_piloto_v3.py', 'scripts/rastreio_piloto_v3.py',
        'scripts/coletar_campanha.py', 'scripts/submeter_piloto_v3.py', 'scripts/estado_piloto_v3.py',
        'scripts/hosts_auto.py', 'scripts/preflight_host.py']
P20_PLAN, P20_RELEASE = 'workflow/piloto-v3-p20-20261027.json', 'workflow/liberacao-piloto-p20-20261027.json'
FILES = BASE + [P20_PLAN, P20_RELEASE, 'workflow/janelas-v3-20261026.json']  # snapshot do piloto P20


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def files_for(repo, plan_rel, release_rel):
    plan = json.loads((repo/plan_rel).read_text())
    extra = [plan['walltime']['measured_source']] if plan['walltime'].get('measured_source') else []
    extra += plan.get('extra_files', [])
    if 'analysis/graficos_verificacao_job.R' in extra and 'entrega-e3/R/tema.R' not in extra:
        extra.append('entrega-e3/R/tema.R')   # R-012: os gráficos do job usam o tema comum do projeto
    return BASE + [plan_rel, release_rel] + extra, plan


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('repo'); p.add_argument('dest')
    p.add_argument('--plan', default=P20_PLAN); p.add_argument('--release', default=P20_RELEASE)
    p.add_argument('--hosts', help='nós escolhidos pelo autor, separados por vírgula (substitui "hosts" do plano)')
    p.add_argument('--particoes', help='partições escolhidas, separadas por vírgula (substitui "particoes" do plano)')
    a = p.parse_args()
    repo, dest = Path(a.repo).resolve(), Path(a.dest)
    files, plan = files_for(repo, a.plan, a.release)
    if subprocess.run(['git', '-C', str(repo), 'status', '--porcelain', '--'] + files, capture_output=True, text=True).stdout:
        raise SystemExit('Arquivos do snapshot com alterações não commitadas')
    dest.mkdir(parents=True, exist_ok=False)
    for rel in files:
        (dest/rel).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(repo/rel, dest/rel)
    # Hosts: descoberta do Slurm agora (sinfo), registrada no snapshot com hash; o plano só fixa o que quiser.
    sys.path.insert(0, str(dest/'scripts')); import hosts_auto
    descoberta = hosts_auto.descobrir()
    escolha = dict(hosts=a.hosts.split(',') if a.hosts else None, particoes=a.particoes.split(',') if a.particoes else None)
    if a.hosts or a.particoes:  # a escolha da linha de comando vale e fica registrada no hosts.json
        plan = dict(plan, hosts=escolha['hosts'], particoes=escolha['particoes'])
    plats = hosts_auto.plataformas(plan, descoberta)
    (dest/'hosts.json').write_text(json.dumps(dict(gerado_utc=datetime.now(timezone.utc).isoformat(), descoberta=descoberta,
                                                    escolha_linha_de_comando=escolha, plataformas=plats), indent=2, ensure_ascii=False) + '\n')
    files = files + ['hosts.json']
    validations = Path(plan.get('validation_snapshot') or plan['prior_jobs']['snapshot'])
    nos_validacao = set((plan.get('validation_nodes') or {}).values()) or {c['validation_node'] for c in plan['platforms'].values()}
    for backend in nos_validacao:
        shutil.copytree(validations/'validation'/('validation-' + backend), dest/'validation'/('validation-' + backend))
        v = json.loads((dest/'validation'/('validation-' + backend)/'result.json').read_text())
        src = 'gpu_transfer_benchmark.cu' if v['backend'] == 'cuda' else 'gpu_transfer_benchmark_hip.cpp'
        if v['source_sha256'] != sha(dest/'benchmark/v3'/src):
            raise SystemExit('Validação não corresponde ao fonte de medição: ' + backend)
    for d in ('logs', 'results', 'archives'):
        (dest/d).mkdir()
    git = lambda *x: subprocess.check_output(['git', '-C', str(repo), *x], text=True).strip()
    meta = dict(commit=git('rev-parse', 'HEAD'), branch=git('branch', '--show-current'), files={rel: sha(dest/rel) for rel in files})
    (dest/'source.json').write_text(json.dumps(meta, indent=2) + '\n')
    campaign_id = plan.get('campaign', 'CMP223-E3-P20')
    # Sementes distintas entre hosts: o passo entre grupos tem de passar do maior índice possível de cada host.
    passo = plan.get('seed_group_stride', 100)
    maior = {n: hosts_auto.indice_maximo(plan, n) for n in plats}
    if max(maior.values()) >= passo:
        raise SystemExit(f'seed_group_stride={passo} não separa os hosts: maior índice possível {max(maior.values())} ({maior})')
    campaign = dict(campaign=campaign_id, title=plan.get('title', 'Piloto P20 v3: variabilidade entre jobs por plataforma (Etapa 3)'),
        created_utc=datetime.now(timezone.utc).isoformat(), snapshot=str(dest), source_commit=meta['commit'],
        source_branch=meta['branch'], plan=a.plan, plan_sha256=meta['files'][a.plan], release=a.release,
        platforms=sorted(plats), hosts_fora_do_ar=descoberta['fora'], J_per_platform={n: hosts_auto.J_de(plan, n) for n in sorted(plats)}, N=plan['N'],
        prior_jobs=plan.get('prior_jobs'), registry=plan.get('registry', 'registro-p20.jsonl'),
        layout=dict(job_directory=f'results/<host>/{campaign_id}_<host>_i<NN>_job<SLURM_JOB_ID>_<inicio UTC>/',
            identification='IDENTIFICACAO.json em cada diretório de job', archive='archives/<host>/<nome do diretório>.tar.gz + .sha256',
            registry='uma linha JSON por job, inclusive falhas, com SHA256 do pacote e do CSV'))
    (dest/'CAMPANHA.json').write_text(json.dumps(campaign, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps(meta, indent=2))


if __name__ == '__main__':
    main()
