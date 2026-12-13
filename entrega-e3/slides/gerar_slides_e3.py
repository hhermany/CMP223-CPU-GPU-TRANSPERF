#!/usr/bin/env python3
"""Slides da Etapa 3 (8 slides, 10 minutos). Refeitos em 12/12/2026 e recontados como benchmark em 13/12/2026 (autor).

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


def novo_slide(prs, i, titulo, tam_titulo=30):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb('FFFFFF')
    if titulo:
        texto(s, X0, 0.28, LARG, 1.05, [titulo], tam=tam_titulo, negrito=True, nome='Título')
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
    texto(s, X0, 4.45, LARG, 0.5, [f'Um benchmark de cópia entre CPU e GPU em {hosts} máquinas do PCAD: '
                                   f'{cond} condições, {n["nVerJobs"]} jobs.'], tam=24)
    texto(s, X0, 5.55, LARG, 0.9, [[('Henrique Hermany', {'negrito': True}), ('  ·  Grupo H  ·  Prof. Lucas Mello Schnorr', {})],
                                  'CMP223 — Análise de Desempenho de Sistemas Computacionais · Etapa 3 · PPGC/UFRGS'],
          tam=20, cor=CINZA, nome='Autor')
    notas(s, '30 segundos', f"""
Este trabalho é um benchmark: mede quanto tempo leva copiar dados entre a memória do computador e a memória da placa de
vídeo, em {hosts} máquinas do PCAD. A pergunta é a da proposta: como esse tempo muda com o tamanho da cópia, com o tipo
de memória, com o número de pedaços e com a direção.

O roteiro: o que medi, como medi, o resultado do benchmark, por que máquinas com o mesmo barramento dão resultados
diferentes, o que acontece nas cópias pequenas, quando a memória pinned vale a pena, e as conclusões.""")

    # 2 ── o que foi medido: métrica, fatores e níveis, máquinas
    gpus = sorted({h['gpu'] for h in hw.values()})
    s = novo_slide(prs, 2, 'O que foi medido')
    texto(s, X0, 1.25, 5.9, 1.1, ['O tempo de copiar dados da memória do computador (CPU) para a da placa (GPU), e de volta. '
                                  'Vazão = bytes ÷ tempo.'], tam=20)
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
        [(f'Tamanho ({len(tam_b)}): ', {'negrito': True}), (lista(tam_b), {})],
        [(f'Memória ({len(mems)}): ', {'negrito': True}), ('pageable ou pinned', {})],
        [(f'Direção ({len(dirs)}): ', {'negrito': True}), ('CPU→GPU ou GPU→CPU', {})],
        [(f'Chamadas ({len(ks)}): ', {'negrito': True}), (f'a mesma cópia em {", ".join(map(str, ks[:-1]))} ou {ks[-1]} pedaços', {})],
        [(f'Máquinas ({hosts}), {len(gpus)} GPUs: ', {'negrito': True}), (', '.join(gpus[:-1]) + ' e ' + gpus[-1], {})],
    ], tam=20, espaco=9)
    notas(s, '1 minuto', f"""
A métrica é o tempo de uma cópia, do início ao fim, visto pelo computador. Dele sai a vazão: bytes divididos pelo tempo,
a grandeza que os fabricantes anunciam.

À esquerda, a diferença entre os dois tipos de memória. Na memória comum, a pageable, a CPU primeiro copia os dados para
uma área fixa, e só então a GPU busca os dados pelo barramento PCIe. Na pinned, os dados já estão numa área fixa, e a GPU
busca direto.

