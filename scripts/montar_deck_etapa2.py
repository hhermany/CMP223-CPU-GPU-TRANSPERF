#!/usr/bin/env python3
"""Monta o deck da Etapa 2 (10 slides) a partir do modelo visual do deck entregue em 30/10, só com a biblioteca padrão.

Mantém do modelo: tamanho, layout, faixa vermelha, chapéu, título, rodapé, numeração e logo INF/UFRGS (slide 1 inteiro,
com textos trocados; slides 2 a 10 a partir do slide 5 do modelo, sem o conteúdo antigo). Conteúdo: figuras de
report/figuras/png/ e textos curtos; as falas (presentation/etapa2-final/ROTEIRO.md) vão para as notas do orador.
Números: só os do relatório. Uso, na raiz do repositório: python3 scripts/montar_deck_etapa2.py
Saída: presentation/etapa2-final/CMP223-Etapa2-Apresentacao.pptx
"""
import re, struct, sys, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

MODELO = Path('presentation/etapa2/CMP223-Etapa2-Entrega.pptx')
SAIDA = Path('presentation/etapa2-final/CMP223-Etapa2-Apresentacao.pptx')
FIG = Path('report/figuras/png')
A = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
R = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'

sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_etapa2_conteudo import SLIDES, CAPA, FALA_CAPA  # noqa: E402
RODAPE = None  # texto do rodapé, quando diferente do modelo (deck da Etapa 3)



def png_size(b):
    w, h = struct.unpack('>II', b[16:24]); return w, h


def rpr(sz, bold=False, cor='1E1E1E'):
    return (f'<a:rPr lang="pt-BR" sz="{sz}" b="{int(bold)}" dirty="0"><a:solidFill><a:srgbClr val="{cor}"/></a:solidFill>'
            '<a:latin typeface="Arial"/><a:ea typeface="Arial"/><a:cs typeface="Arial"/></a:rPr>')


def caixa(i, x, y, w, h, linhas, sz):
    ps = ''.join(f'<a:p><a:pPr marL="228600" indent="-228600"><a:spcAft><a:spcPts val="900"/></a:spcAft><a:buFont typeface="Arial"/>'
                 f'<a:buChar char="•"/></a:pPr><a:r>{rpr(sz)}<a:t>{escape(t)}</a:t></a:r></a:p>' for t in linhas)
    return (f'<p:sp {A}><p:nvSpPr><p:cNvPr id="{i}" name="Texto {i}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm>'
            f'<a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" anchor="t"><a:normAutofit/></a:bodyPr><a:lstStyle/>{ps}</p:txBody></p:sp>')


def figura(i, rid, x, y, w, h):
    return (f'<p:pic {A} {R}><p:nvPicPr><p:cNvPr id="{i}" name="Figura {i}"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr><a:xfrm><a:off x="{x}" y="{y}"/>'
            f'<a:ext cx="{w}" cy="{h}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')


CM = 360000  # EMU por centímetro


