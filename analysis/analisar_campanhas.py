#!/usr/bin/env python3
"""Analisa as campanhas de validação do benchmark de transferencia GPURAM nas
maquinas do laboratorio PCAD e gera uma tabela resumo (media/desvio/CoV por
tamanho e direcao, por maquina), incluindo a precisao real (IC95%) de fato
atingida por cada combinacao (tamanho, direcao), a partir dos dados
efetivamente executados — nao de uma projecao de piloto.

Metodologia (ver docs/historico/metricas.md, secao "Numero de repeticoes" e
"Verificacao da precisao real atingida"):
  1. Um piloto curto (n=10) projeta, via formula de Hoefler & Belli (2015),
     quantas repeticoes (N) sao necessarias para atingir uma precisao relativa
     alvo (e=5%) com 95% de confianca, por (tamanho, direcao).
  2. A campanha de validação roda com N >= a projecao (mais margem justificada pela
     incerteza de estimar CoV com um piloto pequeno).
  3. Apos a campanha de validação, este script calcula a precisao REAL atingida
     (meia-largura do IC95%, com o t de Student e os graus de liberdade reais
     de N) e reporta explicitamente quais combinacoes nao atingiram a meta —
     em vez de presumir uma margem de seguranca fixa calculada uma unica vez
     a partir de um piloto de outra maquina. Essa e a pratica recomendada por
     Georges, Buytaert & Eeckhout (2007) de reportar intervalos de confianca
     calculados sobre os dados reais, nao estimativas a priori.
"""
import csv
import json
import math
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CAMPAIGNS_DIR = REPO_ROOT / "campaigns"
OUTPUT_DIR = REPO_ROOT / "analysis"
OUTPUT_DIR.mkdir(exist_ok=True)

FORMAL_CAMPAIGNS = {
    "beagle": "pcad-beagle-job819583_20260907T003123Z",
    "poti2": "pcad-poti2-job819587_20260907T014231Z",
    "cidia": "pcad-cidia-job819588_20260907T014340Z",
    "tupi3": "pcad-tupi3-job819589_20260907T014757Z",
    "grace1": "pcad-grace1-job819597_20260907T020311Z",
    "lunaris": "pcad-lunaris-job819647_20260907T160453Z",
    "draco1": "pcad-draco1-job819680_20260907T175249Z",
    "hype5": "pcad-hype5-job819665_20260907T174254Z",
}

# Meta de precisao relativa (meia-largura do IC95% / media) usada para
# reportar quais combinacoes (tamanho, direcao) atingem o alvo do desenho
# experimental. Ver docs/historico/metricas.md.
META_PRECISAO_PCT = 5.0

# t(0.975, df) exato de tabela padrao de Student, para os graus de liberdade
# efetivamente usados neste projeto: piloto n=10 (df=9), campanha de validação
# NVIDIA N=30 (df=29), campanha de validação AMD N=50 (df=49), campanha de validação
# draco1/Tesla K20m N=60 (df=59).
T_TABLE_975 = {
    9: 2.262,
    29: 2.045,
    49: 2.010,
    59: 2.001,
}

# Quantil normal padrao para p=0.975 (usado apenas na aproximacao abaixo).
_Z_975 = 1.959963984540054


def valor_critico_t(df: int) -> tuple[float, bool]:
    """Retorna (t(0.975, df), veio_de_tabela_exata).

    Para os df usados neste projeto, usa valor exato de tabela t padrao.
    Para qualquer outro df (ex.: um N diferente usado no futuro), cai para
    uma aproximacao por expansao de Cornish-Fisher a partir do quantil
    normal — suficiente para dimensionamento, mas deve ser conferida contra
    uma tabela t real antes de qualquer uso em texto final.
    """
    if df in T_TABLE_975:
        return T_TABLE_975[df], True
    z = _Z_975
    t_approx = z + (z**3 + z) / (4 * df) + (5 * z**5 + 16 * z**3 + 3 * z) / (96 * df**2)
    return t_approx, False


