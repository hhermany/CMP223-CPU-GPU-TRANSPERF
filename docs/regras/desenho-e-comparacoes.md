# Desenho do experimento e como as comparações são feitas

Regra 10 da pasta. Explica o fatorial, o que é um teste, um job e uma comparação, e por que não são 160 × 11
gráficos. Números da campanha final, a campanha 3 de 22/11 (`entrega-e3/tabelas/ranking-host-condicao.csv`,
`entrega-e3/tabelas/numeros.csv`).

## Os fatores (Aula 9, Jain: fatores, níveis, réplicas)

| Fator | Níveis | Quem escolhe o nível |
|---|---|---|
| Tamanho do buffer B | 10: 1, 4, 16, 64, 256 KiB, 1, 4, 16, 64, 256 MiB | o projeto (controlado) |
| Memória do host M | 2: pageable, pinned | o projeto (controlado) |
| Direção D | 2: CPU→GPU (H2D), GPU→CPU (D2H) | o projeto (controlado) |
| Granularidade K | 4: 1, 4, 16, 64 chamadas que somam B | o projeto (controlado) |
| **Host** | 11: beagle, draco3, blaise, cidia, hype5, saude, grace2, lunaris, poti2, sirius, tupi4 | **não dá para sortear**: é a plataforma; GPU, geração e largura do PCIe vêm junto com o host (fator observado) |

**Host é o 5º fator, de outro tipo** (Jain, aula 9, usa "CPU type" como exemplo de fator):

- B, M, D e K são **fatores manipulados**: o projeto escolhe o nível e sorteia a ordem. Por isso o efeito deles,
  dentro de um host, é causal.
- Host é um **fator de plataforma, observado**: não se sorteia, e GPU, geração, lanes, CPU, driver e sistema
  mudam todos juntos. Por isso a comparação entre hosts **descreve sistemas completos** e não diz qual peça causa a
  diferença.
- O relatório já diz isso na seção 4 ("a configuração não é manipulada nem sorteada: as comparações entre
  configurações são observacionais"). O ajuste pendente é declarar, na tabela do projeto, os 5 fatores: 4
  manipulados + host observado.

- **Condição (tratamento)** = uma combinação de B × M × D × K. Fatorial completo: 10 × 2 × 2 × 4 = **160 condições**.
  As mesmas 160 em todo host.
- **Célula** = host × condição: 11 × 160 = **1.760 células**.
- **Réplica** = o job. Cada célula tem J jobs independentes, em horários diferentes (J planejado de 12 a 115 por host;
  na campanha final, de 9 a 115 jobs aprovados por host: `nJMin`, `nJMax` em `numeros.csv`).
- **Medida** = uma cópia cronometrada. Dentro de um job, cada uma das 160 condições roda N = 30 vezes, em ordem
  sorteada de novo a cada repetição. São 160 × 30 = 4.800 medidas por job. A campanha final teve 485 jobs e
  2.328.000 medidas (`nVerJobs`, `nVerMedicoes`); a de 28/10, 442 jobs e 2.121.600 medidas.
- **Unidade estatística** = a média do job (as 30 medidas de uma condição num job viram 1 número). O IC95% de cada
  célula vem das J médias de job.

```
host (11) ── job 1..J (réplicas no tempo) ── repetição 1..30 ── 160 condições em ordem sorteada
                                                                    B(10) × M(2) × D(2) × K(4)
```

## Os testes não são "um a um"

Um job mede as 160 condições **juntas**, intercaladas e em ordem aleatória, no mesmo nó. Não existe "o teste
pageable da poti2" separado do "teste pinned da poti2". Isso é proposital:

- a deriva da máquina no tempo atinge todas as condições por igual, em vez de cair só numa (Aula 9: aleatorizar);
- duas condições do mesmo job podem ser comparadas pela diferença dentro do job (blocking, anotação de 18/11).

## As comparações: só entre coisas comparáveis

Comparar é sempre **mudar um fator e manter os outros fixos**. Por isso não se compara "poti2 pageable" com "tupi4
pinned": mudaram dois fatores, e não se sabe qual causou a diferença.

**1. Entre hosts: qual é mais rápido** (a pergunta do feedback da E2)

- Em **cada condição**, os 11 hosts são comparados entre si: um ranking com IC95%, e a diferença de cada host para o
  seguinte pelo teste de Welch (`entrega-e3/R/sumarios.R`).
- São **160 rankings** de 11 hosts, um por condição. Não são 160 × 11 gráficos nem 160 × 160 comparações.
- Por que por condição, e não "o host mais rápido no geral": host interage fortemente com B. O líder muda com o
  tamanho, e as AMD são as mais lentas em 1 KiB e as mais rápidas em 256 MiB. Com interação forte, uma média geral
  do host esconde o resultado. Por isso o efeito do host é lido **em cada nível dos outros fatores** (Aula 9:
  "effect of one factor depends on level of the other factor (Interaction!)").
- Exemplo com dois hosts: poti2 contra tupi4 é feito em cada uma das 160 condições, sempre na **mesma** condição dos
  dois lados (pinned, H2D, 4 KiB, K = 1 contra pinned, H2D, 4 KiB, K = 1, e assim por diante). São 160 diferenças.

**2. Dentro do host: o efeito de cada fator** (a pergunta da proposta)

- Memória: t(pageable) − t(pinned) no mesmo host, mesmo job, mesmo B, D e K → G1 (positivo = pinned mais rápida; R-007).
- Direção: D2H − H2D → G2.
- Granularidade: t(K) − t(K = 1), para K = 4, 16 e 64 → G3.
- Diferença com IC, nunca razão (`entrega-e3/R/contrastes.R`).

## Como isso vira poucos gráficos

Não se desenha célula por célula. Cada figura responde a uma pergunta e fixa o resto. O fatorial completo fica no
anexo.

| Pergunta | O que fica fixo | Figura |
|---|---|---|
| Quanto tempo cada host leva e quem ganha? | pinned, H2D, K = 1; 3 tamanhos representativos | **F10** (slides) |
| Muda com a memória e a direção? | K = 1; um tamanho grande e um pequeno | F8 |
| Em que tamanho o líder muda? | K = 1; os 10 tamanhos | F9 |
| Quanto a memória, a direção e K mudam o tempo em cada host? | o host; diferença B − A | G1, G2, G3 |
| Tudo, célula por célula | nada | A1 (160 rankings), A10 (tempos), no anexo |

Escolher uma condição de referência (pinned, H2D, K = 1) e depois mostrar o que muda com cada fator é o caminho do
desenho fatorial: efeito principal de cada fator e interação. Aula 9: "effect of one factor depends on level of the
other factor (Interaction!)". A interação mais forte do estudo é **host × tamanho**: o líder muda com B (F9, F10).
