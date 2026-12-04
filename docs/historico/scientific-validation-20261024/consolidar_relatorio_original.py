from pathlib import Path
import csv,json,hashlib,shutil
base=Path.cwd(); project=base/'etapa2-preparacao'; data=base/'etapa2-resultados/revisao-cientifica-2026-10-24'; dest=project/'manuscript/scientific-review-20261024';dest.mkdir(exist_ok=False)
for sub in ['diagnosticos-v2','planejamento','ambientes-v2']:
 shutil.copytree(data/sub,dest/sub)
for name in ['campaign-index.csv','dataset-provenance.json','environment-source-index.json','independent-check.json']:
 shutil.copy2(data/name,dest/name)
# All indexed raw campaigns remain an external, pinned companion, not missing implied Git data.
for name in ['job-condition-summary.csv','between-job-summary.csv','whole-job-holdout.csv','paired-memory-contrasts.csv','RESULTADOS-GERADOS.md','R-session.txt']:
 source=data/'entre-jobs/analysis'/name
 if source.exists():
  (dest/'entre-jobs').mkdir(exist_ok=True);shutil.copy2(source,dest/'entre-jobs'/name)
read=lambda p:list(csv.DictReader(p.open()))
precision=read(data/'diagnosticos-v2/precision-current.csv'); models=read(data/'diagnosticos-v2/model-diagnostic-summary.csv'); plans=read(data/'planejamento/planning-summary.csv')
lines=['# Revisão científica dos pilotos — 24/10/2026','',
'Esta revisão substitui as pendências de leitura dos novos pilotos por resultados verificáveis. Não aprova a campanha formal nem demonstra causas das anomalias. A entrega da Etapa 2 apresenta resultados preliminares e limites, sem ocultar a incerteza.','',
'## Conjunto e integridade','',
'Foram analisadas 89.600 medições de20jobs em8nós: Cidia, Hype5, Lunaris, Poti2, Saude e Sirius com J3/N30; Beagle e Blaise com J1/N10. Cada job cobre160condições. As outras três famílias possuem pilotos de cobertura, utilizados no inventário de11plataformas; não foram acrescentadas como replicação estatística. Nenhum extremo foi excluído.','',
'O catálogo fixa hashes das14baterias recentes; as seis anteriores preservam seus índices e CSVs. A conferência independente em Python/NumPy reproduziu3.200médias e8.640predições em jobs retidos; maior diferença absoluta na escala log foi7,46×10⁻¹⁴. Essa concordância valida a aritmética, não os pressupostos de amostragem. As análises R e os dados derivados estão em `manuscript/scientific-review-20261024/`; os dados integrais recebem pacote companheiro identificado por hash.','',
'## Precisão observada e repetições','',
'O alvo é a média aritmética da latência por condição/job e peso igual entre jobs dentro do nó. N não substitui J. Os intervalos abaixo são t95% individuais condicionais à adequação dos pressupostos entre jobs; não são cobertura simultânea das160condições. Com J3, sua avaliação é especialmente frágil.','',
'| Nó | J | Condições com semilargura ≤5% | Semilargura relativa mediana | Máxima |','|---|---:|---:|---:|---:|']
for r in precision:
 fmt=lambda v:'não estimável' if v=='NA' else f'{float(v)*100:.2f}%'
 lines.append(f"| {r['node']} | {r['jobs']} | {r['conditional_halfwidth_le_5pct']+'/160' if r['jobs']!='1' else 'não estimável'} | {fmt(r['median_relative_halfwidth'])} | {fmt(r['max_relative_halfwidth'])} |")
