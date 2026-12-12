#!/usr/bin/env python3
"""Slides da Etapa 3 (8 slides, 10 minutos), refeitos do zero em 12/12/2026 por decisão do autor.

Decisão do autor (12/12/2026, docs/regras/slides.md): o deck anterior, na identidade da E2, ficou poluído, com caixas
escuras e letra pequena para um projetor ruim. O novo deck:
  - conta uma história só, a partir do que a E2 não respondeu, e mantém o título e a pergunta fixos da proposta;
  - fundo branco, texto preto, Arial, logo do INF e rodapé discreto; nenhuma caixa escura;
  - títulos que dizem o fato, com o número medido e a unidade, sem pergunta e sem slogan;
  - título >= 30 pt, texto >= 18 pt, letra projetada das figuras >= 18 pt; uma figura por slide, no máximo 2 painéis;
  - nenhum número digitado: os números vêm de entrega-e3/tabelas/numeros.csv (macros do relatório),
    entrega-e3/tabelas/slides-valores.csv (gerado por entrega-e3/R/slides_e3.R, junto com as figuras S*) e das
    tabelas do projeto e do hardware;
  - nunca o termo "take away" nem rótulo parecido; a mensagem final é uma frase;
  - fala de cada slide nas notas, com o tempo sugerido, para o autor ensaiar e reescrever com as próprias palavras.
Conferido por scripts/conferir_slides.py.

Uso: python3 entrega-e3/slides/gerar_slides_e3.py [--saida entrega-e3/slides/CMP223-E3-Apresentacao.pptx]
"""
import argparse
import csv
import io
import json
import re
import zipfile
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

RAIZ = Path(__file__).resolve().parents[2]
TAB = RAIZ / 'entrega-e3/tabelas'
FIG = RAIZ / 'entrega-e3/figuras'
HW = RAIZ / 'manuscript/etapa3-revisao-20261121/hardware-ordem-e-controles.csv'
DECK_E2 = RAIZ / 'presentation/etapa2-final/CMP223-Etapa2-Apresentacao.pptx'   # só a fonte do logo do INF
TITULO = 'Medição experimental do custo de transferência entre RAM e GPURAM'
PERGUNTA = ('Como o custo da transferência RAM→GPURAM varia com o tamanho do buffer, o modo da memória host e a '
            'granularidade das cópias nas plataformas do PCAD, e como esse comportamento se compara à direção inversa?')
RODAPE = 'CMP223 — Análise de Desempenho · Henrique Hermany · PPGC/UFRGS'
PRETO, CINZA, AZUL = '111111', '555555', '0072B2'
W, H = 13.333, 7.5
X0, LARG = 0.6, 12.1
TOTAL = 8


def numeros():
    n = {}
    for r in csv.DictReader(open(TAB / 'numeros.csv', encoding='utf-8')):
        v = r['valor'].replace('~', ' ').replace('$-$', '−').replace('\\%', '%').replace('$\\mu$', 'µ').replace('\\_', '_')
        n[r['macro']] = v
    for r in csv.DictReader(open(TAB / 'slides-valores.csv', encoding='utf-8')):
        n[r['chave']] = r['valor']
    return n


def mil(x):
    return f'{x:,}'.replace(',', '.')


def rgb(h):
    return RGBColor.from_string(h)


def texto(slide, x, y, w, h, linhas, tam=24, cor=PRETO, negrito=False, alinh=PP_ALIGN.LEFT, ancora=MSO_ANCHOR.TOP,
          espaco=6, nome=None):
    """linhas: lista de parágrafos; cada um é str ou lista de (texto, {opções}) com tam/cor/negrito por trecho."""
    caixa = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if nome:
        caixa.name = nome
    tf = caixa.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = ancora
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, lin in enumerate(linhas):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = alinh
        p.space_after = Pt(espaco)
        for trecho, op in ([(lin, {})] if isinstance(lin, str) else lin):
            r = p.add_run()
            r.text = trecho
            f = r.font
            f.name = 'Arial'
            f.size = Pt(op.get('tam', tam))
            f.bold = op.get('negrito', negrito)
            f.color.rgb = rgb(op.get('cor', cor))
    return caixa


