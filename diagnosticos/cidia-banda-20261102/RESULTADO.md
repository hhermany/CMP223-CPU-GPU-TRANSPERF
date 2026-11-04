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
| H4b IOMMU entre hosts | hosts com DMA traduzido abaixo dos pares da classe | Só o Saude não tem IOMMU. Em Gen3 ×16, a única classe com par sem IOMMU, os três com IOMMU (Blaise 64%, Hype5 58%, Cidia 46%) ficam abaixo do Saude (76%); em Gen2 e Gen4 todos têm IOMMU (78% a 89%), sem par para comparar | **compatível em Gen3**, com um único par e plataformas diferentes; não isola a causa |
| H5 afinidade NUMA | CPU local ≈ 8% mais rápida | 7,92 contra 7,29 (+8,6%), nas duas GPUs | confirmada; não explica 7,3 contra 12 |
| H6 plataforma (Xeon Silver 4208, porta raiz, configuração de PCIe) | residual | não testável sem acesso administrativo | **em aberto** |

H1 só descarta um defeito de uma placa ou de um slot: as duas GPUs do Cidia são do mesmo modelo, e o Cidia é o único
host do PCAD com RTX 2080 Ti e com Xeon Silver 4208. Modelo da GPU e plataforma não podem ser separados no PCAD.

## Estado do IOMMU por host (H4b)

| Host | Classe do enlace (nominal) | Banda fixada H2D, 256 MiB (formal) | % do nominal | IOMMU da GPU |
|---|---|---:|---:|---|
| Beagle | Gen2 ×8 (4,0) | 3,2 | 79% | DMA-FQ |
| Draco3 | Gen2 ×16 (8,0) | 6,2 | 78% | DMA-FQ |
| Cidia | Gen3 ×16 (15,75) | 7,3 | 46% | DMA-FQ |
| Lunaris | Gen4 ×16 (31,5) | 27,8 | 88% | DMA-FQ (IOMMU AMD) |
| Sirius | Gen4 ×16 (31,5) | 28,0 | 89% | DMA-FQ (IOMMU AMD) |
| Saude | Gen3 ×16 (15,75) | 12,0 | 76% | sem IOMMU |
| Blaise | Gen3 ×16 (15,75) | 10,1 | 64% | DMA-FQ |
| Hype5 | Gen3 ×16 (15,75) | 9,1 | 58% | DMA-FQ |
| Tupi4 | Gen4 ×16 (31,5) | 23,9 | 76% | sem IOMMU |
| Grace2 | Gen4 ×16 (31,5) | 26,3 | 83% | DMA (SMMU, Arm) |

Nominal: taxa por via × vias × eficiência da codificação (8b/10b em Gen2, 128b/130b em Gen3 e Gen4), em GB/s. Hosts Gen2 e AMD Gen4 com DMA traduzido ficam entre 78% e 89% do nominal, como o Saude sem IOMMU (76%); o Cidia fica em 46%.

## Conclusão permitida

O Cidia entrega 39% menos que o Saude no mesmo enlace Gen3 ×16. **Pode-se afirmar:** não é defeito de uma placa ou de
um slot, não é queda do enlace nem erro de transmissão, e a afinidade NUMA explica só 8%. O IOMMU ativo está associado,
e, em Gen3, os três hosts com IOMMU ficam abaixo do único sem IOMMU; mas ele também está ativo em hosts Gen2 e Gen4 que entregam 78% a 89% do nominal, e a comparação em Gen3 é contra um único host. **Não se pode afirmar** a causa: restam a configuração de
PCIe da plataforma (MaxPayload/MaxReadReq, invisíveis sem root: `lspci` responde "access denied") e o modelo da GPU.
A memória paginável também é lenta no Cidia (4,6 GB/s contra 8,9 no Saude). Próximo passo possível: pedir aos
administradores do PCAD a saída de `lspci -vvv` da GPU e da porta raiz e o estado do IOMMU na BIOS.

## Ocorrência durante a coleta

No Saude, a terceira GPU (0000:0a:00.0), fora da reserva do job e só lida por curiosidade, não respondeu: o benchmark
ficou mais de 13 min sem saída, e o `nvidia-smi` passou a relatar `[Unknown Error]` no clock. O job foi cancelado
(`saude-835028/CANCELADO.txt`). Não afeta a campanha formal, que usou a GPU 06:00.0. Vale avisar os administradores.

## Correção de 02/11/2026, noite

Com Blaise, Hype5 e Grace2 lidos, a leitura de H4b como "enfraquecida" foi revista. A previsão registrada compara cada
host com os pares da mesma classe de enlace, e só em Gen3 existe um par sem IOMMU (Saude). Nessa classe, a previsão se
cumpre nos três hosts. A conclusão continua sendo de associação.

## Tupi4 (03/11/2026): a associação não se mantém em Gen4

O Tupi4 não tem IOMMU e entrega 76% do nominal em Gen4 ×16; os três Gen4 com IOMMU (Grace2 83%, Lunaris 88%,
Sirius 89%) entregam mais. Em Gen3, os hosts com IOMMU ficam abaixo do único sem; em Gen4, acima. **Conclusão:** H4b
se cumpre em Gen3 e falha em Gen4; o IOMMU não explica o Cidia de modo geral (os IOMMUs Gen4 são AMD e Arm, e os Gen3,
Intel, o que também pode importar). A causa do Cidia continua em aberto: configuração de PCIe da plataforma ou modelo
da GPU.

## Poti2 (03/11/2026)

O Poti2 voltou em 03/11: sem IOMMU, 76% do nominal em Gen4 ×16, como o Tupi4. Em Gen4, os dois hosts sem IOMMU
entregam menos que os três com IOMMU. A conclusão não muda.

## Leituras sem privilégio (04/11/2026, jobs 835307 e 835308)

Dados: `dados/diagnosticos/cidia-banda-20261102/leituras-sem-privilegio-20261104/`. Para um usuário comum, o kernel
expõe só os primeiros 64 bytes do espaço de configuração das GPUs (a capacidade PCIe, com MaxPayload e MaxReadReq,
fica além); `lspci -vvv` responde "access denied" e `dmesg` está bloqueado (`dmesg_restrict=1`). Não há parâmetros
`pci=`, de IOMMU ou de ASPM no boot; a política ASPM é `default`. Os contadores AER (corrigíveis, não fatais e fatais)
das duas GPUs (af:00.0, d8:00.0) e das portas raiz (ae:00.0, d7:00.0) estão todos em zero, com o nó ligado há 186 dias.

**Inferência sobre o MaxPayload (não é medição):** em Gen3, cada pacote de dados carrega cerca de 20 a 26 bytes de
cabeçalho e enquadramento; com MaxPayload de 128 bytes, as escritas (D2H, posted writes) ainda chegariam a cerca de 84%
do enlace. O D2H do Cidia fica em 50%, como o H2D. Um MaxPayload pequeno sozinho não explica o caso; um MaxReadReq
pequeno afetaria sobretudo as leituras (H2D). O limite parece comum às duas direções (plataforma, controlador ou GPU).
