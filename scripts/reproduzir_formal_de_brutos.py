#!/usr/bin/env python3
"""Reproduz a análise da campanha formal a partir dos pacotes brutos por job (biblioteca padrão).

Para cada linha de registro-formal.jsonl: confere o SHA256 do pacote .tar.gz, lê o transfer.csv de
dentro do pacote e confere o SHA256 do CSV; recalcula por job a média e a mediana das N repetições
de cada condição; por host e condição, a média entre jobs, o desvio entre médias de job e h_rel =
t(0,975; J−1)·s/√J/média. Compara com condicoes.csv e mediana-condicoes.csv versionados.
Uso: reproduzir_formal_de_brutos.py --dados <raiz do pacote de dados> --analise <dir com condicoes.csv> --out <dir>
"""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import statistics as st
import sys
import tarfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'analysis'))
import piloto_p20 as p  # noqa: E402


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--dados', type=Path, required=True); a.add_argument('--analise', type=Path, required=True)
    a.add_argument('--out', type=Path, required=True); a = a.parse_args()
    reg = [json.loads(l) for l in (a.dados/'registro-formal.jsonl').read_text().splitlines()]
    cells, bad_archive, bad_csv = {}, [], []
    for e in reg:
        tgz = a.dados/e['archive']
        if hashlib.sha256(tgz.read_bytes()).hexdigest() != e['archive_sha256']:
            bad_archive.append(e['archive']); continue
        with tarfile.open(tgz) as t:
            m = [x for x in t.getmembers() if x.name.endswith('/transfer.csv') and '/campaigns/' in x.name]
            data = t.extractfile(m[0]).read()
        if hashlib.sha256(data).hexdigest() != e['csv_sha256']:
            bad_csv.append(e['archive'])
        job = {}
        for r in csv.DictReader(io.StringIO(data.decode())):
            job.setdefault((int(r['bytes']), r['host_memory'], r['direction'], int(r['k'])), []).append(float(r['elapsed_ms']))
        for c, v in job.items():
            cells.setdefault((e['node'],) + c, []).append((st.fmean(v), st.median(v)))
    worst = dict(mean_ms=0.0, h_rel=0.0, median_ms=0.0, h_rel_median=0.0); n = 0
    ref = {(r['node'], int(r['bytes']), r['memory'], r['direction'], int(r['k'])): r for r in csv.DictReader(open(a.analise/'condicoes.csv'))}
    refm = {(r['node'], int(r['bytes']), r['memory'], r['direction'], int(r['k'])): r for r in csv.DictReader(open(a.analise/'mediana-condicoes.csv'))}
    for key, v in cells.items():
        J = len(v); means = [x[0] for x in v]; meds = [x[1] for x in v]
        m, s = st.fmean(means), st.stdev(means); mm, sm = st.fmean(meds), st.stdev(meds)
        h, hm = p.tq(J - 1) * s / math.sqrt(J) / m, p.tq(J - 1) * sm / math.sqrt(J) / mm
        r, rm = ref[key], refm[key]
        for k, got, exp in (('mean_ms', m, float(r['mean_ms'])), ('h_rel', h, float(r['h_rel'])),
                            ('median_ms', mm, float(rm['mean_of_job_medians_ms'])), ('h_rel_median', hm, float(rm['h_rel_median']))):
            worst[k] = max(worst[k], abs(got - exp) / abs(exp)); n += 1
    ok = not bad_archive and not bad_csv and len(cells) == len(ref) == 1760 and max(worst.values()) < 1e-9
    result = dict(status='PASS' if ok else 'FAIL', jobs=len(reg), archives_bad=bad_archive, csv_bad=bad_csv,
                  cells=len(cells), compared_values=n, max_relative_difference=worst,
                  scope='Reprodução das médias, medianas e h_rel da campanha formal a partir dos 442 pacotes brutos')
    a.out.mkdir(parents=True, exist_ok=True); (a.out/'validation-dados.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps(result, ensure_ascii=False)); raise SystemExit(0 if ok else 1)


if __name__ == '__main__':
    main()
