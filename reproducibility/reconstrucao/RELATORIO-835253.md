# Reconstrução dos resultados: job 835253 (03/11/2026)

> **Correção de 04/11/2026.** A auditoria contra o enunciado (`docs/AUDITORIA-ETAPA3-20261104.md`, achados C1 e C2)
> mostrou que o script desta execução não apagava as saídas antes de regenerá-las: "idêntico" queria dizer "não mudou",
> e um arquivo que nenhum passo recriava também aparecia como idêntico. Além disso, a integridade conferida era só a de
> `dados/campanhas`. O script foi corrigido em 04/11 (apaga as saídas, inclui o piloto, os quatro cadernos, a figura de
> slide da formal e o deck, confere `dados/diagnosticos`); a reconstrução seguinte, com o script corrigido, substitui
> esta como evidência. O texto abaixo foi mantido, com as afirmações ajustadas ao que o script de então garantia.

**Conclusão.** A partir dos dados brutos versionados, o job 835253 refez as tabelas, figuras e cadernos cobertos pelo
script de então. Dos 59 arquivos de resultado comparados byte a byte com o Git, 58 ficaram idênticos. O único diferente, o
`resumo.json` da análise formal, só muda em dois metadados: a data de geração e o caminho de leitura dos dados. Os 467
valores restantes são iguais, conferidos campo a campo.

Saída bruta do job: [`RELATORIO-835253.txt`](RELATORIO-835253.txt). Script: [`scripts/reconstruir_resultados.sbatch`](../../scripts/reconstruir_resultados.sbatch).

## Execução

| Item | Valor |
|---|---|
| Job Slurm | 835253, `COMPLETED`, 8 min 07 s (18:02 a 18:10, horário de Brasília) |
| Nó | draco6 (partição `shared`, QoS `medium`); nenhum passo rodou no nó de acesso |
| Commit reconstruído | `018cc05` (03/11/2026 18:01), numa cópia limpa (`git worktree`), descartada ao fim |
| Ambiente | R, tidyverse e RMarkdown do pack Guix 832008; Python da biblioteca padrão |
| Dados de entrada | `dados/campanhas/` (integridade conferida no passo 1: **OK**) e `dados/diagnosticos/` (não conferido pelo script de então; conferido em 04/11: **OK**) |

## O que foi refeito

| Passo | O que gera |
|---|---|
| 1 | conferência das somas SHA256 dos dados brutos |
| 2 e 3 | médias por job; precisão de cada condição pela média e pela mediana (meta de 5%) |
| 4 e 5 | tabela de ambiente; distribuição das repetições e controles lidos em cada job |
| 6 e 7 | dados das figuras da Etapa 2; efeitos e alocação de variação (R) |
| 8 e 9 | cadernos RMarkdown de modelos e da campanha formal |
| 10 e 11 | projeto experimental; diagnóstico do Lunaris; replicação, validação cruzada e NUMA |
| 11c e 11d | resposta à pergunta; cópia pela CPU, auditoria do enlace, modelo em dados novos e auditoria das saídas |
| 12 e 13 | tabelas e figuras do relatório |
| 14 | comparação de cada arquivo com a versão do Git |

## Resultado da comparação

| Grupo | Arquivos idênticos |
|---|---|
| Análise formal (`analise-final-20261030T0200Z`, médias por job, ambiente) | 6 de 7 |
| Distribuição e controles | 7 |
| Efeitos e modelos de custo | 11 |
| Complementares: replicação, validação cruzada, NUMA, Lunaris, cópia pela CPU, enlace | 14 |
| Resposta à pergunta e auditoria das saídas | 7 |
| Tabelas do relatório, figuras da Etapa 2 e projeto experimental | 13 |
| **Total** | **58 de 59** |

**O arquivo diferente.** Para confirmar a natureza da diferença, o `resumo.json` foi regenerado de novo num job à parte
(835281, draco6, 2 min 38 s, com o mesmo script e os mesmos dados, inalterados desde `018cc05`) e comparado campo a campo
com o do Git:

| Campo | No Git | Na reconstrução |
|---|---|---|
| `generated_utc` | 2026-10-30T02:03:35Z | data da nova execução |
| `snapshot` | `~/cmp223-etapa3-runs/formal-20261028` (coleta original) | `dados/campanhas/formal-20261028` (cópia versionada) |
| os demais 467 campos | iguais | iguais |

São metadados da execução, não resultados. O mesmo ocorreu nas reconstruções anteriores.

**Arquivos não comparados byte a byte.** 20 arquivos HTML, PDF e PNG foram regenerados, mas embutem data ou detalhes do
ambiente e mudam a cada execução; para eles só se confere que foram gerados. Os números que eles mostram vêm dos CSV e JSON
acima, que são idênticos. O log traz avisos de `setlocale` (`C.UTF-8`) no ambiente do R, sem efeito nas saídas.

## Histórico das reconstruções

| Job | Data | Commit | Idênticos | Diferentes |
|---|---|---|---|---|
| 834999 | 02/11 | `955ad3e` | 38 | 1: `resumo.json`, só metadados |
| 835043 | 02/11 | `5a38122` | 52 | 1: `resumo.json`, só metadados |
| 835249 | 03/11 | `b9262f9` | 57 | 2: `resumo.json` e `auditoria-saidas.json`; a auditoria tinha saída não determinística, corrigida em `018cc05` |
| **835253** | **03/11** | **`018cc05`** | **58** | **1: `resumo.json`, só metadados** |

O número de arquivos cresceu conforme novas análises entraram no script. Desde a correção da auditoria das saídas, a
reconstrução é idêntica em todos os resultados.

## O que esta reconstrução não cobre

Ela certifica o commit `018cc05`. Os commits seguintes, todos de 03/11, mudaram resultados que ela não viu:

- `504d8e0` e `117b38f`: auditoria do enlace com Hype5 e Grace2 (dados novos e `enlace-gpus.csv` regenerado);
- `5bd95b7` e `a9fd938`: rótulos das figuras alinhados aos termos da Etapa 1 e figuras novas 18 e 19;
- os demais são texto do relatório e do deck.

Para certificar o estado atual, basta rodar a reconstrução de novo no commit mais recente (cerca de 8 minutos).

## Como repetir

Na raiz do repositório, no PCAD:

```
sbatch scripts/reconstruir_resultados.sbatch
```

O resultado fica em `reproducibility/reconstrucao/RELATORIO-<job>.txt`.
