# Auditoria do enlace PCIe: resultado parcial (03/11/2026, tarde)

Plano: `PLANO.md` (commit 7380f2a, antes da coleta; desvio declarado no ae6f5b9). Dados:
`dados/diagnosticos/enlace-pcie-20261103/`. Análise: `analysis/enlace_pcie.py` → `manuscript/etapa3-formal/enlace/` e
`report/tabelas/enlace.tex`. Concluídos: Beagle (2 GPUs), Cidia (2), Draco3, Lunaris (2), Poti2, Sirius, Tupi4. Em coleta:
Blaise (4), Hype5 (2), Grace2 (nós ocupados por outros usuários). Saude: nó indisponível.

| Previsão | Resultado | Situação |
|---|---|---|
| L1: banda fixada 75–90% do nominal do elo mais lento, onde o enlace é o limite | 76% a 89% em Beagle, Draco3, Lunaris, Sirius, Tupi4, Poti2; Cidia 50% | **confirmada**, salvo o Cidia |
| L2: Beagle, porta raiz ×8 = slot de 8 lanes; a outra GPU, se ×16, ≥ 5,5 GB/s | porta raiz da 05:00.0: máx Gen3 ×8; a 42:00.0 negocia ×16 e entrega 6,22 GB/s (1,96×) | **confirmada** |
| L3: Hype5, as duas GPUs da K80 atrás de um switch, mesma banda | em coleta | — |
| L4: GPUs iguais no mesmo host e mesmo caminho dão banda igual (< 5%) | Cidia 7,88/7,87; Lunaris 27,81/27,82 | **confirmada** (Blaise em coleta) |

**Achados.** (1) Beagle: a GPU da formal está num slot de 8 lanes ligadas (configuração física da placa); a outra GPU
do nó, igual, num de 16, dá o dobro. (2) Beagle e Draco3: as GPUs anunciam no máximo Gen2, embora as portas raiz aceitem
Gen3; o motivo provável é uma limitação do driver ou do firmware nessas plataformas Xeon mais antigas (não verificado).
(3) Gen4: caminho Gen4 ×16 até a CPU em todos; banda de 76% a 89% do nominal. (4) Cidia: caminho Gen3 ×16 completo nas
duas GPUs e 50% do nominal mesmo com a CPU local; único caso não explicado pelo enlace.

**Ocorrência:** desvio na seleção das GPUs AMD (ROCm), declarado no plano e corrigido; o Lunaris foi medido de novo.
