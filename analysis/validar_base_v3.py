#!/usr/bin/env python3
"""Reconstitui grade, efeitos pareados e diagnósticos sem alterar a amostra v3.

Unidade externa: média de N30 janelas de uma condição/job. ICs individuais
exploratórios e condicionais; esta análise não escolhe parada nem libera jobs.
"""
import argparse
import csv
import hashlib
import itertools
import json
import math
import inspect
from pathlib import Path
import statistics
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from dimensionar_v3 import qt, needed
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from analisar_contexto_pcie import observed_link, payload_capacity

SIZES = [1024 * 4**i for i in range(10)]
GRID = set(itertools.product(SIZES, ('pageable', 'pinned'), ('H2D', 'D2H'), (1, 4, 16, 64)))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def interval(values):
    mean = statistics.mean(values)
    half = qt(.975, len(values)-1) * statistics.stdev(values) / math.sqrt(len(values))
    return mean, half


def correlation(x, y):
    return float(np.corrcoef(x, y)[0, 1]) if np.std(x) > 0 and np.std(y) > 0 else None


def save_csv(path, rows):
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader(); w.writerows(rows)


def load(inputs):
    jobs = []; indices = set(); seeds = set()
    for f in sorted(inputs.glob('results/*/job-*/result.json')):
        meta = json.loads(f.read_text()); path = inputs / meta['csv']; campaign = path.parent
        manifest = json.loads((campaign / 'manifest.json').read_text())
        if meta['protocol'] != 'completion-sync-v3-integrity' or meta['N'] != 30:
            raise ValueError('Different protocol or N: ' + str(f))
        if meta['status'] != 'CALIBRATION_COMPLETE_REVIEW_PENDING' or sha(path) != meta['csv_sha256']:
            raise ValueError('Status/hash mismatch: ' + str(f))
        stderr = (campaign / 'benchmark.stderr').read_text()
        if 'protocol=completion-sync-v3-integrity\n' not in stderr or 'benchmark_status=PASS\n' not in stderr:
            raise ValueError('Executed-binary protocol/PASS missing')
        source = list(campaign.glob('benchmark_source.*'))
        if len(source) != 1 or sha(source[0]) != meta['source_sha256']:
            raise ValueError('Preserved source mismatch')
        p = manifest['parameters']
        if p['repetitions'] != 30 or p['warmup'] != 5 or set(p['sizes_bytes']) != set(SIZES) or set(p['k_levels']) != {1,4,16,64} or set(p['memory_modes']) != {'pageable','pinned'}:
            raise ValueError('Manifest parameters mismatch')
        if (meta['node'], meta['index']) in indices or (meta['node'], p['seed']) in seeds:
            raise ValueError('Repeated index/seed within platform')
        indices.add((meta['node'], meta['index'])); seeds.add((meta['node'], p['seed']))
        with path.open() as stream: rows = list(csv.DictReader(stream))
        groups = {c: [] for c in GRID}; by_rep = {rep: set() for rep in range(1,31)}
        if len(rows) != 4800: raise ValueError('Incomplete row count')
        max_rate_error = 0.
        for position, r in enumerate(rows):
            c = (int(r['bytes']), r['host_memory'], r['direction'], int(r['k']))
            rep, order, value = int(r['repetition']), int(r['condition_order']), float(r['elapsed_ms'])
            if c not in GRID or rep != position // 160 + 1 or order != position % 160 + 1 or c in by_rep[rep]:
                raise ValueError('Grade/repetition/order/duplicate mismatch')
            if r['integrity_status'] != 'PASS' or r['operation_status'] != 'OK' or not math.isfinite(value) or value <= 0:
                raise ValueError('Invalid observation')
            expected_rate = c[0] / (value * 1e6)
            # Both CSV columns have six decimal places; account for time rounding.
            rate_error = abs(float(r['GBps']) - expected_rate)
            tolerance = 0.00000051 + c[0] * 0.00000051 / (1e6 * value * max(value-0.00000051, 1e-12))
            if rate_error > tolerance: raise ValueError('Rate inconsistent with rounded latency')
            max_rate_error = max(max_rate_error, rate_error)
            by_rep[rep].add(c); groups[c].append(value)
        if any(value != GRID for value in by_rep.values()): raise ValueError('Incomplete factorial repetition')
        bus = rows[0]['pci_bus_id']; link = observed_link(campaign, manifest, bus)
        command = manifest['commands'][0]
        from datetime import datetime
        duration = (datetime.fromisoformat(command['finished_utc']) - datetime.fromisoformat(command['started_utc'])).total_seconds()
        jobs.append(dict(meta=meta, manifest=manifest, path=path, groups=groups,
                         start=command['started_utc'], duration=duration,
                         means={c: statistics.mean(v) for c,v in groups.items()}, link=link,
                         capacity=payload_capacity(link.get('current_link_speed'), link.get('current_link_width')),
                         stale_manifest='completion-sync-v2' in manifest['fixed_condition']['timed_operation'],
                         max_rate_error=max_rate_error))
    if not jobs: raise ValueError('No complete inputs')
    for node in {j['meta']['node'] for j in jobs}:
        sample = [j for j in jobs if j['meta']['node'] == node]
        if len(sample) < 2 or len({j['meta']['source_sha256'] for j in sample}) != 1:
            raise ValueError('Need comparable source and >=2 jobs/platform')
    return sorted(jobs, key=lambda j: (j['meta']['node'], j['start']))


