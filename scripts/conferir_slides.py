#!/usr/bin/env python3
"""Trava dos slides da E3 (regras do autor de 04/12/2026 e de 12/12/2026; docs/regras/slides.md).

12/12/2026: o autor trocou a identidade da E2 por um deck limpo para projetor ruim (fundo branco, nenhuma caixa
escura, letra grande). A trava deixou de exigir C60000/1E1E1E e passou a exigir o contrário.

Falha se o deck:
  - não tiver de 6 a 8 slides;
  - não trouxer, no slide 1, o título e a pergunta de pesquisa da E2, palavra por palavra;
  - tiver frases da receita de texto de IA que o autor rejeita (título-pergunta, "depende do tamanho",
    "como medimos", "do pior para o melhor", "a pergunta que faltou", "take away", "resultado central");
  - tiver texto do conteúdo abaixo de 18 pt (rodapé e número do slide ficam de fora);
  - tiver fundo que não seja branco, forma com preenchimento escuro (luminância < 0,6) ou fonte que não seja Arial;
  - tiver figura cuja letra projetada fique abaixo de 18 pt (achado R-026): cada figura de slide é salva com um
    .fonte.json (tamanho do arquivo e menor letra, em entrega-e3/figuras/), e a letra projetada é a menor letra vezes a
    largura colocada no slide dividida pela largura do arquivo.

Uso: python3 scripts/conferir_slides.py [deck.pptx]. Só biblioteca padrão.
"""
import json
import re
import sys
import zipfile
from html import unescape
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TITULO = 'Medição experimental do custo de transferência entre RAM e GPURAM'
PERGUNTA = ('Como o custo da transferência RAM→GPURAM varia com o tamanho do buffer, o modo da memória host e a '
            'granularidade das cópias nas plataformas do PCAD, e como esse comportamento se compara à direção inversa?')
PROIBIDO = [r'depende do tamanho da cópia', r'depende do tamanho e d', r'^(o mais rápido )?depende d', r'\bcomo medimos\b', r'do pior para o melhor', r'do melhor para o pior',
            r'pergunta que faltou', r'take ?away', r'resultado central', r'qual (host|máquina|placa|gpu)\b.*mais rápid']
RODAPE = re.compile(r'^(CMP223 — Análise de Desempenho|Henrique Hermany · PPGC/UFRGS|\d+/\d+)')


def paragrafos(xml):
    for p in re.findall(r'<a:p>.*?</a:p>|<a:p .*?</a:p>', xml, flags=re.S):
        runs = re.findall(r'<a:r>(.*?)</a:r>', p, flags=re.S)
        texto = ''.join(unescape(t) for r in runs for t in re.findall(r'<a:t>(.*?)</a:t>', r, flags=re.S))
        tam = [int(s) / 100 for r in runs for s in re.findall(r'<a:rPr[^>]*\bsz="(\d+)"', r)]
        if texto.strip():
            yield texto.strip(), tam


def main(deck):
    z = zipfile.ZipFile(deck)
    nomes = sorted((n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml', n)),
                   key=lambda n: int(re.search(r'(\d+)', n.rsplit('/', 1)[1]).group(1)))
    erros = []
    if not 6 <= len(nomes) <= 8:
        erros.append(f'{len(nomes)} slides; o limite é de 6 a 8')
    tudo = ''
    figs = RAIZ / 'entrega-e3' / 'figuras'
    for i, n in enumerate(nomes, 1):
        xml = z.read(n).decode('utf-8')
        tudo += xml
        for pic in re.findall(r'<p:pic>.*?</p:pic>', xml, flags=re.S):
            nome = unescape(re.search(r'<p:cNvPr [^>]*name="([^"]*)"', pic).group(1))
            cx, cy = (int(v) for v in re.search(r'<a:ext cx="(\d+)" cy="(\d+)"', pic).groups())
            lado = figs / re.sub(r'\.png$', '.fonte.json', nome)
            if not lado.exists():
                if nome != 'Logo INF':
                    erros.append(f'slide {i}: figura {nome} sem .fonte.json (letra projetada desconhecida)')
                continue
            f = json.loads(lado.read_text())
            larg_in, alt_in = cx / 914400, cy / 914400
            efetiva = f['menor_fonte_pt'] * larg_in / f['largura_in']
            if efetiva < 17.95:
                erros.append(f'slide {i}: figura {nome} com letra projetada de {efetiva:.1f} pt (mínimo 18)')
            if abs((alt_in / larg_in) / (f['altura_in'] / f['largura_in']) - 1) > 0.02:
                erros.append(f'slide {i}: figura {nome} distorcida (proporção diferente da salva)')
            print(f'figura slide {i}: {nome}: letra projetada {efetiva:.1f} pt')
        textos = list(paragrafos(xml))
        corrido = ' '.join(re.sub(r'\s+', ' ', t) for t, _ in textos)
        if i == 1:
            for nome, alvo in (('título', TITULO), ('pergunta de pesquisa', PERGUNTA)):
                if alvo not in corrido:
                    erros.append(f'slide 1: {nome} diferente da E2 (esperado: "{alvo}")')
        for t, tam in textos:
            if RODAPE.match(t):
                continue
            for padrao in PROIBIDO:
                if re.search(padrao, t, flags=re.I):
                    erros.append(f'slide {i}: frase de receita de IA ("{padrao}"): {t[:90]}')
            if t.endswith('?') and PERGUNTA not in re.sub(r'\s+', ' ', t):
                erros.append(f'slide {i}: título ou frase em forma de pergunta: {t[:90]}')
            pequenos = [s for s in tam if s < 18]
            if pequenos:
                erros.append(f'slide {i}: {min(pequenos):g} pt (mínimo 18): {t[:60]}')
        preench = [re.sub(r'<a:ln\b.*?</a:ln>', '', b, flags=re.S) for b in re.findall(r'<p:spPr\b[^>]*>(.*?)</p:spPr>', xml, flags=re.S)]
        for cor in (c for b in preench for c in re.findall(r'<a:solidFill><a:srgbClr val="([0-9A-Fa-f]{6})"', b)):
            r, g, b = (int(cor[k:k + 2], 16) / 255 for k in (0, 2, 4))
            if 0.2126 * r + 0.7152 * g + 0.0722 * b < 0.6:
                erros.append(f'slide {i}: forma com preenchimento escuro #{cor} (decisão de 12/12: nenhuma caixa escura)')
        fundo = re.search(r'<p:bg>.*?<a:srgbClr val="([0-9A-Fa-f]{6})"', xml, flags=re.S)
        if not fundo or fundo.group(1).upper() != 'FFFFFF':
            erros.append(f'slide {i}: fundo não é branco')
        fontes = set(re.findall(r'<a:latin typeface="([^"]+)"', xml))
        if fontes - {'Arial'}:
            erros.append(f'slide {i}: fonte diferente de Arial: {sorted(fontes - {"Arial"})}')
    if 'Arial' not in tudo:
        erros.append('fonte Arial ausente')
    for e in erros:
        print('ERRO', e)
    print('SLIDES_CONFERIDOS_OK' if not erros else f'SLIDES_COM_PROBLEMA {len(erros)}')
    return 1 if erros else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else RAIZ / 'entrega-e3/slides/CMP223-E3-Apresentacao.pptx'))
