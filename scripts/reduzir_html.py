#!/usr/bin/env python3
"""Reduz um HTML autocontido do RMarkdown: cada imagem PNG embutida (base64) é redimensionada para no máximo
LARGURA px e salva com paleta de 256 cores. Nenhuma imagem é retirada. Precisa do Pillow; sem ele, sai com 1.
Uso: python3 scripts/reduzir_html.py caderno.html [largura=1400]
"""
import base64, io, re, sys
try:
    from PIL import Image
except ImportError:
    print('reduzir_html: Pillow ausente; HTML mantido'); sys.exit(1)
arq = sys.argv[1]; LARG = int(sys.argv[2]) if len(sys.argv) > 2 else 1400
html = open(arq, encoding='utf-8').read(); antes = len(html); n = 0


def reduz(m):
    global n
    im = Image.open(io.BytesIO(base64.b64decode(m.group(2))))
    if im.width > LARG:
        im = im.resize((LARG, round(im.height * LARG / im.width)), Image.LANCZOS)
    im = im.convert('RGB').quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True); n += 1
    novo = base64.b64encode(b.getvalue()).decode()
    return m.group(1) + (novo if len(novo) < len(m.group(2)) else m.group(2))


html = re.sub(r'(data:image/png;base64,)([A-Za-z0-9+/=]+)', reduz, html)
open(arq, 'w', encoding='utf-8').write(html)
print(f'reduzir_html: {n} imagens; {antes / 2**20:.1f} MiB -> {len(html) / 2**20:.1f} MiB')
