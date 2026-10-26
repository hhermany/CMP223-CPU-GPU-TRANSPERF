# Caderno: apresentação dos dados suplementares N30

## Pergunta e método

Como volume, memória, direção e fracionamento se associam à latência, e o que a distribuição/ordem revela sobre a média? Coorte explicitamente restrita aos onze jobs suplementares N30; 52.800 medições e 1.760 condições/job. Cada plataforma tem J=1 nesta coorte. Nenhum agrupamento com a base principal, exclusão de extremos, imputação ou ajuste de dados.

A janela é completion-sync-v2. Cinco pares de warm-up H2D/D2H de B inteiro ficam fora do CSV; a checagem H2D histórica pode mascarar cópia omitida pelo pré-preenchimento. Os dados conservam essa limitação. Diferenças entre plataformas não isolam fabricante/geração, CPU, driver ou topologia.

## Código e transformação

A API Matplotlib recebe valores calculados dos CSVs hashados. Cada histograma soma probabilidades igual a 1. Classes Sturges e Freedman–Diaconis (FD), limites completos e ECDF permitem avaliar sensibilidade; cada painel informa classes com menos de cinco observações, conforme alerta da Aula 19. Regras automáticas podem gerar classes demais ou caudas com apenas um ponto: esses histogramas são diagnósticos de sensibilidade, inadequados para afirmar a forma populacional. Priorizar a ECDF neste caso. o lag usa observações sucessivas da mesma condição, intercaladas com outras condições.

```python
def histogram(x, method):
    """Massa empírica por classe: soma 1; não densidade nem contagem bruta."""
    edges = np.histogram_bin_edges(x, bins=method)
    counts, _ = np.histogram(x, bins=edges)
    probabilities = counts / len(x)
    if counts.sum() != len(x) or not np.isclose(probabilities.sum(), 1):
        raise ValueError("Histograma perdeu observações")
    return edges, counts, probabilities

```

As curvas mostram média aritmética e mínimo–máximo empírico por condição, sem IC entre jobs. Linhas apenas ligam níveis medidos, sem interpolação validada; quatro curvas/painel e escalas iguais dentro de cada plataforma. Os CSVs incluem desvio, quartis e lag descritivo para todas as 1.760 condições/job; a seleção de figuras não apaga essas linhas.

```python
def summarize(meta, key, group):
    x = np.array([r["elapsed_ms"] for r in group])
    mean = statistics.mean(x)
    sd = statistics.stdev(x)
    lag = (float(np.corrcoef(x[:-1], x[1:])[0, 1])
           if np.std(x[:-1]) > 0 and np.std(x[1:]) > 0 else None)
    return dict(node=meta["node"], job_id=meta["job_id"], campaign=meta["campaign"],
                cohort=COHORT, **dict(zip(FACTORS, key)), N=len(x), J=1,
                mean_ms=mean, sd_ms=sd, median_ms=statistics.median(x),
                q25_ms=float(np.quantile(x, .25)), q75_ms=float(np.quantile(x, .75)),
                min_ms=float(min(x)), max_ms=float(max(x)), cv=sd / mean,
                lag1_descriptive=lag,
                late_early_mean_ratio=statistics.mean(x[15:]) / statistics.mean(x[:15]),
                measured_window_GBps=key[0] * len(x) / (sum(x) * 1e6))

```

## Resultados e interpretação

O maior CV de cada campanha foi selecionado depois de observar os dados, para diagnóstico. Ele não representa uma condição típica nem um teste confirmatório; não se conclui multimodalidade por um único histograma.

### beagle — job 833006

B=4096 bytes, pinned, D2H, K=4; N=30, J=1. Média 0.0360068 ms, mediana 0.032096 ms, desvio 0.0129925 ms, CV 0.361, mínimo 0.031242 ms, máximo 0.089006 ms. O contraste entre média, mediana e cauda deve acompanhar qualquer resumo desta condição. A sequência e o lag descrevem a ordem observada; não identificam causa nem demonstram independência.

![Distribuição beagle](beagle-distribuicao.png)

![Sequência e lag beagle](beagle-sequencia.png)

![Fatorial beagle](beagle-latencia.png)

### blaise — job 833016

B=65536 bytes, pinned, H2D, K=4; N=30, J=1. Média 0.05357 ms, mediana 0.049116 ms, desvio 0.0213944 ms, CV 0.399, mínimo 0.046797 ms, máximo 0.165632 ms. O contraste entre média, mediana e cauda deve acompanhar qualquer resumo desta condição. A sequência e o lag descrevem a ordem observada; não identificam causa nem demonstram independência.

![Distribuição blaise](blaise-distribuicao.png)

![Sequência e lag blaise](blaise-sequencia.png)

![Fatorial blaise](blaise-latencia.png)

### cidia — job 833002

B=16384 bytes, pageable, D2H, K=1; N=30, J=1. Média 0.0127522 ms, mediana 0.012484 ms, desvio 0.00281089 ms, CV 0.22, mínimo 0.011072 ms, máximo 0.026921 ms. O contraste entre média, mediana e cauda deve acompanhar qualquer resumo desta condição. A sequência e o lag descrevem a ordem observada; não identificam causa nem demonstram independência.

![Distribuição cidia](cidia-distribuicao.png)

![Sequência e lag cidia](cidia-sequencia.png)

![Fatorial cidia](cidia-latencia.png)

### draco3 — job 833207

