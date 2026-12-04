"""Monta o deck de entrega da Etapa 2 a partir do deck de 10 minutos.

Usa somente a biblioteca padrão (o frontend do PCAD não tem python-pptx). Edições:
- o antigo slide 9 (orçamento Slurm) vira o slide 4, "resultado principal", com a
  figura gerada por analysis/figura_slide_banda.R; o custo do piloto passa ao slide de jobs;
- unifica a mensagem sobre número de jobs (v2 × v3), reduz jargão e traduz o rodapé;
- reescreve as notas afetadas e corrige trechos colados nas notas finais.

Uso: python3 scripts/montar_etapa2_entrega.py <deck-10min.pptx> <figura.png> <saida.pptx>
"""
import csv
import html
import json
import re
import sys
import zipfile

A = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
R = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
INK, GRAY, RED = "1E1E1E", "555555", "C60000"
FOOTER_OLD = "CMP223 — Comp. Sys. Perf. Analysis · Etapa 2"
FOOTER_NEW = "CMP223 — Análise de Desempenho de Sistemas Computacionais · Etapa 2"
# Ordem final, em arquivos de slide do deck de origem: o slide 9 sobe para a posição 4.
ORDER = [1, 2, 3, 9, 4, 5, 6, 7, 8, 10]

esc = lambda s: html.escape(s, quote=False)


def replace_texts(xml, pairs, where):
    for old, new in pairs:
        needle = f"<a:t>{esc(old)}</a:t>"
        if needle not in xml:
            raise SystemExit(f"{where}: texto não encontrado: {old!r}")
        xml = xml.replace(needle, f"<a:t>{esc(new)}</a:t>")
    return xml


def set_notes(xml, texts, where):
    found = re.findall(r"<a:t>[^<]*</a:t>", xml)
    if len(found) != len(texts):
        raise SystemExit(f"{where}: esperava {len(texts)} parágrafos, encontrou {len(found)}")
    it = iter(texts)
    return re.sub(r"<a:t>[^<]*</a:t>", lambda m: f"<a:t>{esc(next(it))}</a:t>", xml)


def textbox(shape_id, x, y, w, h, paragraphs):
    """paragraphs: lista de (texto, tamanho em centésimos de pt, negrito, cor)."""
    body = "".join(
        f'<a:p><a:pPr><a:spcAft><a:spcPts val="{400 if size >= 1600 else 0}"/></a:spcAft></a:pPr>'
        f'<a:r><a:rPr lang="pt-BR" sz="{size}" b="{int(bold)}" dirty="0"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
        f'<a:latin typeface="Arial"/><a:ea typeface="Arial"/><a:cs typeface="Arial"/></a:rPr><a:t>{esc(text)}</a:t></a:r></a:p>'
        for text, size, bold, color in paragraphs)
    return (f'<p:sp {A}><p:nvSpPr><p:cNvPr id="{shape_id}" name="Texto {shape_id}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" anchor="t"><a:normAutofit/></a:bodyPr><a:lstStyle/>{body}</p:txBody></p:sp>')


def picture(shape_id, rid, x, y, w, h, descr):
    return (f'<p:pic {A} {R}><p:nvPicPr><p:cNvPr id="{shape_id}" name="Figura {shape_id}" descr="{esc(descr)}"/>'
            f'<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')


def main_result_slide(xml):
    """Mantém fundo, kicker, título, rodapés, logo e número; troca o conteúdo pelo resultado principal."""
    shapes = list(re.finditer(r"<p:(sp|pic|graphicFrame)>.*?</p:\1>", xml, re.S))
    if len(shapes) != 13:
        raise SystemExit(f"slide9: esperava 13 formas, encontrou {len(shapes)}")
    content = shapes[6:12]  # subtítulo, tabela, três linhas de texto e nota de rodapé do piloto
    xml = xml[:content[0].start()] + "\0" + xml[content[-1].end():]
    emu = 914400
    new = picture(40, "RfigBandaH2D", 600075, 1330000, int(7.2 * emu), int(4.5 * emu),
                  "Banda efetiva H2D por volume, pinned e pageable, Cidia RTX 2080 Ti")
    new += textbox(41, 7350000, 1500000, 4250000, 3700000, [
        ("Volumes grandes", 2000, True, INK),
        ("256 MiB: 36,8 ms (pinned) × 58,0 ms", 1700, False, INK),
        ("≈1,6× mais banda: 7,3 × 4,6 GB/s", 1700, False, INK),
        (" ", 900, False, INK),
        ("Volumes pequenos (até 16 KiB)", 2000, True, INK),
        ("1 KiB: pinned ≈0,3 µs mais lento", 1700, False, INK),
        (" ", 900, False, INK),
        ("O efeito da memória depende do volume: interação B × M.", 1900, True, RED),
    ])
    new += textbox(42, 600075, 5560000, 10858500, 420000, [
        ("Cidia / RTX 2080 Ti · H2D, K = 1 · campanha formal: 41 jobs × 30 repetições · IC95% entre jobs "
         "(menor que os marcadores)", 1250, False, GRAY),
    ])
    xml = xml.replace("\0", new)
    return replace_texts(xml, [("COLETA E TEMPO SLURM", "RESULTADO PRINCIPAL"),
                               ("Piloto definido; campanha final será dimensionada",
                                "O volume decide se a memória pinned compensa")], "slide9")


