"""Prepara pacote candidato da Etapa 2; não submete ao Moodle."""
import argparse,datetime,json,shutil,tarfile,hashlib,subprocess
from pathlib import Path
from fluxo_etapa2 import sha
p=argparse.ArgumentParser();p.add_argument('--analysis',type=Path,required=True);p.add_argument('--out',type=Path);p.add_argument('--queue-state',type=Path);a=p.parse_args()
root=Path(__file__).resolve().parents[1]
snapshot_dir=root/'docs/scientific-validation-20261025'
queue_candidates=[*snapshot_dir.glob('calibration-state-*.json'),*snapshot_dir.glob('uniform-coverage-live-audit-*.json')]
queue_state_path=a.queue_state or max(queue_candidates,key=lambda path:json.loads(path.read_text()).get('observed_utc',''))
if not queue_state_path.is_absolute(): queue_state_path=root/queue_state_path
if not queue_state_path.is_file(): raise SystemExit(f'Fotografia de fila ausente: {queue_state_path}')
raw_queue_evidence=json.loads(queue_state_path.read_text())
if 'completed_first_block' in raw_queue_evidence:
 live=raw_queue_evidence['live_scheduler_check']
 draco=live['draco3']
 previous_path=max(snapshot_dir.glob('calibration-state-*.json'),key=lambda path:json.loads(path.read_text()).get('observed_utc',''))
 previous=json.loads(previous_path.read_text())
 previous_review=previous.get('review_job') or {'job_id':'833015',**previous.get('jobs',{}).get('833015',{})}
 queue_evidence={
  'observed_utc':raw_queue_evidence['observed_utc'],
  'queue_observed_utc':live['command_time_utc'],
  'status_method_description':f"consulta Slurm somente leitura em {live['command_time_utc']}",
  'complete_pairs':[{'node':item['node'],'job_id':item['job_id'],'state':'COMPLETED'} for item in raw_queue_evidence['completed_first_block']],
  'active_queue':[
   {'job_id':'833051','state':'PENDING','reason':'PartitionAccess','node':'draco3'},
   {'job_id':'833052','state':'PENDING','reason':'Dependency','node':'draco3'},
  ],
  'controller':{'job_id':'833011','state':'TIMEOUT','elapsed_at_query':'1-00:00:11 on draco4'},
  'review_job':{'job_id':'833015','state':previous_review.get('state','sem estado'),'reason':previous_review.get('reason',previous_review.get('cause','sem motivo')),'observed_utc':previous['observed_utc']},
  'draco3_collection_job':{'job_id':'833051','state':'PENDING','reason':draco['dedicated_partition_job_833051'],'node':'draco3'},
  'tupi4':f"{previous.get('tupi4','Tupi4 concluído no estado anterior documentado.')} Status registrado em {previous['observed_utc']}; não reconsultado no snapshot atual.",
  'queue_schema':'uniform-coverage-live-audit',
 }
else:
 queue_evidence=raw_queue_evidence
def git(*args):
 return subprocess.run(['git','-C',str(root),*args],check=True,capture_output=True,text=True).stdout.strip()
source_changes=git('status','--porcelain','--untracked-files=all')
if source_changes:
 raise SystemExit('A preparação exige árvore Git limpa; registre ou remova alterações locais antes de gerar o pacote.')
