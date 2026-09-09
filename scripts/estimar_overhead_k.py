#!/usr/bin/env python3
"""Estima, a partir de um piloto real com K variado, o overhead fixo por
chamada de cudaMemcpy/hipMemcpy (alfa) e o custo por byte (G, inverso da
banda assintótica) do node medido -- e usa esses dois números, MEDIDOS
naquele hardware específico, para recomendar níveis de K que de fato
cruzem a transição entre "dominado por overhead" e "dominado por banda".

Por que isso em vez de escolher K "de olho": o fator K (docs/desenho-
experimental.md) divide um total fixo de B bytes em K sub-chamadas,
cronometradas juntas. O modelo teórico por trás disso é o modelo alfa-beta
de latência/banda (Hockney, R. W. "The communication challenge for MPP:
Intel Paragon and Meiko CS-2." Parallel Computing 20.3 (1994): 389-398,
T(n) = alfa + n/beta) e o LogP (Culler et al., PPoPP 1993, que separa
overhead de CPU por chamada de latência de rede) -- e, especificamente
para transferências CPU-GPU, van Werkhoven, Maassen, Seinstra & Bal,
"Performance models for CPU-GPU data transfers" (CCGrid 2014,
doi:10.1109/CCGrid.2014.16), que modelam o tempo de uma transferência como
T = L + o + k*G (latência + overhead fixo por chamada + bytes vezes custo
por byte) e medem L+o da ordem de poucos microssegundos no hardware deles.

Esse "poucos microssegundos" é do hardware DELES, não do PCAD -- overhead
por chamada e banda dependem de driver, geração de PCIe e GPU. Em vez de
importar esse número, este script ajusta o MESMO modelo linear

    T_ms(K, bytes) = beta0 + alfa*K + G*bytes

por regressão sobre um piloto real coletado no node em questão (ver
--piloto-csv), usando mínimos quadrados (equações normais, sem numpy --
o projeto usa só biblioteca padrão do Python, ver analysis/analisar_campanhas.py).
alfa e G saem MEDIDOS, não assumidos -- o mesmo princípio já usado para
decidir N a partir de um piloto real (scripts/dimensionar_n.py), em vez de
copiar uma margem de outro trabalho.

Uso:
    python3 scripts/estimar_overhead_k.py --piloto-csv campaigns/<piloto-K>/transfer.csv \
        [--sizes-grid 1024 4096 ... 268435456] [--output analysis/overhead_k_<maquina>.json]

O piloto de entrada precisa ter, para cada combinação (direção,
memória) que se quer estimar, pelo menos 4 combinações (K, bytes)
DISTINTAS (idealmente mais) -- 3 parâmetros (beta0, alfa, G) exigem no
mínimo isso para não ficar subdeterminado. Exemplo de coleta desse piloto
(K variando amplamente, poucos tamanhos representativos, N pequeno):

    python3 scripts/coletar_campanha.py --project-root . \
        --benchmark benchmark/gpu_transfer_benchmark \
        --benchmark-source benchmark/gpu_transfer_benchmark.cu \
        --label piloto-overhead-k --repetitions 10 --warmup 3 --seed 22301 \
        --memory-modes pageable pinned \
        --k-levels 1 2 4 8 16 32 64 128 \
        --sizes 1048576 16777216 268435456
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

# Quantas (K, bytes) distintas, no mínimo, para considerar o ajuste
# confiável (3 parâmetros do modelo == 3 seria o mínimo absoluto para não
# ficar exatamente determinado sem nenhuma folga; exigimos folga real).
MIN_COMBINACOES_DISTINTAS = 6


def solve_linear_system(matrix: list[list[float]], vector: list[float]) -> list[float]:
    """Resolve Ax = b por eliminação de Gauss com pivoteamento parcial, sem
    nenhuma dependência externa (numpy/scipy) -- mesma filosofia stdlib-only
    já usada em analysis/analisar_campanhas.py. `matrix` é NxN, `vector` é
    N -- suficiente para o sistema 3x3 das equações normais deste script,
    mas escrito de forma genérica."""
    n = len(vector)
    # Cópia para não mutar os argumentos do chamador.
    a = [row[:] + [vector[i]] for i, row in enumerate(matrix)]

    for col in range(n):
        pivot_row = max(range(col, n), key=lambda r: abs(a[r][col]))
        if abs(a[pivot_row][col]) < 1e-15:
            raise ValueError(
                "sistema de equações normais singular -- combinações (K, bytes) "
                "insuficientes ou colineares demais para ajustar os 3 parâmetros "
                "(beta0, alfa, G); colete mais variedade de (K, bytes) no piloto"
            )
        a[col], a[pivot_row] = a[pivot_row], a[col]
        pivot = a[col][col]
        a[col] = [value / pivot for value in a[col]]
        for row in range(n):
            if row == col:
                continue
            factor = a[row][col]
            if factor == 0:
                continue
            a[row] = [value - factor * a[col][idx] for idx, value in enumerate(a[row])]

    return [a[row][n] for row in range(n)]


def fit_alpha_g(observations: list[tuple[int, int, float]]) -> dict:
    """Ajusta T_ms = beta0 + alfa*K + G*bytes por mínimos quadrados sobre
    `observations` (lista de (k, bytes, elapsed_ms)). Retorna beta0, alfa
    (ms por chamada), g (ms por byte) e R² do ajuste."""
    n = len(observations)
    # Equações normais: (X^T X) beta = X^T y, com X = [1, K, bytes] por linha.
    sum_1 = float(n)
    sum_k = sum(float(k) for k, _, _ in observations)
    sum_b = sum(float(b) for _, b, _ in observations)
    sum_kk = sum(float(k) ** 2 for k, _, _ in observations)
    sum_kb = sum(float(k) * float(b) for k, b, _ in observations)
    sum_bb = sum(float(b) ** 2 for _, b, _ in observations)
    sum_y = sum(t for _, _, t in observations)
    sum_ky = sum(float(k) * t for k, _, t in observations)
    sum_by = sum(float(b) * t for _, b, t in observations)

    matrix = [
        [sum_1, sum_k, sum_b],
        [sum_k, sum_kk, sum_kb],
        [sum_b, sum_kb, sum_bb],
    ]
    vector = [sum_y, sum_ky, sum_by]
    beta0, alfa, g = solve_linear_system(matrix, vector)

    mean_y = sum_y / n
    sst = sum((t - mean_y) ** 2 for _, _, t in observations)
    sse = sum(
        (t - (beta0 + alfa * k + g * b)) ** 2 for k, b, t in observations
    )
    r_squared = 1.0 - (sse / sst) if sst > 0 else float("nan")

    return {"beta0_ms": beta0, "alfa_ms_por_chamada": alfa, "g_ms_por_byte": g,
            "r_squared": r_squared, "n_observacoes": n}


def load_pilot_rows(csv_path: Path) -> list[dict]:
    rows = []
    with csv_path.open(newline="") as f:
        for row in csv.DictReader(f):
            if row.get("operation_status") != "OK":
                continue
            row["bytes"] = int(row["bytes"])
            row["k"] = int(row["k"]) if row.get("k") not in (None, "") else 1
            row["elapsed_ms"] = float(row["elapsed_ms"])
            row["host_memory"] = row.get("host_memory") or "pinned"
            rows.append(row)
    return rows


def group_key(row: dict) -> tuple[str, str]:
    return (row["direction"], row["host_memory"])


def recommend_k_levels(alfa_ms: float, g_ms_per_byte: float,
                        sizes_grid: list[int]) -> dict:
    """A partir de alfa/G medidos, calcula o tamanho de chunk (bytes) onde
    overhead por chamada e custo de transferência do chunk se igualam
    (bytes* = alfa/G -- ponto de virada entre "dominado por overhead" e
    "dominado por banda", direto da forma do modelo T = alfa*K + G*bytes:
    overhead de uma chamada == alfa; custo de transferir um chunk de
    `bytes*` == G*bytes*; igualando os dois, bytes* = alfa/G).

    Recomenda uma grade de K em potências de 2 (mesma convenção usada em
    sweeps de tamanho de mensagem na literatura de benchmarking de HPC --
    espaçamento geométrico para cobrir várias ordens de grandeza sem
    precisar de muitos níveis) restrita a valores que dividem TODO
    tamanho em `sizes_grid` sem resto (mesma exigência de
    benchmark/gpu_transfer_benchmark.cu)."""
    if g_ms_per_byte <= 0:
        raise ValueError(
            "G estimado <= 0 -- ajuste não fez sentido fisicamente (banda "
            "infinita?); não é possível recomendar níveis de K a partir "
            "deste piloto"
        )
    crossover_bytes = alfa_ms / g_ms_per_byte

    min_size = min(sizes_grid)
    # Maior potência de 2 que divide TODOS os tamanhos da grade.
    max_pow2_divisor = 1
    while (max_pow2_divisor * 2) <= min_size and min_size % (max_pow2_divisor * 2) == 0:
        max_pow2_divisor *= 2

    candidate_ks = []
    k = 1
    while k <= max_pow2_divisor:
        candidate_ks.append(k)
        k *= 2

    rows = []
    for k in candidate_ks:
        chunks = []
        for size in sizes_grid:
            if size % k != 0:
                continue
            chunk = size // k
            ratio = chunk / crossover_bytes
            if ratio >= 8:
                regime = "dominado por banda"
            elif ratio <= 1 / 8:
                regime = "dominado por overhead"
            else:
                regime = "perto da virada (mais informativo)"
            chunks.append({"bytes": size, "chunk_bytes": chunk, "regime": regime})
        rows.append({"k": k, "chunks": chunks})

    return {
        "crossover_chunk_bytes": crossover_bytes,
        "max_k_pow2_valido_para_grade": max_pow2_divisor,
        "candidatos": rows,
    }


def format_bytes(value: float) -> str:
    for unit, factor in (("GiB", 2**30), ("MiB", 2**20), ("KiB", 2**10)):
        if value >= factor:
            return f"{value / factor:.2f} {unit}"
    return f"{value:.0f} B"


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--piloto-csv", type=Path, required=True,
                         help="transfer.csv de um piloto com K variado amplamente "
                              "(ver docstring deste arquivo).")
    parser.add_argument("--sizes-grid", nargs="+", type=int, default=None,
                         help="Grade de tamanhos (bytes) para recomendar níveis de K. "
                              "Default: os tamanhos distintos já presentes no piloto.")
    parser.add_argument("--output", type=Path, default=None,
                         help="Se passado, também escreve o resultado em JSON.")
    args = parser.parse_args()

    if not args.piloto_csv.exists():
        raise SystemExit(f"ERRO: não encontrei {args.piloto_csv}")

    rows = load_pilot_rows(args.piloto_csv)
    if not rows:
        raise SystemExit(
            "ERRO: nenhuma linha com operation_status=OK encontrada no piloto"
        )

    sizes_grid = args.sizes_grid or sorted({row["bytes"] for row in rows})

    groups: dict[tuple[str, str], list[tuple[int, int, float]]] = {}
    for row in rows:
        groups.setdefault(group_key(row), []).append(
            (row["k"], row["bytes"], row["elapsed_ms"])
        )

    print(f"Lido: {args.piloto_csv}")
    print(f"Linhas OK: {len(rows)}")
    print(f"Grade de tamanhos para recomendação: {sizes_grid}\n")

    results = {}
    for (direction, host_memory), observations in sorted(groups.items()):
        distinct_combos = {(k, b) for k, b, _ in observations}
        print(f"=== direção={direction} memória={host_memory} "
              f"({len(observations)} medições, {len(distinct_combos)} combinações "
              f"(K,bytes) distintas) ===")
        if len(distinct_combos) < MIN_COMBINACOES_DISTINTAS:
            print(f"  PULADO: menos de {MIN_COMBINACOES_DISTINTAS} combinações (K,bytes) "
                  f"distintas -- colete um piloto com mais variedade de K e/ou bytes "
                  f"para esta combinação de direção/memória antes de confiar no ajuste.\n")
            continue

        fit = fit_alpha_g(observations)
        alfa_us = fit["alfa_ms_por_chamada"] * 1000.0
        # G [ms/byte] -> banda assintótica equivalente em GB/s:
        # bytes/s = 1 / (G_ms_por_byte / 1000); GB/s = bytes/s / 1e9.
        bandwidth_gbps = (1000.0 / fit["g_ms_por_byte"]) / 1e9 if fit["g_ms_por_byte"] > 0 else float("nan")

        print(f"  beta0 (deveria ser ~0)  = {fit['beta0_ms']:+.6f} ms")
        print(f"  alfa (overhead/chamada) = {alfa_us:.3f} us")
        print(f"  G (custo por byte)      = banda assintótica equivalente {bandwidth_gbps:.2f} GB/s")
        print(f"  R^2 do ajuste           = {fit['r_squared']:.4f}"
              + ("  (ajuste ruim -- ver nota abaixo)" if fit["r_squared"] < 0.9 else ""))

        entry = {"fit": fit, "alfa_us": alfa_us, "bandwidth_gbps_equivalente": bandwidth_gbps}

        if fit["g_ms_por_byte"] > 0 and fit["alfa_ms_por_chamada"] > 0:
            rec = recommend_k_levels(fit["alfa_ms_por_chamada"], fit["g_ms_por_byte"], sizes_grid)
            print(f"  tamanho de chunk na virada overhead<->banda = "
                  f"{format_bytes(rec['crossover_chunk_bytes'])} "
                  f"({rec['crossover_chunk_bytes']:.0f} bytes)")
            print(f"  maior K em potência de 2 que divide toda a grade = "
                  f"{rec['max_k_pow2_valido_para_grade']}")
            print("  candidatos de K (potências de 2): faixa de chunk resultante na "
                  "grade de tamanhos e quantos tamanhos caem em cada regime:")
            melhores_informativos = []
            for candidate in rec["candidatos"]:
                chunks = candidate["chunks"]
                if not chunks:
                    continue
                chunk_sizes = [c["chunk_bytes"] for c in chunks]
                counts: dict[str, int] = {}
                for c in chunks:
                    counts[c["regime"]] = counts.get(c["regime"], 0) + 1
                n_informativos = counts.get("perto da virada (mais informativo)", 0)
                melhores_informativos.append((n_informativos, candidate["k"]))
                resumo_regimes = ", ".join(
                    f"{v}x {k}" for k, v in sorted(counts.items(), key=lambda kv: -kv[1])
                )
                print(f"    K={candidate['k']:<5} chunk {format_bytes(min(chunk_sizes)):>10} a "
                      f"{format_bytes(max(chunk_sizes)):>10}  ({resumo_regimes})")
            melhores_informativos.sort(key=lambda item: (-item[0], item[1]))
            top_k = [k for _, k in melhores_informativos[:3] if k != 1]
            sugeridos = sorted({1, *top_k})
            print(f"  >>> sugestão de níveis de K para a grade de tamanhos atual "
                  f"(K=1 como base + os que mais caem perto da virada): {sugeridos}")
            rec["sugestao_k_levels"] = sugeridos
            entry["recomendacao_k"] = rec
        else:
            print("  alfa ou G não ficaram positivos -- não dá para recomendar K "
                  "a partir deste ajuste (ver R^2 e beta0 acima; piloto pode "
                  "precisar de mais repetições ou mais variedade de K/bytes).")

        print()
        results[f"{direction}_{host_memory}"] = entry

    if not results:
        raise SystemExit(
            "\nNenhuma combinação direção/memória teve dados suficientes para ajuste. "
            "Colete um piloto com K variando mais amplamente (ex.: K=1,2,4,8,16,32,64,...) "
            "para 2-3 tamanhos representativos, com repetições suficientes."
        )

    print("Lembrete: alfa e G aqui são MEDIDOS neste piloto, neste hardware -- "
          "não são os mesmos números de nenhum paper (van Werkhoven et al. 2014 "
          "mediu overhead da ordem de poucos microssegundos, mas noutro hardware; "
          "aqui usamos a MESMA FORMA de modelo -- T = alfa*K + G*bytes, fundamentada "
          "em Hockney 1994 e van Werkhoven et al. 2014 -- ajustada aos dados reais do "
          "PCAD). A decisão final dos níveis de K ainda é humana -- este script "
          "informa, não decide sozinho, no mesmo espírito de scripts/dimensionar_n.py.")

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(
                {"piloto_csv": str(args.piloto_csv), "sizes_grid": sizes_grid,
                 "resultados": results},
                indent=2, ensure_ascii=False, default=str,
            ) + "\n",
            encoding="utf-8",
        )
        print(f"\nResultado também escrito em {args.output}")


if __name__ == "__main__":
    main()
