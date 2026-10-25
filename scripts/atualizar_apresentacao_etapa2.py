"""Atualiza a apresentação da Etapa 2 preservando o pacote OOXML original.

Atualiza textos, gráficos nativos e uma declaração visível de uso de IA.
Não exporta PDFs nem envia arquivos a serviços externos.
"""
from __future__ import annotations

import argparse
import csv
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
        "Anomalias: investigar antes de concluir":
            "Previsão melhora em Poti2; causa permanece aberta",
    },
    9: {
        "Repetições dentro e entre jobs": "N e J: repetição intrajob e replicação entre jobs",
        "N: repetições de uma condição dentro do job.":
            "N: repetições por condição dentro de um job; J: jobs separados no mesmo nó/protocolo.",
        "J: execuções separadas no mesmo nó e protocolo.":
            "Base revisada: seis nós J=3/N=30; Beagle e Blaise J=1/N=10.",
        "Novos pilotos N=30/J=3 ampliam a evidência entre execuções.":
            "Calibração v2: nove nós J=1/N=30; mais N não substitui replicação entre jobs.",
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
            "Base revisada: 20 jobs/89.600 medições; calibração: 9/11 nós, J=1, 43.200 medições.",
        "Concluir pilotos replicados, precisão e cobertura; integrar novos resultados.":
            "Nenhum nó J=3 atinge semi-amplitude relativa ≤5% em todas as 160 condições.",
        "Apoio de IA documentado; revisão e interpretação pelo autor antes da entrega.":
            "Resolver timeout/revisão, avaliar 2 nós pendentes, renderizar o caderno e revisar.",
    },
}

AI_TEXT = {
    "ETAPA 2": "TRANSPARÊNCIA",
    "Progresso, precisão e próximos passos": "Uso de IA e responsabilidade",
    "Base revisada: 20 jobs/89.600 medições; calibração: 9/11 nós, J=1, 43.200 medições.":
        "Agentes: ChatGPT/Codex (OpenAI) nesta revisão; Claude Code/Cowork e Perplexity em etapas anteriores, como declarado no histórico.",
    "Nenhum nó J=3 atinge semi-amplitude relativa ≤5% em todas as 160 condições.":
        "Dados: repositório, PCAD, Moodle, Projeto.pdf e Etapa 1. Método: cruzar código, hashes, logs e rubrica; qualificar o que não tem suporte.",
    "Resolver timeout/revisão, avaliar 2 nós pendentes, renderizar o caderno e revisar.":
        "Auxílio em texto, scripts, tabelas, análises e slides. Nenhuma medição gerada por IA; cálculos conferidos com Python/NumPy e Guix/R. Revisão final do autor pendente.",
}

AI_BODY_TEXT = {
    AI_TEXT[key]
    for key in (
        "Base revisada: 20 jobs/89.600 medições; calibração: 9/11 nós, J=1, 43.200 medições.",
        "Nenhum nó J=3 atinge semi-amplitude relativa ≤5% em todas as 160 condições.",
        "Resolver timeout/revisão, avaliar 2 nós pendentes, renderizar o caderno e revisar.",
    )
}

PROGRESS_NOTE = (
    "Síntese: base revisada de 20 jobs/89.600 medidas e inventário 11/11; resultados ainda preliminares. "
    "Nenhum nó J=3 alcança a meta individual de 5% em todas as 160 condições. A calibração de N=30 segue separada; "
    "nove pares foram auditados tecnicamente e descritivamente; Draco3 e Tupi4 continuam pendentes. O controlador "
    "833011 expirou no limite de 24 h e a revisão 833015 falhou porque exige todos os registros do índice como COMPLETE. "
    "A campanha formal não foi aprovada. Fonte: fotografia Slurm somente leitura de 25/10/2026 16:46 UTC e logs arquivados. "
    "RMarkdown ainda precisa ser renderizado; revisão humana e ensaio continuam pendentes."
)

