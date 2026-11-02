# Diagnóstico da banda do Cidia: resultado (02/11/2026)

Plano e previsões: `PLANO.md` (commit 9fbdb9c, antes da coleta; extensão H4b no commit 8dac9ba, antes das leituras
entre hosts). Dados: `dados/diagnosticos/cidia-banda-20261102/` (SHA256SUMS). Jobs: 835027 (Cidia, 2 GPUs × 2 CPUs),
835028 (Saude, controle), 835029 a 835038 (estado do IOMMU por host).

## Medições (mediana de 10 repetições, K = 1, 256 MiB, GB/s)

| Host | GPU (bus) | CPU | fixada H2D | fixada D2H | paginável H2D | paginável D2H |
|---|---|---|---:|---:|---:|---:|
| Cidia | 2080 Ti (af:00.0) | 0 (nó NUMA 0) | 7,29 | 7,93 | 4,62 | 4,43 |
| Cidia | 2080 Ti (af:00.0) | 8 (nó NUMA 1, da GPU) | 7,92 | 8,55 | 4,64 | 4,58 |
| Cidia | 2080 Ti (d8:00.0) | 0 | 7,28 | 7,90 | 4,63 | 4,42 |
| Cidia | 2080 Ti (d8:00.0) | 8 | 7,90 | 8,52 | 4,64 | 4,58 |
| Saude | 1080 Ti (06:00.0) | 0 | 12,01 | 13,17 | 8,89 | 11,25 |
| Saude | 1080 Ti (09:00.0) | 0 | 12,01 | 13,17 | 8,87 | 11,25 |

O controle reproduz a campanha formal (Saude 12,0 e 13,2; Cidia 7,3 e 7,9 GB/s com memória fixada).

## Hipóteses

| Hipótese | Previsão registrada | Resultado | Situação |
|---|---|---|---|
| H1 defeito da GPU ou do slot | a outra GPU (d8:00.0, outra porta raiz) entrega ≥ 11 GB/s | 7,28 GB/s, igual à af:00.0 | **descartada** |
| H2 enlace cai durante a cópia | amostras com geração < 3 ou largura < 16 | Cidia: 2.537 de 2.539 amostras (4 execuções) em Gen3 ×16; as 2 em Gen1 são a primeira amostra de cada GPU, no início da amostragem | **descartada** |
| H3 erros no enlace | contador de replays do PCIe aumenta | 0 antes e depois | **descartada** |
| H4 IOMMU traduzindo DMA | IOMMU ativo no Cidia e não no Saude | Cidia: grupo `DMA-FQ`; Saude: sem IOMMU | **compatível** |
| H4b IOMMU entre hosts | hosts com DMA traduzido abaixo dos pares da classe | Beagle, Draco3 (Gen2) e Lunaris, Sirius (Gen4) têm `DMA-FQ` e entregam 78% a 89% do nominal, como o Saude sem IOMMU (76%) (ver abaixo) | **enfraquecida** |
| H5 afinidade NUMA | CPU local ≈ 8% mais rápida | 7,92 contra 7,29 (+8,6%), nas duas GPUs | confirmada; não explica 7,3 contra 12 |
| H6 plataforma (Xeon Silver 4208, porta raiz, configuração de PCIe) | residual | não testável sem acesso administrativo | **em aberto** |

H1 só descarta um defeito de uma placa ou de um slot: as duas GPUs do Cidia são do mesmo modelo, e o Cidia é o único
host do PCAD com RTX 2080 Ti e com Xeon Silver 4208. Modelo da GPU e plataforma não podem ser separados no PCAD.

## Estado do IOMMU por host (H4b)

| Host | Classe do enlace (nominal) | Banda fixada H2D, 256 MiB (formal) | % do nominal | IOMMU da GPU |
|---|---|---:|---:|---|
| Beagle | Gen2 ×8 (4,0) | 3,2 | 80% | DMA-FQ |
| Draco3 | Gen2 ×16 (8,0) | 6,2 | 78% | DMA-FQ |
| Cidia | Gen3 ×16 (15,75) | 7,3 | 46% | DMA-FQ |
| Lunaris | Gen4 ×16 (31,5) | 27,8 | 88% | DMA-FQ (IOMMU AMD) |
| Sirius | Gen4 ×16 (31,5) | 28,0 | 89% | DMA-FQ (IOMMU AMD) |
| Saude | Gen3 ×16 (15,75) | 12,0 | 76% | sem IOMMU |
| Blaise | Gen3 ×16 (15,75) | 10,1 | 64% | na fila |
| Hype5 | Gen3 ×16 (15,75) | 9,1 | 58% | na fila |
| Tupi4 | Gen4 ×16 (31,5) | 23,9 | 76% | na fila |
| Grace2 | Gen4 ×16 (31,5) | 26,3 | 83% | na fila |

Nominal: taxa por via × vias × eficiência da codificação (8b/10b em Gen2, 128b/130b em Gen3 e Gen4), em GB/s. Hosts Gen2 e AMD Gen4 com DMA traduzido ficam entre 78% e 89% do nominal, como o Saude sem IOMMU (76%); o Cidia fica em 46%.

## Conclusão permitida

O Cidia entrega 39% menos que o Saude no mesmo enlace Gen3 ×16. **Pode-se afirmar:** não é defeito de uma placa ou de
um slot, não é queda do enlace nem erro de transmissão, e a afinidade NUMA explica só 8%. O IOMMU ativo está associado,
mas aparece também em hosts que entregam 78% a 89% do nominal do enlace. **Não se pode afirmar** a causa: restam a configuração de
PCIe da plataforma (MaxPayload/MaxReadReq, invisíveis sem root: `lspci` responde "access denied") e o modelo da GPU.
A memória paginável também é lenta no Cidia (4,6 GB/s contra 8,9 no Saude). Próximo passo possível: pedir aos
administradores do PCAD a saída de `lspci -vvv` da GPU e da porta raiz e o estado do IOMMU na BIOS.

## Ocorrência durante a coleta

No Saude, a terceira GPU (0000:0a:00.0), fora da reserva do job e só lida por curiosidade, não respondeu: o benchmark
ficou mais de 13 min sem saída, e o `nvidia-smi` passou a relatar `[Unknown Error]` no clock. O job foi cancelado
(`saude-835028/CANCELADO.txt`). Não afeta a campanha formal, que usou a GPU 06:00.0. Vale avisar os administradores.
