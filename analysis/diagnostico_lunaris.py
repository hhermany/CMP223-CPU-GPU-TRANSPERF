#!/usr/bin/env python3
"""Diagnóstico da alocação anômala do Lunaris (CMP223-E3-LUNDIAG), pela regra registrada no plano.

r_j = mediana, sobre pageable D2H com B de 256 KiB a 16 MiB (todos os K), da razão entre a mediana
do job na condição e a mediana dessas medianas entre os jobs. Job anômalo se r_j > 1,5. Proporção
com intervalo de Wilson de 95%. Diferenças antes/depois de contadores do /proc/vmstat e estado de
memória (meminfo, buddyinfo) entre jobs anômalos e normais, descritivas. A mesma regra é aplicada
aos 28 jobs formais do Lunaris como referência.

Desvio registrado em 02/11/2026 (docs/historico/DESVIO-DIAGNOSTICO-LUNARIS-20261102.md), com 4 de 40 jobs coletados e
nenhum anômalo: a regra principal dá r_j = 1,26 ao job formal 833832, que motivou o diagnóstico (o plano
supunha r_j ≈ 2), porque o efeito só aparece em 7 das 16 condições, as de cópias individuais (B/K) de
256 KiB ou menos. A regra principal é mantida e relatada; acrescenta-se a secundária, calibrada só nos
dados formais: n_j = número de condições do recorte com razão > 1,5; job anômalo se n_j ≥ 2. Também se
tabela, por job, a razão mediana por tamanho de cada cópia B/K.
Uso: diagnostico_lunaris.py --diag <snapshot> --formal <medias-por-job-formal.csv> --out <dir>
"""
import argparse
import csv
import json
from pathlib import Path
import statistics as st
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum_campanha import medias_job, membros, registro, wilson  # noqa: E402

ALVO = lambda c: c[1] == 'pageable' and c[2] == 'D2H' and 262144 <= c[0] <= 16777216
VMSTAT = ['compact_stall', 'compact_fail', 'compact_success', 'compact_migrate_scanned', 'thp_fault_alloc', 'thp_fault_fallback',
          'thp_collapse_alloc', 'pgfault', 'pgmajfault', 'numa_hit', 'numa_miss', 'numa_foreign', 'numa_local', 'numa_other',
          'pgmigrate_success', 'pgscan_kswapd', 'pgsteal_kswapd', 'allocstall_normal', 'pgalloc_normal', 'pgfree']


def razoes(jobs):
    """jobs: lista de dicts condição -> mediana do job. Devolve, por job, dict condição do recorte -> razão."""
    conds = sorted(c for c in jobs[0] if ALVO(c))
    ref = {c: st.median(j[c] for j in jobs) for c in conds}
    return [{c: j[c] / ref[c] for c in conds} for j in jobs]


def r_j(jobs):
    """Regra principal (plano): mediana das razões do recorte."""
    return [st.median(r.values()) for r in razoes(jobs)]


def n_j(jobs):
    """Regra secundária (desvio de 02/11/2026): número de condições do recorte com razão > 1,5."""
    return [sum(v > 1.5 for v in r.values()) for r in razoes(jobs)]