def figura(slide, nome, x, y):
    """Coloca a figura no tamanho exato em que foi salva (a letra do arquivo é a letra projetada)."""
    meta = json.loads((FIG / nome.replace('.png', '.fonte.json')).read_text())
    pic = slide.shapes.add_picture(str(FIG / nome), Inches(x), Inches(y), Inches(meta['largura_in']), Inches(meta['altura_in']))
    pic.name = nome
    return y + meta['altura_in']


def logo():
    with zipfile.ZipFile(DECK_E2) as z:
        return io.BytesIO(z.read('ppt/media/image.png'))


def regua(slide, x1, y1, x2, y2, cor='DDDDDD', pt=1.0):
    ln = slide.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    ln.line.color.rgb = rgb(cor)
    ln.line.width = Pt(pt)


def novo_slide(prs, i, titulo, tam_titulo=32):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb('FFFFFF')
    if titulo:
        texto(s, X0, 0.36, LARG, 1.0, [titulo], tam=tam_titulo, negrito=True, nome='Título')
    regua(s, X0, 7.0, W - X0, 7.0)
    texto(s, X0, 7.08, 9.0, 0.3, [RODAPE], tam=12, cor=CINZA, nome='Rodapé')
    texto(s, W - X0 - 1.9, 7.08, 0.6, 0.3, [f'{i}/{TOTAL}'], tam=12, cor=CINZA, alinh=PP_ALIGN.RIGHT, nome='Número')
    s.shapes.add_picture(logo(), Inches(W - X0 - 1.15), Inches(7.04), height=Inches(0.36)).name = 'Logo INF'
    return s


def notas(s, minutos, fala):
    s.notes_slide.notes_text_frame.text = f'TEMPO SUGERIDO: {minutos}\n\n' + re.sub(r'(?<!\n)\n(?!\n)', ' ', fala.strip())


