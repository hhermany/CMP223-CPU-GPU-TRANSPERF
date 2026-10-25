"""Prepara pacote revisável local; não submete ao Moodle nem representa entrega final."""
import argparse,datetime,json,shutil,tarfile,hashlib,subprocess
from pathlib import Path
from fluxo_etapa2 import sha
p=argparse.ArgumentParser();p.add_argument('--analysis',type=Path,required=True);p.add_argument('--out',type=Path);a=p.parse_args()
root=Path(__file__).resolve().parents[1]
def git(*args):
 return subprocess.run(['git','-C',str(root),*args],check=True,capture_output=True,text=True).stdout.strip()
source_changes=git('status','--porcelain','--untracked-files=all')
if source_changes:
 raise SystemExit('A preparação exige árvore Git limpa; registre ou remova alterações locais antes de gerar o pacote.')
source_commit=git('rev-parse','HEAD')
source_branch=git('branch','--show-current')
out=(a.out or root.parent/'entregas'/('CMP223-Etapa2-preparacao-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))).resolve();out.mkdir(parents=True,exist_ok=False)
state=json.loads((a.analysis/'status.json').read_text());assert state['status']=='EXPLORATORY_BETWEEN_JOBS_COMPLETE_REVIEW_PENDING'
selected = {'benchmark','pcad','scripts','analysis','reproducibility','workflow','docs','manuscript','presentation'}
tracked = subprocess.run(['git','-C',str(root),'ls-files','-z'],check=True,capture_output=True).stdout.split(bytes([0]))
for entry in tracked:
 if not entry: continue
 relative = Path(entry.decode('utf-8'))
 if not relative.parts or relative.parts[0] not in selected: continue
 source = root/relative
 if source.is_file() and not source.is_symlink():
  target = out/relative
  target.parent.mkdir(parents=True,exist_ok=True)
  shutil.copy2(source,target)
 
shutil.copytree(a.analysis,out/'pilot-analysis',ignore=shutil.ignore_patterns('__pycache__','*.pyc','package-checksums.sha256'))
(out/'bundle-source.json').write_text(json.dumps({'source_branch':source_branch,'source_commit':source_commit,'source_tree_clean':True,'analysis_status':state['status'],'analysis_jobs':state['jobs'],'analysis_provenance_sha256':sha(a.analysis/'provenance.json')},indent=2)+'\n')
(out/'README.md').write_text('''# CMP223 — preparação da Etapa 2

Versão revisável e incompleta, não entrega final. No Moodle, o prazo de “Etapa 2: Parcial” foi confirmado em 24/10/2026 para 08/11/2026 às 23h59; a atividade ainda constava sem envio. O relatório incorpora a revisão científica de 20 jobs, 89.600 medições em oito nós e inventário de 11/11 famílias. Na fotografia somente leitura de 25/10/2026 às 00:38 UTC, sete pares do primeiro bloco de calibração estavam completos tecnicamente, mas ainda aguardavam revisão científica. Beagle e Blaise passaram na validação automática (4.800 linhas, 160 condições, N=30) e nos checksums; esses novos resultados continuam fora da base revisada de 20 jobs. Poti2, Draco3 e Grace2 permaneciam pendentes, o controlador ainda rodava e Tupi4 não constava no índice operacional. Ver `docs/scientific-validation-20261025/calibration-state-20261025T003845Z.json`. A apresentação em presentation/etapa2/ continua desatualizada, com gráficos antigos de dois nós. Arquivos do repositório são copiados apenas se rastreados pelo Git; artefatos operacionais entram somente pelo caminho explícito --analysis. Não libera campanha formal, não envia nada ao Moodle e exige revisão humana.

## Ler

- manuscript/etapa2-parcial.md: texto metodológico e discussão preliminar.
- pilot-analysis/analysis/RESULTADOS-GERADOS.md: tabelas do recorte exploratório suplementar de seis jobs fornecido em --analysis; não é a base revisada de 20 jobs.
- pilot-analysis/analysis/*between-jobs.png: figuras desse mesmo recorte (K=1; todos os K nos CSVs/modelos).
- docs/CONTROLES-E-LIMITES-PCAD.md e FECHAMENTO-PREFORMAL-2026-10-17.md: controles/pendências.
- docs/REVISAO-CIENTIFICA-2026-10-24.md: revisão independente, cobertura e precisão da base de 20 jobs.
- docs/scientific-validation-20261024/calibration-state-20261024T192940Z.json: fotografia da fila e retornos consultados em 24/10.
- presentation/etapa2/roteiro-etapa2-20261024.md: conteúdo revisado para atualizar os slides e declaração de IA, ainda não aplicado ao PPTX.
- presentation/etapa2/dados-graficos.json: barras descritivas atualizadas a partir da base de 20 jobs; o PPTX ainda contém valores antigos.
- pilot-analysis/provenance.json e campaign-index.csv: jobs/campanhas/arquivos de origem.
- bundle-source.json: branch/commit de origem e hashes do insumo suplementar incluído.

## Rubrica da Etapa 2 (Projeto.pdf, seções 3 e 3.1)

| Critério | Peso | Evidência no pacote | Situação |
|---|---:|---|---|
| Ambiente de teste/simulação | 1 | Seção 2 do manuscrito e inventários identificados | Coberto |
| Resultados preliminares com gráficos/tabelas | 2 | Seções 4 e 7, revisão científica e tabelas vinculadas | Coberto por tabelas; gráficos do deck precisam atualização |
| Dificuldades e soluções | 1 | Seção 5 do manuscrito | Coberto |
| Reprodutibilidade | 2 | Seção 6, proveniência, checksums e roteiros de reconstrução | Coberto nos limites descritos |
| Desenho experimental | 2 | Seção 3 e protocolos em workflow/ | Coberto; calibração continua exploratória |
| Programação literal | 2 | Caderno RMarkdown, scripts e interpretação associada | Evidência no repositório |
| Boas práticas de controle experimental | 2 | Seções 2–3 e docs/CONTROLES-E-LIMITES-PCAD.md | Coberto com limites explícitos |
| Ferramentas de ciência de dados | 2 | Seção 6 e scripts de análise | Coberto |
| Qualidade da apresentação | 2 | presentation/etapa2/CMP223-Etapa2-Parcial.pptx | Revisar: gráficos atuais estão desatualizados |
| Opinião geral sobre progresso/validação | 4 | Evidências e pendências deste pacote | Depende de revisão humana e avaliação docente |

O Projeto.pdf também exige declaração transparente do uso de IA no relatório e na apresentação. A seção 6 do manuscrito registra agente, modo de uso, dados fornecidos, método de verificação e partes assistidas; a declaração equivalente ainda precisa ser incorporada aos slides atualizados.

## Reconstruir somente a análise incluída

Requisitos externos: Python3 e Rscript com R base. Nenhuma GPU, acesso PCAD, pacote R adicional ou instalação automática é necessária para esta análise complementar. A versão usada consta de pilot-analysis/analysis/R-session.txt. Na raiz extraída:

    python3 scripts/reproduzir_analise_parcial.py --rscript /caminho/para/Rscript

O comando verifica todos os arquivos listados por hash, valida as campanhas incluídas, reexecuta o R, gera tabelas/figuras/logs/pacote timestampado e compara as seis tabelas numéricas com a referência. Também reconstrói a descrição dos ambientes incluídos a partir das campanhas incluídas e compara a proveniência. Quando incluída, a sensibilidade dos histogramas/resumos é reexecutada e suas quatro tabelas são comparadas. O planejamento incluído é reconstruído e comparado em duas tabelas. Com --render-report e RMarkdown/knitr/pandoc disponíveis, também gera relatorio-parcial.html, cuja revisão visual é separada do teste numérico. Não altera entradas nem sobrescreve saídas antigas. Comparação numérica: tolerâncias relativa 1e-10 e absoluta 1e-12; sem promessa de figuras byte-idênticas entre versões. A referência numérica inicial foi local no Mac; validações no Guix estão identificadas por versão e job nas provas incluídas. Isso não promete reprodução física das coletas.

## Validação desta análise no Guix

Roteiro em docs/VALIDACAO-PARCIAL-GUIX-PREPARADA.md e scripts/validar_parcial_em_guix.py. Exige alocação Slurm e descriptor fixado por hash. Provas incluídas em reproducibility/evidence-archives identificam exatamente as versões testadas; a execução atual deve gerar sua própria comparação e logs. O relatório HTML incluído identifica o bundle de origem no render-provenance.json.

## Coleta física e análise principal

Exigem conta/partição autorizada, alocação Slurm exclusiva confirmada, GPU/runtime/compilador compatíveis e controles aprovados. Seguir docs/REPRODUCAO-FLUXO-GUIX.md e planos workflow/. Não usar este roteiro local para rodar benchmark no frontend. Campanha formal exige decisão científica aprovada, por hash e compatível com o nó/N/J/warmup.

A rota principal R/Tidyverse/ggplot2/RMarkdown requer ambiente descrito e não é instalada implicitamente. Runtime Guix de análise é distribuído separadamente, uma cópia para todas as baterias (SHA-256 `80c1f349a932599d2fc5ece190ffece6e3935a2b6201b048ab027cb174027c46`). Kernel, drivers e hardware não são encapsulados. Esta preparação não contém esse arquivo de aproximadamente 479 MiB, nem todos os pacotes históricos do projeto. Não chamá-la de arquivo integral da campanha.

## Proveniência e limites

bundle-checksums.sha256 cobre os arquivos de entrada e referências incluídos. O SHA256 externo verifica o tar.gz. A cadeia de hashes detecta alterações em relação à referência guardada; não é assinatura ou prova de autoria. Outras evidências históricas continuam identificadas pelos RUNs no diário. Pilotos não serão misturados a dados formais. Não publicar IC intrajob como replicação entre jobs.
''')
files=sorted(x for x in out.rglob('*') if x.is_file())
(out/'bundle-checksums.sha256').write_text(''.join(f'{sha(x)}  {x.relative_to(out)}\n' for x in files))
archive=out.with_suffix('.tar.gz')
with tarfile.open(archive,'w:gz') as t:t.add(out,arcname=out.name)
Path(str(archive)+'.sha256').write_text(sha(archive)+'  '+archive.name+'\n')
report={'folder':str(out),'archive':str(archive),'sha256':sha(archive),'files':len(files),'source_branch':source_branch,'source_commit':source_commit,'status':'PREPARATION_NOT_FINAL'}
(out.parent/'ultima-preparacao.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
