# Desenho experimental

## Objeto principal

A variável de interesse principal é o desempenho da transferência H2D:

    RAM -> memória da GPU

D2H é coletada como caracterização complementar.

## Campanha piloto

A campanha piloto inicial utiliza uma NVIDIA GeForce RTX 3060 e memória host pinned/page-locked.

Os parâmetros atualmente utilizados servem para validar:

- o instrumento;
- a automação;
- a coleta de proveniência;
- o comportamento básico das medições.

Eles não constituem automaticamente o desenho definitivo da campanha formal.

## Tamanhos do piloto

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

A seleção definitiva dos níveis de tamanho para a campanha formal deverá ser justificada antes da coleta final.

## Repetições e aquecimento

O número de repetições e de aquecimentos da campanha formal será definido antes da coleta utilizada para as conclusões finais.

Valores utilizados em testes e pilotos devem ser identificados explicitamente como tais.

## Ordem dos tamanhos

A seed é registrada.

O benchmark randomiza uma vez, no início da campanha, a ordem dos níveis de tamanho fornecidos.

Depois de selecionado um tamanho, todas as suas repetições são executadas antes de o benchmark prosseguir para o próximo tamanho.

Portanto, a randomização é da ordem dos níveis de tamanho da campanha, e não da ordem individual de todas as observações.

## Ordem das direções

Para cada tamanho, a direção executada primeiro alterna entre repetições:

    repetição ímpar: H2D -> D2H
    repetição par:   D2H -> H2D

H2D permanece o objeto principal.

A alternância reduz a associação sistemática entre direção e posição dentro da repetição.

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

Fabricante, GPU e largura PCIe não serão tratados como fatores causais independentes quando outras características da plataforma também variarem.

Diferenças entre campanhas serão interpretadas como diferenças entre configurações observadas, salvo quando houver desenho experimental que isole explicitamente um fator.