def load_manifest(campaign_id):
    with (CAMPAIGNS_DIR / campaign_id / "manifest.json").open() as f:
        return json.load(f)


def load_csv_rows(campaign_id):
    rows = []
    with (CAMPAIGNS_DIR / campaign_id / "transfer.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            row["bytes"] = int(row["bytes"])
            row["elapsed_ms"] = float(row["elapsed_ms"])
            row["GBps"] = float(row["GBps"])
            # CSVs do desenho B x M x D x K (2026-09-09) trazem "host_memory"
            # variável e uma coluna "k"; CSVs do esquema anterior (8 campanhas
            # de validação já commitadas) não têm "k" -- tratamos como
            # host_memory="pinned"/k=1 explicitamente, em vez de deixar
            # "unknown" se espalhar pelos agrupamentos abaixo (ver
            # docs/historico/desenho-experimental.md sobre por que pinned/k=1 é o
            # equivalente do desenho antigo).
            row["host_memory"] = row.get("host_memory") or "pinned"
            row["k"] = int(row["k"]) if row.get("k") not in (None, "") else 1
            rows.append(row)
    return rows


def mean(values):
    return sum(values) / len(values)


def stdev(values):
    if len(values) < 2:
        return 0.0
    m = mean(values)
    return math.sqrt(sum((v - m) ** 2 for v in values) / (len(values) - 1))


def summarize(rows):
    # Chave de agrupamento completa do desenho B x M x D x K: (bytes,
    # direction, host_memory, k). Para as 8 campanhas antigas (esquema
    # anterior), host_memory é sempre "pinned" e k é sempre 1 (ver
    # load_csv_rows), então essa chave reduz exatamente à chave antiga
    # (bytes, direction) nesses dados -- nenhuma linha muda de grupo.
    groups = {}
    for row in rows:
        key = (row["bytes"], row["direction"], row["host_memory"], row["k"])
        groups.setdefault(key, []).append(row["GBps"])
    summary = []
    for (size, direction, host_memory, k), values in sorted(groups.items()):
        n = len(values)
        m = mean(values)
        s = stdev(values)
        cov = (s / m * 100) if m else 0.0
        df = n - 1
        t_val, t_exato = valor_critico_t(df)
        half_width_pct = (t_val * cov / math.sqrt(n)) if n > 0 else 0.0
        summary.append({
            "bytes": size, "direction": direction,
            "host_memory": host_memory, "k": k, "n": n,
            "mean_gbps": m, "stdev_gbps": s, "cov_pct": cov,
            "t_value": t_val, "t_exato": t_exato,
            "half_width_pct": half_width_pct,
            "atingiu_meta": half_width_pct <= META_PRECISAO_PCT,
        })
    return summary


def _select(summary, size, direction, host_memory="pinned", k=1):
    """Seleciona uma condição específica (usada nos resumos de console
    abaixo). Default host_memory="pinned"/k=1 é a condição-baseline,
    equivalente ao único ponto que existia no desenho anterior a B x M x D x
    K -- retorna None (em vez de lançar) se essa condição não existir na
    campanha (ex.: campanha rodada só com pageable)."""
    return next(
        (
            r for r in summary
            if r["bytes"] == size and r["direction"] == direction
            and r["host_memory"] == host_memory and r["k"] == k
        ),
        None,
    )


def main():
    all_summaries = {}
    machine_info = {}
    for machine, campaign_id in FORMAL_CAMPAIGNS.items():
        manifest = load_manifest(campaign_id)
        rows = load_csv_rows(campaign_id)
        all_summaries[machine] = summarize(rows)
        machine_info[machine] = {
            "gpu_name": manifest["csv_summary"]["gpu_names"][0],
            "pci_bus_id": manifest["csv_summary"]["pci_bus_ids"][0],
            "campaign_id": campaign_id,
            "git_commit": manifest["git"]["commit"][:12],
            "total_rows": manifest["csv_summary"]["rows"],
        }

    out_csv = OUTPUT_DIR / "resumo_estatistico.csv"
    with out_csv.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["machine", "gpu_name", "bytes", "direction",
                          "host_memory", "k", "n",
                          "mean_gbps", "stdev_gbps", "cov_pct",
                          "half_width_ic95_pct", "atingiu_meta_5pct"])
        for machine, summary in all_summaries.items():
            gpu_name = machine_info[machine]["gpu_name"]
            for row in summary:
                writer.writerow([machine, gpu_name, row["bytes"], row["direction"],
                                  row["host_memory"], row["k"],
                                  row["n"], f"{row['mean_gbps']:.4f}",
                                  f"{row['stdev_gbps']:.4f}", f"{row['cov_pct']:.2f}",
                                  f"{row['half_width_pct']:.2f}",
                                  "sim" if row["atingiu_meta"] else "nao"])
    print(f"Resumo estatistico escrito em {out_csv}")

    machine_info_path = OUTPUT_DIR / "maquinas.json"
    with machine_info_path.open("w") as f:
        json.dump(machine_info, f, indent=2, ensure_ascii=False)
    print(f"Info das maquinas escrita em {machine_info_path}")

    print("\n=== Throughput de pico (256 MiB) por maquina (condicao-baseline: pinned, k=1) ===")
    max_size = 268435456
    for machine, summary in all_summaries.items():
        gpu_name = machine_info[machine]["gpu_name"]
        h2d = _select(summary, max_size, "H2D")
        d2h = _select(summary, max_size, "D2H")
        if h2d is None or d2h is None:
            print(f"{machine:8s} ({gpu_name:26s}) condicao-baseline (pinned, k=1) ausente nesta campanha -- pulado")
            continue
        print(f"{machine:8s} ({gpu_name:26s}) H2D={h2d['mean_gbps']:6.2f} GB/s (cov={h2d['cov_pct']:.1f}%)  "
              f"D2H={d2h['mean_gbps']:6.2f} GB/s (cov={d2h['cov_pct']:.1f}%)")

    print("\n=== Throughput no menor tamanho (1 KiB) por maquina (mede latencia/overhead; condicao-baseline: pinned, k=1) ===")
    min_size = 1024
    for machine, summary in all_summaries.items():
        gpu_name = machine_info[machine]["gpu_name"]
        h2d = _select(summary, min_size, "H2D")
        d2h = _select(summary, min_size, "D2H")
        if h2d is None or d2h is None:
            print(f"{machine:8s} ({gpu_name:26s}) condicao-baseline (pinned, k=1) ausente nesta campanha -- pulado")
            continue
        print(f"{machine:8s} ({gpu_name:26s}) H2D={h2d['mean_gbps']:6.4f} GB/s (cov={h2d['cov_pct']:.1f}%)  "
              f"D2H={d2h['mean_gbps']:6.4f} GB/s (cov={d2h['cov_pct']:.1f}%)")

    print(f"\n=== Precisao real atingida (IC95%, meta={META_PRECISAO_PCT:.0f}%) por maquina ===")
    print("Meia-largura do IC95% calculada sobre os dados REAIS de cada campanha ja")
    print("executada (nao e uma projecao de piloto) - ver docs/historico/metricas.md.")
    for machine, summary in all_summaries.items():
        falhas = [r for r in summary if not r["atingiu_meta"]]
        pior = max(summary, key=lambda r: r["half_width_pct"])
        status = f"{len(falhas)}/{len(summary)} condicoes NAO atingiram a meta" if falhas else "todas as condicoes atingiram a meta"
        print(f"{machine:8s}: {status} | pior caso: bytes={pior['bytes']} dir={pior['direction']} "
              f"meia-largura={pior['half_width_pct']:.2f}%")


if __name__ == "__main__":
    main()
