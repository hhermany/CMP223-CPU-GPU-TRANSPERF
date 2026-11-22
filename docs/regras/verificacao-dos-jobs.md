# Verificação de cada job: como o workload decide se um experimento vale

Regra 9 da pasta. Vale para toda campanha com `"verificacao"` no plano (campanha 3 em diante).

Origem: Aulas 20 a 22 (Lucas Schnorr, 16 e 18/11/2026; Jain, cap. 12) e a anotação de 18/11: "adicionar ao workflow
a geração de gráficos em R para já validar se o experimento deve ser considerado ou não".

## Resumo

- **Quem decide:** uma conta. Não decide uma IA nem uma pessoa olhando um gráfico.
- **Como decide:** pelas regras R1 e R2, fixadas antes da coleta e iguais para todos os hosts.
- **Onde e quando:** dentro do próprio job, no nó, logo depois da medição (`scripts/verificar_medidas.py`, Python
  puro, sem pacotes).
- **O que fica gravado:**
  - a decisão, com os números que a geraram, em `verificacao.json` e `result.json`;
  - o registro da campanha;
  - os gráficos de verificação em R (`verificacao-graficos.pdf/png`), que mostram a mesma evidência com a decisão
    escrita.
- **Job reprovado:** não é apagado. Fica arquivado (`.tar.gz` com `.sha256`) e marcado como reprovado. O próprio job
  pede um job de reposição no mesmo host, até `reposicao_max_frac` × J por host.
- **Reproduzível:** com os dados guardados, `scripts/reverificar_campanha.py` refaz a decisão de cada job e confere
  que ela é igual à gravada.

## Por que verificar

Na Aula 22, as 30 repetições de uma condição só contam como réplicas se forem:

- independentes;
- sem tendência no tempo;
- sem aquecimento;
- vindas de uma máquina sem problema.

Isso se vê em quatro gráficos: sequence plot, lag plot, histograma e normal probability plot. Só **duas** contas
decidem (R-011):

- tendência (Spearman), do sequence plot;
- dependência (lag 1), do lag plot.

Elas entram em R1. A média do job contra os jobs anteriores entra em R2. Histograma, QQ, aquecimento, bimodalidade,
outliers e COV também são calculados e gravados, mas são **informativos**: não reprovam nada.

Por isso, um job aprovado **não** fica certificado como normal, independente ou sem aquecimento. A aprovação só diz
que ele não passou dos limites fixados de tendência, dependência (R1) e deslocamento (R2). As demais propriedades
ficam declaradas pelos números informativos e pelos gráficos.

## As contas (por condição: memória × tamanho × direção × K; 30 repetições na ordem em que rodaram)

| Gráfico da aula | Conta | "Tem problema" quando |
|---|---|---|
| Sequence plot plano | tendência: correlação de Spearman entre a ordem de execução e o tempo | \|ρ\| > 0,467 (1%, n = 30) |
| Lag plot sem desenho | dependência: autocorrelação entre repetições seguidas (lag 1) | \|r1\| > 2,576/√30 = 0,470 (1%) |
| Aquecimento | 1ª repetição acima de Q3 + 3·IQR das outras | informativo (não decide) |
| Histograma e QQ | assimetria, bimodalidade, outliers de Tukey | informativo (não decide) |
| Variabilidade | COV = desvio / média | informativo (não decide) |

## As regras de reprovação

- **R1, dentro do job.** O job é reprovado se mais de **10%** das condições têm tendência OU dependência.
  - Num job sem problema, o esperado só por acaso é cerca de 2%: os dois testes são a 1%.
  - Uma condição ruim isolada não derruba o job. Um problema no host, que atinge muitas condições, derruba.
- **R2, entre jobs do mesmo host.** Só se aplica com **5 ou mais** jobs anteriores no host.
  - Para cada condição, calcula-se a faixa [Q1 − 3·IQR, Q3 + 3·IQR] das médias dos jobs anteriores.
  - O job é reprovado se a média dele sai dessa faixa em mais de **10%** das condições.
  - A referência inclui os anteriores reprovados. Assim, um host com dois regimes não reprova em cascata, e o quartil
    e o IQR resistem a um job ruim.
- **Calibração.** Os limites foram fixados em 21/11/2026 sobre a campanha formal de 28/10: 8,1% dos jobs teriam sido
  reprovados, 26 por R1 e 12 por R2. Ver `docs/VERIFICACAO-MEDIDAS-E-CAMPANHA-FORMAL2.md`.
- Os limites ficam no código (`LIMITE_R1`, `LIMITE_R2`, `MIN_ANTERIORES`, `N_CRIT`) e no plano da campanha
  (`"verificacao"`). O teste confere que os dois são iguais.

## Onde está no código

| Passo | Arquivo |
|---|---|
| Contas e regras R1/R2 | `scripts/verificar_medidas.py` (`verificar()`) |
| Chamada no fim do job e jobs anteriores do host | `scripts/executar_piloto_v3.py` (`collect()`, `anteriores()`) |
| Pedido de reposição quando reprovado | `scripts/executar_piloto_v3.py` → `scripts/submeter_piloto_v3.py` (`state_of()`, `rejected`) |
| Gráficos de verificação do job, com a decisão escrita | `analysis/graficos_verificacao_job.R` |
| Refazer e conferir a decisão de toda a campanha | `scripts/reverificar_campanha.py` |
| Verificação de uma campanha antiga (sem verificação no job) | `analysis/verificar_campanha.py` |

## Como se prova que funciona (rodar antes de qualquer campanha)

**1. `python3 tests/verificacao/testar_verificacao.py`**

Dados sintéticos com defeito conhecido e semente fixa; roda em segundos, sem GPU nem Slurm. Prova:

- job limpo → aprovado;
- tendência em todas as condições → reprovado por R1;
- tendência em 5% das condições → aprovado; em 20% → reprovado (o limite de 10% atua);
- dependência entre repetições seguidas → reprovado por R1;
- média 50% mais alta contra 6 jobs anteriores → reprovado por R2;
- o mesmo contra só 4 anteriores → R2 não se aplica;
- deslocamento em só 5% das condições → aprovado;
- um job ruim entre os anteriores não reprova um job bom;
- 100 jobs limpos → no máximo 2 reprovados por engano (resultado: 0);
- os limites do código são os mesmos do plano.

**2. `bash scripts/testar_hosts_auto.sh`**

O fluxo inteiro, com Slurm, `/sys` e CUDA falsos. Na parte 5 injeta um defeito real no job: a cópia fica mais
lenta a cada chamada, então o tempo cresce ao longo do job. Confere que:

- o job reprova por R1;
- os dados ficam guardados, com o pacote e o `.sha256` válidos;
- o job de reposição é pedido ao Slurm no mesmo host (índice seguinte);
- `reverificar_campanha.py` refaz a decisão gravada, tanto no job bom quanto no reprovado.

Num job do teste com o CUDA **falso**, mesmo sem defeito injetado, a verificação pode reprovar. A cópia falsa é um
`memcpy` de buffers pequenos na CPU, numa máquina compartilhada (o teste não pede nó exclusivo), e a deriva dessa CPU
aparece como tendência. Isso foi visto:

- no PCAD: job 839566, bali2, partição shared, 23% das condições com tendência;
- fora do PCAD: na máquina de desenvolvimento do teste local, numa das execuções.

Logo, **não é uma característica do PCAD nem das GPUs**: é do teste falso, que roda sem isolamento. Mostra que a
verificação pega deriva real e por que a campanha pede nó exclusivo. Por isso a aprovação de um job limpo é provada no
teste sintético (1), e não no teste do fluxo.

O que o PCAD mostrou de fato, em nós exclusivos e GPUs reais (campanha de 28/10,
`docs/VERIFICACAO-MEDIDAS-E-CAMPANHA-FORMAL2.md`): 8,1% dos jobs reprovados. A taxa varia por host: draco3 e grace2
0%, beagle 21% e cidia 22%. Essa é a característica verificada do PCAD, e a taxa por host vai para o relatório.

**3. No PCAD, depois de uma campanha: `python3 scripts/reverificar_campanha.py <snapshot>`**

Refaz todas as decisões a partir dos dados guardados. Tem de terminar em `REVERIFICACAO_OK`.

## O que o gráfico de verificação é e o que não é

O gráfico em R de cada job (`verificacao-graficos.pdf`, `analysis/graficos_verificacao_job.R`) mostra a evidência
visual da Aula 22 em **quatro condições fixas, as mesmas em todo job** (R-010). Não mostra "as condições com
problema":

- pinned, CPU→GPU, 1 KiB, K = 1;
- pinned, CPU→GPU, 1 MiB, K = 1;
- pinned, CPU→GPU, 256 MiB, K = 1;
- pageable, GPU→CPU, 256 MiB, K = 1.

Para cada uma, quatro gráficos, com a decisão R1/R2 escrita no topo da figura e a legenda comum do projeto (R-012):

- sequência, com as passadas de aquecimento em vermelho;
- lag 1;
- histograma;
- QQ contra a normal ajustada.

A decisão é calculada sobre as 160 condições. A figura serve para a auditoria humana e para o relatório, e **não**
decide nada. As condições que pesaram na decisão estão em `verificacao.json` (`condicoes_detalhe`, com ρ, r1 e as
marcações de cada uma).

## Limites da aprovação (R-011)

As regras foram fixadas antes da coleta e não mudam depois de ver os resultados. O que elas **não** garantem fica
declarado:

- **R1 olha o conjunto do job.** Um problema em poucas condições (até 10% delas) não reprova o job. Essas condições
  continuam marcadas em `verificacao.json`, e a robustez do ranking (retirar um job de cada vez) mede o peso delas.
- **R1 vê dois padrões.** Pega a tendência monotônica no tempo (Spearman) e a dependência entre repetições seguidas
  (lag 1). Não foi feito para padrões periódicos nem para um salto isolado no meio do job; o sequence plot e o
  histograma são a evidência visual desses casos.
- **Falso alarme esperado.** Cada teste é a 1%, então cerca de 2% das condições de um job limpo saem marcadas. O
  limite de 10% fica bem acima disso: 0 de 100 jobs limpos sintéticos foram reprovados.
- **R2 só começa a valer no 6º job de cada host.** Os 5 primeiros jobs de um host são julgados só por R1.
- **A referência de R2 inclui os jobs reprovados.** Com isso, um host com dois regimes não reprova em cascata. Em
  troca, se metade ou mais dos jobs anteriores estiver deslocada, o deslocamento vira referência.
- **R2 compara a média do job com a faixa [Q1 − 3·IQR, Q3 + 3·IQR] dos anteriores.** Um deslocamento pequeno, dentro
  dessa faixa, não reprova; ele entra na variância entre jobs e, por isso, no IC.
- **O que R1/R2 não substituem:**
  - a verificação do hardware antes de medir (preflight);
  - o nó exclusivo;
  - a comparação entre campanhas.

## Taxa de rejeição

A taxa de jobs reprovados por host é declarada no relatório, como a Aula 22 pede. As estimativas usam os jobs
aprovados. A análise de sensibilidade repete o ranking com todos os jobs (`rank_todos` em
`ranking-host-condicao.csv`).
