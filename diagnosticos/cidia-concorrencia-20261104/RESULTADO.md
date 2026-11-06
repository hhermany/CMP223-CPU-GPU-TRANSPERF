# Cidia: onde está o limite de ~50% do enlace? Resultado (04/11/2026)

Plano: `PLANO.md` (commit `b044a60`, 09:25, antes da coleta). Dados: `dados/diagnosticos/cidia-concorrencia-20261104/`
(job 835319, Cidia, 10 rodadas, integridade PASS em todas as conferências). Análise: `analysis/cidia_concorrencia.py`
→ `manuscript/etapa3-formal/cidia-concorrencia/resultado.json`. Enlace amostrado a cada 200 ms: Gen3 ×16 em 517 de 522
amostras (as outras 5, Gen1, antes da primeira cópia). Controle: **Poti2** (job 835335), por emenda registrada antes de
medir (`c482f97`), porque o Tupi4 estava ocupado; o job do Tupi4 (835320) foi cancelado depois, já que o controle no
Poti2 atendeu à regra de validade (desvio declarado).

| Teste (mediana de 10 rodadas, 256 MiB, pinned) | GB/s | Razão usada pela regra |
|---|---|---|
| Cópia H2D, uma GPU (af:00.0 / d8:00.0) | 7,90 / 7,90 | referência (auditoria: 7,88 e 7,87; dentro de ±10%) |
| Cópia D2H, uma GPU | 8,55 / 8,53 | referência |
| Duas GPUs ao mesmo tempo, H2D + H2D (agregado) | 15,0 | 1,90 vez uma GPU |
| Duas GPUs ao mesmo tempo, D2H + D2H (agregado) | 16,1 | 1,89 vez uma GPU |
| Duas GPUs ao mesmo tempo, H2D + D2H (agregado) | 15,6 | — |
| Cópia entre as GPUs (sem acesso direto entre pares) | 3,9 | — |
| Kernel lendo memória pinned do host (zero-copy) | 11,7 / 11,6 | 1,48 vez a cópia H2D |
| Kernel escrevendo memória pinned do host | 7,0 / 6,9 | 0,82 vez a cópia D2H |

**H1 (limite por GPU ou por porta): confirmada.** As duas GPUs juntas somam 1,9 vez o throughput de uma, acima do
limiar de 1,8: o soquete, o controlador de memória e o caminho até a RAM sustentam pelo menos 15 a 16 GB/s. O limite
de cerca de 8 GB/s não é comum ao nó; é de cada GPU ou de cada porta. H1' (limite comum) está refutada.

**H2 (limite no caminho até a memória): não testável por este caminho**, como o plano previa: as GeForce não têm
acesso direto entre pares, e a cópia entre elas passa pelo host (3,9 GB/s, metade da cópia simples, coerente com
duas passagens pela memória). O resultado de H1 já mostra que o caminho até a memória não é o limite.

**Controle (Poti2, 10 rodadas, integridade PASS):** cópia H2D de 23,89 GB/s (formal: 23,9; dentro de ±10%), leitura
zero-copy de 23,92 GB/s (1,00 vez a cópia, acima de 0,8) e escrita zero-copy de 26,35 GB/s (1,00 vez a cópia D2H). Num
host sem a anomalia, o kernel e o motor de cópia chegam ao mesmo teto, o do enlace: o teste é válido.

**H3 (limite do motor de cópia): confirmada.** Lendo a memória do host
pelo kernel, sem o motor de cópia, a mesma GPU e o mesmo enlace chegam a 11,7 GB/s, 74% de BW_PCIe,ref (próximo dos
76% do Saude), contra 7,9 GB/s da cópia H2D. O enlace e a porta transportam mais do que o `cudaMemcpy` usa: o limite
das cópias H2D está no caminho do motor de cópia (DMA) da GPU nesta plataforma, e não no enlace.

**Leitura (inferência, não medição).** O kernel lê com milhares de requisições simultâneas vindas de todos os SMs; o
motor de cópia mantém um número limitado de leituras em voo, e cada leitura tem o tamanho máximo dado pelo MaxReadReq
da GPU. Se o MaxReadReq for pequeno ou a latência de leitura da plataforma for alta, o motor de cópia fica limitado e o
kernel não. Isso torna o MaxReadReq, e não o MaxPayload, o candidato principal para o H2D, e reforça o pedido de
leitura aos administradores (`lspci -vvv` da GPU e da porta raiz). O D2H (8,5 GB/s, 54%) tem outra natureza (escritas
postadas); a escrita pelo kernel não é mais rápida que a cópia, então o teste não separa o caso D2H.

**Limites.** Uma só plataforma com a anomalia; o kernel zero-copy e o motor de cópia diferem também em tamanho e
padrão de acesso; um só host de controle (Poti2).

## Leitura da configuração PCIe pelos administradores (05/11/2026)

Os administradores do PCAD leram, a pedido, `lspci -vvv` das duas GPUs (dados em
`dados/diagnosticos/cidia-concorrencia-20261104/lspci-administradores-20261105/`). Nas duas: **MaxReadReq 512 bytes**,
**MaxPayload 128 bytes** (a GPU aceita 256, `DevCap`), Relaxed Ordering e Extended Tag ativos, enlace capaz de
Gen3 ×16 (em repouso, Gen1, como esperado), AER sem erros.

**Aplicação da regra registrada:** o MaxReadReq é de 512 bytes, então, pela regra do plano (só 128 ou 256 bytes o
tornariam a explicação provável do H2D), a causa continua em aberto. Há um argumento independente: o kernel zero-copy
lê com o mesmo MaxReadReq e chega a 11,7 GB/s (74% do enlace); o MaxReadReq não é o que limita o motor de cópia.
O MaxPayload de 128 bytes está abaixo da capacidade da GPU, provavelmente por configuração da plataforma (porta
raiz); pelo protocolo, ainda permitiria cerca de 84% do enlace, então não explica sozinho os ~50% das cópias.
**Conclusão:** o limite das cópias H2D do Cidia está no caminho do motor de cópia da GPU nesta plataforma, sem causa
identificada. Ficam como hipóteses não testadas: a latência de leitura da plataforma diante do número de leituras que
o motor de cópia mantém em voo, e a configuração do driver.
