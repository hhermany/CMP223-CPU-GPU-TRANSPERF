# Instruções para análise: quando a transferência pela GPU compensa

Destinatário: outra IA ou pessoa que vai cruzar os dados da campanha formal e produzir gráficos, tabelas e a resposta à pergunta de pesquisa. Escrito em 8 de novembro de 2026.

## 1. Pergunta de pesquisa (literal, não alterar)

Como o custo da transferência RAM→GPURAM varia com o tamanho do buffer, o modo da memória host e a granularidade das cópias nas plataformas do PCAD, e como esse comportamento se compara à direção inversa?

## 2. O que a campanha mede e o que não mede

Cada plataforma tem 160 condições: 10 tamanhos B (1 KiB a 256 MiB, cada um 4 vezes o anterior) × 2 memórias M (pageable, pinned) × 2 direções D (H2D, D2H) × 4 fracionamentos K (1, 4, 16, 64). Cada condição é repetida 30 vezes dentro de cada job. Cada host tem J jobs independentes (12 a 115), com sementes diferentes.

A medição é só o tempo de cópia, do ponto de vista do host, até a GPU concluir. Não há computação dentro da janela.

Não medimos o custo de computar na CPU, nem na GPU, nem o custo de alocar memória pinned, que fica fora da janela. Por isso, a campanha responde ao custo da transferência. A decisão "usar GPU ou CPU" exige, além disso, o tempo de computação dos dois lados. A regra é: a GPU compensa quando T_CPU > T_transferência (ida e volta) + T_GPU. Os valores de T_transferência saem da tabela. T_CPU e T_GPU precisam ser medidos no próprio trabalho.

## 3. Onde estão os dados

Pacotes brutos por job: dados/campanhas/formal-20261028/archives/<host>/*.tar.gz, com o SHA256 ao lado. Dentro de cada pacote, campaigns/<rótulo>/transfer.csv tem 4.800 linhas (160 × 30).

Registro dos 442 jobs: dados/campanhas/formal-20261028/registro-formal.jsonl. Plano: workflow/campanha-formal-etapa3-20261028.json. Liberação: workflow/liberacao-campanha-formal-etapa3-20261028.json.

Tabela agregada por condição, com média entre jobs, desvio entre jobs, coeficiente de variação, semi-amplitude relativa do IC95% e J necessário: manuscript/etapa3-formal/analise-final-20261030T0200Z/condicoes.csv.

Síntese da pergunta: manuscript/etapa3-formal/resposta/sintese-resposta.json, gerada por analysis/sintese_resposta.py. Cadernos de modelos: analysis/caderno-etapa3-modelos.Rmd. Mapa de auditoria: docs/TRILHA-DE-AUDITORIA.md.

Verificação de integridade dos dados: python3 scripts/verificar_dados_git.py . deve terminar com OK.

## 4. Estimandos e métodos

O estimando principal é a média entre jobs, com pesos iguais, das médias das 30 repetições de cada job, por condição e host. O IC é t de Student com J − 1 graus de liberdade, sobre as J médias de job. O estimando secundário é a média das medianas por job. Não se deve juntar as 30 × J observações como se fossem independentes: isso é pseudorreplicação.

Para comparar pageable com pinned, use a diferença pareada dentro de cada job, com o mesmo tamanho, direção e K. Para comparar H2D com D2H, faça o mesmo. Para múltiplas comparações, use Holm. Para o efeito de K, use a razão K64/K1 por job, com IC.

Para a forma da curva de custo, o modelo de referência é t = c0 + α·K + B/β, com c0 a latência fixa por chamada, α o custo por chamada adicional, β a vazão assintótica e n½ = (c0 + α)·β. Valide o modelo deixando um tamanho de fora. Isso já existe em analysis/validar_modelo_replicacao.py.

Histogramas e distribuições: mostre a distribuição entre jobs de cada condição, não só a média. Verifique deriva por ordem de job (correlação entre ordem e média) e dependência dentro do job (autocorrelação de lag 1).

Use R com readr, dplyr, tidyr e ggplot2 nos gráficos, como no restante do projeto. Gráficos em escala log no tamanho B. Mostre o IC em todos os pontos.

## 5. Resultados já obtidos (para conferir, não para copiar sem verificar)

Tempos da cópia pinned H2D, K = 1, média entre jobs, em milissegundos: a 64 KiB, entre 0,007 e 0,035 ms; a 1 MiB, entre 0,048 e 0,34 ms; a 16 MiB, entre 0,64 e 5,3 ms; a 256 MiB, entre 9,6 e 84 ms. Beagle é o mais lento (84 ms a 256 MiB) por causa do enlace Gen 2 x8. Draco3 vem em seguida (43 ms), limitado pela placa Gen 2 x16. Os demais ficam entre 9,6 e 37 ms.

Pinned passa a ser mais rápida que pageable a partir de 64 KiB em nove hosts, de 4 KiB no Lunaris e de 1 KiB no Sirius. A razão pageable/pinned a 256 MiB vai de 0,47 (Draco3) a 0,91 (Blaise).

O fracionamento K = 64 torna a cópia de 1 KiB de 30 a 59 vezes mais lenta. A 256 MiB, o efeito fica entre 1,01 e 1,06.

A razão D2H/H2D no modo pinned fica entre 0,80 e 1,06, segundo a síntese da resposta.

## 6. Ressalvas que precisam aparecer em qualquer conclusão

O Beagle tem o enlace negociado em Gen 2 x8, registrado no manifesto. O Draco3 usa placa Gen 2 x16. O Cidia não teve o enlace lido pelo sysfs; a causa provável é o endereço do barramento em maiúsculas, a verificar. O Lunaris tem pageable com K = 64 quatro vezes mais lenta a 256 MiB, sem explicação até agora. O Grace2 tem a GPU no nó NUMA 1 e a CPU de medição no nó 0; o efeito já foi medido no estudo de afinidade (dados/campanhas/numa-20261102). O numactl não está instalado em dez dos onze hosts. Os drivers e kernels variam entre hosts, então o efeito do hardware não se separa do efeito do software.

Não controlamos BIOS, clock da GPU nem posição NUMA. Os valores absolutos valem para cada host. As comparações valem para plataformas, não para fatores isolados.

## 7. Entregáveis esperados

Uma tabela por host com os tempos e a vazão em 64 KiB, 1 MiB, 16 MiB e 256 MiB, pinned e pageable, H2D e D2H, com IC95%. Uma figura de tempo contra tamanho, em escala log, por host, com pageable e pinned. Uma figura de vazão contra tamanho, com n½. Uma figura de K64/K1 por tamanho. Uma figura de histograma por host para as condições em que o IC é mais largo. Um texto de resposta que diga, para cada host, a partir de qual tamanho a transferência fica abaixo de um dado tempo, e o que falta medir para responder à decisão de usar a GPU.