def analyse(jobs, out):
    conditions = []; contrasts = []; sequence = []; job_rows = []; summaries = []; prefix_rows = []
    for j in jobs:
        for c, x in sorted(j['groups'].items()):
            sequence.append(dict(node=j['meta']['node'], job_id=j['meta']['job_id'], bytes=c[0], memory=c[1], direction=c[2], k=c[3],
                                 first10_mean_ms=statistics.mean(x[:10]), last10_mean_ms=statistics.mean(x[-10:]),
                                 last10_over_first10=statistics.mean(x[-10:])/statistics.mean(x[:10]),
                                 lag1_repetition_correlation=correlation(x[:-1],x[1:]),
                                 min_ms=min(x), max_ms=max(x), cv_within=statistics.stdev(x)/statistics.mean(x)))
        job_rows.append(dict(node=j['meta']['node'],job_id=j['meta']['job_id'],index=j['meta']['index'],start_utc=j['start'],
                             seed=j['manifest']['parameters']['seed'],N=30,rows=4800,
                             benchmark_process_seconds=j['duration'],csv_sha256=j['meta']['csv_sha256'],
                             source_sha256=j['meta']['source_sha256'],stale_manifest_v2_label=j['stale_manifest'],
                             bus=j['link'].get('bus_id',''),snapshot_payload_ceiling_GBps=j['capacity'],
                             snapshot_link_source=j['link'].get('source','unavailable')))
    for node in sorted({j['meta']['node'] for j in jobs}):
        sample=[j for j in jobs if j['meta']['node']==node]; J=len(sample); local=[]
        capacities={j['capacity'] for j in sample}
        capacity=next(iter(capacities)) if len(capacities)==1 and None not in capacities else None
        for c in sorted(GRID):
            x=[j['means'][c] for j in sample]; mean,h=interval(x)
            row=dict(node=node,bytes=c[0],memory=c[1],direction=c[2],k=c[3],J=J,N=30,
                     mean_ms=mean,half95_ms=h,lower95_ms=mean-h,upper95_ms=mean+h,
                     relative_halfwidth=h/mean,bandwidth_from_mean_GBps=c[0]/mean/1e6,
                     bw_lower95_GBps=c[0]/(mean+h)/1e6,
                     bw_upper95_GBps=c[0]/(mean-h)/1e6 if mean>h else None,
                     snapshot_payload_ceiling_GBps=capacity,
                     eta_context_percent=100*c[0]/mean/1e6/capacity if capacity else None,
                     lag1_job_correlation=correlation(x[:-1],x[1:]) if J>=4 else None,
                     last_job_over_first_job=x[-1]/x[0])
            conditions.append(row);local.append(row)
        for B,D,K in itertools.product(SIZES,('H2D','D2H'),(1,4,16,64)):
            x=[j['means'][(B,'pinned',D,K)]-j['means'][(B,'pageable',D,K)] for j in sample]
            mean,h=interval(x)
            contrasts.append(dict(node=node,contrast='pinned_minus_pageable',bytes=B,memory='paired',direction=D,k=K,J=J,N=30,
                                  mean_difference_ms=mean,half95_ms=h,lower95_ms=mean-h,upper95_ms=mean+h))
        for B,M,D,K in itertools.product(SIZES,('pageable','pinned'),('H2D','D2H'),(4,16,64)):
            x=[j['means'][(B,M,D,K)]-j['means'][(B,M,D,1)] for j in sample];mean,h=interval(x)
            contrasts.append(dict(node=node,contrast='K_minus_K1',bytes=B,memory=M,direction=D,k=K,J=J,N=30,
                                  mean_difference_ms=mean,half95_ms=h,lower95_ms=mean-h,upper95_ms=mean+h))
        for n in (1,5,10,20,30):
            projections=[]
            for c in sorted(GRID):
                values=[statistics.mean(j['groups'][c][:n]) for j in sample]
                projections.append(needed(statistics.stdev(values)/statistics.mean(values)))
            prefix_rows.append(dict(node=node,N_prefix=n,J_pilot=J,
                                    plugin_J_max=max(projections) if all(x is not None for x in projections) else None,
                                    interpretation='same jobs, exploratory prefixes; no independent validation or optimized formal N'))
        worst=max(local,key=lambda r:r['relative_halfwidth'])
        contrasts_node=[r for r in contrasts if r['node']==node]
        summaries.append(dict(node=node,J=J,N=30,conditions=160,within_5pct=sum(r['relative_halfwidth']<=.05 for r in local),
                              worst_relative_halfwidth=worst['relative_halfwidth'],worst_condition=[worst[k] for k in ('bytes','memory','direction','k')],
                              pinned_lower_mean=sum(r['mean_difference_ms']<0 for r in contrasts_node if r['contrast']=='pinned_minus_pageable'),
                              K_slower_mean=sum(r['mean_difference_ms']>0 for r in contrasts_node if r['contrast']=='K_minus_K1'),
                              start_utc=sample[0]['start'],last_start_utc=sample[-1]['start']))
    for name,rows in [('conditions',conditions),('contrasts',contrasts),('sequence',sequence),('jobs',job_rows),('prefix-sensitivity',prefix_rows)]:
        save_csv(out/(name+'.csv'),rows)
    return conditions,contrasts,sequence,summaries


