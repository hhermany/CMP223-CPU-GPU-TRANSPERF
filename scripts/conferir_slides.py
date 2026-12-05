#!/usr/bin/env python3
"""Trava dos slides da E3 (regra do autor de 04/12/2026; docs/regras/04-slides.md).

Falha se o deck:
  - não tiver de 6 a 8 slides;
  - não trouxer, no slide 1, o título e a pergunta de pesquisa da E2, palavra por palavra;
  - tiver frases da receita de texto de IA que o autor rejeita (título-pergunta, "depende do tamanho",
    "como medimos", "do pior para o melhor", "a pergunta que faltou", "take away", "resultado central");
  - tiver texto do conteúdo abaixo de 14 pt (rodapé, número do slide e rótulo do topo, da identidade da E2, ficam de fora);
  - perder a identidade da E2 (Arial, vermelho C60000, caixas 1E1E1E);
  - tiver figura cuja letra projetada fique abaixo de 14 pt (achado R-026): cada figura de slide é salva com um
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
                if nome.endswith('-slide.png'):
                    erros.append(f'slide {i}: figura {nome} sem .fonte.json (letra projetada desconhecida)')
                continue
            f = json.loads(lado.read_text())
            larg_in, alt_in = cx / 914400, cy / 914400
            efetiva = f['menor_fonte_pt'] * larg_in / f['largura_in']
            if efetiva < 13.95:
                erros.append(f'slide {i}: figura {nome} com letra projetada de {efetiva:.1f} pt (mínimo 14)')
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
            pequenos = [s for s in tam if s < 14]
            if pequenos and not t.isupper():  # o rótulo vermelho do topo (caixa alta, 10 pt) é a identidade da E2
                erros.append(f'slide {i}: {min(pequenos):g} pt (mínimo 14): {t[:60]}')
    tema = ''.join(z.read(n).decode('utf-8') for n in z.namelist() if n.startswith('ppt/theme/'))
    for nome, alvo in (('vermelho C60000', 'C60000'), ('caixa escura 1E1E1E', '1E1E1E')):
        if alvo.lower() not in tudo.lower():
            erros.append(f'identidade da E2: falta {nome}')
    if 'Arial' not in tudo + tema:
        erros.append('identidade da E2: fonte Arial ausente')
    for e in erros:
        print('ERRO', e)
    print('SLIDES_CONFERIDOS_OK' if not erros else f'SLIDES_COM_PROBLEMA {len(erros)}')
    return 1 if erros else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else RAIZ / 'entrega-e3/slides/CMP223-E3-Apresentacao.pptx'))