EDITS = {
    4: [("11 campanhas suplementares v2 · J1/N30 por configuração · resultados descritivos; exceções preservadas.",
         "11 configurações · 1 job × 30 repetições cada (base v2) · contagens descritivas; exceções preservadas.")],
    5: [("H2D · K4 · N30/J1", "H2D · K = 4 · 1 job"),
        ("Job 833207 · histograma Sturges, 6 classes · CSV/API; sem causa atribuída ao extremo.",
         "Job 833207 · 30 tempos de uma condição · 6 classes (Sturges) · extremo mantido; causa não identificada.")],
    7: [("N30 e J3 não bastaram para toda a grade", "Três jobs por host não bastaram para a meta de 5%"),
        ("N = observações por condição/job; J = jobs/alocações.",
         "N = repetições por condição dentro de um job; J = jobs (alocações Slurm)."),
        ("Base v2 J3/N30 · nenhum dos seis hosts atingiu as 160 condições · IC individual e condicional.",
         "Base v2: 3 jobs × 30 repetições por host · nenhum dos seis hosts atingiu a meta nas 160 condições.")],
    8: [("Projeção histórica: ponto de partida, com limites", "Quantos jobs bastam? Depende do host"),
        ("V2: apenas J3, N30", "Tabela: projeção com 3 jobs (v2)"),
        ("Pior das 160 condições", "v3 Cidia, 8 jobs: 160/160 na meta"),
        ("Variância ×1,2: sensibilidade", "Piloto v3: 15 de 220 jobs"),
        ("J final v3 ainda não fechado.", "Número final por host: Etapa 3."),
        ("* J total condicional, não jobs restantes. — = sem projeção segura. Jain, cap.13; Kalibera/Jones, §9.",
         "* Jobs totais para a meta na pior condição, não jobs restantes. — = sem projeção segura. "
         "Jain cap. 13; Kalibera & Jones §9.")],
}

NOTES = {
    9: ["TEMPO SUGERIDO: 80s", "FALA",
        "Este é o resultado principal até aqui. O gráfico mostra a banda efetiva da cópia da RAM para a GPU na Cidia, "
        "uma RTX 2080 Ti, em função do volume, com uma única chamada. Até 16 KiB as duas memórias ficam praticamente "
        "juntas, e pinned é até ligeiramente mais lenta: em 1 KiB, cerca de meio microssegundo a mais. A partir de 64 KiB "
        "pinned se separa e estabiliza perto de 7,3 GB/s, contra 4,6 GB/s com pageable; em 256 MiB a cópia cai de 58 para "
        "37 milissegundos. Ou seja, o efeito da memória depende do volume: há interação entre B e M, e não uma vantagem "
        "universal de pinned. Os intervalos de confiança entre os oito jobs são menores que os marcadores.",
        "", "MÉTODO E FONTES",
        "Figura gerada por analysis/figura_slide_banda.R (R/ggplot2 no pack Guix 832008) via Slurm, com "
        "workflow/figura-slide-etapa2.sbatch, a partir de manuscript/base-cientifica-v3-20261026/conditions.csv "
        "(SHA256 eb8ad48b9655e31777455ace807712ec6a44f43a72a0eb3654db89dde098f15a); dados da figura em "
        "presentation/etapa2/figuras/banda-h2d-k1-cidia.csv. Cidia, protocolo completion-sync-v3-integrity, J = 8 jobs, "
        "N = 30, H2D, K = 1. Banda = B / média da latência, em GB/s decimais. IC95% t individual entre médias de jobs com "
        "pesos iguais, condicional a médias estáveis e aproximadamente independentes; não é cobertura simultânea. "
        "Diferença pareada pinned − pageable: 1 KiB +0,524 µs [0,377; 0,671]; 256 MiB −21,215 ms [−21,376; −21,055] "
        "(caderno v3, contrasts.csv). A Cidia foi escolhida por ter o maior J v3 completo, não por velocidade; as demais "
        "configurações estão em conditions.csv e na base v2. Os extremos citados foram escolhidos para ilustração após a coleta."],
    8: ["TEMPO SUGERIDO: 75s", "FALA",
        "Quantos jobs precisamos para a meta da proposta, intervalo de 95% com erro relativo de até 5%? A tabela usa a "
        "base antiga, com três jobs por host: as projeções vão de 20 a 63 jobs, e em cinco configurações não há projeção "
        "segura. Com o instrumento revisado, a Cidia já atingiu a meta nas 160 condições com 8 jobs. É promissor, mas um "
        "host e uma sessão curta não fixam o número para os outros. Por isso o piloto v3 prevê 20 jobs por configuração, "
        "220 no total; 15 estão completos, e cada job leva de 10 a 30 minutos de Slurm conforme o host. O número final por "
        "host será fixado antes da campanha da Etapa 3, sem encerrar a coleta só porque um intervalo ficou bom.",
        "", "MÉTODO E FONTES",
        "Tabela: conditional-planning.csv, workflow/escopo-etapa2.json e docs/historico/FUNDAMENTACAO-AMOSTRAGEM.md. Menor J inteiro "
        "≥ 3 com t(0,975; J−1) × CV × √1,2 / √J ≤ 0,05, no máximo das 160 condições; variância ×1,2 é sensibilidade "
        "escolhida, não regra de Jain. Saude 63, Cidia 20, Poti2 28, Lunaris 21, Sirius 22, Hype5 48; Beagle, Tupi4, "
        "Grace2, Draco3 e Blaise sem projeção elegível. v3: Cidia J = 8 com h_rel ≤ 5% em 160/160 condições, maior "
        "h_rel 4,52% (manuscript/base-cientifica-v3-20261026/CADERNO.md). Piloto v3: "
        "workflow/plano-amostragem-v3-revisado-20261026.json (J = 20, N = 30, 220 jobs; 15 completos em 26/10/2026 "
        "19:05 BRT, presentation/etapa2/estado-campanhas-v3-10min.json). Critério P20: limite superior unilateral 95% de σ "
        "≤ 1,4 × s observado, sob normalidade; com J = 20 a razão é 1,37 (adimensional). Limites Slurm por job: Cidia e "
        "Saude 20 min, Sirius 10 min, Draco3 30 min (workflow/janelas-v3-20261026.json). Cada média de job tem o mesmo "
        "peso; IDs diferentes não garantem independência. Jain cap. 13: https://www.cse.wustl.edu/~jain/cse567-17/ftp/k_13cs.pdf ; "
        "Kalibera & Jones 2013 §9: https://kar.kent.ac.uk/33611/45/p63-kaliber.pdf ."],
    10: ["TEMPO SUGERIDO: 45s", "FALA",
         "A Etapa 2 entrega resultados preliminares rastreáveis e a validação do método, incluindo o que não funcionou. "
         "Para a final, falta concluir o piloto, fixar a amostragem antes da campanha, medir por host e avaliar precisão "
         "e modelos por regimes. Os dados, fontes e cálculos estão preservados para retomada e reprodução. A IA auxiliou "
         "o trabalho; a interpretação e a defesa continuam sendo responsabilidade do autor.",
         "", "MÉTODO E FONTES",
         "Rubrica: Projeto.pdf §3 (parcial), docs/historico/MATRIZ-REQUISITOS-ETAPA2.md. A reprodutibilidade histórica Guix/R "
         "(job 833139) cobre uma campanha Tupi4; não equivale a recoleta física nem ao estudo completo. O replay Python "
         "atual reconstrói 3.200 médias de 38 campanhas, 33 figuras, tabelas, séries nativas do PPTX, evidência funcional "
         "v3 e custos. A figura do resultado principal é gerada em R/ggplot2 no pack Guix 832008 via Slurm. IA: "
         "ChatGPT/Codex e Claude Code nesta revisão; Claude Code/Cowork e Perplexity em etapas anteriores, conforme a "
         "declaração preservada. Nenhuma medição foi sintetizada por IA. A banda média não é automaticamente o inverso da "
         "latência média. Campanha formal: piloto separado, pressupostos e contexto declarados, precisão individual real, "
         "sem parar por significância nem remover extremos. Não declara aprovação científica, revisão humana ou envio ao Moodle."],
}



