# Achados da E3: registro do que é importante e onde é apresentado

Toda descoberta que muda o que a entrega diz entra aqui no mesmo dia (A1 em diante, desde 26/11; os anteriores estão na seção "Achados anteriores", B1 a B18): o achado, a evidência (arquivo gerado pelo
pipeline), o estado (confirmado, em teste, hipótese) e onde é apresentado (relatório, slides, caderno). Os números ficam
nos arquivos citados e em `entrega-e3/tabelas/numeros.csv`; aqui fica a leitura. Os achados marcados **★** vão para a
apresentação. Base: campanha 3 (22 a 24/11/2026), jobs aprovados, salvo indicação.

| # | Achado | Evidência | Estado | Onde aparece |
|---|---|---|---|---|
| A1 ★ | O host mais rápido depende do tamanho: Poti2 de 1 a 64 KiB, Tupi4 em 256 KiB, Grace2 de 1 a 16 MiB, Sirius de 64 a 256 MiB; os hosts Gen2 e Gen3 nunca lideram | `lideres.csv`, `ranking-host-condicao.csv` (`nFaixasLider`) | confirmado (campanha 3) | relatório 5.1, resumo; slide do take away; caderno 4 |
| A2 ★ | O custo de cada chamada depende do tamanho do pedaço B/K: nas NVIDIA, sobe dos pedaços pequenos para os grandes; nas AMD, cai a partir de 64 KiB. É o fator que o modelo t = c0 + αK + B/β não tem e explica a forma dos resíduos | G4 (`custo-por-pedaco*.csv`), M1 | **investigado em 26/11** (`docs/INVESTIGACAO-RESIDUOS-20261126.md`): forma reprodutível entre campanhas (r = 0,996), sem tendência pela ordem; é do modelo, não do experimento. Modelo corrigido com α(c): AIC menor em 22 de 22, erro menor em 21 de 22. Mecanismo NVIDIA compatível com a troca inline DMA → motor de cópia em 24 KiB (arXiv 2604.26889); AMD não testada | relatório 5.5; material complementar (G4); caderno 7b; slide do modelo |
| A3 | Os resíduos não têm tendência pela ordem de execução em nenhum dos 11 hosts: independência entre jobs se sustenta; a forma dos resíduos não vem de falta de controle ao longo da campanha | M3; `modelo-diagnostico.csv` (`nModCorOrdemMaxAbs`) | confirmado | relatório 5.7; complementar |
| A4 | O modelo prevê os jobs retidos com erro mediano de até 9,9% nas NVIDIA (pior em Poti2 e Tupi4, H2D) e de 11% a 21% nas AMD | `modelo-coeficientes.csv` | confirmado | relatório 5.7, tabela do modelo |
| A5 | O host muda custo fixo e banda: a interação (K + B) × host é necessária nas 4 combinações de memória e direção (teste F, AIC) | `modelo-interacao-host.csv` | confirmado | relatório 5.7 |
| A6 ★ | Poti2 e Tupi4 entregam 18,7 GB/s (pinned H2D, 256 MiB) em todos os jobs da campanha 3, contra cerca de 24 GB/s em 28/10. Driver, CUDA, kernel, compilador e enlace registrados iguais; trecho cronometrado do código igual. A replicação de 03/11 (B15) ainda via a Poti2 perto da campanha de 28/10: a mudança aconteceu entre 03/11 e 22/11 | `ficha-hosts.csv` das duas campanhas; `analysis/comparar_ambiente_campanhas.py` | **em teste**: A/B no mesmo job (`scripts/ab_versoes_benchmark.sbatch`, jobs 841310 tupi4 e 841311 poti2) | depois do teste: relatório 6 (limitações) e slide de dificuldades |
| A7 ★ | Medido contra o teto do enlace: nos Gen4 ×16, de 18,7 GB/s (Poti2, Tupi4) a 28,0 (Sirius), contra 31,5 teóricos; nos Gen3 ×16, de 7,3 (Cidia, sem causa identificada) a 12,0 (Saude), contra 15,8 | F5 com o teto PCIe; `ficha-hosts.csv` | confirmado | relatório 5.3; slide do benchmark |
| A8 | A memória pageable precisa de dois regimes de tamanho em 22 de 22 combinações de host e direção | `modelo-regimes-pageable.csv` | confirmado | relatório 5.7 |
| A9 | A verificação reprovou 57 de 485 jobs (11,8%), quase só por tendência (R1), concentrada na Saude (16 de 28) e na Blaise; a exclusão não desloca a estimativa | `verificacao-jobs.csv`, `diagnostico_reprovacoes.py` | confirmado | relatório 4.6; slide de dificuldades |
| A10 | Afinidade NUMA: no Grace2, a cópia pageable D2H de 256 MiB leva cerca de 13 ms a mais com a CPU do outro soquete | `numa-diferencas.csv` | confirmado (campanha de afinidade, 01/11) | relatório 3.2 e 5.6 |