CALIBRATION_NOTE = (
    "Resultado exploratório da calibração v2, fora da base principal. O CSV inclui 30 repetições medidas por condição; "
    "cinco aquecimentos por condição foram descartados antes da gravação. Para B=256 MiB/K=1, pinned apresentou "
    "ΣB/ΣT maior que pageable em H2D e D2H nos nove nós observados nessa condição. Em todos os volumes, a mediana pinned/pageable depende de B e D: em H2D é menor que 1 até 64 KiB e maior que 1 de 256 KiB em diante; em D2H pinned é maior em 35–36 dos 36 pares por volume. Há um job por nó (J=1), portanto essas repetições "
    "não estimam variabilidade entre jobs e não autorizam inferência geral/causal. Os nove pacotes passaram verificações "
    "técnicas de integridade/proveniência. A revisão descritiva por IA está feita; a confirmação humana do autor segue pendente. Os nove comandos terminaram com código 0, "
    "benchmark_status=PASS e sem verification=FAIL; o fonte fixado aborta se o memcmp pós-H2D falha. Assim, os "
    "pós-checks H2D passam no nível de cada job (9/9), enquanto o campo CSV por linha continua NOT_DIRECTLY_CHECKED, "
    "pois é gravado antes da checagem. Seed do plano, manifesto e log coincide; cada uma das 30 repetições cobre "
    "as 160 posições uma vez. Após normalizar pela mediana da condição, Q4/Q1 de ordem varia de −0,023% a +0,020%; "
    "as razões últimas/primeiras dez variam de 0,881 a 1,170 entre condições. Não interpretar como prova de ausência "
    "de deriva ou independência. D2H mantém PASS por linha. O job Poti2 registra HEAD e545484 com árvore suja e 141 "
    "caminhos não rastreados; o archive completo e os hashes foram preservados, mas o commit isolado não identifica "
    "a fonte executada. Evidência: manuscript/evidence/calibration-20261025/analysis/ e "
    "docs/scientific-validation-20261025/calibration-state-20261025T164600Z.json."
)

SPEAKER_NOTES = {
    5: (
        "Separar o inventário das plataformas da base estatística. O inventário técnico identifica 11/11 famílias; "
        "a base revisada contém 20 jobs em oito nós. Seis nós têm J=3/N=30 e Beagle/Blaise têm J=1/N=10. "
        "Cobertura técnica não equivale a replicação nem a evidência de precisão. As oito coletas novas estão em outra "
        "coorte e não alteram esses números. Nove jobs suplementares foram auditados, todos com J=1, mas não alteram a "
        "base revisada. Diferenças entre nós comparam sistemas completos; não atribuir o contraste "
        "a CPU, GPU ou PCIe isoladamente. Fonte: docs/REVISAO-CIENTIFICA-2026-10-24.md."
    ),
    6: (
        "H2D é a direção principal. O gráfico fixa B=256 MiB e K=1 em seis nós com J=3/N=30. Cada ponto primeiro "
        "resume ΣB/ΣT por job e depois recebe o mesmo peso na média entre três jobs. Não é média de B/T e não é "
        "incerteza entre jobs. Pinned é maior nesta condição em todos os seis nós mostrados; isso não responde a todas "
        "as 160 condições. Dados reproduzíveis: presentation/etapa2/dados-graficos.json e "
        "manuscript/scientific-review-20261024/entre-jobs/between-job-summary.csv."
    ),
    7: (
        "D2H é comparação complementar, com a mesma condição e agregação do gráfico H2D. A simetria observada neste "
        "recorte não demonstra efeito universal nem separa direção de outras diferenças do sistema. Os intervalos de "
        "confiança não são mostrados; não apresentar as alturas como estimativa precisa de plataforma. Fontes e hash "
        "em presentation/etapa2/dados-graficos.json e manuscript/scientific-review-20261024/entre-jobs/."
    ),
    8: (
        "Caso exploratório previamente selecionado: Poti2, pageable/D2H, 64 KiB, K=1. Nos três blocos retidos "
        "integralmente, o erro relativo absoluto mediano foi 4,04%, 2,93% e 2,29% para o modelo com tamanho da "
        "condição anterior, contra 15,64%, 14,37% e 14,42% para a referência constante. A validação mantém bloco/seed "
        "completo fora do ajuste. Lunaris não mostrou melhora material. O caso foi escolhido após os pilotos; alocação, "
        "aquecimento e ordem intervêm entre condições. O padrão não identifica cache, alocador ou frequência como causa, "
        "não generaliza para outras condições e não justifica remover extremos. Fonte: "
        "manuscript/state-review/previous-size-heldout-block.csv; docs/FECHAMENTO-PREFORMAL-2026-10-17.md."
    ),
    9: (
        "N é repetição dentro do job; J são jobs separados no mesmo nó e protocolo. Na base revisada, seis nós têm "
        "J=3/N=30 e Beagle/Blaise têm J=1/N=10. A tabela de calibração (slide anterior) mostra nove nós com J=1/N=30: "
        "30 repetições não criam replicação entre jobs. Nenhum nó J=3 alcançou a meta de 5% em todas as 160 condições. "
        "Não converter esses nove jobs em nova linha de precisão."
    ),
    10: (
        "A execução nativa e a análise são etapas separadas. Planos, hashes, versões, comandos, logs, dados e falhas "
        "são preservados por bateria. A reprodução Guix/R conferiu 17 tabelas e 1.656 hashes; Python/NumPy conferiu "
        "3.200 médias e 8.640 previsões retendo jobs. Isso verifica a reconstrução numérica examinada, não os "
        "pressupostos do desenho nem a repetição física. O RMarkdown da entrega ainda requer a conferência do render "
        "final no ambiente configurado."
    ),
    11: (
        "Relatar a dificuldade, a correção e o limite. A primeira tentativa da calibração parou antes do benchmark "
        "porque clock_resolution.cpp não chegou ao scratch. O estágio foi corrigido e o script Slurm gerado foi "
        "exercitado em teste isolado; tentativa e logs originais foram preservados. Isso não prova que todos os caminhos "
        "do PCAD funcionaram. Para GPUs múltiplas, a identificação passou a usar BusID. Fonte: "
        "docs/CALIBRACAO-OPERACAO-2026-10-24.md e docs/REVISAO-CIENTIFICA-2026-10-24.md."
    ),
}


