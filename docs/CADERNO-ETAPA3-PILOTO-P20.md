# Caderno da Etapa 3 — piloto P20 v3

Registro datado das decisões operacionais e científicas do piloto P20 (J = 20 jobs × N = 30 repetições por plataforma). Pergunta do piloto: **a quantidade de testes (J jobs, N repetições) prevista precisa mudar para atingir IC95% com semi-amplitude relativa ≤ 5% em cada plataforma?** Campanha: `CMP223-E3-P20`, snapshot `/home/users/hhermany/cmp223-etapa3-piloto-runs/p20-20261027`, branch `etapa3-piloto`.

## Implantação do piloto P20 — 27/10/2026

Pedido de Henrique: adiantar a Etapa 3 executando o piloto para estimar se J ou N precisam mudar, a tempo de levar a resposta à apresentação da Etapa 2. O plano `workflow/piloto-v3-p20-20261027.json` implementa `workflow/plano-amostragem-v3-revisado-20261026.json` em snapshot novo, como pedia a retenção `workflow/revisao-metodo-v3.json`. A liberação `workflow/liberacao-piloto-p20-20261027.json` vale só para o piloto; a campanha formal continua retida.

Os 15 jobs v3 de 26/10 (Cidia 8, Sirius 3, Saude 2, Draco3 2) usam os mesmos fontes de medição por SHA256 (`ecf6d4…` CUDA, `0464fa…` HIP) e a mesma regra de sementes, `2610000 + índice + 100 × grupo`; contam no piloto e ficam fora da futura média formal. Decisão do autor: reaproveitá-los e, se sobrar tempo, refazê-los.

Os jobs rodam em sequência por host (nó exclusivo), sem parada antecipada por IC. Falha interrompe o host até revisão.

## Rastreabilidade no workload — 27/10/2026

Requisito do autor, alinhado às aulas de pesquisa reprodutível: cada teste identificado por diretório, timestamp e pacote comprimido. Cada job grava `results/<host>/CMP223-E3-P20_<host>_i<NN>_job<ID>_<início UTC>/` com `IDENTIFICACAO.json` (escrito no início e no fim: status, início, fim, duração, semente, commit, SHA256 de plano, worker, fonte, binário e CSV), gera `archives/<host>/<mesmo nome>.tar.gz` com `.sha256` e acrescenta uma linha em `registro-p20.jsonl`. Falhas também são identificadas, empacotadas e registradas. Os 15 jobs de 26/10 foram empacotados retroativamente no mesmo padrão, a partir do snapshot original sem alterá-lo; o SHA256 de cada CSV conferiu com o registrado.

## Encadeamento dos jobs — 27/10/2026

O comando de cada job passou a ser `worker && submetedor --chain-after $SLURM_JOB_ID`: ao terminar com sucesso, o job submete o próximo índice do mesmo host, que começa assim que o nó exclusivo libera. Antes, o próximo job dependia de uma passagem externa a cada 15 min. Falha não encadeia. Uma trava de arquivo impede índice duplicado entre o encadeamento e as passagens externas, que seguem como rede de segurança. Revisão registrada em `CAMPANHA.json`; a medição, o worker, o coletor e o plano não mudaram.

## QoS short no piloto — 27/10/2026

Observação: com 11 hosts, a QoS normal (5 jobs rodando, 10 na fila por usuário) deixava hosts livres parados com `QOSMaxJobsPerUserLimit`; o Lunaris esperou com o nó livre. A conta também tem a QoS short (até 2 h por job, 10 rodando, 25 na fila). Os jobs do piloto levam de 4 a 30 min, com tetos de no máximo 1 h.

Decisão: submeter o piloto na QoS short. Ganho: **dobra os jobs simultâneos de 5 para 10 e a fila de 10 para 25, permitindo que os hosts livres rodem em paralelo sem esperar vaga, o que reduz o tempo total do piloto para cerca de metade sem alterar medição, plano ou rastreabilidade.** Não altera a prioridade na fila de cada partição: só ocupa nós livres ou que liberem na vez normal. Os jobs já pendentes foram passados para short com `scontrol update`.
