# Continuar a Etapa 2 do CMP223

Cópia de continuidade: `etapa2-revisada`, branch `codex/etapa2-auditoria-2026-10-26`. Henrique autorizou a tomada do projeto, edições e commits em 26/10/2026. O histórico publicado do VS Code e o ramo divergente do PCAD foram reconciliados aqui.

## Ler e executar

1. `workflow/entrega-etapa2.json`: estado da parcial, tarefas e critérios de término.
2. `docs/ASSUNCAO-ETAPA2-2026-10-26.md`: fontes, commits, tomada de contexto e operação.
3. `docs/MATRIZ-REQUISITOS-ETAPA2.md`: critérios do Projeto.pdf ligados às evidências.
4. `docs/BASE-TECNICA-ETAPA2.md`: instrumento, estatística, literatura e limites de aplicação.
5. `docs/RETOMADA-VERIFICADA-2026-10-26.md` e `workflow/escopo-etapa2.json`: auditoria anterior e onze plataformas preservadas, incluindo Draco e Sirius.
6. `docs/SINCRONIZACAO-AULAS-2026-10-26.md`: leitura direta dos PDFs e Aula 19, técnicas aplicadas e correção da documentação de controles PCAD. `manuscript/apresentacao-dados-20261026/CADERNO.md` acrescenta 33 figuras rastreáveis dos onze jobs suplementares N30; não mistura coortes nem aprova inferência formal.

## Estado comprovado

PDF/PPTX da Etapa 1 conferem com o tar entregue e a tag. O enunciado anexado confere com a cópia versionada. A auditoria anterior verificou 38 campanhas/153.600 linhas e reconstruiu 3.200 médias da base principal. Esta tomada de contexto classificou 20 jobs da base histórica, sete pilotos técnicos adicionais e onze campanhas suplementares N=30. Metadados, hashes e inventário por plataforma estão em `docs/retomada-20261026/`.

Os brutos congelados para a auditoria estão no arquivo versionado `reproducibility/evidence-archives/continuity-inputs-38-campaigns-20261026.tar.gz`. Ele contém o diretório `inputs/`; extrair em destino novo e fornecer esse caminho a `scripts/auditar_continuidade.py --frozen-inputs`. O hash acompanha o arquivo. A auditoria pode ser repetida a partir desses insumos preservados.

O balanço completo está em `docs/COMPARATIVO-ETAPAS-1-2-3.md`. O PDF/PPTX coincide com a tag, mas o restante do Git do tar não é idêntico. A revisão de fontes/coortes está encerrada para descrição da parcial em `docs/comparativo-etapas/cohort-assessment.json`; agrupamento formal e independência não foram aprovados.

Casos adversariais H2D rodaram em GPU nos jobs 833252/Cidia/CUDA e 833253/Sirius/HIP, ambos COMPLETED/0:0. Cada backend teve 60 casos: o legado aceitou as 22 falhas injetadas e o protótipo detectou as 22; controles sem falha passaram. Fontes/logs em `manuscript/evidence/h2d-adversarial-20261026/`. Não repetir sem alteração do instrumento ou nova pergunta. Versão limpa e comparabilidade são tarefas da Etapa 3.

Resultados quantitativos B/K, contrastes e projeções estão em `manuscript/balanco-etapas-20261026/`. Dois modelos globais simples falharam na avaliação por jobs retidos. Nenhum orçamento fixo de 90/110 jobs está vigente.

A Etapa 2 é uma entrega parcial com progresso e validação de métodos. O conteúdo foi integrado ao manuscrito, comparativo, guia de defesa e `presentation/etapa2/CMP223-Etapa2-Parcial-revisada.pptx` (13 slides, dez principais). Todos foram inspecionados nas renderizações e os gráficos conferidos contra dados. A reexecução analítica do recorte declarado passou. `scripts/preparar_candidata_revisada.py` cria e valida o `.tgz` após commit; conferir `docs/entrega-revisada-20261026/` e `../entregas/ultima-candidata-revisada.json`.

**Próxima ação:** se o recibo do pacote está PASS, revisar e ensaiar com o autor. Se ainda não existe, executar apenas geração/conferência do conteúdo congelado. Não reconstruir por mudança de contexto. Coleta formal não aprovada; revisão humana, apresentação e Moodle não executados pelo agente.
