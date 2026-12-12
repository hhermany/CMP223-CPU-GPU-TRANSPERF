#!/usr/bin/env python3
"""Tabela de ferramentas e versões do relatório, lida dos registros (nenhuma versão digitada à mão).

Medição: de TODOS os jobs completos da campanha, o compilador (nvcc/hipcc, com a versão do toolkit), o compilador do
host passado ao nvcc (-ccbin), as opções de compilação, o núcleo Linux e a glibc; se um host usou mais de uma versão,
todas aparecem. Análise: as versões do pack Guix (manifesto interno do perfil) e o commit do canal que o construiu.
Execução e texto: Slurm, Git e Python lidos no próprio build; a versão do acmart, do .cls do relatório.
Uso: tabela_ferramentas.py --formal <campanha> --pack <dir do pack> --cls <acmart.cls> --tex <saída.tex> --csv <saída.csv>
"""
import argparse
import csv
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum_campanha import membros, registro  # noqa: E402

ORDEM = ['beagle', 'draco3', 'blaise', 'cidia', 'hype5', 'saude', 'grace2', 'lunaris', 'poti2', 'sirius', 'tupi4']
PACOTES = ['r', 'r-dplyr', 'r-tidyr', 'r-readr', 'r-purrr', 'r-ggplot2', 'r-rmarkdown', 'r-knitr', 'pandoc']


def cap(h):
    return h[:1].upper() + h[1:]


def do_job(f):
    """Versões de um job a partir dos arquivos do pacote (dicionário sufixo -> texto)."""
    nvcc = re.search(r'release\s+([0-9.]+)', f.get('/nvcc_version.txt', ''))
    rocm = re.search(r'/opt/rocm-([0-9.]+)', f.get('/hipcc_version.txt', ''))
    clang = re.search(r'AMD clang version\s+([0-9]+)', f.get('/hipcc_version.txt', ''))
    cmd = json.loads(f['/compile.command.json'])['command']
    ccbin = cmd[cmd.index('-ccbin') + 1].rsplit('/', 1)[-1] if '-ccbin' in cmd else ''
    opcoes = ' '.join(c for c in cmd if c.startswith('-') and c not in ('-o', '-ccbin'))
    plat = json.loads(f['/manifest.json']).get('platform_visible', {})
    kern = re.match(r'(\d+\.\d+)', plat.get('kernel', ''))
    glibc = re.search(r'glibc([0-9.]+)', plat.get('os', ''))
    return dict(compilador=('nvcc' if nvcc else 'hipcc'), versao=(nvcc.group(1) if nvcc else (rocm.group(1) if rocm else '')),
                clang=(clang.group(1) if clang else ''), ccbin=ccbin, opcoes=opcoes, kernel=kern.group(1) if kern else '',
                arq=plat.get('architecture', ''), glibc=glibc.group(1) if glibc else '', python=plat.get('python', ''))


def versoes_pack(pack):
    man = (pack / 'profile-manifest-interno.scm').read_text()
    v = {}
    for p in PACOTES:
        m = re.search(r'\("' + re.escape(p) + r'"\s*\n?\s*"([^"]+)"', man)
        v[p] = m.group(1) if m else ''
    canal = re.search(r'\(commit\s*\n?\s*"([0-9a-f]{40})"', (pack / 'bootstrap-channels.scm').read_text())
    v['guix'] = canal.group(1)[:7] if canal else ''
    return v


