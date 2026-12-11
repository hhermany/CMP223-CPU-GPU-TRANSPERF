#!/usr/bin/env python3
"""Slides da Etapa 3 (8 slides, 10 minutos) a partir do deck da Etapa 2, com a mesma identidade visual.

Regras (docs/regras/slides.md e e-mail do professor de 24/11/2026):
  - parte do arquivo presentation/etapa2-final/CMP223-Etapa2-Apresentacao.pptx: mantém fundo, rótulo vermelho,
    título, rodapé, logo do INF e faixa com "n/8"; troca só o conteúdo;
  - no máximo 8 slides, pouco texto, fonte grande (corpo >= 14 pt, título >= 24 pt);
  - nenhum número digitado à mão: todos vêm de entrega-e3/tabelas/numeros.csv (gerado por entrega-e3/R/numeros.R);
  - toda ferramenta citada aponta para o arquivo no repositório (o professor não achou o .Rmd nem o pack Guix na E2);
  - um slide próprio de dificuldades (DIFF 0 na E2);
  - nenhuma razão nem linha de referência em 1 (pergunta do professor no slide 8 da E2);
  - resposta direta a "qual placa copia mais rápido".
A fala de cada slide vai nas notas, com o tempo sugerido. A interpretação é do autor: as notas trazem a fala de
apresentação dos resultados; o autor revisa e reescreve com as próprias palavras.

Uso: python3 entrega-e3/slides/gerar_slides_e3.py [--saida entrega-e3/slides/CMP223-E3-Apresentacao.pptx]
"""
import argparse
import copy
import csv
import re
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

RAIZ = Path(__file__).resolve().parents[2]
BASE = RAIZ / 'presentation/etapa2-final/CMP223-Etapa2-Apresentacao.pptx'
FIG = RAIZ / 'entrega-e3/figuras'
NUM = RAIZ / 'entrega-e3/tabelas/numeros.csv'
ESCURO, VERMELHO, BRANCO, CINZA, VERM_CLARO = '1E1E1E', 'C60000', 'FFFFFF', '5A5A5A', 'FF8A80'
MOLDURA = {2, 3, 4, 5, 6, 13, 20}          # faixa, rótulo, título, rodapés, logo, "n/N" (iguais em todo slide da E2)
X0, LARG = Emu(503999), Emu(10872000)       # margem e largura úteis do deck da E2
Y0, YMAX = Emu(1260000), Emu(6300000)


