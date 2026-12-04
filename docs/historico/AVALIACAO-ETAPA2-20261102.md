# Avaliação do trabalho até a Etapa 2: saídas, testes, traces, erros, figuras e lições (02/11/2026)

Ponto de entrada para escrever o relatório e a apresentação. Cada afirmação aponta para o arquivo que a sustenta.
Graus de confiança: **[CERTEZA]** conferido nos dados; **[PROVÁVEL]** dedução forte, não medida; **[ABERTO]** sem resposta.

## 1. A resposta à pergunta, em cinco frases

1. O tempo de uma cópia é **custo fixo por chamada + volume / banda do enlace**. Com esses dois números, o modelo
   prevê onde a banda chega à metade do máximo, n½ = (c0 + α)·β: de 27 KiB (Beagle) a 1,1 MiB (Sirius). O observado
   fica entre 0,79 e 1,25 vez o previsto em 21 dos 22 casos. A exceção é o Lunaris em D2H (0,62). [CERTEZA]
   `manuscript/etapa3-formal/resposta/meia-banda.csv`, `report/figuras/fig-meia-banda.pdf`
2. **O sistema importa mais que a GPU.** A mesma GTX 1080 Ti entrega 3,2 ou 12,0 GB/s (Beagle, Saude). RTX 4070,
   RTX 4090 e L40S, no mesmo Gen4 ×16, entregam 23,9 a 26,3 GB/s. O mesmo chip AD102 leva 3,7 µs (Tupi4) ou 8,4 µs
   (Grace2) por cópia de 1 KiB. [CERTEZA nos números; a causa é PROVÁVEL, porque CPU, driver e enlace mudam juntos]
   `fig-mesma-gpu.pdf`, `report/tabelas/ficha.tex`
3. **A memória fixada não é sempre melhor, e a CPU explica o resto.** Com memória paginável, a banda de 256 MiB segue
   nunca passa de min(banda do enlace, velocidade de cópia da CPU) e fica a menos de 25% desse teto em 15 de 20 casos
   (10 hosts; teste registrado antes; exceções: Grace2 em D2H e os desktops Tupi4 e Poti2).
   [CERTEZA na associação] `diagnosticos/memcpy-host-20261102/RESULTADO.md`, `fig-memcpy.pdf`.
    Nas NVIDIA, a paginável é 3% a 13% mais rápida em H2D de até 16 KiB. A
   fixada chega a 2,9× nas NVIDIA e a 6,2× nas AMD (4 MiB, onde a paginável das AMD tem uma queda). Nos volumes
   grandes, o ganho depende do host e da afinidade. [CERTEZA] `fig-pinned-mapa.pdf`
4. **A afinidade NUMA pesa pouco na memória fixada e muito na paginável em D2H.** Com a CPU no soquete oposto, a
   cópia fica 8% mais lenta no Cidia e 5,1% no Hype5 com memória fixada, e 2,2× mais lenta no Grace2 com memória paginável em D2H.
   Isso explica a assimetria de direção do Grace2 na formal. [CERTEZA nos números; a leitura da paginável é
   exploratória, fora da regra registrada] `manuscript/etapa3-formal/numa/`, `fig-numa.pdf`
5. **Geração e lanes explicam a banda em quase todos os hosts.** Auditoria do enlace (plano registrado antes): onde
   o caminho é o limite, a banda fixada fica em 76% a 89% do nominal do elo mais lento. No Beagle, a GPU da formal está
   num slot de 8 lanes; a outra, igual, num de 16, entrega 1,96 vez mais. [CERTEZA] `diagnosticos/enlace-pcie-20261103/`
6. **Um host entrega muito menos que o enlace.** O Cidia dá 7,3 GB/s em Gen3 ×16 (46% do nominal), contra 12,0 no
   Saude (76%). O diagnóstico descartou defeito de placa ou slot, queda e erros do enlace; a afinidade NUMA explica 8%.
   [CERTEZA no descartado; a causa está ABERTA] `diagnosticos/cidia-banda-20261102/RESULTADO.md`

## 2. Saídas e testes