def saida(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ''


def junta(por_valor):
    """{valor: [hosts]} -> '11.8 (Draco3, Hype5); 12.3 (...)', em ordem crescente de versão."""
    chave = lambda s: [int(x) for x in re.findall(r'\d+', s)]
    return '; '.join(f'{v} ({", ".join(cap(h) for h in hs)})' for v, hs in sorted(por_valor.items(), key=lambda kv: chave(kv[0])))


def junta_demais(por_valor):
    """Como junta(), mas o valor com mais hosts aparece como '(demais)' quando há outros valores."""
    if len(por_valor) < 2:
        return ', '.join(por_valor)
    maior = max(por_valor, key=lambda v: len(por_valor[v]))
    chave = lambda s: [int(x) for x in re.findall(r'\d+', s)]
    return '; '.join(f'{v} (' + ('demais' if v == maior else ', '.join(cap(h) for h in hs)) + ')'
                     for v, hs in sorted(por_valor.items(), key=lambda kv: chave(kv[0])))


def tex(s):
    return s.replace('_', r'\_').replace('&', r'\&')


def main():
    a = argparse.ArgumentParser(description=__doc__)
    for o in ('--formal', '--pack', '--cls', '--tex', '--csv'):
        a.add_argument(o, type=Path, required=True)
    a = a.parse_args()
    reg = [e for e in registro(a.formal) if e['status'] == 'COMPLETO']
    sufixos = ['/nvcc_version.txt', '/hipcc_version.txt', '/compile.command.json', '/manifest.json']
    por_host = defaultdict(lambda: defaultdict(set)); njobs = defaultdict(int)
    for e in reg:
        f = {k: v.decode(errors='replace') for k, v in membros(a.formal, e, sufixos).items()}
        for k, v in do_job(f).items():
            por_host[e['node']][k].add(v)
        njobs[e['node']] += 1
    hosts = [h for h in ORDEM if h in por_host]

    def agrupa(campo, filtro=lambda h: True, fmt=lambda v: v):
        g = defaultdict(list)
        for h in hosts:
            if filtro(h):
                for v in sorted(por_host[h][campo]):
                    g[fmt(v)].append(h)
        return g

    cuda = lambda h: 'nvcc' in por_host[h]['compilador']
    hip = lambda h: 'hipcc' in por_host[h]['compilador']
    ccbin = sorted({v for h in hosts if cuda(h) for v in por_host[h]['ccbin']})
    opcoes = sorted({v for h in hosts for v in por_host[h]['opcoes']})
    clang = agrupa('clang', hip, lambda v: f'AMD clang {v}')
    glibc = sorted({v for h in hosts for v in por_host[h]['glibc']})
    arq = agrupa('arq')
    pk = versoes_pack(a.pack)
    slurm = re.sub(r'^slurm\s+', '', saida(['sinfo', '--version']) or saida(['srun', '--version']))
    git = re.sub(r'^git version\s+', '', saida(['git', '--version']))
    acm = re.search(r'v(\d+\.\d+) Typesetting', a.cls.read_text(errors='replace'))
    maior_arq = max(arq, key=lambda v: len(arq[v]))
    so_arq = ', '.join(f'{v} no {", ".join(cap(h) for h in hs)}' for v, hs in arq.items() if v != maior_arq) or maior_arq
    clangs = sorted({v for h in hosts if hip(h) for v in por_host[h]['clang']}, key=int)
    linhas = [
        ('Medição', 'CUDA (nvcc)', junta(agrupa('versao', cuda)), f'benchmark NVIDIA; host: {", ".join(ccbin)}'),
        ('Medição', 'HIP (hipcc)', 'ROCm ' + junta(agrupa('versao', hip)), f'benchmark AMD; clang {" e ".join(clangs)}'),
        ('Medição', 'Compilação', ' | '.join(opcoes), 'iguais em todos os jobs'),
        ('Medição', 'Linux', junta_demais(agrupa('kernel')) + f'; glibc {", ".join(glibc)}', f'Debian; {so_arq}'),
        ('Execução', 'Slurm', slurm, 'jobs de medição e de análise'),
        ('Análise', 'Guix (canal)', f'commit {pk["guix"]}', 'pack igual em qualquer nó'),
        ('Análise', 'R', pk['r'], 'sumários, figuras, modelo'),
        ('Análise', 'tidyverse', f'dplyr {pk["r-dplyr"]}, tidyr {pk["r-tidyr"]}, readr {pk["r-readr"]}, purrr {pk["r-purrr"]}, ggplot2 {pk["r-ggplot2"]}',
         'dados e gráficos'),
        ('Análise', 'Caderno', f'rmarkdown {pk["r-rmarkdown"]}, knitr {pk["r-knitr"]}, pandoc {pk["pandoc"]}', 'código, resultado e texto'),
        ('Análise', 'Python 3', f'{junta_demais(agrupa("python"))}; build: {sys.version.split()[0]}',
         'workload e verificação'),
        ('Registro', 'Git', git, 'código, planos e texto'),
        ('Registro', 'acmart (LaTeX)', acm.group(1) if acm else '', 'template do relatório'),
    ]
    a.csv.parent.mkdir(parents=True, exist_ok=True)
    with open(a.csv, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['fase', 'ferramenta', 'versao', 'papel'])
        w.writerows(linhas)
    out = ['% Gerado por analysis/tabela_ferramentas.py a partir dos registros de todos os jobs completos da campanha e do pack Guix. Não editar à mão.',
           r'\begin{tabular}{@{}>{\raggedright\arraybackslash}p{0.15\linewidth}>{\raggedright\arraybackslash}p{0.53\linewidth}>{\raggedright\arraybackslash}p{0.28\linewidth}@{}}',
           r'\toprule', r'Ferramenta & Versão & Papel \\ \midrule']
    fase_ant = None
    for fase, ferr, ver, papel in linhas:   # um bloco por fase (medição, execução, análise, registro)
        if fase_ant and fase != fase_ant:
            out.append(r'\addlinespace[2pt]')
        out.append(f'{tex(ferr)} & {tex(ver)} & {tex(papel)} \\\\')
        fase_ant = fase
    out += [r'\bottomrule', r'\end{tabular}']
    a.tex.write_text('\n'.join(out) + '\n', encoding='utf-8')
    vazios = [l[1] for l in linhas if not l[2]]
    print('FERRAMENTAS_OK' if not vazios else f'FERRAMENTAS_INCOMPLETA {vazios}', sum(njobs.values()), 'jobs')


if __name__ == '__main__':
    main()