def caixa2(i, x, y, w, h, linhas, sz, cor='1E1E1E', fundo=None, cor_tit='C60000', marcador=True):
    ps = []
    for t in linhas:
        if t.startswith('## '):
            ps.append(f'<a:p><a:pPr><a:spcBef><a:spcPts val="700"/></a:spcBef><a:spcAft><a:spcPts val="200"/></a:spcAft><a:buNone/></a:pPr>'
                      f'<a:r>{rpr((sz + 1) * 100, True, cor_tit)}<a:t>{escape(t[3:])}</a:t></a:r></a:p>')
        elif t.startswith('· '):
            ps.append(f'<a:p><a:pPr marL="540000" indent="-200000"><a:spcAft><a:spcPts val="200"/></a:spcAft><a:buFont typeface="Arial"/><a:buChar char="–"/></a:pPr>'
                      f'<a:r>{rpr((sz - 1) * 100, False, cor)}<a:t>{escape(t[2:])}</a:t></a:r></a:p>')
        elif not marcador:
            ps.append(f'<a:p><a:pPr><a:spcAft><a:spcPts val="300"/></a:spcAft><a:buNone/></a:pPr><a:r>{rpr(sz * 100, False, cor)}<a:t>{escape(t)}</a:t></a:r></a:p>')
        else:
            ps.append(f'<a:p><a:pPr marL="228600" indent="-228600"><a:spcAft><a:spcPts val="300"/></a:spcAft><a:buFont typeface="Arial"/><a:buChar char="•"/></a:pPr>'
                      f'<a:r>{rpr(sz * 100, False, cor)}<a:t>{escape(t)}</a:t></a:r></a:p>')
    fill = f'<a:solidFill><a:srgbClr val="{fundo}"/></a:solidFill>' if fundo else '<a:noFill/>'
    ins = 'lIns="144000" tIns="108000" rIns="144000" bIns="108000"' if fundo else 'lIns="0" tIns="0" rIns="0" bIns="0"'
    return (f'<p:sp {A}><p:nvSpPr><p:cNvPr id="{i}" name="Texto {i}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm>'
            f'<a:off x="{int(x * CM)}" y="{int(y * CM)}"/><a:ext cx="{int(w * CM)}" cy="{int(h * CM)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{fill}</p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" {ins} anchor="t"><a:normAutofit/></a:bodyPr><a:lstStyle/>{"".join(ps)}</p:txBody></p:sp>')


def tabela(i, x, y, w, larg, linhas, sz):
    tot = sum(larg); cols = [int(w * CM * l / tot) for l in larg]; hr = int((sz * 0.055 + 0.32) * CM)
    grid = ''.join(f'<a:gridCol w="{c}"/>' for c in cols)
    trs = []
    for r, lin in enumerate(linhas):
        cab = r == 0; fundo = 'C60000' if cab else ('F2F2F2' if r % 2 else 'FFFFFF'); cor = 'FFFFFF' if cab else '1E1E1E'
        tcs = ''.join(f'<a:tc><a:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r>{rpr(sz * 100, cab or c == 0, cor)}<a:t>{escape(str(v))}</a:t></a:r></a:p></a:txBody>'
                      f'<a:tcPr marL="72000" marR="72000" marT="36000" marB="36000" anchor="ctr"><a:solidFill><a:srgbClr val="{fundo}"/></a:solidFill></a:tcPr></a:tc>'
                      for c, v in enumerate(lin))
        trs.append(f'<a:tr h="{hr}">{tcs}</a:tr>')
    return (f'<p:graphicFrame {A}><p:nvGraphicFramePr><p:cNvPr id="{i}" name="Tabela {i}"/><p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
            f'<p:xfrm><a:off x="{int(x * CM)}" y="{int(y * CM)}"/><a:ext cx="{sum(cols)}" cy="{hr * len(linhas)}"/></p:xfrm>'
            f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table"><a:tbl><a:tblPr firstRow="1" bandRow="1"/>'
            f'<a:tblGrid>{grid}</a:tblGrid>{"".join(trs)}</a:tbl></a:graphicData></a:graphic></p:graphicFrame>')