## Achados anteriores (26/10 a 23/11), recuperados do caderno de bordo em 26/11

Os achados abaixo foram feitos antes deste registro. Estavam espalhados pelo caderno
(`docs/CADERNO-ETAPA3-PILOTO-P20.md`, entradas datadas), pelos diagnósticos em `dados/diagnosticos/` e pelos
relatórios de cada campanha. Cada um ganha a data da entrada do caderno, o estado e onde aparece hoje. "Só no
complementar" quer dizer que o achado está no material complementar, mas não no corpo nem nos slides: é a lista para
o autor decidir o que sobe.

| # | Data | Achado | Evidência | Estado | Onde aparece hoje |
|---|---|---|---|---|---|
| B1 ★ | 27–28/10 | O número de jobs para a meta de ±5% varia muito por host (J conservador de 12 a 115). No Tupi4, a média exigiria 2.039 jobs por causa de picos raros dentro do job; a mediana por job resolve | piloto P20, `manuscript/etapa3-piloto-p20/analise-final-20261028/` | confirmado | relatório 4.4 e 6.1 (dificuldades) |
| B2 | 27/10 | **Errata registrada:** o custo por repetição foi subestimado (1,1 s contra cerca de 29 s); por isso, N = 30 com J por host, e não N = 100 | caderno 27/10 22h; job 833676 | corrigido antes da coleta | caderno; candidato a slide de dificuldades |
| B3 | 28/10 | A confirmação em dados novos no Lunaris atingiu a meta em 159 de 160 condições, com a previsão registrada antes | `conf-lunaris-n30-j28-20261028/` | confirmado | relatório 4.4 (complementar) |
| B4 ★ | 28–29/10 | Uma alocação inteira do Lunaris (job 833832) foi mais lenta só em pageable D2H. O efeito depende do tamanho de cada cópia B/K, e não de B: é o mesmo tema do A2. É raro: 0 de 40 no diagnóstico (IC95% de Wilson de 0 a 8,8%) | caderno 29/10, 01/11 e 02/11; `diagnostico-lunaris/` | confirmado; causa não identificada | 6a (dificuldades), complementar |
| B5 | 29/10 | O estado do host antes e depois do job (1.382 campos) não distingue o 833832: sem monitoramento durante as cópias, um evento transitório não seria visível | caderno 29/10 | confirmado | complementar; limitação |
| B6 ★ | 29/10 | A banda de saturação acompanha a classe do enlace; Beagle e Saude, com a mesma GTX 1080 Ti, entregam 3,2 e 12,0 GB/s | `efeitos-20261030/`; F6 | confirmado; refeito na campanha 3 | relatório 5.3 (F5, F6), resumo |
| B7 ★ | 29/10 | Pinned contra pageable muda de sinal com o tamanho: nas NVIDIA, em H2D até 16 KiB, a pageable é mais rápida (refuta H2 na forma geral) | `efeitos-20261030/`; G1 | confirmado; refeito na campanha 3 | relatório 5.4 |
| B8 | 01–03/11 | Validação cruzada com um medidor por eventos da GPU: concorda nos tamanhos grandes; nos pequenos, os eventos não veem a chamada e a sincronização do host. O Sirius é a exceção nos grandes | `dados/campanhas/xval-20261101` | confirmado (descritivo) | complementar; 06 (validade) |
| B9 | 02/11 | A aleatorização planejada foi de fato executada (13.260 repetições, todas permutações válidas); a posição na ordem muda o tempo em menos de 1% | `analysis/repeticoes_formal.py` | confirmado (campanha de 28/10) | relatório 4.2 |
| B10 ★ | 02/11 | Afinidade NUMA: o processo na CPU 0 deixou 4 hosts com a GPU no outro soquete. Efeito medido: 8% na Cidia, sem efeito no Draco3; no Grace2, pageable D2H de 256 MiB leva 24,5 contra 11,2 ms. A assimetria de direção do Grace2 vem daí | `numa-20261102`; `numa-diferencas.csv` | confirmado | relatório 3.2 e 5.6 (A10) |
| B11 ★ | 02–03/11 | O Cidia entrega cerca de 46% do nominal em Gen3 ×16. Descartados: placa, slot, queda do enlace, erros, afinidade (explica 8%) e IOMMU como causa geral. Um kernel lendo a memória do host chega a 11,7 GB/s pelo mesmo enlace: o limite está no motor de cópia. MaxReadReq e MaxPayload só com os administradores | `dados/diagnosticos/cidia-banda-20261102/` | causa em aberto, investigação esgotada sem acesso administrativo | resumo, 06, 07, complementar |
| B12 | 02/11 | A banda pageable de 256 MiB fica perto de min(β, velocidade de cópia de uma CPU) em 8 de 8 hosts em H2D: a cópia pageable passa pela CPU (memcpy). Explica por que a pageable não chega ao enlace | `diagnosticos/memcpy-host-20261102/` | confirmado (teste registrado antes) | só no complementar → **candidato ao corpo** (explica B7 nos grandes) |
| B13 ★ | 03/11 | O Beagle tem a GPU medida num slot ×8. A outra GPU do nó, igual, num slot ×16, entrega 6,22 contra 3,17 GB/s, com a mesma eficiência. A diferença Beagle × Saude é do slot, não da GPU | auditoria do enlace, 03/11 | confirmado | 07 (conclusões) |
| B14 | 03/11 | As quatro P100 do Blaise entregam o mesmo (cerca de 64% do nominal): limite do nó (duas GPUs por switch), não do slot | auditoria do enlace | confirmado | complementar |
| B15 | 03/11 | A replicação temporal (dias depois) mostrou mudança pequena e do mesmo sinal (0,4% em mediana); o modelo, sem reajuste, previu a replicação com erro parecido | `repl-20261101`; `validar_modelo_replicacao.py` | confirmado | 06 (validade externa), complementar |
| B16 | 21–22/11 | Aquecimento: a regra do piloto deu "indefinido"; pelo critério de Jain (remoção do transiente), R = 0 passadas. A 1ª repetição formal tem mais medidas extremas, mas tirar essa repetição não muda o ranking | `piloto-aquecimento-20261122`; F4 | confirmado | 04a (verificação) |
| B17 | 22/11 | Nas campanhas de 28/10 e formal 2, o passo entre grupos de semente (100) podia repetir a semente entre hosts (Grace2, J = 115). Só fixa a ordem sorteada, em máquinas diferentes; declarado como limitação | caderno 22/11 19:00 | declarado | caderno → **falta no relatório (limitações)** |
| B18 ★ | 22–23/11 | Saude e Blaise reprovam por tendência de queda do tempo ao longo do job, sobretudo nas cópias pequenas; a deriva é pequena (2–3%) e a exclusão não desloca a estimativa. As regras pré-registradas não foram mudadas | `diagnostico_reprovacoes.py` | confirmado | 04a; slide de dificuldades |

