#!/usr/bin/env python3
"""Analisa um piloto (n=10) e projeta o N de repetições necessário para 5% de
precisão relativa via Hoefler & Belli (2015), por (bytes, direção) --
t(0,975; df=9)=2,262, mesmo procedimento já usado nos pilotos de todas as
plataformas do projeto (ver docs/historico/metricas.md, seção "Número de repetições").

Versão genérica de `historico/analisa_piloto_draco1.py`/`historico/analisa_piloto_hype5.py`
(mantidos no repositório como estão, para não alterar comportamento já
verificado) -- esta versão aceita o caminho do CSV do piloto como parâmetro,
em vez de ter o caminho fixo no código, para poder ser reusada por
`Snakefile` (regra `dimensionar_n`) em qualquer plataforma nova, sem precisar
copiar um novo script por máquina.

Uso:
    python3 scripts/dimensionar_n.py --piloto-csv campaigns/pcad-<maquina>-job<id>_*/transfer.csv [--output analysis/n_projetado_<maquina>.json]

Se --output for passado, também escreve um JSON com o resultado (usado pelo
Snakefile para decidir/registrar o N da campanha de validação daquela
plataforma). Sem --output, só imprime o relatório (mesmo formato dos scripts
por-máquina existentes).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

T_975_DF9 = 2.262  # t(0.975, df=9) - piloto n=10, tabela padrao de Student
E_TARGET_PCT = 5.0  # precisao relativa alvo (meia-largura do IC95%)


def mean(values: list[float]) -> float:
    return sum(values) / len(values)


def stdev(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    m = mean(values)
    return math.sqrt(sum((v - m) ** 2 for v in values) / (len(values) - 1))


def analyze(csv_path: Path) -> list[dict]:
    # Chave completa do desenho B x M x D x K: (bytes, direction,
    # host_memory, k). CSVs do esquema anterior (sem coluna "k",
    # host_memory sempre "pinned") caem em (bytes, direction, "pinned", 1) --
    # a mesma chave que o desenho antigo já usava, então pilotos antigos
    # continuam analisáveis por este script sem alteração de comportamento.
    groups: dict[tuple[int, str, str, int], list[float]] = {}
    with csv_path.open(newline="") as f:
        for row in csv.DictReader(f):
            host_memory = row.get("host_memory") or "pinned"
            k = int(row["k"]) if row.get("k") not in (None, "") else 1
            key = (int(row["bytes"]), row["direction"], host_memory, k)
            groups.setdefault(key, []).append(float(row["GBps"]))

    resultados = []
    for (size, direction, host_memory, k), values in sorted(groups.items()):
        n = len(values)
        m = mean(values)
        s = stdev(values)
        cov = (s / m * 100) if m else 0.0
        # Hoefler & Belli: n = (t*s / (e*x_bar))^2 = (t*CoV/100 / (e/100))^2
        #                    = (t * CoV / e)^2
        n_proj = (T_975_DF9 * cov / E_TARGET_PCT) ** 2 if cov > 0 else 0.0
        resultados.append(
            {
                "bytes": size,
                "direction": direction,
                "host_memory": host_memory,
                "k": k,
                "n": n,
                "mean_gbps": m,
                "cov_pct": cov,
                "n_proj": n_proj,
            }
        )
    return resultados


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--piloto-csv", type=Path, required=True, help="Caminho para o transfer.csv do piloto (n=10).")
    parser.add_argument("--output", type=Path, default=None, help="Se passado, também escreve o resultado em JSON neste caminho.")
    parser.add_argument("--margem-pct", type=float, default=20.0, help="Margem sobre o pior caso projetado, para decidir N (default: 20%%, mesma usada em todas as plataformas do projeto).")
    args = parser.parse_args()

    if not args.piloto_csv.exists():
        raise SystemExit(f"ERRO: não encontrei {args.piloto_csv}")

    resultados = analyze(args.piloto_csv)

    print(f"Lido: {args.piloto_csv}")
    print(f"Total de combinacoes (bytes, direcao, memoria, k): {len(resultados)}\n")
    print(f"{'bytes':>10} {'dir':>4} {'mem':>8} {'k':>3} {'n':>3} {'media(GB/s)':>12} "
          f"{'CoV%':>8} {'n_proj(e=5%)':>13}")
    for r in resultados:
        print(f"{r['bytes']:>10} {r['direction']:>4} {r['host_memory']:>8} {r['k']:>3} "
              f"{r['n']:>3} {r['mean_gbps']:>12.4f} "
              f"{r['cov_pct']:>8.2f} {r['n_proj']:>13.2f}")

    pior = max(resultados, key=lambda r: r["n_proj"])
    n_sugerido = math.ceil(pior["n_proj"] * (1 + args.margem_pct / 100))
    print("\n=== Pior caso (maior N projetado) ===")
    print(f"bytes={pior['bytes']} direcao={pior['direction']} "
          f"memoria={pior['host_memory']} k={pior['k']} "
          f"CoV={pior['cov_pct']:.2f}% -> n_projetado(e=5%)={pior['n_proj']:.2f}")
    print(f"N sugerido (pior caso + margem de {args.margem_pct:.0f}%): {n_sugerido}")
    print("\nLembrete (docs/historico/metricas.md, Etapa 1): esta e apenas a projecao "
          "pontual do piloto. O erro-padrao relativo do CoV estimado com n=10 "
          "e de ~23,6% do CoV medido -- o N sugerido acima e um ponto de partida, "
          "nao uma decisao automatica; a decisao final de N e humana, documentada "
          "em docs/historico/desenho-experimental.md, e a precisao REAL so e confirmada "
          "depois (Etapa 2) com os dados da campanha de validacao em si.")

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(
                {
                    "piloto_csv": str(args.piloto_csv),
                    "resultados": resultados,
                    "pior_caso": pior,
                    "margem_pct": args.margem_pct,
                    "n_sugerido": n_sugerido,
                },
                indent=2,
                ensure_ascii=False,
            )
            + "\n",
            encoding="utf-8",
        )
        print(f"\nResultado tambem escrito em {args.output}")


if __name__ == "__main__":
    main()