def xml_bytes(root: ET.Element) -> bytes:
    # ECMA-376 requires [Content_Types].xml to use the content-types namespace
    # as the default namespace; packaging readers reject an ns0:Types root.
    if root.tag == f"{{{CT}}}Types":
        ET.register_namespace("", CT)
    else:
        ET.register_namespace("", PKG)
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


def replace_note_content(root: ET.Element, new: str) -> None:
    for sp in root.findall(f".//{{{P}}}sp"):
        old = shape_text(sp)
        runs = sp.findall(f".//{{{A}}}t")
        if old.strip() and len(old) > 40 and runs:
            runs[0].text = new
            for run in runs[1:]:
                run.text = ""
            return
    raise ValueError("Corpo da nota do apresentador não encontrado")


def add_text_shape(tree: ET.Element, shape_id: int, name: str, text: str,
                   x: int, y: int, cx: int, cy: int, *,
                   fill: str = "FFFFFF", color: str = "222222", size: int = 1200,
                   bold: bool = False, align: str = "ctr", border: str = "D5D5D5") -> None:
    sp = ET.SubElement(tree, f"{{{P}}}sp")
    nv = ET.SubElement(sp, f"{{{P}}}nvSpPr")
    ET.SubElement(nv, f"{{{P}}}cNvPr", {"id": str(shape_id), "name": name})
    ET.SubElement(nv, f"{{{P}}}cNvSpPr")
    ET.SubElement(nv, f"{{{P}}}nvPr")
    props = ET.SubElement(sp, f"{{{P}}}spPr")
    xfrm = ET.SubElement(props, f"{{{A}}}xfrm")
    ET.SubElement(xfrm, f"{{{A}}}off", {"x": str(x), "y": str(y)})
    ET.SubElement(xfrm, f"{{{A}}}ext", {"cx": str(cx), "cy": str(cy)})
    geom = ET.SubElement(props, f"{{{A}}}prstGeom", {"prst": "rect"})
    ET.SubElement(geom, f"{{{A}}}avLst")
    solid = ET.SubElement(props, f"{{{A}}}solidFill")
    ET.SubElement(solid, f"{{{A}}}srgbClr", {"val": fill})
    line = ET.SubElement(props, f"{{{A}}}ln", {"w": "9525"})
    line_fill = ET.SubElement(line, f"{{{A}}}solidFill")
    ET.SubElement(line_fill, f"{{{A}}}srgbClr", {"val": border})
    body = ET.SubElement(sp, f"{{{P}}}txBody")
    ET.SubElement(body, f"{{{A}}}bodyPr", {
        "wrap": "square", "anchor": "ctr", "lIns": "65000", "rIns": "65000",
        "tIns": "30000", "bIns": "30000",
    })
    ET.SubElement(body, f"{{{A}}}lstStyle")
    para = ET.SubElement(body, f"{{{A}}}p")
    ET.SubElement(para, f"{{{A}}}pPr", {"algn": align})
    run = ET.SubElement(para, f"{{{A}}}r")
    run_props = ET.SubElement(run, f"{{{A}}}rPr", {
        "lang": "pt-BR", "sz": str(size), "b": "1" if bold else "0",
    })
    fill_node = ET.SubElement(run_props, f"{{{A}}}solidFill")
    ET.SubElement(fill_node, f"{{{A}}}srgbClr", {"val": color})
    ET.SubElement(run_props, f"{{{A}}}latin", {"typeface": "Arial"})
    ET.SubElement(run, f"{{{A}}}t").text = text
    ET.SubElement(para, f"{{{A}}}endParaRPr", {"lang": "pt-BR", "sz": str(size)})