| O que | Resultado | Onde |
|---|---|---|
| Jobs formais | 442 de 442 completos, nenhuma falha ou tempo esgotado | `dados/campanhas/formal-20261028/registro-formal.jsonl` |
| Integridade das cópias | 2.121.600 medições formais (45 milhões de cópias) com conteúdo conferido: todas PASS | colunas `operation_status`, `integrity_status` |
| Integridade dos pacotes | 778+ pacotes com SHA256 iguais ao registro | `scripts/verificar_dados_git.py`, `dados/VERIFICACAO.json` |
| Reconstrução (companion) | 38 arquivos idênticos e 1 diferente só na data de geração | `reproducibility/reconstrucao/RELATORIO-834999.txt` |
| Projeto experimental | Gerado por código; jobs e sementes conferidos contra o registro | `analysis/projeto_experimental.R` |
| Aleatorização | 13.260 permutações distintas; a ordem muda a cada repetição | `manuscript/etapa3-formal/distribuicao/` |
| Precisão | Meta atingida em 1.750 de 1.760 combinações pela média e 1.753 pela mediana | `report/tabelas/precisao.tex` |
| Replicação temporal | Cobertura de 89,4% a 97,5% em 10 hosts; Poti2 78,1% (mudança pela regra, 0,4% mais rápido, depois de ficar fora do ar) | `manuscript/etapa3-formal/replicacao/` |
| Validação cruzada | Memória fixada, B ≥ 4 MiB: razão de 0,98 a 1,01 nas NVIDIA e de 1,01 a 1,10 nas AMD | `manuscript/etapa3-formal/validacao-cruzada/` |
| Modelo em dados novos | Médias da replicação, sem reajuste: erro de 0,69 a 1,21 vez o dos jobs retidos da formal; NVIDIA fixada 0,4% a 5,0% | `manuscript/etapa3-formal/modelos/modelo-validacao-replicacao.csv` |
| Integridade, todas as campanhas | 2.121.600 medições formais e 1.838.400 das demais, todas PASS; só os 3 jobs com tempo esgotado de propósito têm a última medição incompleta | `manuscript/etapa3-formal/auditoria-saidas.json` |

**Qualidade estatística das repetições** (calculada nesta avaliação a partir de `condicoes.csv`) [CERTEZA]:
- **Autocorrelação lag 1 dentro do job.** A mediana fica entre −0,03 e 0,005 em todos os hosts, e o percentil 90 é de
  no máximo 0,12. As repetições não dependem da anterior, e o embaralhamento cumpre o papel.
- **Tendência ao longo da ordem dos jobs (|r| > 0,5).** O número de condições bate com o esperado ao acaso em 8
  hosts. Há excesso em três:

  | Host | Observado | Esperado | Sinal | Tamanho |
  |---|---:|---:|---|---|
  | Beagle | 13 | 4,7 | todos negativos: os jobs ficaram mais rápidos | 0,4% a 5,5% em 9 h |
  | Tupi4 | 6 | ≈ 0 | misto | até 1,4% |
  | Lunaris | 5 | 1,1 | positivos | 0,5% a 4,5% em 2 h, só em volumes grandes |

  As derivas são pequenas perto dos efeitos (de 1,1 a 60×) e não mudam conclusões. Entram como limitação.
- **Parcela da variância entre jobs.** A mediana por host vai de 0,14 (Hype5) a 0,88 (Lunaris) e 0,80 (Sirius). Nas
  AMD, a variação entre alocações domina, o que justifica dimensionar por J e não por N.
- **N\* de Kalibera e Jones.** A mediana por host fica entre 5 e 20 repetições: N = 30 basta dentro do job.
- **Caudas.** De 0,11% a 0,33% das repetições passam de 1,5× a mediana do job. Os picos raros puxam a média 0,3% acima
  da mediana, em mediana.

## 3. Traces e logs

- **Slurm.** 1.582 arquivos `.out/.err`, arquivados com inventário. Só 3 `.err` não estão vazios, e os três são
  eventos já registrados: o tempo esgotado do job 833676 e os dois testes de SIGTERM. [CERTEZA]
  `reproducibility/evidence-archives/logs-slurm-todas-campanhas-20261102*`