def fluxo(i0, x, y, w, h, etapas, sz):
    """Diagrama de processo: setas encaixadas (homePlate + chevron); etapa = (título, texto, destaque)."""
    n = len(etapas); bico = 0.45; passo = (w - bico) / n; xml = ''
    for k, (tit, txt, dest) in enumerate(etapas):
        fundo = 'C60000' if dest else ('3A3A3A' if k % 2 else '555555')
        geo = 'homePlate' if k == 0 else 'chevron'
        ps = (f'<a:p><a:pPr algn="ctr"><a:spcAft><a:spcPts val="200"/></a:spcAft></a:pPr><a:r>{rpr(sz * 100, True, "FFFFFF")}<a:t>{escape(tit)}</a:t></a:r></a:p>'
              f'<a:p><a:pPr algn="ctr"/><a:r>{rpr((sz - 1) * 100, False, "FFFFFF")}<a:t>{escape(txt)}</a:t></a:r></a:p>')
        lins = 72000 if k == 0 else int((bico + 0.15) * CM)
        xml += (f'<p:sp {A}><p:nvSpPr><p:cNvPr id="{i0 + k}" name="Fluxo {i0 + k}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm>'
                f'<a:off x="{int((x + k * passo) * CM)}" y="{int(y * CM)}"/><a:ext cx="{int((passo + bico - 0.08) * CM)}" cy="{int(h * CM)}"/></a:xfrm>'
                f'<a:prstGeom prst="{geo}"><a:avLst><a:gd name="adj" fmla="val {int(bico / h * 100000)}"/></a:avLst></a:prstGeom>'
                f'<a:solidFill><a:srgbClr val="{fundo}"/></a:solidFill><a:ln><a:noFill/></a:ln></p:spPr>'
                f'<p:txBody><a:bodyPr wrap="square" lIns="{lins}" tIns="36000" rIns="{int((bico + 0.05) * CM)}" bIns="36000" anchor="ctr"><a:normAutofit/></a:bodyPr>'
                f'<a:lstStyle/>{ps}</p:txBody></p:sp>')
    return xml


def blocos(item, arq, rels):
    xml = ''
    for n, b in enumerate(item['blocos']):
        i = 60 + n
        if b[0] == 'tabela':
            _, x, y, w, larg, linhas, sz = b; xml += tabela(i, x, y, w, larg, linhas, sz)
        elif b[0] == 'texto':
            _, x, y, w, h, linhas, sz = b; xml += caixa2(i, x, y, w, h, linhas, sz)
        elif b[0] == 'destaque':
            _, x, y, w, h, linhas, sz = b; xml += caixa2(i, x, y, w, h, linhas, sz, cor='FFFFFF', fundo='1E1E1E', cor_tit='FF8A80', marcador=False)
        elif b[0] == 'legenda':
            _, x, y, w, h, texto, sz = b
            xml += (f'<p:sp {A}><p:nvSpPr><p:cNvPr id="{i}" name="Legenda {i}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm>'
                    f'<a:off x="{int(x * CM)}" y="{int(y * CM)}"/><a:ext cx="{int(w * CM)}" cy="{int(h * CM)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
                    f'<p:txBody><a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" anchor="t"><a:normAutofit/></a:bodyPr><a:lstStyle/>'
                    f'<a:p><a:r>{rpr(sz * 100, False, "555555")}<a:t>{escape(texto)}</a:t></a:r></a:p></p:txBody></p:sp>')
        elif b[0] == 'fluxo':
            _, x, y, w, h, etapas, sz = b; xml += fluxo(300 + 20 * n, x, y, w, h, etapas, sz)
        elif b[0] == 'fig':
            _, nome, x, y, mw, mh = b; dado = (FIG/nome).read_bytes(); arq[f'ppt/media/{nome}'] = dado
            pw, ph = png_size(dado); esc = min(mw * CM / pw, mh * CM / ph); rid = f'Rfig{n}'
            xml += figura(i, rid, int(x * CM), int(y * CM), int(pw * esc), int(ph * esc))
            rels.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="/ppt/media/{nome}"/>')
    return xml

def troca_texto(xml, velho, novo):
    alvo = f'<a:t>{escape(velho)}</a:t>'
    assert xml.count(alvo) == 1, velho
    return xml.replace(alvo, f'<a:t>{escape(novo)}</a:t>')