def add_poti2_diagnostic(parts: dict[str, bytes], summary_path: Path) -> None:
    with summary_path.open(encoding="utf-8", newline="") as stream:
        records = list(csv.DictReader(stream))
    values = {
        model: [float(row["median_absolute_relative_error"]) * 100
                for row in records if row["node"] == "poti2" and row["model"] == model]
        for model in ("previous_size", "constant")
    }
    if any(len(series) != 3 for series in values.values()):
        raise ValueError("Esperados três blocos retidos para cada modelo em Poti2")
    slide = ET.fromstring(parts["ppt/slides/slide8.xml"])
    tree = slide.find(f".//{{{P}}}spTree")
    for shape in list(tree.findall(f"{{{P}}}sp")):
        text = shape_text(shape)
        if text in {
            "Histogramas dependem das classes; examinar sequência e ECDF.",
            "24 baterias compararam afinidade e observador periódico.",
            "Associação com a condição anterior não demonstra causa.",
        }:
            tree.remove(shape)
    # Subtitle and row labels.
    add_text_shape(tree, 100, "Condição Poti2",
                   "Poti2 · pageable · D2H · 64 KiB · K = 1",
                   760000, 1450000, 10640000, 330000, fill="F7F7F7", color="333333",
                   size=1450, bold=True, border="F7F7F7")
    add_text_shape(tree, 101, "Modelo anterior",
                   "Com volume anterior", 800000, 2110000, 2250000, 420000,
                   fill="F7F7F7", color="A20D0D", size=1500, bold=True,
                   align="l", border="F7F7F7")
    add_text_shape(tree, 102, "Modelo constante",
                   "Constante", 800000, 3200000, 2250000, 420000,
                   fill="F7F7F7", color="555555", size=1500, bold=True,
                   align="l", border="F7F7F7")

    plot_x, plot_width, plot_max = 3_000_000, 6_650_000, 18.0
    colors = {"previous_size": "C60000", "constant": "777777"}
    for row, model in enumerate(("previous_size", "constant")):
        lo, hi = min(values[model]), max(values[model])
        y = 2200000 + row * 1090000
        bar_x = plot_x + round(lo / plot_max * plot_width)
        bar_w = max(90000, round((hi - lo) / plot_max * plot_width))
        add_text_shape(tree, 103 + row, f"Faixa {model}", "", bar_x, y, bar_w, 230000,
                       fill=colors[model], color=colors[model], size=100, border=colors[model])
        label = f"{lo:.2f}–{hi:.2f}%".replace(".", ",")
        add_text_shape(tree, 105 + row, f"Erro {model}", label,
                       9_780_000, y - 85000, 1_550_000, 400000, fill="F7F7F7",
                       color=colors[model], size=1550, bold=True, align="l", border="F7F7F7")

    axis_y = 4320000
    add_text_shape(tree, 107, "Eixo de erro", "", plot_x, axis_y, plot_width, 25000,
                   fill="888888", color="888888", size=100, border="888888")
    for tick in (0, 5, 10, 15, 18):
        tx = plot_x + round(tick / plot_max * plot_width)
        add_text_shape(tree, 108 + tick, f"Tick {tick}", "", tx - 14000, axis_y - 65000,
                       28000, 135000, fill="888888", color="888888", size=100, border="888888")
        add_text_shape(tree, 130 + tick, f"Rótulo {tick}", f"{tick}%",
                       tx - 210000, axis_y + 90000, 420000, 260000, fill="F7F7F7",
                       color="555555", size=1050, border="F7F7F7")
    add_text_shape(tree, 160, "Validação",
                   "Erro relativo absoluto mediano · 3 blocos retidos integralmente · 240 observações/bloco",
                   760000, 4850000, 10640000, 360000, fill="F7F7F7", color="333333",
                   size=1200, border="F7F7F7")
    add_text_shape(tree, 161, "Limite da interpretação",
                   "Caso selecionado após os pilotos; Lunaris não repetiu a melhora. Associação não identifica causa.",
                   760000, 5270000, 10640000, 400000, fill="F7F7F7", color="7A0B0B",
                   size=1200, bold=True, border="F7F7F7")
    replace_shape_text(slide, {
        "Previsão melhora em Poti2; causa permanece aberta":
            "Previsão melhora em Poti2; causa permanece aberta",
    })
    parts["ppt/slides/slide8.xml"] = xml_bytes(slide)


