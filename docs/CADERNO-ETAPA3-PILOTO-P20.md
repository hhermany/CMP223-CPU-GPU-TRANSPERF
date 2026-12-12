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

## Primeiro resultado do piloto: quantos testes por host — 27/10/2026, 14h59 BRT

Recorte: `registro-p20.jsonl` em 27/10/2026 17:59 UTC; análise `manuscript/etapa3-piloto-p20/analise-20261027T1759Z/` (código `analysis/piloto_p20.py` e `analysis/piloto_p20_custo_n.py`). Sirius, Lunaris, Cidia e Grace2 completaram J = 20; Saude e Blaise estavam com 15 e Draco3 com 10 (ainda em execução); Tupi4, Poti2, Beagle e Hype5, sem jobs (nós ocupados por outros usuários). Nenhuma falha. Validação do código: reproduz o caderno v3 para a Cidia J = 8 (160/160 condições na meta, maior h_rel 4,52%; J(N) 1487/129/38/13/8).

**Pergunta:** a quantidade de testes prevista (N = 30 repetições por condição dentro do job, J = 20 jobs no piloto) precisa mudar para IC95% com semi-amplitude relativa ≤ 5% em cada condição?

| Host | J feito | Condições na meta | J necessário com N = 30 (pior condição) | Idem com σ no limite superior 95% |
|---|---:|---:|---:|---:|
| sirius | 20 | 160/160 | 8 | 12 |
| saude | 15 | 160/160 | 11 | 21 |
| blaise | 15 | 160/160 | 10 | 18 |
| lunaris | 20 | 160/160 | 16 | 28 |
| cidia | 20 | 159/160 | 23 | 41 |
| grace2 | 20 | 158/160 | 63 | 115 |
| draco3 | 10 | 154/160 | 80 | 212 |

**Evidência:** as condições que exigem J > 20 são todas de volume pequeno (1 a 64 KiB), em H2D, sobretudo K = 1 e K = 4. Nelas, a variância entre jobs estimada é de 0% a 14% da variância da média do job, com uma exceção de 45% na Draco3 (64 KiB, pageable, H2D, K = 4): a dispersão vem de picos ocasionais dentro do job, não de diferenças entre alocações. A autocorrelação lag-1 entre repetições consecutivas da mesma condição tem mediana entre −0,03 e +0,01 por host e não passa de 0,3 em nenhuma das 1.120 condições analisadas; o pressuposto de repetições aproximadamente independentes dentro do job é plausível nestes dados. O custo de um job é quase todo fixo (compilação, aquecimento, verificação e registro de ambiente): na Cidia, cerca de 882 s fixos contra 1,1 s por repetição da grade.

**Método:** Kalibera & Jones (2013), *Rigorous Benchmarking in Reasonable Time*, tratam experimentos em níveis (repetições dentro de execuções e execuções repetidas). Um experimento inicial estima a variância de cada nível, e o número ótimo de repetições no nível inferior é r = ⌈√((c_superior/c_inferior)·(σ²_inferior/σ²_superior))⌉. O P20 é esse experimento inicial. Nas condições críticas, σ²_entre ≈ 0 e c_job/c_rep ≈ 800, o que leva o N ótimo a centenas: a regra indica repetir mais dentro do job e não abrir mais jobs. Jain (1991), cap. 13, fundamenta o tamanho de amostra pelo IC da média; aqui a unidade amostral continua sendo a média do job, como fixado no plano.

**Custo estimado da campanha formal para cumprir a meta nas 160 condições** (J mínimo 10; extrapolação para N > 30 pelos componentes de variância):

| Host | N = 30 | N = 100 | N = 200 |
|---|---|---|---|
| sirius | J 10 · 0,7 h | J 10 · 0,7 h | J 10 · 0,8 h |
| saude | J 11 · 2,6 h | J 11 · 2,7 h | J 11 · 2,9 h |
| blaise | J 10 · 2,0 h | J 10 · 2,2 h | J 10 · 2,3 h |
| lunaris | J 16 · 1,1 h | J 13 · 1,0 h | J 12 · 1,1 h |
| cidia | J 23 · 5,8 h | J 10 · 2,8 h | J 10 · 3,1 h |
| grace2 | J 64 · 6,7 h | J 21 · 2,3 h | J 12 · 1,5 h |
| draco3 | J 80 · 30,2 h | J 34 · 13,9 h | J 24 · 10,9 h |
| **Total (7 hosts)** | **≈ 49 h** | **≈ 26 h** | **≈ 23 h** |

**Interpretação permitida:** com N = 30, a meta de 5% exige de 8 a 80 jobs conforme o host; o número de testes previsto precisa ser fixado por host, e não uniforme. Pela regra de Kalibera & Jones, aumentar N é a forma metodologicamente indicada e mais barata de atingir a meta nos hosts com picos em volumes pequenos (Cidia, Grace2, Draco3): com N = 100, o custo total cai para cerca de metade.

**O que ainda não se pode afirmar:** que N = 100 atingirá a meta (é extrapolação da variância dentro do job, supõe a mesma distribuição dos picos); que as projeções valem para outros dias ou estados do cluster (o piloto cobre 26 e 27/10); que os 4 hosts ainda sem jobs seguem o mesmo padrão; e as projeções de Saude, Blaise e Draco3 ainda mudam até J = 20.

**Decisão:** nenhuma mudança no plano agora. Proposta de emenda para a campanha formal, a decidir com todos os 11 hosts no piloto: fixar N por host pela regra de Kalibera & Jones (candidato N = 100 nos hosts com condições críticas) e J pela projeção correspondente, com mínimo de 10 jobs; registrar a emenda antes da coleta formal. O piloto continua até J = 20 em todas as plataformas, sem alteração.

## Corrente de dependências do Slurm no lugar da rotina externa — 27/10/2026

Problema: o encadeamento ao fim do job dependia de uma rotina de passagens no Mac como rede de segurança. Essa rotina precisava ser interrompida à mão (uma vez com `pkill`), dependia do Mac acordado e teve um defeito de registro local. O autor pediu uma solução de praxe, em que os testes terminem sozinhos ao concluir.

Decisão: a corrente passa a ser do próprio Slurm. Cada job, **ao começar**, enfileira o próximo índice do mesmo host com `--dependency=afterok:<este job> --kill-on-invalid-dep=yes`. O sucessor começa assim que o atual termina com sucesso e já está na fila, o que guarda a vez nas partições disputadas. Se o atual falhar, o Slurm cancela o sucessor e o host para para revisão. No índice 20 não há sucessor, e a corrente termina sem nenhum processo para encerrar. A corrente usa no máximo 2 tarefas por host (22 para 11 hosts), dentro do limite de 25 da QoS short. A rotina do Mac foi encerrada pelo controle de tarefas da sessão; não há processo externo.

Operação: `scripts/estado_piloto_v3.py --root <snapshot>` mostra, somente leitura, o estado de cada host (COMPLETO, CORRENTE, ÚLTIMO, AGUARDANDO NÓ, FALHA, PARADO). `scripts/submeter_piloto_v3.py --root <snapshot>` inicia ou retoma, é idempotente e seguro de repetir. Os jobs submetidos antes desta revisão terminam com o modo antigo (`--chain-after`), mantido por compatibilidade; o job seguinte de cada host já entra na corrente nova.

Verificação antes de aplicar: simulações do modo sucessor (o i18 enfileira o i19; nenhum índice duplicado), uma passagem simulada sem novos jobs nem falsas falhas, e `sbatch --test-only` aceitando `--dependency=afterok` com `--kill-on-invalid-dep=yes` (Slurm 23.02.6). A simulação expôs e corrigiu um falso positivo de falha: o job que chama o modo sucessor era excluído também da detecção de falhas.

## Resultado com 9 hosts completos: precisaremos de mais testes? — 27/10/2026, 21h BRT

Recorte: análise `manuscript/etapa3-piloto-p20/analise-20261027T2359Z/` (`registro-p20.jsonl` em 27/10/2026 23:59 UTC). Completos com J = 20: Cidia, Sirius, Lunaris, Saude, Blaise, Grace2, Tupi4, Draco3 e Poti2. Beagle com 12 jobs e Hype5 com 0, ambos em execução ou na fila. Nenhuma falha em 192 jobs.

| Host | Condições na meta (J = 20) | J necessário, N = 30 | J necessário, N = 100 | Custo estimado, N = 100 |
|---|---:|---:|---:|---:|
| sirius | 160/160 | 8 | 10 | 0,7 h |
| blaise | 160/160 | 8 | 10 | 2,2 h |
| saude | 160/160 | 10 | 10 | 2,5 h |
| poti2 | 160/160 | 11 | 10 | 1,0 h |
| lunaris | 160/160 | 16 | 13 | 1,0 h |
| beagle (J = 12) | 158/160 | 16 | 10 | 5,5 h |
| cidia | 159/160 | 23 | 10 | 2,8 h |
| grace2 | 158/160 | 63 | 21 | 2,3 h |
| draco3 | 154/160 | 51 | 24 | 9,8 h |
| tupi4 | 155/160 | 1087 | 330 | 31,0 h |

J mínimo de 10 em todas as projeções; extrapolação para N > 30 pelos componentes de variância, como na entrada anterior. A projeção da Draco3 caiu de 80 (J = 10) para 51 (J = 20): com poucos jobs, a projeção era instável.

**Tupi4 — evidência:** as cinco condições com J > 20 (1 a 64 KiB, H2D e D2H, K = 4 e 16) têm variância entre jobs nula (0 a 0,3%). Em 19 de 20 jobs, a dispersão dentro do job é mínima (por exemplo, 16 KiB pageable H2D K = 4: mediana 0,0136 ms, máximo ≤ 0,016 ms). Em poucos jobs, uma única repetição de 30 fica de 40 a 150 vezes acima da mediana (job 833623: 1,913 ms; job 833602: 1,064 ms; job 833637: 0,683 ms; job 833605: 0,577 ms), o que eleva a média daquele job em até 5,7 vezes. A autocorrelação lag-1 é próxima de zero; os picos são isolados. Picos do mesmo tipo, menos frequentes, explicam as condições críticas de Cidia, Grace2 e Draco3.

**Interpretação permitida:** para 9 dos 10 hosts com dados, a quantidade de testes do piloto é adequada e a campanha formal é viável com J de 10 a 24 por host com N = 100 (cerca de 28 h no total), ou de 8 a 63 com N = 30. No Tupi4, com a média como estimando, a meta de 5% nas condições de volume pequeno não é atingível com um número razoável de testes: a largura do IC é dominada por picos raros, e mais repetições só a reduzem lentamente.

**O que ainda não se pode afirmar:** a causa dos picos (sistema operacional, driver, interrupções ou outra); que eles ocorram com a mesma frequência em outros dias; que a mediana ou outro estimando robusto atinja a meta (não calculado aqui); os resultados de Beagle e Hype5.