**Ligação entre achados:** B4 (o 833832 depende de B/K) e A2 (o custo por chamada depende de B/K nos 11 hosts) são o
mesmo fenômeno visto de dois lados. O tamanho de cada chamada é um fator que nem o desenho original nem o modelo
trataram como fator. Isso merece ser apresentado junto.

## O que não se aplica ao trabalho, e por quê

- Aulas 26 a 28 (simulação, SimGrid): o trabalho é de medição; o professor disse na E1 que simular o PCIe seria
  "mega grosseiro".
- Projeto 2^k fracionário (Aula 25): o projeto já é fatorial completo (160 condições), então não há confundimento a
  resolver. A Aula 25 entra pela alocação de variação e pelas interações.
- Transformar y em log para o ajuste (Aula 24): o remédio escolhido foi o peso 1/t², que mantém α e β em unidades
  físicas (µs, GB/s). O log entra só na alocação de variação, onde o que importa são os efeitos relativos.

**Atualização de A2 (26/11, 12:20):** o teste do limiar, com regra registrada antes da coleta, confirmou no Grace2 o maior salto do custo entre pedaços vizinhos de 20 para 24 KiB (0,51 µs, IC95% acima de zero; P1, job 841411). Os outros hosts NVIDIA e o teste AMD (P2, SDMA) seguem em coleta.