lines+=['','Nenhum dos seis nós replicados atende à meta em todas as condições. A ausência de replicação entre jobs em Beagle/Blaise impede estimar essa precisão. Não declarar N30/J3 suficientes.','',
'| Nó | J projetado mediano | J projetado máximo | Máximo na sensibilidade de σ |','|---|---:|---:|---:|']
for r in plans:lines.append('| '+' | '.join(r[k] for k in ['node','median_projected_J','max_projected_J','max_sigma_upper_sensitivity'])+' |')
lines+=['','As projeções plug-in usam os três jobs disponíveis; os extremos da sensibilidade mostram instabilidade e não são um plano aprovado. A próxima etapa é uma calibração prospectiva de orçamento fixo:10novos jobs N30 por nó,11nós,10blocos completos com ordem de plataformas randomizada em cada bloco. O próximo bloco aguarda todos os nós do anterior; isso cria blocos temporais explícitos, não independência garantida.','',
'Sob médias de job independentes e normais, o erro relativo aproximado da estimativa de desvio padrão passa de50% emJ3 para23,6% emJ10. Esse argumento justifica melhorar a calibração, não garante5% de precisão. A análise posterior deve examinar deriva e dependência entre blocos; não haverá parada por significância, precisão observada ou remoção de dados desfavoráveis. Falhas interrompem o controlador e ficam preservadas. O protocolo fixa fontes, seeds, janela e limites de concorrência antes dos novos dados.','',
'## Distribuições, relógio e perturbações','',
'Foram gerados diagnósticos temporais por3.200séries de condição/job: ordem, dispersão, associação entre início/fim e autocorrelação descritiva. Casos de maior CV, maior |lag1| e maior variação entre metades foram selecionados após observar os dados, com a regra de seleção arquivada. Esses indicadores não são testes de hipótese nem critérios para excluir medições. N10 torna autocorrelações particularmente instáveis.','',
'Os casos examinados de Cidia, Saude, Hype5, Beagle e Blaise apresentam picos lentos isolados. Histogramas com Sturges/Freedman–Diaconis são acompanhados de ECDF por job e sequência; classes diferentes podem alterar a impressão de modos. Não foi demonstrado que relógio, NUMA, frequência ou temperatura causem os picos. O histórico de afinidade/observador em Poti/Lunaris não permite extrapolar uma causa aos demais nós.','',
'O relógio do benchmark é steady_clock. Os seis jobs antigos não têm os novos snapshots pré/pós nem identificação explícita de hash do binário. Os14novos têm esses registros, mas snapshots não observam continuamente cada janela. Não juntar versões como se todo o software fosse idêntico. O loop medido com trace desligado foi confrontado; diferenças de implementação de trace são preservadas na proveniência.','',
'Foi adicionado diagnóstico de resolução nominal e pares de leituras vazias do relógio antes da coleta/aquecimento, sem GPU nem subtração dos tempos. A validação local não substitui a execução em cada nó Linux/ARM. Trace e observador periódico continuam desligados no conjunto principal. Não afirmar overhead zero ou estabilidade térmica garantida.','',
'## Modelos e pressupostos','',
'Alvo dos modelos: log da média aritmética de latência de cada condição/job. Os fatores são categóricos; interações prioritárias B×K, B×M, B×D e M×K. Cada validação retém um job completo, sem divisão aleatória de linhas do mesmo job.','',
'| Nó | Mediana do erro relativo: interações, faixa entre jobs | P90 máximo | Referência por condição: faixa de medianas | P90 máximo da referência |','|---|---:|---:|---:|---:|']
for node in sorted({r['node'] for r in models}):
 def stats(model):
  v=[r for r in models if r['node']==node and r['model']==model];m=[100*float(r['median_relative_error']) for r in v];return f'{min(m):.2f}–{max(m):.2f}%',f"{max(100*float(r['p90_relative_error']) for r in v):.2f}%"
 inter=stats('interactions');ref=stats('cellmean_reference');lines.append('| '+' | '.join([node,*inter,*ref])+' |')