def figures(jobs, conditions, contrasts, out):
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':180})
    selected='cidia'  # Most completed v3 jobs in this frozen cohort, not selected by performance.
    J=sum(j['meta']['node']==selected for j in jobs)
    colors={'pageable':'#17669c','pinned':'#b52828'}
    for bandwidth in (False,True):
        fig,axes=plt.subplots(2,2,figsize=(11,7),sharex=True)
        for ax,(D,K) in zip(axes.flat,itertools.product(('H2D','D2H'),(1,64))):
            for M in ('pageable','pinned'):
                rows=sorted((r for r in conditions if r['node']==selected and r['direction']==D and r['k']==K and r['memory']==M),key=lambda r:r['bytes'])
                x=np.array([r['bytes'] for r in rows])/1024
                if bandwidth:
                    y=np.array([r['bandwidth_from_mean_GBps'] for r in rows]);lo=np.array([r['bw_lower95_GBps'] for r in rows]);hi=np.array([r['bw_upper95_GBps'] for r in rows])
                else:
                    y=np.array([r['mean_ms'] for r in rows]);lo=np.array([r['lower95_ms'] for r in rows]);hi=np.array([r['upper95_ms'] for r in rows])
                ax.errorbar(x,y,yerr=[y-lo,hi-y],color=colors[M],label=M,marker='o' if M=='pageable' else '^',
                            linestyle='-' if M=='pageable' else '--',markersize=4,capsize=2)
            ax.set(xscale='log',yscale='log',title=f'{D}, K={K}',ylabel='B / média de latência (GB/s)' if bandwidth else 'Latência média (ms)')
            ax.grid(alpha=.2);ax.legend(frameon=False)
        for ax in axes[-1]:ax.set_xlabel('B total (KiB), escala log')
        fig.suptitle(f'Cidia / RTX 2080 Ti · v3 · J{J} × N30 · IC95% individual entre médias de jobs\nEscalas log para a faixa de volumes; banda é transformação da mesma latência',fontsize=12)
        fig.tight_layout(rect=(0,0,1,.9));fig.savefig(out/('banda-cidia.png' if bandwidth else 'latencia-cidia.png'));plt.close(fig)
    sample=[j for j in jobs if j['meta']['node']==selected]
    target=(1024,'pageable','D2H',1) # Worst conditional precision in the prior frozen-cohort review.
    values=np.array([j['groups'][target] for j in sample]); jobmeans=values.mean(axis=1)
    fig,axes=plt.subplots(2,2,figsize=(11,7))
    pool=values.flatten()*1000
    for rule,style in [('fd','-'),('sturges','--')]:
        edges=np.histogram_bin_edges(pool,bins=rule)
        axes[0,0].hist(pool,bins=edges,weights=np.ones(len(pool))/len(pool),histtype='step',linestyle=style,label=rule)
    axes[0,0].set(xlabel='Latência observada (µs)',ylabel='Massa por classe (0–1)',ylim=(0,1));axes[0,0].legend(frameon=False)
    axes[0,1].step(np.sort(pool),np.arange(1,len(pool)+1)/len(pool),where='post');axes[0,1].set(xlabel='Latência observada (µs)',ylabel='ECDF',ylim=(0,1))
    axes[1,0].plot(range(1,len(sample)+1),jobmeans*1000,'o-');axes[1,0].set(xlabel='Job em ordem de início (não tempo contínuo)',ylabel='Média das N30 (µs)')
    # Show the largest within-job CV explicitly; selection is diagnostic/post hoc.
    extreme_index=max(range(len(sample)),key=lambda i:statistics.stdev(values[i])/statistics.mean(values[i]))
    for index in sorted({0,extreme_index}):
        axes[1,1].plot(range(1,31),values[index]*1000,'o-',markersize=3,label='job '+sample[index]['meta']['job_id'])
    axes[1,1].set(xlabel='Repetição na grade intercalada',ylabel='Latência (µs)');axes[1,1].legend(frameon=False)
    fig.suptitle(f'Cidia · 1 KiB / pageable / D2H / K1 · diagnóstico escolhido após a coleta\n{30*J} observações preservadas; histograma agregado não fornece {30*J} réplicas entre jobs',fontsize=12)
    fig.tight_layout(rect=(0,0,1,.9));fig.savefig(out/'diagnostico-cidia.png');plt.close(fig)