# Atualização de 28/10/2026: o slide de jobs passa a mostrar o resultado do piloto P20
# (11 hosts, 220 jobs), a confirmação no Lunaris e o J da campanha formal, lidos dos
# arquivos de resultado versionados, não digitados.
PILOT = 'manuscript/etapa3-piloto-p20/analise-final-20261028/resumo.json'
CONFIRM = 'manuscript/etapa3-confirmacao/conf-lunaris-n30-j28-20261028/resumo.json'
FORMAL = 'workflow/campanha-formal-etapa3-20261028.json'
FORMAL_RESULT = 'manuscript/etapa3-formal/analise-final-20261030T0200Z'


def formal_result():
    mean = json.load(open(FORMAL_RESULT + '/resumo.json'))['platforms']
    median = json.load(open(FORMAL_RESULT + '/mediana-resumo.json'))
    return (sum(d['conditions_meeting_target'] for d in mean if 'J_needed_worst' in d),
            sum(d['meta_mediana'] for d in median), 160 * len(median))


def jobs_table_values():
    pilot = {d['node']: d for d in json.load(open(PILOT))['platforms']}
    formal = json.load(open(FORMAL))['J_per_platform']
    conf = [d for d in json.load(open(CONFIRM))['platforms'] if d['node'] == 'lunaris'][0]
    values = {}
    for node, d in pilot.items():
        point = d['J_needed_worst']
        values[node] = (f'— → {formal[node]}†' if point > 1000 else f'{point} → {formal[node]}')
    return values, conf, sum(formal.values())


def edit_jobs_table(xml, values, met):
    """Coluna 2: J do piloto → J formal; coluna 3 (nova): condições na meta pela média na campanha formal."""
    rows = re.findall(r'<a:tr\b.*?</a:tr>', xml, re.S)
    if len(rows) != 12:
        raise SystemExit('slide8: tabela com %d linhas' % len(rows))
    xml = xml.replace('<a:gridCol w="5095875"', '<a:gridCol w="3100000"', 1).replace(
        '<a:gridCol w="1238250" />', '<a:gridCol w="1800000" /><a:gridCol w="1434125" />', 1)
    for row in rows:
        cells = re.findall(r'<a:tc\b.*?</a:tc>', row, re.S)
        label = ''.join(re.findall(r'<a:t>([^<]*)</a:t>', cells[0]))
        node = label.split(' / ')[0]
        header = label == 'Configuração / GPU'
        texts = re.findall(r'<a:t>[^<]*</a:t>', cells[1])
        if len(texts) != 1:
            raise SystemExit('slide8: célula inesperada em ' + label)
        jobs = cells[1].replace(texts[0], '<a:t>%s</a:t>' % esc('Jobs*' if header else values[node]))
        meta = cells[1].replace(texts[0], '<a:t>%s</a:t>' % esc('Na meta‡' if header else '%d/160' % met[node]))
        xml = xml.replace(row, row.replace(cells[1], jobs + meta), 1)
    return xml

