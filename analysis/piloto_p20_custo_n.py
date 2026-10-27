"""Custo em horas Slurm de J(N) por plataforma, a partir da saída de analysis/piloto_p20.py.

J(N) usa os componentes de variância por condição: Var(média do job) = σ²_entre + σ²_dentro/N,
pior das 160 condições, com J mínimo de 10 para manter a variância entre jobs estimável.
Custo = J × (custo fixo do job + N × custo de uma repetição da grade). Extrapolação para N > 30.
Uso (na raiz do repositório): python3 analysis/piloto_p20_custo_n.py <diretório da análise>
"""
import csv, json, sys, math
sys.path.insert(0, "analysis"); import piloto_p20 as p
A = sys.argv[1]; rows = list(csv.DictReader(open(A + "/condicoes.csv")))
res = {d["node"]: d for d in json.load(open(A + "/resumo.json"))["platforms"] if "J_needed_worst" in d}
JMIN = 10
for node, d in sorted(res.items()):
    rs = [r for r in rows if r["node"] == node]; out = []
    for N in (30, 50, 100, 150, 200):
        J = max(max(p.j_needed(math.sqrt(float(r["var_between_ms2"]) + float(r["var_within_ms2"]) / N) / float(r["mean_ms"])) for r in rs), JMIN)
        h = J * (d["cost_job_fixed_seconds"] + N * d["cost_rep_seconds"]) / 3600
        out.append("N%d:J%d/%.1fh" % (N, J, h))
    print("%-8s J_feito=%2d " % (node, d["J"]) + " ".join(out))
