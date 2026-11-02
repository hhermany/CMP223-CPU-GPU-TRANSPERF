#!/usr/bin/env python3
"""Tabela das campanhas complementares para o relatório, gerada dos dados versionados em dados/campanhas.

Para cada campanha: jobs completos sobre os planejados e o resultado pela regra registrada antes da coleta,
quando a campanha (ou, na afinidade NUMA, o host) está completa; senão, "em coleta". Grava
report/tabelas/complementares.tex e manuscript/etapa3-formal/complementares-resumo.json.
Uso, na raiz do repositório: python3 analysis/tabela_complementares.py
"""
import json, math, statistics as st, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum_campanha import medias_job, registro, wilson  # noqa: E402
import piloto_p20 as p  # noqa: E402

D = Path('dados/campanhas')
CAMP = {'repl': ('repl-20261101', 'workflow/replicacao-temporal-20261101.json'),
        'xval': ('xval-20261101', 'workflow/validacao-cruzada-20261101.json'),
        'lundiag': ('lundiag-20261101', 'workflow/diagnostico-lunaris-20261101.json'),
        'numa': ('numa-20261102', 'workflow/numa-afinidade-20261102.json')}


def planejados(plano):
    j = plano['J_per_platform']
    return sum(j.values()) if isinstance(j, dict) else j * len(plano['platforms'])


def contagem(nome):
    snap, plano = CAMP[nome]
    reg = registro(D/snap)
    return reg, sum(e['status'] == 'COMPLETO' for e in reg), planejados(json.loads(Path(plano).read_text()))


res = {}
# Diagnóstico do Lunaris: proporção de alocações lentas e precisão atingida pelos próprios jobs
reg, feitos, plan = contagem('lundiag')
r = {}
if feitos == plan:
    s = json.loads(Path('manuscript/etapa3-formal/diagnostico-lunaris/diagnostico-resumo.json').read_text())
    cel = {}
    for e in reg:
        if e['status'] == 'COMPLETO':
            for c, (m, _) in medias_job(D/CAMP['lundiag'][0], e).items():
                cel.setdefault(c, []).append(m)
    J = len(next(iter(cel.values()))); t = p.t_q(0.975, J - 1)
    na_meta = sum(t * st.stdev(v) / math.sqrt(J) / st.mean(v) <= 0.05 for v in cel.values())
    r = dict(anomalos=s['anomalos'], anomalos_secundaria=s['secundaria']['anomalos'], wilson95=s['wilson95'],
             precisao_na_meta=na_meta, condicoes=len(cel))
res['lundiag'] = dict(feitos=feitos, planejados=plan, **r)
# Afinidade NUMA: decisão por host completo (5 jobs em cada nível)
reg, feitos, plan = contagem('numa')
hosts = {}
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable, 'analysis/numa_afinidade.py', '--numa', str(D/CAMP['numa'][0]), '--plan', CAMP['numa'][1],
                    '--out', tmp], check=True, capture_output=True)
    dec = Path(tmp, 'numa-decisao.json')
    if dec.exists():
        for h, v in json.loads(dec.read_text()).items():
            if v['J'].get('local') == 5 and v['J'].get('cpu0') == 5:
                hosts[h] = dict(razao=v['razao_mediana_pinned_ge_4MiB'], ic_exclui_1=v['ic_exclui_1'], condicoes=v['condicoes'], relevante=v['relevante'])
res['numa'] = dict(feitos=feitos, planejados=plan, hosts_completos=hosts)
for k in ('repl', 'xval'):
    _, feitos, plan = contagem(k)
    res[k] = dict(feitos=feitos, planejados=plan)

pct = lambda x: f'{100 * x:.1f}'.replace('.', ',')
def num(x, d=3): return f'{x:.{d}f}'.replace('.', ',')
lin = []
lin.append(('Replicação temporal', 'Médias dias depois caem no intervalo de predição de 95\\% da formal?',
            f"{res['repl']['feitos']}/{res['repl']['planejados']}", 'cobertura $\\approx$ 95\\%; abaixo de 85\\% indica mudança',
            'em coleta' if res['repl']['feitos'] < res['repl']['planejados'] else '\\acompletar{cobertura}'))
lin.append(('Validação cruzada', 'Outro medidor (eventos da GPU) concorda com o instrumento?',
            f"{res['xval']['feitos']}/{res['xval']['planejados']}", 'descritiva, sem critério de aprovação',
            'em coleta' if res['xval']['feitos'] < res['xval']['planejados'] else '\\acompletar{razões}'))
L = res['lundiag']
if 'anomalos' in L:
    rl = (f"{L['anomalos']} de {L['feitos']} alocações lentas (IC95\\% {pct(L['wilson95'][0])}--{pct(L['wilson95'][1])}\\%); "
          f"meta de precisão em {L['precisao_na_meta']}/{L['condicoes']} condições")
else:
    rl = 'em coleta'
lin.append(('Diagnóstico do Lunaris', 'Com que frequência uma alocação fica lenta como o job 833832?',
            f"{L['feitos']}/{L['planejados']}", 'job lento se $r_j > 1{,}5$ (e regra secundária, declarada)', rl))
N = res['numa']
rn = '; '.join(f"{h}: CPU 0 {num(v['razao'])}$\\times$ mais lenta, IC exclui 1 em {v['ic_exclui_1']}/{v['condicoes']}"
               + (' (relevante)' if v['relevante'] else ' (não relevante)') for h, v in sorted(N['hosts_completos'].items()))
pend = N['planejados'] - 10 * len(N['hosts_completos'])
rn = (rn + ('; ' if rn else '') + 'demais hosts em coleta') if pend > 0 else rn
lin.append(('Afinidade NUMA', 'CPU no nó da GPU muda o tempo, em relação à CPU 0?', f"{N['feitos']}/{N['planejados']}",
            'relevante se razão mediana fora de 0,95--1,05 e IC excluindo 1 na maioria (pinned, B $\\ge$ 4~MiB)', rn))
tex = ['% Gerado por analysis/tabela_complementares.py a partir de dados/campanhas e dos resultados versionados.',
       r'\begin{tabular}{p{2.2cm}p{3.6cm}rp{3.4cm}p{4.6cm}}', r'\toprule',
       r'Campanha & Pergunta & Jobs & Regra registrada antes & Resultado \\', r'\midrule']
tex += [' & '.join(l) + r' \\' for l in lin]
tex += [r'\bottomrule', r'\end{tabular}']
Path('report/tabelas/complementares.tex').write_text('\n'.join(tex) + '\n')
Path('manuscript/etapa3-formal/complementares-resumo.json').write_text(json.dumps(res, indent=1, ensure_ascii=False) + '\n')
print(json.dumps(res, ensure_ascii=False))
