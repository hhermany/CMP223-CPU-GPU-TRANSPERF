#!/usr/bin/env python3
"""Monta o deck da Etapa 2 (10 slides) a partir do modelo visual do deck entregue em 30/10, só com a biblioteca padrão.

Mantém do modelo: tamanho, layout, faixa vermelha, chapéu, título, rodapé, numeração e logo INF/UFRGS (slide 1 inteiro,
com textos trocados; slides 2 a 10 a partir do slide 5 do modelo, sem o conteúdo antigo). Conteúdo: figuras de
report/figuras/png/ e textos curtos; as falas (presentation/etapa2-final/ROTEIRO.md) vão para as notas do orador.
Números: só os do relatório. Uso, na raiz do repositório: python3 scripts/montar_deck_etapa2.py
Saída: presentation/etapa2-final/CMP223-Etapa2-Apresentacao.pptx
"""
import re, struct, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

MODELO = Path('presentation/etapa2/CMP223-Etapa2-Entrega.pptx')
SAIDA = Path('presentation/etapa2-final/CMP223-Etapa2-Apresentacao.pptx')
FIG = Path('report/figuras/png')
A = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
R = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'

# (chapéu, título, figura ou None, linhas do quadro de texto, fala para as notas, tempo)
SLIDES = [
    None,  # capa: slide 1 do modelo com textos trocados
    ('PROJETO EXPERIMENTAL', '160 condições, 442 jobs, número de execuções dimensionado por piloto', None,
     ['Fatores: volume B (1 KiB a 256 MiB, ×4) · memória M (paginável, fixada) · direção D (H2D, D2H) · chamadas K (1, 4, 16, 64)',
      '30 repetições por job, em ordem embaralhada a cada repetição, com semente registrada',
      'Unidade amostral: o job (uma alocação); IC95% calculado entre jobs',
      'Piloto de 220 jobs → J por configuração (12 a 115); campanha formal de 442 jobs em 11 configurações',
      'Depois: 4 campanhas pequenas com plano e previsão registrados antes (replicação, validação cruzada, Lunaris, NUMA)'],
     'Fatorial de 160 condições, 30 repetições por job em ordem embaralhada. O job é a unidade amostral. Um piloto de 220 jobs dimensionou os 442 jobs da formal. Em seguida, quatro campanhas pequenas com plano registrado antes da coleta.', '60s'),
    ('PRECISÃO', 'Meta de 5% atingida em 1.750 das 1.760 combinações', 'fig-precisao.png',
     ['Pela mediana por job: 1.753 de 1.760', 'Exceções: 3 picos raros dentro de um job e 7 condições de um único job lento do Lunaris',
      'Replicação dias depois: 10 de 11 configurações sem mudança; o Poti2, depois de ficar fora do ar, ficou 0,4% mais rápido'],
     'A meta da proposta, IC95% de até 5% da média, foi atingida em 1.750 das 1.760 combinações. As exceções vêm de picos raros e de um único job do Lunaris. A replicação, dias depois, ficou dentro do esperado.', '45s'),
    ('RESPOSTA À PERGUNTA', 'Do que depende o custo de uma cópia', None,
     ['Volume: 82% da variação; a banda satura em n½ = (c0 + α)·β',
      'Chamadas: cada uma custa de 3,4 a 19 µs; 64 chamadas para 1 KiB custam 31 a 60× uma só',
      'Memória: fixada até 2,9× mais rápida (NVIDIA) e 6,2× (AMD); paginável até 13% mais rápida em H2D até 16 KiB (NVIDIA)',
      'Direção: menos de 0,2% da variação; importa com memória paginável',
      'Sistema: banda e custo por chamada dependem do host inteiro, não só da GPU'],
     'Uma linha por fator. O volume domina; cada chamada tem um custo fixo; a memória fixada ganha muito nos volumes intermediários, mas perde nas cópias H2D pequenas das NVIDIA; a direção importa com memória paginável; e o sistema pesa mais que a GPU.', '60s'),
    ('ONDE A BANDA SATURA', 'Dois números por máquina dizem onde a banda satura', 'fig-meia-banda.png',
     ['n½ = (c0 + α)·β: o volume em que a transmissão iguala o custo fixo', 'Previsto: de 27 KiB (Beagle) a 1,1 MiB (Sirius)',
      'Observado entre 0,79 e 1,25 vez o previsto em 21 de 22 casos', 'Abaixo de n½, a cópia paga sobretudo o custo fixo: agrupe'],
     'Com dois números por máquina, o custo fixo e a banda do enlace, o modelo prevê a partir de que volume a cópia aproveita o enlace: de 27 KiB a 1,1 MiB. Em 21 de 22 casos, o observado fica entre 0,79 e 1,25 vez o previsto. Todos os hosts caem na mesma curva.', '60s'),
    ('SISTEMA OU GPU', 'O sistema importa mais que a GPU', 'fig-mesma-gpu.png',
     ['Mesma GTX 1080 Ti: 3,2 GB/s (Gen2 ×8) ou 12,0 GB/s (Gen3 ×16)',
      'No próprio Beagle: GPU num slot de 8 lanes 3,2 GB/s; a outra, num de 16, 6,2 GB/s (1,96×)', 'RTX 4070, RTX 4090 e L40S no mesmo Gen4: 23,9 a 26,3 GB/s',
      'Mesmo chip AD102: 3,7 µs ou 8,4 µs por cópia de 1 KiB, conforme o host'],
     'A mesma GTX 1080 Ti dá 3,2 ou 12 GB/s conforme o servidor. GPUs bem diferentes no mesmo enlace Gen4 dão quase a mesma banda. E o mesmo chip custa mais que o dobro por chamada num host com CPU Arm. A auditoria do enlace mostrou a prova mais direta: no Beagle, as duas GPUs iguais estão em slots de 8 e de 16 lanes, e a segunda entrega quase exatamente o dobro.', '60s'),
    ('MEMÓRIA FIXADA E NUMA', 'Memória fixada: compensa conforme o volume e o host', 'fig-pinned-mapa.png',
     ['NVIDIA: a paginável ganha em H2D até 16 KiB', 'Maior ganho da fixada entre 256 KiB e 1 MiB (até 2,9×); nas AMD, 6,2× em 4 MiB',
      'Volumes grandes: paginável nunca passa do menor entre enlace e cópia da CPU, e fica perto dele em 15 de 20 casos (10 hosts)',
      'Grace2: CPU no soquete errado deixa D2H paginável 2,2× mais lento (exploratório)'],
     'O mapa mostra onde a memória fixada compensa. Nas NVIDIA, a paginável ganha nas cópias H2D pequenas. No Grace2, com memória paginável, a CPU no soquete errado deixou a cópia D2H 2,2 vezes mais lenta. Isso apareceu numa figura, não numa regra registrada: por isso está declarado como exploratório. E por que o ganho depende do host? Com memória paginável, a CPU copia os dados para um buffer intermediário; medi a velocidade dessa cópia em 10 hosts: a banda paginável nunca passou do menor entre o enlace e essa cópia, e ficou perto dele em 15 de 20 casos, como previsto antes da medição. Nos dois desktops Intel mais novos, outra coisa limita.', '60s'),
    ('INVESTIGAÇÃO', 'Cidia: enlace Gen3 ×16, mas só 46% do nominal', None,
     ['Plano e hipóteses registrados antes da coleta; Saude como controle (12,0 GB/s)',
      'Descartado: defeito de placa ou slot (as duas GPUs dão 7,29 e 7,28 GB/s)',
      'Descartado: queda do enlace (Gen3 ×16 durante as cópias) e erros de transmissão (0 retransmissões)',
      'Afinidade NUMA explica só 8%; IOMMU: hosts Gen3 com IOMMU ficam abaixo do sem, mas em Gen4 é o contrário',
      'Limite (informativo): como usuário, lspci -vvv responde "access denied"; MaxPayload e MaxReadReq só um administrador do PCAD lê'],
     'Enlace Gen3 x16, mas só 46% do nominal. Investiguei com hipóteses registradas antes: não é defeito de placa nem de slot, o enlace não cai e não há erros de transmissão; a afinidade NUMA explica só 8%. O IOMMU aparece associado em Gen3, mas a associação se inverte em Gen4, então não explica. Há um limite: como usuário, o lspci responde access denied, e MaxPayload e MaxReadReq só um administrador lê. Fica como informação aos administradores do PCAD.', '60s'),
    ('ANDAMENTO', 'Dificuldades e o que mudou desde a proposta', None,
     ['Custo por repetição estimado errado → errata; N = 30 mantido', 'Jobs encerrados por tempo não se registravam → aviso do Slurm tratado e testado',
      'CPU 0 fixa, com a GPU no outro soquete em 4 hosts → efeito medido à parte',
      'Um job lento no Lunaris → mantido; diagnóstico de 40 jobs: 0 casos', 'Poti2 fora do ar de 29/10 a 03/11: medido depois de voltar'],
     'Quatro dificuldades mudaram o trabalho: o erro no custo por repetição, corrigido com errata; os jobs encerrados por tempo, que agora se registram; a CPU no soquete errado, medida à parte; e o job lento do Lunaris, investigado sem ser removido.', '45s'),
    ('PRÓXIMOS PASSOS', 'O que falta e como reproduzir', None,
     ['Falta: DOI dos dados; leitura da configuração de PCIe pelos administradores (informativo)',
      'Reprodutibilidade: um script reconstrói todos os resultados do relatório a partir dos dados brutos do Git, e eles saem idênticos',
      'Planos e previsões em commit antes de cada coleta; dados de cada job com SHA256'],
     'Falta o DOI dos dados. Um script reconstrói todos os resultados do relatório a partir dos dados brutos, e eles saem idênticos.', '30s'),
]
RODAPE = None  # texto do rodapé, quando diferente do modelo (deck da Etapa 3)
CAPA = {'ETAPA 2 · RESULTADOS E CAMPANHA FORMAL': 'ETAPA 2 · ANDAMENTO E RESULTADOS', 'Da proposta aos resultados:': 'Pergunta:',
        'o que se confirmou': 'do que depende o custo', 'e o que mudou': 'de copiar dados RAM ↔ GPU?'}
