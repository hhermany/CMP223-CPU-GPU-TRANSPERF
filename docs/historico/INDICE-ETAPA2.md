# Índice da Etapa 2 (com a Etapa 3 antecipada) — 30/10/2026

Entrada normativa: [../PROJETO.json](../PROJETO.json). Documentos anteriores a 27/10 são históricos e não têm precedência sobre este índice ([HISTORICO-E-ESTADO-ATUAL.md](HISTORICO-E-ESTADO-ATUAL.md)).

## Apresentar

- [Apresentação da Etapa 2](../presentation/etapa2/CMP223-Etapa2-Entrega.pptx): 10 slides, ≈ 9 min 30 s, com notas de fala e fontes por slide. Gerador: `scripts/montar_etapa2_entrega.py`.
- [Manuscrito parcial](../manuscript/etapa2-parcial.md), seção 12 para o piloto e a campanha formal.
- [Guia de defesa](GUIA-DEFESA-ETAPA2.md).

## Decisões e método

- [Decisão da campanha formal](DECISAO-CAMPANHA-FORMAL-ETAPA3.md): N = 30, J conservador por host, média principal e mediana por job secundária, fundamentação nas aulas.
- [Caderno da Etapa 3](CADERNO-ETAPA3-PILOTO-P20.md): todas as decisões e resultados datados, inclusive erratas.
- [Fundamentação da amostragem](FUNDAMENTACAO-AMOSTRAGEM.md), [comparativo das etapas](COMPARATIVO-ETAPAS-1-2-3.md), [rubrica](MATRIZ-REQUISITOS-ETAPA2.md), [aulas](SINCRONIZACAO-AULAS-2026-10-26.md), [uso de IA](uso-de-ia.md).

## Planos registrados antes de cada coleta

| Campanha | Plano | Jobs | Resultado |
|---|---|---:|---|
| Piloto P20 | `workflow/piloto-v3-p20-20261027.json` | 220 | J e N necessários por host |
| Confirmação N = 100 (Cidia) | `workflow/confirmacao-cidia-n100-j10-20261027.json` | 1 | Encerrada por tempo; premissa de custo errada (errata) |
| Teste de SIGTERM | `workflow/teste-sigterm-lunaris-20261028.json` | 2 | Registro de tempo esgotado corrigido e testado |
| Confirmação Lunaris | `workflow/confirmacao-lunaris-n30-j28-20261028.json` | 28 | 159/160 condições na meta |
| Campanha formal | `workflow/campanha-formal-etapa3-20261028.json` | 442 | 1.750/1.760 na meta pela média |

## Resultados e análises

- Piloto: `manuscript/etapa3-piloto-p20/analise-final-20261028/` (`analysis/piloto_p20.py`, `analysis/piloto_p20_mediana.py`, `analysis/piloto_p20_custo_n.py`).
- [Caderno literário da campanha formal](../manuscript/etapa3-formal/caderno/caderno-etapa3-formal.html), gerado de `analysis/caderno-etapa3-formal.Rmd` por `workflow/caderno-etapa3-formal.sbatch` (RMarkdown no pack Guix 832008).
- Campanha formal: `manuscript/etapa3-formal/analise-final-20261030T0200Z/`; efeitos em `manuscript/etapa3-formal/efeitos-20261030/` (`analysis/efeitos_formal.R`, R/ggplot2 no pack Guix 832008).
- Figuras dos slides: `presentation/etapa2/figuras/`, com os CSVs de dados e os logs Slurm.
- Base histórica v2 e lote v3 de 26/10: `reproducibility/evidence-archives/`, `manuscript/base-cientifica-v3-20261026/`, `manuscript/apresentacao-dados-20261026/`.

## Dados brutos por job

Ficam no PCAD (`~/cmp223-etapa3-piloto-runs/` e `~/cmp223-etapa3-runs/`), um `.tar.gz` por job com `.sha256`. Os registros `registro-*.jsonl` versionados nas pastas de análise identificam cada pacote pelo SHA256.

## Consultar a execução (no PCAD)

`python3 <snapshot>/scripts/estado_piloto_v3.py --root <snapshot>` mostra o estado por host. Todas as campanhas acima estão concluídas.
