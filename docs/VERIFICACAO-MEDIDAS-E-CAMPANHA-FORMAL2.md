# Verificação das medidas e campanha formal 2 (21/11/2026)

## Por que

Nas aulas de 16/11 (Aula 20, "Sumário de dados medidos") e 18/11 (Aulas 21 e 22, "Comparando alternativas com
IC" e "Verificações das medidas e taxa de rejeição"), o Prof. Lucas mostrou uma regra simples: as 30 repetições de
uma condição só contam como réplicas se forem:

- independentes, sem efeito de aquecimento;
- sem tendência no tempo, isto é, sem formar uma série temporal;
- vindas de um host sem problema ("a máquina pode ter um problema").

Isso se confere com quatro gráficos: sequence plot, lag plot, histograma e normal probability plot. Ele também
recomendou usar esses gráficos **durante a coleta**, dentro do workload, para detectar anomalias e corrigir na
hora. A taxa de rejeição deve ser declarada.

Decisão do Henrique (21/11/2026):

1. Verificar primeiro a campanha formal de 28/10 com essas checagens.
2. Depois, refazer **todos** os jobs numa campanha nova com a verificação dentro do workload, sem apagar a
   campanha anterior.

## A ordem de execução está gravada? Sim

O `transfer.csv` traz duas colunas que dão a ordem completa de execução dentro do job:

- `repetition` (1 a 30);
- `condition_order` (1 a 160): a cada repetição as 160 condições são embaralhadas de novo pela semente.

A posição na sequência é `(repetition − 1) × 160 + condition_order`. Entre jobs, a ordem vem do índice e do
`started_utc` do registro. Dá, portanto, para fazer o sequence plot e o lag plot da campanha de 28/10; refazer não
era obrigatório por falta de ordem. A campanha nova é feita por decisão de método.

## O que é verificado (scripts/verificar_medidas.py, Python puro, roda no nó)

Cada checagem corresponde a um gráfico da Aula 22:

| Gráfico da aula | Checagem numérica | Limite |
|---|---|---|
| Sequence plot plano | **tendência**: correlação de Spearman entre a ordem e o tempo | \|ρ\| > 0,467 (1%, n = 30) |
| Lag plot sem desenho | **dependência**: autocorrelação de lag 1 | \|r1\| > 2,576/√30 (1%) |
| Aquecimento (warm-up) | 1ª repetição acima de Q3 + 3·IQR das outras 29 | informativo |
| Histograma | assimetria; coeficiente de bimodalidade; outliers de Tukey (fora de Q1 − 1,5·IQR, Q3 + 1,5·IQR) | informativo |
| Variabilidade (Aula 20) | COV = desvio padrão / média | informativo |

**Regras de reprovação de um job.** Foram fixadas antes da campanha nova e calibradas na de 28/10, seguindo a
metodologia em 2 fases da Aula 13.

- **R1, dentro do job:** reprova se mais de 10% das 160 condições têm tendência OU dependência. Num job sem
  problema, o esperado só por acaso é cerca de 2%.
- **R2, entre jobs:** com 5 ou mais jobs anteriores do mesmo host, reprova se a média do job cai fora de
  [Q1 − 3·IQR, Q3 + 3·IQR] das médias desses jobs anteriores em mais de 10% das condições.
  - A referência inclui os jobs anteriores reprovados. Se o host tiver dois regimes, o segundo passa a fazer parte
    da referência em vez de ser reprovado em cascata.
  - Com a referência só de aprovados, a Lunaris teria 15 de 28 jobs reprovados.

## Resultado na campanha formal de 28/10 (442 jobs, 70.720 combinações job × condição)

Saídas são geradas com `sbatch workflow/verificacao-campanha.sbatch dados/campanhas/formal-20261028
results/verificacao/formal-20261028`.

- **36 jobs reprovados de 442 (8,1%):** 26 por R1 e 12 por R2 (2 pelos dois).
- **Tendência:** 3,0% das combinações (esperado ≈ 1%). Há um leve excesso, concentrado em alguns jobs.
- **Dependência (lag 1):** 1,0% (esperado ≈ 1%). As repetições se comportam como independentes.
- **Aquecimento:** na 1ª repetição, 5,4% das medidas são extremas; da 3ª em diante, cerca de 2,8% a 2,9%. Há
  um efeito pequeno de primeira execução de cada condição, apesar dos 5 aquecimentos.
- **Outliers de Tukey:** 8,5% das medidas. O COV mediano é 2,6%.
- **Coeficiente de bimodalidade > 0,555:** 53% das combinações. Com n = 30 e caudas pesadas, esse índice não é
  confiável, por isso não entra nas regras. A bimodalidade vai ser estudada nos histogramas do host × condição,
  juntando os J jobs.

| host | jobs | R1 | R2 | reprovados | taxa | índices |
|:--|--:|--:|--:|--:|--:|:--|
| beagle | 19 | 3 | 2 | 4 | 21,1% | 4, 6, 7, 10 |
| blaise | 13 | 0 | 1 | 1 | 7,7% | 7 |
| cidia | 41 | 8 | 1 | 9 | 22,0% | 2, 4, 7, 11, 14, 16, 22, 25, 31 |
| draco3 | 93 | 0 | 0 | 0 | 0% | |
| grace2 | 115 | 0 | 0 | 0 | 0% | |
| hype5 | 23 | 0 | 1 | 1 | 4,3% | 6 |
| lunaris | 28 | 1 | 4 | 5 | 17,9% | 7, 10, 15, 18, 20 |
| poti2 | 25 | 3 | 0 | 3 | 12,0% | 1, 13, 25 |
| saude | 22 | 8 | 2 | 9 | 40,9% | 4, 5, 9, 10, 13, 15, 16, 19, 20 |
| sirius | 12 | 0 | 0 | 0 | 0% | |
| tupi4 | 51 | 3 | 1 | 4 | 7,8% | 1, 8, 36, 43 |

**Leitura:**

- O pior caso é a **Saúde**. Em alguns jobs, o tempo deriva ao longo do job; os jobs 4, 5 e 15 têm tendência em
  mais de 20% das condições, sobretudo pageable D2H. É o caso "a máquina tem um problema / o estado do host muda
  durante o job".
- **Draco3, Grace2 e Sirius** não tiveram nenhum job reprovado.

Os gráficos V1 a V4 (`verificacao_graficos.R`) mostram isso:

- **V1:** jobs aprovados e reprovados por host.
- **V2:** os 4 gráficos da aula para um job reprovado e um aprovado.
- **V3:** taxa de medidas extremas por repetição, para ver o aquecimento.
- **V4:** sequence plot das médias dos jobs ao longo da campanha.

## Campanha formal 2 (o que muda e o que não muda)

**Não muda** (é uma réplica da de 28/10):

- benchmark v3 (mesmos fontes e as mesmas validações);
- protocolo `completion-sync-v3-integrity`;
- N = 30, 5 aquecimentos;
- grade de 160 condições;
- J por host.

**Muda:**

- **Semente:** base 3010000.
- **Verificação no workload.** Ao fim de cada job, o worker roda `verificar_medidas.py` sobre o próprio
  `transfer.csv`, com os jobs anteriores do host como referência. O resultado é gravado em `verificacao.json`, e o
  resumo vai para `result.json`, `IDENTIFICACAO.json` e o registro.
- **Reposição.** Um job reprovado continua arquivado; nada é apagado. O worker chama o submetedor
  (`--chain-after`), que agenda um índice de reposição. O teto é de 25% de J por host, arredondado para cima.
- **Taxa de rejeição declarada.** Ela é lida do registro `registro-formal2.jsonl`.

As estimativas e o ranking usam os jobs aprovados. A análise de sensibilidade repete as contas com todos os jobs.

**Arquivos:**

- `scripts/verificar_medidas.py` (novo);
- `scripts/executar_piloto_v3.py` e `scripts/submeter_piloto_v3.py` (verificação e reposição);
- `analysis/verificar_campanha.py` e `analysis/verificacao_graficos.R` (novos);
- `workflow/campanha-formal2-etapa3-20261121.json`;
- `workflow/liberacao-campanha-formal2-etapa3-20261121.json`;
- `workflow/verificacao-campanha.sbatch`.

**Execução:**

1. Snapshot com `scripts/preparar_snapshot_piloto_v3.py . ~/cmp223-etapa3-runs/formal2-20261121 --plan
   workflow/campanha-formal2-etapa3-20261121.json --release workflow/liberacao-campanha-formal2-etapa3-20261121.json`.
2. Primeiro um host rápido (Sirius), para conferir o `verificacao.json`.
3. Depois todos os hosts: `python3 scripts/submeter_piloto_v3.py --root ~/cmp223-etapa3-runs/formal2-20261121`.

A campanha de 28/10 levou cerca de 35 h, limitada pela Draco3 na partição shared.

## Outras orientações das aulas que entram na análise final

- **Escolha entre média e mediana (Aula 20).** Depende do tipo da variável, do significado do total e da forma
  da distribuição.
  - O tempo é contínuo e o total tem significado (é o tempo gasto), então a média se justifica.
  - Se o histograma for muito assimétrico (right-skewed), a mediana é mostrada junto.
- **Variabilidade.** Toda média vem com IC95%. Não se usam barras de ± desvio padrão. O COV é calculado por
  condição.
- **Blocking (Aula 21).** Pinned × pageable no mesmo host e no mesmo job se compara pela diferença, nunca pela
  razão.
- **Hosts em ordem de hardware.** Na tabela e nos gráficos, os hosts ficam do pior para o melhor (geração e
  largura PCIe, GPU). O eixo Y é o tempo medido, começando do zero.

## Registro de execução (21/11/2026)

- Verificação oficial da campanha de 28/10 no PCAD: job Slurm **838997** (draco1, CPU, 9 min 34 s, COMPLETED/0). Resultado igual ao cálculo prévio: 36 de 442 jobs reprovados (8,1%), 26 por R1 e 12 por R2. Saídas versionadas em `results/verificacao/formal-20261028/` (`verificacao-jobs.csv`, `verificacao-resumo.json`, gráficos V1 a V4). Os arquivos `verificacao-celulas.csv.gz` e `verificacao-amostras.csv.gz` (24 MB) ficam fora do Git e são regenerados pelo mesmo comando.
- Campanha formal 2: snapshot `~/cmp223-etapa3-runs/formal2-20261121` (commit de origem 539d0e9). Teste de ponta a ponta na Sirius: job 838998, índice 1, gravou `verificacao.json` e o resumo no registro (aprovado; R1 = 6,25% das condições). Depois disso, os outros 10 hosts foram submetidos (índice 1 de cada um, encadeamento automático).