def main(saida):
    n = numeros()
    hw = {r['host']: r for r in csv.DictReader(open(HW, encoding='utf-8'))}
    hosts = len(hw)
    proj = list(csv.DictReader(open(TAB / 'projeto-condicoes.csv', encoding='utf-8')))
    tam_b = sorted({int(r['B_bytes']) for r in proj})
    ks = sorted({int(r['K']) for r in proj})
    mems, dirs = sorted({r['M'] for r in proj}), sorted({r['D'] for r in proj})
    nrep, naq = {r['N_repeticoes'] for r in proj}, {r['aquecimentos'] for r in proj}
    assert len(nrep) == len(naq) == 1
    nrep, naq = nrep.pop(), naq.pop()
    cond = len({(r['B_bytes'], r['M'], r['D'], r['K']) for r in proj})
    assert cond == len(tam_b) * len(ks) * len(mems) * len(dirs) == int(n['nProjCondicoes']), cond
    combin = mil(cond * hosts)

    def rot(b):
        return f'{b // 2**20} MiB' if b >= 2**20 else f'{b // 2**10} KiB'

    def g(h):
        return n['gpu_' + h]

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)

    def caixa(sl, x, y, w, h, linhas, tam=18, cor_borda=AZUL):
        c = sl.shapes.add_shape(5, Inches(x), Inches(y), Inches(w), Inches(h))
        c.fill.background()
        c.line.color.rgb = rgb(cor_borda)
        c.line.width = Pt(2)
        texto(sl, x + 0.08, y + 0.05, w - 0.16, h - 0.1, linhas, tam=tam, alinh=PP_ALIGN.CENTER, ancora=MSO_ANCHOR.MIDDLE)

    def seta(sl, x1, y1, x2, y2):
        ln = sl.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        ln.line.color.rgb = rgb(AZUL)
        ln.line.width = Pt(2.25)
        ln.line._get_or_add_ln().append(__import__('lxml.etree', fromlist=['etree']).fromstring(
            '<a:tailEnd xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" type="triangle"/>'))

    # 1 ── capa: título e pergunta fixos da proposta
    s = novo_slide(prs, 1, None)
    texto(s, X0, 0.9, LARG, 1.4, [TITULO], tam=40, negrito=True, nome='Título')
    texto(s, X0, 2.6, LARG, 1.6, [PERGUNTA], tam=24, cor='333333', nome='Pergunta')
    texto(s, X0, 4.45, LARG, 0.5, [f'Um microbenchmark de cópia entre CPU e GPU, medido em {hosts} máquinas do PCAD.'], tam=24)
    texto(s, X0, 5.55, LARG, 0.9, [[('Henrique Hermany', {'negrito': True}), ('  ·  Grupo H  ·  Prof. Lucas Mello Schnorr', {})],
                                  'CMP223 — Análise de Desempenho de Sistemas Computacionais · Etapa 3 · PPGC/UFRGS'],
          tam=20, cor=CINZA, nome='Autor')
    notas(s, '30 segundos', f"""
Este trabalho mede quanto tempo leva copiar dados entre a memória do computador e a memória da placa de vídeo, a GPU,
em {hosts} máquinas do PCAD. A pergunta é a da proposta: como esse tempo muda com o tamanho da cópia, com o tipo de
memória, com o número de pedaços em que a cópia é feita, e com a direção.

Vou mostrar o que medimos, como medimos, o que apareceu durante os testes, quem copia mais rápido, quando vale usar
memória pinned, o que explica o tempo, e as conclusões.""")

    # 2 ── o que foi medido: métrica, fatores e níveis, máquinas
    gpus = sorted({h['gpu'] for h in hw.values()})
    s = novo_slide(prs, 2, 'O que foi medido')
    texto(s, X0, 1.25, 5.9, 0.9, ['O tempo de copiar dados da memória do computador (CPU) para a memória da placa (GPU), e de volta.'], tam=20)
    texto(s, X0, 2.5, 5.9, 0.4, [[('Os dois tipos de memória do computador', {'negrito': True})]], tam=18)
    texto(s, X0, 2.8, 1.6, 0.4, ['pageable'], tam=18, cor=CINZA)
    caixa(s, X0, 3.2, 1.7, 0.95, ['memória comum'])
    seta(s, X0 + 1.7, 3.67, X0 + 2.05, 3.67)
    caixa(s, X0 + 2.05, 3.2, 1.7, 0.95, ['CPU copia para área fixa'])
    seta(s, X0 + 3.75, 3.67, X0 + 4.1, 3.67)
    caixa(s, X0 + 4.1, 3.2, 1.7, 0.95, ['GPU busca pelo PCIe'])
    texto(s, X0, 4.4, 1.6, 0.4, ['pinned'], tam=18, cor=CINZA)
    caixa(s, X0, 4.8, 1.7, 0.95, ['memória fixa'])
    seta(s, X0 + 1.7, 5.27, X0 + 4.1, 5.27)
    caixa(s, X0 + 4.1, 4.8, 1.7, 0.95, ['GPU busca pelo PCIe'])
    regua(s, X0 + 6.15, 1.35, X0 + 6.15, 6.7, pt=1.5)
    xr, wr = X0 + 6.45, LARG - 6.45

    def lista(bs):
        kib = [str(b // 2**10) for b in bs if b < 2**20]
        mib = [str(b // 2**20) for b in bs if b >= 2**20]
        e = lambda xs: ', '.join(xs[:-1]) + ' e ' + xs[-1]
        return f'{e(kib)} KiB; {e(mib)} MiB'
    texto(s, xr, 1.3, wr, 5.5, [
        [('Fatores e níveis', {'negrito': True})],
        [('Tamanho (10): ', {'negrito': True}), (lista(tam_b), {})],
        [('Memória (2): ', {'negrito': True}), ('pageable ou pinned', {})],
        [('Direção (2): ', {'negrito': True}), ('CPU→GPU ou GPU→CPU', {})],
        [('Chamadas (4): ', {'negrito': True}), (f'a mesma cópia em {", ".join(map(str, ks[:-1]))} ou {ks[-1]} pedaços', {})],
        [(f'Máquinas ({hosts}), {len(gpus)} GPUs: ', {'negrito': True}), (', '.join(gpus[:-1]) + ' e ' + gpus[-1], {})],
    ], tam=20, espaco=9)
    notas(s, '1 minuto', f"""
A métrica é o tempo de uma cópia, medido pelo computador do início ao fim da cópia.

À esquerda, o que muda entre os dois tipos de memória. Na memória comum, a pageable, a CPU primeiro copia os dados
para uma área fixa, e só então a GPU busca os dados pelo barramento PCIe. Na memória pinned, os dados já estão numa
área fixa, e a GPU busca direto.

À direita, os fatores e os níveis: {len(tam_b)} tamanhos, de {rot(tam_b[0])} a {rot(tam_b[-1])}, cada um quatro vezes o
anterior; os dois tipos de memória; as duas direções; e a mesma cópia feita em 1, 4, 16 ou 64 pedaços. Medimos tudo em
{hosts} máquinas do PCAD, com {len(gpus)} modelos de GPU, da NVIDIA e da AMD, das mais antigas às atuais.""")

    # 3 ── como foi medido: projeto experimental, controle, ferramentas
    s = novo_slide(prs, 3, 'Como foi medido')
    col = 6.4
    texto(s, X0, 1.3, col, 5.5, [
        [('Fatorial completo: ', {'negrito': True}), (f'{len(tam_b)} × {len(mems)} × {len(dirs)} × {len(ks)} = {cond} condições, todas medidas em todas as máquinas', {})],
        [('Ordem sorteada ', {'negrito': True}), (f'a cada repetição; {nrep} repetições por job', {})],
        [('Fixado: ', {'negrito': True}), ('nó só para o teste, processo na CPU 0, aquecimento antes de medir', {})],
        [(f'{n["nVerJobs"]} jobs, {n["nVerMedicoes"]} medidas, {n["nVerCopiasMilhoes"]} milhões de cópias', {'negrito': True, 'cor': AZUL})],
    ], tam=20, espaco=12)
    regua(s, X0 + col + 0.2, 1.35, X0 + col + 0.2, 6.7, pt=1.5)
    passos = [f'Piloto: quantos jobs cada máquina precisa ({n["nJMin"]} a {n["nJMax"]})',
              f'Job no Slurm: {cond} condições × {nrep}, em ordem sorteada',
              f'Teste no próprio nó, com regras escritas antes: {n["nVerReprovados"]} jobs refeitos',
              'Análise em R e RMarkdown, ambiente fixo (Guix): um comando refaz tudo']
    xb, wb = X0 + col + 0.5, LARG - col - 0.5
    for k, ptxt in enumerate(passos):
        y = 1.35 + k * 1.35
        caixa(s, xb, y, wb, 1.0, [ptxt], tam=18)
        if k < len(passos) - 1:
            seta(s, xb + wb / 2, y + 1.0, xb + wb / 2, y + 1.35)
    notas(s, '1 minuto e 15 segundos', f"""
O projeto é um fatorial completo: os {len(tam_b)} tamanhos, os 2 tipos de memória, as 2 direções e os 4 números de
pedaços, combinados, dão {cond} condições, e todas foram medidas em todas as máquinas. Só assim dá para ver como um fator
muda o efeito do outro. A ordem das condições é sorteada a cada repetição, para que nada dependa da ordem.

Fixei o que podia: o nó fica só para o teste, o processo roda na CPU 0, e há um aquecimento antes de medir.

À direita, o caminho de cada medida. Um piloto disse quantos jobs cada máquina precisava para a precisão pedida, de
{n["nJMin"]} a {n["nJMax"]}. Cada job roda as {cond} condições {nrep} vezes. No fim do job, um teste com regras escritas
antes da coleta confere se a máquina se comportou bem; {n["nVerReprovados"]} jobs foram reprovados e refeitos. A análise
roda em R, num ambiente fixo, e um comando refaz todas as tabelas e figuras a partir dos dados.

Ao todo: {n["nVerJobs"]} jobs, {n["nVerMedicoes"]} medidas e {n["nVerCopiasMilhoes"]} milhões de cópias.""")

    # 4 ── quantos jobs cada máquina precisou, e os descartados (Seções 4.4 e 4.6 do relatório)
    s = novo_slide(prs, 4, 'Quantos jobs cada máquina precisou')
    texto(s, X0, 1.0, LARG, 0.4, ['Campanha final. Máquinas na ordem de hardware do relatório.'], tam=18, cor=CINZA)
    y = figura(s, 'S4-jobs-por-maquina.png', X0, 1.4)
    texto(s, X0, y + 0.08, LARG, 1.1, [
        [('Um piloto definiu o número de jobs; um teste no nó ', {}), (f'reprovou e refez {n["nVerReprovados"]} de {n["nVerJobs"]}', {'negrito': True}),
         ('. Na meta de precisão: ', {}), (f'{n["nMetaAtingida"]} de {combin}.', {'negrito': True, 'cor': AZUL})]], tam=20)
    notas(s, '1 minuto e 15 segundos', f"""
Cada máquina precisou de um número diferente de jobs. Um piloto, feito antes da campanha, mediu quanto a média varia de
um job para outro em cada máquina e calculou quantos jobs eram necessários para a precisão pedida na proposta. Por isso
o Grace2 precisou de {n["nJMax"]} jobs, e outras máquinas de bem menos.

Em azul, os jobs aprovados; em laranja, os reprovados. No fim de cada job, um teste com regras escritas antes da coleta
verifica, no próprio nó, se a máquina se comportou bem: se o tempo mudava ao longo do job, ou se o job inteiro ficou
fora do padrão dos outros jobs da mesma máquina. {n["nVerReprovados"]} de {n["nVerJobs"]} jobs foram reprovados, ficaram
guardados, e outros jobs foram rodados no lugar. Esse foi o principal aprendizado: verificar cada job antes de resumir.

No fim, {n["nMetaAtingida"]} das {combin} combinações de máquina e condição atingiram a precisão pedida.""")

    # 5 ── as 11 máquinas, pinned × pageable, curta/média/longa (Figura F10 do relatório)
    s = novo_slide(prs, 5, 'Quem copia mais rápido, com pinned e com pageable')
    texto(s, X0, 1.0, LARG, 0.4, ['CPU→GPU, uma chamada; média dos jobs e IC95%. Máquinas na ordem de hardware do relatório.'], tam=18, cor=CINZA)
    y = figura(s, 'S5-maquinas-pinned-pageable.png', X0, 1.4)
    texto(s, X0, y + 0.05, LARG, 1.0, [
        [('Mais rápidas com pinned: ', {'negrito': True}),
         (f'curta, {g("poti2")}; média, {g("grace2")}; longa, {g("sirius")}.', {})]], tam=20)
    notas(s, '1 minuto e 45 segundos', f"""
Este é o resultado principal: as {hosts} máquinas, em três tamanhos de cópia, com as duas memórias. Cada linha é uma
máquina, da pior para a melhor em hardware. O círculo azul é o tempo com memória pinned, o triângulo laranja com
pageable; o traço cinza mostra a diferença entre as duas na mesma máquina. O eixo começa no zero, e menor é melhor.

Na cópia curta, de 4 KiB, as mais rápidas são a RTX 4070 do Poti2 e a RTX 4090 do Tupi4, em torno de 4 µs. As duas RX
7900 XT, da AMD, ficam perto de 40 µs. Pinned e pageable quase se sobrepõem: nas curtas, o tipo de memória quase não
importa.

Na média, de 1 MiB, lidera a {n["lid_pinned_1MiB"]}. E na longa, de 256 MiB, a {n["lid_pinned_256MiB"]}, a mesma placa
que era a mais lenta nas curtas. A RTX 4090, a placa mais cara, não ganha da RTX 4070 em nenhum tamanho.

Nas médias e longas, a pinned ganha muito nas máquinas antigas, como o Beagle e o Draco3: em 256 MiB, até
{n["nGanhoPinnedHtwoDMax"]} ms a menos. Nas máquinas novas, a diferença é pequena. Então não é só a placa: a CPU e o
caminho até a placa também decidem o tempo.""")

    # 6 ── quanto custa dividir a cópia (Seção 5.5 do relatório)
    s = novo_slide(prs, 6, 'Quanto custa dividir a cópia em pedaços')
    texto(s, X0, 1.0, LARG, 0.4, ['(tempo com 64 chamadas − tempo com 1) ÷ 63, em 1 KiB, pinned, CPU→GPU, no mesmo job; IC95%.'], tam=18, cor=CINZA)
    y = figura(s, 'S6-custo-por-chamada.png', X0, 1.4)
    texto(s, X0, y + 0.1, LARG, 1.0, [
        [('Dividir a mesma cópia em mais chamadas ', {}), (f'custou mais em {n["nHolmGranMaisLento"]} de {n["nHolmGranTotal"]} casos.', {'negrito': True}),
         (' Nas cópias curtas, vale juntar tudo numa chamada só.', {})]], tam=20)
    notas(s, '1 minuto', f"""
O segundo fator que mais pesa é o número de chamadas: a mesma cópia feita em 1, 4, 16 ou 64 pedaços. Dividir custou
mais em {n["nHolmGranMaisLento"]} de {n["nHolmGranTotal"]} comparações.

O gráfico mostra quanto custa cada chamada a mais em cada máquina: de {n["nFracPorChamadaMin"]} µs na RTX 4070 a
{n["nFracPorChamadaMax"]} µs na RX 7900 XT. Esse custo por chamada é um parâmetro da máquina: é ele que decide quem vence
nas cópias curtas. Por isso a RX 7900 XT, que tem o maior custo por chamada, é a mais lenta nas curtas.

Na prática: nas cópias pequenas, juntar os dados numa chamada só.""")

    # 7 ── o que explica o tempo: fatores e parâmetros; antes e depois do modelo
    s = novo_slide(prs, 7, 'O que explica o tempo: fatores e parâmetros')
    texto(s, X0, 1.0, LARG, 0.4, ['Pinned, CPU→GPU, uma chamada. Pontos: medido. Linhas: o que cada modelo prevê.'], tam=18, cor=CINZA)
    y = figura(s, 'S7-saturacao-modelo.png', X0, 1.4)
    texto(s, X0, y + 0.08, LARG, 1.3, [
        [('Fatores: ', {'negrito': True}), (f'o tamanho explica {n["s4_1"]} da variação do tempo; os pedaços, {n["s4_2"]}; memória e direção, {n["s4_4"]}.', {})],
        [('Parâmetros de cada máquina: ', {'negrito': True}),
         (f'cada chamada a mais custa de {n["nFracPorChamadaMin"]} a {n["nFracPorChamadaMax"]} µs; a banda vai de {n["nVazaoFichaBeagle"]} a {n["nVazaoFichaSirius"]} GB/s. '
          f'O modelo final erra ', {}), (f'{n["nVCTeste"]}%', {'negrito': True, 'cor': AZUL}), (f'; o clássico, {n["nMFErroHockney"]}%.', {})],
    ], tam=20, espaco=6)
    notas(s, '1 minuto e 30 segundos', f"""
O que explica esses resultados? Duas coisas: os fatores que eu variei e os parâmetros de cada máquina.

Os fatores: pela alocação de variação, que vimos na aula de modelos, o tamanho explica {n["s4_1"]} da variação do tempo,
conforme a máquina; o número de pedaços, {n["s4_2"]}; memória e direção, juntas, {n["s4_4"]}. O que sobra, o ruído,
fica {n["s4_5"]}: as medições são muito estáveis.

Os parâmetros de cada máquina são dois: o custo de cada chamada, de {n["nFracPorChamadaMin"]} a {n["nFracPorChamadaMax"]} µs, e a banda, de
{n["nVazaoFichaBeagle"]} a {n["nVazaoFichaSirius"]} GB/s. Quem paga menos por chamada ganha nas cópias curtas; quem tem mais
banda ganha nas longas.

O gráfico mostra a mesma curva de saturação antes e depois do modelo. À esquerda, o modelo clássico, de Hockney: um
custo fixo mais uma banda única. Ele não acompanha a curva e erra {n["nMFErroHockney"]}%. À direita, o modelo final: o
custo de cada chamada depende do tamanho do pedaço, e a banda cresce com o tamanho. Ajustado em metade dos jobs e
testado na outra metade, ele erra {n["nVCTeste"]}%.""")

    # 8 ── conclusões, recomendações, limitações e uso de IA
    s = novo_slide(prs, 8, 'Conclusões')
    texto(s, X0, 1.25, LARG, 1.0, [[('O tempo de uma cópia é um custo fixo por chamada mais os bytes divididos pela banda. '
                                     'Nas cópias curtas, vence quem paga menos por chamada; nas longas, quem tem mais banda.', {'negrito': True})]],
          tam=22)
    texto(s, X0, 2.45, 6.6, 2.5, [
        [('Recomendações', {'negrito': True})],
        'Agrupar cópias pequenas numa só.',
        'Usar pinned a partir de 64 KiB.',
        'Rodar o processo no processador ligado à GPU.',
        'Medir antes de escolher a máquina: a placa mais cara não copia mais rápido.',
    ], tam=20, espaco=5)
    texto(s, X0 + 6.9, 2.45, LARG - 6.9, 2.5, [
        [('Limitações', {'negrito': True})],
        f'A Cidia copia a {n["nVazaoFichaCidia"]} GB/s, abaixo de máquinas com o mesmo enlace; sem acesso de administrador, a causa não foi achada.',
        'Placa, enlace e CPU mudam juntos entre máquinas: a comparação mostra associação, não causa.',
    ], tam=18, espaco=5)
    texto(s, X0, 5.15, LARG, 1.7, [
        [('Uso de IA. ', {'negrito': True}),
         ('1 Agentes: Claude Code e ChatGPT/Codex. 2 Condições: autonomia supervisionada; nenhuma coleta sem minha aprovação. '
          '3 Dados: repositório, enunciado e aulas; nenhuma medição sintetizada. 4 Aceite: número só de script versionado. '
          '5 Verificação: cópia limpa dá as mesmas tabelas; revisei e aprovei o texto. 6 Com IA: código e rascunhos do texto e '
          'dos slides; meus: workload, decisões e defesa.', {})]], tam=18, cor='333333')
    notas(s, '1 minuto e 30 segundos', f"""
A conclusão: o tempo de uma cópia entre CPU e GPU é um custo fixo por chamada mais os bytes divididos pela banda. É isso
que decide quem vence: nas cópias curtas, quem paga menos por chamada; nas longas, quem tem mais banda.

Na prática: agrupar cópias pequenas numa só; usar memória pinned a partir de 64 KiB; rodar o processo no processador
ligado à GPU; e medir antes de escolher a máquina, porque a placa mais cara não é a que copia mais rápido.

As limitações: a Cidia copia mais devagar que máquinas com o mesmo enlace, e sem acesso de administrador não consegui
achar a causa. E, como placa, enlace e CPU mudam juntos de uma máquina para outra, a comparação mostra associação, não
causa.

Sobre o uso de IA: os agentes escreveram o código e os rascunhos, sob minha supervisão; as medições são reais, e o
workload, as decisões e a defesa são meus. Tudo é reproduzível com um comando. Obrigado.""")

    saida.parent.mkdir(parents=True, exist_ok=True)
    prs.save(saida)
    print('SLIDES_GERADOS', saida, len(prs.slides), 'slides')

    # Roteiro de ensaio: a fala de cada slide (as notas) e as perguntas prováveis, com os números do build.
    rk = [r for r in csv.DictReader(open(TAB / 'ranking-host-condicao.csv', encoding='utf-8'))
          if r['memoria'] == 'pinned' and r['direcao'] == 'H2D' and r['k'] == '1' and r['rank'] == '1']
    lid = {int(r['bytes']): (r['host'].title(), float(r['media'])) for r in rk}

    def t(us):
        return (f'{us / 1000:.1f} ms' if us >= 1000 else f'{us:.1f} µs').replace('.', ',')
    md = ['# Roteiro de ensaio e perguntas prováveis (gerado por entrega-e3/slides/gerar_slides_e3.py)', '',
          'Números do build (entrega-e3/tabelas/). Reescreva a fala com as suas palavras; os números não mudam.', '']
    for i, sl in enumerate(prs.slides, 1):
        tit = next((sh.text_frame.text for sh in sl.shapes if sh.name == 'Título'), '').replace('\n', ' ')
        md += [f'## Slide {i}: {tit}', '', sl.notes_slide.notes_text_frame.text, '']
    qa = [
        ('Qual placa (host) copia mais rápido?',
         f'Não há um vencedor único. Pinned, CPU→GPU, uma chamada: em {rot(tam_b[0])} lidera o {lid[tam_b[0]][0]} '
         f'({t(lid[tam_b[0]][1])}); em {rot(tam_b[-1])}, o {lid[tam_b[-1]][0]} ({t(lid[tam_b[-1]][1])}). '
         f'Por faixa de tamanho: {n["nFaixasLider"]}. A tabela de líderes do relatório cobre as quatro combinações de memória e direção.'),
        ('Por que a média e não a mediana?',
         'Porque a pergunta é quanto custa transferir, e o custo total de muitas cópias é a soma dos tempos. Nenhuma cópia fica '
         'abaixo do custo mínimo; as lentas formam uma cauda à direita, e a média as conta. A mediana vai ao lado, para mostrar o peso da cauda.'),
        ('O que é o intervalo de confiança nos gráficos?',
         'IC95% da média entre jobs aprovados: cada job é uma amostra independente (outra alocação do nó); as repetições dentro '
         'de um job não são independentes, e por isso não entram como amostras.'),
        ('Por que o eixo começa no zero e não há razões?',
         'O eixo mostra a grandeza medida (tempo ou vazão) a partir do zero, para não exagerar diferenças. Comparações entre '
         'alternativas são diferenças em tempo no mesmo job, não razões, que não têm unidade física.'),
        ('Como os jobs foram verificados?',
         f'Duas regras escritas antes da coleta, aplicadas no próprio nó. R1, dentro do job: tendência ou dependência entre '
         f'repetições em muitas condições. R2, entre jobs: média fora da faixa dos jobs anteriores do host. {n["nVerReprovados"]} '
         f'de {n["nVerJobs"]} jobs reprovados ({n["nVerPorRUm"]} por R1, {n["nVerPorRDois"]} por R2) e repostos. Com ou sem '
         f'os reprovados, as médias mudam no máximo {n["nSensDeltaMaxAbs"]}%.'),
        ('Por que esse modelo, e não a ANOVA ou o de Hockney?',
         f'Porque cada parâmetro tem sentido físico (custo por chamada, banda) e ele prevê melhor: erro mediano de '
         f'{n["nVCTeste"]}% em jobs fora do ajuste, contra {n["nMFErroHockney"]}% do Hockney e {n["nMFErroAnovaUm"]}% de um modelo '
         f'só estatístico. A escolha seguiu um protocolo registrado no Git antes da conta, entre {n["nVCCand"]} candidatos, '
         f'pelo de menos parâmetros entre os equivalentes ao melhor.'),
        ('Como o modelo foi validado?',
         'Ajustado nos jobs de índice ímpar e testado nos pares, que ele não viu; e ajustado de novo, do zero, na campanha '
         'anterior. Os resíduos foram conferidos por gráficos de diagnóstico (no material complementar).'),
        ('Por que a pinned perde nas cópias pequenas das NVIDIA?',
         'É uma diferença pequena, observada só nas cópias CPU→GPU pequenas. Isso refutou a hipótese H2 na forma geral. '
         'A causa não foi isolada: o experimento mede o tempo, não o que o driver faz por dentro.'),
        ('Por que a Cidia é lenta?',
         f'Ela fica em {n["nVazaoFichaCidia"]} GB/s num enlace Gen3 ×16, abaixo de outros hosts com o mesmo enlace. Trocar a CPU do processo para o nó NUMA da GPU '
         f'mudou {n["nNumaPinnedRelCidia"]}% (pinned), longe de explicar a diferença. Sem acesso de administrador, não deu para ver BIOS, firmware nem '
         'gerência de energia do PCIe.'),
        ('O que a IA fez e o que você fez?',
         'Os agentes escreveram o código e o rascunho do texto e dos slides, sob supervisão, cada passo em commit. Eu desenhei '
         'o workload, aprovei cada coleta e o número de jobs, tomei as decisões científicas, revisei o texto e defendo o trabalho. '
         'Os dados são medições reais; nenhuma foi sintetizada.'),
    ]
    md += ['## Perguntas prováveis', '']
    for q, a in qa:
        md += [f'**{q}**', '', a, '']
    (saida.parent / 'ROTEIRO-E-PERGUNTAS.md').write_text('\n'.join(md), encoding='utf-8')
    print('ROTEIRO_GERADO', saida.parent / 'ROTEIRO-E-PERGUNTAS.md')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--saida', type=Path, default=RAIZ / 'entrega-e3/slides/CMP223-E3-Apresentacao.pptx')
    main(ap.parse_args().saida)
