#!/usr/bin/env python3
"""Valida a revisão v3.1-warmup-rounds do benchmark antes de qualquer piloto ou campanha.

Entrada: uma pasta com as saídas de três execuções no mesmo nó e com a mesma semente:
  old.csv / old.err   binário anterior (fonte do Git, HEAD);
  r0.csv  / r0.err    binário novo com --warmup-rounds 0;
  rR.csv  / rR.err    binário novo com --warmup-rounds R e --warmup-out w.csv.
Critérios (todos precisam passar):
  1. R=0 reproduz o binário anterior: mesmas linhas e colunas, menos o tempo (elapsed_ms, GBps), e o stderr só ganha
     as 3 linhas novas de metadados.
  2. Com R>0 a ordem formal (condição por repetição e posição) é a mesma de R=0.
  3. O CSV formal não tem nenhuma linha de aquecimento (repetição <= 0).
  4. w.csv tem R*C linhas, repetições 1-R..0, cada rodada cobre as C condições, integridade PASS.
  5. A ordem do aquecimento vem de um gerador separado (difere da 1ª repetição formal).
"""
import csv
import sys
from pathlib import Path

TIME_COLS = {"elapsed_ms", "GBps"}
NEW_ERR = ("warmup_rounds=", "warmup_rounds_semantics=", "protocol_revision=", "warmup_rounds_completed=", "device_selection=")


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def key(r):
    return (r["host_memory"], r["bytes"], r["k"], r["direction"])


def order(rs, rep):
    return [key(r) for r in sorted((r for r in rs if r["repetition"] == rep), key=lambda r: int(r["condition_order"]))]


def main():
    d = Path(sys.argv[1]); R = int(sys.argv[2])
    old, r0, rR, w = rows(d / "old.csv"), rows(d / "r0.csv"), rows(d / "rR.csv"), rows(d / "w.csv")
    strip = lambda rs: [{k: v for k, v in r.items() if k not in TIME_COLS} for r in rs]
    err = lambda p: [l for l in (d / p).read_text().splitlines() if not l.startswith(NEW_ERR)]
    C = len({key(r) for r in r0})
    reps = sorted({r["repetition"] for r in r0}, key=int)
    checks = {
        "1_R0_igual_ao_binario_anterior_csv": strip(old) == strip(r0),
        "1_R0_igual_ao_binario_anterior_stderr": err("old.err") == err("r0.err"),
        "2_ordem_formal_igual_com_R": all(order(r0, p) == order(rR, p) for p in reps) and len(r0) == len(rR),
        "3_formal_sem_aquecimento": all(int(r["repetition"]) >= 1 for r in rR),
        "4_aquecimento_completo": len(w) == R * C
            and sorted({r["repetition"] for r in w}, key=int) == [str(n) for n in range(1 - R, 1)]
            and all(len({key(r) for r in w if r["repetition"] == str(n)}) == C for n in range(1 - R, 1))
            and all(r["integrity_status"] == "PASS" and r["operation_status"] == "OK" for r in w + rR),
        "5_aquecimento_com_gerador_proprio": order(w, str(1 - R)) != order(rR, "1"),
    }
    for name, ok in checks.items():
        print(("PASS " if ok else "FAIL ") + name)
    print(f"C={C} N={len(reps)} R={R} linhas_formais={len(rR)} linhas_aquecimento={len(w)}")
    ok = all(checks.values())
    print("VALIDACAO_AQUECIMENTO_OK" if ok else "VALIDACAO_AQUECIMENTO_FALHOU")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