FALA_CAPA = ('O estudo mede quanto custa copiar dados entre a RAM e a GPU e do que isso depende. Medi o tempo de cópia visto pelo host em onze '
             'configurações do PCAD, variando volume, tipo de memória, direção e número de chamadas.', '40s')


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


def troca_texto(xml, velho, novo):
    alvo = f'<a:t>{escape(velho)}</a:t>'
    assert xml.count(alvo) == 1, velho
    return xml.replace(alvo, f'<a:t>{escape(novo)}</a:t>')


def notas(xml, fala, tempo):
    i = xml.index('type="body"'); j = xml.index('<a:p ', i); k = xml.index('</p:txBody>', i)
    ps = ''.join(f'<a:p {A}><a:r><a:t>{escape(t)}</a:t></a:r></a:p>' for t in (f'TEMPO SUGERIDO: {tempo}', 'FALA', fala))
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
    # capa
    s1 = arq[f'ppt/slides/{ordem[0]}'].decode('utf-8-sig')
    for v, n in CAPA.items():
        s1 = troca_texto(s1, v, n)
    if RODAPE:
        s1 = s1.replace('<a:t>CMP223 — Análise de Desempenho de Sistemas Computacionais · Etapa 2</a:t>', f'<a:t>{escape(RODAPE)}</a:t>')
    arq[f'ppt/slides/{ordem[0]}'] = s1.encode()
    nf = notas_de[ordem[0]]
    arq[f'ppt/notesSlides/{nf}'] = notas(arq[f'ppt/notesSlides/{nf}'].decode('utf-8-sig'), *FALA_CAPA).encode()
    for n, item in enumerate(SLIDES[1:], start=2):
        chapeu, titulo, fig, linhas, fala, tempo = item
        fs = [troca_texto(f, 'DISTRIBUIÇÃO DOS DADOS', chapeu) if 'DISTRIBUIÇÃO DOS DADOS' in f else f for f in manter]
        fs = [re.sub(r'<a:t>Dois tipos de variabilidade:[^<]*</a:t>', f'<a:t>{escape(titulo)}</a:t>', f) for f in fs]
        fs = [re.sub(r'<a:t>7/10</a:t>', f'<a:t>{n}/10</a:t>', f) for f in fs]
        if RODAPE:
            fs = [f.replace('<a:t>CMP223 — Análise de Desempenho de Sistemas Computacionais · Etapa 2</a:t>', f'<a:t>{escape(RODAPE)}</a:t>') for f in fs]
        rels = [rel_layout, rel_logo, f'<Relationship Id="Rnotes" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide" Target="/ppt/notesSlides/{notas_de[ordem[n - 1]]}"/>']
        conteudo = ''
        if fig:
            b = (FIG/fig).read_bytes(); arq[f'ppt/media/{fig}'] = b
            w, h = png_size(b); mw, mh = 7000000, 4650000; esc = min(mw / w, mh / h)
            conteudo += figura(60, 'Rfig', 502920, 1300000, int(w * esc), int(h * esc))
            rels.append(f'<Relationship Id="Rfig" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="/ppt/media/{fig}"/>')
            conteudo += caixa(61, 7750000, 1450000, 3950000, 4500000, linhas, 1600)
        else:
            conteudo += caixa(61, 502920, 1500000, 11000000, 4700000, linhas, 2000)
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
