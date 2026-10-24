"""Prepara pacote revisável local; não submete ao Moodle nem representa entrega final."""
import argparse,datetime,json,shutil,tarfile,hashlib
from pathlib import Path
from fluxo_etapa2 import sha
p=argparse.ArgumentParser();p.add_argument('--analysis',type=Path,required=True);p.add_argument('--out',type=Path);a=p.parse_args()
root=Path(__file__).resolve().parents[1];out=(a.out or root.parent/'entregas'/('CMP223-Etapa2-preparacao-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))).resolve();out.mkdir(parents=True,exist_ok=False)
state=json.loads((a.analysis/'status.json').read_text());assert state['status']=='EXPLORATORY_BETWEEN_JOBS_COMPLETE_REVIEW_PENDING'
for directory in ('benchmark','pcad','scripts','analysis','reproducibility','workflow','docs','manuscript','presentation'):
 shutil.copytree(root/directory,out/directory,ignore=shutil.ignore_patterns('__pycache__','*.pyc','.DS_Store'))
shutil.copytree(a.analysis,out/'pilot-analysis',ignore=shutil.ignore_patterns('__pycache__','*.pyc','package-checksums.sha256'))
(out/'README.md').write_text('''# CMP223 — preparação da Etapa 2

Versão revisável, não entrega final. Contém texto de trabalho, fontes, seis jobs validados da análise entre execuções e nove campanhas selecionadas para a tabela de ambientes (com sobreposição), análise entre jobs, figuras, logs e instruções. Inclui a apresentação preliminar em presentation/etapa2/, com fonte dos dados e referência da Etapa 1. Não libera campanha formal nem foi enviada ao Moodle.

## Ler

- manuscript/etapa2-parcial.md: texto metodológico e discussão preliminar.
- pilot-analysis/analysis/RESULTADOS-GERADOS.md: tabelas geradas dos seis jobs.
- pilot-analysis/analysis/*between-jobs.png: figuras dos pilotos (K=1; todos os K nos CSVs/modelos).
- docs/CONTROLES-E-LIMITES-PCAD.md e FECHAMENTO-PREFORMAL-2026-10-17.md: controles/pendências.
- pilot-analysis/provenance.json e campaign-index.csv: jobs/campanhas/arquivos de origem.

## Reconstruir somente a análise incluída

Requisitos externos: Python3 e Rscript com R base. Nenhuma GPU, acesso PCAD, pacote R adicional ou instalação automática é necessária para esta análise complementar. A versão usada consta de pilot-analysis/analysis/R-session.txt. Na raiz extraída:

    python3 scripts/reproduzir_analise_parcial.py --rscript /caminho/para/Rscript

O comando verifica todos os arquivos listados por hash, valida as campanhas incluídas, reexecuta o R, gera tabelas/figuras/logs/pacote timestampado e compara as seis tabelas numéricas com a referência. Também reconstrói a descrição dos ambientes incluídos a partir das campanhas incluídas e compara a proveniência. Quando incluída, a sensibilidade dos histogramas/resumos é reexecutada e suas quatro tabelas são comparadas. O planejamento incluído é reconstruído e comparado em duas tabelas. Com --render-report e RMarkdown/knitr/pandoc disponíveis, também gera relatorio-parcial.html, cuja revisão visual é separada do teste numérico. Não altera entradas nem sobrescreve saídas antigas. Comparação numérica: tolerâncias relativa1e-10/absoluta1e-12; sem promessa de figuras byte-idênticas entre versões. A referência numérica inicial foi local no Mac; validações no Guix estão identificadas por versão e job nas provas incluídas. Isso não promete reprodução física das coletas.

## Validação desta análise no Guix

Roteiro em docs/VALIDACAO-PARCIAL-GUIX-PREPARADA.md e scripts/validar_parcial_em_guix.py. Exige alocação Slurm e descriptor fixado por hash. Provas incluídas em reproducibility/evidence-archives identificam exatamente as versões testadas; a execução atual deve gerar sua própria comparação e logs. O relatório HTML incluído identifica o bundle de origem no render-provenance.json.

## Coleta física e análise principal

Exigem conta/partição autorizada, alocação Slurm exclusiva confirmada, GPU/runtime/compilador compatíveis e controles aprovados. Seguir docs/REPRODUCAO-FLUXO-GUIX.md e planos workflow/. Não usar este roteiro local para rodar benchmark no frontend. Campanha formal exige decisão científica aprovada, por hash e compatível com o nó/N/J/warmup.

A rota principal R/Tidyverse/ggplot2/RMarkdown requer ambiente descrito e não é instalada implicitamente. Runtime Guix de análise é distribuído separadamente, uma cópia para todas as baterias: archiveSHA25680c1f349a932599d2fc5ece190ffece6e3935a2b6201b048ab027cb174027c46. Kernel, drivers e hardware não são encapsulados. Esta preparação não contém esse arquivo de aproximadamente479MiB, nem todos os pacotes históricos do projeto. Não chamá-la de arquivo integral da campanha.

## Proveniência e limites

bundle-checksums.sha256 cobre os arquivos de entrada e referências incluídos. O SHA256 externo verifica o tar.gz. A cadeia de hashes detecta alterações em relação à referência guardada; não é assinatura ou prova de autoria. Outras evidências históricas continuam identificadas pelos RUNs no diário. Pilotos não serão misturados a dados formais. Não publicar IC intrajob como replicação entre jobs.
''')
files=sorted(x for x in out.rglob('*') if x.is_file())
(out/'bundle-checksums.sha256').write_text(''.join(f'{sha(x)}  {x.relative_to(out)}\n' for x in files))
archive=out.with_suffix('.tar.gz')
with tarfile.open(archive,'w:gz') as t:t.add(out,arcname=out.name)
Path(str(archive)+'.sha256').write_text(sha(archive)+'  '+archive.name+'\n')
report={'folder':str(out),'archive':str(archive),'sha256':sha(archive),'files':len(files),'status':'PREPARATION_NOT_FINAL'}
(out.parent/'ultima-preparacao.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
