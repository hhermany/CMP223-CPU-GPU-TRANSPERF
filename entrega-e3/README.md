# CMP223 — Etapa 3, Grupo H (Henrique Hermany)

**Pergunta:** qual host do PCAD copia mais rápido entre RAM e GPU, em cada uma das 160 condições de tamanho (B),
memória do host (M), direção (D) e número de chamadas (K)? Ela vem da pergunta da proposta (Etapa 1), que pede como
o custo da transferência varia com B, M, K e D.

## Onde está cada coisa

| O quê | Arquivo |
|---|---|
| Relatório (ACM) | `../report/relatorio.pdf` (fontes em `../report/`) |
| Caderno com código, resultados e interpretação | `caderno/caderno-e3.html` (fonte `caderno/caderno-e3.Rmd`) |
| Slides da apresentação | `slides/` |
| Figuras e tabelas | `figuras/`, `tabelas/` |
| Dados brutos de cada job, com SHA-256 | `../dados/campanhas/formal-20261028/` |
| Código do benchmark e do workload | `../benchmark/`, `../scripts/`, `../workflow/` |

## Como refazer tudo a partir dos dados brutos

Na raiz do repositório, no PCAD:

```
sbatch entrega-e3/construir.sbatch dados/campanhas/formal-20261028
```

O comando roda a verificação das medidas, os sumários, o ranking, as tabelas, as figuras e o caderno. O R roda num
ambiente Guix fixado e é executado via Slurm, nunca no nó de acesso. Para conferir que uma cópia limpa do Git
reproduz as mesmas tabelas:

```
sbatch entrega-e3/testar-copia-limpa.sbatch
```

## Método em uma linha

- Fatorial de 160 condições com 30 repetições por condição em cada job, em ordem sorteada.
- J jobs por host, de 12 a 115, dimensionado num piloto para IC95% de até ±5% da média.
- O job é a unidade estatística.
- Cada job passa por uma verificação das medidas (tendência, dependência, deriva entre jobs; Aulas 20 a 22).
- Jobs reprovados ficam guardados e não entram na estimativa principal.