def notebook(jobs, conditions, contrasts, summaries, out):
    source=inspect.getsource(interval)
    cidia=[j for j in jobs if j['meta']['node']=='cidia'];J=len(cidia)
    target=(1024,'pageable','D2H',1)
    extreme=max(cidia,key=lambda j:statistics.stdev(j['groups'][target])/statistics.mean(j['groups'][target]))
    x=extreme['groups'][target]
    with (out/'prefix-sensitivity.csv').open() as stream:
        prefix=[r for r in csv.DictReader(stream) if r['node']=='cidia']
    prefix_text='; '.join('N'+r['N_prefix']+' → J'+str(r['plugin_J_max'] or 'não estimável') for r in prefix)
    cidia_summary=next(r for r in summaries if r['node']=='cidia')
    precision_text=('Cidia alcançou a meta condicional observada em todas as condições' if cidia_summary['within_5pct']==160
                    else 'Cidia ainda não alcançou a meta condicional observada em todas as condições')
    lines=['# Resultados preliminares v3: custo, efeitos e precisão', '',
           '## Pergunta e unidade de análise', '',
           'Como B, memória host, direção e K alteram o tempo até completar a cópia? '
           f'São {len(jobs)} jobs completos, {4800*len(jobs):,} observações, {len(summaries)} configurações. '
           f'Os outros {11-len(summaries)} ambientes continuam no escopo e têm evidência histórica v2 separada. '
           'N30 é intrajob; o IC usa as J médias de jobs com pesos iguais. Não houve exclusão de extremos, nova coleta ou mistura v2/v3.', '',
           '## Código e resultados', '',
           'O programa [validar_base_v3.py](../../analysis/validar_base_v3.py) verifica hashes, fonte, protocolo executado, '
           'grade completa em cada repetição, ordem 1–160 e seeds distintos por host. O intervalo abaixo usa médias de jobs:', '',
           '```python',source.rstrip(),'```', '',
           '**ICs individuais exploratórios, condicionais a médias de jobs independentes/estáveis e modelo distributivo apropriado.** '
           'Não são cobertura simultânea, prova de independência ou aprovação da campanha final. Diferenças são pareadas por job; '
           'não tratamos as memórias como duas amostras independentes.', '',
           '## Tempo e banda', '',
           'Cidia foi escolhida por possuir o maior J completo v3, sem seleção por velocidade. '
           'A fonte das curvas é [conditions.csv](conditions.csv); as demais configurações também estão nessa tabela. '
           'B usa valores numéricos e escala log; as curvas não constituem modelo preditivo validado.', '',
           '![Latência por B, memória, direção e K](latencia-cidia.png)', '',
           '![Banda derivada da média de latência](banda-cidia.png)', '',
           'A banda apresentada é B dividido pela média de latência, em GB/s decimais. '
           'Não é a média das taxas individuais. Seus limites são a transformação inversa dos limites positivos do IC da latência; '
           'não acrescenta evidência independente.', '',
           f'### Interação volume × memória em H2D/K1, Cidia J{J}/N30', '',
           '| B | Pageable (ms) | Pinned (ms) | Pinned − pageable (ms), IC95% pareado individual |',
           '|---|---:|---:|---|']
    for B,label in [(1024,'1 KiB'),(268435456,'256 MiB')]:
        values={r['memory']:r['mean_ms'] for r in conditions if r['node']=='cidia' and r['bytes']==B and r['direction']=='H2D' and r['k']==1}
        r=next(r for r in contrasts if r['node']=='cidia' and r['bytes']==B and r['direction']=='H2D' and r['k']==1 and r['contrast']=='pinned_minus_pageable')
        lines.append(f"| {label} | {values['pageable']:.9f} | {values['pinned']:.9f} | {r['mean_difference_ms']:.9f} [{r['lower95_ms']:.9f}; {r['upper95_ms']:.9f}] |")
    large=next(r for r in conditions if r['node']=='cidia' and r['bytes']==268435456 and r['direction']=='H2D' and r['k']==1 and r['memory']=='pinned')
    if large['eta_context_percent'] is not None:
        lines+=['', f"Para 256MiB/pinned/H2D/K1, B/média(T)={large['bandwidth_from_mean_GBps']:.3f}GB/s. "
                f"Os snapshots pós-execução da GPU usada indicam referência codificada de {large['snapshot_payload_ceiling_GBps']:.3f}GB/s; "
                f"η_context={large['eta_context_percent']:.2f}%. "
                'O BusID é associado à GPU efetivamente medida, não ao índice0 da consulta. '
                'O denominador não inclui overhead do protocolo PCIe e não foi observado durante cada janela. '
                'Essa razão contextual não é utilização física, nem isola gargalo do barramento. '
                'Se as referências não forem todas elegíveis e iguais no conjunto de jobs, a tabela deixa a razão sem valor.']
    lines+=['', 'Nas condições mostradas, a diferença média muda de sinal com B. Isso sustenta estudar B×M '
            'e impede resumir o resultado como benefício universal de pinned. Os endpoints foram selecionados para ilustração '
            'depois da coleta; todos os 800 contrastes exploratórios permanecem em [contrasts.csv](contrasts.csv). '
            'Não se declara confirmação familiar de todas as comparações.', '',
            '## Precisão e alcance', '',
            '| Configuração | J | Condições com h_rel ≤5%, de 160 | Maior h_rel | Pinned com menor média, de 80 | K>1 mais lento, de 120 |',
            '|---|---:|---:|---:|---:|---:|']
    for r in summaries:
        lines.append(f"| {r['node']} | {r['J']} | {r['within_5pct']} | {100*r['worst_relative_halfwidth']:.2f}% | {r['pinned_lower_mean']} | {r['K_slower_mean']} |")
    lines+=['', 'As duas últimas colunas são contagens descritivas, sem teste simultâneo. '+precision_text+
            '; isso não muda a parada do piloto ou fecha o host para a final. '
            'J2/J3 deixam enorme incerteza sobre dispersão. As janelas de início por host constam de validation.json e jobs.csv; '
            'a curta sessão Cidia não representa todos os dias, ambientes ou fabricantes.', '',
            '## Distribuição e ordem', '',
            '![Distribuição, ECDF e sequência preservando extremos](diagnostico-cidia.png)', '',
            'O diagnóstico usa 1 KiB/pageable/D2H/K1, a pior precisão da Cidia no recorte anterior. '
            f'A seleção é posterior à coleta. O histograma agrega {30*J} janelas dos {J} jobs para descrição, '
            f'com massa por classe e bins FD/Sturges, sem convertê-las em {30*J} réplicas externas. '
            'A sequência mostra o primeiro job e o de maior CV interno dessa condição. '
            'A repetição é uma posição na grade intercalada, sem supor intervalos temporais iguais.', '',
            f"O job{extreme['meta']['job_id']} conserva uma janela de {1000*max(x):.3f} µs nessa condição, com mínimo{1000*min(x):.3f} µs; "
            f'a razão últimas10/primeiras10 é {statistics.mean(x[-10:])/statistics.mean(x[:10]):.3f}. Uma observação extrema pode alterar esse diagnóstico; '
            'isso não demonstra aquecimento insuficiente nem autoriza removê-la. '
            'Correlações e razões de sequência de todas as condições/jobs estão em [sequence.csv](sequence.csv). '
            'Diagnósticos descritivos e amostras pequenas não certificam iid, normalidade ou equilíbrio térmico.', '',
            '## Amostragem: decisão e limites', '',
            f'A sensibilidade dos prefixos dos mesmos {J} jobs Cidia projeta os J máximos: {prefix_text}. '
            'São projeções pontuais condicionais, não campanhas independentes '
            'ou demonstração de ótimo. Prefixos mudam quantidade e posição na sequência ao mesmo tempo; '
            'não serão usados para selecionar somente observações convenientes. '
            'O [plano](../../workflow/plano-amostragem-v3-revisado-20261026.json) mantém N30 no piloto '
            'e separa a escolha de N/J da campanha formal. Nenhum job foi liberado por este caderno.', '',
            '## Inconsistência documental encontrada', '',
            f"{sum(j['stale_manifest'] for j in jobs)} manifestos contêm o rótulo v2 em fixed_condition.timed_operation. "
            'O protocolo executado foi identificado pelo stderr v3, fonte preservada/hash e result.json. '
            'O coletor foi corrigido para ler os metadados do binário executado em coletas futuras. '
            'Brutos e manifestos históricos não foram reescritos.', '',
            '## Reprodução', '',
            'Dependências: Python, NumPy e Matplotlib nas versões registradas em validation.json; '
            'quantis em dimensionar_v3.py. Extrair o arquivo v3-presentation-20261026T2206Z.tar.gz em destino novo, '
            'depois executar (substituir INPUTS/OUT por diretórios):', '',
            '```sh', 'python3 analysis/validar_base_v3.py --inputs INPUTS --out OUT', '```', '',
            'Esta é reexecução analítica, sem GPU/Slurm; não repete fisicamente o experimento. '
            'As tabelas e figuras são geradas das medições reais por APIs. Interpretação humana final permanece pendente.', '']
    (out/'CADERNO.md').write_text('\n'.join(lines))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--inputs',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    jobs=load(a.inputs);conditions,contrasts,sequence,summaries=analyse(jobs,a.out);figures(jobs,conditions,contrasts,a.out)
    notebook(jobs,conditions,contrasts,summaries,a.out)
    result=dict(status='RAW_AND_DESIGN_CHECKS_PASSED_INFERENCE_CONDITIONAL',jobs=len(jobs),rows=4800*len(jobs),conditions=len(conditions),contrasts=len(contrasts),
                stale_v2_manifest_labels=sum(j['stale_manifest'] for j in jobs),platforms=summaries,
                analysis_sources={name:sha(Path(__file__).resolve().parents[1]/name) for name in ('analysis/validar_base_v3.py','analysis/dimensionar_v3.py','scripts/analisar_contexto_pcie.py')},
                software=dict(python=sys.version.split()[0],numpy=np.__version__,matplotlib=matplotlib.__version__),
                outputs={p.name:sha(p) for p in a.out.iterdir()},
                no_new_observations=True,no_filtering=True,no_protocol_pooling=True,no_formal_release=True,
                assumptions=['Individual t intervals conditional on appropriate independent stable job means; no simultaneous coverage',
                             'Paired differences use same job as block, not independent treatment groups; all comparisons exploratory',
                             'Sequence and correlation diagnostics are descriptive, not proof of iid, warmup sufficiency or equilibrium',
                             'B/mean latency is not mean instantaneous rate; inverse-CI bounds require positive latency interval',
                             'Prefix analysis reuses same jobs; it does not establish optimal N or final sample size'])
    (a.out/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
