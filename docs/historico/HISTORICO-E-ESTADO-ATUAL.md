# Estado atual e registros históricos

`historico/PROJETO.json` é o contrato de entrada para quem clona ou assume o projeto. Ele aponta para o escopo, código prospectivo, plano, slides, reexecução e empacotador atuais. `CONTINUAR-AQUI.md` explica o andamento; `workflow/entrega-etapa2.json` registra a candidata, sem afirmar revisão humana. Consultas Slurm são snapshots datados, nunca inferidas de um handover.

## Fontes preservadas e precedência

| Fonte | Uso |
|---|---|
| PDF/PPTX entregues e hashes do escopo | Compromisso da Etapa 1; originais imutáveis. |
| `historico/PROJETO.json` + escopo + plano/estado atuais | Continuidade e execução desta cópia. |
| `benchmark/v3/` | Instrumento prospectivo com verificador corrigido e validação própria. |
| `benchmark/` fora de v3, fontes congeladas e coortes v2 | Interpretação/reexecução histórica; não promover tempos a v3. |
| `workflow/historico/` | Snakefile/config anteriores, preservados para explicar a divergência. Não são entrada corrente. |
| Documentos datados, handovers, recibos e decks anteriores | Evidência daquele momento/build. Não atualizam fila, quantidade de jobs ou decisões automaticamente. |

O novo `workflow/config.yaml` é JSON válido em YAML, derivado do escopo e conferido pelo verificador. Contém as onze plataformas atuais e não transporta N legado pinned/K1. O Snakefile atual delega à conferência e reexecução correntes; a rota antiga foi arquivada. Decisões formais continuam exigindo plano/protocolo/amostra e hash próprios.

## Assumir sem se perder

1. Conferir branch, HEAD e `git status`; preservar mudanças alheias.
2. Ler `historico/PROJETO.json`, `CONTINUAR-AQUI.md` e o estado apontado.
3. Executar `python3 scripts/verificar_estado_projeto.py --require-clean`.
4. Reexecutar com o comando do README num destino novo. Nenhum benchmark é disparado por essa conferência.
5. Para hardware, usar a fonte/plano/commit definidos e Slurm; identificar campanha pelo ID e hash, nunca pelo arquivo mais recente.

Dados são imutáveis. Não foi apagado histórico para produzir uma árvore limpa. Um recibo posterior pode registrar o pacote de um commit anterior; o hash identifica precisamente o que foi avaliado. A escrita no GitHub usa a branch de continuidade e o repositório dedicado do PCAD; os checkouts antigos do VS Code e do PCAD não são atualizados por cima.