B=65536 bytes, pageable, H2D, K=4; N=30, J=1. Média 0.0825968 ms, mediana 0.065392 ms, desvio 0.0979341 ms, CV 1.19, mínimo 0.059131 ms, máximo 0.600964 ms. O contraste entre média, mediana e cauda deve acompanhar qualquer resumo desta condição. A sequência e o lag descrevem a ordem observada; não identificam causa nem demonstram independência.

![Distribuição draco3](draco3-distribuicao.png)

![Sequência e lag draco3](draco3-sequencia.png)

![Fatorial draco3](draco3-latencia.png)

### grace2 — job 833061

B=262144 bytes, pinned, D2H, K=4; N=30, J=1. Média 0.0487939 ms, mediana 0.0351345 ms, desvio 0.0707528 ms, CV 1.45, mínimo 0.033598 ms, máximo 0.423279 ms. O contraste entre média, mediana e cauda deve acompanhar qualquer resumo desta condição. A sequência e o lag descrevem a ordem observada; não identificam causa nem demonstram independência.

![Distribuição grace2](grace2-distribuicao.png)

![Sequência e lag grace2](grace2-sequencia.png)

![Fatorial grace2](grace2-latencia.png)

### hype5 — job 833048

B=4096 bytes, pinned, H2D, K=16; N=30, J=1. Média 0.153055 ms, mediana 0.14263 ms, desvio 0.068603 ms, CV 0.448, mínimo 0.123637 ms, máximo 0.513941 ms. O contraste entre média, mediana e cauda deve acompanhar qualquer resumo desta condição. A sequência e o lag descrevem a ordem observada; não identificam causa nem demonstram independência.

![Distribuição hype5](hype5-distribuicao.png)

![Sequência e lag hype5](hype5-sequencia.png)

![Fatorial hype5](hype5-latencia.png)

### lunaris — job 833013

B=262144 bytes, pinned, D2H, K=1; N=30, J=1. Média 0.026267 ms, mediana 0.022267 ms, desvio 0.0156373 ms, CV 0.595, mínimo 0.018705 ms, máximo 0.088797 ms. O contraste entre média, mediana e cauda deve acompanhar qualquer resumo desta condição. A sequência e o lag descrevem a ordem observada; não identificam causa nem demonstram independência.

![Distribuição lunaris](lunaris-distribuicao.png)

![Sequência e lag lunaris](lunaris-sequencia.png)

![Fatorial lunaris](lunaris-latencia.png)

### poti2 — job 833023

B=1048576 bytes, pinned, D2H, K=16; N=30, J=1. Média 0.0955103 ms, mediana 0.0922895 ms, desvio 0.0170316 ms, CV 0.178, mínimo 0.091407 ms, máximo 0.18564 ms. O contraste entre média, mediana e cauda deve acompanhar qualquer resumo desta condição. A sequência e o lag descrevem a ordem observada; não identificam causa nem demonstram independência.

![Distribuição poti2](poti2-distribuicao.png)

![Sequência e lag poti2](poti2-sequencia.png)

![Fatorial poti2](poti2-latencia.png)

### saude — job 833018

B=1024 bytes, pageable, H2D, K=4; N=30, J=1. Média 0.0241012 ms, mediana 0.020203 ms, desvio 0.0213904 ms, CV 0.888, mínimo 0.019757 ms, máximo 0.137341 ms. O contraste entre média, mediana e cauda deve acompanhar qualquer resumo desta condição. A sequência e o lag descrevem a ordem observada; não identificam causa nem demonstram independência.

![Distribuição saude](saude-distribuicao.png)

![Sequência e lag saude](saude-sequencia.png)

![Fatorial saude](saude-latencia.png)

### sirius — job 833004

B=4194304 bytes, pinned, H2D, K=64; N=30, J=1. Média 0.933392 ms, mediana 0.793305 ms, desvio 0.793025 ms, CV 0.85, mínimo 0.707853 ms, máximo 5.12555 ms. O contraste entre média, mediana e cauda deve acompanhar qualquer resumo desta condição. A sequência e o lag descrevem a ordem observada; não identificam causa nem demonstram independência.

![Distribuição sirius](sirius-distribuicao.png)

![Sequência e lag sirius](sirius-sequencia.png)

![Fatorial sirius](sirius-latencia.png)

### tupi4 — job 833110

B=4096 bytes, pageable, D2H, K=1; N=30, J=1. Média 0.0066018 ms, mediana 0.0063635 ms, desvio 0.00120493 ms, CV 0.183, mínimo 0.006085 ms, máximo 0.012927 ms. O contraste entre média, mediana e cauda deve acompanhar qualquer resumo desta condição. A sequência e o lag descrevem a ordem observada; não identificam causa nem demonstram independência.

![Distribuição tupi4](tupi4-distribuicao.png)

![Sequência e lag tupi4](tupi4-sequencia.png)

![Fatorial tupi4](tupi4-latencia.png)

## Decisão e próximo experimento

Esta execução completa a transformação computacional desta coorte e demonstra gráficos a partir de medições reais. Ela não determina N/J formal nem valida a estação térmica. A próxima decisão científica é a comparabilidade semântica das versões e a unidade de repetição; não é reiniciar um orçamento fixo de jobs. O critério de término da parcial permite apresentar estes limites e o progresso observado.

## Reexecução

```sh
python3 analysis/apresentacao_dados.py --inputs CAMINHO/inputs --out DESTINO_NOVO
```

Extrair o arquivo versionado de 38 campanhas em destino novo. O programa usa apenas os onze jobs da coorte declarada, verifica hashes/cobertura e registra versões/hash da análise em provenance.json. A validação humana e a apresentação pelo autor permanecem pendentes.
