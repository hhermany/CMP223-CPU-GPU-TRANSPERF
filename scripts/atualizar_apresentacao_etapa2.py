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
            "Etapa 1: 11 configurações, 9 modelos; mesmo B/M/D/K em 1 host por modelo.",
        "CUDA e HIP; coleta nativa em x86_64 e ARM.":
            "Calibração: 10 hosts, 8 modelos, J=1/N=30; Lunaris/Sirius repetem RX 7900 XT.",
        "CPU, GPU, Bus ID, link e software registrados por execução.":
            "Guix/R reexecutou uma campanha Tupi4; isso não repete a coleta física nem o estudo inteiro.",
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
            "Calibração v2: dez hosts J=1/N=30; mais N não substitui replicação entre jobs.",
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
        "Progresso e próximos passos": "Resultados parciais e limites da Etapa 2",
        "Pipeline verificado; precisão e controles ainda em avaliação.":
            "Calibração: 10 hosts; J=1 job/host; N=30 repetições por condição (4.800 medidas/job).",
        "Concluir pilotos replicados, precisão e cobertura; integrar novos resultados.":
            "Nenhum nó J=3 atinge semi-amplitude relativa ≤5% em todas as 160 condições.",
        "Apoio de IA documentado; revisão e interpretação pelo autor antes da entrega.":
            "N=30 são repetições por condição, não 30 jobs. Plano 10×11 supersedido; campanha formal não aprovada.",
    },
}

AI_TEXT = {
    "ETAPA 2": "TRANSPARÊNCIA",
    "Resultados parciais e limites da Etapa 2": "Uso de IA e responsabilidade",
    "Calibração: 10 hosts; J=1 job/host; N=30 repetições por condição (4.800 medidas/job).":
        "Agentes: ChatGPT/Codex (OpenAI) nesta revisão; Claude Code/Cowork e Perplexity em etapas anteriores, como declarado no histórico.",
    "Nenhum nó J=3 atinge semi-amplitude relativa ≤5% em todas as 160 condições.":
        "Dados: repositório, PCAD, Moodle, Projeto.pdf e Etapa 1. Método: cruzar código, hashes, logs e rubrica; qualificar o que não tem suporte.",
    "N=30 são repetições por condição, não 30 jobs. Plano 10×11 supersedido; campanha formal não aprovada.":
        "Auxílio em texto, scripts, tabelas, análises e slides. Nenhuma medição gerada por IA; cálculos conferidos com Python/NumPy e Guix/R. Grupo deve defender método e limites na apresentação.",
}

AI_BODY_TEXT = {
    AI_TEXT[key]
    for key in (
        "Calibração: 10 hosts; J=1 job/host; N=30 repetições por condição (4.800 medidas/job).",
        "Nenhum nó J=3 atinge semi-amplitude relativa ≤5% em todas as 160 condições.",
        "N=30 são repetições por condição, não 30 jobs. Plano 10×11 supersedido; campanha formal não aprovada.",
    )
}

PROGRESS_NOTE = (
    "Síntese da entrega parcial da Etapa 2: base revisada de 20 jobs/89.600 medidas; Etapa 1 lista 11 configurações host e nove modelos nomeados. "
    "Nenhum nó J=3 alcança a meta individual de 5% em todas as 160 condições. A calibração de N=30 segue separada; "
    "N=30 significa 30 repetições por condição dentro de cada job (4.800 tempos/job); J conta jobs separados. "
    "Os dez jobs da calibração têm J=1 por host, foram auditados tecnicamente e descritivamente, e cobrem oito modelos distintos. "
    "A Etapa 1 e o inventário identificam Lunaris/Sirius como RX 7900 XT, embora o manifesto de Sirius use o nome genérico AMD Radeon Graphics. "
    "O K20m/Draco3 não entrou nesse bloco N=30, mas existe bateria técnica N=10 em shared. "
    "O plano antigo de dez jobs em onze hosts (110 jobs) está supersedido; não é requisito da entrega parcial. "
    "Em 26/10 a K20m concluiu a coleta 833207 e a análise 833208 em shared; 4.800 tempos N=30 foram validados. "
    "O conjunto de calibração de 24–26/10 tem execução técnica nas onze configurações e nove modelos, preservando a data de cada job. "
    "A campanha formal e a suficiência de N/J seguem pendentes para o trabalho futuro; a revisão e os limites estão documentados."
)