À direita, os fatores: {len(tam_b)} tamanhos, de {rot(tam_b[0])} a {rot(tam_b[-1])}, cada um quatro vezes o anterior; os
dois tipos de memória; as duas direções; e a mesma cópia feita em 1, 4, 16 ou 64 pedaços. E as {hosts} máquinas do PCAD,
com {len(gpus)} modelos de GPU, da NVIDIA e da AMD, das mais antigas às atuais.""")

    # 3 ── como foi medido: projeto, dimensionamento, verificação (Seções 4 e 4.6 do relatório)
    s = novo_slide(prs, 3, 'Como foi medido')
    jplano = {}
    for r_ in csv.DictReader(open(TAB / 'projeto-jobs.csv', encoding='utf-8')):
        jplano[r_['host']] = int(r_['J'])
    fichas = [(str(cond), f'condições: {len(tam_b)} tamanhos × {len(mems)} memórias × {len(dirs)} direções × {len(ks)} chamadas'),
              (f'{min(jplano.values())} a {max(jplano.values())}', f'jobs por máquina, de {nrep} repetições, calculados por um piloto'),
              (n["nVerReprovados"], f'de {n["nVerJobs"]} jobs reprovados no nó por regras escritas antes, e refeitos'),
              (n["nMetaAtingida"], f'de {combin} combinações máquina × condição com IC95% de até ±5% da média')]
    wf = (LARG - 3 * 0.3) / 4
    for i, (num, leg) in enumerate(fichas):
        x = X0 + i * (wf + 0.3)
        regua(s, x, 1.35, x + wf, 1.35, cor=AZUL, pt=2.5)
        texto(s, x, 1.45, wf, 0.7, [[(num, {'negrito': True, 'cor': AZUL})]], tam=36)
        texto(s, x, 2.25, wf, 1.3, [leg], tam=18)
    passos = ['Piloto', f'Campanha no Slurm: {cond} condições em ordem sorteada', 'Verificação de cada job no nó',
              'R no Guix: um comando refaz tabelas e figuras']
    wb, gap = (LARG - 3 * 0.45) / 4, 0.45
    for i, ptxt in enumerate(passos):
        x = X0 + i * (wb + gap)
        caixa(s, x, 3.75, wb, 1.05, [ptxt], tam=18)
        if i < len(passos) - 1:
            seta(s, x + wb, 4.27, x + wb + gap, 4.27)
    texto(s, X0, 5.3, LARG, 1.2, [
        [('Fixado: ', {'negrito': True}), (f'nó só para o teste, processo na CPU 0, {naq} cópias de aquecimento antes de medir.', {})],
        [('Ao todo: ', {'negrito': True}), (f'{n["nVerMedicoes"]} medidas e {n["nVerCopiasMilhoes"]} milhões de cópias.', {})]], tam=20, espaco=8)
    notas(s, '1 minuto e 15 segundos', f"""
O projeto é um fatorial completo: os {len(tam_b)} tamanhos, as 2 memórias, as 2 direções e os 4 números de chamadas dão
{cond} condições, todas medidas em todas as máquinas. A ordem das condições é sorteada a cada repetição, para que nada
dependa da ordem.

Quantas vezes medir? Um piloto mediu quanto a média varia de um job para outro em cada máquina, e daí saiu o número de
jobs de cada uma, de {min(jplano.values())} a {max(jplano.values())}, cada job com {nrep} repetições de cada condição.

Cada job é verificado no próprio nó, por regras escritas antes da coleta: se o tempo muda ao longo do job, ou se o job
inteiro foge dos outros da mesma máquina. {n["nVerReprovados"]} de {n["nVerJobs"]} jobs foram reprovados, guardados, e
refeitos. No fim, {n["nMetaAtingida"]} das {combin} combinações de máquina e condição ficaram com o intervalo de confiança
dentro de 5% da média, a meta da proposta.

A análise roda em R, num ambiente fixo, e um comando refaz todas as tabelas e figuras a partir dos dados brutos.""")

    nominal = f'{max(float(h["link_reference_GBps"]) for h in hw.values()):.1f}'.replace('.', ',')
    # 4 ── o benchmark de vazão (Figuras 7 a 10 do relatório, K = 1)
    s = novo_slide(prs, 4, f'O mesmo enlace entrega de {n["s4_eta_g4_min"]}% a {n["s4_eta_g4_max"]}% do nominal, conforme a máquina')
    texto(s, X0, 1.36, LARG, 0.4, ['Pinned, CPU→GPU, 1 chamada; média dos jobs e IC95%. Tracejado: banda nominal do PCIe.'],
          tam=18, cor=CINZA)
    y = figura(s, 'S4-benchmark-vazao.png', X0, 1.76)
    texto(s, X0, y + 0.08, LARG, 0.5, [[('Gen4 ×16: ', {'negrito': True}), (f'{n["s4_g4_hosts"]}. ', {}),
                                       (f'Em {rot(tam_b[-1])}, de {n["s4_v_min"]} GB/s ({n["s4_v_min_host"]}) a '
                                        f'{n["s4_v_max"]} GB/s ({n["s4_v_max_host"]}).', {})]], tam=18)
    notas(s, '1 minuto e 30 segundos', f"""
Este é o gráfico clássico de um benchmark de transferência, o mesmo formato do bandwidthTest da NVIDIA: a vazão de cada
máquina em cada tamanho de cópia, as {hosts} no mesmo gráfico, cada uma com a sua cor. O eixo começa no zero.

Como ler: à esquerda, nas cópias pequenas, a vazão é baixa porque o tempo é quase todo o custo fixo de cada chamada. À
direita, nas cópias grandes, a curva satura: esse patamar é a banda que a máquina entrega de fato.