lines+=['','As interações reduzem os erros medianos do modelo aditivo (aproximadamente38–46%), mas os resíduos têm caudas e dispersão incompatíveis com aceitar automaticamente normalidade/homocedasticidade. Diagramas QQ, resíduos versus ajuste e diagnóstico de dispersão foram produzidos. Não são apresentados p-valores confirmatórios nem interpretação causal de coeficientes.','',
'A referência por condição prevê o job retido pela média aritmética da mesma condição nos outros jobs. Ela foi incluída exploratoriamente após a primeira análise. Seu erro menor sugere estrutura ainda não capturada pelo modelo prioritário, além do ruído. A referência não prevê tamanhos/plataformas novos e não identifica quais interações adicionais seriam causais. As faixas da tabela não são intervalos de confiança.','',
'## Cobertura e limites do sistema','',
'O inventário foi reconstruído para11famílias a partir dos nós físicos medidos, com CPU, GPU, BusID, kernel, NUMA visível e link observado. No Cidia, o sysfs não trouxe o link; o fallback lê o registro nvidia-smi arquivado e cruza o BusID, sem escolher a primeira GPU. A leitura indica Gen3×16 na GPU medida. A correção foi coberta por teste com duas GPUs, sendo a medida a segunda linha.','',
'Banda=B/(T_ms×10⁶), em GB/s decimais; K subdivide B. A janela inclui APIs, staging possível e sincronização final: não é exclusivamente bandaPCIe. A razão pelo payload teórico do link é apenas contexto. Comparar Beagle/Saude, apesar da GPU com mesmo nome, não isola PCIe: CPU, driver e ambiente também diferem. Sirius permanece com o nome genérico reportado pelo hardware, sem adivinhar modelo.','',
'Controle efetivo: parâmetros do workload, ordem/seed, warmup, janela, integridade, solicitação Slurm e desligamento dos instrumentos periódicos. Observação parcial: afinidade permitida, NUMA, clocks/frequências, temperatura, topologia, módulos e software quando disponíveis. Sem controle administrativo: kernel/driver, firmware, serviços/interrupções, governadores e política global; ausência de leitura não equivale a constância. O Guix fixa o ambiente de análise, não o sistema completo.','',
'## Decisões e aceitação','',
'Fechadas nesta revisão: leitura/validação dos novos pilotos, cobertura técnica11/11, definição operacional de banda/estimando, diagnóstico exploratório de distribuição/dependência e comparação de modelos com verificação numérica independente. Permanecem dependentes de novos dados: dimensionamento formal confiável e avaliação da nova calibração. Causas não demonstradas permanecem limites explícitos, sem investigação infinita nem alegação inventada.','',
'Próxima aceitação: validar cada bateria e o diagnóstico do relógio, analisar os10blocos por nó com contexto temporal, reavaliar a adequação do intervalo e registrar uma decisão de N/J ou redução explícita do escopo. O controlador e a análise automática não assinam aprovação científica. Revisão humana do texto final continua necessária.']
report='\n'.join(lines)+'\n';(project/'docs/historico/REVISAO-CIENTIFICA-2026-10-24.md').write_text(report)
# Replace explicitly obsolete manuscript statements; keep historical analyses in their original files.
p=project/'manuscript/etapa2-parcial.md';text=p.read_text();start=text.index('> Atualização');end=text.index('\n\n',start)
text=text[:start]+'> Revisão de24/10/2026:89.600medidas/20jobs em8nós analisados; inventário11/11. Distribuições, dependência descritiva, precisão e modelos estão em `docs/historico/REVISAO-CIENTIFICA-2026-10-24.md`. Nenhum nó replicado atende à meta5% em todas as160condições; campanha formal permanece não aprovada.'+text[end:]
a='Já existem pilotos atuais concluídos em poti2, lunaris, cidia, saude, sirius, hype5, draco3, grace2 e tupi4. As outras duas famílias (beagle e blaise) permanecem no escopo e dependem de agendamento e validação.'
text=text.replace(a,'Há pilotos validados nas onze famílias, incluindo Beagle e Blaise. Cobertura técnica não equivale a replicação ou precisão estatística; a revisão atual usa20jobs em8nós e inventário complementar das outras3famílias.')
start=text.index('<!-- BEGIN OBSERVED ENVIRONMENTS -->');end=text.index('<!-- END OBSERVED ENVIRONMENTS -->',start)+len('<!-- END OBSERVED ENVIRONMENTS -->')
env=(data/'ambientes-v2/AMBIENTES-PILOTOS.md').read_text().replace('# Ambientes observados nos pilotos incluídos','### Ambientes observados nos pilotos incluídos',1)
text=text[:start]+'<!-- BEGIN OBSERVED ENVIRONMENTS -->\n'+env+'<!-- END OBSERVED ENVIRONMENTS -->'+text[end:]
a='O piloto ampliado disponível contém três jobs por plataforma em poti2 e lunaris, N=30 e 160 condições: 28.800 medições no total.'
text=text.replace(a,'O conjunto ampliado contém três jobs N30 em Cidia, Hype5, Lunaris, Poti2, Saude e Sirius e um job N10 em Beagle/Blaise:89.600medições em20jobs.')
start=text.index('O planejamento anterior J=9/J=20');end=text.index('\n\n',start)
text=text[:start]+'O dimensionamento anterior J9/J20 não está aprovado para o estimando atual. A revisão de24/10 mostra intervalos condicionais com semilargura superior a5% em parte das condições de todos os nós replicados. As projeções baseadas em J3 são instáveis; foi fixada calibração prospectiva de10novos jobs N30 por nó em11plataformas, com blocos completos e sem parada por resultado. Não se trata de garantia de precisão ou campanha formal.'+text[end:]
text=text.replace('Comparações de afinidade ainda têm poucos blocos e incerteza relevante; o bloco final aguarda disponibilidade.','Os24diagnósticos de afinidade/observador em Poti/Lunaris foram concluídos, com poucos blocos e incerteza relevante; não demonstram causa universal ou ausência de perturbação.')
start=text.index('**Pendências desta versão:**');end=text.index('\n\n',start)
text=text[:start]+'A revisão ampliada encontrou ganho dos modelos com interações, mas erros menores em referência exploratória por condição e resíduos com caudas/heterogeneidade. Não foram aceitos automaticamente os pressupostos de modelos lineares nem excluídos extremos. A tabela completa de precisão, validação por job retido e limites está em `docs/historico/REVISAO-CIENTIFICA-2026-10-24.md`, com fontes derivadas em `manuscript/scientific-review-20261024/`. Dimensionamento formal depende da calibração prospectiva; a Etapa2 pode comunicar esses resultados preliminares e suas limitações.'+text[end:]
p.write_text(text)
print('REPORT_AND_MANUSCRIPT_UPDATED',dest)