source_commit=git('rev-parse','HEAD')
source_branch=git('branch','--show-current')
out=(a.out or root.parent/'entregas'/('CMP223-Etapa2-candidata-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))).resolve();out.mkdir(parents=True,exist_ok=False)
analysis_root=a.analysis.resolve()
state=json.loads((analysis_root/'status.json').read_text())
if state.get('status')!='EXPLORATORY_BETWEEN_JOBS_COMPLETE_REVIEW_PENDING' or state.get('formal') is not False:
 raise SystemExit('A análise suplementar precisa estar explicitamente exploratória e sem aprovação formal.')
provenance_path=analysis_root/'provenance.json'
if not provenance_path.is_file(): raise SystemExit('A análise suplementar precisa de provenance.json.')
analysis_provenance=json.loads(provenance_path.read_text())
inputs=analysis_provenance.get('inputs',[])
if len(inputs)!=state.get('jobs') or not inputs: raise SystemExit('Contagem de jobs não confere com a proveniência da análise suplementar.')
for item in inputs:
 campaign=analysis_root/item['campaign']
 if not campaign.is_dir(): raise SystemExit(f"Campanha suplementar ausente: {item['campaign']}")
 if sha(campaign/'transfer.csv')!=item['transfer_sha256'] or sha(campaign/'manifest.json')!=item['manifest_sha256']:
  raise SystemExit(f"Hash de entrada não confere: {item['campaign']}")
tracked = subprocess.run(['git','-C',str(root),'ls-files','-z'],check=True,capture_output=True).stdout.split(bytes([0]))
for entry in tracked:
 if not entry: continue
 relative = Path(entry.decode('utf-8'))
 source = root/relative
 if source.is_file() and not source.is_symlink():
  target = out/relative
  target.parent.mkdir(parents=True,exist_ok=True)
  shutil.copy2(source,target)
 
shutil.copytree(a.analysis,out/'pilot-analysis',ignore=shutil.ignore_patterns('__pycache__','*.pyc','package-checksums.sha256'))
(out/'docs/PENDENCIAS-ETAPA2.json').write_text(json.dumps({**json.loads((out/'docs/PENDENCIAS-ETAPA2.json').read_text()),'items':[
 {**item,'status':'STAGE2_CANDIDATE_GENERATED_VALIDATION_PENDING','acceptance':'Pacote candidato à entrega da Etapa 2 criado deste commit limpo; validação independente de extração e hashes ainda será registrada. Não enviado ao Moodle.'} if item['id']=='final-bundle' else item
 for item in json.loads((out/'docs/PENDENCIAS-ETAPA2.json').read_text())['items']
]},indent=2,ensure_ascii=False)+'\n')
index_path=out/'docs/INDICE-ETAPA2.md'
index_lines=index_path.read_text().splitlines()
index_lines.insert(3, f"Esta cópia reproduz o commit `{source_commit}` da branch `{source_branch}` e inclui a análise suplementar auditada. É uma preparação revisável, não uma entrega final; veja `README.md` e `bundle-source.json`. Nenhum arquivo foi enviado ao Moodle.")
index_path.write_text('\n'.join(index_lines)+'\n')
(out/'bundle-source.json').write_text(json.dumps({
 'source_branch':source_branch,'source_commit':source_commit,'source_tree_clean':True,
 'tracked_project_files':len([x for x in tracked if x]),'analysis_status':state['status'],
 'analysis_jobs':state['jobs'],'analysis_provenance_sha256':sha(provenance_path),
 'presentation_sha256':sha(root/'presentation/etapa2/CMP223-Etapa2-Parcial.pptx'),
 'calibration_observed_utc':queue_evidence['observed_utc']
},indent=2)+'\n')
complete_nodes=', '.join(item['node'] for item in queue_evidence['complete_pairs'])
node_by_job={'833023':'Poti2','833024':'Poti2 análise','833051':'Draco3','833052':'Draco3 análise','833110':'Tupi4','833111':'Tupi4 análise','833015':'revisão científica'}
if 'active_queue' in queue_evidence:
 active_queue=queue_evidence.get('active_queue',[])
else:
 active_queue=[]
 for job_id, details in queue_evidence.get('jobs',{}).items():
  if details.get('state') in {'PENDING','RUNNING'}:
   active_queue.append({'job_id':job_id,**details})
pending= [item for item in active_queue if item.get('state')=='PENDING']
running= [item for item in active_queue if item.get('state')=='RUNNING']
resource_jobs=', '.join(f"{item['job_id']} ({item.get('node') or node_by_job.get(item['job_id'], 'nó não informado')})" for item in pending if item.get('reason')=='Resources') or 'nenhum'
partition_jobs=', '.join(f"{item['job_id']} ({item.get('node') or node_by_job.get(item['job_id'], 'nó não informado')})" for item in pending if item.get('reason')=='PartitionAccess') or 'nenhum'
dependency_jobs=', '.join(f"{item['job_id']} ({item.get('node') or node_by_job.get(item['job_id'], 'nó não informado')})" for item in pending if item.get('reason')=='Dependency') or 'nenhum'
pending_nodes=f"aguardavam recursos: {resource_jobs}; associação de partição: {partition_jobs}; dependências: {dependency_jobs}"
running_jobs=', '.join(f"{item['job_id']} ({item.get('node') or 'nó não informado'}, {item.get('elapsed', 'tempo não informado')})" for item in running) or 'nenhum'
jobs=queue_evidence.get('jobs',{})
controller=queue_evidence.get('controller') or {'job_id':'833011',**jobs.get('833011',{})}
review=queue_evidence.get('review_job') or {'job_id':'833015',**jobs.get('833015',{})}
draco3=queue_evidence.get('draco3_collection_job') or {'job_id':'833051',**jobs.get('833051',{})}
if controller.get('state')=='RUNNING':
 controller_summary=f"controlador {controller.get('job_id', '833011')} continua RUNNING em {controller.get('node', 'nó não informado')} há {controller.get('elapsed_at_query', controller.get('elapsed', 'tempo não informado'))}"
else:
 controller_summary=f"controlador {controller.get('job_id', '833011')} encerrou como {controller.get('state', 'sem estado')} após {controller.get('elapsed_at_query', controller.get('elapsed', 'tempo não informado'))}"
review_timestamp=f" (snapshot {review['observed_utc']})" if review.get('observed_utc') else ''
review_summary=f"revisão {review.get('job_id', '833015')} está {review.get('state', 'sem estado')}{review_timestamp}; causa: {review.get('cause', review.get('reason', 'dependência pendente'))}"
if draco3 and draco3.get('reason'):
 draco3_summary=f"Draco3 {draco3.get('job_id', '833051')} está PENDING por restrição de associação de grupo à partição `draco` ({draco3['reason']})."
else:
 draco3_summary='Draco3 sem entrada específica neste snapshot.'
tupi4_state=queue_evidence.get('tupi4') or jobs.get('833110')
if tupi4_state:
 if isinstance(tupi4_state,dict):
  tupi4=f"Tupi4 {tupi4_state.get('job_id','833110')} está {tupi4_state.get('state','sem estado')} ({tupi4_state.get('reason','motivo não informado')})."
 else:
  tupi4=f"Estado de Tupi4: {tupi4_state}"
else:
 tupi4='Tupi4 não consta na fila/índice operacional consultados.'
status_time=queue_evidence.get('observed_utc', 'horário não informado')
queue_time=queue_evidence.get('queue_observed_utc', status_time)
status_method=queue_evidence.get('status_method_description',
 f"fotografia Slurm somente leitura de {queue_time}")
if queue_evidence.get('queue_schema')=='uniform-coverage-live-audit':
 completion_summary=f"{len(queue_evidence['complete_pairs'])} coletas do primeiro bloco ({complete_nodes}) constam concluídas; o snapshot registra verificações técnicas, sem validar inferências."
else:
 completion_summary=f"{len(queue_evidence['complete_pairs'])} pares ({complete_nodes}) estão tecnicamente completos com código 0:0 e fora da base revisada."
(out/'README.md').write_text(f'''# CMP223 — Etapa 2 parcial: pacote candidato à entrega

**Estado:** pacote candidato à entrega da Etapa 2, não submetido. A atividade “Etapa 2: Parcial” tem prazo confirmado no Moodle para 08/11/2026 às 23h59. O grupo ainda deve revisar a interpretação e ensaiar; nenhum arquivo foi enviado ao Moodle.

A base científica revisada contém 20 jobs e 89.600 medições em oito nós físicos. A Etapa 1 e o inventário completo do PCAD identificam onze configurações host/GPU e nove modelos físicos distintos; Lunaris e Sirius têm RX 7900 XT. O manifesto de uma campanha Sirius registra o rótulo genérico `AMD Radeon Graphics`, limitação daquele campo, sem acrescentar outro modelo. Há uma bateria técnica B/M/D/K conhecida para cada um dos nove modelos, mas isso não equivale à campanha formal dimensionada. Nenhum dos seis nós com J=3 atinge semi-amplitude relativa de 5% em todas as 160 condições. A campanha formal continua não aprovada.

No estado mais recente consultado por {status_method}, {completion_summary} Último estado da fila: em execução: {running_jobs}; {pending_nodes}. O {controller_summary}; a {review_summary}. {draco3_summary} {tupi4} Evidência: `{queue_state_path.relative_to(root)}`. O estado de fila é temporal, e `COMPLETED` não valida dados ou inferências.

O deck tem 9 slides ativos para fala de 12 minutos. N=30 significa 30 repetições por condição dentro de cada job; as 160 condições dão 4.800 tempos/job. J=1 na calibração significa um job por host, não 30 jobs independentes. O plano antigo de dez jobs por onze configurações (110 jobs) está supersedido e não é requisito da Etapa 2. Os gráficos H2D/D2H mostram B=256 MiB, K=1 nos seis nós da base revisada com J=3/N=30, sem intervalos de confiança. O slide 6 mostra a razão pinned/pageable por volume e direção na calibração separada, com J=1 por nó; descreve um padrão e não estima variação entre jobs. O PDF `histograms.pdf` tem dez páginas e 16 painéis por volume, de uma campanha Tupi4/J=1. Seus histogramas usam oito classes e escalas próprias: servem para examinar distribuições por condição, sem comparar alturas entre painéis ou inferir causas. O slide de proveniência classifica explicitamente o job Slurm 833139 como reexecução de uma análise para uma campanha Tupi4, sem afirmar reprodução física ou do estudo inteiro. Para cada versão, conferir o hash do deck e seu registro de validação/inspeção; resultados de outra versão não se transferem. O grupo ainda deve revisar a redação e ensaiar. As notas e `docs/uso-de-ia.md` detalham dados, método, critérios e uso assistido.

Os dez pares de calibração auditados ficam em `campaigns/pcad-tupi4-job833110_20261025T171018Z/`, `campaigns/pcad-poti2-job833023_20261025T155942Z/` e `manuscript/evidence/calibration-20261025/`: 48.000 tempos em 160 condições × N=30 por nó, após excluir cinco warm-ups por condição. O resultado é exploratório e separado da base principal; J=1 por nó. Os pós-checks H2D passaram no nível de job em 10/10, enquanto o CSV conserva `NOT_DIRECTLY_CHECKED` por linha quando gravado antes do `memcmp`; D2H tem `PASS` por linha. O diagnóstico temporal é descritivo e não prova ausência de deriva ou independência. Poti2 executou HEAD `e545484` com árvore suja e 141 caminhos não rastreados; Tupi4 executou HEAD `2f3ca52` com árvore suja e 145 caminhos não rastreados. Snapshots integrais e hashes estão preservados; o commit isolado não basta como proveniência. A confirmação do autor e o ensaio continuam pendentes. A calibração suplementar agora tem dez nós/J=1, mas permanece fora da base revisada de 20 jobs.

O job Slurm 833139 rodou na partição `shared`, nó computacional `draco4`, com CPU e sem benchmark GPU. Reexecutou `analysis/etapa2.R` e `analysis/etapa2.Rmd` para uma campanha Tupi4 no runtime Guix/R e produziu HTML/figuras hashados. É evidência de reexecução analítica parcial, não reprodução integral do estudo nem repetição física. O recibo e `SHA256SUMS` ficam em `manuscript/evidence/rmarkdown-render-20261025-job833139/`.

Todos os arquivos rastreados pelo commit Git de origem estão incluídos, junto com a análise suplementar de seis jobs. Essa análise foi incluída somente após conferir os hashes de transfer.csv e manifest.json contra sua proveniência; é um recorte exploratório separado da base de 20 jobs. Arquivos ignorados/não rastreados, resíduos e o runtime Guix externo de aproximadamente 479 MiB não são incluídos. O descriptor e os hashes do ambiente permanecem no projeto. Isso é uma preparação completa do conteúdo versionado, não um arquivo integral de todo o estado operacional externo.

## Ler

- `manuscript/etapa2-parcial.md`: método, resultados preliminares, limitações e interpretação integrada.
- `docs/ADERENCIA-AULAS-LUCAS.md`: mapa de tópicos consultados no Moodle para evidências do projeto, sem declarar todas as atividades concluídas.
- `docs/REVISAO-CIENTIFICA-2026-10-24.md`: revisão de precisão, distribuição, modelos e controles da base de 20 jobs.
- `docs/AUDITORIA-JANELA-MEDIDA-BASE-ETAPA2-2026-10-25.md`: auditoria da janela nos seis jobs mais antigos, incluindo seus limites de proveniência.
- `docs/CADERNO-CIENTIFICO-2026-10-24.md`: pergunta, evidência, decisões e registros operacionais.
- `analysis/etapa2.Rmd`: caderno computacional por bateria; uma renderização Tupi4 já foi feita em Slurm/Guix e tem recibo. A reprodução local continua exigindo o runtime externo descrito.
- `docs/REPRODUTIBILIDADE-ETAPA2.md`: interpretação segundo a Aula 13, evidência alcançada e fronteiras da afirmação.
- `pilot-analysis/analysis/RESULTADOS-GERADOS.md`: tabelas do recorte exploratório suplementar de seis jobs; não é a base revisada de 20 jobs.
- `pilot-analysis/analysis/*between-jobs.png`: figuras desse mesmo recorte (K=1; todos os K nos CSVs/modelos).
- `campaigns/pcad-poti2-job833023_20261025T155942Z/`, `campaigns/pcad-tupi4-job833110_20261025T171018Z/` e `manuscript/evidence/calibration-20261025/`: bruto, auditoria, proveniência, tabelas derivadas e hashes dos dez pares; não misturar aos seis jobs suplementares nem à base revisada.
- `presentation/etapa2/CMP223-Etapa2-Parcial.pptx`: apresentação de 9 slides; a sequência e os pontos que receberam inspeção visual estão registrados.
- `presentation/etapa2/CMP223-Etapa2-fonte.pptx`: fonte editável de 12 slides usada para reconstrução; comando reproduzível em `presentation/etapa2/README.md`.
- `presentation/etapa2/dados-graficos.json`: dados e hash da fonte dos gráficos; atualizar com `scripts/preparar_dados_slides.py`.
- `scripts/atualizar_apresentacao_etapa2.py`: atualiza textos/caches OOXML, renderiza os gráficos em PNG e acrescenta a declaração de IA; dependência fixada em `presentation/etapa2/requirements-deck.txt`.
- `pilot-analysis/provenance.json` e `campaign-index.csv`: jobs/campanhas suplementares e arquivos de origem.
- `bundle-source.json`: branch/commit, número de arquivos rastreados e hashes da apresentação/análise incluídas.

## Rubrica da Etapa 2 (Projeto.pdf, seções 3 e 3.1)

| Critério | Peso | Evidência no pacote | Situação |
|---|---:|---|---|
| Ambiente de teste/simulação | 1 | Seção 2 do manuscrito e inventários por execução | Descrito com limites |
| Resultados preliminares com gráficos/tabelas | 2 | Base revisada, precisão por nó, gráficos dos seis nós J=3 | Dados exploratórios; sem IC nas barras |
| Dificuldades e soluções | 1 | Seção 5, falhas preservadas e correções testadas | Causas não demonstradas ficam como limites |
| Reprodutibilidade | 2 | Código, dados rastreados, cadernos, proveniência e hashes | Runtime externo e repetição física permanecem dependências |
| Desenho experimental | 2 | Fatorial B×M×D×K, randomização, N/J, blocos e guardas formais | Calibração separada; campanha formal não aprovada |
| Programação literal | 2 | RMarkdown, análise por código e interpretação no manuscrito | Renderização do caderno exige runtime R descrito |
| Boas práticas de controle experimental | 2 | Duas fases, logs, snapshots, falhas e limites | Observação não equivale a controle total |
| Ferramentas de ciência de dados | 2 | R, tidy data, dplyr/readr e ggplot2 | Aplicação registrada; conclusões seguem exploratórias |
| Qualidade da apresentação | 2 | PPTX de 9 slides para 12 minutos; gráficos H2D/D2H, calibração separada e declaração de IA | Revisão do autor, ensaio e exposição pendentes |
| Opinião geral sobre progresso/validação | 4 | Evidências, decisões, incertezas e pendências explícitas | Depende do autor e da avaliação docente |

O Projeto.pdf exige declaração transparente de uso de IA no relatório e na apresentação. A declaração está em `docs/uso-de-ia.md`, no manuscrito e no slide 9 com notas. A revisão humana final é explicitamente pendente.

## Reconstruir somente a análise incluída

Requisitos externos para reproduzir a análise complementar: Python3 e Rscript com R base. Nenhuma GPU, acesso PCAD, pacote R adicional ou instalação automática é necessária para essa reprodução. A versão usada consta de pilot-analysis/analysis/R-session.txt. Para regenerar o PPTX e seus gráficos, use adicionalmente Matplotlib 3.9.4, conforme `presentation/etapa2/requirements-deck.txt`. Na raiz extraída:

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
report={'folder':str(out),'archive':str(archive),'sha256':sha(archive),'files':len(files),'source_branch':source_branch,'source_commit':source_commit,'status':'STAGE2_CANDIDATE_NOT_SUBMITTED'}
(out.parent/'ultima-preparacao.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
