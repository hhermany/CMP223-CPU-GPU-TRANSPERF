#!/usr/bin/env python3
"""Figuras descritivas da coorte suplementar N30; nenhuma nova medição.

Pergunta: como as distribuições e a ordem das latências limitam a interpretação
das médias? Mantemos cada condição/job separada. Os casos de distribuição são
selecionados depois da coleta por maior CV, explicitamente para diagnóstico.
Os CSVs de saída e o relatório ligam a interpretação aos dados e ao código.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import inspect
import itertools
import json
import math
from pathlib import Path
import platform
import statistics

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
COHORT = "supplementary_N30"
FACTORS = ("bytes", "host_memory", "direction", "k")
COLORS = ("#0072B2", "#D55E00", "#555555", "#AA3377")
MARKERS = ("o", "s", "^", "D")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_csv(path):
    with Path(path).open(newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with Path(path).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def load_campaign(meta, inputs, design):
    """Falhar em divergência; nunca filtrar silenciosamente uma observação."""
    folder = inputs / meta["campaign"]
    csv_path = folder / "transfer.csv"
    if sha256(csv_path) != meta["csv_sha256"]:
        raise ValueError(f"Hash CSV divergente: {folder.name}")
    source_files = list(folder.glob("benchmark_source.*"))
    if len(source_files) != 1 or sha256(source_files[0]) != meta["source_sha256"]:
        raise ValueError(f"Hash da fonte divergente: {folder.name}")
    rows = read_csv(csv_path)
    if len(rows) != int(meta["rows"]) or int(meta["N_within_job"]) != 30:
        raise ValueError(f"Contagem inesperada: {folder.name}")
    groups = {}
    positions = set()
    expected = set(itertools.product(design["B_bytes"], design["M"],
                                     design["D"], design["K"]))
    for line, row in enumerate(rows, 2):
        for field in ("bytes", "k", "repetition", "condition_order"):
            row[field] = int(row[field])
        for field in ("elapsed_ms", "GBps"):
            row[field] = float(row[field])
            if not math.isfinite(row[field]) or row[field] <= 0:
                raise ValueError(f"Resposta inválida: {folder.name}:{line}")
        # O CSV grava GBps com seis casas; tolerância só de arredondamento.
        if abs(row["GBps"] - row["bytes"] / (row["elapsed_ms"] * 1e6)) > 5.1e-7:
            raise ValueError(f"Taxa inconsistente: {folder.name}:{line}")
        if row["operation_status"] != "OK" or row["bytes"] % row["k"]:
            raise ValueError(f"Operação inválida: {folder.name}:{line}")
        expected_integrity = "PASS" if row["direction"] == "D2H" else "NOT_DIRECTLY_CHECKED"
        if row["integrity_status"] != expected_integrity:
            raise ValueError(f"Integridade inesperada: {folder.name}:{line}")
        key = tuple(row[f] for f in FACTORS)
        if key not in expected:
            raise ValueError(f"Condição fora do escopo: {folder.name}:{line}")
        pos = (row["repetition"], row["condition_order"])
        if pos in positions or not (1 <= pos[0] <= 30 and 1 <= pos[1] <= 160):
            raise ValueError(f"Ordem inválida: {folder.name}:{line}")
        positions.add(pos)
        row["csv_line"] = line
        row["global_order"] = (pos[0] - 1) * 160 + pos[1]
        groups.setdefault(key, []).append(row)
    if set(groups) != expected or len(positions) != 4800:
        raise ValueError(f"Fatorial incompleto: {folder.name}")
    for group in groups.values():
        group.sort(key=lambda row: row["global_order"])
        if sorted(row["repetition"] for row in group) != list(range(1, 31)):
            raise ValueError(f"Repetições incompletas: {folder.name}")
    return groups, source_files[0]


def summarize(meta, key, group):
    x = np.array([r["elapsed_ms"] for r in group])
    mean = statistics.mean(x)
    sd = statistics.stdev(x)
    lag = (float(np.corrcoef(x[:-1], x[1:])[0, 1])
           if np.std(x[:-1]) > 0 and np.std(x[1:]) > 0 else None)
    return dict(node=meta["node"], job_id=meta["job_id"], campaign=meta["campaign"],
                cohort=COHORT, **dict(zip(FACTORS, key)), N=len(x), J=1,
                mean_ms=mean, sd_ms=sd, median_ms=statistics.median(x),
                q25_ms=float(np.quantile(x, .25)), q75_ms=float(np.quantile(x, .75)),
                min_ms=float(min(x)), max_ms=float(max(x)), cv=sd / mean,
                lag1_descriptive=lag,
                late_early_mean_ratio=statistics.mean(x[15:]) / statistics.mean(x[:15]),
                measured_window_GBps=key[0] * len(x) / (sum(x) * 1e6))


def histogram(x, method):
    """Massa empírica por classe: soma 1; não densidade nem contagem bruta."""
    edges = np.histogram_bin_edges(x, bins=method)
    counts, _ = np.histogram(x, bins=edges)
    probabilities = counts / len(x)
    if counts.sum() != len(x) or not np.isclose(probabilities.sum(), 1):
        raise ValueError("Histograma perdeu observações")
    return edges, counts, probabilities


def frame(ax, xlabel, ylabel):
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(alpha=.2)
    ax.spines[["top", "right"]].set_visible(False)


def save(fig, out, name, pdf):
    fig.savefig(out / f"{name}.png", dpi=160)
    pdf.savefig(fig)
    plt.close(fig)


def plot_distributions(meta, cell, group, out, pdf):
    x = np.array([row["elapsed_ms"] for row in group])
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), layout="constrained")
    bins_rows = []
    # Mesmos limites X nos três painéis; incluir toda a cauda observada.
    pad = max(float(np.ptp(x)) * .04, float(x[0]) * .001)
    limits = (max(0, float(min(x)) - pad), float(max(x)) + pad)
    for ax, method in zip(axes[:2], ("sturges", "fd")):
        edges, counts, probabilities = histogram(x, method)
        ax.stairs(probabilities, edges, fill=True, color=COLORS[0], alpha=.65)
        ax.plot(x, np.zeros(len(x)), "|", color="black", clip_on=False)
        ax.set_ylim(0, 1)
        ax.set_xlim(*limits)
        ax.set_title(f"{method.upper()}: {len(counts)} classes\n"
                     f"{int(sum(counts < 5))} classes com menos de 5 observações", fontsize=10)
        frame(ax, "Latência até conclusão (ms)", "Probabilidade por classe")
        for i, count in enumerate(counts):
            bins_rows.append(dict(node=meta["node"], job_id=meta["job_id"],
                **{f: cell[f] for f in FACTORS}, method=method, bin=i,
                left_ms=edges[i], right_ms=edges[i+1], count=int(count),
                probability=float(probabilities[i]), N=len(x), fewer_than_five=count < 5))
    ordered = np.sort(x)
    axes[2].step(np.r_[limits[0], ordered, limits[1]],
                 np.r_[0, np.arange(1, len(x)+1) / len(x), 1], where="post", color=COLORS[0])
    axes[2].set_ylim(0, 1)
    axes[2].set_xlim(*limits)
    axes[2].set_title("ECDF: todas as observações")
    frame(axes[2], "Latência até conclusão (ms)", "Fração acumulada")
    fig.suptitle(f"{meta['node']} · job {meta['job_id']} · B={cell['bytes']} bytes · "
                 f"{cell['host_memory']} · {cell['direction']} · K={cell['k']}\n"
                 "N=30, J=1; maior CV da campanha, seleção exploratória após coleta", fontsize=11)
    save(fig, out, f"{meta['node']}-distribuicao", pdf)
    return bins_rows


def plot_sequence(meta, cell, group, out, pdf):
    x = np.array([row["elapsed_ms"] for row in group])
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained")
    axes[0].plot([r["global_order"] for r in group], x, "o-", color=COLORS[0], linewidth=.7)
    axes[0].set_ylim(0, float(max(x)) * 1.08)
    axes[0].set_title("Sequência na bateria (inclui intervalos de outras condições)")
    frame(axes[0], "Posição global = (repetição−1) × 160 + ordem", "Latência até conclusão (ms)")
    axes[1].scatter(x[:-1], x[1:], color=COLORS[0], s=18)
    axes[1].set_xlim(0, float(max(x)) * 1.08)
    axes[1].set_ylim(0, float(max(x)) * 1.08)
    axes[1].set_aspect("equal", adjustable="box")
    axes[1].set_title("Lag 1 da mesma condição; não são cópias adjacentes")
    frame(axes[1], "Latência da observação i (ms)", "Latência da observação i+1 (ms)")
    fig.suptitle(f"{meta['node']} · job {meta['job_id']} · B={cell['bytes']} · "
                 f"{cell['host_memory']} · {cell['direction']} · K={cell['k']}\n"
                 "N=30, J=1; diagnóstico descritivo, sem teste de independência", fontsize=11)
    save(fig, out, f"{meta['node']}-sequencia", pdf)


def plot_curves(meta, summaries, out, pdf):
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), sharex=True, sharey=True, layout="constrained")
    for (direction, memory), ax in zip(itertools.product(("H2D", "D2H"), ("pageable", "pinned")), axes.flat):
        for k, color, marker in zip((1, 4, 16, 64), COLORS, MARKERS):
            rows = sorted((s for s in summaries if s["direction"] == direction
                           and s["host_memory"] == memory and s["k"] == k), key=lambda s: s["bytes"])
            means = np.array([s["mean_ms"] for s in rows])
            error = np.array([means - [s["min_ms"] for s in rows],
                              np.array([s["max_ms"] for s in rows]) - means])
            ax.errorbar([s["bytes"] for s in rows], means, yerr=error, color=color,
                        marker=marker, markersize=3, linewidth=.8, elinewidth=.7, capsize=2,
                        label=f"{k} chamada" if k == 1 else f"{k} chamadas")
        ax.set_xscale("log", base=2)
        ax.set_yscale("log")
        ticks = (1024, 16384, 262144, 4194304, 67108864, 268435456)
        ax.set_xticks(ticks, ("1 KiB", "16 KiB", "256 KiB", "4 MiB", "64 MiB", "256 MiB"), rotation=25)
        ax.set_title(f"{direction} · {memory}")
        frame(ax, "B total; log₂ (K divide B)", "Latência até conclusão (ms; log₁₀)")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=4)
    fig.suptitle(f"{meta['node']} · job {meta['job_id']} · N=30 por condição · J=1\n"
                 "Média e faixa observada (mín.–máx.); barras não são IC\n"
                 "Escalas log explícitas: ampla faixa de B/latência; iguais entre os quatro painéis", fontsize=11)
    save(fig, out, f"{meta['node']}-latencia", pdf)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True, help="Diretório inputs extraído do arquivo congelado")
    parser.add_argument("--out", type=Path, required=True, help="Novo diretório, nunca sobrescrito")
    args = parser.parse_args(argv)
    if args.out.exists():
        raise SystemExit("O destino já existe; use outro para preservar as saídas anteriores")
    metadata_path = ROOT / "docs/historico/retomada-20261026/campaign-eligibility.csv"
    scope_path = ROOT / "workflow/escopo-etapa2.json"
    scope = json.loads(scope_path.read_text())
    metadata = [r for r in read_csv(metadata_path) if r["cohort"] == COHORT]
    required = {p["target_node"] for p in scope["platforms"] if p["required"]}
    if len(metadata) != 11 or {r["node"] for r in metadata} != required:
        raise ValueError("A coorte deve preservar exatamente as onze plataformas")
    # Validar todos os inputs antes de começar a produzir artefatos.
    campaigns = [(m, *load_campaign(m, args.inputs, scope["design"])) for m in sorted(metadata, key=lambda m: m["node"])]
    args.out.mkdir(parents=True)
    all_summaries, selections, selected_rows, all_bins, provenance = [], [], [], [], []
    with PdfPages(args.out / "figuras.pdf", metadata={"Title": "CMP223 — dados suplementares N30", "CreationDate": None, "ModDate": None}) as pdf:
        for meta, groups, source in campaigns:
            summaries = [summarize(meta, key, group) for key, group in sorted(groups.items())]
            all_summaries.extend(summaries)
            # Desempate determinístico pela ordem dos fatores, sem escolha manual.
            cell = max(summaries, key=lambda s: s["cv"])
            key = tuple(cell[f] for f in FACTORS)
            group = groups[key]
            selections.append(dict(cell, selection="post-hoc maximum CV within one campaign; not confirmatory"))
            selected_rows.extend(dict(node=meta["node"], job_id=meta["job_id"],
                                      campaign=meta["campaign"], **r) for r in group)
            all_bins.extend(plot_distributions(meta, cell, group, args.out, pdf))
            plot_sequence(meta, cell, group, args.out, pdf)
            plot_curves(meta, summaries, args.out, pdf)
            provenance.append({"node": meta["node"], "job_id": meta["job_id"], "campaign": meta["campaign"],
                "csv_sha256": meta["csv_sha256"], "source_sha256": sha256(source),
                "manifest_sha256": sha256(source.parent / "manifest.json"),
                "rows": int(meta["rows"]), "conditions": len(groups), "N": 30, "J": 1})
    write_csv(args.out / "condition-summary.csv", all_summaries)
    write_csv(args.out / "selected-cases.csv", selections)
    write_csv(args.out / "selected-observations.csv", selected_rows)
    write_csv(args.out / "histogram-bins.csv", all_bins)
    report = ["# Caderno: apresentação dos dados suplementares N30\n",
        "## Pergunta e método\n",
        "Como volume, memória, direção e fracionamento se associam à latência, e o que a distribuição/ordem revela sobre a média? "
        "Coorte explicitamente restrita aos onze jobs suplementares N30; 52.800 medições e 1.760 condições/job. "
        "Cada plataforma tem J=1 nesta coorte. Nenhum agrupamento com a base principal, exclusão de extremos, imputação ou ajuste de dados.\n",
        "A janela é completion-sync-v2. Cinco pares de warm-up H2D/D2H de B inteiro ficam fora do CSV; "
        "a checagem H2D histórica pode mascarar cópia omitida pelo pré-preenchimento. Os dados conservam essa limitação. "
        "Diferenças entre plataformas não isolam fabricante/geração, CPU, driver ou topologia.\n",
        "## Código e transformação\n",
        "A API Matplotlib recebe valores calculados dos CSVs hashados. Cada histograma soma probabilidades igual a 1. "
        "Classes Sturges e Freedman–Diaconis (FD), limites completos e ECDF permitem avaliar sensibilidade; "
        "cada painel informa classes com menos de cinco observações, conforme alerta da Aula 19. "
        "Regras automáticas podem gerar classes demais ou caudas com apenas um ponto: esses histogramas "
        "são diagnósticos de sensibilidade, inadequados para afirmar a forma populacional. Priorizar a ECDF neste caso. "
        "o lag usa observações sucessivas da mesma condição, intercaladas com outras condições.\n",
        "```python\n" + inspect.getsource(histogram) + "\n```\n",
        "As curvas mostram média aritmética e mínimo–máximo empírico por condição, sem IC entre jobs. "
        "Linhas apenas ligam níveis medidos, sem interpolação validada; quatro curvas/painel e escalas iguais dentro de cada plataforma. "
        "Os CSVs incluem desvio, quartis e lag descritivo para todas as 1.760 condições/job; a seleção de figuras não apaga essas linhas.\n",
        "```python\n" + inspect.getsource(summarize) + "\n```\n",
        "## Resultados e interpretação\n",
        "O maior CV de cada campanha foi selecionado depois de observar os dados, para diagnóstico. "
        "Ele não representa uma condição típica nem um teste confirmatório; não se conclui multimodalidade por um único histograma.\n"]
    for s in selections:
        node = s["node"]
        report.extend([f"### {node} — job {s['job_id']}\n",
            f"B={s['bytes']} bytes, {s['host_memory']}, {s['direction']}, K={s['k']}; N=30, J=1. "
            f"Média {s['mean_ms']:.6g} ms, mediana {s['median_ms']:.6g} ms, "
            f"desvio {s['sd_ms']:.6g} ms, CV {s['cv']:.3g}, mínimo {s['min_ms']:.6g} ms, máximo {s['max_ms']:.6g} ms. "
            "O contraste entre média, mediana e cauda deve acompanhar qualquer resumo desta condição. "
            "A sequência e o lag descrevem a ordem observada; não identificam causa nem demonstram independência.\n",
            f"![Distribuição {node}]({node}-distribuicao.png)\n",
            f"![Sequência e lag {node}]({node}-sequencia.png)\n",
            f"![Fatorial {node}]({node}-latencia.png)\n"])
    report.extend(["## Decisão e próximo experimento\n",
        "Esta execução completa a transformação computacional desta coorte e demonstra gráficos a partir de medições reais. "
        "Ela não determina N/J formal nem valida a estação térmica. A próxima decisão científica é a comparabilidade semântica "
        "das versões e a unidade de repetição; não é reiniciar um orçamento fixo de jobs. "
        "O critério de término da parcial permite apresentar estes limites e o progresso observado.\n",
        "## Reexecução\n",
        "```sh\npython3 analysis/apresentacao_dados.py --inputs CAMINHO/inputs --out DESTINO_NOVO\n```\n",
        "Extrair o arquivo versionado de 38 campanhas em destino novo. O programa usa apenas os onze jobs da coorte declarada, "
        "verifica hashes/cobertura e registra versões/hash da análise em provenance.json. A validação humana e a apresentação pelo autor permanecem pendentes.\n"])
    (args.out / "CADERNO.md").write_text("\n".join(report))
    receipt = dict(schema_version=1, cohort=COHORT, raw_measurements=sum(p["rows"] for p in provenance),
        observations_removed=0, imputed_observations=0, jobs=11, platforms=11,
        condition_job_series=len(all_summaries), selection="post-hoc maximum CV per campaign; all series tabulated",
        independence_assumed=False, confidence_intervals_generated=False, formal_authorized=False,
        script="analysis/apresentacao_dados.py", script_sha256=sha256(__file__),
        metadata_sha256=sha256(metadata_path), scope_sha256=sha256(scope_path),
        environment=dict(python=platform.python_version(), numpy=np.__version__, matplotlib=matplotlib.__version__),
        campaigns=provenance,
        outputs={p.name: sha256(p) for p in sorted(args.out.iterdir()) if p.is_file()})
    (args.out / "provenance.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: receipt[k] for k in ("raw_measurements", "jobs", "platforms", "condition_job_series", "observations_removed")}))


if __name__ == "__main__":
    main()