**Atualização de A6 (26/11, 14:10):** A/B no Poti2 (job 841311): as duas versões do benchmark medem 18,9 GB/s (pinned H2D, 256 MiB). Pela regra registrada, a causa é o nó, não o código; a campanha 3 vale para o estado atual. Relatório 06 atualizado.

**Atualização de A2 e A6 (28/11, 05:30):** P1 em 2 de 4 hosts NVIDIA (Grace2, Saude), abaixo do critério registrado de 3 de 4: a causa NVIDIA fica compatível, não confirmada. P2 não se confirma no Lunaris (o degrau diminui sem sumir); Sirius em coleta. A/B do Tupi4 confirma o do Poti2 (nó, não código).

**Atualização de A2 (28/11, 22:20):** P2 também não se confirma no Sirius: com o SDMA desligado o degrau inverte de sinal (-10,4 para +4,6 µs, H2D), sem incluir zero. Teste do limiar encerrado: causas NVIDIA e AMD compatíveis/parciais, não confirmadas.

### A13 (28/11): dois picos têm três origens identificáveis e um resto sem associação
Campanha 3, `entrega-e3/R/picos.R`, build 841831: 250 de 1760 combinações host × condição têm dois picos (161 pageable): condição anterior 96, entre jobs 30, deriva 10, sem associação detectada 114 (59 no Hype5). Não muda nenhuma conclusão sobre médias (ordem sorteada); muda a leitura de tempo típico. Exploratório. Seção 05a e material complementar.

### A11 (26/11): auditoria do material complementar
O c1 tinha 205 números digitados e não passava pela auditoria; parte vinha da campanha de 28/10 e contradizia o corpo (tabelas de precisão, ficha, resposta e complementares, figura de alocação; tabela de resposta em razões). Corrigido: números da campanha final por macro (`numeros.R`), campanha de 28/10 e complementares recalculadas por diferença (`entrega-e3/R/complementares.R`), números de diagnóstico com fonte em `docs/regras/numeros-permitidos.csv`, auditoria cobrindo o c1, figura M7 da campanha final. Commits 15e6836 e bae44ff; build 841378.

### A12 (26/11): erro de processo, builds na campanha errada
Os builds 841348, 841350 e 841377 rodaram por engano a campanha de 28/10 (padrão antigo do `construir.sbatch`), e as saídas de dois deles foram commitadas como campanha 3. Corrigido com a campanha da entrega num lugar só (`entrega-e3/CAMPANHA-FINAL.txt`) e uma trava que para o build; build 841378 refeito na campanha 3. Commits 3ab4b17 e bae44ff.

### A14 (30/11): o modelo do experimento
t = c0 + α(B/K)·K + B/β, por host × memória × direção, ajustado por mínimos quadrados ponderados: modelo físico com custo por chamada dependente do pedaço B/K (6 classes): erro mediano 1,6% nos jobs fora do ajuste, 352 parâmetros; 3 parâmetros: 8,0%; só estatístico (ANOVA podada em 1%, 140 parâmetros): 19,1%; alocação de log t: B 76,0%, K 10,8%, B×K 5,6%, host 3,8%. Escolha por parcimônia e validação fora do ajuste (`modelo-final-comparacao.csv`). O modelo vale na faixa medida; a causa física da mudança do custo com o pedaço não foi confirmada (A2). Seção 5.7, slide 5, caderno 7b. Pronto para revisão (build 842183).