CALIBRATION_NOTE = (
    "Resultado exploratório da calibração v2, separado da base principal. N=30 significa 30 repetições por condição dentro de cada job; 160 condições geram 4.800 tempos/job. J=1 significa um job por host, portanto não são 30 jobs independentes nem prova de suficiência. Dez jobs em dez configurações host geraram 48.000 tempos; cinco aquecimentos por condição foram descartados. Há modelos repetidos; Sirius é RX 7900 XT como Lunaris segundo a Etapa 1 e o inventário, embora a execução reporte AMD Radeon Graphics; o K20m não está nesse bloco. "
    "A figura resume a razão entre a banda ΣB/ΣT com memória pinned e pageable em cada volume e direção. Em H2D, a mediana é menor que 1 até 64 KiB e maior que 1 a partir de 256 KiB; em D2H, é maior que 1 em todas as faixas. Cada ponto resume 40 contrastes no nível de host (dez configurações × quatro valores de K), que compartilham jobs. "
    "J=1 não estima variabilidade entre jobs; a figura sugere que a associação depende de B e D, mas não confirma um efeito geral ou causal. Na condição B=256 MiB/K=1, pinned apresentou ΣB/ΣT maior nos dez nós em ambas as direções. Os dez pacotes passaram verificações "
    "técnicas de integridade/proveniência. A revisão científica descritiva por IA está feita; o grupo deve explicar e defender método e limites. Os dez comandos terminaram com código 0, "
    "benchmark_status=PASS e sem verification=FAIL; o fonte fixado aborta se o memcmp pós-H2D falha. Assim, os "
    "pós-checks H2D passam no nível de cada job (10/10), enquanto o campo CSV por linha continua NOT_DIRECTLY_CHECKED, "
    "pois é gravado antes da checagem. Seed do plano, manifesto e log coincide; cada uma das 30 repetições cobre "
    "as 160 posições uma vez. Após normalizar pela mediana da condição, Q4/Q1 de ordem varia de −0,031% a +0,020%; "
    "as razões últimas/primeiras dez variam de 0,881 a 1,170 entre condições. Não interpretar como prova de ausência "
    "de deriva ou independência. D2H mantém PASS por linha. Poti2 registra HEAD e545484 com árvore suja e 141 caminhos não rastreados; Tupi4 registra HEAD 2f3ca52 com árvore suja e 145 caminhos não rastreados. Os fontes e hashes do benchmark foram preservados; o commit isolado não identifica "
    "a fonte executada. Evidência: manuscript/evidence/calibration-20261025/analysis/ e "
    "manuscript/evidence/calibration-20261025/remote-runs/tupi4-job833110-20261025T171018Z/."
)

SPEAKER_NOTES = {
    5: (
        "A Etapa 1 lista 11 configurações host/GPU e nove modelos distintos; o PDF, o slide 4 do PPTX e o inventário identificam Lunaris e Sirius como RX 7900 XT. O escopo preserva as 11 configurações da Etapa 1, incluindo Draco e Sirius. "
        "A base revisada tem 20 jobs em oito nós. Seis nós têm J=3/N=30; Beagle e Blaise têm J=1/N=10. "
        "A calibração separada chegou a dez configurações, com modelos repetidos, e J=1/N=30. "
        "Rastreabilidade preserva plano, fontes/diffs, dados, logs e hashes, inclusive quando uma árvore estava suja. "
        "Isso identifica de onde veio a análise, mas não torna o commit sozinho uma descrição suficiente da fonte. "
        "Diferenças entre nós comparam sistemas completos; não atribuir o contraste a CPU, GPU ou PCIe isoladamente."
    ),
    6: (
        "H2D é a direção principal; D2H é complementar. B=256 MiB e K=1 nos seis nós da base que têm J=3/N=30. "
        "Cada barra é a média com peso igual dos três valores ΣB/ΣT por job; não é média de B/T nem uma estimativa "
        "de precisão. Pinned supera pageable nesta condição nos seis nós, mas o gráfico não representa as 160 condições. "
        "Fonte: presentation/etapa2/dados-graficos.json e manuscript/scientific-review-20261024/entre-jobs/."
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
        "manuscript/state-review/previous-size-heldout-block.csv; docs/historico/FECHAMENTO-PREFORMAL-2026-10-17.md."
    ),
    9: (
        "N é repetição dentro do job; J são jobs separados no mesmo nó e protocolo. Na base revisada, seis nós têm "
        "J=3/N=30 e Beagle/Blaise têm J=1/N=10. O gráfico de calibração (slide anterior) resume dez hosts com J=1/N=30 e modelos repetidos: "
        "30 repetições não criam replicação entre jobs. Nenhum nó J=3 alcançou a meta de 5% em todas as 160 condições. "
        "Não converter esses dez jobs em nova linha de precisão."
    ),
    10: (
        "A execução nativa e a análise são etapas separadas. Planos, hashes, versões, comandos, logs, dados e falhas "
        "são preservados por bateria. A reprodução Guix/R conferiu 17 tabelas e 1.656 hashes; Python/NumPy conferiu "
        "3.200 médias e 8.640 previsões retendo jobs. Isso verifica a reconstrução numérica examinada, não os "
        "pressupostos do desenho nem a repetição física. O RMarkdown foi renderizado em Slurm/Guix, com hash da fonte "
        "conferido e saída HTML/figuras preservadas; a leitura cruzada com o manuscrito está registrada no recibo."
    ),
    11: (
        "A primeira tentativa falhou antes da medição porque clock_resolution.cpp não chegou ao scratch; a correção v2 "
        "foi testada e a falha preservada. Na análise exploratória de Poti2, o modelo com tamanho anterior teve erro "
        "mediano de 2,29–4,04% em três blocos retidos, ante 14,37–15,64% da referência constante. O caso foi escolhido "
        "após os pilotos e não se repetiu em Lunaris: não demonstra causa nem generaliza. O job 833139 reexecutou uma "
        "análise RMarkdown, não a coleta física nem o pipeline inteiro. Snapshots pré/pós não provam estabilidade."
    ),
}


