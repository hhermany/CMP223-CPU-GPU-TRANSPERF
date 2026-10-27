"""Monta o deck de entrega da Etapa 2 a partir do deck de 10 minutos.

Usa somente a biblioteca padrão (o frontend do PCAD não tem python-pptx). Edições:
- o antigo slide 9 (orçamento Slurm) vira o slide 4, "resultado principal", com a
  figura gerada por analysis/figura_slide_banda.R; o custo do piloto passa ao slide de jobs;
- unifica a mensagem sobre número de jobs (v2 × v3), reduz jargão e traduz o rodapé;
- reescreve as notas afetadas e corrige trechos colados nas notas finais.

Uso: python3 scripts/montar_etapa2_entrega.py <deck-10min.pptx> <figura.png> <saida.pptx>
"""
import html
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
        ("1 KiB: pinned ≈0,5 µs mais lento", 1700, False, INK),
        (" ", 900, False, INK),
        ("O efeito da memória depende do volume: interação B × M.", 1900, True, RED),
    ])
    new += textbox(42, 600075, 5560000, 10858500, 420000, [
        ("Cidia / RTX 2080 Ti · H2D, K = 1 · v3 · 8 jobs × 30 repetições · IC95% entre jobs "
         "(menor que os marcadores) · fonte: caderno v3", 1250, False, GRAY),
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
        "Tabela: conditional-planning.csv, workflow/escopo-etapa2.json e docs/FUNDAMENTACAO-AMOSTRAGEM.md. Menor J inteiro "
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
         "Rubrica: Projeto.pdf §3 (parcial), docs/MATRIZ-REQUISITOS-ETAPA2.md. A reprodutibilidade histórica Guix/R "
         "(job 833139) cobre uma campanha Tupi4; não equivale a recoleta física nem ao estudo completo. O replay Python "
         "atual reconstrói 3.200 médias de 38 campanhas, 33 figuras, tabelas, séries nativas do PPTX, evidência funcional "
         "v3 e custos. A figura do resultado principal é gerada em R/ggplot2 no pack Guix 832008 via Slurm. IA: "
         "ChatGPT/Codex e Claude Code nesta revisão; Claude Code/Cowork e Perplexity em etapas anteriores, conforme a "
         "declaração preservada. Nenhuma medição foi sintetizada por IA. A banda média não é automaticamente o inverso da "
         "latência média. Campanha formal: piloto separado, pressupostos e contexto declarados, precisão individual real, "
         "sem parar por significância nem remover extremos. Não declara aprovação científica, revisão humana ou envio ao Moodle."],
}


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