VALUES, CONF, FORMAL_TOTAL = jobs_table_values()
F_MEAN, F_MEDIAN, F_CELLS = formal_result()
PCT = ('%.1f' % (100 * F_MEAN / F_CELLS)).replace('.', ',')  # vírgula decimal
EDITS[8] = [
    ('QUANTOS JOBS?', 'PILOTO E CAMPANHA FORMAL'),
    ('Projeção histórica: ponto de partida, com limites', 'Quantos jobs bastam? Depende do host'),
    ('V2: apenas J3, N30', 'Piloto v3: 220 jobs, N = 30'),
    ('Pior das 160 condições', 'Lunaris, 28 jobs novos: %d/160' % CONF['conditions_meeting_target']),
    ('Variância ×1,2: sensibilidade', 'Formal: %s/%s na meta' % (f'{F_MEAN:,}'.replace(',', '.'), f'{F_CELLS:,}'.replace(',', '.'))),
    ('J final v3 ainda não fechado.', 'N = 30 e J definido por host.'),
    ('* J total condicional, não jobs restantes. — = sem projeção segura. Jain, cap.13; Kalibera/Jones, §9.',
     '* Piloto → formal: J pontual na pior das 160 condições → σ no limite superior 95%, maior entre média e mediana. '
     '† Média inviável no piloto; J pela mediana. ‡ IC95% ≤ 5% pela média, campanha formal. Jain cap. 13; Kalibera & Jones.'),
]
EDITS[10] = [
    ('Completar piloto por host; fixar N/J, seeds e população', 'Piloto concluído: N = 30 e J por host fixados'),
    ('Executar campanhas e relatar a precisão alcançada', 'Formal: %d jobs; %s%% das condições na meta' % (FORMAL_TOTAL, PCT)),
]
NOTES[8] = ['TEMPO SUGERIDO: 80s', 'FALA',
    'A meta da proposta é a de Jain: IC de 95%% com erro de até 5%% da média. O piloto rodou 20 jobs de 30 repetições '
    'em cada uma das 11 configurações. A tabela mostra, à esquerda da seta, quantos jobs cada host precisa na pior das '
    '160 condições, e, à direita, o número usado na campanha formal, com margem para a incerteza do próprio piloto. '
    'A meta é a mesma; o que muda é a variabilidade de cada máquina: Sirius precisa de 8 jobs, Grace2 de 63. Para '
    'comprovar o método, rodamos no Lunaris o número formal, 28 jobs, em dados novos, com a previsão registrada antes: '
    'a meta foi atingida em %d das 160 condições, e a exceção ficou em 5,01%%, na condição que o piloto apontava como '
    'a mais difícil. No Tupi4, picos raros tornam a meta da média inviável; por isso a campanha formal também reporta a '
    'mediana de cada job, definida antes da coleta. A campanha formal, com esses números fixados antes, terminou: '
    '%d jobs, e %d das %d combinações de host e condição atingiram a meta pela média, %d pela mediana.'
    % (CONF['conditions_meeting_target'], FORMAL_TOTAL, F_MEAN, F_CELLS, F_MEDIAN),
    '', 'MÉTODO E FONTES',
    'Piloto P20: %s (job Slurm 833774), 220 jobs, 26 a 28/10/2026, nenhuma falha. J pontual: menor J com '
    't(0,975; J−1)·CV/√J ≤ 0,05 na pior condição, com o CV entre médias de job. J formal: CV no limite superior 95%% '
    '(qui-quadrado), maior entre o estimando principal (média das médias de job) e o secundário (média das medianas de '
    'job, analysis/piloto_p20_mediana.py, job 833775), em %s. Confirmação: %s, plano registrado antes da coleta '
    '(commit a7b752f), previsão 160/160 e maior h_rel 3,61%%; observado %d/160, maior %.2f%%. Errata de 27/10: o custo por '
    'repetição é de 7 a 60 s conforme o host, por isso N = 30 é o mais barato. Decisão: docs/DECISAO-CAMPANHA-FORMAL-ETAPA3.md. '
    'Campanha formal: %s (job 834504), nenhuma falha; exceções pela média: 3 condições pequenas de picos raros (Beagle, Saude, '
    'Hype5), absorvidas pela mediana, e 7 do job 833832 do Lunaris (pageable D2H).'
    % (PILOT, FORMAL, CONFIRM, CONF['conditions_meeting_target'], 100 * CONF['max_h_rel'], FORMAL_RESULT)]
NOTES[10][2] = (NOTES[10][2] + ' O piloto fixou N = 30 e o número de jobs de cada host, e a campanha formal da Etapa 3 '
                'já foi executada com esses números: %s%% das condições na meta pela média. Falta analisar os efeitos e '
                'escrever o relatório final.' % PCT)



# Atualização de 30/10/2026: os slides 4, 5 e 9 passam a apresentar a campanha formal.
def formal_counts():
    rows = list(csv.DictReader(open(FORMAL_RESULT + '/condicoes.csv')))
    by = {(r['node'], int(r['bytes']), r['memory'], r['direction'], int(r['k'])): float(r['mean_ms']) for r in rows}
    nodes = sorted({r['node'] for r in rows}); sizes = sorted({int(r['bytes']) for r in rows})
    pin = {n: sum(by[(n, b, 'pinned', d, k)] < by[(n, b, 'pageable', d, k)] for b in sizes for d in ('H2D', 'D2H') for k in (1, 4, 16, 64)) for n in nodes}
    kk = {n: sum(by[(n, b, m, d, k)] > by[(n, b, m, d, 1)] for b in sizes for m in ('pinned', 'pageable') for d in ('H2D', 'D2H') for k in (4, 16, 64)) for n in nodes}
    J = {r['node']: int(r['J']) for r in rows}
    return pin, kk, J