def replace_text_and_font(root: ET.Element, replacements: dict[str, str], size: int) -> None:
    replace_shape_text(root, replacements)
    for sp in root.findall(f".//{{{P}}}sp"):
        if shape_text(sp) not in replacements.values():
            continue
        for run_props in sp.iter():
            if run_props.tag in {f"{{{A}}}rPr", f"{{{A}}}defRPr", f"{{{A}}}endParaRPr"}:
                run_props.set("sz", str(size))


def render_combined_chart_png(categories: list[str], data: dict[str, dict[str, list[float]]]) -> bytes:
    """Renderiza H2D e D2H lado a lado, com a mesma escala para leitura comparável."""
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.0), dpi=220, sharey=True)
    fig.patch.set_facecolor("#f7f7f7")
    x = list(range(len(categories)))
    width = 0.34
    for ax, direction in zip(axes, ("H2D", "D2H")):
        series = data[direction]
        pageable = series.get("pageable", series.get("Pageable"))
        pinned = series.get("pinned", series.get("Pinned"))
        if pageable is None or pinned is None:
            raise ValueError(f"Séries pageable/pinned ausentes em {direction}")
        ax.set_facecolor("#f7f7f7")
        bars_a = ax.bar([v - width / 2 for v in x], pageable, width,
                        label="Pageable", color="#777777", zorder=3)
        bars_b = ax.bar([v + width / 2 for v in x], pinned, width,
                        label="Pinned", color="#c60000", zorder=3)
        ax.set_title(direction, fontsize=11, fontweight="bold", color="#333333", pad=5)
        ax.set_xticks(x, categories)
        ax.set_ylim(0, 34)
        ax.set_yticks(range(0, 35, 5))
        ax.tick_params(axis="both", labelsize=8, length=0, colors="#444444")
        ax.grid(axis="y", color="#d7d7d7", linewidth=0.65, zorder=0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#999999")
        ax.spines["bottom"].set_color("#999999")
        ax.bar_label(bars_a, fmt="%.1f", padding=2, fontsize=6.5, color="#555555")
        ax.bar_label(bars_b, fmt="%.1f", padding=2, fontsize=6.5, color="#8d0000")
        ax.legend(frameon=False, ncols=2, loc="upper left", fontsize=7.5)
    axes[0].set_ylabel("Banda observada pelo host (GB/s)", fontsize=8)
    fig.subplots_adjust(left=0.07, right=0.99, top=0.90, bottom=0.14, wspace=0.09)
    output = io.BytesIO()
    fig.savefig(output, format="png", dpi=220, facecolor=fig.get_facecolor())
    plt.close(fig)
    return output.getvalue()


def compact_to_nine_slides(parts: dict[str, bytes], data: dict) -> None:
    """Combina conteúdos relacionados e reduz a exposição para nove slides."""
    plans = {
        1: {
            "Transferência RAM → GPURAM": "Transferência RAM → GPU",
            "Pilotos · resultados preliminares · dificuldades · reprodutibilidade":
                "Resultados · limites · reexecução analítica parcial",
        },
        3: {
            "Desenho experimental": "Desenho experimental e medição",
            "B: 10 volumes, de 1 KiB a 256 MiB · M: pageable ou pinned":
                "B: 10 volumes (1 KiB–256 MiB) · M: pageable ou pinned",
            "D: H2D ou D2H · K: 1, 4, 16 ou 64 chamadas":
                "D: H2D ou D2H · K: 1, 4, 16 ou 64 chamadas",
            "160 condições; ordem conjunta randomizada e seed registrada":
                "160 condições; ordem aleatória/seed registrada; 5 aquecimentos excluídos (B inteiro, K=1, duas direções).",
        },
        5: {
            "Ambientes observados no PCAD": "Ambiente, proveniência e reexecução",
            "Etapa 1: 11 configurações, 9 modelos; mesmo B/M/D/K em 1 host por modelo.":
                "Etapa 1: 11 configurações no escopo, 9 modelos de GPU. Draco e Sirius permanecem incluídos.",
            "Calibração: 10 hosts, 8 modelos, J=1/N=30; Lunaris/Sirius repetem RX 7900 XT.":
                "Base: 20 jobs/89.600 medidas; seis hosts J=3/N=30, Beagle e Blaise J=1/N=10.",
            "Guix/R reexecutou uma campanha Tupi4; isso não repete a coleta física nem o estudo inteiro.":
                "Job Slurm 833139 reexecutou em Guix/R a análise de uma campanha Tupi4; não reexecuta a coleta física nem o estudo completo.",
        },
        6: {
            "RESULTADOS · H2D": "RESULTADOS · H2D + D2H",
            "H2D · banda efetiva observada pelo host": "Banda efetiva por direção e memória host",
            "B = 256 MiB · K = 1 · GB/s decimais · média com peso igual entre jobs":
                "B = 256 MiB · K = 1 · seis nós da base principal com J=3/N=30",
            "J = 3 · N = 30 por job · seleção descritiva, sem intervalos de confiança":
                "GB/s decimais · média igual de ΣB/ΣT por job · sem intervalos de confiança",
        },
        11: {
            "Dificuldades e limites atuais": "Dificuldades, diagnóstico e limites",
            "Sincronização final incluída na janela; protocolo antigo permanece separado.":
                "Falha operacional preservada: clock_resolution.cpp não chegou ao scratch; correção v2 testada antes da coleta.",
            "Falha inicial: clock_resolution.cpp não chegou ao scratch; correção v2 testada, tentativa preservada.":
                "Poti2 (pós-piloto): erro mediano 2,29–4,04% em 3 blocos retidos, contra 14,37–15,64% da referência constante; Lunaris não repetiu a melhora.",
            "Snapshots pré/pós não provam estabilidade; calibração não aprova campanha formal.":
                "Seleção pós-piloto não demonstra causa. O job 833139 reexecutou uma análise de uma campanha, não a coleta nem todo o estudo; snapshots pré/pós não provam estabilidade.",
        },
        12: {
            "Resultados parciais e limites da Etapa 2": "Resultados parciais e limites da Etapa 2",
            "Calibração: 10 hosts; J=1 job/host; N=30 repetições por condição (4.800 medidas/job).":
                "Calibração 24–26/10: 11 hosts/9 modelos. N=30 repetições por condição (4.800 medidas/job). K20m: 833207.",
            "Nenhum nó J=3 atinge semi-amplitude relativa ≤5% em todas as 160 condições.":
                "Precisão: nenhum nó J=3 atinge semi-amplitude relativa ≤5% em todas as 160 condições; J=1 não estima variação entre jobs.",
            "N=30 são repetições por condição, não 30 jobs. Plano 10×11 supersedido; campanha formal não aprovada.":
                "N=30 são repetições por condição, não 30 jobs. Plano 10×11 supersedido; campanha formal não aprovada.",
        },
        13: {
            "Agentes: ChatGPT/Codex (OpenAI) nesta revisão; Claude Code/Cowork e Perplexity em etapas anteriores, como declarado no histórico.":
                "Ferramentas: ChatGPT/Codex nesta revisão; Claude Code/Cowork e Perplexity em etapas anteriores. Fontes: Git, PCAD, Moodle, Projeto.pdf e Etapa 1.",
            "Dados: repositório, PCAD, Moodle, Projeto.pdf e Etapa 1. Método: cruzar código, hashes, logs e rubrica; qualificar o que não tem suporte.":
                "IA auxiliou análise, scripts, tabelas, documentação e slides; nenhuma medição foi gerada por IA. Cálculos foram comparados com Python/NumPy e Guix/R.",
            "Auxílio em texto, scripts, tabelas, análises e slides. Nenhuma medição gerada por IA; cálculos conferidos com Python/NumPy e Guix/R. Grupo deve defender método e limites na apresentação.":
                "O grupo responderá pelas escolhas e interpretações apresentadas. A revisão com IA não substitui a leitura dos dados nem a explicação dos limites.",
        },
    }
    for slide_no, replacements in plans.items():
        root = ET.fromstring(parts[f"ppt/slides/slide{slide_no}.xml"])
        size = 1600 if slide_no in {3, 11, 12, 13} else 1450
        replace_text_and_font(root, replacements, size)
        if slide_no == 12:
            for shape in root.findall(f".//{{{P}}}sp"):
                if shape_text(shape).startswith("Calibração 24–26/10:"):
                    extent = shape.find(f"{{{P}}}spPr/{{{A}}}xfrm/{{{A}}}ext")
                    if extent is not None:
                        extent.set("cy", str(max(int(extent.get("cy", "0")), 600000)))
        if slide_no == 3:
            add_text_shape(root.find(f".//{{{P}}}spTree"), 200, "Janela e estimando",
                (
                "Janela: alocação, inicialização e aquecimento fora; dentro, K cópias + sincronização final. "
                "T até conclusão no host; banda = B/(T ms × 10⁶), em GB/s decimais."
                ),
                723900, 5300000, 10572750, 900000,
                fill="F7F7F7", color="222222", size=1450, align="l", border="F7F7F7",
            )
        parts[f"ppt/slides/slide{slide_no}.xml"] = xml_bytes(root)

    # Put the two primary directions in one figure on the existing H2D slide.
    image = render_combined_chart_png(data["categories"], data["data"])
    slide = ET.fromstring(parts["ppt/slides/slide6.xml"])
    pic = next((node for node in slide.findall(f".//{{{P}}}pic")
                if (node.find(f".//{{{P}}}cNvPr") is not None
                    and node.find(f".//{{{P}}}cNvPr").get("name") == "Gráfico H2D renderizado")), None)
    if pic is None:
        raise ValueError("Figura da base principal ausente ao combinar H2D/D2H")
    blip = pic.find(f".//{{{A}}}blip")
    blip.set(f"{{{R}}}embed", "RStage2RenderedChartCombined")
    xfrm = pic.find(f".//{{{A}}}xfrm")
    off, ext = xfrm.find(f"{{{A}}}off"), xfrm.find(f"{{{A}}}ext")
    off.attrib.update({"x": "650000", "y": "1690000"})
    ext.attrib.update({"cx": "11000000", "cy": "3600000"})
    nv = pic.find(f".//{{{P}}}cNvPr")
    nv.set("name", "Gráficos H2D e D2H combinados")
    nv.set("descr", "Duas direções, B=256 MiB, K=1; seis nós com J=3/N=30; média descritiva sem intervalos de confiança.")
    parts["ppt/slides/slide6.xml"] = xml_bytes(slide)
    rels = ET.fromstring(parts["ppt/slides/_rels/slide6.xml.rels"])
    ET.SubElement(rels, f"{{{PKG}}}Relationship", {
        "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image",
        "Target": "/ppt/media/stage2-chart-combined.png", "Id": "RStage2RenderedChartCombined",
    })
    parts["ppt/slides/_rels/slide6.xml.rels"] = xml_bytes(rels)
    parts["ppt/media/stage2-chart-combined.png"] = image

    notes = {
        3: (
            "O desenho tem 160 combinações B×M×D×K. B é o volume total; K divide esse volume em chamadas, "
            "sem mudar a quantidade transferida. A ordem foi randomizada com seed registrada; antes de cada condição, "
            "cinco warm-ups transferem B inteiro nas duas direções e ficam fora da amostra. A janela inclui as cópias e a sincronização final: é o custo até a "
            "conclusão observada pelo host, não utilização isolada do link."
        ),
        5: (
            "A Aula 13 chama atenção para automatizar e registrar a coleta e depois tornar a análise reexecutável, "
            "ligando protocolo, fonte, dados, ambiente, código, tabelas e interpretação. Já há forte rastreabilidade, "
            "e a execução 833139 repetiu o RMarkdown de uma campanha Tupi4 em runtime Guix fixado, com HTML/figuras "
            "hashados. Isso valida uma etapa analítica concreta. Não refaz a coleta física, não repete o estudo "
            "independentemente e não executa todo o projeto de ponta a ponta."
        ),
        6: (
            "As duas direções compartilham a escala. Fixamos B=256 MiB/K=1 e mostramos os seis nós J=3/N=30 da "
            "base principal. Em cada nó, primeiro calculamos ΣB/ΣT por job; depois damos peso igual aos três jobs. "
            "Pinned fica acima de pageable na condição exibida, mas a figura é descritiva, sem IC, e não representa "
            "todas as 160 condições."
        ),
        14: CALIBRATION_NOTE,
        11: (
            "Relatar a falha operacional e sua correção sem esconder a tentativa. O resultado de Poti2 usa três "
            "blocos retidos integralmente; foi selecionado depois dos pilotos e não se repetiu em Lunaris. Portanto, "
            "a diferença de erro não identifica causa e não deve virar uma conclusão geral. Quanto à reprodutibilidade, "
            "uma renderização RMarkdown não equivale a reproduzir fisicamente a coleta. Snapshots antes/depois não "
            "medem estabilidade contínua."
        ),
        12: (
            "Esta é a entrega parcial da Etapa 2: apresentar avanço, resultados e limites, sem fingir que a campanha final está concluída. "
            "N=30 são 30 repetições de cada condição dentro de um job; com 160 condições, são 4.800 tempos por job. "
            "J conta jobs separados: na calibração houve J=1 por host, então não se estima variação entre jobs. "
            "A nova coleta K20m 833207 e a análise 833208 concluíram em 26/10; 4.800 tempos e as 160 condições foram validados. "
            "A cobertura técnica N=30 agora alcança onze configurações e nove modelos. A figura do slide 6 continua descrevendo somente "
            "os dez hosts de 24–25/10; a nova K20m está no manuscrito e na evidência separada de 26/10, sem inferir um bloco temporal comum. "
            "A K20m também tem o piloto 832013 de 17/10, N=10; são duas alocações identificadas, sem juntar quarenta linhas como réplicas independentes. "
            "A proposta antiga de 10 jobs por 11 hosts (110 jobs) não foi prometida na Etapa 1, repetia modelos e está supersedida; "
            "não é exigência para esta entrega. A campanha formal e a suficiência de N/J são questões para o trabalho final."
        ),
        13: (
            "Declarar as ferramentas e a contribuição. A assistência incluiu auditoria de métodos, resultados, "
            "scripts, tabelas, documentação e slides. Nenhum dado físico foi gerado por IA. Os integrantes devem "
            "conseguir explicar as escolhas, os resultados e as incertezas; a transparência não substitui a defesa "
            "do método na apresentação."
        ),
    }
    for slide_no, note in notes.items():
        note_part = f"ppt/notesSlides/notesSlide{slide_no}.xml"
        presenter_note = ET.fromstring(parts[note_part])
        replace_note_content(presenter_note, note)
        parts[note_part] = xml_bytes(presenter_note)

    # The nine-slide sequence keeps scope, design, environment, main results,
    # calibration, limits, next steps, and the required AI disclosure.
    desired = [
        "/ppt/slides/slide1.xml", "/ppt/slides/slide2.xml", "/ppt/slides/slide3.xml",
        "/ppt/slides/slide5.xml", "/ppt/slides/slide6.xml", "/ppt/slides/slide14.xml",
        "/ppt/slides/slide11.xml", "/ppt/slides/slide12.xml", "/ppt/slides/slide13.xml",
    ]
    presentation = ET.fromstring(parts["ppt/presentation.xml"])
    slide_ids = presentation.find(f"{{{P}}}sldIdLst")
    rels = ET.fromstring(parts["ppt/_rels/presentation.xml.rels"])
    target_to_id = {item.get("Target"): item.get("Id") for item in rels.findall(f"{{{PKG}}}Relationship")
                    if item.get("Type", "").endswith("/slide")}
    id_to_slide = {item.get(f"{{{R}}}id"): item for item in list(slide_ids)}
    new_slide_ids = []
    for target in desired:
        rid = target_to_id.get(target)
        if rid not in id_to_slide:
            raise ValueError(f"Slide requerido não encontrado: {target}")
        new_slide_ids.append(id_to_slide[rid])
    for item in list(slide_ids):
        slide_ids.remove(item)
    for item in new_slide_ids:
        slide_ids.append(item)
    retained_rids = {item.get(f"{{{R}}}id") for item in new_slide_ids}
    for rel in list(rels.findall(f"{{{PKG}}}Relationship")):
        if rel.get("Type", "").endswith("/slide") and rel.get("Id") not in retained_rids:
            rels.remove(rel)
    parts["ppt/presentation.xml"] = xml_bytes(presentation)
    parts["ppt/_rels/presentation.xml.rels"] = xml_bytes(rels)
    app = ET.fromstring(parts["docProps/app.xml"])
    for key in ("Slides", "Notes"):
        node = app.find(f"{{{EP}}}{key}")
        if node is not None:
            node.text = "9"
    parts["docProps/app.xml"] = xml_bytes(app)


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
    if len(rows) != 10 or len({row.get("node") for row in rows}) != 10 or any(
        row.get("j_jobs") != 1 or row.get("n_repetitions") != 30
        or not row.get("pinned_higher_h2d") or not row.get("pinned_higher_d2h")
        or row.get("h2d_integrity_status") != "PASS_JOB_LEVEL_POSTCHECK"
        or row.get("h2d_csv_integrity_status") != "NOT_DIRECTLY_CHECKED"
        or row.get("d2h_integrity_status") != "PASS"
        for row in rows
    ):
        raise ValueError("Esperados dez jobs de calibração com J=1/N=30")

    slide = ET.fromstring(parts["ppt/slides/slide12.xml"])
    replace_shape_text(slide, {
        "ETAPA 2": "CALIBRAÇÃO EXPLORATÓRIA",
        "Resultados parciais e limites da Etapa 2": "Calibração exploratória: dez hosts, J=1",
    })
    tree = slide.find(f".//{{{P}}}spTree")
    for shape in list(tree.findall(f"{{{P}}}sp")):
        if shape_text(shape) in {
            "Calibração: 10 hosts; J=1 job/host; N=30 repetições por condição (4.800 medidas/job).",
            "Nenhum nó J=3 atinge semi-amplitude relativa ≤5% em todas as 160 condições.",
            "N=30 são repetições por condição, não 30 jobs. Plano 10×11 supersedido; campanha formal não aprovada.",
        }:
            tree.remove(shape)

    replace_shape_text(slide, {
        "Calibração exploratória: dez hosts, J=1":
            "Memória pinned × pageable: a razão varia com B e direção",
    })
    add_text_shape(tree, 100, "Definição da razão",
                   "Mediana de [ΣB/ΣT pinned] ÷ [ΣB/ΣT pageable] · 40 contrastes por ponto (10 hosts × 4 K)",
                   760000, 1120000, 10640000, 350000, fill="F7F7F7", color="333333",
                   size=1250, bold=True, border="F7F7F7")
    image_path = Path(__file__).resolve().parents[1] / "manuscript/evidence/calibration-20261025/analysis/calibration-block1-memory-contrasts-20261025.json"
    image = render_calibration_interaction_chart_png(image_path)
    add_text_shape(tree, 160, "Leitura do resultado",
                   "H2D: mediana <1 até 64 KiB e >1 desde 256 KiB. D2H: >1 em todos os volumes.",
                   760000, 4660000, 10640000, 330000, fill="F7F7F7", color="333333",
                   size=1250, bold=True, border="F7F7F7")
    add_text_shape(tree, 161, "Limites da calibração",
                   "J=1 por host; 48.000 tempos. Modelos repetidos, inclusive Lunaris/Sirius (RX 7900 XT). Sem IC entre jobs; fora da base principal.",
                   760000, 5090000, 10640000, 420000, fill="F7F7F7", color="7A0B0B",
                   size=1120, bold=True, border="F7F7F7")
    parts["ppt/slides/slide14.xml"] = xml_bytes(slide)
    slide_rels = ET.fromstring(parts["ppt/slides/_rels/slide12.xml.rels"])
    update_relationship_target(slide_rels, "/notesSlide", "/ppt/notesSlides/notesSlide12.xml", "/ppt/notesSlides/notesSlide14.xml")
    parts["ppt/slides/_rels/slide14.xml.rels"] = xml_bytes(slide_rels)
    add_picture_to_slide(
        parts, 14, image, "stage2-calibration-interaction.png", "RStage2CalibrationInteraction",
        "Medianas descritivas da razão pinned/pageable por volume e direção; H2D cruza 1 entre 64 e 256 KiB; D2H fica acima de 1. Cada ponto resume 40 contrastes dependentes de dez hosts da calibração; há modelos repetidos, J=1 por host, sem intervalo de confiança entre jobs.",
        x=700000, y=1460000, cx=11100000, cy=3150000,
    )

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


def add_picture_to_slide(parts: dict[str, bytes], slide_no: int, image: bytes,
                         image_name: str, rel_id: str, description: str,
                         *, x: int, y: int, cx: int, cy: int) -> None:
    """Insere uma figura PNG com descrição acessível no slide indicado."""
    slide = ET.fromstring(parts[f"ppt/slides/slide{slide_no}.xml"])
    tree = slide.find(f".//{{{P}}}spTree")
    pic = ET.Element(f"{{{P}}}pic")
    nv = ET.SubElement(pic, f"{{{P}}}nvPicPr")
    ET.SubElement(nv, f"{{{P}}}cNvPr", {
        "id": "500", "name": image_name, "descr": description,
    })
    pic_props = ET.SubElement(nv, f"{{{P}}}cNvPicPr")
    ET.SubElement(pic_props, f"{{{A}}}picLocks", {"noChangeAspect": "1"})
    ET.SubElement(nv, f"{{{P}}}nvPr")
    fill = ET.SubElement(pic, f"{{{P}}}blipFill")
    ET.SubElement(fill, f"{{{A}}}blip", {f"{{{R}}}embed": rel_id})
    stretch = ET.SubElement(fill, f"{{{A}}}stretch")
    ET.SubElement(stretch, f"{{{A}}}fillRect")
    props = ET.SubElement(pic, f"{{{P}}}spPr")
    xfrm = ET.SubElement(props, f"{{{A}}}xfrm")
    ET.SubElement(xfrm, f"{{{A}}}off", {"x": str(x), "y": str(y)})
    ET.SubElement(xfrm, f"{{{A}}}ext", {"cx": str(cx), "cy": str(cy)})
    geom = ET.SubElement(props, f"{{{A}}}prstGeom", {"prst": "rect"})
    ET.SubElement(geom, f"{{{A}}}avLst")
    tree.append(pic)
    parts[f"ppt/slides/slide{slide_no}.xml"] = xml_bytes(slide)

    rels_name = f"ppt/slides/_rels/slide{slide_no}.xml.rels"
    rels = ET.fromstring(parts[rels_name])
    ET.SubElement(rels, f"{{{PKG}}}Relationship", {
        "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image",
        "Target": f"/ppt/media/{image_name}", "Id": rel_id,
    })
    parts[rels_name] = xml_bytes(rels)
    parts[f"ppt/media/{image_name}"] = image


def calibration_interaction_series(summary_path: Path) -> tuple[list[str], dict[str, list[float]]]:
    """Lê as medianas pareadas da calibração, sem tratar contrastes como réplicas."""
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if (summary.get("status") != "DESCRIPTIVE_ONLY_J1_PER_NODE"
            or summary.get("jobs_per_node") != 1
            or summary.get("paired_condition_contrasts") != 800
            or len(summary.get("nodes", [])) != 10):
        raise ValueError("O resumo precisa conter dez hosts e 800 contrastes exploratórios J=1")
    records = summary.get("summary", [])
    sizes = sorted({record["bytes"] for record in records})
    expected_sizes = [1024, 4096, 16384, 65536, 262144, 1048576,
                      4194304, 16777216, 67108864, 268435456]
    if sizes != expected_sizes:
        raise ValueError("Níveis B inesperados no resumo dos contrastes")
    labels = [
        "1 KiB", "4 KiB", "16 KiB", "64 KiB", "256 KiB",
        "1 MiB", "4 MiB", "16 MiB", "64 MiB", "256 MiB",
    ]
    series: dict[str, list[float]] = {}
    for direction in ("H2D", "D2H"):
        selected = sorted((r for r in records if r["direction"] == direction),
                          key=lambda r: r["bytes"])
        if (len(selected) != 10 or any(r.get("pairs") != 40 for r in selected)):
            raise ValueError(f"Esperados dez pontos e 40 contrastes em {direction}")
        series[direction] = [float(r["median_pinned_to_pageable_ratio"]) for r in selected]
    return labels, series


def render_calibration_interaction_chart_png(summary_path: Path) -> bytes:
    """Plota a razão pinned/pageable por tamanho, com uma linha de referência em 1."""
    labels, series = calibration_interaction_series(summary_path)
    fig, ax = plt.subplots(figsize=(11.1, 3.15), dpi=220)
    fig.patch.set_facecolor("#f7f7f7")
    ax.set_facecolor("#f7f7f7")
    x = list(range(len(labels)))
    for direction, color in (("H2D", "#b00000"), ("D2H", "#555555")):
        ax.plot(x, series[direction], marker="o", markersize=4.5,
                linewidth=2.0, color=color, label=direction)
    ax.axhline(1.0, color="#222222", linewidth=1.0, linestyle="--", zorder=0)
    ax.set_xticks(x, labels)
    ax.set_ylim(0.65, 2.35)
    ax.set_yticks([0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25])
    ax.set_xlabel("Volume total B (escala logarítmica)", fontsize=8)
    ax.set_ylabel("Razão mediana pinned/pageable", fontsize=8)
    ax.tick_params(axis="both", labelsize=7, length=0, colors="#444444")
    ax.grid(axis="y", color="#d7d7d7", linewidth=0.65, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#999999")
    ax.spines["bottom"].set_color("#999999")
    ax.legend(frameon=False, ncols=2, loc="upper center", bbox_to_anchor=(0.5, 1.17),
              fontsize=8)
    fig.subplots_adjust(left=0.085, right=0.99, top=0.84, bottom=0.22)
    output = io.BytesIO()
    fig.savefig(output, format="png", dpi=220, facecolor=fig.get_facecolor())
    plt.close(fig)
    return output.getvalue()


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
    compact_to_nine_slides(parts, data)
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
