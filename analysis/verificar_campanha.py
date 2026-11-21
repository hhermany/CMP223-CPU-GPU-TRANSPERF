#!/usr/bin/env python3
"""Aplica a verificação das medidas (scripts/verificar_medidas.py) a uma campanha inteira, job a job,
na ordem de execução de cada host, exatamente como o workload faria ao fim de cada job (R2 contra
todos os jobs anteriores do host). Lê os pacotes arquivados; não altera nem apaga nada da campanha.

Uso: verificar_campanha.py <dir-campanha> <saida-dir>
Saídas: verificacao-amostras.csv.gz (todas as medidas em ordem de execução), verificacao-jobs.csv (1 linha por job), verificacao-celulas.csv.gz (1 linha por job × condição),
        verificacao-resumo.json (taxas de rejeição por host e regra).
"""
import csv
import gzip
import io
import json
import sys
import tarfile
import shutil
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from verificar_medidas import verificar, LIMITE_R1, LIMITE_R2, MIN_ANTERIORES, VERSAO  # noqa: E402


def main():
    camp, saida = Path(sys.argv[1]), Path(sys.argv[2]); saida.mkdir(parents=True, exist_ok=True)
    registro = next(camp.glob('registro-*.jsonl'))
    jobs = [json.loads(l) for l in open(registro)]
    jobs = [j for j in jobs if j.get('status') == 'COMPLETO']
    # Cópias temporárias dos transfer.csv ficam na pasta de saída, não em /tmp: no PCAD, o fim de outro job do mesmo
    # usuário no mesmo nó limpa o /tmp (falha vista no teste de cópia limpa, job 839322). Removidas no fim.
    tmp = saida / '_tmp-transfer'; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
    linhas, celulas = [], gzip.open(saida / 'verificacao-celulas.csv.gz', 'wt', newline='')
    amostras = gzip.open(saida / 'verificacao-amostras.csv.gz', 'wt', newline='')
    amostras.write('host,indice,memoria,bytes,direcao,k,repeticao,ordem,sequencia,ms\n')
    wc = None
    for host in sorted({j['node'] for j in jobs}):
        referencia = []
        for j in sorted((j for j in jobs if j['node'] == host), key=lambda j: j['index']):
            t = tarfile.open(camp / j['archive'])
            m = next(x for x in t.getmembers() if x.name.endswith('/transfer.csv'))
            f = tmp / f"{host}-{j['index']}.csv"; f.write_bytes(t.extractfile(m).read())
            v = verificar(f, referencia)
            for r in csv.DictReader(open(f)):
                rep, ordem = int(r['repetition']), int(r['condition_order'])
                amostras.write(f"{host},{j['index']},{r['host_memory']},{r['bytes']},{r['direction']},{r['k']},{rep},{ordem},"
                               f"{(rep - 1) * 160 + ordem},{r['elapsed_ms']}\n")
            base = dict(host=host, indice=j['index'], job=j['slurm_job_id'], inicio=j['started_utc'])
            linhas.append(dict(base, **{k: v[k] for k in ('frac_tendencia', 'frac_dependencia', 'frac_aquecimento',
                          'frac_bimodal', 'taxa_outliers', 'cov_mediano', 'R1_frac', 'R1', 'R2_anteriores', 'R2_frac', 'R2', 'reprovado')}))
            for c in v['condicoes_detalhe']:
                row = dict(base, **c)
                if wc is None:
                    wc = csv.DictWriter(celulas, fieldnames=list(row)); wc.writeheader()
                wc.writerow(row)
            referencia.append(f)  # referência do R2 = todos os jobs anteriores, como no workload
        print(host, sum(1 for l in linhas if l['host'] == host and l['reprovado']), 'reprovados', flush=True)
    celulas.close(); amostras.close()
    shutil.rmtree(tmp)
    with open(saida / 'verificacao-jobs.csv', 'w', newline='') as out:
        w = csv.DictWriter(out, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
    resumo = dict(versao=VERSAO, campanha=str(camp), registro=registro.name, jobs=len(linhas),
                  regras=dict(LIMITE_R1=LIMITE_R1, LIMITE_R2=LIMITE_R2, MIN_ANTERIORES=MIN_ANTERIORES),
                  reprovados=sum(l['reprovado'] for l in linhas), por_R1=sum(l['R1'] for l in linhas),
                  por_R2=sum(l['R2'] for l in linhas),
                  por_host={h: dict(jobs=sum(l['host'] == h for l in linhas),
                                    reprovados=[l['indice'] for l in linhas if l['host'] == h and l['reprovado']])
                            for h in sorted({l['host'] for l in linhas})})
    resumo['taxa_rejeicao'] = resumo['reprovados'] / resumo['jobs']
    (saida / 'verificacao-resumo.json').write_text(json.dumps(resumo, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps({k: v for k, v in resumo.items() if k != 'por_host'}, ensure_ascii=False))


if __name__ == '__main__':
    main()