F_MET = {d['node']: d['conditions_meeting_target'] for d in json.load(open(FORMAL_RESULT + '/resumo.json'))['platforms'] if 'J_needed_worst' in d}
PIN, KK, JF = formal_counts()
EDITS[4] = [
    ('RESULTADOS PRELIMINARES', 'CAMPANHA FORMAL'),
    ('61 a 80 dos 80 pares comparáveis', '%d a %d dos 80 pares comparáveis' % (min(PIN.values()), max(PIN.values()))),
    ('114 a 120 dos 120 contrastes', '%d a %d dos 120 contrastes' % (min(KK.values()), max(KK.values()))),
    ('11 campanhas suplementares v2 · J1/N30 por configuração · resultados descritivos; exceções preservadas.',
     '11 configurações · campanha formal: %d a %d jobs × 30 repetições por host · contagens descritivas; exceções preservadas.'
     % (min(JF.values()), max(JF.values()))),
]
NOTES[4] = ['TEMPO SUGERIDO: 50s', 'FALA',
    'Agora com a campanha formal, que tem de 12 a 115 jobs por host, conforme o piloto. Nas mesmas condições, pinned '
    'teve menor latência média em %d a %d dos 80 pares por plataforma, e fracionar o mesmo volume em mais chamadas foi '
    'mais lento em %d a %d dos 120 contrastes. São as mesmas tendências da base anterior, agora com a precisão da campanha '
    'formal. Pinned não ajuda sempre: nos volumes pequenos em H2D ele é ligeiramente mais lento, como mostra o slide '
    'anterior.' % (min(PIN.values()), max(PIN.values()), min(KK.values()), max(KK.values())),
    '', 'MÉTODO E FONTES',
    'Fonte: %s/condicoes.csv (média entre jobs das médias de job; campanha CMP223-E3-FORMAL, 442 jobs, N = 30; J por host: %s). '
    '80 pares por host: B10 × D2 × K4, pinned contra pageable; 120 contrastes: B10 × M2 × D2 × 3 níveis de K contra K = 1. '
    'Contagens descritivas de diferenças de médias, sem teste simultâneo; extremos e exceções preservados. Figuras de efeitos '
    'por host em manuscript/etapa3-formal/efeitos-20261030/.' % (FORMAL_RESULT, ', '.join('%s %d' % kv for kv in sorted(JF.items())))]
NOTES[9][2] = NOTES[9][2].replace('em 1 KiB, cerca de meio microssegundo a mais', 'em 1 KiB, cerca de 0,3 microssegundo a mais')
NOTES[9][5] = ('Figura gerada por analysis/figura_slide_banda_formal.R (R/ggplot2 no pack Guix 832008) via Slurm, com '
    'workflow/figura-slide-etapa2.sbatch, a partir de %s/condicoes.csv; dados da figura em '
    'presentation/etapa2/figuras/banda-h2d-k1-cidia-formal.csv. Cidia, campanha formal CMP223-E3-FORMAL, J = 41 jobs, '
    'N = 30, H2D, K = 1. Banda = B / média da latência, em GB/s decimais. IC95%% t individual entre médias de jobs, '
    'condicional a médias estáveis e aproximadamente independentes. O mesmo resultado aparecia no lote v3 de 8 jobs '
    '(manuscript/base-cientifica-v3-20261026/), com os mesmos valores em 256 MiB. A Cidia foi escolhida antes da campanha '
    'formal, por ter o maior J v3; as demais configurações estão em manuscript/etapa3-formal/efeitos-20261030/.' % FORMAL_RESULT)



# Reestruturação de 30/10/2026: a Etapa 2 apresenta os achados da campanha formal e pede orientação.
# Saem o histograma v2 da Draco3 (slide 5 de origem) e a precisão v2 (slide 7 de origem); entram
# "dois tipos de variabilidade" e "a banda acompanha o enlace PCIe", com figuras da campanha formal.
def picture_slide(xml, rid, descr, pairs, right, foot):
    """Mantém fundo, subtítulo, título, rodapés, logo e número; troca o resto por figura e textos."""
    shapes = list(re.finditer(r"<p:(sp|pic|graphicFrame)>.*?</p:\1>", xml, re.S))
    content = shapes[6:-1]
    if not content or not re.search(r'<a:t>\d+/10</a:t>', shapes[-1].group(0)):
        raise SystemExit('picture_slide: estrutura inesperada')
    emu = 914400
    new = picture(50, rid, 600075, 1330000, int(7.2 * emu), int(4.5 * emu), descr)
    new += textbox(51, 7350000, 1500000, 4250000, 3900000, right)
    new += textbox(52, 600075, 5560000, 10858500, 420000, [(foot, 1250, False, GRAY)])
    xml = xml[:content[0].start()] + new + xml[content[-1].end():]
    return replace_texts(xml, pairs, 'picture_slide')


