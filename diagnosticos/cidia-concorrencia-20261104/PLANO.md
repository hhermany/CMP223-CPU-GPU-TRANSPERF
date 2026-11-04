# Cidia: onde está o limite de ~50% do enlace? (plano registrado antes da coleta, 04/11/2026)

## Contexto

O Cidia (2 × RTX 2080 Ti, Xeon Silver 4208, Gen3 ×16 direto na porta raiz) entrega cerca de 50% de BW_PCIe,ref nas
duas direções com memória pinned (auditoria do enlace: 7,88 e 7,87 GB/s em 256 MiB; formal: 7,3 GB/s com a CPU 0).
Já descartados: defeito de placa ou slot (duas GPUs iguais), queda do enlace (Gen3 ×16 durante as cópias), erros de
transmissão (retransmissões e contadores AER em zero), NUMA (explica 8%), IOMMU (não explica entre os 11 hosts).
MaxPayload e MaxReadReq não são legíveis sem privilégio (`cidia-banda-20261102/RESULTADO.md`). Este estudo separa,
sem privilégio, onde fica o limite: em cada GPU e sua porta, num recurso comum do soquete, no caminho até a memória
do host ou no motor de cópia.

## Testes (programa `benchmark/diag-cidia/cidia_concorrencia.cu`; 256 MiB; memória pinned; R = 10 cópias por medida)

| Teste | O que mede |
|---|---|
| copia | cudaMemcpyAsync H2D e D2H em cada GPU sozinha (referência) |
| simultanea | as duas GPUs copiando ao mesmo tempo: H2D+H2D, D2H+D2H, H2D+D2H; throughput agregado |
| p2p | cudaMemcpyPeerAsync entre as duas GPUs, nos dois sentidos; registra se o acesso direto entre pares existe |
| zc_le, zc_escreve | kernel lendo e escrevendo memória pinned mapeada do host (zero-copy), sem o motor de cópia |

N = 10 rodadas, ordem dos testes sorteada a cada rodada (semente 20261104); integridade conferida fora do tempo
medido. Processo preso a uma CPU do nó NUMA das GPUs (as duas estão no nó NUMA 1). Topologia (`nvidia-smi topo -m`),
estado da GPU antes e depois e geração/largura do enlace a cada 200 ms durante a execução ficam registrados.
Controle: o mesmo programa no Tupi4 (RTX 4090, Gen4 ×16, η_link de 76%), só com os testes de uma GPU, para conferir
que o método reproduz o throughput da formal num host sem a anomalia. Nó exclusivo, nada no nó de acesso.

## Hipóteses, previsões e regras de decisão (estimador: mediana das 10 rodadas)

**H1 — limite por GPU ou por porta.** Previsão: o agregado simultâneo H2D+H2D (e D2H+D2H) fica em pelo menos 1,8 vez
o throughput de uma GPU sozinha. **H1' — limite comum ao soquete ou ao caminho até a memória.** Previsão: o agregado
fica em até 1,2 vez. Entre 1,2 e 1,8: limite parcial, as duas leituras ficam em aberto.

**H2 — o limite está no caminho até a memória do host.** Previsão: se o acesso direto entre pares existir, a cópia
p2p entre as duas GPUs supera 1,3 vez a cópia H2D de uma GPU. Se o acesso direto não existir (a cópia passa pelo
host), H2 não é testável por esse caminho e fica registrada como tal.

**H3 — o limite é do motor de cópia (DMA) ou do driver, não do caminho.** Previsão: a leitura zero-copy pelo kernel
supera em pelo menos 1,3 vez a cópia H2D da mesma GPU. Se ficar a ±15% dela, o limite não é específico do motor de
cópia. Validade do teste: no Tupi4, a leitura zero-copy precisa chegar a pelo menos 0,8 vez a cópia H2D; se não
chegar, o teste zero-copy é declarado inconclusivo também no Cidia.

**Validade geral:** a cópia de uma GPU sozinha no Cidia precisa ficar a ±10% da auditoria do enlace (7,9 GB/s) e, no
Tupi4, da formal (23,9 GB/s H2D); integridade PASS em todas as conferências. Qualquer desvio deste plano é declarado
no RESULTADO.md.

## Emenda antes do controle (04/11/2026, registrada antes de medir o controle)

O Tupi4 está ocupado por outro usuário por mais de 3 h (job 835320 na fila). O controle passa para o **Poti2**, a
plataforma gêmea do Tupi4 (Intel Core de 14ª geração, RTX 4070, Gen4 ×16, η_link de 76%, 23,9 GB/s H2D pinned na
formal), com a mesma regra de validade: cópia H2D de uma GPU a ±10% de 23,9 GB/s e leitura zero-copy de pelo menos
0,8 vez a cópia H2D. O job do Tupi4 continua na fila e, se rodar, entra como segundo controle.