- **Estado do host antes e depois de cada job.** São 1.382 campos (governor, turbo, SMT, P-state, clocks, enlace,
  memória). Não variaram entre os jobs de um mesmo host. Nenhum campo distingue o job lento do Lunaris dos outros 27.
  [CERTEZA] `docs/CONTROLE-EXPERIMENTAL.md`
- **Enlace durante as cópias** (diagnóstico do Cidia, amostras a cada 100 ms). Gen3 ×16 durante as cópias. Fora delas,
  o enlace aparece em Gen1, o que explica a leitura "Gen1" de uma GPU ociosa na formal. [CERTEZA]
- **IOMMU.** Tradução DMA (`DMA-FQ`) ativa em Beagle, Draco3, Cidia, Lunaris e Sirius; o Saude não tem IOMMU.
  Blaise, Hype5, Tupi4 e Grace2 estão na fila. [CERTEZA]

## 3b. Jobs com falha no Slurm desde 01/11 (10 de 260), todos explicados

| Job(s) | O que foi | Causa | Afeta dados? |
|---|---|---|---|
| 834776, 834777 | 1ª tentativa do teste de fumaça da validação cruzada | fonte em caminho errado na compilação; 834778/834779 funcionaram | não |
| 834801, 834898 | renderização de cadernos R | diretório temporário dentro do ambiente Guix; corrigido | não |
| 835021–835023 | testes de compilação LaTeX do agente | o pacote Guix não tem pdflatex | não |
| 835028 | diagnóstico no Saude | cancelado: GPU 0a:00.0 sem resposta | não |
| 835030 | IOMMU no Saude | tempo esgotado: a mesma GPU travou o nó | não |
| 835061 | pacote .tgz | o agente apagou o diretório temporário dele; refeito (835062) | não |

Os `.err` não vazios dos diagnósticos contêm o protocolo de medição que o benchmark grava por projeto, não erros.

## 4. Erros e incidentes

| Erro | Quem | Como apareceu | Tratamento |
|---|---|---|---|
| Custo por repetição contado só pela janela cronometrada | agente | job 833676 esgotou o tempo | errata de 27/10; N = 30 mantido |
| SIGTERM não chegava ao worker | código | teste 833685 | `exec` e `--signal=B:TERM@60`; teste 833686 registrou |
| Regra do diagnóstico do Lunaris não detectava o caso que o motivou | plano | ensaio com dados parciais | regra secundária declarada como desvio |
| CPU 0 fixa com a GPU no outro soquete | desenho | revisão pela checklist ERAD | experimento NUMA registrado antes |
| "Repositório público" (é privado) | agente | auditoria de 02/11 | corrigido; registrado em `docs/uso-de-ia.md` |
| "Menos de 1%" na validação cruzada (os dados dão 2,2%) | agente | tabela gerada a partir dos dados | corrigido no resumo e no texto |
| Assimetria D2H do Grace2 atribuída ao host | agente | figura NUMA | corrigido: é efeito da afinidade |
| Escala de cor do mapa com valores fora do limite em cinza | figura | revisão visual | `oob = squish` |
| GPU 2 do Saude sem resposta (fora da reserva) | ambiente | diagnóstico do Cidia | job cancelado; não afeta a formal |
| Poti2 fora do ar de 29/10 a 03/11; Hype5 ocupado; Saude travado | ambiente | fila do Slurm | complementares completas depois; Saude só sem o teste da CPU |

**Lição sobre os erros do agente:** três dos quatro erros de texto eram afirmações escritas antes de gerar o número a
partir dos dados. Regra adotada: número no texto só depois de sair de um script versionado.

## 5. Figuras

As 16 figuras são geradas por `analysis/figuras_relatorio.R`, com a mesma paleta (fixada em vermelho, paginável em
cinza), o IC95% visível e a escala log justificada na legenda.

