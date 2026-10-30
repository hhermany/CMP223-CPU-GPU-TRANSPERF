# Continuar o CMP223 sem reiniciar o trabalho — 30/10/2026

**Branch vigente: `etapa3`** (contém a Etapa 2 e a Etapa 3 antecipada). Ler, nesta ordem: [README.md](README.md), [docs/INDICE-ETAPA2.md](docs/INDICE-ETAPA2.md) e o fim de [docs/CADERNO-ETAPA3-PILOTO-P20.md](docs/CADERNO-ETAPA3-PILOTO-P20.md). `PROJETO.json` aponta os arquivos ativos.

## Estado

- Piloto P20, confirmação no Lunaris e campanha formal (442 jobs) concluídos; nenhuma falha na formal.
- A retenção de submissões de `workflow/revisao-metodo-v3.json` foi superada: o plano revisto foi implantado e a campanha formal foi autorizada pelo autor em 28/10 (`workflow/liberacao-campanha-formal-etapa3-20261028.json`).
- A apresentação da Etapa 2 já mostra a campanha formal. O PDF é exportado pelo autor.

## Pendências

1. Etapa 2: pacote `.tgz` validado (a reexecução antiga exige `matplotlib`, ausente no PCAD) e decisão sobre incluir os dados brutos por job (~314 MB); revisão, ensaio e envio ao Moodle pelo autor até 08/11/2026.
2. Etapa 3: modelos por regime de B, investigação do job 833832 do Lunaris e relatório final ACM.

## Regras que continuam valendo

Não rodar benchmark no frontend do PCAD; usar Slurm. Registrar plano e previsão no Git antes de qualquer coleta. Não remover jobs nem observações. Envio ao Moodle e comunicação externa só com pedido específico do autor. O push para o GitHub é feito a partir do PCAD com a chave dedicada.

Histórico das passagens anteriores (Codex, 26/10): [HANDOFF-PARA-CLAUDE.md](HANDOFF-PARA-CLAUDE.md) e [docs/HISTORICO-E-ESTADO-ATUAL.md](docs/HISTORICO-E-ESTADO-ATUAL.md).
