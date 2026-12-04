# Continuidade compartilhada da Etapa 3

## Leia primeiro

Pedido de Henrique em 21/11/2026: começar melhorias de fato, incorporar as aulas de 16 e 18/11, manter continuidade entre Codex e Claude e buscar uma E3 forte para conceito B. **10 minutos / 6–8 slides totais.** Não reiniciar uma auditoria integral sem novos dados ou motivo concreto.

Checkout autoritativo: `/home/users/hhermany/cmp223-etapa3`, branch `etapa3`. Estado de partida confirmado: `942a4126de5b8636c7275405679cf7c0f52a3bf7`, igual à referência remota, árvore limpa e fila do usuário vazia. Esses estados são históricos: verificar novamente antes de escrever, submeter ou afirmar conclusão. O checkout antigo em `cmp223-preflight-819298/...` não é a fonte atual do projeto; apenas fornece o runtime Guix já existente.

## Convenção entre agentes

1. Consultar `git status`, `git log -5`, este documento e `workflow/etapa3-melhoria.json` antes de editar.
2. Trabalhar sobre os arquivos reais. Não sobrescrever alterações pendentes de outra sessão, reescrever histórico ou promover resíduos não rastreados.
3. Registrar aqui ou no diário datado o lote: responsável, arquivos, hipótese/objetivo, comandos/job IDs, resultado dos testes, limitações e próximo passo.
4. Um agente implementa um lote; o próximo revisa o diff e continua. Não usar um “lock” fictício para presumir ausência de concorrência: verificar o estado real.
5. Commitar somente a lista revisada de arquivos; push só pelo PCAD, sem force. Envio ao Moodle, mensagens ao professor ou publicação de dados exige instrução específica.
6. Não afirmar que Henrique revisou algo porque o agente o validou. Marcar revisão humana como pendente quando for o caso.

## Base já conferida, não repetir sem necessidade

Auditoria de 21/11: 861 pacotes de dez campanhas com hashes conferidos; formal 442 jobs / 2.121.600 medições / 70.720 células; N30 e 160 condições por job; 13.260 ordens completas. Médias e medianas reconstituídas dos brutos; meta t95%/5% em 1.750/1.760 condições. Seis análises complementares refeitas em Python, onze tabelas iguais dentro de diferenças de arredondamento. Modelos R revisados em fonte/resultados, não integralmente reexecutados na auditoria. Causa exata de PRES/OPIN não foi fornecida pelo professor; feedback está nas anotações do autor.

## Primeiro lote de melhoria

- Workflow e saídas: `docs/historico/FLUXO-ETAPA3-ANALISE.md`.
- Fontes das aulas e decisões metodológicas: `docs/AULAS-16-18-NOV-2026.md`.
- Validação dos brutos sem exclusão de extremos: `scripts/preparar_dados_etapa3.py`.
- Funções estatísticas e teste: `analysis/etapa3-estatistica.R`, `analysis/test-etapa3-estatistica.R`.
- Análise/figuras: `analysis/etapa3-revisao.R`.
- Entrada Slurm CPU-only: `workflow/etapa3-revisao.sbatch`.
- Contrato técnico de saída: `scripts/validar_saidas_etapa3.py`.
- Testes de corrupção e preservação: `scripts/test_preparar_dados_etapa3.py`.
- Interpretações de replicação, XVAL e NUMA: três lacunas preenchidas no caderno existente com números conferidos; revisão humana permanece pendente.
- Resultados interpretados e prioridades: `docs/historico/RESULTADOS-REVISAO-20261121.md`.
- Roteiro de conteúdo para 7 slides: `docs/historico/ROTEIRO-FINAL-7-SLIDES.md`; o deck ainda não foi reconstruído.

Regra dos gráficos: ordem fixa pela capacidade de referência do enlace (empate por nome), tempo absoluto desde zero quando apropriado, jitter só horizontal, IC da média separado da dispersão. Diferenças podem ter valores negativos e linha zero; não truncar o eixo para esconder a diferença. Entre hosts não há pareamento por job demonstrado. Não declarar “empate” por sobreposição de IC.

## Critérios de conclusão deste lote

1. Testes Python e R passam.
2. Análise roda no R/Guix do PCAD em alocação Slurm, com hashes/versão e logs.
3. As 2.121.600 medições e os 442 jobs são mantidos. Saída possui 1.760 sumários, 8.800 contrastes entre hosts, 880 contrastes de memória, 1.320 de K e 880 de direção.
4. Figuras e PDF de diagnósticos inspecionados; falha de gráfico impede marcar revisão visual concluída.
5. Fonte final e resultados têm versão identificável. Não usar apenas Slurm COMPLETED como aprovação científica.

## Próximos lotes (ainda pendentes)