ORDER = [1, 2, 3, 9, 4, 7, 5, 6, 8, 10]
EDITS.pop(5, None); EDITS.pop(7, None)
EXTRA_SLIDES = {
    7: ('RfigEnlace', 'presentation/etapa2/figuras/enlace-banda-hosts.png', 'enlace-banda-hosts.png',
        'Banda pinned H2D em 256 MiB por host, colorida pelo enlace PCIe registrado',
        [('PRECISÃO E MODELOS', 'RESULTADO NOS 11 HOSTS'),
         ('N30 e J3 não bastaram para toda a grade', 'A banda acompanha o enlace PCIe, não só a GPU')],
        [('Mesma GPU, 4× de diferença', 2000, True, INK),
         ('saude, Gen3 ×16: 12,0 GB/s', 1700, False, INK),
         ('beagle, Gen2 ×8: 3,2 GB/s', 1700, False, INK),
         (' ', 900, False, INK),
         ('Por classe de enlace', 2000, True, INK),
         ('Gen4 ×16: 24 a 28 GB/s', 1700, False, INK),
         ('Gen3 ×16: 9 a 12 GB/s', 1700, False, INK),
         (' ', 900, False, INK),
         ('Comparar GPUs é comparar sistemas.', 1900, True, RED)],
        'Campanha formal · pinned H2D, 256 MiB, K = 1 · enlace lido no sysfs após cada job, não monitorado durante as cópias'),
    5: ('RfigVariab', 'presentation/etapa2/figuras/variabilidade-dois-tipos.png', 'variabilidade-dois-tipos.png',
        'Pico raro dentro de um job do Hype5 e job inteiro mais lento no Lunaris',
        [('Um extremo real muda o planejamento', 'Dois tipos de variabilidade: picos e alocações')],
        [('A. Picos raros dentro do job', 2000, True, INK),
         ('1 repetição em 30 até 24× a mediana', 1700, False, INK),
         ('A mediana por job absorve', 1700, False, INK),
         (' ', 900, False, INK),
         ('B. Job inteiro diferente', 2000, True, INK),
         ('Lunaris: 1 job em 28, 2,6× mais lento', 1700, False, INK),
         ('Só repetir jobs revela', 1700, False, INK),
         (' ', 900, False, INK),
         ('Nenhum dado removido.', 1900, True, RED)],
        'Campanha formal · relativo à mediana do job (A) ou das medianas de job (B) · escala log · jobs 833895 e 833832'),
}
NOTES[7] = ['TEMPO SUGERIDO: 55s', 'FALA',
    'Este é um achado da campanha formal que não estava na proposta. Beagle e Saude têm a mesma GPU, uma GTX 1080 Ti, '
    'e o Beagle entrega quatro vezes menos banda: 3,2 contra 12 GB/s. O enlace PCIe registrado explica a diferença: o '
    'Beagle está em Gen2 com 8 vias, o Saude em Gen3 com 16. Nos 11 hosts, a banda de saturação se agrupa pela classe do '
    'enlace: Gen4 entre 24 e 28 GB/s, Gen3 entre 9 e 12. Por isso, comparar GPUs aqui é comparar sistemas completos.',
    '', 'MÉTODO E FONTES',
    'Dados: presentation/etapa2/figuras/enlace-banda-hosts.csv, de analysis/figuras_etapa2_formal.py sobre a campanha '
    'formal (média entre jobs, J por host, N = 30) e o enlace de pcie_confirmed no manifest de cada host; figura em '
    'R/ggplot2 no pack Guix 832008 (workflow/figuras-etapa2.sbatch). D2H tem valores semelhantes (tabela '
    'manuscript/etapa3-formal/efeitos-20261030/banda-saturacao-256MiB-k1.csv). Cidia sem enlace no sysfs. O enlace foi '
    'lido depois de cada job, não durante as cópias; a associação não isola a causa, porque CPU, chipset e driver também '
    'mudam entre hosts.']
NOTES[5] = ['TEMPO SUGERIDO: 55s', 'FALA',
    'A campanha formal separou dois tipos de variabilidade. No painel A, um pico raro: numa das 30 repetições de um job do '
    'Hype5, a cópia levou 24 vezes a mediana. Isso puxa a média do job, e é o que a mediana por job, definida antes da '
    'coleta, absorve: Saude, Hype5 e Beagle perderam uma condição cada pela média e nenhuma pela mediana. No painel B, '
    'um job inteiro do Lunaris ficou 2,6 vezes mais lento só em pageable D2H. Aí nenhum estimando resolve; é variação '
    'entre execuções, e só aparece porque repetimos jobs. Nenhum dado foi removido.',
    '', 'MÉTODO E FONTES',
    'Dados: presentation/etapa2/figuras/variabilidade-pico.csv (job 833895, 16 KiB pinned D2H K = 1, as 30 repetições '
    'relativas à mediana do job) e variabilidade-lunaris.csv (28 jobs do Lunaris, 256 KiB pageable D2H K = 1, mediana de '
    'cada job relativa à mediana das medianas), de analysis/figuras_etapa2_formal.py. Investigação do job 833832: 1.382 '
    'campos de estado antes e depois sem diferença; causa não identificada (docs/CADERNO-ETAPA3-PILOTO-P20.md). '
    'O histograma e a ECDF da análise de distribuição da base v2 estão em manuscript/apresentacao-dados-20261026/.']

EDITS[1] = [('ETAPA 2 · RESULTADOS PARCIAIS', 'ETAPA 2 · RESULTADOS E CAMPANHA FORMAL'),
            ('160 condições por configuração', '160 condições · piloto de 220 jobs · formal de 442')]
EDITS[3] = [('A validação exigiu corrigir escolhas', 'O que mudou e o que já está cumprido'),
            ('Meta ainda não atingida em todas as condições; rever N e J', 'Atingida em 1.750/1.760 condições (formal)'),
            ('Dois modelos globais avaliados em jobs retidos; falhas relevantes', 'Modelos globais falharam; Etapa 3: regimes'),
            ('Brutos preservados, análise reexecutada e falhas injetadas nas GPUs', 'Verificação forte; cada job empacotado e registrado'),
            ('Git do tar: README/config antigos divergiam da entrega.', 'Erros corrigidos com errata: custo por repetição, N = 100 retirado.'),
            ('PDF/PPTX conferem com a tag; historico/PROJETO.json define o estado atual.', 'Planos e previsões no Git antes de cada coleta.'),
            ('Histórico preservado; entrada única, fontes versionadas e pacote reexecutável.',
             'Nenhum job removido; falhas e tempo esgotado também registrados.')]