def notas(xml, fala, tempo):
    i = xml.index('type="body"'); j = xml.index('<a:p ', i); k = xml.index('</p:txBody>', i)
    fala = fala if isinstance(fala, list) else [fala]
    ps = ''.join(f'<a:p {A}><a:r><a:t>{escape(t)}</a:t></a:r></a:p>' for t in [f'TEMPO SUGERIDO: {tempo}', *fala])
    return xml[:j] + ps + xml[k:]


def main():
    zin = zipfile.ZipFile(MODELO); arq = {n: zin.read(n) for n in zin.namelist()}
    base = arq['ppt/slides/slide5.xml'].decode('utf-8-sig')
    # do slide 5, só faixa, chapéu, título, rodapé, logo e numeração (ids 2 a 6, 13 e 20)
    sp_tree_ini = base.index('<p:sp>'); sp_tree_fim = base.index('</p:spTree>')
    formas = re.findall(r'<p:(?:sp|pic|graphicFrame)\b.*?</p:(?:sp|pic|graphicFrame)>', base[sp_tree_ini:sp_tree_fim], re.S)
    manter = [f for f in formas if re.search(r'<p:cNvPr id="(2|3|4|5|6|13|20)" ', f)]
    assert len(manter) == 7, len(manter)
    nota_base = arq['ppt/notesSlides/notesSlide5.xml'].decode('utf-8-sig')
    rels_base = arq['ppt/slides/_rels/slide5.xml.rels'].decode('utf-8-sig')  # logo e layout, iguais em todos
    rel_logo = re.search(r'<Relationship [^>]*Target="/ppt/media/image.png"[^>]*/>', rels_base).group(0)
    rel_layout = re.search(r'<Relationship [^>]*slideLayout13.xml"[^>]*/>', rels_base).group(0)
    # retirar do pacote os gráficos e imagens antigos
    for n in list(arq):
        if n.startswith(('ppt/slides/charts/', 'ppt/embeddings/')) or (n.startswith('ppt/media/') and n != 'ppt/media/image.png'):
            del arq[n]
    ct = arq['[Content_Types].xml'].decode('utf-8-sig')
    ct = re.sub(r'<Override [^>]*PartName="/ppt/(slides/charts|embeddings)/[^"]*"[^>]*/>', '', ct)
    arq['[Content_Types].xml'] = ct.encode()
    # ordem de exibição: lista sldIdLst do presentation.xml (não o nome do arquivo); nota de cada slide pelo seu .rels
    pres = arq['ppt/presentation.xml'].decode('utf-8-sig'); prels = arq['ppt/_rels/presentation.xml.rels'].decode('utf-8-sig')
    alvo = {m.group(1): m.group(2) for m in re.finditer(r'<Relationship [^>]*?Id="([^"]+)"[^>]*?Target="([^"]+)"', prels)}
    alvo.update({m.group(2): m.group(1) for m in re.finditer(r'<Relationship [^>]*?Target="([^"]+)"[^>]*?Id="([^"]+)"', prels)})
    ordem = [alvo[r].split('/')[-1] for r in re.findall(r'<p:sldId [^>]*r:id="([^"]+)"', pres)]
    assert len(ordem) == 10, ordem
    def nota_de(arqslide):
        r = arq[f'ppt/slides/_rels/{arqslide}.rels'].decode('utf-8-sig')
        return re.search(r'Target="/?(?:\.\./)?(?:ppt/)?notesSlides/(notesSlide\d+\.xml)"', r).group(1)
    notas_de = {f: nota_de(f) for f in ordem}
    if SLIDES[0] is None:
        # capa
        s1 = arq[f'ppt/slides/{ordem[0]}'].decode('utf-8-sig')
        for v, n in CAPA.items():
            s1 = troca_texto(s1, v, n)
        if RODAPE:
            s1 = s1.replace('<a:t>CMP223 — Análise de Desempenho de Sistemas Computacionais · Etapa 2</a:t>', f'<a:t>{escape(RODAPE)}</a:t>')
        arq[f'ppt/slides/{ordem[0]}'] = s1.encode()
        nf = notas_de[ordem[0]]
        arq[f'ppt/notesSlides/{nf}'] = notas(arq[f'ppt/notesSlides/{nf}'].decode('utf-8-sig'), *FALA_CAPA).encode()
    inicio = 2 if SLIDES[0] is None else 1
    for n, item in enumerate(SLIDES[inicio - 1:], start=inicio):
        if isinstance(item, dict):
            chapeu, titulo, fig, linhas, fala, tempo = item['chapeu'], item['titulo'], None, None, item['fala'], item['tempo']
        else:
            chapeu, titulo, fig, linhas, fala, tempo = item
        fs = [troca_texto(f, 'DISTRIBUIÇÃO DOS DADOS', chapeu) if 'DISTRIBUIÇÃO DOS DADOS' in f else f for f in manter]
        fs = [re.sub(r'<a:t>Dois tipos de variabilidade:[^<]*</a:t>', f'<a:t>{escape(titulo)}</a:t>', f) for f in fs]
        fs = [re.sub(r'<a:t>7/10</a:t>', f'<a:t>{n}/10</a:t>', f) for f in fs]
        if RODAPE:
            fs = [f.replace('<a:t>CMP223 — Análise de Desempenho de Sistemas Computacionais · Etapa 2</a:t>', f'<a:t>{escape(RODAPE)}</a:t>') for f in fs]
        rels = [rel_layout, rel_logo, f'<Relationship Id="Rnotes" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide" Target="/ppt/notesSlides/{notas_de[ordem[n - 1]]}"/>']
        conteudo = ''
        if isinstance(item, dict):
            conteudo = blocos(item, arq, rels)
        elif fig:
            b = (FIG/fig).read_bytes(); arq[f'ppt/media/{fig}'] = b
            w, h = png_size(b); mw, mh = 7000000, 4650000; esc = min(mw / w, mh / h)
            conteudo += figura(60, 'Rfig', 502920, 1300000, int(w * esc), int(h * esc))
            rels.append(f'<Relationship Id="Rfig" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="/ppt/media/{fig}"/>')
            conteudo += caixa(61, 7750000, 1450000, 3950000, 4500000, linhas, 1600)
        else:
            conteudo += caixa(61, 502920, 1500000, 11000000, 4700000, linhas, 2000)  # formato antigo, só texto
        xml = base[:sp_tree_ini] + ''.join(fs) + conteudo + base[sp_tree_fim:]
        arq[f'ppt/slides/{ordem[n - 1]}'] = xml.encode()
        arq[f'ppt/slides/_rels/{ordem[n - 1]}.rels'] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                                                      + ''.join(rels) + '</Relationships>').encode()
        nf = notas_de[ordem[n - 1]]
        arq[f'ppt/notesSlides/{nf}'] = notas(arq[f'ppt/notesSlides/{nf}'].decode('utf-8-sig'), fala, tempo).encode()
    # metadados: só o autor
    for n in ('docProps/core.xml', 'docProps/app.xml'):
        if n in arq:
            t = arq[n].decode('utf-8-sig')
            t = re.sub(r'<dc:creator>[^<]*</dc:creator>', '<dc:creator>Henrique Hermany</dc:creator>', t)
            t = re.sub(r'<cp:lastModifiedBy>[^<]*</cp:lastModifiedBy>', '<cp:lastModifiedBy>Henrique Hermany</cp:lastModifiedBy>', t)
            t = re.sub(r'<Company>[^<]*</Company>', '<Company></Company>', t)
            t = re.sub(r'<dc:title>[^<]*</dc:title>', '<dc:title>CMP223 Etapa 2: custo de transferências RAM–GPU</dc:title>', t)
            arq[n] = t.encode()
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(SAIDA, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', arq.pop('[Content_Types].xml'))
        for n, b in arq.items():
            z.writestr(n, b)
    print(SAIDA, SAIDA.stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