- Interpretar o atlas e os flags por caso, separar modos dentro/entre jobs, relacionar contexto sem inventar causas.
- Executar a reconstrução total: o novo fluxo já foi integrado ao wrapper, e falhas/divergências agora produzem saída 1. Essa reconstrução histórica completa ainda não foi executada; só o fluxo novo está sendo validado separadamente.
- Rever erro B versus B/K, direção e expressões universais nos scripts que geram o material ativo; não reescrever a entrega histórica da E2.
- Alinhar o relatório ACM e suas conclusões ao take away e às comparações centrais. Não estender o modelo simples às AMD onde falha.
- Montar e ensaiar 7 slides (dentro de 6–8), sem tabelas ilegíveis, após conteúdo e gráficos congelados.
- Congelar e reproduzir o pacote exato da E3, incluindo acesso direto do professor aos brutos/runtime. Nenhuma publicação automática.

## Diário de execução

Lote iniciado por Codex em 21/11/2026. Nesta preparação foram lidos integralmente os três PDFs novos (39, 20 e 30 páginas físicas) e o cronograma atualizado; a interpretação está no documento de aulas. Os testes de entrada incluem uma observação lenta válida que deve permanecer e erros técnicos que devem interromper. Registrar abaixo os IDs e resultados reais de execução antes da passagem ao Claude.

### Execuções e limitações verificadas

- Seis testes Python de integridade/preservação passaram localmente e no PCAD. `bash -n` dos dois wrappers e `git diff --check` passaram.
- Job **838991**: testes R de semântica pareada/Welch, COMPLETED/0.
- Job **838993**: primeiro fluxo terminou, mas a inspeção descobriu imagens ausentes no HTML. Não usar essa saída como artefato final.
- Job **838994**: exportou todos os brutos, regenerou análises, cinco pares PNG/PDF, atlas de 160 páginas, diagnóstico de 12 casos, sensibilidade de classes e QQ. O render falhou por avaliação tardia de caminho relativo; o Slurm sinalizou falha corretamente. O caminho foi resolvido antes de chamar o render.
- Job **838995**: remontagem isolada falhou na conversão automática dos caminhos de imagem pelo knitr. Corrigido `rel_path=FALSE` nas três chamadas a `include_graphics`, preservando os caminhos absolutos resolvidos. Não alegar nova execução integral do wrapper depois da última correção de render. As fases analíticas são do 838994.
- Revisão visual: cinco figuras, 12 páginas de diagnóstico, 12 de sensibilidade e uma de QQ inspecionadas. Caudas fortes e desvios da reta normal em vários casos estão documentados; não há certificação automática dos ICs. Atlas gerado completo, revisão científica de suas 160 páginas ainda pendente.
- Flags exploratórios: 10 de precisão, 191 de lag e 16 de deriva; zero exclusões. Não tratar esses flags como testes confirmatórios.
- A reconstrução histórica completa, o artigo ACM e o deck final ainda precisam do próximo lote. Não enviar a versão intermediária como entrega final.

- Job **838996**: render corrigido COMPLETED/0 (13 s). Verificador técnico executado em seguida com `TECHNICAL_OUTPUT_PASS`, incluindo quatro figuras incorporadas ao HTML. Estado: etapas técnicas verificadas após recuperação do render; não uma nova execução integral do wrapper final.
- Próximo responsável: revisar `docs/historico/RESULTADOS-REVISAO-20261121.md`, os recortes centrais e os flags; integrar ao artigo e, depois, ao deck. Usar a branch `etapa3` e conferir alterações concorrentes. Não começar outra auditoria global nem nova campanha GPU sem pergunta que justifique.

### Lote do Claude (21/11/2026, 03h-10h)

- Por decisão explícita do Henrique ("refazer todos os jobs, sem apagar a anterior"), foi feita a verificação das medidas das Aulas 20-22 dentro do workload e iniciada a **campanha formal 2**. Registro: `docs/VERIFICACAO-MEDIDAS-E-CAMPANHA-FORMAL2.md`; commits 539d0e9 e ad1aa8f (só os arquivos desse lote).
- Verificação da campanha de 28/10 (job 838997): 36/442 jobs reprovados por R1/R2 (8,1%); saídas em `results/verificacao/formal-20261028/`; tabelas grandes fora do Git em `~/cmp223-verificacao-dados/formal-20261028/`.
- Campanha formal 2 em `~/cmp223-etapa3-runs/formal2-20261121` (registro `registro-formal2.jsonl`). Em 21/11 10h: 223 jobs completos; Saude reprovou 9 de 28 de novo (mesmo padrão da campanha 1: deriva dentro do job); poti2 está `down` ("Node unexpectedly rebooted") e tupi4 aguarda recurso.
- Revisão do lote do Codex: documentos lidos, `cmp223-fechar-lote-20261121.py` passou sem diferenças inesperadas e foi usado para o commit. Revisão humana continua pendente.