As linhas tracejadas são a banda nominal do PCIe de cada geração, o que a especificação promete: {nominal} GB/s no
Gen4 com 16 lanes. Nenhuma máquina chega ao nominal, porque o protocolo tem custos, como os cabeçalhos dos pacotes. O que
chama atenção é outra coisa: as cinco máquinas Gen4 com 16 lanes têm o mesmo enlace, e entregam de {n["s4_eta_g4_min"]}% a
{n["s4_eta_g4_max"]}% do nominal. A L40S e as duas RX 7900 XT chegam perto de 28 GB/s; a RTX 4090 e a RTX 4070 param em
{n["s5_depois"]}. O próximo slide mostra por quê.""")

    # 5 ── por que placas de mesma geração e lanes diferem (Seção C do material complementar, Figura F13)
    s = novo_slide(prs, 5, 'Placas de mesma geração e lanes apresentam desempenho diferente')
    texto(s, X0, 1.36, LARG, 0.4, [f'Vazão de cada job em {rot(tam_b[-1])}, pinned, CPU→GPU, hosts Gen4 ×16. Tracejado vertical: reinício do nó.'],
          tam=18, cor=CINZA)
    y = figura(s, 'S5-reinicio-gen4.png', X0, 1.76)
    texto(s, X0, y + 0.08, LARG, 1.2, [
        [(f'{n["s5_hosts"]}: de {n["s5_antes"]} para {n["s5_depois"]} GB/s depois do reinício do nó ', {'negrito': True}),
         (f'({n["s5_boots"]}), com GPU, driver, kernel e enlace iguais.', {})],
        [(f'{n["s5_outros_reinicio"]} também reiniciaram e variaram no máximo {n["s5_outros_max_pct"]}%.', {})]], tam=18, espaco=4)
    notas(s, '1 minuto e 30 segundos', f"""
Para achar o motivo, não supus: fui aos registros. Cada job grava, antes de medir, o horário e o tempo desde o boot do
nó. Com isso dá para separar os {n["nReinJobs"]} jobs de todas as campanhas pelo boot da máquina em que rodaram.

À direita, a L40S e as duas RX 7900 XT: a mesma vazão do começo ao fim, inclusive no Lunaris e no Sirius, que reiniciaram
no meio. À esquerda, a RTX 4090 do Tupi4 e a RTX 4070 do Poti2: antes do reinício, {n["s5_antes"]} GB/s em todos os jobs;
depois do reinício de cada nó, {n["s5_depois"]} GB/s em todos os jobs. São {n["s5_perda"]} GB/s a menos, {n["s5_perda_pct"]}% da
vazão.

O que não mudou: a GPU, o driver, o kernel, a linha de comando do kernel e o enlace, todos registrados iguais; no Poti2,
até o relatório completo da placa, o nvidia-smi com a VBIOS, é igual antes e depois. O código também não: testei as duas
versões no mesmo job. E a mudança só aparece nas cópias de 1 MiB ou mais: até 256 KiB,
a diferença é de no máximo {n["s5_peq_max"]} µs. Então a mesma placa, no mesmo nó, perdeu {n["s5_perda_pct"]}% da vazão sem
nenhuma mudança visível para o usuário. O que mudou está na configuração da máquina aplicada no boot, como BIOS ou
firmware, que um usuário comum não consegue ler. É para isso que serve um benchmark: a especificação não mostra isso.""")

    # 6 ── os dois parâmetros da máquina: custo fixo e banda (Tabela da ficha do relatório)
    s = novo_slide(prs, 6, 'As RX 7900 XT têm o maior custo por cópia e a maior banda')
    texto(s, X0, 1.36, LARG, 0.4, [f'Pinned, CPU→GPU, 1 chamada; média dos jobs e IC95%; ordem: tempo de {rot(tam_b[0])}, do menor ao maior.'],
          tam=18, cor=CINZA)
    y = figura(s, 'S6-custo-e-banda.png', X0, 1.76)
    texto(s, X0, y + 0.08, LARG, 1.2, [
        [(f'Cada chamada a mais custa de {n["nFracPorChamadaMin"]} a {n["nFracPorChamadaMax"]} µs: ', {'negrito': True}),
         (f'{rot(tam_b[0])} em {n["s6_k"]} chamadas leva de {n["s6_k64_min"]} a {n["s6_k64_max"]} ms a mais que em uma.', {})],
        [('Nas cópias pequenas, vence quem paga menos por chamada; nas grandes, quem tem mais banda.', {})]], tam=18, espaco=4)
    notas(s, '1 minuto e 30 segundos', f"""
