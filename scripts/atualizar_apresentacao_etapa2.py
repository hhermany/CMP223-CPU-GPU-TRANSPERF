"""Atualiza a apresentação da Etapa 2 preservando o pacote OOXML original.

Atualiza textos, gráficos nativos e uma declaração visível de uso de IA.
Não exporta PDFs nem envia arquivos a serviços externos.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import zipfile
from pathlib import Path
from tempfile import NamedTemporaryFile, gettempdir
from xml.etree import ElementTree as ET

os.environ.setdefault("MPLCONFIGDIR", str(Path(gettempdir()) / "cmp223-matplotlib-cache"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

P = "http://schemas.openxmlformats.org/presentationml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
C = "http://schemas.openxmlformats.org/drawingml/2006/chart"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
EP = "http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"

ET.register_namespace("p", P)
ET.register_namespace("a", A)
ET.register_namespace("c", C)
ET.register_namespace("r", R)
ET.register_namespace("", PKG)

TEXT = {
    1: {
        "Medição Experimental do Custo de Transferência de Dados entre RAM e GPURAM":
            "Medição experimental do custo de transferência entre RAM e GPU",
    },
    2: {
        "Como o volume, a memória host e o fracionamento afetam o custo H2D?":
            "Como B, M, D e K se associam à latência e à banda observada pelo host?",
        "D2H permite observar assimetrias do caminho.":
            "H2D é o foco; D2H é uma comparação complementar.",
    },
    4: {
        "Banda efetiva = B / (T em ms × 10⁶), em GB/s decimais":
            "B é o total: cada chamada move B/K. Banda efetiva = B/(T em ms × 10⁶), GB/s decimais.",
    },
    5: {
        "Nove das onze famílias têm piloto validado.":
            "Inventário técnico: 11/11 famílias; base revisada: 20 jobs em 8 nós.",
        "CUDA e HIP; coleta nativa em x86_64 e ARM.":
            "Três outras famílias têm apenas pilotos de cobertura; não estimam precisão entre jobs.",
        "CPU, GPU, Bus ID, link e software registrados por execução.":
            "Coleta CUDA/HIP nativa em x86_64 e ARM; CPU, GPU, BusID, link e software registrados.",
    },
    6: {
        "H2D · efeito da memória host": "H2D · banda efetiva observada pelo host",
        "B = 256 MiB · K = 1 · média de ΣB/ΣT por job":
            "B = 256 MiB · K = 1 · GB/s decimais · média com peso igual entre jobs",
        "3 jobs por plataforma · 30 repetições por condição em cada job":
            "J = 3 · N = 30 por job · seleção descritiva, sem intervalos de confiança",
    },
    7: {
        "D2H · efeito da memória host": "D2H · banda efetiva observada pelo host",
        "B = 256 MiB · K = 1 · média de ΣB/ΣT por job":
            "B = 256 MiB · K = 1 · GB/s decimais · média com peso igual entre jobs",
        "3 jobs por plataforma · 30 repetições por condição em cada job":
            "J = 3 · N = 30 por job · seleção descritiva, sem intervalos de confiança",
    },
    8: {
        "Histogramas dependem das classes; examinar sequência e ECDF.":
            "Histogramas dependem das classes; sequência e ECDF complementam a leitura.",
        "24 baterias compararam afinidade e observador periódico.":
            "Diagnósticos de afinidade e observador periódico são separados da medição principal.",
        "Associação com a condição anterior não demonstra causa.":
            "Extremos e falhas são preservados; associação temporal não identifica causa.",
    },
    9: {
        "Repetições dentro e entre jobs": "N e J: repetição intrajob e replicação entre jobs",
        "N: repetições de uma condição dentro do job.":
            "N: repetições por condição dentro de um job; J: jobs separados no mesmo nó/protocolo.",
        "J: execuções separadas no mesmo nó e protocolo.":
            "Base revisada: seis nós J=3/N=30; Beagle e Blaise J=1/N=10.",
        "Novos pilotos N=30/J=3 ampliam a evidência entre execuções.":
            "Calibração em 25/10 02:41 UTC: 7 pares completos (J=1), todos aguardam revisão científica.",
    },
    10: {
        "Coleta: plano, fontes, inventário, comandos, stdout e stderr.":
            "Coleta: plano, fontes/diffs, inventário, comandos, stdout/stderr e falhas preservadas.",
        "Análise posterior: R, Tidyverse, ggplot2 e RMarkdown.":
            "Análise: R, Tidyverse, ggplot2 e RMarkdown; caderno liga código, figuras e interpretação.",
        "12 tabelas e nove ambientes reconstruídos no Guix.":
            "Guix/R reproduziu 17 tabelas e 1.656 hashes; Python conferiu 3.200 médias e 8.640 previsões.",
    },
    11: {
        "Janela de tempo revisada; resultados antigos separados.":
            "Sincronização final incluída na janela; protocolo antigo permanece separado.",
        "Inventários antigos incompletos: limitação explícita, sem preencher por suposição.":
            "Falha inicial: clock_resolution.cpp não chegou ao scratch; correção v2 testada, tentativa preservada.",
        "Cobertura e dimensionamento formal ainda em andamento.":
            "Snapshots pré/pós não provam estabilidade; calibração não aprova campanha formal.",
    },
    12: {
        "Progresso e próximos passos": "Progresso, precisão e próximos passos",
        "Pipeline verificado; precisão e controles ainda em avaliação.":
            "Base revisada: 20 jobs e 89.600 medições; inventário técnico cobre 11/11 famílias.",
        "Concluir pilotos replicados, precisão e cobertura; integrar novos resultados.":
            "Nenhum nó J=3 atinge 5% em todas as 160 condições; calibração segue separada da base.",
        "Apoio de IA documentado; revisão e interpretação pelo autor antes da entrega.":
            "Revisar novos pares, fechar N/J e controles, validar o texto e ensaiar a apresentação.",
    },
}

AI_TEXT = {
    "ETAPA 2": "TRANSPARÊNCIA",
    "Progresso, precisão e próximos passos": "Uso de IA e responsabilidade",
    "Base revisada: 20 jobs e 89.600 medições; inventário técnico cobre 11/11 famílias.":
        "Agentes: ChatGPT/Codex (OpenAI) nesta revisão; Claude Code/Cowork e Perplexity em etapas anteriores, como declarado no histórico.",
    "Nenhum nó J=3 atinge 5% em todas as 160 condições; calibração segue separada da base.":
        "Dados: repositório, PCAD, Moodle, Projeto.pdf e Etapa 1. Método: cruzar código, hashes, logs e rubrica; qualificar o que não tem suporte.",
    "Revisar novos pares, fechar N/J e controles, validar o texto e ensaiar a apresentação.":
        "Auxílio em texto, scripts, tabelas, análises e slides. Nenhuma medição gerada por IA; cálculos conferidos com Python/NumPy e Guix/R. Revisão final do autor pendente.",
}

AI_BODY_TEXT = {
    AI_TEXT[key]
    for key in (
        "Base revisada: 20 jobs e 89.600 medições; inventário técnico cobre 11/11 famílias.",
        "Nenhum nó J=3 atinge 5% em todas as 160 condições; calibração segue separada da base.",
        "Revisar novos pares, fechar N/J e controles, validar o texto e ensaiar a apresentação.",
    )
}

PROGRESS_NOTE = (
    "Síntese: base revisada de 20 jobs/89.600 medidas e inventário 11/11; resultados ainda preliminares. "
    "Nenhum nó J=3 alcança a meta individual de 5% em todas as 160 condições. A calibração de N=30 segue separada; "
    "novos pares precisam de revisão científica e a campanha formal não foi aprovada. Fontes: manuscrito, revisão científica "
    "de 24/10 e fotografia Slurm de 25/10/2026 02:41 UTC. Revisão humana e ensaio ainda pendentes."
)


def xml_bytes(root: ET.Element) -> bytes:
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def shape_text(sp: ET.Element) -> str:
    return "".join(t.text or "" for t in sp.findall(f".//{{{A}}}t"))


def replace_shape_text(root: ET.Element, replacements: dict[str, str], *, require_all: bool = True) -> None:
    seen: set[str] = set()
    for sp in root.findall(f".//{{{P}}}sp"):
        old = shape_text(sp)
        if old not in replacements:
            continue
        runs = sp.findall(f".//{{{A}}}t")
        if not runs:
            continue
        runs[0].text = replacements[old]
        for run in runs[1:]:
            run.text = ""
        seen.add(old)
    missing = set(replacements) - seen
    if require_all and missing:
        raise ValueError(f"Textos não encontrados no slide: {sorted(missing)}")


def replace_note_text(root: ET.Element, old: str, new: str) -> None:
    for sp in root.findall(f".//{{{P}}}sp"):
        if shape_text(sp) == old:
            runs = sp.findall(f".//{{{A}}}t")
            runs[0].text = new
            for run in runs[1:]:
                run.text = ""
            return
    raise ValueError("Texto de nota do slide 12 não encontrado")


def set_literal(parent: ET.Element, tag: str, values: list[str]) -> None:
    literal = parent.find(f"{{{C}}}{tag}")
    if literal is None:
        raise ValueError(f"Cache {tag} ausente")
    count = literal.find(f"{{{C}}}ptCount")
    if count is None:
        count = ET.Element(f"{{{C}}}ptCount")
        literal.insert(0 if tag == "strLit" else 1, count)
    count.set("val", str(len(values)))
    for point in list(literal.findall(f"{{{C}}}pt")):
        literal.remove(point)
    for index, value in enumerate(values):
        point = ET.SubElement(literal, f"{{{C}}}pt", {"idx": str(index)})
        ET.SubElement(point, f"{{{C}}}v").text = value


def update_chart(root: ET.Element, categories: list[str], series_data: dict[str, list[float]]) -> None:
    series = root.findall(f".//{{{C}}}ser")
    if len(series) != 2:
        raise ValueError("Esperados dois grupos de memória no gráfico")
    for item in series:
        name_node = item.find(f"{{{C}}}tx/{{{C}}}v")
        if name_node is None or name_node.text not in series_data:
            raise ValueError("Série de memória desconhecida no gráfico")
        cat = item.find(f"{{{C}}}cat")
        val = item.find(f"{{{C}}}val")
        if cat is None or val is None:
            raise ValueError("Dados do gráfico incompletos")
        set_literal(cat, "strLit", categories)
        set_literal(val, "numLit", [format(v, ".15g") for v in series_data[name_node.text]])


def render_chart_png(categories: list[str], series_data: dict[str, list[float]], direction: str) -> bytes:
    """Gera fallback visual para renderizadores que ignoram os gráficos OOXML do deck."""
    fig, ax = plt.subplots(figsize=(10.94, 3.85), dpi=200)
    fig.patch.set_facecolor("#f7f7f7")
    ax.set_facecolor("#f7f7f7")
    x = list(range(len(categories)))
    width = 0.34
    pageable = series_data.get("pageable", series_data.get("Pageable"))
    pinned = series_data.get("pinned", series_data.get("Pinned"))
    if pageable is None or pinned is None:
        raise ValueError("Séries pageable/pinned ausentes nos dados do gráfico")
    bars_a = ax.bar([v - width / 2 for v in x], pageable, width,
                    label="Pageable", color="#777777", zorder=3)
    bars_b = ax.bar([v + width / 2 for v in x], pinned, width,
                    label="Pinned", color="#c60000", zorder=3)
    ax.set_xticks(x, categories)
    ax.set_ylabel("Banda efetiva observada pelo host (GB/s)", fontsize=8)
    ax.set_ylim(0, 34)
    ax.set_yticks(range(0, 35, 5))
    ax.tick_params(axis="both", labelsize=8, length=0, colors="#444444")
    ax.grid(axis="y", color="#d7d7d7", linewidth=0.7, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#999999")
    ax.spines["bottom"].set_color("#999999")
    ax.legend(frameon=False, ncols=2, loc="upper left", fontsize=8)
    ax.bar_label(bars_a, fmt="%.1f", padding=2, fontsize=7, color="#555555")
    ax.bar_label(bars_b, fmt="%.1f", padding=2, fontsize=7, color="#8d0000")
    fig.subplots_adjust(left=0.075, right=0.985, top=0.91, bottom=0.17)
    output = io.BytesIO()
    fig.savefig(output, format="png", dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)
    return output.getvalue()


def replace_chart_frame_with_picture(parts: dict[str, bytes], slide_no: int, image: bytes,
                                     direction: str) -> None:
    slide = ET.fromstring(parts[f"ppt/slides/slide{slide_no}.xml"])
    tree = slide.find(f".//{{{P}}}spTree")
    frame = tree.find(f"{{{P}}}graphicFrame")
    if frame is None or frame.find(f".//{{{C}}}chart") is None:
        raise ValueError(f"Gráfico OOXML ausente no slide {slide_no}")
    xfrm = frame.find(f"{{{P}}}xfrm")
    if xfrm is None:
        raise ValueError(f"Geometria do gráfico ausente no slide {slide_no}")
    off, ext = xfrm.find(f"{{{A}}}off"), xfrm.find(f"{{{A}}}ext")
    rel_id = f"RStage2RenderedChart{direction}"
    image_name = f"stage2-chart-{direction.lower()}.png"
    pic = ET.Element(f"{{{P}}}pic")
    nv = ET.SubElement(pic, f"{{{P}}}nvPicPr")
    ET.SubElement(nv, f"{{{P}}}cNvPr", {
        "id": "20", "name": f"Gráfico {direction} renderizado",
        "descr": (f"Gráfico de barras {direction}; condição B=256 MiB, K=1; médias descritivas "
                  "com peso igual entre três jobs por nó; sem intervalos de confiança."),
    })
    pic_props = ET.SubElement(nv, f"{{{P}}}cNvPicPr")
    ET.SubElement(pic_props, f"{{{A}}}picLocks", {"noChangeAspect": "1"})
    ET.SubElement(nv, f"{{{P}}}nvPr")
    fill = ET.SubElement(pic, f"{{{P}}}blipFill")
    ET.SubElement(fill, f"{{{A}}}blip", {f"{{{R}}}embed": rel_id})
    stretch = ET.SubElement(fill, f"{{{A}}}stretch")
    ET.SubElement(stretch, f"{{{A}}}fillRect")
    props = ET.SubElement(pic, f"{{{P}}}spPr")
    pic_xfrm = ET.SubElement(props, f"{{{A}}}xfrm")
    ET.SubElement(pic_xfrm, f"{{{A}}}off", dict(off.attrib))
    ET.SubElement(pic_xfrm, f"{{{A}}}ext", dict(ext.attrib))
    geom = ET.SubElement(props, f"{{{A}}}prstGeom", {"prst": "rect"})
    ET.SubElement(geom, f"{{{A}}}avLst")
    children = list(tree)
    tree.remove(frame)
    tree.insert(children.index(frame), pic)
    parts[f"ppt/slides/slide{slide_no}.xml"] = xml_bytes(slide)

    rels_name = f"ppt/slides/_rels/slide{slide_no}.xml.rels"
    rels = ET.fromstring(parts[rels_name])
    ET.SubElement(rels, f"{{{PKG}}}Relationship", {
        "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image",
        "Target": f"/ppt/media/{image_name}", "Id": rel_id,
    })
    parts[rels_name] = xml_bytes(rels)
    parts[f"ppt/media/{image_name}"] = image


def update_relationship_target(root: ET.Element, relationship_type_suffix: str, old_target: str, new_target: str) -> None:
    for relationship in root.findall(f"{{{PKG}}}Relationship"):
        if relationship.get("Type", "").endswith(relationship_type_suffix) and relationship.get("Target") == old_target:
            relationship.set("Target", new_target)
            return
    raise ValueError(f"Relacionamento não encontrado: {old_target}")


def add_slide_13(parts: dict[str, bytes]) -> None:
    slide12 = ET.fromstring(parts["ppt/slides/slide12.xml"])
    replace_shape_text(slide12, AI_TEXT)
    body_shapes = []
    for sp in slide12.findall(f".//{{{P}}}sp"):
        if shape_text(sp) in AI_BODY_TEXT:
            body_shapes.append(sp)
    for sp in body_shapes:
        xfrm = sp.find(f".//{{{A}}}xfrm")
        if xfrm is not None:
            off = xfrm.find(f"{{{A}}}off")
            ext = xfrm.find(f"{{{A}}}ext")
            if off is not None:
                y = int(off.get("y", "0"))
                if y < 2_500_000:
                    off.set("y", "1650000")
                elif y < 3_700_000:
                    off.set("y", "3000000")
                else:
                    off.set("y", "4350000")
            if ext is not None:
                ext.set("cy", "1150000")
        for run in sp.iter():
            if run.tag in {f"{{{A}}}rPr", f"{{{A}}}defRPr", f"{{{A}}}endParaRPr"}:
                run.set("sz", "1500")
    parts["ppt/slides/slide13.xml"] = xml_bytes(slide12)

    slide_rels = ET.fromstring(parts["ppt/slides/_rels/slide12.xml.rels"])
    update_relationship_target(slide_rels, "/notesSlide", "/ppt/notesSlides/notesSlide12.xml", "/ppt/notesSlides/notesSlide13.xml")
    parts["ppt/slides/_rels/slide13.xml.rels"] = xml_bytes(slide_rels)

    notes = ET.fromstring(parts["ppt/notesSlides/notesSlide12.xml"])
    old_note = "Fechar: Etapa2 demonstra progresso e validação; não precisa fingir análise final. IA: Codex/OpenAI auxiliou programação, organização, análise e redação, com autonomia autorizada por etapas; recebeu fontes, PDFs, logs e dados. Aceitação: validações automáticas, hashes, conferências independentes e revisão do autor ainda necessária. Não declarar revisão humana concluída. Fonte: Projeto.pdf seções3,5.3,6; manuscript/etapa2-parcial.md. Preparar respostas sobre B/T, sincronização final, N/J, NUMA e limites de causalidade."
    ai_note = (
        "Declaração exigida pelo Projeto.pdf, seção 5.3. ChatGPT/Codex (OpenAI) foi usado nesta revisão semiautônoma; "
        "a proposta da Etapa 1 declarou ChatGPT, Claude Code e Perplexity, e o histórico do Git registra Claude Code/Cowork na extensão AMD/ROCm. "
        "o autor definiu objetivo/escopo e o agente iterou sobre código, texto e evidências. Dados: repositório Git, fontes, "
        "dados/manifests/logs do PCAD, Projeto.pdf, materiais Moodle e arquivos da Etapa 1. Método: localizar cada afirmação, "
        "confrontá-la com código, hashes, logs e rubrica; qualificar/rejeitar conteúdo sem suporte; validar aritmética com Python/NumPy "
        "e Guix/R. Auxílio parcial nas seções 1–7, scripts auxiliares, tabelas/sínteses, documentação e slides. Nenhuma medição foi "
        "gerada por IA. A revisão e interpretação humanas finais ainda não foram concluídas e devem ser feitas pelo autor antes da entrega."
    )
    replace_note_text(notes, PROGRESS_NOTE, ai_note)
    parts["ppt/notesSlides/notesSlide13.xml"] = xml_bytes(notes)

    notes_rels = ET.fromstring(parts["ppt/notesSlides/_rels/notesSlide12.xml.rels"])
    update_relationship_target(notes_rels, "/slide", "/ppt/slides/slide12.xml", "/ppt/slides/slide13.xml")
    parts["ppt/notesSlides/_rels/notesSlide13.xml.rels"] = xml_bytes(notes_rels)

    presentation = ET.fromstring(parts["ppt/presentation.xml"])
    slide_ids = presentation.find(f"{{{P}}}sldIdLst")
    if slide_ids is None:
        raise ValueError("Lista de slides ausente")
    next_id = max(int(item.get("id", "0")) for item in slide_ids) + 1
    ET.SubElement(slide_ids, f"{{{P}}}sldId", {"id": str(next_id), f"{{{R}}}id": "RStage2AI13"})
    parts["ppt/presentation.xml"] = xml_bytes(presentation)

    pres_rels = ET.fromstring(parts["ppt/_rels/presentation.xml.rels"])
    ET.SubElement(pres_rels, f"{{{PKG}}}Relationship", {
        "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide",
        "Target": "/ppt/slides/slide13.xml", "Id": "RStage2AI13",
    })
    parts["ppt/_rels/presentation.xml.rels"] = xml_bytes(pres_rels)

    content_types = ET.fromstring(parts["[Content_Types].xml"])
    for part_name in ("/ppt/slides/slide13.xml", "/ppt/notesSlides/notesSlide13.xml"):
        ET.SubElement(content_types, f"{{{CT}}}Override", {
            "PartName": part_name,
            "ContentType": "application/vnd.openxmlformats-officedocument.presentationml.slide+xml"
            if "slides/slide" in part_name else
            "application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml",
        })
    parts["[Content_Types].xml"] = xml_bytes(content_types)

    app = ET.fromstring(parts["docProps/app.xml"])
    slides = app.find(f"{{{EP}}}Slides")
    if slides is not None:
        slides.text = "13"
    notes_count = app.find(f"{{{EP}}}Notes")
    if notes_count is not None:
        notes_count.text = "13"
    parts["docProps/app.xml"] = xml_bytes(app)


def build(source: Path, output: Path, data_path: Path) -> None:
    source, output, data_path = source.resolve(), output.resolve(), data_path.resolve()
    if source == output:
        raise ValueError("Use um caminho de saída diferente do arquivo fonte")
    data = json.loads(data_path.read_text(encoding="utf-8"))
    categories = data["categories"]
    if len(categories) != 6 or data.get("jobs_per_node") != 3:
        raise ValueError("Os gráficos da revisão exigem as seis plataformas com J=3")
    parts: dict[str, bytes] = {}
    with zipfile.ZipFile(source) as archive:
        parts = {name: archive.read(name) for name in archive.namelist()}
    for slide_no, replacements in TEXT.items():
        root = ET.fromstring(parts[f"ppt/slides/slide{slide_no}.xml"])
        replace_shape_text(root, replacements)
        parts[f"ppt/slides/slide{slide_no}.xml"] = xml_bytes(root)
    for slide_no, direction in ((6, "H2D"), (7, "D2H")):
        chart = ET.fromstring(parts[f"ppt/slides/charts/chart{slide_no - 5}.xml"])
        update_chart(chart, categories, data["data"][direction])
        parts[f"ppt/slides/charts/chart{slide_no - 5}.xml"] = xml_bytes(chart)
        replace_chart_frame_with_picture(
            parts, slide_no, render_chart_png(categories, data["data"][direction], direction), direction
        )
    for theme_name in [name for name in parts if name.startswith("ppt/") and "/theme/" in name and name.endswith(".xml")]:
        theme = ET.fromstring(parts[theme_name])
        changed = False
        for font in theme.findall(f".//{{{A}}}latin"):
            if font.get("typeface") in {"Aptos", "Calibri"}:
                font.set("typeface", "Arial")
                changed = True
        if changed:
            parts[theme_name] = xml_bytes(theme)
    notes12 = ET.fromstring(parts["ppt/notesSlides/notesSlide12.xml"])
    old_note = "Fechar: Etapa2 demonstra progresso e validação; não precisa fingir análise final. IA: Codex/OpenAI auxiliou programação, organização, análise e redação, com autonomia autorizada por etapas; recebeu fontes, PDFs, logs e dados. Aceitação: validações automáticas, hashes, conferências independentes e revisão do autor ainda necessária. Não declarar revisão humana concluída. Fonte: Projeto.pdf seções3,5.3,6; manuscript/etapa2-parcial.md. Preparar respostas sobre B/T, sincronização final, N/J, NUMA e limites de causalidade."
    replace_note_text(notes12, old_note, PROGRESS_NOTE)
    parts["ppt/notesSlides/notesSlide12.xml"] = xml_bytes(notes12)
    add_slide_13(parts)
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=output.parent, suffix=".pptx", delete=False) as tmp:
        temporary = Path(tmp.name)
    try:
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, content in parts.items():
                archive.writestr(name, content)
        with zipfile.ZipFile(temporary) as check:
            bad = check.testzip()
            if bad:
                raise ValueError(f"PPTX inválido em {bad}")
            for name in parts:
                if name.endswith(".xml") or name.endswith(".rels"):
                    ET.fromstring(check.read(name))
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--data", type=Path, required=True)
    args = parser.parse_args()
    build(args.source, args.output, args.data)
    print(args.output.resolve())


if __name__ == "__main__":
    main()