def por_copia(jobs):
    """Razão mediana por tamanho de cada cópia B/K, por job."""
    out = []
    for r in razoes(jobs):
        g = {}
        for c, v in r.items():
            g.setdefault(c[0] // c[3], []).append(v)
        out.append({b: st.median(v) for b, v in sorted(g.items())})
    return out


def parse_kv(text, sep=None):
    out = {}
    for line in text.splitlines():
        parts = line.replace(':', ' ').split()
        if len(parts) >= 2:
            try:
                out[parts[0]] = int(parts[1])
            except ValueError:
                pass
    return out


def buddy_high(text):
    """Páginas livres em blocos de ordem ≥ 9 (2 MiB), somadas sobre zonas e nós: proxy de fragmentação."""
    total = 0
    for line in text.splitlines():
        cols = line.split()
        if 'zone' in cols:
            counts = [int(x) for x in cols[cols.index('zone') + 2:]]
            total += sum(n * 2 ** o for o, n in enumerate(counts) if o >= 9)
    return total


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--diag', type=Path, required=True); a.add_argument('--formal', type=Path, required=True); a.add_argument('--out', type=Path, required=True)
    a = a.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    reg = sorted((e for e in registro(a.diag) if e['status'] == 'COMPLETO'), key=lambda e: e['started_utc'])
    meds = [{c: v[1] for c, v in medias_job(a.diag, e).items()} for e in reg]
    rs = r_j(meds); anom = [r > 1.5 for r in rs]
    lo, hi = wilson(sum(anom), len(anom))
    ns = n_j(meds); anom2 = [n >= 2 for n in ns]
    lo2, hi2 = wilson(sum(anom2), len(anom2))
    rmax = [max(r.values()) for r in razoes(meds)]
    linhas = []
    for e, r, an, n, an2, rm in zip(reg, rs, anom, ns, anom2, rmax):
        m = membros(a.diag, e, ['/diag-before.json', '/diag-after.json'])
        b = json.loads(m['/diag-before.json']); f = json.loads(m['/diag-after.json'])
        vb, vf = parse_kv(b['files']['/proc/vmstat']), parse_kv(f['files']['/proc/vmstat'])
        mb = parse_kv(b['files']['/proc/meminfo'])
        linha = dict(job=e['slurm_job_id'], index=e['index'], started_utc=e['started_utc'], r_j=r, anomalo=int(an),
                     n_j=n, anomalo_secundaria=int(an2), razao_max=rm,
                     memfree_kb_antes=mb.get('MemFree'), cached_kb_antes=mb.get('Cached'),
                     livre_ordem9_paginas_antes=buddy_high(b['files']['/proc/buddyinfo']),
                     thp_enabled=b['files']['/sys/kernel/mm/transparent_hugepage/enabled'].strip())
        for k in VMSTAT:
            linha['delta_' + k] = (vf.get(k, 0) - vb.get(k, 0)) if k in vb else None
        linhas.append(linha)
    with open(a.out/'diagnostico-jobs.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
    form = {}
    for row in csv.DictReader(open(a.formal)):
        if row['node'] == 'lunaris':
            form.setdefault((row['job'], row['started_utc']), {})[(int(row['bytes']), row['memory'], row['direction'], int(row['k']))] = float(row['median_ms'])
    fjobs = [v for _, v in sorted(form.items(), key=lambda x: x[0][1])]
    rf = r_j(fjobs); nf = n_j(fjobs)
    fids = [k[0] for k, _ in sorted(form.items(), key=lambda x: x[0][1])]
    with open(a.out/'diagnostico-por-tamanho-copia.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['origem', 'job', 'copia_bytes', 'razao_mediana'])
        for origem, ids, js in [('diagnostico', [e['slurm_job_id'] for e in reg], meds), ('formal', fids, fjobs)]:
            for jid, d in zip(ids, por_copia(js)):
                for b, v in d.items():
                    w.writerow([origem, jid, b, v])
    resumo = dict(jobs=len(rs), anomalos=sum(anom), proporcao=sum(anom) / len(anom), wilson95=[lo, hi], r_j_max=max(rs),
                  r_j_mediana=st.median(rs), formal_jobs=len(rf), formal_anomalos=sum(r > 1.5 for r in rf), formal_r_j_max=max(rf),
                  secundaria=dict(regra='n_j >= 2 condicoes do recorte com razao > 1,5', anomalos=sum(anom2),
                                  proporcao=sum(anom2) / len(anom2), wilson95=[lo2, hi2], n_j_max=max(ns), razao_max=max(rmax),
                                  formal_anomalos=sum(n >= 2 for n in nf),
                                  formal_jobs_anomalos=[j for j, n in zip(fids, nf) if n >= 2]),
                  comparacao={})
    for k in ['memfree_kb_antes', 'cached_kb_antes', 'livre_ordem9_paginas_antes'] + ['delta_' + v for v in VMSTAT]:
        # anômalo por qualquer das duas regras
        an_v = [l[k] for l in linhas if (l['anomalo'] or l['anomalo_secundaria']) and l[k] is not None]
        no_v = [l[k] for l in linhas if not (l['anomalo'] or l['anomalo_secundaria']) and l[k] is not None]
        if no_v:
            resumo['comparacao'][k] = dict(normais_mediana=st.median(no_v), normais_min=min(no_v), normais_max=max(no_v),
                                          anomalos=an_v)
    (a.out/'diagnostico-resumo.json').write_text(json.dumps(resumo, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({k: resumo[k] for k in resumo if k != 'comparacao'}, ensure_ascii=False))


if __name__ == '__main__':
    main()