Este slide separa os dois parâmetros de cada máquina, medidos. À esquerda, o tempo de uma cópia de {rot(tam_b[0])}, que é
quase só o custo fixo da chamada. À direita, a vazão em {rot(tam_b[-1])}, que é a banda.

As duas RX 7900 XT, da AMD, têm a maior banda, {n["s6_amd_v_min"]} a {n["s6_amd_v_max"]} GB/s, e também o maior custo fixo:
{n["s6_amd_us_min"]} a {n["s6_amd_us_max"]} µs para copiar {rot(tam_b[0])}, contra no máximo {n["s6_nv_us_max"]} µs nas NVIDIA. Ou
seja: a placa que mais transfere nas cópias grandes é a mais lenta nas pequenas. A RTX 4070 do Poti2 copia {rot(tam_b[0])} em
{n["s6_rapido_us"]} µs.

E esse custo fixo se paga de novo a cada chamada. Dividir a mesma cópia em mais chamadas foi mais lento em
{n["nHolmGranMaisLento"]} de {n["nHolmGranTotal"]} comparações: cada chamada a mais custou de {n["nFracPorChamadaMin"]} a
{n["nFracPorChamadaMax"]} µs. Por isso, nas cópias pequenas, ganha quem paga menos por chamada; nas grandes, quem tem
mais banda. Esses dois parâmetros, por máquina, formam o modelo do trabalho.""")

    # 7 ── pinned contra pageable, pela diferença no mesmo job (Figura de memória do relatório)
    s = novo_slide(prs, 7, f'Em {rot(tam_b[-1])}, a pinned economiza de {n["s7_pin_min_ms"]} a {n["s7_pin_max_ms"]} ms por cópia')
    texto(s, X0, 1.36, LARG, 0.4, [[('Pageable − pinned no mesmo job, CPU→GPU, IC95%. ', {}),
                                    ('Azul: pinned mais rápida', {'cor': AZUL, 'negrito': True}), ('; ', {}),
                                    ('laranja: pageable', {'cor': 'B07800', 'negrito': True}), ('.', {})]], tam=18, cor=CINZA)
    y = figura(s, 'S7-pinned-pageable.png', X0, 1.76)
    texto(s, X0, y + 0.08, LARG, 1.2, [
        [(f'Até 16 KiB, nas NVIDIA, a pageable foi mais rápida em {n["s7_pag_casos"]} de {n["s7_pag_total"]} casos, ', {}),
         (f'por {n["s7_pag_min_us"]} a {n["s7_pag_max_us"]} µs.', {})],
        [(f'Em 64 KiB, a pinned foi mais rápida em {n["s7_64k_pin_ganha"]} de {n["s7_64k_total"]} máquinas.', {'negrito': True})]],
        tam=18, espaco=4)
    notas(s, '1 minuto e 15 segundos', f"""
Quando vale usar memória pinned? Aqui a comparação é feita como na aula: a diferença de tempo entre pageable e pinned,
medida no mesmo job, com intervalo de confiança. Barra para a direita, a pinned é mais rápida; para a esquerda, a
pageable.

Em 4 KiB, as diferenças são de frações de microssegundo, e nas NVIDIA a pageable chega a ser um pouco mais rápida. Em 1
MiB, a pinned já economiza dezenas a centenas de microssegundos. Em {rot(tam_b[-1])}, de {n["s7_pin_min_ms"]} ms no
{n["s7_pin_min_host"].split(' · ')[0]} a {n["s7_pin_max_ms"]} ms no {n["s7_pin_max_host"].split(' · ')[0]}. A pinned ajuda mais onde a CPU copia
memória mais devagar que o enlace, porque ela evita a cópia intermediária feita pela CPU.