**Decisão:** o piloto não precisa de mais jobs; segue até J = 20 em Beagle e Hype5, sem alteração. Para a campanha formal, a emenda proposta ganha um ponto que só o autor pode decidir, antes da coleta: nos volumes pequenos, manter a média como estimando e declarar que a meta não é atingível no Tupi4 (e marginal em outros hosts), ou acrescentar um estimando robusto pré-especificado (por exemplo, mediana com IC não paramétrico, como recomendam Hoefler & Belli, SC'15, para dados não normais), mantendo a média e todos os extremos no relatório. Nenhuma observação é removida em nenhum caso.

## ERRATA: custo por repetição e recomendação de N = 100 — 27/10/2026, 22h BRT

**O que estava errado:** nas duas entradas anteriores, o custo de uma repetição da grade foi estimado pela soma das janelas cronometradas (≈ 1,1 s na Cidia), e o resto da duração do job foi tratado como custo fixo (≈ 882 s). Daí vieram as afirmações de que N = 100 custaria "quase o mesmo tempo por job" e de que a campanha cairia de ≈ 49 h para ≈ 26 h. **Ambas estão erradas.**

**Como foi detectado:** o primeiro job da confirmação N = 100 na Cidia (833676) foi encerrado pelo Slurm no limite de 30 min (sacct TIMEOUT, 00:30:27) com 9.600 linhas, isto é, 60 repetições completas da grade. A primeira medição saiu 36 s após o início do job; as 60 repetições levaram ≈ 1.790 s, cerca de 29,8 s cada. Cada repetição inclui preparação dos buffers, verificação de integridade e sincronização, além da janela cronometrada. No piloto, 36 s + 30 × 29,3 s ≈ 914 s, que é a duração média observada na Cidia.

**Correção:** `analysis/piloto_p20.py` passa a usar custo fixo de 36 s por job (medido no job 833676) e custo por repetição = (duração média − 36 s)/N. Custo por repetição corrigido: Sirius 6,6 s, Lunaris 6,9 s, Poti2 9,5 s, Tupi4 9,3 s, Grace2 11,3 s, Blaise 23,4 s, Saude 27,3 s, Cidia 29,3 s, Draco3 44,1 s, Beagle 60,3 s. Com c_job/c_rep ≈ 1, o custo total é quase proporcional a J × N.

**Custo corrigido da campanha formal** (J mínimo 10; análise `manuscript/etapa3-piloto-p20/analise-20261028T0052Z-custo-corrigido/`):

| Host | N = 30 | N = 50 | N = 100 |
|---|---|---|---|
| sirius | J 10 · 0,7 h | J 10 · 1,0 h | J 10 · 1,9 h |
| poti2 | J 11 · 1,0 h | J 10 · 1,4 h | J 10 · 2,7 h |
| lunaris | J 16 · 1,1 h | J 14 · 1,5 h | J 13 · 2,6 h |
| blaise | J 10 · 2,0 h | J 10 · 3,3 h | J 10 · 6,6 h |
| saude | J 10 · 2,4 h | J 10 · 3,9 h | J 10 · 7,7 h |
| cidia | J 23 · 5,8 h | J 15 · 6,2 h | J 10 · 8,2 h |
| grace2 | J 64 · 6,7 h | J 40 · 6,7 h | J 21 · 6,8 h |
| beagle (J = 13) | J 15 · 7,7 h | J 11 · 9,3 h | J 10 · 16,8 h |
| draco3 | J 51 · 19,3 h | J 36 · 22,4 h | J 24 · 29,7 h |
| **Total (9 hosts)** | **≈ 47 h** | **≈ 56 h** | **≈ 83 h** |
| tupi4 | J 1087 · 95 h | J 655 · 91 h | J 330 · 89 h |

**Interpretação corrigida:** com o custo real, N = 30 (a escolha da Etapa 1) é o mais barato ou empata em todos os hosts. A regra de Kalibera & Jones continua válida, mas com c_job/c_rep ≈ 1 ela não favorece aumentar N: o ganho de precisão por repetição a mais custa o mesmo que o de um job a mais, e mais jobs também cobrem a variação entre alocações. **Recomendação corrigida: manter N = 30 e fixar J por host pela projeção do piloto.** A observação sobre os picos raros do Tupi4 não depende do custo e continua válida.

**Rastreabilidade de jobs encerrados por tempo:** o job 833676 não tinha sido registrado nem empacotado, porque o worker não tratava o SIGTERM que o Slurm envia no limite de tempo (KillWait = 30 s no PCAD). O worker passa a tratar SIGTERM: grava `IDENTIFICACAO.json` com status `TEMPO_ESGOTADO`, número de linhas parciais, pacote `.tar.gz` e linha no registro. O job 833676 foi registrado depois do fato por `scripts/registrar_tempo_esgotado.py`, a partir do sacct, sem alterar os dados medidos (pacote SHA256 `26990caff03d…`). A corrente funcionou como previsto: o sucessor 833677 foi cancelado pelo Slurm (`--kill-on-invalid-dep`).

**Decisão:** a confirmação N = 100 × J = 10 na Cidia fica encerrada como registrada (1 job, TEMPO_ESGOTADO); sua premissa de custo estava errada. Uma nova confirmação, com a recomendação corrigida, deve ser registrada antes da coleta.

## Teste do registro de jobs encerrados por tempo — 28/10/2026

Pergunta: um job encerrado pelo Slurm no limite de tempo fica identificado, empacotado e registrado? Campanha de teste `CMP223-E3-TESTE-SIGTERM`, Lunaris, dados não usados em nenhuma análise.

1. Job 833685 (limite de 60 s, tratamento de SIGTERM só no worker): **não se registrou**. O Slurm sinaliza o shell do `--wrap`; o shell morre e o Python é encerrado junto. Registrado depois do fato com `scripts/registrar_tempo_esgotado.py` (1.295 linhas parciais).
2. Correção: o worker substitui o shell (`exec`) e recebe SIGTERM antes do limite (`--signal=B:TERM@60`). Job 833686 (limite de 120 s): **registrou-se**. Status `TEMPO_ESGOTADO`, 462 linhas parciais, pacote com SHA256 conferido, erro `TempoEsgotado` no registro. O sinal chegou aos 31 s (o Slurm entrega o aviso com granularidade de até 60 s); como o worker encerra antes do limite, o sacct marca FAILED, e o motivo fica no `IDENTIFICACAO.json`.

Evidência: `manuscript/etapa3-confirmacao/teste-sigterm-lunaris-20261028/`. A confirmação no Lunaris e as campanhas seguintes usam a correção; o piloto P20 já em andamento (Beagle, Hype5) segue com a versão anterior do worker, com tetos medidos que não foram atingidos em nenhum dos 192 jobs.

## Resultado da confirmação no Lunaris: N = 30 × J = 28 — 28/10/2026

Plano registrado antes da coleta: `workflow/confirmacao-lunaris-n30-j28-20261028.json` (commit `a7b752f`). Campanha `CMP223-E3-CONF-LUNARIS`, 28 jobs de 28/10/2026 00:59 a 02:52 UTC, todos completos, 28 pacotes com SHA256 conferido, nenhuma falha. Evidência: `manuscript/etapa3-confirmacao/conf-lunaris-n30-j28-20261028/`.

**Pergunta:** com 30 repetições e 28 jobs, o Lunaris atinge IC95% com semi-amplitude relativa ≤ 5% (meta da Etapa 1, Jain cap. 13) nas 160 condições?

| | Previsão (antes da coleta) | Observado |
|---|---:|---:|
| Condições na meta | 160/160 | **159/160** |
| Maior h_rel | 3,61% | **5,01%** |
| Condição de maior h_rel | 64 KiB, pageable, H2D, K = 1 | **a mesma** |
| Mediana de h_rel nas 160 condições | — | 0,96% |

**Evidência sobre a condição acima da meta:** o piloto identificou corretamente a condição mais difícil, mas subestimou sua variabilidade. No job 3 (833689), essa condição ficou lenta do começo ao fim (mediana dentro do job 0,0331 ms, contra 0,0190 ms nos outros 27); não foi um pico isolado. O mesmo job não foi mais lento nas demais condições pequenas pageable (razão média 1,04, dentro da faixa dos outros jobs), e todos os 28 jobs rodaram fixados na CPU 0. Sem esse job, h_rel seria 2,05%: cálculo só descritivo, o job não é removido. Causa não identificada.

**Interpretação permitida:** a quantidade de testes projetada pelo piloto (30 repetições e J conservador de 28) atingiu a meta em 159 das 160 condições em dados novos; a única exceção ficou 0,01 ponto percentual acima da meta, na condição que o próprio piloto apontou como a mais difícil. Isso confirma o método de dimensionamento e mostra o seu limite: uma alocação ocasionalmente diferente numa condição pequena basta para levar o IC ao limite. É variação entre alocações, que é exatamente o que J deve cobrir.

**O que não se pode afirmar:** que todas as condições atinjam a meta com J = 28 em outra campanha; a causa do comportamento do job 3; que o resultado do Lunaris se transfira para outros hosts sem confirmação própria.

**Decisão:** confirmação encerrada e relatada como saiu (159/160). Para a campanha formal, a margem do J conservador é necessária e deve ser mantida; nas condições pequenas pageable, o resultado reforça usar o J do limite superior do desvio, não o pontual.

## Resultado final do piloto P20: 11 hosts, 220 jobs — 28/10/2026

Piloto concluído: 220 de 220 jobs (11 hosts × 20), nenhuma falha, de 26/10/2026 20:01 UTC a 28/10/2026. Todas as correntes do Slurm terminaram sozinhas no índice 20. Análise final em job de CPU no Slurm (833774, 2 min 40 s): `manuscript/etapa3-piloto-p20/analise-final-20261028/`, com resumo, 1.760 condições, custo por N, recorte do registro, log e SHA256.

**Pergunta:** quantos jobs, com N = 30 repetições, cada host precisa para IC95% com semi-amplitude relativa ≤ 5% (meta da Etapa 1, Jain cap. 13) em todas as 160 condições?

| Host | GPU | Condições na meta com J = 20 | J necessário (estimativa pontual) | J conservador (σ no limite superior 95%) | Pior condição | Duração do job |
|---|---|---:|---:|---:|---|---:|
| sirius | RX 7900 XT | 160/160 | 8 | 12 | 16 MiB pageable D2H K1 | 3,9 min |
| blaise | Tesla P100 | 160/160 | 8 | 13 | 64 KiB pinned D2H K1 | 12,3 min |
| saude | GTX 1080 Ti | 160/160 | 10 | 16 | 4 MiB pageable D2H K1 | 14,2 min |
| poti2 | RTX 4070 | 160/160 | 11 | 18 | 256 KiB pageable D2H K1 | 5,3 min |
| beagle | GTX 1080 Ti | 160/160 | 11 | 19 | 1 KiB pageable D2H K1 | 30,7 min |
| hype5 | Tesla K80 | 160/160 | 14 | 23 | 4 KiB pageable H2D K1 | 14,5 min |
| lunaris | RX 7900 XT | 160/160 | 16 | 28 | 64 KiB pageable H2D K1 | 4,1 min |
| cidia | RTX 2080 Ti | 159/160 | 23 | 41 | 4 KiB pageable H2D K4 | 15,2 min |
| draco3 | Tesla K20m | 154/160 | 51 | 93 | 16 KiB pageable H2D K4 | 22,7 min |
| grace2 | L40S | 158/160 | 63 | 115 | 4 KiB pinned H2D K1 | 6,2 min |
| tupi4 | RTX 4090 | 155/160 | 1087 | 2039 | 16 KiB pageable H2D K4 | 5,3 min |

**Interpretação permitida:** com N = 30, 7 dos 11 hosts atingem a meta em todas as condições com até 20 jobs, e o J necessário vai de 8 a 16 nesses hosts. Cidia, Draco3 e Grace2 precisam de mais jobs em poucas condições de volume pequeno. No Tupi4, picos raros dentro do job (ver entrada de 27/10, 21h) tornam a meta da média inviável em 5 condições. A confirmação no Lunaris (28 jobs novos, J conservador) atingiu a meta em 159/160 condições, com a exceção em 5,01% na condição que o piloto apontou como a mais difícil. Conclusão para a campanha formal: manter N = 30 e fixar J por host, com o J conservador como referência.

**O que não se pode afirmar:** que as projeções valham para outras datas ou estados do cluster (o piloto cobre 26 a 28/10); a causa dos picos e das alocações divergentes; que J conservador garanta a meta em todas as condições (a confirmação no Lunaris mostra que pode ficar no limite).

**Pendência para a campanha formal (decisão do autor):** o estimando nos volumes pequenos (média, como na proposta, mais um estimando robusto pré-registrado, ou só a média declarando a meta inviável no Tupi4) e o J por host (pontual ou conservador). Registrar essas escolhas antes da coleta formal.

## Campanha formal: primeiros hosts completos — 28/10/2026, 13h BRT

Campanha `CMP223-E3-FORMAL` (plano `workflow/campanha-formal-etapa3-20261028.json`, registrado antes da coleta; decisão em `docs/DECISAO-CAMPANHA-FORMAL-ETAPA3.md`). Recorte de 28/10/2026 16:14 UTC, 162 jobs, nenhuma falha. Análise: `manuscript/etapa3-formal/analise-parcial-20261028T1614Z/` (jobs Slurm 834004 e seguinte). Só os hosts com o J planejado completo são interpretados; os demais ainda estão em execução.

| Host | J | Média: condições na meta | Maior h_rel (média) | Mediana por job: condições na meta |
|---|---:|---:|---:|---:|
| sirius | 12 | 160/160 | 3,57% | 160/160 |
| tupi4 | 51 | 160/160 | 4,89% | 160/160 |
| lunaris | 28 | 153/160 | 11,29% | 153/160 |

**Tupi4:** os picos raros que tornavam a meta da média inviável no piloto foram menos frequentes nesta sessão; com J = 51 (definido pelo estimando secundário), a média também atingiu a meta nas 160 condições. A frequência dos picos variou entre sessões; não se afirma que a média atinja a meta em outra data.

**Lunaris, evidência:** as 7 condições fora da meta são todas pageable D2H, de 256 KiB a 16 MiB. Em todas, um único job, 833832 (índice 13, início 12:13 UTC), ficou de 1,9 a 2,7 vezes acima da mediana geral, com a mediana dentro do próprio job também deslocada: não são picos isolados, a alocação inteira foi mais lenta nesse caminho. No mesmo job, pageable H2D e as duas direções pinned ficaram entre 0,91 e 1,06 da mediana geral; CPU fixada 0, como nos demais. A variância entre jobs responde por 98–100% da variância da média nessas condições, e não há tendência temporal (correlação com a ordem ≈ 0). Hipótese, não medida: em pageable D2H, o driver copia para um buffer intermediário e depois, pela CPU, para a memória paginável; um estado diferente da memória ou da CPU do host naquela alocação afetaria só esse caminho.

**Interpretação permitida:** com o J fixado antes da coleta, Sirius e Tupi4 atingiram a meta nas 160 condições nos dois estimandos. No Lunaris, a meta não foi atingida em 7 condições por uma alocação anômala, que nenhum dos dois estimandos absorve, porque o efeito é entre jobs e não dentro do job. É exatamente o tipo de variação que a replicação entre alocações deve revelar.

**Decisão:** conforme o plano, nenhum job é removido e nenhum job extra é rodado para atingir a meta. O Lunaris é relatado com 153/160 e a precisão atingida em cada condição. A causa da alocação anômala fica como questão aberta para a Etapa 3 (por exemplo, comparar o estado do host registrado em state-before/state-after desse job com o dos demais).

## Campanha formal: 5 hosts completos — 28/10/2026, 14h30 BRT

Recorte de 28/10/2026 17:22 UTC, 181 jobs, nenhuma falha. Análise: `manuscript/etapa3-formal/analise-parcial-20261028T1722Z/` (job Slurm 834032).

| Host | J | Média: na meta | Maior h_rel (média) | Mediana por job: na meta | Condições fora (média) |
|---|---:|---:|---:|---:|---|
| sirius | 12 | 160/160 | 3,57% | 160/160 | — |
| tupi4 | 51 | 160/160 | 4,89% | 160/160 | — |
| saude | 22 | 159/160 | 5,56% | 160/160 | 4 KiB pageable D2H K1 |
| hype5 | 23 | 159/160 | 6,83% | 160/160 | 16 KiB pinned D2H K1 |
| lunaris | 28 | 153/160 | 11,29% | 153/160 | 7 pageable D2H (job 833832) |

**Interpretação permitida:** em Saude e Hype5, a única condição fora da meta pela média está dentro da meta pela mediana por job, o padrão dos picos raros dentro do job, que o estimando secundário foi definido para revelar. No Lunaris, o desvio é de uma alocação inteira (entrada anterior) e afeta os dois estimandos. Nos 5 hosts, 791 das 800 condições atingiram a meta pela média e 793 de 800 pela mediana.

## Campanha formal: 8 hosts completos — 28/10/2026, 23h BRT

Recorte de 29/10/2026 02:22 UTC, 347 jobs, nenhuma falha. Análise: `manuscript/etapa3-formal/analise-parcial-20261029T0222Z/` (job Slurm 834258). Completos: Sirius, Blaise, Saude, Hype5, Poti2, Lunaris, Cidia e Tupi4; em execução: Grace2 (80/115), Beagle (13/19), Draco3 (39/93).

| Host | J | Média: na meta | Maior h_rel (média) | Mediana por job: na meta |
|---|---:|---:|---:|---:|
| sirius | 12 | 160/160 | 3,57% | 160/160 |
| blaise | 13 | 160/160 | 4,80% | 160/160 |
| poti2 | 25 | 160/160 | 2,81% | 160/160 |
| cidia | 41 | 160/160 | 4,80% | 160/160 |
| tupi4 | 51 | 160/160 | 4,89% | 160/160 |
| saude | 22 | 159/160 | 5,56% | 160/160 |
| hype5 | 23 | 159/160 | 6,83% | 160/160 |
| lunaris | 28 | 153/160 | 11,29% | 153/160 |
| **Total (8 hosts)** | | **1.271/1.280** | | **1.273/1.280** |

**Interpretação permitida:** com N e J fixados antes da coleta, 99,3% das condições atingiram a meta pela média e 99,5% pela mediana por job. Cidia, que no piloto precisava de mais jobs que o planejado no lote J8, atingiu 160/160 com J = 41. As 9 condições fora da meta pela média se dividem em dois casos já descritos: picos raros dentro do job (Saude e Hype5, absorvidos pela mediana) e uma alocação inteira mais lenta no Lunaris (7 condições pageable D2H, job 833832, não absorvidas por nenhum estimando).

## Campanha formal concluída: 11 hosts, 442 jobs — 29/10/2026

Campanha `CMP223-E3-FORMAL` concluída: 442 de 442 jobs, de 28/10/2026 11:24 UTC a 29/10/2026, nenhuma falha e nenhum tempo esgotado. Cada job tem diretório identificado, `IDENTIFICACAO.json`, pacote `.tar.gz` com SHA256 conferido e linha em `registro-formal.jsonl`. Todas as correntes do Slurm terminaram sozinhas no J planejado. Análise final: `manuscript/etapa3-formal/analise-final-20261030T0200Z/` (job Slurm 834504).

| Host | GPU | J | Média: na meta | Maior h_rel (média) | Mediana por job: na meta |
|---|---|---:|---:|---:|---:|
| sirius | RX 7900 XT | 12 | 160/160 | 3,57% | 160/160 |
| blaise | Tesla P100 | 13 | 160/160 | 4,80% | 160/160 |
| beagle | GTX 1080 Ti | 19 | 159/160 | 6,59% | 160/160 |
| saude | GTX 1080 Ti | 22 | 159/160 | 5,56% | 160/160 |
| hype5 | Tesla K80 | 23 | 159/160 | 6,83% | 160/160 |
| poti2 | RTX 4070 | 25 | 160/160 | 2,81% | 160/160 |
| lunaris | RX 7900 XT | 28 | 153/160 | 11,29% | 153/160 |
| cidia | RTX 2080 Ti | 41 | 160/160 | 4,80% | 160/160 |
| tupi4 | RTX 4090 | 51 | 160/160 | 4,89% | 160/160 |
| draco3 | Tesla K20m | 93 | 160/160 | 3,21% | 160/160 |
| grace2 | L40S | 115 | 160/160 | 1,68% | 160/160 |
| **Total** | | **442** | **1.750/1.760 (99,4%)** | | **1.753/1.760 (99,6%)** |

**Interpretação permitida:** com N = 30 e J por host fixados antes da coleta a partir do piloto P20, 99,4% das 1.760 combinações host × condição atingiram a meta da Etapa 1 (IC95% com semi-amplitude relativa ≤ 5%, Jain cap. 13) pelo estimando principal e 99,6% pelo secundário. Oito hosts atingiram a meta pela mediana em todas as condições, e sete também pela média. Das 10 exceções pela média, 3 (Beagle, Saude e Hype5, uma condição cada, todas com 16 KiB ou menos) são de picos raros dentro do job, absorvidos pela mediana; as outras 7 são de uma única alocação mais lenta no Lunaris (job 833832, pageable D2H de 256 KiB a 16 MiB), não absorvida por nenhum estimando, porque o efeito é entre jobs. Draco3 e Grace2, que exigiram os maiores J, ficaram com folga (3,21% e 1,68%): o J conservador, dimensionado pelos dois estimandos, foi mais que suficiente para a média nessa sessão.

**O que não se pode afirmar:** que os mesmos J bastem em outras datas (a frequência dos picos variou entre o piloto e a campanha formal); a causa dos picos e da alocação anômala do Lunaris; cobertura simultânea das 160 condições (os ICs são individuais); comparações causais entre GPUs (as configurações mudam CPU, driver, sistema e GPU juntos).

**Próximos passos da Etapa 3:** análise dos efeitos B × M × D × K com os dados formais (curvas, interações, regimes), investigação do job 833832 pelo estado do host registrado, e relatório final ACM.

## Investigação do job 833832 (Lunaris) — 29/10/2026

Pergunta: o estado do host registrado antes e depois do job 833832 distingue esse job dos outros 27 jobs formais do Lunaris? Comparados os 1.382 campos de `state-before.json` e `state-after.json` (frequência por CPU, ociosidade, carga, memória, pressão de CPU e de E/S, afinidade, cgroup).

Evidência: frequência da CPU 0, onde o benchmark é fixado, de 4,54 GHz antes e depois, igual aos demais jobs; carga média ≈ 1,0, memória livre ≈ 193 GB e pressão de CPU ≈ 3,5% (avg10), dentro da faixa dos outros jobs. Nenhum campo numérico ficou a mais de 4 desvios da média dos outros jobs; as diferenças de texto são as que variam por natureza (PID, horário, cgroup do job, frequência de núcleos ociosos).

Interpretação permitida: o estado registrado nos instantes antes e depois não explica a lentidão de pageable D2H nesse job. Como não há monitoramento contínuo durante as cópias (limitação declarada), um evento transitório durante o job não seria visível. A causa continua não identificada; o job permanece na análise.

## Pacote da entrega da Etapa 2 — 29/10/2026

`scripts/preparar_candidata_revisada.py` gerou `~/cmp223-entregas/CMP223-Etapa2-HenriqueHermany-20261030T0224Z.tgz` (94,8 MB, commit `495b96d`, com SHA256) a partir de todos os arquivos rastreados pelo Git. A verificação por reexecução do pacote extraído **falhou**: `analysis/apresentacao_dados.py` exige `matplotlib`, ausente no Python do PCAD (esses scripts foram executados antes no runtime local do Codex). O pacote não deve ser entregue como validado até essa verificação ser resolvida. Os dados brutos por job do piloto (99 MB), das confirmações (7 MB) e da campanha formal (208 MB) ficam nos diretórios de execução do PCAD; o pacote contém os registros com o SHA256 de cada pacote de job, mas não os pacotes.

## Efeitos B × M × D × K na campanha formal — 29/10/2026

Análise: `analysis/efeitos_formal.R` (R/ggplot2 no pack Guix 832008, job Slurm 834506), a partir de `manuscript/etapa3-formal/analise-final-20261030T0200Z/condicoes.csv` (média entre jobs das médias de job, IC t entre jobs; J por host, N = 30). Saídas em `manuscript/etapa3-formal/efeitos-20261030/`: banda por volume, ganho do pinned, efeito de K e três tabelas.

**1. Banda de saturação (256 MiB, K = 1, pinned) acompanha o enlace PCIe registrado:**

| Enlace registrado (pós-execução, sysfs) | Hosts | Banda pinned H2D / D2H (GB/s) |
|---|---|---|
| Gen4 ×16 (16 GT/s) | poti2, tupi4, grace2, lunaris, sirius | 23,9–28,0 / 25,5–28,1 |
| Gen3 ×16 (8 GT/s) | saude, blaise, hype5 | 9,1–12,0 / 10,2–13,2 |
| Gen2 ×16 (5 GT/s) | draco3 | 6,2 / 6,7 |
| Gen2 ×8 (5 GT/s; placa aceita ×16) | beagle | 3,2 / 3,4 |
| não disponível no sysfs | cidia | 7,3 / 7,9 |

Beagle e Saude têm a mesma GPU (GTX 1080 Ti) e diferem cerca de 4 vezes na banda; o enlace registrado (Gen2 ×8 contra Gen3 ×16) é compatível com essa diferença. O enlace foi lido depois da execução e não foi monitorado durante as cópias.

**2. Memória: pinned compensa a partir de volumes médios, com interação B × M × D.** Com K = 1, a latência pageable/pinned em H2D fica abaixo de 1 até 16 KiB nos hosts NVIDIA (pinned ligeiramente mais lento) e passa de 1 a partir de 64 KiB em todos os hosts; em D2H, pinned é mais rápido desde 1 KiB na maioria dos hosts. O ganho máximo do pinned fica entre 1,5 e 2,9 vezes, perto de 256 KiB a 1 MiB, e diminui nos volumes grandes. Exceção: no Lunaris, o caminho pageable tem uma queda de banda em 4 MiB, e o ganho do pinned chega a 6,3 vezes ali (`pinned-vs-pageable-k1.csv`).

**3. Fracionar o mesmo volume em K chamadas custa caro nos volumes pequenos.** Em H2D, com K = 64, a latência fica de 32 a 94 vezes maior que com K = 1 nos volumes pequenos (custo fixo por chamada), e converge para 1,01–1,06 em 256 MiB com pinned. Com pageable, o custo residual em 256 MiB é maior (1,12–1,56; Lunaris 4,0). Há interação B × K × M (`efeito-k-h2d.csv`).

**Interpretação permitida:** os efeitos de B, M e K são grandes, dependem uns dos outros e se repetem com a mesma forma nos 11 hosts; a escala da banda acompanha a classe de enlace PCIe registrada. Comparações entre hosts continuam sendo de sistemas completos (CPU, chipset, enlace, driver e GPU mudam juntos); a associação com o enlace não isola a causa.

**O que não se pode afirmar:** que o enlace seja a única causa das diferenças de banda; o mecanismo da queda pageable do Lunaris em 4 MiB; resultados para aplicações reais (o workload é o primitivo de cópia).

## Pacotes da entrega da Etapa 2 — 30/10/2026

Tag `etapa2-entrega-20261030` (commit `6ae371e`). A verificação antiga do empacotador exigia `matplotlib`, ausente no PCAD; foi substituída por `scripts/verificar_pacote_etapa2.py`, só com a biblioteca padrão.

- **Pacote principal:** `CMP223-Etapa2-HenriqueHermany-20261030T0332Z.tgz`, 96,6 MB, 2.602 arquivos, SHA256 `733afeed…c2cef6f`. Extração nova: 2.597 hashes conferidos, apresentação íntegra (10 slides, 565 s de notas), metas recalculadas iguais às registradas (1.750 e 1.753 de 1.760), dados da figura de enlace coerentes com a análise, 442 jobs formais completos no registro e totais do caderno corretos.
- **Pacote de dados brutos:** `CMP223-Etapa2-dados-brutos-20261030T0332Z.tgz`, 321,8 MB, 1.405 arquivos, SHA256 `b8c35eee…6d50963e`: pacotes por job da campanha formal, do piloto, das confirmações e dos testes, com registros. Extração nova: todos os hashes conferidos e a campanha formal reproduzida a partir dos 442 pacotes brutos, com diferença relativa máxima de 4 × 10⁻¹⁶ em 7.040 valores.

Recibos em `manuscript/entrega-etapa2-20261030/`; arquivos no PCAD em `~/cmp223-entregas/`. O pacote de 29/10 (`...20261030T0224Z.tgz`) fica superado. Envio ao Moodle pendente, pelo autor.

## Etapa 3 adiantada: análises formais, campanhas complementares e relatório — 01/11/2026

**Pedido do autor:** adiantar a Etapa 3 de forma exemplar; liberadas novas coletas no PCAD (replicação, validação cruzada e investigação da anomalia do Lunaris).

**Análises com os dados formais (sem nova coleta):**
- `analysis/tabela_jobs.py`: média e mediana de cada job em cada condição a partir dos 442 pacotes brutos (70.720 linhas, hashes conferidos).
- `analysis/caderno-etapa3-modelos.Rmd` (R no pack Guix, jobs 834801/834803): modelo t = c₀ + α·K + B/β ajustado nos jobs ímpares e avaliado nos pares; comparações pareadas por job com IC95%; alocação de variação do fatorial. Resultados e interpretação no próprio caderno (`manuscript/etapa3-formal/modelos/`). As interpretações foram escritas depois de ver os resultados; a primeira versão do texto da ANOVA foi escrita antes e conferida contra os números.
- `analysis/tabela_ambiente.py`: CPU, memória, driver, runtime, kernel, Bus ID e enlace por host, dos registros dos jobs. Grace2 tem CPU ARM (Neoverse-V2); CUDA de 11.8 a 13.1 e drivers de 450 a 590 entre hosts.

**Campanhas registradas antes da coleta (commit `3be9bc7`):**
- Replicação temporal `CMP223-E3-REPL`: 5 jobs por host; critério: cobertura do intervalo de predição de 95% derivado da formal.
- Diagnóstico `CMP223-E3-LUNDIAG`: 40 jobs no Lunaris com estado de memória do host antes e depois da coleta; regra de job anômalo r_j > 1,5 fixada antes.
- Validação cruzada `CMP223-E3-XVAL`: medidor por eventos da GPU (`benchmark/xval/`, método do bandwidthTest da NVIDIA), 3 jobs por host. Os nós não têm bandwidthTest nem rocm-bandwidth-test; o medidor foi escrito para o estudo. O teste de fumaça (jobs 834778/834779) foi visto antes do registro; por isso a comparação é descritiva, sem critério de aprovação.

**Resultado parcial da validação cruzada (6 hosts completos):** nos volumes ≥ 4 MiB com memória fixada, a razão mediana entre a banda por eventos e a banda do estudo fica entre 0,993 e 1,007 nos hosts NVIDIA medidos; nos volumes ≤ 16 KiB, os eventos indicam banda maior (1,1 a 1,3 vez nas NVIDIA, 2,2 a 2,7 vezes nas AMD), porque não incluem a chamada e a sincronização vistas pelo host.

**Relatório:** `report/relatorio.tex` no template ACM, com tabelas e figuras geradas por código; marcadores `\acompletar` para o que depende das campanhas em curso. Retomada detalhada em `docs/historico/RETOMADA-ETAPA3-20261101.md`.

**Estado às 22h:** replicação 5/55, diagnóstico 3/40, validação cruzada 18/33; nenhuma falha; poti2 fora do ar.

## Ensaio das análises com dados parciais, desvio no diagnóstico do Lunaris e calibração do Codex — 01/11/2026 22h (02/11 01h UTC)

**Ensaio (job 834841, saída em `~/cmp223-ensaio-parcial-20261102T0105Z`, fora do repositório e sem valor de resultado):** os três scripts de análise das campanhas complementares rodaram sem erro com os dados parciais.

**Problema encontrado no plano do diagnóstico:** a regra registrada (r_j > 1,5) dá 1,26 ao job formal 833832, que motivou o diagnóstico; o plano supunha ≈ 2. Mantida a regra principal; acrescentada a secundária (n_j ≥ 2 condições com razão > 1,5), calibrada só nos dados formais, com 5 de 40 jobs coletados e nenhum anômalo por qualquer das duas. Detalhes em `docs/historico/DESVIO-DIAGNOSTICO-LUNARIS-20261102.md`.

**Achado descritivo nos dados formais:** a lentidão do 833832 depende do tamanho de cada cópia (B/K), não do volume B: 2,2 a 2,7 vezes com cópias de 256 KiB, 1,9 com 64 KiB, 1,25 com 16 KiB e nenhuma com 1 MiB ou mais. **Interpretação permitida:** o efeito está ligado ao tamanho da chamada individual no caminho pageable D2H. **Não se pode afirmar:** o mecanismo (a hipótese do buffer intermediário do driver continua não medida).

**Observação parcial da validação cruzada (J = 3, não conclusiva):** o Sirius, com a mesma GPU do Lunaris (RX 7900 XT) e outra CPU, é o único host em que a banda por eventos fica acima da do estudo também com B ≥ 4 MiB (razão mediana 1,10 pinned D2H; 1,13 a 1,16 pageable); no Lunaris fica entre 1,007 e 1,02. Será relatado quando a campanha terminar.

**Calibração do Codex de 27/10 (descoberta agora):** entre 06:33 e 07:24 BRT de 27/10, o Codex submeteu jobs `cmp223-v3-cal-*` a partir de `~/cmp223-preflight-819298/` (commit `a18f5d9`). Dez terminaram com 4.800 linhas (160 condições × N = 30): Cidia 833387, 833391, 833395; Sirius 833388, 833392, 833396; Saude 833389, 833393; Draco3 833390, 833394. Usam os mesmos fontes de medição por SHA256 (CUDA `ecf6d4…`, HIP `0464fa…`). Outros dez pararam na compilação, sem dados. **Decisão:** preservados em `reproducibility/evidence-archives/codex-calibracao-v3-20261027.tar.gz` (SHA256 `a68deead…69e34`, 20 diretórios) e **fora de todas as análises**, porque não constavam de nenhum plano registrado e foram coletados com outro worker. Não alteram o piloto P20 (que reaproveitou só os 15 jobs de 26/10) nem a campanha formal.

## Afinidade NUMA: problema de controle encontrado na revisão e experimento registrado antes da coleta — 02/11/2026

**Pergunta da revisão:** o controle experimental segue o checklist da disciplina (ERAD 2020, seção 1.2.2: "detectar a configuração NUMA do nó computacional e estabelecer uma política fixa")?

**Evidência (registros dos jobs formais):** o worker fixa o processo na primeira CPU permitida; com nó exclusivo, é a CPU 0 (nó NUMA 0) em todos os hosts. Pelo `nvidia-smi topo -m` e pelo `numa_node` gravados nos próprios jobs, a GPU está no nó NUMA 1 em cidia (CPUs locais 8–15, 24–31), hype5 (10–19, 30–39), draco3 (ímpares 1–11) e grace2 (72–143). Em beagle e blaise a GPU está no nó 0; os outros 5 hosts têm um socket. Nos 4 hosts afetados, os buffers do host ficaram provavelmente no nó 0 (primeiro toque pela thread na CPU 0) e as cópias atravessaram a ligação entre sockets. A política foi fixa e registrada (o plano formal diz "proximidade com a GPU não é afirmada"), mas não foi escolhida pela topologia, e o relatório não a mencionava.

**Interpretação permitida:** a campanha formal mede esses 4 hosts com a CPU no nó oposto ao da GPU; é uma condição do ambiente, não um erro de medição. **Não se pode afirmar** ainda o tamanho do efeito: depende da plataforma e não foi medido.

**Experimento registrado antes da coleta (CMP223-E3-NUMA):** fator afinidade com 2 níveis, `local` (primeira CPU do nó NUMA da GPU, conferido em `/sys` contra o plano) e `cpu0` (como na formal); 10 jobs por host (5 por nível) em cidia, hype5, draco3 e grace2, em ordem sorteada por código com semente registrada (`scripts/gerar_projeto_numa.py` → `workflow/numa-afinidade-20261102.json` e a tabela `workflow/numa-afinidade-20261102-projeto.csv`). Dentro de cada job, o fatorial e a ordem embaralhada são os da formal; estado NUMA (numastat por nó) antes e depois de cada job para conferir onde a memória foi alocada. Previsão: tempo igual ou menor com a CPU local nos três hosts Intel, mais em pinned e volumes grandes; efeito menor no grace2. Regra de decisão e consequência no plano; análise em `analysis/numa_afinidade.py`, escrita antes dos resultados. A campanha formal não será refeita nem corrigida.

**Previsão específica acrescentada antes de qualquer job NUMA terminar (02/11/2026 01h50 UTC):** nos dados formais, a Cidia satura em 7,3 GB/s com memória fixada (H2D, 256 MiB) num enlace Gen3 ×16, enquanto o Saude, também Gen3 ×16 e com a GPU no nó local, chega a 12,0 GB/s. Se a afinidade explicar a diferença, a Cidia com a CPU local deve ficar perto de 12 GB/s; se ficar perto de 7,3, a causa é outra (plataforma, chipset, ponte PCIe).

## Revisão das figuras e do ambiente pela checklist da disciplina — 02/11/2026

- Faltava ao relatório a figura central (banda pelo volume por host, M e D, com IC95%): acrescentada (`fig-banda-volume.pdf`), mesma escala em todos os painéis e origem em 0.
- Banda × enlace: eixo x começava perto de 2 GB/s sem justificativa e "Gen2 ×16" e "não disponível" tinham cinzas quase iguais; agora o eixo começa em 0, as cores são distintas e o enlace vem da tabela de ambiente (fonte única).
- Cidia aparecia com enlace "não disponível": o sysfs não foi lido, mas o nvidia-smi registrou Gen3 ×16 (atual e máximo) na GPU medida (AF:00.0). A outra GPU da Cidia, ociosa, aparece em Gen1 com máximo Gen3: a velocidade lida fora das cópias pode ser menor que a usada. A tabela passa a mostrar o máximo e o nó NUMA da GPU.
- Variabilidade: cada painel passa a dizer o que é o eixo x.
- Caderno de modelos sem diagnóstico de resíduos (Jain, cap. 14): acrescentado (resíduo padronizado × previsto e QQ normal, H2D, jobs de ajuste), com interpretação escrita depois de ver os gráficos.

## Projeto gerado por código, aleatorização verificada, distribuição das repetições e controle do ambiente — 02/11/2026

**Pedido do autor:** registrar de forma organizada o controle das variáveis (sem root no PCAD, conhecer o que afeta o ambiente), o histograma das repetições, a tabela do projeto experimental gerada por código e um caderno RMarkdown para as campanhas complementares.

**Evidência:**
- `analysis/projeto_experimental.R` (job 834896): fatorial 160 condições com `expand.grid` (o `DoE.base` do exemplo do ERAD não está no pack Guix e nada se instala no PCAD) e 442 jobs com semente; conferido contra o registro: 442 de 442 realizados, sementes iguais ao plano.
- `analysis/repeticoes_formal.py` (jobs 834895 e 834903): as 13.260 repetições dos 442 jobs são permutações válidas de 1..160, todas distintas. Posição na ordem: efeito médio menor que 1%; número da repetição: até 2% (Draco3 com leve aquecimento nas primeiras repetições, 0,8% → 0,2%). De 0,11% a 0,33% das repetições passam de 1,5× a mediana do job; a média do job fica 0,3% acima da mediana em mediana (máximo 6%).
- Controles lidos (sem alterar) em todos os jobs: governor performance (Beagle não expõe), turbo e SMT ligados (exceto Grace2), NUMA balancing ligado em beagle, blaise, cidia, draco3 e grace2, THP always, ASPM default, GPU NVIDIA com persistência e P0. Nenhum valor variou entre jobs de um mesmo host.
- Primeira versão do histograma com classes de 0,02 em log10 (±4,7%) punha quase tudo em duas classes, sem forma nem cauda; refeita com classes de ~0,5% (`fig-distribuicao.pdf`).

**Interpretação permitida:** a aleatorização planejada foi de fato executada; o ambiente foi estável dentro de cada host durante a campanha; picos raros dentro do job justificam a mediana por job como estimando secundário. **Não se pode afirmar** que turbo, SMT ou NUMA balancing não afetam os tempos: não foram variados (exceto a afinidade NUMA, em teste).

**Organização:** `docs/CONTROLE-EXPERIMENTAL.md` e `workflow/variaveis-experimentais.json` reúnem variáveis de resposta, fatores, fatores fixados e parâmetros do ambiente, com o registro de cada um. Caderno único das campanhas complementares: `analysis/caderno-etapa3-complementares.Rmd`, ensaiado com dados parciais (job 834900, saída fora do repositório); as interpretações serão escritas com os dados finais.

## Revisão pelas aulas anexadas (epistemologia, SMPE, literate programming, métricas, erros comuns, DOE, workload, checklist de gráficos) — 02/11/2026

**Ajustes no relatório:** resumo reescrito em frases curtas; hipóteses H1–H4 em forma refutável, com o que refutaria cada uma, declaradas exploratórias (escritas depois dos dados); H2 (memória fixada sempre mais rápida) refutada nas NVIDIA em H2D até 16 KiB; métricas completadas com integridade (2.121.600 medições formais conferidas) e disponibilidade (0 de 442 jobs formais falhos; Poti2 indisponível desde 29/10); distinção entre efeitos experimentais (B, M, D, K sorteados) e comparação observacional entre hosts; justificativa da média geométrica de razões; escalas log justificadas nas legendas; volume com unidade nos eixos; enlace escrito no eixo da figura de banda × enlace. Pendências do autor: licença e arquivamento permanente. Detalhe e roteiro de apresentação em `docs/historico/CONFORMIDADE-AULAS-20261102.md`.

**Primeiro job NUMA concluído (Cidia, índice 1, nível `cpu0`):** `result.json` registra `cpu_bound` 0, nó da CPU 0, nó da GPU 1, 4.800 linhas: o worker grava a afinidade como planejado. Sem resultado ainda: 1 de 40 jobs.

**Resumo do dia para o orientador (convenção da aula de literate programming, a partir de hoje):** medimos de fato a aleatorização e o ambiente da campanha formal, achamos que a CPU usada estava no nó NUMA oposto ao da GPU em 4 hosts e iniciamos um experimento de 40 jobs para medir o efeito, com previsão registrada antes; revisamos relatório e figuras pelos critérios das aulas. Difícil: separar o que é conclusão causal (fatores sorteados) do que é comparação entre sistemas. Próximo passo: concluir as quatro campanhas complementares e escrever as interpretações no caderno das complementares.

## Logs do Slurm arquivados e resposta sobre refazer jobs — 02/11/2026

**Lacuna encontrada:** os `.out/.err` do Slurm de cada job, escritos fora do pacote do job, não estavam no pacote de dados da Etapa 2 nem no Git. Foram arquivados em `reproducibility/evidence-archives/logs-slurm-todas-campanhas-20261102.tar.gz` (SHA256 `6edcb96d…456d1c`, com inventário CSV por arquivo). São 1.582 arquivos; só 3 `.err` não estão vazios, e os três são eventos já registrados (tempo esgotado da confirmação N = 100 e os dois testes de SIGTERM). Os 442 jobs formais têm identificação, pacote com SHA256, entrada no registro e `.out/.err`.

**É preciso refazer jobs?** Não. A campanha formal está completa e rastreável, e a afinidade NUMA é uma condição do ambiente, registrada e medida à parte. Os 15 jobs v3 de 26/10 reaproveitados no piloto têm pacote com horário, mas não têm o `IDENTIFICACAO.json` do formato novo (205 de 220 no piloto). A decisão do autor de 26/10 foi reaproveitá-los e refazê-los só se sobrar tempo; eles não entram na campanha formal.

## Auditoria de integridade: tudo no Git — 02/11/2026

**Pedido do autor:** nenhuma ponta solta; tudo no Git, com integridade. **Achados:** (1) os pacotes brutos de todas as campanhas (778, 345 MB) estavam só no PCAD; (2) a receita do pack Guix 832008 (canais, manifesto) não estava no Git; (3) validações de backend e logs do diretório antigo do Codex sem versão; (4) o repositório do GitHub é privado, ao contrário do que o agente tinha escrito. **Feito:** dados copiados para `dados/campanhas/` e conferidos (778 pacotes, todos com registro e SHA256 iguais); receita Guix em `reproducibility/guix-pack-832008/`; arquivo das validações; licenças MIT e CC BY 4.0 (autorizadas pelo autor), `CITATION.cff`, `.zenodo.json`; inventário e pontas soltas em `docs/historico/INVENTARIO-INTEGRIDADE-20261102.md`. O tarball do pack Guix (502 MB) excede o limite do GitHub e irá para o Zenodo.

## Diagnóstico do Lunaris concluído (CMP223-E3-LUNDIAG) — 02/11/2026

**Pergunta registrada:** com que frequência uma alocação do Lunaris fica lenta em pageable D2H como o job formal 833832, e o estado de memória do host distingue essas alocações?

**Evidência:** 40 de 40 jobs completos (02/11, 00:37 a 03:40 UTC), sem falhas. Regra do plano (r_j > 1,5): 0 de 40; regra secundária (n_j ≥ 2 condições > 1,5, desvio declarado em `docs/historico/DESVIO-DIAGNOSTICO-LUNARIS-20261102.md`): 0 de 40. IC95% de Wilson: 0 a 8,8%. r_j entre 0,982 e 1,027. Maior razão numa condição: 1,75, no job 834927, com cópias B/K de 4 MiB e as demais normais (razão mediana por tamanho de cópia de 0,86 a 1,37); o 833832 afetava cópias de 256 KiB ou menos. Resultados em `manuscript/etapa3-formal/diagnostico-lunaris/`.

**Interpretação permitida:** a alocação lenta é rara, no máximo cerca de 9% das alocações com 95% de confiança. **Não se pode afirmar:** a causa; sem alocação lenta no diagnóstico, a comparação do estado de memória (vmstat, buddyinfo, numastat) prevista no plano não tem grupo de comparação.

**Decisão:** relatar como está, sem nova coleta; o relatório traz o resultado na seção de variabilidade.

## Bibliografia conferida — 02/11/2026

As sete referências de `report/referencias.bib` foram conferidas em fontes externas. **Erro corrigido:** o título do capítulo do ERAD-RS 2020 era "Controle Experimental em Computação de Alto Desempenho"; o correto é "Boas Práticas para Experimentos Computacionais de Alto Desempenho" (Minicursos da XX ERAD-RS, SBC, p. 1–19). Acrescentados DOI (Kalibera e Jones; Hoefler e Belli; Danalis et al.), páginas e local. Sem DOI onde a fonte não o confirmou (Gregg e Hazelwood; ERAD). Falta o autor compilar no Overleaf.

## Afinidade NUMA: Cidia completa (10 de 10 jobs) — 02/11/2026

Resultado por host, permitido pelo plano (análise por host); Draco3, Grace2 e Hype5 ainda em coleta. Saída provisória fora do repositório (`~/cmp223-numa-cidia-parcial`); a oficial será gerada ao fim da campanha.

**Evidência:** regra de decisão registrada: razão mediana tempo(CPU 0)/tempo(CPU local) nas condições pinned com B ≥ 4 MiB = **1,083**, com o IC95% excluindo 1 em **32 de 32** condições → efeito **relevante** pela regra (> 1,05 e maioria dos IC). Direção a prevista: CPU no nó da GPU mais rápida. Em todas as faixas de volume, memória e direção, a razão mediana fica entre 1,01 e 1,11, sem nenhum IC abaixo de 1. Banda em 256 MiB, K = 1: pinned H2D 7,28 → 7,90 GB/s; pinned D2H 7,93 → 8,55 GB/s; pageable H2D sem diferença (1,002). **Conferência da colocação da memória:** nos jobs com CPU local, 99% das alocações (numa_hit) ocorreram no nó da GPU; com CPU 0, 2%: a memória acompanhou a CPU, como suposto.

**Previsão específica refutada:** tínhamos previsto que, se a afinidade explicasse a saturação baixa da Cidia (7,3 GB/s em Gen3 ×16, contra 12,0 no Saude), a Cidia com CPU local chegaria perto de 12 GB/s. Chegou a 7,9. A afinidade explica cerca de 8%, não a diferença para o Saude, que segue sem explicação.

**Interpretação permitida:** na Cidia, rodar o processo no nó NUMA da GPU reduz o tempo de cópia em cerca de 8% com memória fixada e volumes grandes; a campanha formal, feita com a CPU 0, mede essa configuração cerca de 8% mais lenta do que ela pode ser. **Não se pode afirmar:** o tamanho do efeito nos outros três hosts (em coleta) nem a causa da saturação baixa da Cidia.

## Repetir a campanha formal no Lunaris? Decisão — 02/11/2026

**Pergunta do autor:** repetir a campanha formal no host que teve a alocação anômala (Lunaris), aproveitando os nós livres?

**Evidência:** os 40 jobs do diagnóstico usam exatamente o protocolo da formal (mesma fonte de medição, N = 30, 5 aquecimentos, 160 condições, mesma configuração do host); são, na prática, uma repetição com mais jobs que a formal (40 contra 28). Por conta própria, atingem a meta de precisão em 158/160 condições pela média e 156/160 pela mediana; o pior caso (7,1%) é a condição pageable D2H de 16 MiB com K = 4, levada pelo pico isolado do job 834927.

**Decisão:** não repetir. (1) A repetição já existe. (2) Repetir para substituir a formal seria descartar dados desfavoráveis e parar quando o resultado agrada, o que as aulas e Jain vedam; a formal fica como está. (3) A repetição mostra que eventos raros e isolados também aparecem em outra amostra: a meta é individual por condição, e algumas condições fora dela são esperadas em 160. Afinidade NUMA: decidir sobre uma nova campanha nos 4 hosts só depois do resultado dos 4 (Cidia: 8%); o custo seria alto (Draco3 93 jobs, Grace2 115).

**Tabela das campanhas complementares** no relatório (`report/tabelas/complementares.tex`), gerada por `analysis/tabela_complementares.py` a partir de `dados/campanhas/`.

**Afinidade NUMA, Draco3 completo (10 de 10), 02/11/2026:** razão mediana CPU 0 / CPU local em pinned com B ≥ 4 MiB = 1,005, IC excluindo 1 em 11 de 32 condições → **não relevante** pela regra registrada. A previsão (CPU local mais rápida nos três hosts Intel de dois soquetes) falhou no Draco3. **Interpretação permitida:** no Draco3, a CPU 0 não prejudica as cópias; o efeito da Cidia (8%) não é geral entre os hosts de dois soquetes. **Não se pode afirmar** por que difere (as plataformas diferem em CPU, ligação entre soquetes, enlace e GPU).

## Companion: reconstrução de todos os resultados a partir dos dados do Git — 02/11/2026

**Pergunta:** os resultados do relatório podem ser refeitos só com o que está no repositório? **Lacuna encontrada:** a análise de precisão e os dados das figuras da Etapa 2 liam CSVs descompactados dos diretórios de execução do PCAD, que não estão no Git. **Ajuste:** os dois scripts passam a ler o mesmo CSV de dentro do pacote do job (SHA256 do pacote e do CSV conferidos); nenhum cálculo mudou. **Evidência:** `scripts/reconstruir_resultados.sbatch` (job 834999, 6 min 44 s) refez tudo numa cópia limpa do commit `955ad3e`: 38 arquivos de resultado idênticos byte a byte e 1 (`resumo.json` da precisão) diferente só na data de geração e no caminho de leitura. **Interpretação permitida:** as tabelas e figuras do relatório são reconstruíveis a partir dos dados brutos versionados. **Limite:** as campanhas complementares ainda em coleta serão incluídas no script quando terminarem.

## Resposta à pergunta, diagnóstico do Cidia e NUMA na memória paginável — 02/11/2026, tarde

**Pedido do autor:** a Etapa 2 deve chegar o mais perto possível da Etapa 3; responder à pergunta com clareza, investigar
o Cidia e avaliar todas as saídas.

**Feito:** `analysis/resposta_pergunta.py` gera a ficha por configuração, a meia banda prevista contra a observada, o
fracionamento observado contra o modelo e a direção pareada. O volume de meia banda previsto, n½ = (c0 + α)·β, fica a
entre 0,79 e 1,25 vez o observado em 21 dos 22 casos (a exceção é o Lunaris em D2H, 0,62; corrigido depois de o caderno R contar 21, e não 20, como estava escrito). Diagnóstico do Cidia com plano
registrado antes (`diagnosticos/cidia-banda-20261102/PLANO.md`, `RESULTADO.md`): descartados defeito de placa ou slot,
queda e erros do enlace; a afinidade explica 8%; o IOMMU está associado, mas também ativo em hosts que entregam 78% a
89% do nominal; a causa está em aberto.

**Achado na figura NUMA (exploratório, fora da regra registrada, que olhava só a memória fixada):** no Grace2, com
memória paginável em D2H de 256 MiB, a cópia leva 24,5 ms com a CPU 0 e 11,2 ms com a CPU local. A assimetria de
direção do Grace2 na formal vem da afinidade. O texto, que atribuía a assimetria ao host, foi corrigido antes do
commit final.

**Ocorrência:** a GPU 2 do Saude (0a:00.0, fora da reserva) não respondeu no diagnóstico; job cancelado, registrado.

**Avaliação completa:** `docs/historico/AVALIACAO-ETAPA2-20261102.md`.

## Limite da investigação do Cidia: configuração de PCIe só para administradores — 02/11/2026

**Fato:** como usuário comum, `lspci -vvv` responde `Capabilities: <access denied>` para a GPU e a porta raiz
(`dados/diagnosticos/cidia-banda-20261102/*/lspci-gpu*.txt`). MaxPayload e MaxReadReq, candidatos a explicar os 46% do
nominal, não podem ser lidos. **Decisão do autor:** mencionar no relatório, na seção de andamento, nas anotações e na
apresentação, a título informativo; depois avaliar com o professor um pedido aos administradores do PCAD.

## Cópia pela CPU explica a banda paginável; IOMMU em Gen3 — 02/11/2026, noite

**Teste registrado antes (88d28d6):** em 8 hosts, a banda paginável formal de 256 MiB fica perto de min(β, m), com m a
velocidade de cópia de uma CPU: 8 de 8 em H2D e 7 de 8 em D2H a menos de 25%. O modelo em série foi descartado. A
exceção é o Grace2 em D2H, com a CPU no soquete oposto. Resultado: `diagnosticos/memcpy-host-20261102/RESULTADO.md`.

**IOMMU, revisão da leitura:** Blaise e Hype5 (Gen3) têm `DMA-FQ`; o Grace2 tem `DMA` (SMMU). Em Gen3, os três hosts
com IOMMU ficam abaixo do Saude, o único sem. A leitura anterior ("enfraquecida") foi corrigida para "compatível em
Gen3, com um único par". Continua sendo associação. Falta o Tupi4.

**Ocorrência:** o job 835030 (IOMMU no Saude) está preso em COMPLETING desde 13h25 e não sai com scancel; o nó fica
bloqueado. A causa provável é o nvidia-smi preso na GPU 0a:00.0. Aviso aos administradores a critério do autor.

## Tupi4: IOMMU e cópia pela CPU — 03/11/2026

**IOMMU:** o Tupi4 não tem IOMMU e entrega 76% do nominal em Gen4; os Gen4 com IOMMU entregam 83% a 89%. Em Gen3 a
associação aparecia, em Gen4 se inverte: o IOMMU não explica o Cidia de modo geral. **Cópia pela CPU:** no Tupi4, a
CPU copia a 24 GB/s e a paginável fica em 15 GB/s; P2 erra ali (1,54 e 1,64), mas continua dentro do critério
registrado (8 de 9 e 7 de 9). Nenhuma banda paginável passou de min(β, m): o valor é um teto. **Saude:** continua
travado (job 835030); o teste da CPU no Saude fica na fila. **PCAD:** SSH indisponível de 02/11 madrugada até 03/11
9h46; o agente passou a reutilizar uma única conexão.

## Poti2 voltou: replicação indica mudança pequena; complementares completas — 03/11/2026, tarde

O Poti2 voltou às 11h39 (fora do ar desde 29/10). A corrente da replicação, que estava na fila, rodou sozinha (5 de 5).
A validação cruzada nunca tinha sido iniciada no Poti2 e foi submetida pelo submetedor da campanha (3 de 3), junto com
a leitura do IOMMU e a cópia pela CPU. **Replicação:** cobertura de 78,1%, abaixo dos 85% da regra registrada:
mudança entre as datas, pequena e de mesmo sinal (médias 0,4% mais rápidas em mediana; 75% das condições mais
rápidas). Relatado como está; causa não identificada (o nó ficou fora do ar no intervalo). **Validação cruzada:**
dentro da faixa dos outros NVIDIA. **IOMMU:** ausente, 76% do nominal, como o Tupi4. **Cópia pela CPU:** como no
Tupi4, a CPU copia a 24 GB/s e a paginável fica em 15; P2 a menos de 25% em 8 de 10 e 7 de 10 (critério atendido); P3
deixou de ser positiva e não se confirma. **Saude:** passou a "down, not responding" (provável reinício pelos
administradores); o teste da CPU dele continua na fila.

## Auditoria do enlace PCIe: o Beagle tem um slot de 8 lanes — 03/11/2026, tarde

**Pedido do autor:** explicar cada comportamento de geração e lanes. **Feito:** auditoria registrada antes (7380f2a) da
cadeia PCIe de todas as GPUs e da banda de cada uma com a CPU local. **Beagle:** a porta raiz da GPU da formal (05:00.0)
tem no máximo ×8; a outra GPU do nó (42:00.0), igual, num slot ×16, entrega 6,22 contra 3,17 GB/s (1,96×), com a
mesma eficiência (78% e 79%). Beagle e Draco3 têm GPUs que anunciam no máximo Gen2, com portas que aceitam Gen3. Gen4:
caminho completo, 76% a 89% do nominal. Cidia: 50% com a CPU local, caminho completo: único não explicado. **Desvio:**
seleção das GPUs AMD errada na primeira tentativa (ROCm não segue a ordem PCI); declarado e refeito. Em coleta: Blaise,
Hype5, Grace2.

## Auditoria do enlace: Blaise — 03/11/2026, tarde

As quatro P100 dão 10,04 a 10,07 GB/s (64%), com caminho Gen3 ×16 completo e duas GPUs atrás de cada switch: limite
comum ao nó, não de slot (L4 confirmada). Em Gen3, plataforma e modelo da GPU não se separam (um modelo por host).
O SSH do PCAD ficou fechado de ~14h40 a 15h16; os jobs seguiram na fila normalmente.

## Modelo em dados novos e auditoria de saídas — 03/11/2026, tarde

**Modelo:** sem reajuste, nas médias da replicação (dias depois), o erro mediano ficou de 0,69 a 1,21 vez o dos jobs
retidos da formal nas 44 combinações; NVIDIA fixada, 0,4% a 5,0% (`analysis/validar_modelo_replicacao.py`).
**Integridade:** 3.960.000 medições em todas as campanhas, todas PASS, salvo a última medição incompleta dos 3 jobs com
tempo esgotado de propósito (`analysis/auditar_saidas.py`). **Slurm:** 10 de 260 jobs com falha desde 01/11, todos
explicados e sem efeito sobre dados (tabela na avaliação).

## Aulas de 16 e 18/11 aplicadas: verificação, campanha 2 e pasta de entrega — 21/11/2026

**Pergunta:** as 30 repetições de cada condição se comportam como réplicas (Aulas 20 a 22), e a entrega responde à
pergunta da E3 (qual host copia mais rápido, em cada condição, com IC)?

**Feito:**

- Verificação das medidas dentro do workload e campanha formal 2, como réplica da de 28/10
  (`docs/VERIFICACAO-MEDIDAS-E-CAMPANHA-FORMAL2.md`; commits 539d0e9 e ad1aa8f).
  - Na campanha de 28/10, 36 de 442 jobs foram reprovados (8,1%).
  - A Saúde deriva dentro do job nas duas campanhas.
- Pasta única de entrega `entrega-e3/`, gerada por `construir.sbatch` (commits 81ca086 a 9d097f9). Contém o ranking
  (F1), as tabelas de hosts e de fatores, os histogramas com a decisão média × mediana (F2) e a ficha por host.
- Itens das anotações de aula (job 839312, `entrega-e3/complementos.sbatch`):
  - COV, quartis e SIQR junto de cada média (Aula 20);
  - boxplot por host (F3);
  - "average configuration": não usar; o host médio não representa nenhum host real;
  - aquecimento: a 1ª repetição tem 5,3% de medidas extremas, contra 2,9%; sem ela, o ranking praticamente não muda.

  Os números estão em `entrega-e3/CHECKLIST.md`.

**Decisões:**

- Manter as 30 repetições: o aquecimento é real, mas pequeno no resultado; a sensibilidade é relatada.
- Manter os hosts separados (sem "configuração média").
- A média por job é a estimativa principal, com a mediana ao lado.

**Pendente** (ordem em `entrega-e3/CHECKLIST.md`):

- relatório ACM;
- campanha 2 e a comparação entre as campanhas;
- modelo, após as aulas 23 a 30/11;
- caderno final com a interpretação do Henrique;
- slides com a identidade visual da E1/E2 (a versão de 21/11 foi rejeitada pelo Henrique);
- pacote final.

## Blocking por diferença, dificuldades, caderno final e cópia limpa — 21/11/2026, tarde

**Por que:** a revisão dos critérios em que a E2 perdeu nota (LITERAL 4, DIFF 0, REPRO 6) e da Aula 21 ("blocking pela
diferença B − A, nunca pela razão") mostrou três problemas no relatório:

- as comparações entre memória, direção e K usavam razão de tempos no eixo;
- não havia seção de dificuldades;
- a reprodução nunca tinha sido testada numa cópia limpa.

**Feito:**

- `entrega-e3/R/contrastes.R` calcula, no mesmo job, a diferença em unidade de tempo, com IC95% entre jobs
  aprovados.
  - Pageable − pinned: 711 positivos, 161 negativos e 8 não detectados. São as mesmas contagens do caderno de
    modelos com Holm, uma conferência independente.
  - D2H − H2D: 378 positivos, 426 negativos e 76 não detectados.
  - K − 1: 1.311 positivos, 7 negativos e 2 não detectados.
  - As figuras G1 a G3 vêm em duas faixas de tamanho; numa só, a diferença dos tamanhos pequenos ficaria
    invisível.
  - As seções 5.6 a 5.8 do relatório, o resumo e as conclusões passaram a citar diferenças em µs/ms.
- Nova seção 6.x, "Dificuldades encontradas e como foram resolvidas".
- O caderno final `entrega-e3/caderno/caderno-e3.Rmd` é renderizado pelo `construir.sbatch` e deixa campos marcados
  para a interpretação do autor.
- O teste de cópia limpa (job 839322) achou duas falhas reais:
  - os temporários iam para o `/tmp` do nó, que é limpo quando outro job do mesmo usuário termina no mesmo nó;
  - o vroom, lendo `.csv.gz` com várias threads, deu segfault intermitente (job 839328).

  As duas foram corrigidas (commit 6c6b754). O novo teste está no job 839331.

## Robustez do ranking e histogramas sem compressão — 21/11/2026, tarde

**Problema:**

- O histograma F2 tinha eixo x até o valor máximo. Poucos valores extremos comprimiam a forma numa barra só e
  escondiam picos.
- Além disso, três perguntas não tinham resposta:
  - um único job decide o resultado?
  - as médias de job são independentes, como o IC t supõe?
  - quais combinações não atingiram a meta de precisão?

**Feito** (`entrega-e3/R/robustez.R`, `entrega-e3/R/histogramas.R`):

- F2 agora mostra, em cada painel, do quantil 0,5% ao 99,5% do host, com a contagem de medidas fora da janela.
  Média e mediana usam todas as medidas.
  - Em 256 MiB aparecem formas com mais de um pico em Draco3, Hype5 e Cidia. É a pista do item de bimodalidade.
  - A F2c repete os histogramas com 20 e 80 classes.
- Retirando um job de cada vez:
  - a maior mudança de média foi de 6,6% (Lunaris, pageable D2H, sempre o job de índice 13); a mediana foi de 0,13%;
  - o líder resiste em 148 de 160 condições;
  - das 12 exceções, 11 são Poti2 × Tupi4, que devem ser lidas como empate prático.
- Lag 1 entre médias de job, em ordem de execução: 31 de 1760 combinações passam do limite de 1%, contra cerca de
  18 esperadas.
  - O excesso está na Tupi4 (13, em 64 e 256 MiB, r1 de 0,44 a 0,75) e na Grace2 (10).
  - Nesses casos o IC subestima a incerteza; isso fica declarado no relatório.
- Precisão: 18 combinações sem a meta, listadas em `entrega-e3/tabelas/precisao-falhas.csv`. Sete são Lunaris
  pageable D2H, e nenhuma é um 1º lugar.

**Próximo passo sugerido:** investigar a deriva entre jobs da Tupi4 em 64 e 256 MiB (relacionar com a data de cada
job) e as formas com mais de um pico em 256 MiB.

## Corte do relatório para 15 páginas — 21/11/2026, noite

**Decisão do autor:** relatório com no máximo 15 páginas, sem contar as referências, até o professor indicar outro
limite. O enunciado não fixa número de páginas. Os slides continuam com no máximo 8, por causa dos 10 minutos.

**Feito:**

- O relatório foi de 31 para cerca de 16,3 páginas de corpo.
- Nada foi apagado. As seções e figuras secundárias foram para `report/material-complementar.tex`, um PDF separado
  com o mesmo template:
  - sistema × GPU;
  - variabilidade entre execuções;
  - campanhas complementares;
  - replicação temporal;
  - validação cruzada;
  - alocação de variação;
  - mecanismo da memória pageable;
  - $n_{1/2}$ detalhado;
  - tabelas de desvios, de resposta e da ficha antiga;
  - figuras com razão no eixo.
- As referências cruzadas entre os dois documentos usam o pacote `xr`.
- A figura F2 passou a 4 linhas de 6 painéis, para ficar legível na largura da página.

**Falta:** as seções que o autor reescreve (Discussão, Conclusões e Uso de IA) precisam caber em cerca de 2,5 páginas
para fechar 15.

## 21/11/2026, noite: aquecimento separado, workload em qualquer host, gráficos por job

- **Decisão do autor:** o aquecimento não pode estar junto das medidas formais. A campanha 2 foi interrompida (lista
  em `~/cmp223-etapa3-runs/formal2-20261121/interrompida-20261121.txt`); os dados dela ficam guardados.
- **Benchmark v3.1 (commit 43c8a14):** `--warmup-rounds R --warmup-out` faz R passadas completas pelas 160
  condições, no mesmo processo e no mesmo job, antes das 30 repetições. As linhas vão só para `warmup-rounds.csv`
  (repetição <= 0). Gerador próprio: a ordem formal da semente não muda. R = 0 reproduz a v3.
- **Por que dentro do job:** o nó é exclusivo do início ao fim do job. Entre dois jobs ele pode ir para outro
  usuário; por isso cada job faz o seu próprio aquecimento.
- **Achado (v3.2, commit 25da557):** com `--exclusive` o Slurm expõe todas as GPUs do nó (blaise 4; beagle, cidia,
  hype5, lunaris e saude 2). O benchmark media a "GPU 0" escolhida pelo driver; na lunaris era a 2ª pelo barramento.
  Nas campanhas cada host mediu sempre a mesma GPU, mas sem controle. Agora a GPU é fixada por `--pci-bus-id` (a
  mesma das campanhas anteriores) e conferida em todas as linhas.
- **Checagem do host (`scripts/preflight_host.py`):** detecta GPU, fabricante, enlace e NUMA pelo sysfs, grava o
  inventário (aula 13) e impede a medição se algo não bate com `workflow/hosts-referencia.json`. A referência de 9
  hosts bate com a tabela da E2.
- **Gráficos por job (`analysis/graficos_verificacao_job.R`):** sequência, lag, histograma, QQ e perfil por
  repetição, com a decisão R1/R2 escrita na figura. Teste no PCAD (job 839509, validação da blaise, N = 3, R = 2):
  as passadas de aquecimento ficam em média +2,1% e +1,1% acima da mediana formal, e as formais perto de 0,2%. É
  só um indício; quem escolhe R é o piloto.
- **Correção de diagnóstico:** o DIFF 0 da E2 não foi falta de slide. O slide 9 existia e foi apresentado
  (Henrique). Registrado em `docs/regras/norte-etapa2.md`.

## 21/11/2026, 19:50: tempo limite dos jobs com o aquecimento

- O submetedor pede ao Slurm a base do plano (máximo do piloto × 1,3 + 120 s) × (N + R)/N + 300 s (checagem do
  host e gráficos em R), arredondado para cima a 5 min. Acima de 2 h (QoS short) ele não submete.
- Evidência (sacct, jobs completos da campanha 2): a duração máxima ficou entre 34% e 62% abaixo do limite em todos
  os hosts; pior caso beagle, 1.793 s para 45 min. Com R = 10 a beagle iria a cerca de 2.400 s, e o novo limite é
  3.900 s.
- Planos antigos (sem aquecimento, sem checagem, sem gráficos) mantêm o mesmo tempo.

## 21/11/2026, 21:40: teste integrado e regra dos eixos

- **Validação funcional v3.2:** 264 falhas injetadas e 7 controles (inclusive aquecimento separado, GPU por endereço
  PCI e endereço inválido recusado). Passou na cidia (CUDA, job 839511) e na sirius (HIP, job 839512). Saída em
  `~/cmp223-etapa3-runs/validacao-v32-20261121`.
- **Teste integrado** (`~/cmp223-etapa3-runs/teste-integrado-20261121`, N = 30, R = 3, J = 1): beagle 839513, lunaris
  839514 e blaise 839515 terminaram aprovados, com checagem do host, GPU fixada por endereço PCI, aquecimento só em
  `warmup-rounds.csv`, R1/R2 e gráficos em R. Fora de qualquer estimativa.
- **Erro de 21/11 corrigido (crítica do autor):** os gráficos de verificação tinham desvio em % e posição negativa, os
  histogramas começavam no quantil 0,5% e o tamanho estava em escala log. Agora os dois eixos começam em zero, a
  grandeza é o tempo em µs, e o tamanho é categoria ordenada. A regra dos eixos foi para o topo de
  `docs/regras/graficos-e-estatistica.md`, com conferência visual obrigatória antes do commit.
- **Pendente:** as 11 figuras antigas da E2 no relatório (`fig-*.pdf`: 1 no corpo, 10 no material complementar)
  violam a regra (log, razão no eixo). E, com o eixo em zero, os histogramas de 256 MiB perdem a forma: o autor
  decide se aceita isso ou declara a exceção.

## 21/11/2026, 22:00: origem em zero em todas as figuras

- **Por que o professor cobra:** checklist da Aula 19 ("Origin is (0, 0), if not it should be clearly justified") e
  `aula19-viz`, no slide "Using Nonzero Origins to Emphasize the Difference": a origem fora do zero faz uma alternativa
  parecer muito melhor ou igual à outra. Na E2 ele cobrou isso junto com "qual host é melhor".
- **Decisão:** toda figura do relatório e dos slides tem origem em zero e a grandeza medida no eixo; o tamanho é
  categoria, sem escala log. A única exceção é a F2z (forma em 256 MiB), só no material complementar e com a
  justificativa na legenda: com o eixo em zero cada histograma de 256 MiB vira uma barra, porque a dispersão é menor
  que 1% do tempo.
- **O que mudou:** F5 (vazão por tamanho) substitui a `fig-banda-volume` do corpo; F6 substitui a `fig-mesma-gpu`;
  saíram 7 figuras da E2 com razão ou log no eixo (precisão, distribuição, variabilidade, validação cruzada, NUMA,
  meia-banda, memcpy); a legenda da F2 diz que em 256 MiB o painel é quase uma barra. Auditoria completa em
  `docs/regras/auditoria-eixos.md`.
- **Achado da F2z:** em 256 MiB a draco3 tem três picos e a cidia e a hype5 têm dois (item 4 do checklist).

## 21/11/2026, 22:15: legendas dentro das figuras

- Pedido do autor: legendas centralizadas e bem formatadas. Todas as figuras usam o tema comum `entrega-e3/R/tema.R`
  (`tema_cmp223()` e `legenda()`): legenda centralizada, quebrada em linhas legíveis e com espaço em relação ao gráfico;
  título centralizado. Regra em `docs/regras/graficos-e-estatistica.md`. Figuras regeneradas por `construir.sbatch`
  (job 839529, ENTREGA_E3_DADOS_OK) e conferidas visualmente.

## 22/11/2026: piloto do aquecimento, plano registrado ANTES da coleta

- **Pergunta:** quantas passadas completas pela grade (R) são necessárias antes das 30 repetições formais para que a
  1ª repetição formal fique no nível das demais (Aula 22: réplicas independentes; cuidado com o aquecimento).
- **Plano:** `workflow/piloto-aquecimento-20261122.json`. Hosts beagle (Gen2), blaise (Gen3, P100), grace2 (Gen4,
  ARM), sirius e lunaris (AMD; a lunaris teve desvio negativo na 1ª repetição em 28/10). 5 jobs por host, N = 30,
  5 passadas gravadas em `warmup-rounds.csv`, semente 3120000. Workload v3.2 completo (checagem do host, GPU por
  endereço PCI, verificação R1/R2 e gráficos). Não entra em nenhuma estimativa.
- **Regra de decisão (`entrega-e3/R/escolher_aquecimento.R`):**
  1. referência de cada job e condição = repetições formais 11 a 30; extrema = acima de Q3 + 3·IQR dela;
  2. taxa de extremas por execução, na ordem real: passadas 1 a 5, depois repetições formais;
  3. nível normal do host = maior taxa entre as repetições 11 a 30;
  4. R do host = menor r (0 a 5) tal que todas as execuções de r + 1 até a 1ª repetição formal ficam no nível normal;
  5. R da campanha 3 = maior R entre os hosts. Se com 5 passadas a 1ª repetição formal ainda passar do nível normal em
     algum host, a decisão volta ao autor com o gráfico F7.
- **Observação do teste integrado (1 job por host, R = 3, só indício):** na beagle e na blaise a 1ª repetição formal
  ficou acima do nível normal mesmo depois de 3 passadas. O piloto, com 5 jobs por host, decide.

## 22/11/2026, 00:30: workload sem lista fixa de hosts

- **Pedido do autor:** o workload mostra os hosts disponíveis; o autor escolhe hosts ou partições; o resto é automático.
- **Como ficou** (`workflow/COMO-RODAR.md`):
  - `scripts/hosts_auto.py listar` lê o Slurm e mostra os nós com GPU no ar e os fora do ar, com o motivo;
  - a escolha vai no plano (`hosts`, `particoes` ou `"auto"`) ou na preparação (`--hosts`, `--particoes`);
  - a preparação grava no snapshot, com hash, a descoberta, a escolha e a configuração resolvida de cada host, com a
    origem de cada valor;
  - cada job lê as GPUs do sistema, decide CUDA (NVIDIA) ou HIP (AMD), escolhe a validação e o compilador, fixa a GPU
    (a da referência; num host novo, a 1ª do fabricante pelo endereço PCI, com a referência criada no próprio job),
    checa, mede e verifica.
- **Teste antes do PCAD** (`scripts/testar_hosts_auto.sh`, numa máquina sem GPU e sem Slurm, com sinfo, /sys e CUDA
  falsos): lista, escolha por host e por partição, recusa de host fora do ar, preparação, simulação da submissão e um
  job completo de host novo, que terminou com referência criada, GPU certa em todas as linhas, aquecimento separado,
  semente certa e pacote com .sha256 válido. TESTE_HOSTS_AUTO_OK.
- **Não muda o que funcionava:**
  - o plano do piloto em andamento, com a lista fixa, resolve exatamente para a mesma partição, backend, validação,
    grupo de semente e J;
  - sementes, hash, pacote, job separado e encadeamento continuam iguais.
- **Muda de propósito:**
  - um host escolhido que está fora do ar para a preparação, antes de submeter, em vez de ficar na fila;
  - a grade deixa de ter 160 escrito fixo no workload: o número de condições sai do plano.

## 22/11/2026, 01:00: prova da verificação dos jobs e gráfico de competição

- **Pedido do autor:** a validação dos jobs tem de estar provada e bem descrita. Pergunta: depende de IA ou de olho?
  - **Resposta:** não depende. Uma conta pré-registrada (R1/R2) decide dentro do job. O gráfico em R mostra a mesma
    evidência com a decisão escrita, para auditoria.
  - Descrição completa: `docs/regras/verificacao-dos-jobs.md` (regra 9).
- **Prova com dados sintéticos** (`tests/verificacao/testar_verificacao.py`; 10 casos e mais 100 jobs limpos; semente
  fixa; TESTE_VERIFICACAO_OK):
  - limpo → aprovado;
  - tendência em todas as condições → R1;
  - tendência em 5% → aprovado; em 20% → R1;
  - AR(1) com φ = 0,8 → R1;
  - média +50% contra 6 anteriores → R2; contra só 4 anteriores → R2 não se aplica;
  - +50% em 5% das condições → aprovado;
  - um anterior ruim não reprova um job bom;
  - 0 de 100 jobs limpos reprovados;
  - limites do código iguais aos do plano.
- **Prova no fluxo inteiro** (`scripts/testar_hosts_auto.sh`, parte 5): o CUDA falso fica mais lento a cada cópia
  (tempo crescendo ao longo do job). Resultado:
  - o job reprovou por R1 (100% das condições com tendência);
  - o pacote e o `.sha256` ficaram guardados e o registro marca o job como reprovado;
  - o próprio job pediu ao Slurm o índice 2 no mesmo host;
  - correção (22/11, 00:50): o job **sem** defeito da parte 4 também pode reprovar. Isso aconteceu no PCAD (839566,
    bali2, shared, 23% com tendência) e numa das execuções na máquina do teste local. A causa é o CUDA falso: ele copia
    na CPU de uma máquina compartilhada, sem nó exclusivo. **Não é característica do PCAD nem das GPUs.** O teste
    passou a conferir só que a decisão foi gravada e é coerente; o job limpo controlado fica no teste sintético.
    Característica verificada do PCAD, em nós exclusivos: taxa de reprovação por host na campanha de 28/10 (0% a 22%).
  - TESTE_HOSTS_AUTO_OK.
- **Decisão reproduzível:** `scripts/reverificar_campanha.py` refaz a decisão de cada job a partir dos dados guardados e
  compara com a gravada (REVERIFICACAO_OK nos dois snapshots do teste). Roda no PCAD sobre cada campanha nova.
  - No PCAD (job 839567, draco1), sobre as campanhas reais: teste integrado (3 jobs), teste de hosts sem lista
    (1 job até agora) e piloto do aquecimento (17 jobs, 1 reprovado): 0 decisões diferentes da gravada.
- **Comparação competitiva dos 11 hosts** (`entrega-e3/R/competicao.R`).
  - **Pergunta do autor:** como mostrar quem é melhor, em qual tamanho e com qual memória, no mesmo espaço e em
    poucos slides.
  - **Proposta:**
    - F8: um ponto por host numa escala comum, do mais rápido ao mais lento, com IC95%, cada job como ponto e o
      1º grupo, sem diferença detectada, em vermelho. Em 256 MiB o eixo é a vazão a partir de zero, com o teto do
      enlace; em 4 KiB, o tempo a partir de zero.
    - F9: a posição de cada host em cada tamanho, colorida pelo grupo.
  - Base: Aula 19 (dot plot, ordem do melhor ao pior, rótulo direto, menos de 6 *curvas*); anotações de 16 e 18/11
    (ordem do hardware, `geom_jitter`, IC da diferença contendo zero = diferença não detectada).
  - Protótipo local com a campanha de 28/10.
  - Uso no relatório e nos slides: decisão do autor.

## 22/11/2026, 00:55: gráfico em tempo e desenho do experimento

- **Crítica do autor ao F9:** é difícil de bater o olho, e nenhuma figura mostra em **tempo** quanto cada host é
  melhor. Nos tamanhos pequenos não se vê quem tem vantagem.
- **Resposta: F10.**
  - Barras de tempo a partir de zero, do mais rápido ao mais lento, em 4 KiB, 1 MiB e 256 MiB (pinned, CPU→GPU,
    K = 1).
  - O tempo vai escrito na barra, com "+x µs/ms" em relação ao 1º; IC95% e cada job como ponto.
  - Atlas A10 com os 10 tamanhos em cada memória × direção.
  - Base: Aula 19 (barras para categorias, do melhor para o pior, IC, zero, rótulo direto) e anotação de 18/11
    (jitter, experimentos visíveis).
  - F8 e F9 ficam como apoio.
- **Correção de fonte:** o "dot plot" da aula 19 é a distribuição de uma variável, não o ponto por host. O ponto por
  host (F8) é escolha do projeto, justificada por Cleveland e McGill. Corrigido em `graficos-e-estatistica.md`.
- **Desenho do experimento explicado** em `docs/regras/desenho-e-comparacoes.md`:
  - 160 condições × 11 hosts = 1.760 células;
  - J jobs por célula, 30 repetições por job;
  - comparação entre hosts sempre na mesma condição: 160 rankings;
  - efeito de cada fator dentro do host, pela diferença no mesmo job.

## 22/11/2026, 01:10: lição sobre escolha de figura; host como fator

- **Lição (autor):** a figura certa é a que leva à conclusão certa. O F9 levou a ler as AMD como melhores em
  tamanhos pequenos, quando eram as piores. Este trabalho é um benchmark: a base são as figuras dos benchmarks de
  transferência, com as técnicas das aulas. Regra registrada em `graficos-e-estatistica.md`; item 33 do checklist.
- **Host como 5º fator:** declarar no desenho os 4 fatores manipulados e o host como fator observado, que não é
  sorteado. A comparação entre hosts é lida por condição por causa da interação host × tamanho. Ver
  `desenho-e-comparacoes.md`; item 34 do checklist.

## 22/11/2026, 01:05: versão escolhida das figuras de comparação; "latência"

- **Escolha do autor:** F10 + A10, F8 grande, F8 pequeno e F5 são a versão atual. O F9 sai do corpo. Ajustes pequenos
  no item 33.
- **"Latência":** o benchmark mede só o tempo do buffer inteiro, de ponta a ponta até a sincronização final. Não
  mede latência à parte. Em buffers pequenos, esse tempo é quase todo custo fixo por chamada. As legendas foram
  corrigidas para não chamar isso de latência.
- **Para as entregas (item 34):** a leitura do host por condição, por causa da interação host × tamanho, vai para a
  seção 4 do relatório e para um slide, com as diferenças em µs/ms.

## 22/11/2026, 01:25: item 34, desenho do experimento no relatório

- **Seção 4.1 do relatório:**
  - Tabela dos 5 fatores: B, M, D e K manipulados e sorteados; a configuração (host) observada e não sorteada.
  - O texto diz que o efeito de B, M, D e K é causal dentro da configuração e que a comparação entre configurações
    descreve sistemas completos.
- **Nova seção 4.2, "Estratégia de análise":**
  - entre configurações, sempre na mesma condição (160 rankings), por causa da interação configuração × B;
  - dentro da configuração, pela diferença no mesmo job;
  - condição de referência pinned, H2D, K = 1;
  - o fatorial completo fica no complementar.
- **Diagrama D1** (`entrega-e3/R/diagrama_doe.R`, J lido de `precisao-por-host.csv`):
  - no material complementar, para não aumentar o corpo;
  - fica para o slide do DOE.
- **Correção pré-existente:** duas referências do corpo ao complementar sem o prefixo `C-` (`sec:enlace`,
  `sec:variabilidade`) apareciam como "??". Corrigidas.
- **Compilação local:** sem referência indefinida. Corpo cerca de 0,6 página maior; o corte para 15 páginas continua
  no item 9.

## 22/11/2026, 02:30: correção dos achados R-001 a R-012 (revisão do commit 8bde98b)

- **R-001 e R-003, grupos.** Entram na conta:
  - Welch com correção de Holm em cada condição, em duas famílias: vizinhos no ranking e cada host contra o líder;
  - o 1º grupo = o líder e os hosts sem diferença detectada para ele (sem encadear vizinhos).
  - Resultado na campanha de 28/10: o líder se distingue do 2º em 124 de 160 condições (antes, sem correção, 128); o
    1º grupo tem 1 host em 127 condições, 2 em 31 e 3 em 2. Relatório 5.1 atualizado.
- **R-002, preflight.** Campo obrigatório ilegível não aprova, nem com a referência também ilegível. As
  referências dos 9 hosts descritos têm todos os campos (conferido antes de mudar).
- **R-004, nó com NVIDIA e AMD.** Aceito com o backend fixado no plano, desde que haja GPU desse fabricante.
- **R-005, J.** O plano pode trazer só `J_default`.
- **R-006, reverificação.** Falha quando o plano pede verificação e um job completo não tem a decisão gravada.
- **R-007.** A documentação de G1 passou a dizer t(pageable) − t(pinned), como no código.
- **R-008 e R-009, F2z.** Cada painel traz J, n e as medidas fora da janela; a nova F2zc mostra 20 e 80 classes em
  256 MiB.
- **R-010 e R-011.** Documentados as quatro condições fixas dos gráficos de cada job e os limites de R1/R2. Os
  critérios não mudaram.
- **R-012.** Os gráficos de cada job usam o tema e a legenda comuns; a preparação copia `tema.R` para o snapshot.
- **Testes locais:** TESTE_VERIFICACAO_OK e TESTE_HOSTS_AUTO_OK, com quatro casos negativos novos. O primeiro teste
  pegou um erro meu (variável fora de escopo no worker) antes de qualquer envio ao PCAD.

## 22/11/2026, 13:20: resultado do piloto do aquecimento e do teste em hardware

- **Piloto do aquecimento** (`~/cmp223-etapa3-runs/piloto-aquecimento-20261122`):
  - beagle, blaise, lunaris e sirius completos, 5 jobs cada (1 job da blaise reprovado por R1/R2, mantido);
  - grace2 ainda na fila (job 839543, pendente);
  - análise pela regra registrada antes da coleta (`entrega-e3/R/escolher_aquecimento.R`, job 839618; F7 e CSVs em
    `analise/`).
- **Resultado da regra, sem mudá-la:** `R_CAMPANHA3=indefinido`. Com 5 passadas, a 1ª repetição formal ainda fica
  acima do nível normal em dois hosts. Pela regra, a decisão volta ao autor.

  | host | R pela regra | extremas na 1ª formal | nível normal (reps 11–30) |
  |---|---|---|---|
  | beagle | indefinido | 6,62% | 6,00% |
  | blaise | indefinido | 6,25% | 5,00% |
  | lunaris | 1 | 1,00% | 1,38% |
  | sirius | 0 | 1,38% | 2,25% |

- **O que a F7 mostra (fato, sem interpretação):**
  - na beagle e na blaise, a 1ª passada de aquecimento tem 12% e 14% de medidas extremas;
  - da 2ª passada em diante, a taxa fica perto de 6–8%, e depois cai devagar ao longo das repetições formais 1 a 10;
  - na lunaris e na sirius não há efeito visível.
- **Teste em hardware do workload sem lista fixa:**
  - **beagle** (839559, host conhecido): CUDA, referência existente (GPU 0000:05:00.0, sem referência criada),
    preflight sem falha, a mesma GPU nas 4.800 linhas, aquecimento separado (320 linhas), aprovado (R1 1,25%),
    gráficos gerados, `.sha256` OK.
  - **sirius** (839560, tratada como host novo): HIP detectado, `referencia-criada.json` com GPU 0000:0b:00.0 (a
    mesma das campanhas), preflight sem falha, aprovado, `.sha256` OK.

## 22/11/2026, 14:00: critério para o número de passadas de aquecimento, ANTES de calcular

- **Decisão do autor (13:52):** como a regra do piloto deu "indefinido", a escolha segue um método publicado, e não
  preferência. As aulas só dizem "take care of warm-up" e "remover o que se identifica como aquecimento" (Aula 22),
  sem dar um número nem um método.
- **Método adotado:** Jain (1991), cap. 25, remoção do transiente, "Initial Data Deletion":
  - as réplicas são os jobs do piloto de cada host;
  - a observação j é a j-ésima execução do job: 1 a 5 são passadas de aquecimento e 6 a 35 as repetições formais;
  - x_ij é o tempo médio da execução j no job i, com cada condição dividida pela mediana dela nas repetições 11 a 30
    do mesmo job, para que as 160 condições pesem igual;
  - para cada l, calcula-se a média geral sem as l primeiras execuções; o joelho é a duração do transiente.
- **Joelho, critério fixado agora:** o menor l tal que descartar até mais 10 execuções muda a média geral em no
  máximo 0,5%, um décimo da meta de precisão (±5%).
  - R do host = l, limitado às 5 passadas medidas; R da campanha 3 = o maior entre os hosts.
  - Se l passar de 5, isso é relatado.
- **Script:** `entrega-e3/R/aquecimento_jain.R`, testado com dados sintéticos de transiente conhecido antes de rodar
  nos dados do piloto. A grace2 entra quando o piloto dela terminar; se ela mudar o R, o resultado é refeito pelo
  mesmo critério.

## 22/11/2026, 14:10: resultado do critério de Jain (registrado às 14:00)

- Job: `entrega-e3/R/aquecimento_jain.R` nos 4 hosts completos do piloto (5 jobs cada); saídas `jain-*.csv` e `F7b` em `analise/`.
- **Resultado: joelho em l = 0 nos 4 hosts, R_CAMPANHA3 = 0.** Descartar o início do job muda a média geral em menos de 0,5% em todos.
- Trajetória média (tempo da execução dividido pela mediana estável da condição): beagle 1,026 na 1ª passada contra 1,005 nas execuções 16 a 35; blaise 1,021 contra 1,007; lunaris e sirius sem excesso. O efeito existe na 1ª execução, mas é de 1% a 2% numa execução de 35 e não altera a estimativa.
- Cada condição continua com os 5 aquecimentos próprios antes de ser medida (protocolo da E2, `warmup` do plano). R = 0 significa nenhuma passada completa extra pela grade.
- A grace2 (piloto na fila) entra quando terminar, pelo mesmo critério; se o joelho dela passar de 0, o R da campanha muda.

## 22/11/2026, 18:40: R-001 e R-011 (conferência de e9aa92d)

- **R-001:** a família de Holm agora são os 55 pares de hosts de cada condição, corrigidos uma vez e antes de
  selecionar pelo ranking. As decisões contra o vizinho e contra o líder leem o p ajustado do par. Os IC95% desenhados
  são individuais.
  - Evidência: `tests/ranking/simular_holm.R` (4.000 condições com 11 hosts iguais, semente fixa): falso positivo
    3,52% com Holm-55, contra 13,35% na regra anterior (Holm só nos 10 pares escolhidos).
  - Campanha de 28/10: o líder se distingue do 2º em 124 de 160 condições (igual); o 1º grupo tem 1 host em 124
    condições, 2 em 34 e 3 em 2 (antes, 127/31/2). As 3 mudanças são todas com K > 1, como a revisão apontou.
- **R-011:** `verificacao-dos-jobs.md` agora separa as contas que decidem (tendência e lag 1 em R1; deslocamento em
  R2) das informativas (histograma, QQ, aquecimento, bimodalidade, outliers, COV). Diz também que a aprovação não
  certifica normalidade, independência nem ausência de aquecimento. Nenhum veto novo; nenhuma campanha reclassificada.

## 22/11/2026, 19:00: campanha 3, preparação

- **Decisão do autor (18:30):** os mesmos 11 hosts desde a E1; host fora do ar ou ocupado fica esperando na fila,
  como nas outras campanhas.
- **Plano:** `workflow/campanha3-etapa3-20261122.json` e a liberação correspondente.
  - Mesma grade, N = 30, os 5 aquecimentos por condição e os mesmos J da formal de 28/10.
  - R = 0 passadas completas (Jain).
  - Verificação R1/R2 com gráficos; reposição até 25% de J.
  - Sementes na faixa 3300000.
- **Workload, ajustes feitos antes de submeter (testados localmente e no PCAD):**
  - `esperar_fora_do_ar`: um host escolhido que está fora do ar entra se o plano diz a partição dele; os jobs esperam
    na fila. Host inexistente continua recusado.
  - `seed_group_stride`: o passo entre grupos de semente vem do plano (1000 na campanha 3). A preparação recusa um
    passo que não passe do maior índice possível (J + reposições).
  - **Achado:** nas campanhas de 28/10 e formal2 o passo era 100, e a grace2 (J = 115) podia repetir a semente da
    lunaris (índice 101 da grace2 = índice 1 da lunaris). A semente só fixa a ordem sorteada das condições, e cada
    job roda numa máquina diferente; fica declarado como limitação dessas campanhas.
- **grace2:** só é submetida depois do piloto de aquecimento dela, pelo critério de Jain registrado.

## 22/11/2026, 18:45: campanha 3 submetida

- Snapshot `~/cmp223-etapa3-runs/campanha3-20261122` (commit da86695; 11 hosts em hosts.json; poti2 e hype4 fora do ar na preparação).
- Submetidos 10 hosts, índice 1 de cada, com encadeamento automático: jobs 839633 (beagle) a 839642 (tupi4). A poti2 espera na fila (nó fora do ar).
- A grace2 fica retida até o piloto de aquecimento dela terminar e passar pelo critério de Jain.

## 22/11/2026, 19:20: itens 23, 33 e 11 (preparação); item 9 fica para depois da campanha 3

- **Item 33 e item 23:**
  - a F10 entra no corpo no lugar da F1 (seção 5.1) e mostra cada job como ponto;
  - legenda com as 11 barras declaradas;
  - `geom_errorbarh` trocado por `geom_errorbar(orientation = "y")`, porque está obsoleto no ggplot2 4.0 do Guix;
  - o pipeline copia F10, F8 e F2zc para o relatório;
  - no texto da 5.1, "empate prático" trocado por "diferença pequena, que não resiste à retirada de um job" e
    corrigido um `\\%` que quebrava a linha.
- **Item 11:** `scripts/empacotar_dados_etapa3.py` agora inclui a campanha 3, o piloto de aquecimento, os testes do
  workload e a validação v3.2.
  - Uma pasta sem `archives/`, como a da validação, é copiada inteira.
  - Testado localmente com snapshots falsos: pacote, SHA256SUMS, extração e verificação dos hashes deram PASS.
  - Roda no PCAD quando a campanha 3 terminar.
- **Item 9, razões no texto:** fica para depois da campanha 3. Os números do texto vão mudar, e reescrevê-los agora
  seria digitar à mão números que vão ser regenerados.
  - Frases a trocar por diferença (µs/ms):
    - seção 3: "2,2 vezes mais lenta no Grace2, 1,17 no Hype5 e 1,12 no Draco3";
    - seção 5: "chegam a 1,75 vez";
    - seção 6: "(2,2 vezes)" e "39% menos";
    - seção 7: "39% menos" e "a metade do throughput".
  - Razões que são métricas de modelo (observado/previsto, 0,79–1,25; erro em dados novos/retidos, 0,69–1,21) ficam,
    declaradas como tal.

## 22/11/2026, 19:10: R-014, R-015 e R-016 (auditoria do atlas pelo revisor)

- **R-016, robustez.** `entrega-e3/R/robustez.R` agora responde à pergunta do texto: uma retirada só, de um job, de
  qualquer host.
  - O líder é estável se nenhuma retirada isolada o troca. Resultado com os aprovados de 28/10: 149 de 160 estáveis;
    as 11 exceções são 10 entre Poti2 e Tupi4 e 1 entre Tupi4 e Lunaris.
  - O critério antigo, que combina a pior retirada do líder com a melhor do 2º, fica como coluna mais conservadora
    (`lider_robusto_combinado`) e sinaliza 12.
  - Os mesmos números da auditoria (`comparacao-definicoes-robustez.csv`). Texto da 5.1 alinhado.
- **R-014 e R-015, atlas de 160 páginas.** É apoio histórico (442 jobs completos, eixos automáticos, sem J/n por
  página) e não entra na entrega; o original fica preservado. Regra registrada em `docs/regras/auditoria-eixos.md`.
- **Para o texto do autor (não escrito aqui):**
  - separar estrutura entre jobs e dentro do job;
  - registrar as falhas de precisão e a sensibilidade;
  - não atribuir causa física (NUMA, clock, driver) aos picos sem teste controlado.

## 22/11/2026, 19:40: conferência da campanha 3; falha da grace2 no piloto e correção

- **Campanha 3, primeira conferência:** 59 jobs completos em 8 hosts (beagle 3, blaise 6, cidia 5, draco3 3,
  lunaris 14, saude 7, sirius 12, tupi4 9). Em todos:
  - preflight sem falha, a mesma GPU nas 4.800 linhas e nenhuma passada extra de aquecimento (R = 0);
  - semente = 3300000 + índice + 1000 × grupo;
  - pacote com `.sha256` válido e gráficos de verificação gerados;
  - o próximo índice encadeado na fila.
  - A sirius já completou os 12 jobs, todos aprovados.
  - Reprovados por R1/R2 até aqui: 10 de 59 (blaise 2, draco3 2, lunaris 2, saude 3, tupi4 1), guardados e com
    reposição automática. A taxa por host vai para o relatório; nenhum critério foi mudado.
  - A poti2 continua fora do ar, e a hype5 espera recurso.
- **Piloto da grace2 (job 839543):** mediu tudo, mas o job falhou nos gráficos de verificação.
  - Causa: o pacote R do Guix é x86_64 e a grace2 é ARM (aarch64).
  - Pela regra "falha interrompe o host", os outros 4 jobs não rodaram. A campanha 3 da grace2 teria o mesmo problema.
- **Correção do workload:**
  - os gráficos não decidem (R-011), então uma falha neles não derruba mais o job: a medição e a decisão R1/R2 ficam
    gravadas;
  - num nó que não é x86_64 o gráfico é adiado sem tentar, e `workflow/graficos-pendentes.sbatch` gera depois, num nó
    x86_64, os gráficos que faltarem, com `.sha256` próprio e fora do pacote selado do job;
  - teste novo (parte 6 de `testar_hosts_auto.sh`): job num nó ARM simulado termina com a decisão gravada e o gráfico
    adiado.
- **Próximo:**
  1. novo snapshot do piloto só da grace2, com o código corrigido;
  2. Jain na grace2;
  3. se o joelho for 0, snapshot da campanha 3 só da grace2 (mesmo plano, mesmas sementes) e submissão.
  - Os dados do job 839543, que falhou, ficam guardados e não entram na análise do piloto.

## 22/11/2026, 21:45: campanha 3 (2ª conferência) e grace2

- **Campanha 3:** nenhum job falhou. Completos/reprovados por host: beagle 10/1, blaise 17/8, cidia 16/1, draco3 11/4, lunaris 32/4, saude 23/13, sirius 12/0, tupi4 40/6. Em todos: preflight sem falha, mesma GPU nas 4.800 linhas, semente pela regra, `.sha256` OK e gráficos gerados. A poti2 segue fora do ar e a hype5 espera recurso.
- **Taxa de reprovação alta na saude (13 de 23) e na blaise (8 de 17).** Na campanha de 28/10 a saude já reprovava 9 de 22 por deriva ao longo do job. A reposição é limitada a 25% de J; se o host terminar com menos jobs aprovados que J, a precisão alcançada é declarada. Nenhum critério foi mudado.
- **Piloto da grace2** (snapshot novo, código 4c0f2b1): 5 jobs completos, aprovados, gráficos adiados (ARM). Jain: joelho em l = 0, R = 0 (trajetória 1,004 na 1ª execução). R = 0 vale para os 5 hosts do piloto.
- **Grace2 na campanha 3:** snapshot `~/cmp223-etapa3-runs/campanha3-grace2-20261122` (mesmo plano, mesmas sementes, só grace2), job 839824 encadeado. Gráficos pendentes do piloto da grace2: job 839825 (nó x86_64).

## 22/11/2026, 23:10: saude e blaise precisam de ajuste? Diagnóstico das reprovações

Conta: `analysis/diagnostico_reprovacoes.py` (só lê os dados; saída em `campanha3-20261122/diagnostico/`). Base: jobs com decisão até 23/11 03:00 UTC.

- **Por que reprovam:** quase só R1, por tendência. Na saude, 16 de 28 jobs; nos reprovados, mediana de 17,8% das condições com tendência (o acaso daria ~1%). Na blaise, 8 de 17; mediana de 11,6%.
- **Onde:** o tempo cai ao longo do job (ρ < 0 em 301 de 406 marcações na saude e em 138 de 162 na blaise), sobretudo nos tamanhos pequenos (saude: 277 pequenos, 139 médios, 51 grandes). É um padrão do host, não ruído.
- **Tamanho prático:** a deriva (10 últimas menos 10 primeiras repetições) tem mediana de 2,0% (saude) e 2,8% (blaise) nas condições marcadas, abaixo da meta de 5%. O Spearman detecta que há tendência, não o tamanho dela.
- **Viés da exclusão:** média dos reprovados menos média dos aprovados, por condição: mediana -0,00% na saude (p10 -0,5%, p90 0,7%) e +0,19% na blaise (p90 1,4%). Excluir os reprovados não desloca a estimativa; só custa precisão.
- **Precisão (meta do plano: semi-amplitude do IC95% <= 5%):** com os aprovados, 159 de 160 condições na saude (12 jobs; pior 6,3%) e 160 de 160 na blaise (9 jobs; pior 4,0%). Com todos os jobs, 160 de 160 nos dois.

**Decisão:** nenhum ajuste na campanha 3. Critérios: (1) as regras R1/R2 e o teto de reposição foram fixados antes da coleta; mudar depois de ver os dados é decisão post hoc (Simmons et al. 2011; Gelman e Loken 2013) e não é feito; (2) a meta de precisão do plano é atingida; (3) a exclusão não enviesa a estimativa. Vai para o relatório: a taxa de reprovação por host, o padrão (queda do tempo ao longo do job nos tamanhos pequenos), a condição da saude fora da meta e a análise de sensibilidade com todos os jobs (já prevista no plano). Limite declarado de R1: reprova por significância estatística, não por tamanho do efeito.

## 26/11/2026, 00:15 a 01:00: Aulas 23 a 25 aplicadas; auditoria dos números do relatório

- **Fontes:** aula23 (regressão linear simples, 23/11), aula24 (diagnóstico, 25/11) e aula25 (modelos lineares
  múltiplos, 30/11, ainda não dada) em `~/cmp223-fontes/original/Aulas/`, com texto em `texto/` e linhas novas no
  `INDICE.md`. Não há anotação do autor para 23/11 nem 25/11.
- **O que se aplica (regras em `docs/regras/graficos-e-estatistica.md`, seção "Regressão e modelo linear"):**
  `entrega-e3/R/modelo.R`, chamado pelo `construir.sbatch`, faz:
  - ajuste por mínimos quadrados ponderados (peso 1/t²), com IC95% dos coeficientes;
  - os 4 gráficos de resíduos (M1 a M4), incluindo o resíduo pela ordem de execução dos jobs, e a distância de Cook;
  - o host como fator, com teste F e AIC entre o modelo com interação e o aditivo;
  - memória pageable com um regime contra dois;
  - IC da média contra intervalo de predição;
  - alocação de variação no log do tempo.
  O que vem da Aula 25 é conferido depois de 30/11.
- **Achado (auditoria):** o relatório ainda trazia números da campanha de 28/10 digitados à mão: 442 jobs, 13.260
  repetições, n½, K = 64, Holm, alocação de variação, host médio, direção e afinidade. Viraram macros da campanha
  final. `scripts/auditar_numeros_digitados.py` roda no build com `--estrito`; as exceções (constantes do desenho,
  especificação PCIe, identificadores) estão justificadas uma a uma em `docs/regras/numeros-permitidos.csv`.
- **Holm** agora vem do pipeline (teste t das médias de job, o mesmo do IC). Na campanha de 28/10 ele dá 157
  comparações em que a pageable é mais rápida, e não as 161 do caderno de modelos (que usava outro teste); o texto
  passa a usar só o valor do pipeline. Ponto para o revisor.
- **Páginas:** compilado localmente com figuras de marcação, o relatório tem 18 páginas e as referências começam na
  18 (antes, 19). Os detalhes de ambiente, dimensionamento e comparações foram para o material complementar. A
  contagem real é refeita com as figuras da campanha 3.
- **Correção de texto:** "nenhuma observação foi removida" deixou de valer com a verificação R1/R2. Agora: nenhuma
  medida isolada foi removida, e os jobs reprovados ficam fora das estimativas, guardados.

## 26/11/2026, 01:00 a 01:20: build da campanha 3 (841302) conferido; dois achados

- **Build 841302:** ENTREGA_E3_DADOS_OK, com 231 macros. Commits: 48766aa (dados brutos da campanha 3, 485 jobs),
  9b73c05 (saídas do build), dcbae00 (anotações de 23/11 e 25/11). Novo build com tudo junto: 841307.
- **Achado 1: Poti2 e Tupi4 mais lentos na campanha 3.** Em pinned H2D de 256 MiB, os dois entregam 18,7 GB/s em
  todos os jobs (29 e 57), contra cerca de 24 GB/s na campanha de 28/10. Grace2, Lunaris e Sirius não mudaram.
  - O que os jobs registraram e é igual nas duas campanhas: driver 590.44.01, CUDA 13.1, kernel, nvcc 12.4, mesmas
    flags de compilação, enlace Gen4 x16 (`analysis/comparar_ambiente_campanhas.py`; `pcie_query.txt`).
  - O código do benchmark mudou (v3.2: seleção da GPU pelo endereço PCI e aquecimento em passadas), mas o trecho
    cronometrado é o mesmo (diff de `benchmark_source.cu` entre os pacotes).
  - Teste para separar código de nó: `scripts/ab_versoes_benchmark.sbatch`, que roda as duas versões no mesmo job,
    em ordem alternada (blocking). Jobs 841310 (tupi4, na fila) e 841311 (poti2, nó fora do ar; espera).
  - Até o resultado, o texto não atribui causa.
- **Achado 2: os resíduos do modelo (M1, dados reais) têm forma.** Na ordem de execução (M3), não aparece tendência
  em nenhum host: a independência se sustenta, e a falta de controle ao longo da campanha não explica a forma. Pelo
  tamanho (M1), os resíduos se agrupam por condição: com K > 1 e tamanhos médios (16 KiB a 1 MiB), ficam positivos,
  perto de +3 em vários hosts; em Poti2 e Tupi4, ondulam (positivos de 1 a 16 MiB, negativos em 64 e 256 MiB).
  - Leitura possível (anotação de 25/11: "fator não incorporado"): o custo de cada chamada depende do tamanho de cada
    pedaço (B/K), e o throughput de saturação não é constante nos tamanhos grandes.
  - A interação B × K já aparece na alocação de variação. A interpretação fica com o autor (pergunta-guia).
- **Erro de previsão (jobs pares):** NVIDIA de 0,6% a 9,9% (o maior em Poti2 e Tupi4, H2D); AMD de 11% a 21%.
- **Páginas:** com as figuras reais, as referências começam na página 18; o corpo tem cerca de 17 páginas.

## 26/11/2026, 01:30 a 02:10: os resíduos invalidam o experimento? Investigação

Detalhe completo em `docs/INVESTIGACAO-RESIDUOS-20261126.md`.

- **Pergunta (autor):** os resíduos com forma vêm de um experimento ruim (controle, métrica, fator) ou do modelo?
- **Cinco testes, cada um com o resultado que acusaria o experimento:**
  1. resíduo × ordem de execução: sem tendência;
  2. verificação R1/R2: taxa baixa e sem viés;
  3. resíduos agrupados por condição, com o mesmo sinal em todos os jobs;
  4. o perfil do custo por chamada se repete na campanha de 28/10 (r = 0,996, 660 pares);
  5. pôr o tamanho do pedaço no modelo baixa o AIC em 22 de 22 e o erro nos jobs não usados no ajuste em 21 de 22.
- **Decisão:** o experimento é válido, e o modelo de 3 parâmetros estava incompleto. O modelo corrigido (α por classe
  de B/K) entra no pipeline (`modelo.R`, seção 7) e no relatório (5.5). Nenhum job é descartado.
- **Mecanismo NVIDIA:** compatível com a troca de caminho do driver em 24 KiB (inline DMA → motor de cópia; Yan, Karlin
  e Grant, arXiv 2604.26889). No caso AMD, o mecanismo fica como hipótese; o teste possível é `HSA_ENABLE_SDMA=0`.
- **Poti2 e Tupi4:** fica uma onda nos tamanhos grandes, por outra causa (queda de vazão a partir de 1 MiB, nova na
  campanha 3). O estado registrado do nó não mudou (`diff_estado_jobs.py`). A decisão depende do teste A/B e foi
  registrada antes do resultado.

## 26/11/2026, 02:00 a 04:10: builds travados, correções e build completo da campanha 3

- **841307 e 841318 travaram no `modelo.R`:** o R abria 34 threads de BLAS num nó com carga 42 em 32 núcleos (draco6).
  O `env -i` do wrapper Guix apagava `OPENBLAS_NUM_THREADS`. Correção no próprio wrapper do `construir.sbatch` e do
  `workflow/rscript-guix.sbatch` (089b8e9). Rodado localmente com os dados reais, o `modelo.R` inteiro leva 15 s.
- **841334 e 841336 falharam no caderno:** `include_graphics` com vetor de caminhos, e depois `rel_path`. Corrigido e
  conferido renderizando o caderno localmente com os dados reais (c81b060, 33c4bfc).
- **841337 completo:** CADERNO_OK, AUDITORIA_NUMEROS_OK, ENTREGA_E3_DADOS_OK, 254 macros. Números da investigação
  dos resíduos, saídos do pipeline:
  - teste 3: 507 condições com resíduo médio de 1 desvio ou mais, com mediana de 100% de concordância de sinal entre jobs;
  - teste 4: r = 0,996 em 660 pares;
  - teste 5: AIC menor em 22 de 22 e erro menor em 21 de 22; AMD de 1,0% a 7,9%, NVIDIA até 4,8%.
- **Relatório:** compilado com as figuras e os números reais, sem erros e sem referência indefinida; referências na
  página 19. **Slides:** 8, gerados e conferidos renderizados. Pendências:
  - slide 6 com figuras de 11 painéis, densas para slide;
  - slide 2 com o diagrama pequeno;
  - slide 7 sem as dificuldades desta noite.
- **M5/M6:** passaram a usar o modelo corrigido. O intervalo de predição estreitou; continua largo no Draco3, na Poti2,
  na Tupi4 e no Lunaris, onde há falta de ajuste conhecida.

## 26/11/2026, 09:00 a 10:30: material complementar auditado e build preso à campanha 3

- **Achado (erro do construtor):** os builds 841348, 841350 e 841377 rodaram a campanha de 28/10, porque o
  `construir.sbatch` usava 28/10 quando nenhuma campanha era passada. As saídas de 841348 e 841350 foram commitadas
  como se fossem da campanha 3 (88e9cc0, 39b83b0). Os dados brutos e o código não foram afetados.
- **Correção definitiva:** a campanha da entrega fica num lugar só, `entrega-e3/CAMPANHA-FINAL.txt`
  (`dados/campanhas/campanha3-20261122`); o build lê esse arquivo e para com erro se receber outra campanha sem
  `CMP223_OUTRA_CAMPANHA=1` (3ab4b17). Build 841378 refeito sobre a campanha 3 e commitado (bae44ff): 485 jobs,
  428 aprovados, meta atingida em 1.751 das 1.760 combinações.
- **Material complementar:** tinha 205 números digitados, fora da auditoria, e parte vinha da campanha de 28/10
  (tabelas de precisão, ficha, resposta e complementares; figura de alocação). Agora:
  - números da campanha final saem de `numeros.R` como macros, inclusive a tabela de precisão;
  - números da campanha de 28/10 e das campanhas complementares saem de `entrega-e3/R/complementares.R`, por
    diferença (job lento do Lunaris em ms a mais por tamanho de cópia; validação cruzada em GB/s e µs; replicação em
    diferença relativa), e cada parágrafo diz de que campanha vem;
  - números de diagnóstico (auditoria do enlace, Cidia, piloto) ficam com a fonte em `docs/regras/numeros-permitidos.csv`;
  - a auditoria de números digitados cobre o c1; a alocação de variação ganhou a figura M7 da campanha 3 e o texto
    deixou de dizer que o job entra como bloco (o modelo não tem termo de job).
- **Slides:** deck novo no Git (`entrega-e3/slides/CMP223-E3-Apresentacao`); o deck rejeitado de 21/11 foi movido para
  `historico/slides-rejeitados-20261121/` sem apagar.
- **Diferença relativa em vez de unidades**, em três lugares (replicação, efeito NUMA, inflação da média pelos picos):
  com tamanhos de 1 KiB a 256 MiB, uma diferença em µs não resume as condições; continua sendo diferença, não razão
  entre alternativas.


- **Teste do pacote final (841385, commit 8f62549): PACOTE_OK.** 6.509 arquivos no inventário e extraídos, hashes OK, dados brutos OK, reexecução idêntica, 130 citações todas no pacote. Única falta: `report/relatorio.pdf`, que entra quando o autor fechar as seções 07 e 09; então o pacote é refeito com o mesmo script.

## 26/11/2026, 12:20: teste do limiar, primeiro host completo

- **Grace2 (5 de 5 jobs; análise pelo `analysis/limiar_pedaco.R`, job 841411):** o maior salto do custo entre pedaços vizinhos (pinned, H2D, K = 1) fica de 20 para 24 KiB, 0,51 µs, com IC95% acima de zero: **P1 confirmada no Grace2** (regra registrada: maior salto detectado entre 16 e 32 KiB). Saídas em `manuscript/etapa3-campanha3/limiar-pedaco-20261126/`; o texto do relatório (5.5) lê o resultado por macro e se atualiza quando os outros hosts NVIDIA completarem.
- **P2 (AMD, SDMA ligado e desligado):** Lunaris e Sirius têm só 2 de 5 jobs; o plano exige 5, então nada é concluído ainda.

## 26/11/2026, 14:10: A/B das versões do benchmark no Poti2

- **Job 841311 (Poti2), as duas versões no mesmo job, 180 medidas por condição:** pinned H2D de 256 MiB dá 18,92 GB/s com a versão da campanha 3 e 18,91 com a de 28/10; as outras 7 condições também coincidem (`manuscript/etapa3-campanha3/ab-versoes-20261126/`).
- **Decisão, pela regra registrada antes (INVESTIGACAO-RESIDUOS, seção 4):** o código não é a causa; o nó mudou entre 03/11 e 22/11, fora do que o job registra. A campanha 3 vale para o estado atual do nó; nada é refeito. Relatório 06 atualizado; a causa só pode ser verificada com os administradores. O A/B do Tupi4 (841310) segue na fila e só confirma.

## 28/11/2026, 05:30: limiar (4 NVIDIA e Lunaris completos) e A/B do Tupi4

- **A/B Tupi4 (841310):** as duas versões medem 18,77 GB/s (pinned H2D, 256 MiB); confirma o Poti2: a causa é o nó, não o código.
- **P1 (job 841723):** maior salto na faixa de 16 a 32 KiB e detectado no Grace2 (20 a 24 KiB) e no Saude (16 a 20 KiB); no Tupi4 o maior salto fica de 20 a 24 KiB, mas sem diferença detectada; no Cidia, fora da faixa (8 a 12 KiB). **2 de 4: pelo critério registrado (3 de 4), P1 não se confirma.** O texto da 5.5 diz que a troca de mecanismo do driver fica compatível, não confirmada (o que foi escrito às 12:20 de 26/11 com só o Grace2 foi corrigido).
- **P2 Lunaris (5 jobs):** desligar o SDMA reduz o degrau entre 16 e 64 KiB (H2D: de -26,1 para -11,5 µs) mas o IC não inclui zero: P2 não se confirma no Lunaris; causa AMD em aberto. Sirius com 2 de 5 jobs: **quando completar, revisar a frase da 5.5** (com 2 jobs, o sinal com SDMA desligado era positivo).

## 28/11/2026, 05:40: corte do relatório (meta de 15 páginas)

- Movidos para o material complementar (Seção Variabilidade), sem apagar nada: histogramas F2, boxplot F3, Tabela de dispersão e figura F4 do aquecimento. O texto do corpo mantém os números e remete ao complementar. Corpo de 18 para 16 páginas (compilado local). A página restante depende das seções 07 e 09, do autor.

## 28/11/2026, 22:20: limiar completo (Sirius 5 de 5, jobs 841405, 841493, 841543, todos LIMIAR_OK em 28/11 15:19)

- **P2 Sirius (análise 841825):** com o SDMA ligado, H2D -10,4 µs (IC -10,8 a -10,0); desligado, +4,6 µs (IC 4,1 a 5,2). O degrau inverte de sinal, mas o IC não inclui zero: pela regra registrada, P2 não se confirma no Sirius, como no Lunaris (que só diminui). Leitura: o motor de DMA participa do degrau AMD sem explicá-lo sozinho; causa AMD em aberto. Texto da 5.5 ajustado ("muda o degrau ... mas não o elimina").
- Teste do limiar encerrado: P1 2 de 4 (não confirmada), P2 0 de 2 (não confirmada). Nada muda na campanha 3, no ranking nem no modelo corrigido (regra do plano).

## 28/11/2026, 23:00: por que há dois picos (item 4, feedback da E2)

Pergunta do Lucas na E2: o que causa as distribuições com dois picos e em que circunstâncias aparecem. Feito na campanha 3 (jobs aprovados), com `entrega-e3/R/picos.R`, regras escritas antes de rodar: um pico precisa de 10% das medidas, vale abaixo de 75% do menor pico, picos separados por 2% do tempo, nas três larguras de banda da curva de densidade. Para cada combinação com dois picos testamos, nesta ordem: jobs diferentes (≥50% da variação entre jobs), a cópia anterior no mesmo job (≥16 MiB, outra direção ou outro modo de memória; IC95% da diferença entre jobs sem o zero), deriva (segunda metade do job contra a primeira).

Resultado (build 841831, commit 2ff43c7): 250 de 1760 combinações host × condição têm dois picos (161 pageable): condição anterior 96, entre jobs 30, deriva 10, sem associação detectada 114 (59 no Hype5). Exemplo da condição anterior: Tupi4, 64~KiB, pageable, GPU$\rightarrow$CPU, K = 1, 3,2 µs mais rápida depois de cópia grande (mediana 14,4 µs), o mesmo recorte que a investigação de 28/10 achou no Poti2 e no Tupi4. Exemplo entre jobs: Lunaris, 96% da variação entre jobs.

Leitura: a ordem sorteada distribui a condição anterior igualmente, então a média não tem viés; os dois picos mudam o "tempo típico", por isso a mediana fica ao lado. Exploratório: limiares herdados da investigação de 28/10; causa física não testada. O grupo sem associação concentra-se no Hype5 (K80); hipótese não testada: resolução do relógio. Texto em 05a, Figura P1 no corpo, P2 no material complementar.

## 29/11/2026, 01:20 a 03:00: conferencia final, caderno completo, README

Pedido do autor: conferir tudo contra o enunciado, o feedback do Lucas (e-mail de 24/11) e os pedidos feitos, e completar o caderno final. Feito: (1) caderno-e3.Rmd completo (secoes 4b competicao, 5b dois picos, 6b diferencas no mesmo job, 6c NUMA, 7c testes registrados, 9 reproducao, 10 achados), com o tema comum e eixos desde zero; renderizado no build 841836 (CADERNO_OK). (2) README da raiz atualizado para a E3 (o de 06/11 dizia E2 pronta para envio e trazia razoes). (3) CHECKLIST: linhas que ainda citavam a campanha de 28/10 ou a campanha 2 atualizadas para a campanha 3. (4) ACHADOS-E3: A11 e A12, que so estavam no Projeto. (5) entrega-e3/CONFERENCIA-FINAL.md: requisitos do enunciado, feedback do Lucas, pedidos do autor, pendencias por dono, decisoes com recomendacao e a cola dos achados. Achados da conferencia: o GitHub ainda mostra o main de 11/09 (nao e ancestral do etapa3); o pacote de 26/11 tem 150 MB + 727 MB + 502 MB e nao leva o .git; o slide 7 usa 13 e 11 pt; o slide 8 so remete a secao 9 para o uso de IA; o texto vai ate a pagina 17; o revisor nao revisou nada depois de 22/11.

## 30/11/2026: o modelo do experimento (Aula 25)

Na aula de 30/11 o professor disse que construir o modelo do experimento é o mais importante da disciplina, será cobrado na E3 e tem de estar na conclusão (anotação `AULA 30-11`; slides 16 a 31 da Aula 25). O modelo existia (seção 5.7), mas como verificação, não como resultado central. Feito: `entrega-e3/R/modelo_final.R` compara a família estatística (ANOVA em log t, poda pela fração da variação, porque com dezenas de milhares de réplicas todos os termos têm três asteriscos) com a física (custo fixo + custo por chamada + bytes/banda, peso 1/t²), sem e com o custo por chamada por classe de pedaço, e um segundo regime de banda; validação nos jobs pares. Resultado (build 842183, commit 7ad3f2e): modelo físico com custo por chamada dependente do pedaço B/K (6 classes): erro mediano 1,6% nos jobs fora do ajuste, 352 parâmetros; 3 parâmetros: 8,0%; só estatístico (ANOVA podada em 1%, 140 parâmetros): 19,1%; alocação de log t: B 76,0%, K 10,8%, B×K 5,6%, host 3,8%. O segundo regime de banda reduz pouco o erro (1,5%) e não entra (parcimônia). Texto: seção 5.7 "O modelo do experimento", resumo, Figura M9 (corpo) e M8 (complementar), caderno 7b, slide 5. Pedido de revisão: `docs/PEDIDO-REVISAO-CODEX-MODELO-20261130.md`.

## 02/12/2026: auditoria de técnicas e ferramentas (item 43)

Leitura completa do material (aulas 1 a 25, Data Science in a Box, ERAD 2020, anotações do autor) e conferência, no
código, de cada técnica e ferramenta (`docs/AUDITORIA-TECNICAS-FERRAMENTAS-20261202.md`). Achados que pediram correção:
o projeto experimental gerado por código existia só para a campanha de 28/10 (agora `entrega-e3/R/projeto.R`, a cada
build, sobre a campanha final); a resolução e a sobrecarga do relógio não estavam declaradas e a sonda não rodou na
campanha 3 (jobs 842776 a 842786, `dados/diagnosticos/relogio-20261202/`); a ficha dos hosts usava o modelo de 3
parâmetros sem dizer que é o primeiro passo; Snakemake e Nix apareciam como se fossem da E3. Ferramentas da E3 com
propósito: CUDA/HIP, Slurm, Guix (R), R/tidyverse, RMarkdown, Python stdlib, Git, LaTeX. Não usadas, com motivo:
Jupyter, Docker, screening fracionário, LOESS, polinômio.

## 03/12/2026: textos do autor redigidos, ferramentas, corte para 15 páginas e relógio (item 44)

A pedido do autor, o Claude redigiu os textos de interpretação (caderno, 05a, 07 e item 5 da seção 9), marcados para o
autor reescrever. Ferramentas da E3 declaradas iguais no README, no relatório e no slide 8. Corpo do relatório em 15
páginas, com o que saiu movido para o material complementar. Introdução e discussão alinhadas ao modelo final; H3b
reformulada por diferença. Relógio: 5 hosts medidos em 02/12, 3 pela sonda de outubro (draco3, poti2, tupi4); beagle,
grace2 e hype5 com jobs na fila (nós ocupados por outros usuários por 6 a 17 h); o build seguinte inclui o que chegar.

## 03/12/2026, noite: Git entregável (item 46)

Pedido do autor: deixar o Git entregável, sem restos de outubro e da E2 misturados à E3, conferindo tudo.

- **Auditoria feita sobre o HEAD 2a39ae2 (6.906 arquivos):** o que vale para a E3 ficou em `docs/`, com índice em `docs/README.md`; o histórico foi para `docs/historico/` e `historico/`, com o mapa em `scripts/mapa-historico-20261203.txt`.
- **Erros achados e corrigidos:**
  - campanha errada no `entrega-e3/README.md`;
  - razão η_link no `README.md`;
  - trilha de auditoria e uso de IA ainda da E2;
  - reprodutor da E2 dado como o da E3;
  - local dos resultados na seção 9 do relatório;
  - números de 28/10 nas regras;
  - validação do pacote final reexecutando análises da E2. Agora ela reexecuta o build da E3 no pacote extraído.

## 05/12/2026: achados R-028 e R-029 da re-revisão independente (alvo a74d75c)

**R-029 (bootstrap com 4.000 reamostragens).** `entrega-e3/R/modelo_final.R` usava 100 reamostragens; a regra
registrada (`docs/regras/numeros-permitidos.csv`) é 4.000. Agora `NBOOT = 4000` (padrão; `CMP223_NBOOT` só para
teste), semente `set.seed(20261204)`, reamostragem de jobs inteiros dentro do host. Para caber no build, o sorteio de
J_h jobs com reposição virou um peso multinomial por job: como cada job tem as 160 condições do host, toda célula recebe
J_h linhas em qualquer reamostragem, a decomposição QR das células não muda, e cada reamostragem é uma multiplicação de
matrizes. O build confere os dois caminhos num sorteio (`BOOT_PESOS_CONFERE diferença máxima 2.1e-17`). A mediana do
erro de previsão é a mediana ponderada pelas contagens dos jobs, igual à mediana das linhas repetidas.
- Build 843385 (draco6): `BOOT_ANOVA 4000 reamostragens em 9 s`, `BOOT_PODA 4000`, `BOOT_MEDIANA 4000 reamostragens, 8 modelos`.
- Efeito: IC95% de B de 75,96% a 75,99% (era 75,97% a 75,99% com 100); erro de previsão do modelo de 6 classes 1,55%
  (IC 1,52% a 1,58%), 3 parâmetros 4,80% (4,73% a 4,86%), ANOVA podada em 1% 19,13% (19,06% a 19,24%); poda estável em
  100% das reamostragens. Os testes de Wald não usam bootstrap: `modelo-final-testes-wald.csv` ficou idêntico.

**R-028 (a apresentação responde só pinned, CPU→GPU).** O slide 1 agora traz a tabela do host mais rápido por memória
(pinned, pageable), direção (CPU→GPU, GPU→CPU) e faixa de tamanho (1–64 KiB, 256 KiB–4 MiB, 16–256 MiB), gerada de
`entrega-e3/tabelas/tabela-lideres.csv` (1º grupo, Welch com Holm nos 55 pares), e a lista dos casos em que a diferença
entre o líder e o 2º não foi detectada. O slide 8 resume quantas condições cada host lidera em cada faixa. Título, pergunta,
identidade e ordem do deck não mudaram; 8 slides; `SLIDES_CONFERIDOS_OK`; conferido no PDF do deck.

Hashes (SHA256, 12 primeiros):

| Arquivo | SHA256 |
|---|---|
| `entrega-e3/tabelas/modelo-final-anova.csv` | `fc7e97ae2642` |
| `entrega-e3/tabelas/modelo-final-comparacao.csv` | `f86560c06f2e` |
| `entrega-e3/tabelas/modelo-final-testes-wald.csv` | `4f9a9fc545ba` |
| `entrega-e3/tabelas/modelo-final-diagnostico.csv` | `171decbb4a11` |
| `entrega-e3/tabelas/numeros.csv` | `9bcdf5d46958` |
| `entrega-e3/tabelas/tabela-lideres.csv` | `15b455adafc3` |
| `entrega-e3/figuras/M9-escolha-do-modelo.pdf` | `95bf088d88df` |
| `entrega-e3/figuras/M10-modelo-final-qq.png` | `584d7957fb59` |
| `entrega-e3/figuras/M11-modelo-final-escala-locacao.png` | `e0df1aede916` |
| `entrega-e3/figuras/M12-modelo-final-diagnostico-44.pdf` | `e0f30bb07c18` |
| `report/relatorio.pdf` | `c46a9776451e` |
| `report/material-complementar.pdf` | `e44dabb4ce6e` |
| `entrega-e3/slides/CMP223-E3-Apresentacao.pptx` | `7b2baa652244` |
| `entrega-e3/slides/CMP223-E3-Apresentacao.pdf` | `b57089ed5e14` |

O mapa completo de figuras com hash está em `docs/regras/auditoria-eixos.md` (`scripts/mapa_figuras_hashes.py`).
Estado: R-028 e R-029 corrigidos, aguardando nova revisão independente; a entrega não está declarada pronta.

## 05/12/2026, tarde: R-030 e R-031 (rodada final a partir de b38fd6c)

**R-030 (autoria).** Por decisão do autor (05/12), os trechos de interpretação, conclusões, recomendações e o item 5
da declaração de IA continuam marcados (5 `\rascunho` no relatório e 20 `[REVISAR]` no caderno) como parte do
Henrique, que vai reescrevê-los com as próprias palavras. Roteiro com local, números (macros) e perguntas de cada
trecho: `docs/revisao/ROTEIRO-AUTOR-R030.md`. Estado: pendente do autor. Material de estudo para a sabatina:
`docs/revisao/DEFESA-ORAL-20261205.md`.

**R-031 (pacote do commit final).** `scripts/empacotar_etapa3_final.sbatch` agora roda os quatro validadores no pacote
extraído, antes de refazer o build, e guarda o log de cada um. Pacote do commit `13d40ea`, job 843401 (draco2), gerado
com `CMP223_ACEITA_MARCAS=1` só porque as marcas do autor estão lá:
- `CMP223-Etapa3-HenriqueHermany-20261205T1538Z-13d40ea`: 7.043 arquivos no inventário e extraídos; hashes conferidos
  após a extração; principal 163.476.374 bytes, dados brutos 753.291.504 bytes, pack Guix 832008 incluído;
- validadores no pacote extraído: `verificar_dados_git` OK, `conferir_slides` OK, `mapa_figuras_hashes` OK (o mapa
  refeito sai igual ao do commit), `auditar_numeros_digitados --estrito` OK;
- reexecução do build inteiro no pacote: 65 tabelas idênticas às do commit; aquecimento refeito dos dados brutos
  (`AQUECIMENTO_REPRODUZIDO_OK`); tudo o que relatório, slides e README citam está no pacote; `PACOTE_OK`.

| Arquivo | SHA256 (16) |
|---|---|
| `...-13d40ea.tgz` (principal) | `2fe55434b28158b2` |
| `...-13d40ea-dados-brutos.tgz` | `5450b6fe8daeb0bc` |
| `...-13d40ea-inventario.sha256` | `f879c881f545ed8e` |
| `guix-pack-832008-analysis-runtime.tar.gz` | `80c1f349a932599d` |
| `report/relatorio.pdf` | `c46a9776451e` |
| `report/material-complementar.pdf` | `e44dabb4ce6e` |
| `entrega-e3/slides/CMP223-E3-Apresentacao.pptx` | `7b2baa652244` |
| `entrega-e3/slides/CMP223-E3-Apresentacao.pdf` | `b57089ed5e14` |
| `entrega-e3/caderno/caderno-e3.html` | `f2838bb794be` |

Tabelas e figuras: hashes do build 843385 na entrada de 05/12 (R-028 e R-029) e no mapa de `docs/regras/auditoria-eixos.md`.
Logs e validação: `docs/revisao/pacote-13d40ea/`. Conferência contra o enunciado:
`docs/revisao/CONFERENCIA-ENUNCIADO-20261205.md`. Estado: R-031 feito para `13d40ea`; depois da escrita do autor,
refazer com `sbatch scripts/empacotar_etapa3_final.sbatch` (sem a variável, que recusa marcas) e `empacotar_moodle.sbatch`,
e pedir nova revisão independente. A entrega não está declarada pronta.

## 05/12 — validação do modelo do experimento

Pedido do Henrique: verificar se o modelo está adequado segundo as boas práticas das Aulas 23–25. Base: campanha final,
todos os jobs; validação externa na campanha de 28/10 (406 jobs). Script `entrega-e3/R/validacao_modelo.R` (semente
20261205), chamado por `construir.sbatch`; números em `modelo-validacao-*.csv` e macros `nMV*`.

- Erro mediano fora do ajuste: ímpares→pares 1,55%; pares→ímpares 1,58%; 5 dobras por job 1,56%.
- Validação externa (modelo da campanha final prevendo 28/10): 1,73%; piso (média de cada célula final) 0,82%.
- Por fabricante: NVIDIA 1,4%, AMD 5,8% (Lunaris HIP: ~41 µs por chamada até 16 KiB e 14,7 µs em 64 KiB).
- Cobertura do IP95% por job: 93,9% (85,3% a 100% por configuração).
- Peso 1/variância medida: 1,32%; um α por pedaço (13 classes): 1,33%. Seis classes mantidas por parcimônia.
- Independência: 0 configurações com tendência temporal. β abaixo do enlace em 44/44 (29% a 89%).
- c0 negativo em 5/44 → só c0+α tem leitura física; texto do exemplo Poti2 corrigido. Classe "1 KiB" = até 1 KiB.
- Achados: Draco3 pinned CPU→GPU 64 KiB K=4 4,1× o previsto nas duas campanhas (K=16 2,2×; pageable 256 KiB K=4
  2,0×); Draco3 pageable CPU→GPU 64 KiB (K=1,4,16) 3,0–4,9× a média de 28/10.

Detalhe e checklist: `docs/revisao/VALIDACAO-MODELO-20261205.md`. Interpretação final continua com o autor (R-030).

## 05/12 — modelo corrigido para NVIDIA e AMD

O Henrique não aceitou "aproximação para as AMD" (erro de 5,8% com o modelo de 6 classes). Base: campanha final, jobs
aprovados.

- Resíduos das AMD por célula: no Lunaris, um custo de ~20 µs que só aparece uma vez por cópia e só com pedaços de até
  16 KiB (41,7 µs com uma chamada até 16 KiB, 14,7 µs em 64 KiB); e uma rampa de banda nas cópias grandes (pinned
  CPU→GPU: 19 GB/s entre 4 e 16 MiB, 29 GB/s acima de 64 MiB).
- Regra fixa, aplicada passo a passo: entra o termo com mecanismo físico que reduz o erro mediano fora do ajuste em
  pelo menos 0,1 ponto, no total ou num fabricante. Entraram o custo da cópia pequena (ganho de 3,2 pontos nas AMD) e
  o regime de banda (0,32 ponto no total). Limites pelo menor erro: 16 KiB (candidatos de 1 a 256 KiB) e 16 MiB (de 1
  a 256 MiB).
- Fora, por critério físico: um c0 por classe (c0 de até −1.110 µs) e dividir as classes de 1 MiB ou mais (α_s·K e B/β
  colineares, a banda deixa de ser estimada).
- Resultado: erro de 1,12% (NVIDIA 1,1%, AMD 2,0%), p90 de 6,8%; cada host a 1,2–2,6 vezes o piso (Lunaris 2,2% com
  piso de 1,2%); campanha de 28/10: 1,30%; cobertura do IP95%: 94,7%. Wald: c_p em 34/44 e regime de banda em 44/44.
- Leitura física: c_p ≈ 20 µs no Lunaris, ≈ 0 no Sirius (que tem c0 ≈ 20 µs em qualquer tamanho), de 0 a 3 µs nas
  NVIDIA, e −78 µs no Draco3 pageable CPU→GPU (ali as cópias pequenas são as baratas). β e β_g abaixo do enlace em
  todas as configurações. α sem negativos e quase constante dentro de cada host.

Detalhe: `docs/revisao/VALIDACAO-MODELO-20261205.md` (versão 2). Interpretação final continua com o autor (R-030).

## 05/12 — modelo do experimento, versão 3

Problema da versão 2: os termos e os limites foram escolhidos pelo erro dos jobs pares, os mesmos em que o erro era
reportado, e o peso 1/t² supunha variância relativa constante. Correções, todas no pipeline:

- Peso: a variância entre jobs cresce como t^b, com b mediano de 0,63 (0,21 a 1,02); o peso passa a ser o inverso da
  variância da célula (5 dobras: 1,13%, contra 1,30% com 1/t²).
- Seleção só nos jobs ímpares, por validação cruzada em 5 dobras de jobs. Critério: média dos erros NVIDIA e AMD.
  Limites por grade conjunta de 25 pares. Candidatos com banda acima do enlace descartados. Regra de um erro-padrão
  (Hastie, Tibshirani e Friedman, 2009, sec. 7.10).
  - Campanha final: 6 classes 3,21%; + cópia pequena 2,10%; + cópia pequena + banda contínua 1,81% (EP 0,13),
    escolhido; a forma em degrau (1,67%) é inadmissível, com banda acima do enlace em 2 configurações.
  - Campanha de 28/10, do zero: mesmo modelo e mesmos limites (16 KiB e 16 MiB), com critério de 1,50%.
- Teste nos jobs pares: 1,11% (NVIDIA 1,05%, AMD 1,98%), p90 de 7,4%. Campanha de 28/10: 1,39%. Cobertura do IP95%:
  93,4%. Erro/piso por host: 1,3 a 2,3.
- Leitura física: c0 + c_p de 20,3 a 21,8 µs nas AMD e de −2,8 a 2,5 µs nas NVIDIA; β e β_g entre 28% e 94% do enlace.

Interpretação final continua com o autor (R-030).

## 06/12 — Modelo do experimento, versão 4 (o limite)

Pergunta: o modelo chegou no limite? Protocolo e resultado em `docs/revisao/VALIDACAO-MODELO-20261205.md`.
- A versão 3 testava só dois termos. A família agora tem todos os termos com mecanismo físico (caminhos do runtime, α
  em até 8 classes, nós da banda em qualquer subconjunto de 1, 4, 16 e 64 MiB), e os limites dos caminhos fazem parte
  do candidato: 1.152 candidatos por campanha.
- Achado: entre dois tamanhos medidos a posição de um nó da banda não é identificada (64 ou 128 MiB dão o mesmo
  ajuste); os nós ficam em tamanhos medidos.
- Descartados antes do resultado: busca coordenada dos limites (nó em 128 MiB) e limites escolhidos no modelo mais
  flexível (inadmissível; empurrava L_g para 4 MiB e deixava os melhores modelos físicos inadmissíveis).
- Resultado: o melhor admissível é o mesmo nas duas campanhas (α em 8 classes, 14 parâmetros); o escolhido, com α em
  7 classes (13), fica a até 1 EP dele nas duas. Teste 0,92%, piso 0,55%, erro/piso 1,6 em mediana; o melhor
  inadmissível prevê 1,27% com banda acima do enlace em 5 configurações.
- A seleção usa ajuste por matriz (`lm.wfit`), conferido contra `lm()` (`SELECAO_CONFERE`), e roda em 8 núcleos;
  `construir.sbatch` passou a 6 h e 8 CPUs.

## 06/12 — Revisão adversarial do modelo v4 (R-032, R-033, R-034)

- O "piso" (média da célula) não era limite: a mediana da célula erra menos (0,49% contra 0,55%). Virou "baseline de
  célula", com média, mediana e média aparada.
- 13 protótipos fora da família, no mesmo protocolo (`modelo_alternativas.R`): α contínuo em log2(B/K) erra ~5% (o
  custo por chamada das AMD cai em degrau entre 16 e 64 KiB); a banda saturante sugerida, v(B) = β∞B/(B + B0), é o
  modelo de 3 parâmetros com B0 não identificado, e a forma com aquecimento λ(1 − e^(−B/B0)) fica pior que os trechos;
  a primeira chamada separada por classe ganha pouco (a menos de 1 EP) com 17 parâmetros; o v4 ajustado pela perda do
  critério (erro relativo absoluto) ganha nas duas campanhas, a menos de 1 EP na final: muda o estimador, não a
  equação; registrado como sensibilidade. Nenhum substitui o v4 pela regra fixada antes de rodar.
- Restrições físicas impostas no ajuste (NNLS com colunas livres projetadas fora, R base): o v4 já é admissível, e o
  ajuste com restrições dá o mesmo.
- Robustez: o mesmo modelo com outras 3 sementes de dobra e com 10 dobras; pela média do erro, o de 8 classes.
- Achado: `construir.sbatch` (env -i) não passava `SLURM_CPUS_PER_TASK`; a seleção rodava em um núcleo.

## 07/12 — Protocolo v5 da escolha do modelo (R-032, R-035, R-037)

- O Codex mostrou (R-035) que a regra do v4 usava o EP do critério do melhor, e não o da diferença pareada; pela regra
  pareada, o P3 (primeira chamada e chamadas seguintes por classe) ganhava do v4. Em vez de trocar a regra no meio,
  registrei um protocolo novo antes de calcular (`docs/revisao/PROTOCOLO-V5-20261207.md`, commit 0b3a215).
- Resultado (build 843641): 1.211 candidatos; escolhido o P3 com 8 classes e banda em 5
  trechos (21 parâmetros), o melhor nas duas campanhas (1,26% e 1,10%) e o único equivalente nas
  duas. Pares: 0,72% contra 0,92% do v4; 28/10: 1,0% contra 1,2%. Pela regra
  do v4, seria o de 7 classes (0,72% nos pares).
- Fronteira: o escolhido está na borda da grade; 9 classes ou um nó em 256 KiB erram centésimos de ponto a menos, por
  mais de 1 EP pareado. Registrado; a grade não foi estendida depois de ver o resultado.
- Bug meu, achado no teste local antes de qualquer número ir ao texto: `preve()` montava o erro dentro de `tibble()`
  depois de criar a coluna `prev`, e `prev[te]` indexava a coluna (já filtrada) com o vetor lógico do grupo inteiro.
  Corrigido; trava nova: o v4 por `preve()` reproduz o erro nos pares do `modelo_final.R` (0,916%).
- R-037 resolvido por desenho: `modelo_alternativas.R` e as tabelas dele saíram do build.

## 07/12 (noite) — Revisão do v5: R-039 a R-042 (build 843657)

- R-041: verificação formal do NNLS no build. 651.420 ajustes restritos da seleção: todos convergiram (0 em maxit,
  0 coeficientes indefinidos), no máximo 24 iterações, resíduo KKT máximo 1,6e-15 (tolerância 1e-6). Contra L-BFGS-B
  em 20 pares sorteados: soma de quadrados igual até 8,3e-15 relativo. O resultado da seleção não muda.
- R-040: o revisor leu "6 de 6" no log; o certo é 5 de 5 variantes, além da regra registrada (1ª linha do CSV). Log
  corrigido.
- R-039: texto passa a tratar o v5 como confirmação condicionada: os pares não entraram na seleção numérica, mas a
  família P3 entrou por análise exploratória que já tinha visto os pares de um P3 (R-032).
- R-042: "melhor candidato dentro da grade e do protocolo registrados"; a borda da grade indica possível subajuste.
- Modelo, números e figuras do v5 iguais aos do build 843641 (a não ser a altura da M9).

## 09/12/2026: regras finais da entrega e reescrita do relatório

**Regras do autor (09/12):** o relatório não tem limite de páginas (a meta de 15 páginas de 21/11 caiu); precisa ser
conciso, coeso, legível por uma pessoa e mostrar o trabalho do semestre. Seguir o enunciado da E3 (análise completa,
discussão, conclusões e aprendizados), os pesos dos critérios e os requisitos transversais (template ACM, guia de
escrita de Strunk e White, Hirsch e Zobel; reprodutibilidade por cadernos; IA declarada com os 6 itens; .tgz com a
declaração de autoria). O Moodle aceita até 16 MB e não aceita link como evidência.

**Feito:** relatório reescrito pelo guia (ver CHECKLIST, seção de 09/12); seção Aprendizados; figuras e tabelas de
volta ao corpo; modelo final coerente em todo o texto; pacote do Moodle refeito sem links, com histórico do Git
filtrado (`scripts/historico_filtrado.py`), manifesto dos dados brutos e caderno HTML reduzido.

## 09/12/2026: o que faltou do Guix na E2 e a solução

O professor (e-mail de 24/11) cobrou que o pack Guix e o script Slurm citados nos slides ("Guix (pack fixado, job
832008)") não estavam no pacote. O binário do pack tem 502 MB e não cabe; o que faltava era a **receita versionada**:
o script que construiu o pack (`scripts/retomar_guix_isolado.sh` e o bootstrap `inside.sh`) estava só no repositório
de preparação (`~/cmp223-preflight-819298`), fora do repositório da entrega. Agora `reproducibility/guix-pack-832008/`
traz: canal fixado no commit 230aa37, manifesto, caminho do pack no store, SHA-256, `sessionInfo()` do R dentro do
ambiente (R 4.5.2), os dois scripts que construíram o pack (cópias fiéis, com a origem no cabeçalho),
`reconstruir-pack.sbatch` (refaz com `guix time-machine` e compara caminho e SHA-256) e um README. O empacotamento
reprova o pacote se faltar algum deles.

## 10/12/2026: auditoria pela tabela de critérios e correções de figura e texto

Auditoria de cada critério da E3 (DESC a OPIN) no relatório, no complementar, no caderno, nos slides e no PCAD.
Correções: figuras do relatório salvas em 7 in (a letra caía a ~3 pt com as de 10 in reduzidas pela altura), M9 com os
rótulos numa coluna, Figura 1 da campanha final (F1d, `entrega-e3/R/dimensionamento.R`), tamanhos grandes das
Figuras 6 e 9 em ms, frase da direção com sinal correto, recomendação (2) com o custo medido por chamada, título do
caderno igual ao do trabalho. Nenhum número muda: as tabelas são as mesmas; o build refaz as figuras.
Conferência independente fora do PCAD (R 4.3.3, local): `verificar_campanha.py` deu 57 de 485 reprovados (49 R1,
10 R2); `contrastes.R` deu 1.311/5/4 (K) e 397/431/52 (direção); `histogramas.R` deu 157 e 1.714 (média × mediana).
Decisão do autor (10/12, noite): relatório e complementar com a opção `nonacm` da própria classe acmart (mesmo
template 2.14, formato acmsmall). Os campos de periódico do sample (J. ACM, Vol. 37, No. 4, Article 111, DOI
XXXXXXX) eram fictícios e só servem a artigo publicado pela ACM; o relatório é trabalho de disciplina, sem DOI.

11/12/2026: teste em copia limpa no commit 1d78797 (job 844472, 16 CPUs, 2h35): COPIA_LIMPA_REPRODUZ_OK, 0 tabelas diferentes. O job 844445 (10/12, 1 CPU) foi cancelado pelo limite de 6 h na selecao do modelo v5; o script passou a pedir 16 CPUs e 24 GB, como o construir.sbatch.

## 12/12/2026: revisão do autor no PDF e correções

O autor leu o PDF e pediu: reescrever o resumo (a introdução ficou), conclusões e aprendizados mais diretos e sem
frases de efeito; incluir o que foi fixado, observado e não controlado no ambiente (estava na E2 e faltava no PDF);
cores das figuras pensadas para o leitor, e não para a identidade dos slides; frases mais curtas, sem linhas que
terminam em um quarto ou meia linha (Strunk e White, citado em aula); e-mail da UFRGS; sem Nix/Jupyter/Docker; nada
de "desktop". Decisões: cabeçalho alternado das páginas mantido (padrão do acmart frente e verso); log do tempo
mantido na alocação de variação (remédio da Aula 25 para a variância que cresce com o tempo), com a justificativa na
legenda; migração para o Overleaf não feita, porque os números e as figuras saem do pipeline no Git. Medição das
linhas curtas por script sobre o PDF (`pdftotext -bbox-layout`): de 79 para 7 fins de parágrafo abaixo de meia linha.
Paleta conferida com o validador (separação CVD >= 13 ΔE; azul escuro × laranja claro distinguíveis em cinza).