NOTES[3] = ['TEMPO SUGERIDO: 55s', 'FALA',
    'Comparando com a proposta: a meta de precisão, IC de 95% com erro de até 5%, que ainda não era atingida na base '
    'anterior, foi atingida em 1.750 das 1.760 combinações na campanha formal. Os modelos globais falharam e viram tema da '
    'Etapa 3. A verificação de integridade ficou forte e cada job agora é identificado, empacotado e registrado. Também '
    'erramos: a primeira conta de custo por repetição estava errada, e a recomendação de 100 repetições foi retirada com '
    'errata. Cada plano e cada previsão foram registrados no Git antes da coleta.',
    '', 'MÉTODO E FONTES',
    'Meta: manuscript/etapa3-formal/analise-final-20261030T0200Z/. Rastreabilidade: scripts/rastreio_piloto_v3.py '
    '(IDENTIFICACAO.json, .tar.gz + .sha256, registro por campanha) e corrente de dependências do Slurm '
    '(scripts/submeter_piloto_v3.py). Errata e testes: docs/CADERNO-ETAPA3-PILOTO-P20.md. Planos: '
    'workflow/piloto-v3-p20-20261027.json, workflow/confirmacao-lunaris-n30-j28-20261028.json, '
    'workflow/campanha-formal-etapa3-20261028.json. Divergências do Git do tar da Etapa 1 e versões antigas: '
    'docs/historico/HISTORICO-E-ESTADO-ATUAL.md e workflow/historico/.']
EDITS[10] = [('O que entregamos e o que falta concluir', 'Adiantado para a Etapa 3 e onde queremos orientação'),
             ('Etapa 2: evidência já produzida', 'Já feito'),
             ('Etapa 3: fechamento do estudo', 'Pedimos orientação'),
             ('Desenho executado; tendências e exceções', 'Formal: 442 jobs; %s%% na meta' % PCT),
             ('Completar piloto por host; fixar N/J, seeds e população', 'Mediana por job como 2º estimando?'),
             ('Instrumento corrigido e validado', 'Efeitos B × M × D × K nos 11 hosts'),
             ('Executar campanhas e relatar a precisão alcançada', 'Lunaris: relatar ou repetir o job?'),
             ('Modelos globais e limites avaliados', 'Banda explicada pelo enlace PCIe'),
             ('Estudar regimes/interações e comparar com incerteza', 'Normalizar hosts pelo enlace?'),
             ('Brutos, código, gráficos e reexecução', 'Cada job: .tar.gz, SHA256, registro'),
             ('Consolidar recomendações e relatório final ACM', 'Modelos por regime de B: como?'),
             ('Reprodução: CSVs reais → APIs → tabelas/gráficos; fontes e hashes no Git.',
              'Etapa 3: modelos por regime, monitoramento durante as cópias e relatório ACM.')]
NOTES[10] = ['TEMPO SUGERIDO: 50s', 'FALA',
    'Para fechar: a Etapa 3 já está adiantada. A campanha formal está concluída, com %s%% das condições na meta, os '
    'efeitos analisados nos 11 hosts, a banda explicada pelo enlace e cada job rastreável. Por isso queremos aproveitar a '
    'apresentação para pedir orientação em quatro pontos: se a mediana por job é um estimando secundário adequado; se o '
    'job anômalo do Lunaris deve ser apenas relatado ou também repetido; se faz sentido normalizar as comparações pelo '
    'enlace PCIe; e qual abordagem de modelos por regime de volume o professor sugere. A IA auxiliou código, análise e '
    'slides; a interpretação e a defesa são do autor.' % PCT,
    '', 'MÉTODO E FONTES',
    'Rubrica: Projeto.pdf §3 (parcial), docs/historico/MATRIZ-REQUISITOS-ETAPA2.md. Campanha formal: '
    'workflow/campanha-formal-etapa3-20261028.json, decisão em docs/DECISAO-CAMPANHA-FORMAL-ETAPA3.md, resultados em '
    'manuscript/etapa3-formal/. Uso de IA: docs/uso-de-ia.md (ChatGPT/Codex e Claude Code nesta etapa, incluindo erros '
    'detectados e corrigidos). Nenhuma medição foi sintetizada por IA. Não declara revisão humana concluída nem envio ao Moodle.']
NOTES[8][2] = NOTES[8][2].replace('A tabela usa a base antiga, com três jobs por host', 'Na base antiga, três jobs por host não bastavam. A tabela')



# Coerência de 30/10/2026: slides 1, 2 e 8 sem afirmações anteriores à campanha formal.
EDITS[2] = [('Todas preservadas, com cobertura técnica; 9 modelos de GPU', 'Todas na campanha formal: 442 jobs, 9 modelos'),
            ('Cobertura técnica do desenho; a precisão estatística é avaliada separadamente.',
             'Precisão avaliada por host: meta atingida em 1.750 das 1.760 combinações.')]
NOTES[2] = ['TEMPO SUGERIDO: 55s', 'FALA',
    'A proposta não foi substituída. As onze configurações, incluindo Draco e Sirius, foram executadas com CUDA nas NVIDIA '
    'e HIP nas AMD, com as 160 condições do fatorial completo em cada job. Isso já vale para a campanha formal: 442 jobs '
    'nas onze configurações. Tempo e banda foram conferidos, lembrando que a banda é calculada a partir do mesmo tempo e '
    'não é uma segunda evidência independente.',
    '', 'MÉTODO E FONTES',
    'Proposta: docs/historico/COMPARATIVO-ETAPAS-1-2-3.md e workflow/escopo-etapa2.json. Campanha formal: '
    'workflow/campanha-formal-etapa3-20261028.json, registro-formal.jsonl e análise em '
    'manuscript/etapa3-formal/analise-final-20261030T0200Z/. Base histórica v2 (38 campanhas, 153.600 observações) '
    'preservada em reproducibility/evidence-archives/. Banda decimal: GB/s = B / (T_ms × 10^6). Executar a grade não '
    'demonstra causalidade nem comparabilidade completa entre arquiteturas.']
