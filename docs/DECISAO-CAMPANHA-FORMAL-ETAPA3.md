# Decisão da campanha formal da Etapa 3 — 28/10/2026

Decisão do autor, Henrique Hermany, em 28/10/2026, a partir do piloto P20 concluído (220 jobs, 11 hosts, nenhuma falha) e da confirmação no Lunaris (28 jobs novos, 159/160 condições na meta). Plano executável: `workflow/campanha-formal-etapa3-20261028.json`; liberação: `workflow/liberacao-campanha-formal-etapa3-20261028.json`. Esta decisão foi registrada antes da primeira coleta formal.

## 1. Número de jobs: J conservador por host

Para cada host, J é o menor número de jobs com t(0,975; J−1) · CV / √J ≤ 0,05 na pior das 160 condições, usando o desvio entre jobs no limite superior de 95% (qui-quadrado) estimado no piloto, e não a estimativa pontual. A confirmação no Lunaris mostrou que o J conservador fica perto do limite numa condição pequena (5,01%); a estimativa pontual seria insuficiente. N = 30 repetições, como na Etapa 1: com o custo medido (≈ 36 s fixos por job e de 7 a 60 s por repetição conforme o host), aumentar N não reduz o custo total (errata de 27/10/2026 em `docs/CADERNO-ETAPA3-PILOTO-P20.md`).

| Host | J (média) | J (mediana) | **J formal** | Teto Slurm por job |
|---|---:|---:|---:|---:|
| sirius | 12 | 12 | **12** | 10 min |
| blaise | 13 | 7 | **13** | 20 min |
| beagle | 19 | 14 | **19** | 45 min |
| saude | 16 | 22 | **22** | 25 min |
| hype5 | 23 | 4 | **23** | 25 min |
| poti2 | 18 | 25 | **25** | 10 min |
| lunaris | 28 | 25 | **28** | 10 min |
| cidia | 41 | 8 | **41** | 25 min |
| tupi4 | 2039 (inviável) | 51 | **51** | 10 min |
| draco3 | 93 | 9 | **93** | 35 min |
| grace2 | 115 | 4 | **115** | 15 min |
| **Total** | | | **442 jobs** | |

Estimativa de tempo de GPU: cerca de 91 h somadas, em paralelo entre hosts; o caminho mais longo é a Draco3 (≈ 35 h). Os jobs ocupam o nó em exclusivo, um por vez por host, na QoS short.

## 2. Estimandos: média principal, média das medianas por job secundária

**Principal — média.** Por condição e host, a média entre jobs (pesos iguais) das médias das 30 repetições de cada job, com IC t entre as J médias de job. É o estimando da proposta da Etapa 1 e o que Jain usa para tempos: a média se relaciona com o tempo total gasto em transferências, que é aditivo.

**Secundário — mediana dentro do job.** Por condição e host, a média entre jobs das medianas das 30 repetições de cada job, com o mesmo IC t entre as J medianas de job. A mediana dentro do job é robusta aos picos raros e descreve a transferência típica.

**Por que dois estimandos, segundo o material da disciplina:**

- Aula 04 (seleção de métricas), slides 13–14: "Mean values often sufficient, but variability matters… Study both mean and variability when needed." No piloto, a média de um job pode ser dominada por uma única repetição: no Tupi4, uma em 30 repetições chegou a 40–150 vezes a mediana.
- ERAD-RS 2020, *Controle* (Pinto, Nesi e Schnorr), p. 4: a prática é calcular a média e a variabilidade da média pelo IC, e "quanto maior a dispersão, menos confiável é a média"; p. 13: mínimo, máximo, média, mediana e quartis entre as estatísticas da análise.
- Aula 19 (apresentação de dados), slide 23: "Reporting only the mean hides uncertainty; always show confidence intervals." Os dois estimandos são apresentados com IC.
- SMPE (pesquisa reprodutível), p. 9: a desconfiança do revisor sobre pontos removidos. Os picos não são removidos: a robustez vem de um estimando adicional, definido antes da coleta, e não da exclusão de dados.
- Aula 09 (desenho experimental): a unidade de replicação continua sendo o job. A mediana é calculada dentro do job e a inferência é entre jobs; usar as J × 30 observações como réplicas independentes seria pseudorreplicação.

**Evidência do piloto (análise `analysis/piloto_p20_mediana.py`, job Slurm 833775):** com J = 20, a mediana atinge a meta em 160/160 condições em 10 hosts e em 159/160 no Tupi4. A média atinge 160/160 em 7 hosts. A mediana resolve as condições críticas de Cidia, Draco3, Grace2 e Tupi4, que são as dos picos raros, mas exige mais jobs que a média em Saude (22 contra 16) e Poti2 (25 contra 18): os dois estimandos não são intercambiáveis, e o J formal cobre ambos.

**O que não se fará:** trocar o estimando principal depois de ver os dados formais; escolher, por condição, o estimando que der o IC mais estreito; remover jobs ou observações.

**No Tupi4,** a meta da média é declarada inviável antes da coleta (J > 2000 projetado). A média é relatada com a precisão atingida, e a meta é avaliada no estimando secundário.

## 3. Regras de execução

Sementes 2910000 + índice + 100 × grupo, distintas do piloto e das confirmações. Sem parada antecipada e sem jobs extras para atingir a meta. Falha ou tempo esgotado interrompe o host até revisão; reexecução de um índice só após revisão registrada no caderno. Cada job identificado, empacotado (`.tar.gz` + `.sha256`) e registrado em `registro-formal.jsonl`, inclusive falhas e tempo esgotado. O piloto e as confirmações não entram nas estimativas formais.