def numeros():
    n = {}
    for r in csv.DictReader(open(NUM, encoding='utf-8')):
        v = r['valor'].replace('~', ' ').replace('$-$', '−').replace('\\%', '%').replace('$\\mu$', 'µ').replace('$< 10^{-6}$', '< 10⁻⁶').replace('\\_', '_').replace(' $\\times$ ', ' × ').replace('$\\rightarrow$', '→').replace('$\\alpha$', 'α')
        v = re.sub(r'\$(\d+)\{,\}(\d) \\times 10\^\{(-?\d+)\}\$', lambda m: m.group(1) + ',' + m.group(2) + '×10'
                   + m.group(3).translate(str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹')), v)   # notação científica (R-041)
        assert '$' not in v and '\\' not in v, (r['macro'], v)   # nenhum LaTeX nos slides
        n[r['macro']] = v
    return n


def rgb(h):
    return RGBColor.from_string(h)


LIDERES = RAIZ / 'entrega-e3/tabelas/tabela-lideres.csv'   # 1º grupo por memória, direção e tamanho (competicao.R)
FAIXAS = [('1–64 KiB', 1024, 65536), ('256 KiB–4 MiB', 262144, 4194304), ('16–256 MiB', 16777216, 268435456)]
COMBOS = [('pinned', 'H2D'), ('pinned', 'D2H'), ('pageable', 'H2D'), ('pageable', 'D2H')]
SETA = {'H2D': 'CPU→GPU', 'D2H': 'GPU→CPU'}
NB = '\u00a0'   # espaço sem quebra: "64 KiB" não se parte na tabela


def tam(b):
    return f'{b // 1048576}{NB}MiB' if b >= 1048576 else f'{b // 1024}{NB}KiB'


def faixa_txt(bs):   # tamanhos consecutivos de um líder: "1–4 MiB" ou "256 KiB"
    return tam(bs[0]) if len(bs) == 1 else (f'{tam(bs[0]).split(NB)[0]}–{tam(bs[-1])}' if tam(bs[0]).split(NB)[1] == tam(bs[-1]).split(NB)[1]
                                           else f'{tam(bs[0])}–{tam(bs[-1])}')


def lista_tam(bs):   # "4, 16 e 64 KiB e 1 MiB": números agrupados pela unidade
    def e(xs):
        return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' e ' + xs[-1]
    grupos = {}
    for b in bs:
        n, u = tam(b).split(NB); grupos.setdefault(u, []).append(n)
    return ' e '.join(f'{e(ns)} {u}' for u, ns in grupos.items())


def lideres():
    """Tabela-resposta (R-028): líder de cada memória × direção × faixa de tamanho, e onde o 1º grupo tem mais de um host."""
    L = [r | {'bytes': int(r['bytes'])} for r in csv.DictReader(open(LIDERES, encoding='utf-8'))]
    tabela = []
    for m, d in COMBOS:
        lin = [f'{m}, {SETA[d]}']
        for _, lo, hi in FAIXAS:
            rs = sorted((r for r in L if r['memoria'] == m and r['direcao'] == d and lo <= r['bytes'] <= hi), key=lambda r: r['bytes'])
            corridas = []
            for r in rs:
                if corridas and corridas[-1][0] == r['lider']:
                    corridas[-1][1].append(r['bytes'])
                else:
                    corridas.append((r['lider'], [r['bytes']]))
            lin.append(corridas[0][0] if len(corridas) == 1 else ' · '.join(f'{h} {faixa_txt(bs)}' for h, bs in corridas))
        tabela.append(lin)
    # Diferença não detectada entre o líder e outro host do 1º grupo (Welch, Holm nos 55 pares)
    grupos = {}
    for r in L:
        hs = [h.strip() for h in r['hosts'].split(',')]
        if len(hs) > 1:
            hs = sorted(hs); grupos.setdefault(', '.join(hs[:-1]) + ' e ' + hs[-1], {}).setdefault(f"{r['memoria']} {SETA[r['direcao']]}", []).append(r['bytes'])
    nd = []
    for par, cs in grupos.items():
        partes = []
        for m, d in COMBOS:
            c = f'{m} {SETA[d]}'
            if c in cs:
                partes.append(f'{c} em ' + lista_tam(sorted(cs[c])))
        nd.append(f'{par}: ' + '; '.join(partes))
    contagem = []
    for nome, lo, hi in FAIXAS:
        c = {}
        for r in L:
            if lo <= r['bytes'] <= hi:
                c[r['lider']] = c.get(r['lider'], 0) + 1
        tot = sum(c.values())
        hs = sorted(c.items(), key=lambda x: -x[1])
        contagem.append(f'{nome}: {hs[0][0]} {hs[0][1]} de {tot}' + ''.join(f', {h} {n}' for h, n in hs[1:]))
    return tabela, nd, contagem


def texto(slide, x, y, w, h, paragrafos, fundo=None, tam=16):
    """paragrafos: lista de (texto, cor, negrito, tamanho opcional)."""
    tb = slide.shapes.add_textbox(x, y, w, h)
    if fundo:
        tb.fill.solid(); tb.fill.fore_color.rgb = rgb(fundo)
    tf = tb.text_frame; tf.word_wrap = True
    for m in ('margin_left', 'margin_right'):
        setattr(tf, m, Emu(144000))
    tf.margin_top = tf.margin_bottom = Emu(90000)
    for i, p in enumerate(paragrafos):
        t, cor, neg = p[:3]; sz = p[3] if len(p) > 3 else tam
        par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        par.space_after = Pt(6)
        r = par.add_run(); r.text = t
        r.font.name = 'Arial'; r.font.size = Pt(sz); r.font.bold = neg; r.font.color.rgb = rgb(cor)
    return tb


def figura(slide, nome, x, y, w=None, h=None):
    f = FIG / nome
    if not f.exists():
        raise SystemExit(f'figura ausente: {f} (rodar entrega-e3/construir.sbatch antes)')
    pic = slide.shapes.add_picture(str(f), x, y, w, h)
    pic.name = nome   # scripts/conferir_slides.py acha o .fonte.json da figura por este nome (letra projetada, R-026)
    return pic


def moldura(slide, rotulo, titulo, n, total):
    for sh in list(slide.shapes):
        if sh.shape_id not in MOLDURA:
            sh._element.getparent().remove(sh._element)
    for sh in slide.shapes:
        if not sh.has_text_frame:
            continue
        tf = sh.text_frame
        if sh.shape_id == 3:
            tf.paragraphs[0].runs[0].text = rotulo
        elif sh.shape_id == 4:
            tf.paragraphs[0].runs[0].text = titulo
            for r in tf.paragraphs[0].runs:
                r.font.size = Pt(24)
        elif sh.shape_id == 5:
            tf.paragraphs[0].runs[0].text = 'CMP223 — Análise de Desempenho de Sistemas Computacionais · Etapa 3'
        elif sh.shape_id == 20:
            tf.paragraphs[0].runs[0].text = f'{n}/{total}'
    if slide.has_notes_slide:
        slide.notes_slide.notes_text_frame.text = ''


def notas(slide, tempo, fala):
    slide.notes_slide.notes_text_frame.text = f'TEMPO SUGERIDO: {tempo}\nFala ({tempo}): {fala}'


def montar(saida):
    N = numeros()
    prs = Presentation(str(BASE))
    total = 8
    # Remove os slides 9 e 10 da E2; os 8 primeiros são reaproveitados como moldura (fundo, rodapé, logo).
    ids = prs.slides._sldIdLst
    for sid in list(ids)[8:]:
        prs.part.drop_rel(sid.rId); ids.remove(sid)
    S = list(prs.slides)
    W = LARG

    # 1. Capa: título e pergunta fixos (docs/regras/slides.md, travas 2 e 3) e a conclusão
    s = S[0]; moldura(s, 'CMP223 · ETAPA 3 · FINAL', 'Medição experimental do custo de transferência entre RAM e GPURAM', 1, total)
    texto(s, X0, Y0, W, Emu(1150000), [
        ('Pergunta de pesquisa (a mesma da proposta)', VERM_CLARO, True, 16),
        ('Como o custo da transferência RAM→GPURAM varia com o tamanho do buffer, o modo da memória host e a '
         'granularidade das cópias nas plataformas do PCAD, e como esse comportamento se compara à direção inversa?', BRANCO, False, 15)], fundo=ESCURO)
    tabela, nd, _ = lideres()   # R-028: a resposta para as duas memórias, as duas direções e todos os tamanhos
    texto(s, X0, Emu(2470000), W, Emu(420000), [
        ('Conclusão: host mais rápido por memória, direção e tamanho (11 hosts, K = 1, jobs aprovados)', VERMELHO, True, 16)])
    linhas = [['memória, direção'] + [f[0] for f in FAIXAS]] + tabela
    tab = s.shapes.add_table(len(linhas), 4, X0, Emu(2900000), W, Emu(2300000)).table
    for c, w in enumerate([Emu(2150000), Emu(2500000), Emu(3400000), Emu(2822000)]):
        tab.columns[c].width = w
    for r, lin in enumerate(linhas):
        for c, t in enumerate(lin):
            cel = tab.cell(r, c); cel.text = ''
            cel.margin_top = cel.margin_bottom = Emu(30000)
            run = cel.text_frame.paragraphs[0].add_run(); run.text = t
            run.font.name = 'Arial'; run.font.size = Pt(14); run.font.bold = (r == 0 or c == 0)
            run.font.color.rgb = rgb(BRANCO if r == 0 else ESCURO)
            cel.fill.solid(); cel.fill.fore_color.rgb = rgb(VERMELHO if r == 0 else ('F2F2F2' if r % 2 else 'FFFFFF'))
    texto(s, X0, Emu(5420000), W, Emu(850000), [
        ('Diferença não detectada entre o líder e o 2º: ' + ' · '.join(nd) + '.', ESCURO, False, 14)])
    notas(s, '60 s', 'Meu trabalho mede quanto tempo leva copiar dados entre a RAM e a memória da GPU nas máquinas do '
          'PCAD. A pergunta é a mesma da proposta. O host é um dos fatores: para cada tamanho, mostro qual copia mais rápido, '
          'com intervalo de confiança, e nos próximos slides por que o líder muda.')

    # 2. Ambiente e projeto experimental
    s = S[1]; moldura(s, 'AMBIENTE E PROJETO EXPERIMENTAL', '11 máquinas, 160 condições, cada job conferido antes de entrar', 2, total)
    figura(s, 'D1s-desenho-slide.png', X0, Y0, w=Inches(8.3), h=Inches(5.15))
    texto(s, Emu(8100000), Y0, Emu(3280000), Emu(4700000), [
        ('O que se mede', VERM_CLARO, True, 16),
        ('Tempo de copiar o buffer inteiro, visto pelo host, num microbenchmark próprio (CUDA e HIP).', BRANCO, False, 14),
        ('Fatores', VERM_CLARO, True, 16),
        ('Tamanho (10) × memória (2) × direção (2) × chamadas K (4) = 160 condições, em ordem sorteada, 30 vezes por job.', BRANCO, False, 14),
        ('Réplica = job', VERM_CLARO, True, 16),
        (f'De {N["nJMin"]} a {N["nJMax"]} jobs aprovados por máquina, dimensionados por piloto.', BRANCO, False, 14)], fundo=ESCURO)
    notas(s, '70 s', 'São 11 máquinas, de Gen2 a Gen4. Cada job mede as 160 condições juntas, em ordem sorteada, 30 vezes. '
          'A unidade estatística é o job. A máquina é um fator observado: GPU, CPU, enlace e driver mudam juntos, então a '
          'comparação entre máquinas é de sistemas completos. No diagrama, as caixas claras são os níveis da coleta e as '
          'escuras, as duas comparações: entre hosts na mesma condição, e dentro do host pela diferença no mesmo job.')

    # 3. Verificação dos jobs
    s = S[2]; moldura(s, 'VERIFICAÇÃO DAS MEDIDAS', f'Cada job é conferido no próprio nó: {N["nVerReprovados"]} de {N["nVerJobs"]} reprovados e repostos', 3, total)
    texto(s, X0, Y0, Emu(5300000), Emu(4700000), [
        ('Regras fixadas antes da coleta (Aula 22)', VERM_CLARO, True, 16),
        ('R1: tendência ou dependência entre repetições em mais de 10% das condições.', BRANCO, False, 15),
        ('R2: média do job fora da faixa dos jobs anteriores em mais de 10% das condições.', BRANCO, False, 15),
        ('Reprovado não é apagado: fica guardado e o workload agenda outro job.', BRANCO, False, 15),
        ('Regras aplicadas por scripts/verificar_medidas.py.', BRANCO, False, 15)], fundo=ESCURO)
    texto(s, Emu(6000000), Y0, Emu(5300000), Emu(4700000), [
        ('Reprovados por máquina', VERMELHO, True, 16),
        (N['nVerPorHost'], ESCURO, False, 14),
        (f'Só com os aprovados, a média muda mais de 1% em {N["nSensCondAcimaUm"]} de {N["nSensCondTotal"]} combinações (máx. {N["nSensDeltaMaxSinal"]}%, {N["nSensDeltaMaxHost"]}).', ESCURO, False, 14),
        (f'Meta de ±5% atingida em {N["nMetaAtingida"]} das 1.760 combinações.', ESCURO, True, 14)])
    notas(s, '70 s', 'Na Etapa 2 as repetições foram aceitas sem conferência. Agora cada job confere, no fim, se as 30 '
          'repetições são réplicas: sem tendência e sem dependência, e se a média não fugiu dos jobs anteriores. As regras '
          'foram fixadas antes. O job reprovado fica guardado e outro é agendado.')

    # 4. Tempo por host
    s = S[3]; moldura(s, 'TEMPO POR HOST', 'Tempo de cópia por host em 4 KiB, 1 MiB e 256 MiB', 4, total)
    figura(s, 'F10s-tempo-3-tamanhos-slide.png', X0, Y0, w=Inches(11.85), h=Inches(4.6))   # no tamanho exato em que foi salva (R-026)
    texto(s, X0, Emu(5650000), W, Emu(600000), [
        (f'1 KiB: {N["nLiderUmKiB"]} em {N["nTempoLiderUmKiB"]} µs · 256 MiB: {N["nLiderDuzentosMiB"]} em '
         f'{N["nTempoLiderDuzentosMiB"]} ms ({N["nVazaoLiderDuzentosMiB"]} GB/s). Barras a partir de zero, IC95%, cada ponto é um job.', ESCURO, True, 15)])
    notas(s, '90 s', 'Tempo de uma cópia, memória pinned, CPU para GPU, uma chamada, em três tamanhos. '
          'Em cópias pequenas, ganha quem tem o menor custo fixo por chamada; em grandes, quem tem o enlace mais largo. As '
          'GPUs AMD são as mais lentas em 1 KiB e as mais rápidas em 256 MiB. Em vermelho, o líder e quem não se distingue '
          'dele.')

    # 5. O modelo do experimento (Aulas 23 a 25; aula de 30/11: "construir o modelo é o mais importante da disciplina")
    s = S[4]; moldura(s, 'MODELO DO EXPERIMENTO (AULAS 23 A 25)', 'Modelo do tempo de cópia e erro de previsão', 5, total)
    texto(s, X0, Y0, Emu(7300000), Emu(900000), [
        ('t = Σₛ [B/K ∈ s]·(fₛ + (K−1)·nₛ) + B/β(B)', BRANCO, True, 18),
        ('1ª chamada + cada chamada seguinte, pelo tamanho do pedaço B/K, + bytes/banda (nós em '
         + N.get('nVCNos', '?').replace('~', ' ') + ')', VERM_CLARO, False, 14)], fundo=ESCURO)
    linhas = [
        ('Modelo testado', 'Parâmetros', 'Erro nos jobs fora do ajuste'),
        ('Só estatístico (ANOVA podada)', N.get('nMFParAnovaUm', '?'), N.get('nMFErroAnovaUm', '?') + '%'),
        ('Físico, 3 parâmetros (sem o pedaço)', N.get('nMFParHockney', '?'), N.get('nMFErroHockney', '?') + '%'),
        ('Físico, custo por chamada pelo pedaço', N.get('nMFParSeis', '?'), N.get('nMFErroSeis', '?') + '%'),
        ('Anterior (v4)', N.get('nMFParEsc', '?'), N.get('nVCTesteVQuatro', '?') + '%'),
        ('Escolhido (v5)', N.get('nVCParTotal', '?'), N.get('nVCTeste', '?') + '%'),
    ]
    tab = s.shapes.add_table(len(linhas), 3, X0, Emu(2450000), Emu(7300000), Emu(1900000)).table
    for c, w in enumerate([Emu(3700000), Emu(1400000), Emu(2200000)]):
        tab.columns[c].width = w
    for r, lin in enumerate(linhas):
        for c, t in enumerate(lin):
            cel = tab.cell(r, c); cel.text = ''
            run = cel.text_frame.paragraphs[0].add_run(); run.text = t
            run.font.name = 'Arial'; run.font.size = Pt(14); run.font.bold = (r == 0 or r == len(linhas) - 1)
            run.font.color.rgb = rgb(BRANCO if r == 0 else (VERMELHO if r == len(linhas) - 1 else ESCURO))
            cel.fill.solid(); cel.fill.fore_color.rgb = rgb(VERMELHO if r == 0 else ('F2F2F2' if r % 2 else 'FFFFFF'))
    figura(s, 'M13s-alfa-por-pedaco-slide.png', Emu(7950000), Y0, w=Inches(3.75), h=Inches(3.7))
    texto(s, X0, Emu(4700000), W, Emu(1500000), [
        (f'O que pesa: tamanho B {N.get("nMFVarB", "?")}% da variação, chamadas K {N.get("nMFVarK", "?")}%, B × K {N.get("nMFVarBK", "?")}%, '
         f'máquina {N.get("nMFVarHost", "?")}%. Os resíduos do modelo de 3 parâmetros tinham forma: faltava o pedaço, não era ruído '
         '(5 testes, nenhum job descartado).', BRANCO, False, 14),
        ('Protocolo registrado após análise exploratória: ' + N.get('nVCCand', '?') + ' candidatos, validação cruzada em 2 campanhas; '
         'melhor dentro da grade registrada (confirmação condicionada). Fora do ajuste: ' + N.get('nVCTesteNvidia', '?') + '% NVIDIA, ' + N.get('nVCTesteAmd', '?') + '% AMD; '
         + N.get('nVCExterno', '?') + '% em outra campanha. Baseline (mediana de cada célula): ' + N.get('nMVBaseMediana', '?')
         + '%; o modelo fica a ' + N.get('nMVRazaoConfMediana', '?') + '× ele.', VERM_CLARO, True, 14)], fundo=ESCURO)
    notas(s, '90 s', 'Este é o modelo do experimento. O tempo de uma cópia é o custo da primeira chamada, mais o custo de '
          'cada chamada seguinte, os dois dependendo do tamanho de cada pedaço, mais os bytes divididos pela banda, que muda '
          'com o tamanho total. Testei um modelo só estatístico, com os fatores como categorias: ele diz o que pesa, o tamanho '
          'e o número de chamadas, mas erra muito, porque não tem a forma física. O modelo de três parâmetros erra menos, mas '
          'os resíduos tinham forma; com cinco testes vi que o problema era do modelo e não do experimento: o custo de cada '
          'chamada muda com o tamanho do pedaço. Para escolher a forma final, registrei um protocolo antes de calcular: mais de '
          'mil candidatos, todos com as restrições físicas, validação cruzada só nos jobs de ajuste, repetida do zero em outra '
          'campanha, e o mais simples que fica a um erro-padrão do melhor nas duas. Só um passou, e é o melhor nas duas. '
          'Ressalva honesta: a família escolhida entrou porque uma análise exploratória anterior já tinha visto um modelo '
          'dela nos jobs de teste; por isso o resultado é uma confirmação condicionada, não cega. Ele prevê os jobs que '
          'ficaram fora do ajuste perto do baseline de prever cada condição pela própria mediana, que não é um limite. É o '
          'melhor candidato dentro da grade e do protocolo registrados, e está na borda da grade: modelos um pouco maiores, '
          'avaliados depois, erram centésimos de ponto a menos. A causa física dos custos não foi confirmada.')

    # 6. Pinned × pageable e fracionamento
    s = S[5]; moldura(s, 'MEMÓRIA E GRANULARIDADE', 'Diferença entre memórias (pageable − pinned) e custo de dividir a cópia', 6, total)
    figura(s, 'G1s-memoria-slide.png', X0, Y0, w=Inches(5.85), h=Inches(3.55))
    figura(s, 'G3s-granularidade-slide.png', Emu(6020000), Y0, w=Inches(5.85), h=Inches(3.55))
    texto(s, X0, Emu(4820000), W, Emu(1450000), [
        (f'Em 256 MiB, a memória pinned economiza de {N["nGanhoPinnedHtwoDMin"]} a {N["nGanhoPinnedHtwoDMax"]} ms por cópia '
         f'CPU→GPU; até 16 KiB nas NVIDIA, a pageable é mais rápida por {N["nPageableVenceMin"]} a {N["nPageableVenceMax"]} µs.', BRANCO, False, 15),
        (f'Dividir 1 KiB em 64 chamadas custa de {N["nFracUmKiBMin"]} µs a {N["nFracUmKiBMax"]} ms a mais.', BRANCO, False, 15),
        ('Comparação pela diferença medida no mesmo job (blocking), nunca pela razão.', VERM_CLARO, True, 14)], fundo=ESCURO)
    notas(s, '70 s', 'Dentro de cada máquina, comparo as alternativas no mesmo job, pela diferença em tempo. Pinned ganha '
          'dezenas de milissegundos nas cópias grandes e perde por frações de microssegundo nas pequenas. Fracionar uma '
          'cópia pequena custa caro. Os gráficos mostram três hosts representativos (Cidia, Grace2 e Sirius); os 11 estão no '
          'relatório.')

    # 7. Dificuldades e soluções (DIFF 0 na E2)
    s = S[6]; moldura(s, 'DIFICULDADES E SOLUÇÕES', 'Problemas encontrados e soluções', 7, total)
    itens = [
        ('Repetições aceitas sem conferência (E2)', 'Verificação R1/R2 dentro de cada job, com reposição', 'scripts/verificar_medidas.py'),
        ('Aquecimento misturado às medidas', 'Passadas de aquecimento à parte; número escolhido por piloto (Jain, cap. 25)', 'entrega-e3/R/aquecimento_jain.R'),
        ('Pacote da E2 sem o .Rmd e o pack Guix', 'Pacote sem links, até 16 MB: último commit, histórico do Git e SHA-256 dos dados; script confere cada arquivo citado', 'scripts/empacotar_moodle.sbatch'),
        ('Grace2 é ARM: o R do Guix não roda lá', 'Gráficos do job adiados e gerados num nó x86', 'workflow/graficos-pendentes.sbatch'),
        ('Resíduos do modelo com forma, não ruído', '5 testes: experimento válido; modelo ganhou o tamanho do pedaço B/K', 'docs/INVESTIGACAO-RESIDUOS-20261126.md'),
        ('Build travado no R (34 threads num nó cheio)', 'Threads fixadas em 1 dentro do env -i; build completo', 'entrega-e3/construir.sbatch'),
    ]
    y = Y0
    passo = Emu((YMAX - Y0) // len(itens))
    for prob, sol, ev in itens:
        texto(s, X0, y, Emu(3500000), Emu(passo - 80000), [(prob, BRANCO, True, 14)], fundo=ESCURO)
        texto(s, Emu(4100000), y, Emu(4000000), Emu(passo - 80000), [(sol, ESCURO, False, 14)])
        texto(s, Emu(8200000), y, Emu(3200000), Emu(passo - 80000), [(ev, VERMELHO, False, 14)])
        y += passo
    notas(s, '60 s', 'Seis dificuldades, cada uma com a solução e o arquivo que a comprova no repositório. As duas últimas '
          'são desta etapa: os resíduos do modelo tinham forma, e os cinco testes mostraram que o experimento é válido e que '
          'faltava ao modelo o tamanho de cada pedaço; e o build travava porque o R abria 34 threads num nó ocupado. '
          f'Se perguntarem do Poti2 e do Tupi4 ({N.get("nVazaoFichaPotiDois", "?")} GB/s, abaixo de 28/10): o teste A/B no mesmo job mediu o mesmo com as duas '
          'versões do benchmark, então mudou o nó, não o código.')

    # 8. Conclusão, recomendações e reprodução
    s = S[7]; moldura(s, 'CONCLUSÃO E REPRODUÇÃO', 'Conclusão, recomendações e reprodução', 8, total)
    texto(s, X0, Y0, W, Emu(2400000), [
        ('Conclusão', VERM_CLARO, True, 16),
        ('Condições lideradas em cada faixa de tamanho (pinned e pageable, CPU→GPU e GPU→CPU): ' + '; '.join(lideres()[2]) + '. Caso a caso: slide 1.', BRANCO, True, 16),
        (f'{N["nNuncaLideramLista"]} não lideram em nenhuma das 160 condições.', BRANCO, False, 15),
        ('Modelo do experimento: erro de ' + N.get('nMVErroNvidia', '?') + '% (NVIDIA) e ' + N.get('nMVErroAmd', '?')
         + '% (AMD) fora do ajuste; ' + N.get('nMVErroExterno', '?') + '% em outra campanha.', VERM_CLARO, True, 15),
        ('Cópias pequenas: agrupe. Cópias grandes: use memória pinned. Comparar máquinas: meça, não use a ficha técnica.', BRANCO, False, 15)], fundo=ESCURO)
    texto(s, X0, Emu(3500000), W, Emu(2600000), [
        ('Reproduzir tudo com um comando', VERMELHO, True, 16),
        ('sbatch entrega-e3/construir.sbatch', ESCURO, True, 15),
        ('Ferramentas: CUDA/HIP (benchmark) · Slurm (todos os jobs) · Guix (todo o R) · R/tidyverse · RMarkdown (caderno) · Python (só biblioteca padrão) · Git · LaTeX', ESCURO, False, 14),
        ('Uso de IA (os 6 itens do enunciado; detalhe na última seção do relatório)', VERMELHO, True, 14),
        ('(1) Claude Code e ChatGPT/Codex; (2) autonomia supervisionada, cada passo em commit; (3) dados: o repositório e os '
         'dados brutos do PCAD; (4) só entra o que o pipeline reproduz; (5) conferi cada número e figura; (6) scripts, figuras '
         'e rascunhos dos textos com IA; desenho do workload, revisão, decisões e interpretação final minhas.', ESCURO, False, 14)])
    notas(s, '60 s', 'Resumo: o host mais rápido muda com o tamanho da cópia, e o modelo do experimento explica por quê: custo fixo, custo de cada chamada, que depende do tamanho do pedaço, e bytes divididos pela banda. Tudo o que mostrei sai de um comando, a partir '
          'dos dados brutos, num ambiente fixado; os arquivos estão no pacote entregue.')

    prs.save(str(saida))
    print('SLIDES_OK', saida)


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--saida', type=Path, default=RAIZ / 'entrega-e3/slides/CMP223-E3-Apresentacao.pptx')
    montar(a.parse_args().saida)
