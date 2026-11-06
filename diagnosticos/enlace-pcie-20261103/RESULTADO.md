# Auditoria do enlace PCIe: resultado (03/11/2026)

Plano: `PLANO.md` (commit 7380f2a, antes da coleta; desvio declarado no ae6f5b9). Dados:
`dados/diagnosticos/enlace-pcie-20261103/`. Análise: `analysis/enlace_pcie.py` → `manuscript/etapa3-formal/enlace/` e
`report/tabelas/enlace.tex`. Concluídos: Beagle (2 GPUs), Cidia (2), Draco3, Lunaris (2), Poti2, Sirius, Tupi4. Blaise (4 GPUs) concluído às 15h43. Hype5 (2) às 17h22 e
Grace2 às 19h27. Saude: nó indisponível, não auditado.

| Previsão | Resultado | Situação |
|---|---|---|
| L1: banda fixada 75–90% do nominal do elo mais lento, onde o enlace é o limite | 76% a 89% em Beagle, Draco3, Lunaris, Sirius, Tupi4, Poti2; Cidia 50% | **confirmada**, salvo o Cidia |
| L2: Beagle, porta raiz ×8 = slot de 8 lanes; a outra GPU, se ×16, ≥ 5,5 GB/s | porta raiz da 05:00.0: máx Gen3 ×8; a 42:00.0 negocia ×16 e entrega 6,22 GB/s (1,96×) | **confirmada** |
| L3: Hype5, as duas GPUs da K80 atrás de um switch, mesma banda | switch da placa (81:00.0) com um elo Gen3 ×16 até a porta raiz; 9,46 GB/s nas duas (60%) | **confirmada** |
| L4: GPUs iguais no mesmo host e mesmo caminho dão banda igual (< 5%) | Cidia 7,88/7,87; Lunaris 27,81/27,82; Blaise 10,04 a 10,07 (4 GPUs) | **confirmada** |

**Achados.** (1) Beagle: a GPU da formal está num slot de 8 lanes ligadas (configuração física da placa); a outra GPU
do nó, igual, num de 16, dá o dobro. (2) Beagle e Draco3: as GPUs anunciam no máximo Gen2, embora as portas raiz aceitem
Gen3; o motivo provável é uma limitação do driver ou do firmware nessas plataformas Xeon mais antigas (não verificado).
(3) Gen4: caminho Gen4 ×16 até a CPU em todos; banda de 76% a 89% do nominal. (4) Cidia: caminho Gen3 ×16 completo nas
duas GPUs e 50% do nominal mesmo com a CPU local; único caso não explicado pelo enlace.

**Ocorrência:** desvio na seleção das GPUs AMD (ROCm), declarado no plano e corrigido; o Lunaris foi medido de novo.

**Blaise (03/11, 15h43):** quatro P100, duas atrás de cada switch PCIe (um por soquete), caminho Gen3 ×16 completo;
10,04 a 10,07 GB/s (64% do nominal) nas quatro. O limite é comum ao nó (plataforma ou modelo da GPU), não de um slot.
Gen3: cada host tem um modelo de GPU (Saude 1080 Ti 76%, Blaise P100 64%, Hype5 K80 58%, Cidia 2080 Ti 46%), e
plataforma e GPU não se separam; Saude e Blaise têm a mesma geração de Xeon (Broadwell) e switch PCIe.

**Hype5 (03/11, 17h22):** as duas GPUs da K80 atrás do switch da placa, um único elo Gen3 ×16 até a CPU; 9,46 GB/s nas
duas (60% do nominal com a CPU local; 58% na formal, com a CPU 0). Limite comum ao nó, como Blaise e Cidia.
**Grace2 (03/11, 19h27; job 835226):** uma L40S ligada direto à porta raiz (máx Gen5 ×16), negociando Gen4 ×16 durante
as cópias; 26,66 GB/s em H2D e 26,32 em D2H, 85% do nominal (31,51 GB/s) com a CPU local. L1 **confirmada**.
Com isso, os cinco hosts Gen4 ficam entre 76% e 89%. Auditados 10 de 11 hosts; o Saude segue fora do ar.

**Saude (06/11/2026, job 835510):** o nó voltou com duas GPUs (os administradores retiraram a GPU 0a:00.0, que
falhou). As duas (05:00.0 e 06:00.0, esta a da formal) ficam atrás de um switch PCIe com um único elo Gen3 ×16 até a
porta raiz; 12,0 GB/s em H2D e 13,2 em D2H, 76% do nominal. L1 **confirmada**. Com isso, os 11 hosts foram auditados.
