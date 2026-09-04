# Desenho experimental

## Objeto e operações

O objeto de estudo é a transferência entre RAM e GPURAM.

As operações medidas são:

```text
H2D: RAM -> memória da GPU
D2H: memória da GPU -> RAM
```

A análise poderá destacar H2D por ser a direção explicitamente mencionada no
tema aprovado. D2H será medida como operação comparável sob o mesmo protocolo.

## Campanha piloto

A campanha piloto inicial utiliza uma NVIDIA GeForce RTX 3060 e memória host
pinned/page-locked.

Os parâmetros atualmente utilizados servem para validar:

- o instrumento;
- a automação;
- a coleta de proveniência;
- o comportamento básico das medições.

Eles não constituem automaticamente o desenho definitivo da campanha formal.

## Tamanhos do piloto

```text
1024
4096
16384
65536
262144
1048576
4194304
16777216
67108864
268435456
```

A grade candidata segue progressão geométrica de fator 4, cobrindo de 1 KiB a
256 MiB. Ela investiga várias ordens de grandeza: tamanhos pequenos, nos quais
overheads podem dominar o tempo observado, e tamanhos maiores, nos quais o
throughput pode se aproximar de um regime sustentado.

Essa grade é uma escolha de projeto para amostrar a curva de desempenho; não
deve ser interpretada como prova de limiares universais. A seleção definitiva
dos níveis da campanha formal será justificada antes da coleta final.

## Repetições e aquecimento

O número de repetições e de aquecimentos da campanha formal será definido antes
da coleta utilizada para as conclusões finais.

Valores usados em testes e pilotos devem ser identificados explicitamente como
tais. A escolha considerará a variabilidade observada, o custo operacional e a
necessidade de resumir distribuições por tamanho e direção sem afirmar
suficiência estatística sem evidência.

## Ordem de execução

A seed é registrada.

Na campanha piloto, a ordem dos níveis de tamanho foi randomizada uma vez e
todas as repetições de cada tamanho foram executadas antes do próximo nível.
Essa limitação deve ser considerada ao interpretar o piloto.

Na campanha formal, cada repetição percorrerá os níveis de tamanho em uma ordem
determinística randomizada a partir da seed. Assim, observações de cada tamanho
ficarão distribuídas ao longo da campanha.

Para cada tamanho, a direção executada primeiro alternará entre repetições:

```text
repetição ímpar: H2D -> D2H
repetição par:   D2H -> H2D
```

A alternância reduz a associação sistemática entre direção e posição dentro da
repetição.

## Comparações entre plataformas

A unidade de comparação é a campanha completa.

Devem ser registradas, quando observáveis:

- GPU;
- fabricante;
- driver;
- runtime/toolkit;
- CPU;
- memória;
- NUMA;
- virtualização;
- geração PCIe observada;
- largura PCIe observada;
- contexto do escalonador.

Fabricante, GPU e largura PCIe não serão tratados como fatores causais
independentes quando outras características da plataforma também variarem.

Diferenças entre campanhas serão interpretadas como diferenças entre
configurações observadas, salvo quando houver desenho experimental que isole
explicitamente um fator.