NOTES[1] = ['TEMPO SUGERIDO: 30s', 'FALA', '', '', 'MÉTODO E FONTES',
    'Etapa 1: PDF/PPTX da tag etapa1-2026-09-10; hashes em workflow/escopo-etapa2.json. B: 1 KiB a 256 MiB, razão 4; '
    'M: pageable/pinned; D: H2D/D2H; K: 1/4/16/64 chamadas, dividindo o mesmo B. H2D é principal. O serviço é '
    'transferência RAM/VRAM, sem leitura de arquivos nem aplicação. São onze configurações e nove modelos, preservando '
    'Draco e Sirius; não há redução para um host por modelo.']
NOTES[1][2] = ('O estudo mede o custo de transferir dados entre RAM e GPU. A pergunta é como volume, memória do host, direção '
    'e número de chamadas se associam ao tempo até a conclusão da cópia. Vou mostrar o que se confirmou desde a proposta, '
    'os resultados da campanha formal, que já foi executada, e onde queremos orientação para a Etapa 3.')
NOTES[6] = ['TEMPO SUGERIDO: 55s', 'FALA',
    'Uma dificuldade importante: no teste adversarial, o verificador antigo aceitou as 22 falhas injetadas por backend, e '
    'o protótipo forte detectou todas. Os controles sem falha passaram. Isso mostra a fraqueza do teste antigo, sem provar '
    'que as cópias históricas estivessem erradas. A versão v3, com a verificação forte, foi validada com uma matriz maior '
    'e é a usada no piloto e na campanha formal. A janela medida e o aquecimento foram registrados como realmente são.',
    '', 'MÉTODO E FONTES',
    'Jobs 833252 (Cidia, CUDA) e 833253 (Sirius, HIP): comparação entre o verificador antigo e o protótipo, com 22 casos '
    'adversariais por variante e backend. V3: jobs 833261 e 833262, com 264 casos negativos e 512 observações positivas '
    'por backend (negativos: 2 aquecimentos × 3 volumes × 2 memórias × 2 direções × 11 combinações de K e falha; '
    'controles: 4 invocações × 128 linhas). Diagnósticos fora da base de tempos. A janela começa após a sincronização '
    'prévia e inclui as K cópias bloqueantes e a sincronização final observada pelo host; cinco aquecimentos usam B '
    'inteiro nas duas direções, com K = 1. Fontes em benchmark/v3; evidência em reproducibility/evidence-archives/v3-start-20261026.tar.gz.']


def main(src, figure, out):
    with zipfile.ZipFile(src) as z:
        infos = z.infolist()
        files = {i.filename: z.read(i.filename) for i in infos}
    get = lambda n: files[n].decode("utf-8")
    put = lambda n, s: files.__setitem__(n, s.encode("utf-8"))

    for n in [n for n in files if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]:
        s = get(n)
        if f"<a:t>{esc(FOOTER_OLD)}</a:t>" in s:
            put(n, replace_texts(s, [(FOOTER_OLD, FOOTER_NEW)], n))
    for i, pairs in EDITS.items():
        put(f"ppt/slides/slide{i}.xml", replace_texts(get(f"ppt/slides/slide{i}.xml"), pairs, f"slide{i}"))
    put('ppt/slides/slide8.xml', edit_jobs_table(get('ppt/slides/slide8.xml'), VALUES, F_MET))
    put("ppt/slides/slide9.xml", main_result_slide(get("ppt/slides/slide9.xml")))
    for i, texts in NOTES.items():
        n = f"ppt/notesSlides/notesSlide{i}.xml"
        put(n, set_notes(get(n), texts, n))

    for pos, i in enumerate(ORDER, 1):
        n = f"ppt/slides/slide{i}.xml"
        put(n, re.sub(r"<a:t>\d+/10</a:t>", f"<a:t>{pos}/10</a:t>", get(n), count=1))

    rels = "ppt/slides/_rels/slide9.xml.rels"
    put(rels, get(rels).replace("</Relationships>",
        '<Relationship Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
        'Target="/ppt/media/banda-h2d-k1-cidia.png" Id="RfigBandaH2D" /></Relationships>'))
    with open(figure, "rb") as f:
        files["ppt/media/banda-h2d-k1-cidia.png"] = f.read()
    for i, (rid, path, media, descr, pairs, right, foot) in EXTRA_SLIDES.items():
        n = f'ppt/slides/slide{i}.xml'
        put(n, picture_slide(get(n), rid, descr, pairs, right, foot))
        r = f'ppt/slides/_rels/slide{i}.xml.rels'
        put(r, get(r).replace('</Relationships>', '<Relationship Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
            f'Target="/ppt/media/{media}" Id="{rid}" /></Relationships>'))
        with open(path, 'rb') as f:
            files[f'ppt/media/{media}'] = f.read()

    pres = get("ppt/presentation.xml")
    prels = get("ppt/_rels/presentation.xml.rels")
    rid = {int(m.group(1)): m.group(2) for m in re.finditer(r'Target="/ppt/slides/slide(\d+)\.xml" Id="(\w+)"', prels)}
    entries = {m.group(1): m.group(0) for m in re.finditer(r'<p:sldId id="\d+" r:id="(\w+)"[^>]*/>', pres)}
    if len(entries) != 10:
        raise SystemExit("presentation.xml: esperava 10 slides")
    lst = "<p:sldIdLst>" + "".join(entries[rid[i]] for i in ORDER) + "</p:sldIdLst>"
    put("ppt/presentation.xml", re.sub(r"<p:sldIdLst>.*?</p:sldIdLst>", lst, pres, flags=re.S))

    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        names = [i.filename for i in infos] + [n for n in files if n not in {i.filename for i in infos}]
        for n in names:
            z.writestr(n, files[n])
    print(f"{out}: {len(names)} partes; ordem dos slides de origem {ORDER}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