def add_slide_14(parts: dict[str, bytes], calibration_data_path: Path) -> None:
    calibration = json.loads(calibration_data_path.read_text(encoding="utf-8"))
    if calibration.get("condition") != {"bytes": 268435456, "bytes_label": "256 MiB", "k": 1, "repetitions": 30}:
        raise ValueError("Condição de calibração inesperada")
    rows = calibration.get("rows", [])
    if len(rows) != 9 or any(
        row.get("j_jobs") != 1 or row.get("n_repetitions") != 30
        or not row.get("pinned_higher_h2d") or not row.get("pinned_higher_d2h")
        or row.get("h2d_integrity_status") != "PASS_JOB_LEVEL_POSTCHECK"
        or row.get("h2d_csv_integrity_status") != "NOT_DIRECTLY_CHECKED"
        or row.get("d2h_integrity_status") != "PASS"
        for row in rows
    ):
        raise ValueError("Esperados nove jobs de calibração com J=1/N=30")

    slide = ET.fromstring(parts["ppt/slides/slide12.xml"])
    replace_shape_text(slide, {
        "ETAPA 2": "CALIBRAÇÃO EXPLORATÓRIA",
        "Progresso, precisão e próximos passos": "Calibração exploratória: nove nós, J=1",
    })
    tree = slide.find(f".//{{{P}}}spTree")
    for shape in list(tree.findall(f"{{{P}}}sp")):
        if shape_text(shape) in {
            "Base revisada: 20 jobs/89.600 medições; calibração: 9/11 nós, J=1, 43.200 medições.",
            "Nenhum nó J=3 atinge semi-amplitude relativa ≤5% em todas as 160 condições.",
            "Resolver timeout/revisão, avaliar 2 nós pendentes, renderizar o caderno e revisar.",
        }:
            tree.remove(shape)

    # Add concise context above an editable five-column table.
    add_text_shape(tree, 100, "Condição e métrica",
                   "B = 256 MiB · K = 1 · ΣB/ΣT em GB/s decimais · 43.200 medições",
                   760000, 1330000, 10640000, 330000, fill="F7F7F7", color="333333",
                   size=1450, bold=True, border="F7F7F7")
    x0, y0 = 760000, 1800000
    widths = [1550000, 2250000, 2250000, 2250000, 2250000]
    row_h = 260000
    headers = ["Nó", "H2D pageable", "H2D pinned", "D2H pageable", "D2H pinned"]
    x = x0
    for col, (header, width) in enumerate(zip(headers, widths)):
        add_text_shape(tree, 101 + col, f"Cabeçalho {header}", header, x, y0, width, row_h,
                       fill="A20D0D", color="FFFFFF", size=1080, bold=True, border="FFFFFF")
        x += width
    for row_no, row in enumerate(rows):
        values = [
            row["node"],
            f'{row["pageable_h2d_gbs"]:.2f}', f'{row["pinned_h2d_gbs"]:.2f}',
            f'{row["pageable_d2h_gbs"]:.2f}', f'{row["pinned_d2h_gbs"]:.2f}',
        ]
        x = x0
        y = y0 + (row_no + 1) * row_h
        for col, (value, width) in enumerate(zip(values, widths)):
            fill = "F1F1F1" if row_no % 2 == 0 else "FAFAFA"
            add_text_shape(tree, 110 + row_no * 5 + col, f"Linha {row_no + 1} coluna {col + 1}",
                           value, x, y, width, row_h, fill=fill,
                           color="222222", size=1080, bold=(col == 0), border="D5D5D5")
            x += width

    add_text_shape(tree, 160, "Warm-ups e recorte",
                   "Cinco warm-ups/condição descartados; pinned > pageable nos nove; 720 contrastes variam com B e D.",
                   760000, 4460000, 10640000, 340000, fill="F7F7F7", color="333333",
                   size=1130, border="F7F7F7")
    add_text_shape(tree, 161, "Limites da calibração",
                   "H2D pós-check: 9/9 jobs PASS; CSV NOT_DIRECTLY_CHECKED por linha. J=1; piloto exploratório, fora da base.",
                   760000, 4910000, 10640000, 420000, fill="F7F7F7", color="7A0B0B",
                   size=1130, bold=True, border="F7F7F7")
    parts["ppt/slides/slide14.xml"] = xml_bytes(slide)

    slide_rels = ET.fromstring(parts["ppt/slides/_rels/slide12.xml.rels"])
    update_relationship_target(slide_rels, "/notesSlide", "/ppt/notesSlides/notesSlide12.xml", "/ppt/notesSlides/notesSlide14.xml")
    parts["ppt/slides/_rels/slide14.xml.rels"] = xml_bytes(slide_rels)
    notes = ET.fromstring(parts["ppt/notesSlides/notesSlide12.xml"])
    replace_note_text(notes, PROGRESS_NOTE, CALIBRATION_NOTE)
    parts["ppt/notesSlides/notesSlide14.xml"] = xml_bytes(notes)
    notes_rels = ET.fromstring(parts["ppt/notesSlides/_rels/notesSlide12.xml.rels"])
    update_relationship_target(notes_rels, "/slide", "/ppt/slides/slide12.xml", "/ppt/slides/slide14.xml")
    parts["ppt/notesSlides/_rels/notesSlide14.xml.rels"] = xml_bytes(notes_rels)

    presentation = ET.fromstring(parts["ppt/presentation.xml"])
    slide_ids = presentation.find(f"{{{P}}}sldIdLst")
    if slide_ids is None:
        raise ValueError("Lista de slides ausente")
    next_id = max(int(item.get("id", "0")) for item in slide_ids) + 1
    new_id = ET.Element(f"{{{P}}}sldId", {"id": str(next_id), f"{{{R}}}id": "RStage2Calibration14"})
    slide_ids.insert(7, new_id)
    parts["ppt/presentation.xml"] = xml_bytes(presentation)
    pres_rels = ET.fromstring(parts["ppt/_rels/presentation.xml.rels"])
    ET.SubElement(pres_rels, f"{{{PKG}}}Relationship", {
        "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide",
        "Target": "/ppt/slides/slide14.xml", "Id": "RStage2Calibration14",
    })
    parts["ppt/_rels/presentation.xml.rels"] = xml_bytes(pres_rels)
    content_types = ET.fromstring(parts["[Content_Types].xml"])
    for part_name, content_type in (
        ("/ppt/slides/slide14.xml", "application/vnd.openxmlformats-officedocument.presentationml.slide+xml"),
        ("/ppt/notesSlides/notesSlide14.xml", "application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"),
    ):
        ET.SubElement(content_types, f"{{{CT}}}Override", {"PartName": part_name, "ContentType": content_type})
    parts["[Content_Types].xml"] = xml_bytes(content_types)
    app = ET.fromstring(parts["docProps/app.xml"])
    for key in ("Slides", "Notes"):
        node = app.find(f"{{{EP}}}{key}")
        if node is not None:
            node.text = "14"
    parts["docProps/app.xml"] = xml_bytes(app)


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
    add_poti2_diagnostic(
        parts, Path(__file__).resolve().parents[1] / "manuscript/state-review/previous-size-heldout-block.csv"
    )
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
    for slide_no, note in SPEAKER_NOTES.items():
        note_part = f"ppt/notesSlides/notesSlide{slide_no}.xml"
        presenter_note = ET.fromstring(parts[note_part])
        replace_note_content(presenter_note, note)
        parts[note_part] = xml_bytes(presenter_note)
    add_slide_13(parts)
    calibration_data = Path(__file__).resolve().parents[1] / "manuscript/evidence/calibration-20261025/analysis/calibration-block1-presentation-20261025.json"
    add_slide_14(parts, calibration_data)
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
