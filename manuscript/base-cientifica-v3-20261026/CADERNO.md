# Resultados preliminares v3: custo, efeitos e precisão

## Pergunta e unidade de análise

Como B, memória host, direção e K alteram o tempo até completar a cópia? São 15 jobs completos, 72,000 observações, 4 configurações. Os outros 7 ambientes continuam no escopo e têm evidência histórica v2 separada. N30 é intrajob; o IC usa as J médias de jobs com pesos iguais. Não houve exclusão de extremos, nova coleta ou mistura v2/v3.

## Código e resultados

O programa [validar_base_v3.py](../../analysis/validar_base_v3.py) verifica hashes, fonte, protocolo executado, grade completa em cada repetição, ordem 1–160 e seeds distintos por host. O intervalo abaixo usa médias de jobs:

```python
def interval(values):
    mean = statistics.mean(values)
    half = qt(.975, len(values)-1) * statistics.stdev(values) / math.sqrt(len(values))
    return mean, half
```

**ICs individuais exploratórios, condicionais a médias de jobs independentes/estáveis e modelo distributivo apropriado.** Não são cobertura simultânea, prova de independência ou aprovação da campanha final. Diferenças são pareadas por job; não tratamos as memórias como duas amostras independentes.

## Tempo e banda

Cidia foi escolhida por possuir o maior J completo v3, sem seleção por velocidade. A fonte das curvas é [conditions.csv](conditions.csv); as demais configurações também estão nessa tabela. B usa valores numéricos e escala log; as curvas não constituem modelo preditivo validado.

![Latência por B, memória, direção e K](latencia-cidia.png)

![Banda derivada da média de latência](banda-cidia.png)

A banda apresentada é B dividido pela média de latência, em GB/s decimais. Não é a média das taxas individuais. Seus limites são a transformação inversa dos limites positivos do IC da latência; não acrescenta evidência independente.

### Interação volume × memória em H2D/K1, Cidia J8/N30

| B | Pageable (ms) | Pinned (ms) | Pinned − pageable (ms), IC95% pareado individual |
|---|---:|---:|---|
| 1 KiB | 0.005286733 | 0.005810950 | 0.000524217 [0.000376980; 0.000671453] |
| 256 MiB | 58.041663346 | 36.826356442 | -21.215306904 [-21.375680367; -21.054933441] |

Para 256MiB/pinned/H2D/K1, B/média(T)=7.289GB/s. Os snapshots pós-execução da GPU usada indicam referência codificada de 15.754GB/s; η_context=46.27%. O BusID é associado à GPU efetivamente medida, não ao índice0 da consulta. O denominador não inclui overhead do protocolo PCIe e não foi observado durante cada janela. Essa razão contextual não é utilização física, nem isola gargalo do barramento. Se as referências não forem todas elegíveis e iguais no conjunto de jobs, a tabela deixa a razão sem valor.

Nas condições mostradas, a diferença média muda de sinal com B. Isso sustenta estudar B×M e impede resumir o resultado como benefício universal de pinned. Os endpoints foram selecionados para ilustração depois da coleta; todos os 800 contrastes exploratórios permanecem em [contrasts.csv](contrasts.csv). Não se declara confirmação familiar de todas as comparações.

## Precisão e alcance

| Configuração | J | Condições com h_rel ≤5%, de 160 | Maior h_rel | Pinned com menor média, de 80 | K>1 mais lento, de 120 |
|---|---:|---:|---:|---:|---:|
| cidia | 8 | 160 | 4.52% | 62 | 120 |
| draco3 | 2 | 64 | 189.64% | 62 | 120 |
| saude | 2 | 72 | 63.27% | 62 | 120 |
| sirius | 3 | 136 | 21.47% | 80 | 117 |

As duas últimas colunas são contagens descritivas, sem teste simultâneo. Cidia alcançou a meta condicional observada em todas as condições; isso não muda a parada do piloto ou fecha o host para a final. J2/J3 deixam enorme incerteza sobre dispersão. As janelas de início por host constam de validation.json e jobs.csv; a curta sessão Cidia não representa todos os dias, ambientes ou fabricantes.

## Distribuição e ordem

![Distribuição, ECDF e sequência preservando extremos](diagnostico-cidia.png)

O diagnóstico usa 1 KiB/pageable/D2H/K1, a pior precisão da Cidia no recorte anterior. A seleção é posterior à coleta. O histograma agrega 240 janelas dos 8 jobs para descrição, com massa por classe e bins FD/Sturges, sem convertê-las em 240 réplicas externas. A sequência mostra o primeiro job e o de maior CV interno dessa condição. A repetição é uma posição na grade intercalada, sem supor intervalos temporais iguais.

O job833274 conserva uma janela de 37.311 µs nessa condição, com mínimo6.689 µs; a razão últimas10/primeiras10 é 0.686. Uma observação extrema pode alterar esse diagnóstico; isso não demonstra aquecimento insuficiente nem autoriza removê-la. Correlações e razões de sequência de todas as condições/jobs estão em [sequence.csv](sequence.csv). Diagnósticos descritivos e amostras pequenas não certificam iid, normalidade ou equilíbrio térmico.

## Amostragem: decisão e limites

A sensibilidade dos prefixos dos mesmos 8 jobs Cidia projeta os J máximos: N1 → J1487; N5 → J129; N10 → J38; N20 → J13; N30 → J8. São projeções pontuais condicionais, não campanhas independentes ou demonstração de ótimo. Prefixos mudam quantidade e posição na sequência ao mesmo tempo; não serão usados para selecionar somente observações convenientes. O [plano](../../workflow/plano-amostragem-v3-revisado-20261026.json) mantém N30 no piloto e separa a escolha de N/J da campanha formal. Nenhum job foi liberado por este caderno.

## Inconsistência documental encontrada

15 manifestos contêm o rótulo v2 em fixed_condition.timed_operation. O protocolo executado foi identificado pelo stderr v3, fonte preservada/hash e result.json. O coletor foi corrigido para ler os metadados do binário executado em coletas futuras. Brutos e manifestos históricos não foram reescritos.

## Reprodução

Dependências: Python, NumPy e Matplotlib nas versões registradas em validation.json; quantis em dimensionar_v3.py. Extrair o arquivo v3-presentation-20261026T2206Z.tar.gz em destino novo, depois executar (substituir INPUTS/OUT por diretórios):

```sh
python3 analysis/validar_base_v3.py --inputs INPUTS --out OUT
```

Esta é reexecução analítica, sem GPU/Slurm; não repete fisicamente o experimento. As tabelas e figuras são geradas das medições reais por APIs. Interpretação humana final permanece pendente.