A regra prática: pinned a partir de 64 KiB, onde ela foi mais rápida em todas as máquinas.""")

    # 8 ── conclusões, recomendações, limitações e uso de IA
    s = novo_slide(prs, 8, 'Conclusões')
    texto(s, X0, 1.2, LARG, 1.05, [[('O tempo de uma cópia é o custo fixo de cada chamada mais os bytes divididos pela banda, e os dois são '
                                     'parâmetros da máquina, não só da placa. ', {'negrito': True}),
                                    (f'O modelo com esses termos prevê jobs que não viu com erro mediano de {n["nVCTeste"]}% '
                                     f'(Hockney: {n["nMFErroHockney"]}%).', {})]], tam=20)
    texto(s, X0, 2.45, 6.6, 2.6, [
        [('Recomendações', {'negrito': True})],
        'Juntar cópias pequenas numa só chamada.',
        'Usar pinned a partir de 64 KiB.',
        'Com pageable, rodar o processo no nó NUMA da GPU.',
        'Medir cada máquina antes de escolher, e de novo depois de manutenção.',
    ], tam=20, espaco=5)
    texto(s, X0 + 6.9, 2.45, LARG - 6.9, 2.6, [
        [('Limitações', {'negrito': True})],
        f'A queda do {n["s5_hosts"].replace(" e ", " e do ")} no reinício e a vazão baixa do Cidia dependem de BIOS e firmware, que não são legíveis sem administrador.',
        'Placa, enlace e CPU mudam juntos entre máquinas: a comparação mostra associação, não causa.',
    ], tam=18, espaco=5)
    texto(s, X0, 5.15, LARG, 1.7, [
        [('Uso de IA. ', {'negrito': True}),
         ('1 Agentes: Claude Code e ChatGPT/Codex. 2 Condições: autonomia supervisionada; nenhuma coleta sem minha aprovação. '
          '3 Dados: repositório, enunciado e aulas; nenhuma medição sintetizada. 4 Aceite: número só de script versionado. '
          '5 Verificação: cópia limpa dá as mesmas tabelas; revisei e aprovei o texto. 6 Com IA: código e rascunhos do texto e '
          'dos slides; meus: workload, decisões e defesa.', {})]], tam=18, cor='333333')
    notas(s, '1 minuto e 30 segundos', f"""
A conclusão: o tempo de uma cópia entre CPU e GPU é o custo fixo de cada chamada mais os bytes divididos pela banda. Os
dois são parâmetros da máquina inteira, não só da placa: a mesma placa muda de resultado de uma máquina para outra, e até
na mesma máquina depois de um reinício. Com esses termos, o modelo prevê jobs que não entraram no ajuste com erro mediano
de {n["nVCTeste"]}%; o modelo clássico de Hockney erra {n["nMFErroHockney"]}%.

Recomendações: juntar cópias pequenas numa chamada só; usar pinned a partir de 64 KiB; com pageable, rodar o processo no
nó NUMA da GPU; e medir cada máquina antes de escolher, e de novo depois de manutenção.

Limitações: o que mudou no Tupi4 e no Poti2, e por que o Cidia é lento, depende de BIOS e firmware, que eu não consigo ler
sem acesso de administrador. E, como placa, enlace e CPU mudam juntos de uma máquina para outra, a comparação entre
máquinas mostra associação, não causa.

Sobre o uso de IA: os agentes escreveram o código e os rascunhos, sob minha supervisão; as medições são reais, e o
workload, as decisões e a defesa são meus. Tudo se refaz com um comando. Obrigado.""")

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
         f'mudou {n["nNumaPinnedRelCidia"]}% (pinned). As duas GPUs do nó dão o mesmo resultado, o enlace fica em Gen3 ×16 durante as cópias e não há erros de PCIe; '
         'um kernel que lê a memória do host direto chega a 74% do enlace, mais que o motor de cópia. A causa fica na plataforma, e BIOS e firmware só são legíveis por administrador.'),
        ('O que mudou no Tupi4 e no Poti2?',
         f'A vazão em 256 MiB caiu de {n["s5_antes"]} para {n["s5_depois"]} GB/s depois do reinício de cada nó ({n["s5_boots"]}). GPU, driver, '
         f'kernel, linha de comando do kernel e enlace ficaram iguais (no Poti2, também o nvidia-smi completo, com a VBIOS), e o teste A/B do código no mesmo job deu o mesmo número. Só as cópias de 1 MiB ou mais '
         f'mudaram (até 256 KiB, no máximo {n["s5_peq_max"]} µs). {n["s5_outros_reinicio"]} também reiniciaram e não mudaram. O que mudou está na configuração '
         'do nó aplicada no boot (BIOS ou firmware), que não consigo ler sem acesso de administrador.'),
        ('A placa mais cara é a mais rápida?',
         f'Não necessariamente. As RX 7900 XT têm a maior banda ({n["s6_amd_v_min"]} a {n["s6_amd_v_max"]} GB/s) e o maior custo por cópia '
         f'({n["s6_amd_us_min"]} a {n["s6_amd_us_max"]} µs em 1 KiB). A RTX 4090 e a RTX 4070 entregam a mesma vazão em 256 MiB; com IC95% separados, a 4090 foi '
         f'mais rápida em {n["s6_4090_mais_rapida"]} dos {n["s6_tamanhos"]} tamanhos e a 4070 em {n["s6_4070_mais_rapida"]}, sempre por pouco.'),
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
