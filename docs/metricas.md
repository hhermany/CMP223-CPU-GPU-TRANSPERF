# Métricas e parâmetros

## Métricas de resposta

Para cada observação de transferência de `B` bytes em `T` segundos:

\[
BW = \frac{B}{T}
\]

O throughput é reportado em GB/s, usando `1 GB = 10^9 bytes`.

Para ambas as direções, o benchmark registra:

- `elapsed_ms`: tempo de parede da chamada bloqueante `cudaMemcpy`/`hipMemcpy`;
- `GBps`: throughput efetivo observado pela aplicação host;
- `operation_status`: status da operação CUDA/HIP;
- `integrity_status`: verificação de integridade disponível para a observação.

O esquema de colunas é idêntico entre as campanhas NVIDIA e AMD — ver
`benchmark/README.md`.

As métricas representam o comportamento efetivo observado da operação
host-device com memória host pinned. Elas não representam o throughput puro ou
isolado do enlace PCIe.

## Direção da transferência

As direções medidas são:

```text
H2D: RAM -> memória da GPU
D2H: memória da GPU -> RAM
```

H2D pode receber destaque na análise por ser a direção mencionada explicitamente
no tema aprovado. D2H permanece uma direção medida comparável sob o mesmo
protocolo.

## Fatores e características

### Fatores controlados no protocolo

- tamanho do buffer `B`;
- direção da transferência: H2D ou D2H;
- ordem das direções na repetição;
- número de repetições;
- número de aquecimentos;
- seed e ordem de execução.

### Características observadas da plataforma

Devem ser registradas quando observáveis:

- GPU e fabricante;
- PCI Bus ID;
- driver e runtime/toolkit;
- CPU e memória;
- virtualização;
- geração PCIe observada;
- largura PCIe observada;
- topologia/NUMA visível;
- contexto Slurm, quando aplicável.

Essas características descrevem a configuração da campanha. Elas não serão
tratadas automaticamente como fatores causais independentes quando variarem
simultaneamente.

## Condições fixadas

- memória host pinned/page-locked, alocada com `cudaMallocHost` (NVIDIA) ou `hipHostMalloc` (AMD);
- chamada bloqueante `cudaMemcpy` ou `hipMemcpy`;
- nenhuma execução de kernel na janela medida;
- timer `std::chrono::steady_clock`;
- inicialização, aquecimento e verificação fora da janela cronometrada.

## Integridade

A operação CUDA/HIP deve retornar sucesso.

As transferências D2H reproduzem no host um padrão conhecido e são verificadas
byte a byte após o término da cópia. As linhas H2D usam
`NOT_DIRECTLY_CHECKED`, pois não é realizada uma transferência adicional
exclusivamente para verificar cada observação H2D.

---

## Nota metodológica: assimetria H2D/D2H

No branch de repetições pares (D2H-first), a transferência H2D é medida mas não verificada imediatamente; sua integridade é validada via leitura de verificação pós-H2D fora da janela cronometrada (a partir da correção de 2026-09-04). Apenas repetições ímpares (H2D-first) validam H2D indiretamente de forma imediata via D2H subsequente. Isso cria uma assimetria metodológica conhecida, documentada para transparência experimental.

## Número de repetições

O número de repetições da campanha formal é **30** por tamanho e direção.

**Justificativa qualitativa (Jain):**
- Jain recomenda apresentar medidas de dispersão (mediana, média, min, max).
- 30 repetições permite calcular essas métricas com alguma robustez.
- Compatível com prática em benchmarks de sistemas (SHOC usa 10–30 repetições tipicamente).

**Justificativa estatística (Hoefler & Belli — de onde vem o valor 30):**

A partir do piloto formal em `poti4` (job Slurm 819536, RTX 4070, 10 repetições
× 10 tamanhos × 2 direções, `campaigns/pcad-poti4-job819536_20260906T200927Z/transfer.csv`),
calculou-se o número de repetições necessário para uma precisão relativa `e`
com 95% de confiança, pela fórmula de Hoefler & Belli (2015):

\[
n = \left(\frac{t_{0{,}975;\,9} \cdot s}{e \cdot \bar{x}}\right)^2
\]

com `s` o desvio-padrão amostral e `t₀,₉₇₅;₉ = 2.262` (Student, df=9, para as
n=10 amostras do piloto). Resultado por tamanho e direção (script de cálculo:
ver Anexo abaixo):

| bytes | direção | CoV% observado | n necessário (e=10%) | n necessário (e=5%) |
|---:|---|---:|---:|---:|
| 1024 | D2H | 4,22 | 0,91 | 3,64 |
| 1024 | H2D | 3,93 | 0,79 | 3,16 |
| 65536 | D2H | 3,71 | 0,70 | 2,81 |
| 4096–16777216 (demais) | ambas | 0,04–3,16 | ≤0,51 | ≤2,04 |
| 268435456 | ambas | 0,01–0,40 | ~0,00 | ~0,00 |

O pior caso observado no piloto é 1024 bytes/D2H, com CoV≈4,22%, exigindo
apenas ~3,6 repetições para 5% de precisão relativa a 95% de confiança.
**N=30 fornece uma margem de segurança de ~8,2× acima do mínimo estatístico
calculado no pior caso.** Esse mesmo procedimento (piloto curto → cálculo de
CoV/n → decisão de N) deve ser reaplicado antes de qualquer campanha formal em
máquina com arquitetura muito diferente das já medidas (ex.: primeiro nó AMD
ou nó "Tesla"), pois o CoV pode variar por arquitetura e não deve ser
assumido a partir de máquinas NVIDIA já medidas.

**Cálculo do custo operacional:**
- 30 repetições × 10 tamanhos × 2 direções = **600 medições** por campanha formal.
- Tempo observado nas 5 campanhas formais já executadas: da ordem de 1 a 2
  minutos por campanha (ver `command.txt`/timestamps em cada
  `campaigns/pcad-<máquina>-job<id>_*/manifest.json`), plenamente viável para
  o número de máquinas do laboratório.

**Anexo — reprodução do cálculo:** o cálculo acima foi obtido lendo
diretamente `campaigns/pcad-poti4-job819536_20260906T200927Z/transfer.csv`,
agrupando por `(bytes, direction)`, calculando média e desvio-padrão amostral
de `GBps`, e aplicando a fórmula com `t=2.262`. Não depende de nenhum valor
copiado de fora do próprio repositório.
