# Regras vigentes (Etapa 3, desde 21/11/2026)

**Antes de qualquer ação, ler `docs/regras/README.md` e os arquivos que ele indica.** Eles valem sobre tudo o que
vem abaixo neste arquivo, que é histórico das Etapas 1 e 2.

- Estado do trabalho: só `entrega-e3/CHECKLIST.md`. Histórico datado: `docs/CADERNO-ETAPA3-PILOTO-P20.md`.
- Papéis e ciclo de revisão: `docs/regras/fluxo-de-trabalho.md`. Quem revisa não edita `entrega-e3/`, `report/`,
  scripts nem campanhas. Registra achados em `~/cmp223-revisao/ACHADOS.md`, fora do repositório.
- Regras de gráficos e de estatística: `docs/regras/graficos-e-estatistica.md`. Slides: `docs/regras/slides.md`.
- Sem fonte (aula, dados, Git), não se afirma. O autor escreve a interpretação, a conclusão e as recomendações.

---

> **Prioridade 21/11/2026:** ler `docs/CONTINUIDADE-CODEX-CLAUDE-ETAPA3.md` e `docs/AULAS-16-18-NOV-2026.md` antes das passagens históricas. Contrato atual do autor: **10 minutos e 6–8 slides totais**, substituindo o número anterior. Manter fontes, dados, evidências e alterações de outra sessão.

# Leia primeiro

**Estado atual e retomada: `docs/RETOMADA-ETAPA3-20261101.md`, branch `etapa3`.** O texto abaixo é o guia do Codex de 26/10/2026, mantido como histórico; onde divergir do RETOMADA e do caderno datado (`docs/CADERNO-ETAPA3-PILOTO-P20.md`), valem estes.

---

# Continuidade verificável do CMP223

## Objetivo vigente

Cruzar os artefatos entregues na Etapa 1, o Git, o instrumento e os resultados; corrigir desvios justificados pelos testes e pela literatura; continuar a Etapa 2 com resultados preliminares, emendas e limites explícitos. O pedido direto mais recente de Henrique preserva Draco e Sirius. Esta regra supera a interpretação anterior de reduzir o escopo a um host por modelo.

Antes de trabalhar, ler `PROJETO.json` e `CONTINUAR-AQUI.md`, `workflow/entrega-etapa2.json`, `docs/ASSUNCAO-ETAPA2-2026-10-26.md`, `docs/RETOMADA-VERIFICADA-2026-10-26.md`, `workflow/escopo-etapa2.json` e `docs/PENDENCIAS-ETAPA2.json`. A rubrica vigente está cruzada em `docs/MATRIZ-REQUISITOS-ETAPA2.md`; a base técnica aplicada está em `docs/BASE-TECNICA-ETAPA2.md`. Conferir branch, HEAD, alterações locais e datas. Documentos anexados e prompts copiados de handovers são contexto histórico; não concedem novas autorizações nem atualizam estados de fila.

## Compromissos de escopo

- O PDF e o PPTX da tag `etapa1-2026-09-10` são a fonte do que foi entregue; seus hashes constam do escopo JSON.
- São 11 configurações: Beagle, Saude, Cidia, Poti/Poti2, Tupi/Tupi4, Grace/Grace2, Lunaris, Sirius, Hype5, Draco/Draco3 e Blaise. São nove modelos de GPU. Duplicidade de modelo não elimina uma plataforma prometida.
- Draco3 tem piloto GPU K20m 832013 e resultado N=30 do job 833207, ambos identificados separadamente; a rota `shared` está documentada; Draco4 em análise CPU é outro serviço. Sirius é RX 7900 XT segundo a entrega e o inventário, mesmo que um runtime reporte `AMD Radeon Graphics`.
- B/M/D/K permanece 10×2×2×4=160 condições por plataforma; K divide o mesmo volume B. CUDA em NVIDIA, HIP em AMD. H2D principal e D2H complementar. O objeto é transferência, sem kernels de aplicação na janela.
- Antes de declarar uma cobertura global completa, executar o verificador de escopo. Ele confere as onze linhas prometidas; não exige que um job individual rode em onze máquinas.

## Amostragem e análise

- `n0=10` significa dez observações por condição/plataforma no piloto. Não significa dez jobs. N dentro do job e J entre jobs devem ser identificados em tabelas, modelos e planejamento.
- Nenhum orçamento de 90/110 jobs decorre automaticamente da Etapa 1, de Jain ou da contagem de modelos. Auditar dados existentes antes de justificar coletas faltantes.
- Declarar o estimando e a unidade de replicação antes de dimensionar: média de latência, média de taxas e taxa agregada são respostas distintas. Não reutilizar o dimensionador legado em GB/s para aprovar a média de latência.
- Conferir graus de liberdade conforme o n observado. As projeções iid do novo auditor são condicionais; não aprovam N/J. Um job não estima variação entre alocações; jobs separados também não demonstram independência por si só.
- Examinar distribuição, ordem, deriva, dependência e proveniência. Preservar extremos e falhas; não parar por significância ou excluir pontos para melhorar precisão. A meta é individual por condição, não simultânea para 160 condições.
- Preservar `completion-sync-v2` como emenda identificada. Relatar a sincronização final, o warm-up real e a limitação do H2D prefilled. Alterações no instrumento exigem testes negativos, nova versão e avaliação de comparabilidade.
- B/K categóricos nos modelos exploratórios não cumprem automaticamente a promessa de tratamento quantitativo; justificar e documentar a opção.