| Figura | Pergunta | Situação |
|---|---|---|
| `fig-banda-volume` | Como a banda cresce com o volume? | central; mesma escala em todos os painéis |
| `fig-meia-banda` | O modelo prevê onde a banda satura? | nova; os 11 hosts caem sobre u/(1+u) |
| `fig-mesma-gpu` | GPU ou sistema? | nova; títulos encurtados depois da revisão visual |
| `fig-banda-enlace` | A banda segue o enlace? | Cidia fora do grupo, discutido |
| `fig-pinned-mapa` | Quando a memória fixada compensa? | nova; substitui `fig-pinned-pareado` no texto; escala corrigida |
| `fig-fracionamento` | Quanto custa dividir em K chamadas? | nova; modelo contra medido |
| `fig-direcao` | H2D e D2H custam igual? | nova |
| `fig-alocacao-variacao` | Que fator explica a variação? | — |
| `fig-precisao` | A meta de 5% foi atingida? | — |
| `fig-distribuicao` | Como as repetições se distribuem? | histograma com classes de ~0,5% (as primeiras, de 5%, escondiam a forma) |
| `fig-variabilidade` | Que tipos de variação existem? | — |
| `fig-replicacao` | Os resultados se mantêm dias depois? | gerada nesta revisão |
| `fig-validacao-cruzada` | O instrumento concorda com outro? | gerada nesta revisão |
| `fig-numa` | Onde está a CPU importa? | gerada nesta revisão; mostrou o efeito na paginável D2H |
| `fig-modelo-erro`, `fig-pinned-pareado` | — | fora do texto; mantidas no repositório |

## 6. O que aprendemos sobre transferências (informação nova)

- Abaixo de n½, uma cópia paga sobretudo o custo fixo. Agrupar cópias compensa até cada chamada ter cerca de n½.
- O custo fixo é baixo nas NVIDIA recentes (3,4 µs), alto nas Kepler (9 a 11 µs) e mais alto nas AMD (17 a 19 µs).
  Também depende do host: o mesmo chip AD102 custa 2,3× mais por chamada com a CPU Arm do Grace2.
- A banda máxima depende do enlace e da plataforma. A especificação não basta: o Cidia entrega 46% do nominal.
- A memória paginável tem dois regimes e comportamentos próprios de cada fabricante: nas AMD, uma queda em 4 MiB;
  nas NVIDIA, ela é mais rápida em H2D pequenos.
- Com memória paginável, a CPU do soquete certo pode mudar o tempo em 2×.

## 7. Lições sobre o método

- **Pilotos dimensionam bem, se o custo for medido de verdade.** A errata do custo por repetição mudou a recomendação
  de N = 100 para N = 30.
- **Registrar plano e previsão antes vale mesmo quando a previsão falha.** NUMA: a previsão de 12 GB/s no Cidia
  falhou, e isso levou ao diagnóstico. Lunaris: a regra registrada falhou, e o desvio ficou declarado.
- **Olhar a figura antes de escrever.** A assimetria do Grace2 e a escala errada do mapa só apareceram nas figuras.
- **Controle sem acesso administrativo é registro, não fixação.** O que não se fixa se lê antes e depois e se
  testa à parte (NUMA, IOMMU).
- **Um ponto de entrada por assunto.** `docs/` tem mais de 70 arquivos acumulados. Este documento, `RETOMADA` e o
  caderno datado são os que valem.

## 8. Em aberto

| Pergunta | O que falta |
|---|---|
| Por que a paginável do Tupi4 fica em 15 GB/s se a CPU copia a 24? | Não medido; o driver ou a plataforma limitam |
| Por que o Cidia entrega 46% do nominal? | Como usuário, `lspci -vvv` responde `Capabilities: <access denied>`: MaxPayload e MaxReadReq só um administrador lê. Pedir aos administradores do PCAD, talvez via professor (informativo; não bloqueia a entrega). Completar o IOMMU nos hosts restantes. |
| Por que a paginável das AMD cai em 4 MiB? | Não medido. Provavelmente uma troca de estratégia do driver nesse volume [PROVÁVEL] |
| Por que o job 833832 do Lunaris foi lento? | Não reapareceu em 40 jobs; a causa não foi identificada |
| A deriva do Beagle (até −5,5% em 9 h) é do host? | Pequena; relatar como limitação |
| O que mudou no Poti2 enquanto ficou fora do ar? | Mudança pequena (0,4%) e de mesmo sinal na replicação; causa não identificada |
