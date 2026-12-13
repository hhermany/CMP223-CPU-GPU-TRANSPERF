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
    def por_versao(campo, filtro=lambda h: True):
        """[(versão, 'Host1, Host2'), ...] em ordem crescente de versão; o grupo maior vira 'demais' se houver outros."""
        g = agrupa(campo, filtro)
        chave = lambda s: [int(x) for x in re.findall(r'\d+', s)]
        maior = max(g, key=lambda v: len(g[v])) if len(g) > 1 else None
        return [(v, 'demais' if v == maior and len(g[v]) > 5 else ', '.join(cap(h) for h in hs))
                for v, hs in sorted(g.items(), key=lambda kv: chave(kv[0]))]
    clang_por_rocm = {}
    for h in hosts:
        if hip(h):
            for v in por_host[h]['versao']:
                clang_por_rocm[v] = sorted(por_host[h]['clang'])
    # Uma linha por versão (autor, 12/12): a ferramenta e o papel só na 1ª linha de cada ferramenta.
    linhas = []   # (fase, ferramenta, versão, onde, papel)
    for n, (v, onde) in enumerate(por_versao('versao', cuda)):
        linhas.append(('Medição', 'CUDA (nvcc)' if n == 0 else '', v, onde, f'benchmark NVIDIA ({", ".join(ccbin)})' if n == 0 else ''))
    for n, (v, onde) in enumerate(por_versao('versao', hip)):
        linhas.append(('Medição', 'HIP (hipcc)' if n == 0 else '', f'ROCm {v} (AMD clang {", ".join(clang_por_rocm.get(v, []))})', onde,
                       'benchmark AMD' if n == 0 else ''))
    linhas.append(('Medição', 'Opções de compilação', ' '.join(opcoes), 'todos', 'iguais em todos os jobs'))
    for n, (v, onde) in enumerate(por_versao('kernel')):
        linhas.append(('Medição', 'Linux' if n == 0 else '', v, onde + (f' ({so_arq})' if onde == 'demais' else ''), f'Debian, glibc {", ".join(glibc)}' if n == 0 else ''))
    for n, (v, onde) in enumerate(por_versao('python')):
        linhas.append(('Medição', 'Python 3' if n == 0 else '', v, onde, 'workload e verificação no nó' if n == 0 else ''))
    linhas += [
        ('Análise', 'Slurm', slurm, 'nó do build', 'jobs de medição e de análise'),
        ('Análise', 'Guix (canal)', f'commit {pk["guix"]}', 'pack de análise', 'igual em qualquer nó'),
        ('Análise', 'R', pk['r'], 'pack de análise', 'sumários, figuras, modelo'),
        ('Análise', 'dplyr, tidyr', f'{pk["r-dplyr"]}, {pk["r-tidyr"]}', 'pack de análise', 'manipulação dos dados'),
        ('Análise', 'readr, purrr', f'{pk["r-readr"]}, {pk["r-purrr"]}', 'pack de análise', 'leitura e ajustes em série'),
        ('Análise', 'ggplot2', pk['r-ggplot2'], 'pack de análise', 'gráficos'),
        ('Análise', 'rmarkdown, knitr', f'{pk["r-rmarkdown"]}, {pk["r-knitr"]}', 'pack de análise', 'caderno do experimento'),
        ('Análise', 'pandoc', pk['pandoc'], 'pack de análise', 'conversão do caderno'),
        ('Análise', 'Python 3', sys.version.split()[0], 'nó do build', 'verificação, tabelas, auditoria'),
        ('Registro', 'Git', git, 'repositório', 'código, planos, dados e texto'),
        ('Registro', 'acmart (LaTeX)', acm.group(1) if acm else '', 'relatório', 'template ACM'),
    ]
    a.csv.parent.mkdir(parents=True, exist_ok=True)
    with open(a.csv, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['fase', 'ferramenta', 'versao', 'onde', 'papel'])
        w.writerows(linhas)
    nomes = {'Medição': 'Medição (em cada job, no nó)', 'Análise': 'Análise (build no Slurm)', 'Registro': 'Registro'}
    out = ['% Gerado por analysis/tabela_ferramentas.py a partir dos registros de todos os jobs completos da campanha e do pack Guix. Não editar à mão.',
           r'\begin{tabular}{@{}>{\raggedright\arraybackslash}p{0.19\linewidth}>{\raggedright\arraybackslash}p{0.23\linewidth}>{\raggedright\arraybackslash}p{0.26\linewidth}>{\raggedright\arraybackslash}p{0.26\linewidth}@{}}',
           r'\toprule', r'Ferramenta & Versão & Onde & Papel \\']
    fase_ant = None
    for fase, ferr, ver, onde, papel in linhas:
        if fase != fase_ant:
            out.append(r'\midrule' if fase_ant is None else r'\midrule')
            out.append(r'\multicolumn{4}{@{}l}{\textit{' + nomes[fase] + r'}} \\')
        elif ferr and fase == 'Medição':
            out.append(r'\addlinespace[2pt]')
        out.append(f'{tex(ferr)} & {tex(ver)} & {tex(onde)} & {tex(papel)} \\\\')
        fase_ant = fase
    out += [r'\bottomrule', r'\end{tabular}']
    a.tex.write_text('\n'.join(out) + '\n', encoding='utf-8')
    vazios = [l[1] for l in linhas if l[1] and not l[2]]
    print('FERRAMENTAS_OK' if not vazios else f'FERRAMENTAS_INCOMPLETA {vazios}', sum(njobs.values()), 'jobs')


if __name__ == '__main__':
    main()
