# Trilha de auditoria da Etapa 3: de cada conclusão até o dado bruto

O enunciado pede que toda conclusão seja "passível de auditoria via cadernos de anotação que registram desde projetos
experimentais até análise de dados". Para cada conclusão do relatório e dos slides, a tabela diz onde estão o plano, os
dados, o script, a tabela de resultado, a figura e a seção do caderno. Os caminhos são relativos à raiz do repositório.
Todos os scripts rodam em `sbatch entrega-e3/construir.sbatch`. A versão da Etapa 2 desta trilha está em
`docs/historico/TRILHA-DE-AUDITORIA-etapa2.md`.

## A cadeia comum

| Elo | Onde está | Como conferir |
|---|---|---|
| Plano registrado antes da coleta | `workflow/campanha3-etapa3-20261122.json` | o build confere o sha256 contra `dados/campanhas/campanha3-20261122/CAMPANHA.json` (`PLANO_SHA_OK` no log) |
| Projeto do experimento, gerado por código | `entrega-e3/R/projeto.R` → `entrega-e3/tabelas/projeto-*.csv` | sementes e permutações conferidas contra o realizado (`PROJETO_OK`) |
| Dados brutos de cada job | `dados/campanhas/campanha3-20261122/` (`.tar.gz` + `.sha256` + registro) | `python3 scripts/verificar_dados_git.py .` |
| Verificação de cada job (regras R1/R2) | `analysis/verificar_campanha.py` → `entrega-e3/dados/campanha3-20261122/` (gerado pelo build, fora do Git) | `docs/regras/verificacao-dos-jobs.md`; `tests/verificacao/testar_verificacao.py` |
| Números do texto | `entrega-e3/R/numeros.R` → `entrega-e3/tabelas/numeros.csv` → `report/tabelas/e3/numeros.tex` | o build falha se faltar macro ou se houver número digitado (`AUDITORIA_NUMEROS_OK`) |
| Caderno | `entrega-e3/caderno/caderno-e3.Rmd` → `.html` | renderizado no build (`CADERNO_OK`) |

## Conclusão por conclusão

| Conclusão (relatório; slide) | Script | Tabela | Figura | Caderno |
|---|---|---|---|---|
| O host mais rápido depende do tamanho da cópia (5.1 e 5.2; slides 1 e 4) | `entrega-e3/R/sumarios.R` | `ranking-host-condicao.csv`, `lideres.csv`, `decisoes-ranking.csv` | F10, A10 | §4 |
| O 1º se distingue do 2º, ou a diferença não foi detectada (Welch + Holm) (5.1; c1) | `entrega-e3/R/sumarios.R` | `decisoes-ranking.csv` | — | §4 |
| Jobs reprovados, taxa de rejeição e meta de ±5% (4a; slide 3) | `analysis/verificar_campanha.py`, `entrega-e3/R/robustez.R` | `precisao-por-host.csv`, `precisao-falhas.csv`, `robustez-*.csv` | figuras de verificação por job | §2 |
| Média como estimativa, mediana ao lado (5.1; c1) | `entrega-e3/R/histogramas.R` | `decisao-media-mediana.csv` | F2, F2z, F2c | §3 |
| Variabilidade de cada média (COV, SIQR) (c1) | `entrega-e3/R/dispersao.R` | `dispersao-*.csv`, `tabela-dispersao.tex` | F3 | §5 |
| Dois picos: cópia anterior, entre jobs, deriva (5.1; c1) | `entrega-e3/R/picos.R` | `picos-*.csv` | P1, P2 | §5b |
| Pinned compensa nas cópias grandes; pageable ganha nas pequenas (5.4; slide 6) | `entrega-e3/R/contrastes.R` | `contraste-memoria.csv` | G1a, G1b | §6b |
| Dividir uma cópia pequena em K chamadas custa caro (5.5; slide 6) | `entrega-e3/R/contrastes.R`, `entrega-e3/R/custo_por_pedaco.R` | `contraste-granularidade.csv`, `custo-por-pedaco*.csv` | G3a, G4 | §6b, §7a |
| Direção: a diferença depende do host (5.6; c1) | `entrega-e3/R/contrastes.R` | `contraste-direcao.csv` | G2b | §6b |
| Throughput pelo tamanho e saturação (5.3) | `entrega-e3/R/banda.R` | `ranking-host-condicao.csv` | F5, F6 | §4b |
| O modelo do experimento: custo fixo + custo de cada chamada pelo tamanho do pedaço + bytes/banda, validado fora do ajuste (5.7; slide 5) | `entrega-e3/R/modelo.R`, `entrega-e3/R/modelo_final.R` | `modelo-final-*.csv`, `modelo-*.csv` | M1–M9 | §7a, §7b |
| Afinidade NUMA (3; c1) | `analysis/numa_diferencas.py` (dados em `dados/campanhas/numa-20261102/`) | `numa-diferencas*.csv` | — | §6c |
| O relógio não pesa na medida (3) | `entrega-e3/R/relogio.R` (dados em `dados/diagnosticos/relogio-20261202/`) | `relogio-*.csv` | — | — |
| O aquecimento não muda o líder (c1) | `entrega-e3/R/aquecimento.R` | `aquecimento-*.csv`, `decisao-aquecimento.csv` | F4 | §5 |
| A "configuração média" não representa host real (c1) | `entrega-e3/R/configuracao_media.R` | `configuracao-media*.csv` | — | §6 |
| A campanha de 28/10 e a final dão o mesmo quadro (c1) | `entrega-e3/R/complementares.R` | `complementares-valores.csv` | — | — |

As tabelas ficam em `entrega-e3/tabelas/` e as figuras em `entrega-e3/figuras/`; as que o relatório usa são copiadas para
`report/figuras/e3/` e `report/tabelas/e3/`. Achados com evidência e decisão: `docs/ACHADOS-E3.md`. Decisões datadas:
`docs/CADERNO-ETAPA3-PILOTO-P20.md`.