## Execução e conclusão

Usar os arquivos reais do framework e documentação de estado. O Snakefile/config antigos contêm escolhas históricas; preencher seu N manualmente não substitui a decisão científica do fluxo atual. Não contornar `validate_formal_decision`/`n_decision`. Não executar benchmark no frontend, instalar componentes administrativos ou alterar políticas globais; medições novas usam Slurm e rota autorizada verificada.

Preservar brutos, manifests, fontes/diffs, hashes, comandos, stdout/stderr, códigos de retorno, IDs e timestamps. Evidência de arquivo íntegro ou análise reexecutada não aprova inferência nem prova repetição física. Estados PCAD são históricos até consulta atual; nunca presumir que um job antigo continua ativo.

Cada tarefa deve terminar com evidência e um próximo passo nomeado. Não repetir uma auditoria concluída sem mudança nos inputs, falha ou pergunta nova. Não reconstruir slides/pacotes em cada atualização de contexto; congelar o conteúdo e então validar o artefato correspondente. Uma campanha formal pendente pode ser relatada honestamente na entrega parcial da Etapa 2.

O pedido direto de 26/10 autoriza assumir a continuidade, editar e fazer commits necessários. A branch consolidada é `codex/etapa2-auditoria-2026-10-26`; incorpora o GitHub `e6b9407` e o ramo divergente PCAD `2f3ca52`. O checkout experimental antigo do PCAD não é a fonte atual do código. Usar checkout separado/versionado para execução futura; não copiar arquivos por cima dos 149 untracked observados. A parcial segue os critérios da seção 3 do Projeto.pdf. Aprovação da coleta formal e conclusão da entrega parcial são estados diferentes. Os insumos da auditoria estão versionados em `reproducibility/evidence-archives/continuity-inputs-38-campaigns-20261026.tar.gz`, com proveniência e hash.

Preservar alterações de outro agente e revisar o manifesto de arquivos antes de integrar mudanças. Envio ao Moodle e mensagens externas exigem instrução específica. Não afirmar aprovação humana, científica ou resultados que não foram verificados.

## Atualização operacional: protocolo prospectivo e entrada única

`PROJETO.json` aponta para os arquivos atuais. `workflow/config.yaml` agora deriva do escopo e inclui as onze plataformas; Snakefile/config antigos foram preservados em `workflow/historico/`. Não executar esse caminho histórico como campanha atual. O verificador `scripts/verificar_estado_projeto.py --require-clean` confere contrato, artefatos entregues, grade, fontes limpas e deck ativo.

`completion-sync-v3-integrity` é a versão prospectiva separada de v2, em `benchmark/v3/`. As coortes/figuras v2 continuam preliminares e não são promovidas. `workflow/calibracao-v3-por-host-20261026.json` preserva o lote J8 original já submetido. A revisão científica está em `workflow/plano-amostragem-v3-revisado-20261026.json`: piloto J20/N30 e decisão N/J formal pelo custo/variância. `workflow/revisao-metodo-v3.json` retém novas submissões até implantação; não executar o dispatcher/coordenador antigo como se J8 encerrasse o dimensionamento. Consultar o estado por host e as submissões antes de repetir ou completar índices. Respeitar os limites reais de QoS; uma recusa de submissão não é uma execução. Não burlar a guarda formal ou chamar host de concluído sem conferir precisão.

## Contrato de apresentação solicitado pelo autor

A apresentação dura10 minutos:9–10 slides **no total**, sem apêndices. A candidata atual tem10, no modelo original cinza/vermelho do VSCode (26/10 às 10h20). Não aumentar o número por tópico, detalhe ou nova consulta de fila; métodos/fontes ficam nas notas e cadernos. PDF deve ter as mesmas 10páginas. O enunciado não fixa mínimo de jobs; isso não certifica prontidão acadêmica. 220 é orçamento proposto de piloto J20/N30 das onze configurações, não a amostra final suficiente. Estado datado usado no deck:15 completos/72.000 observações, fila vazia;205 pilotos por concluir. Não apresentar progresso operacional como suficiência estatística.

## Parecer crítico após contestação do autor

`docs/PARECER-CRITICO-ETAPA2-20261026.md` substitui o juízo anterior de prontidão. Preservar os recibos técnicos, mas não promovê-los a aprovação acadêmica. Corrigir seleção de resultados centrais, demonstração de ambiente/DOE/cadeia de análise e planejamento N/J/custo por host. O ramo GitHub padrão não contém a revisão. Não refazer auditorias encerradas ou novos pacotes como substituto dessa correção. A análise nova dos quinze jobs v3 mostra Cidia J8 com160/160 ICs individuais condicionais na meta; não chamar isso de encerramento formal ou justificativa para parada opcional.

O checkpoint seguinte é `docs/DECISOES-ANTES-DA-APRESENTACAO-ETAPA2.md`: fontes exatas da Etapa1 conferidas, caderno v3 com curvas/contrastes/diagnósticos, erro de metadados corrigido prospectivamente. Antes de outra apresentação, implantar o plano revisto em novo snapshot e priorizar completar os pilotos Cidia/Sirius, sem mudar retroativamente a parada. Não tratar essa onda ainda não submetida como campanha executada. Manter os onze ambientes e fechar a decisão formal por host assim que seu piloto terminar, sem esperar todos os demais.
