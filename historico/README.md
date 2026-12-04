# Arquivos soltos das Etapas 1 e 2 e decks descartados

Movidos da raiz e de `entrega-e3/` em 03/12/2026 por `scripts/reorganizar_historico_20261203.py` (lista em
`scripts/mapa-historico-20261203.txt`), sem apagar nada:

- `analisa_piloto_*.py`, `pcie_sweep.slurm`, `pcie_sweep_results/`: testes de setembro (Etapa 1);
- `PROJETO.json`, `HANDOFF-PARA-CLAUDE.md`: estado e passagem das Etapas 1 e 2 para os agentes;
- `presentation-etapa3-novembro/`: deck intermediário de novembro (`scripts/montar_deck_etapa3.py`);
- `slides-rejeitados-20261121/`: o deck de 21/11 rejeitado pelo autor (identidade visual diferente da E2).

## Reprodutor da Etapa 2

A Etapa 3 se reproduz com `sbatch entrega-e3/construir.sbatch`. O reprodutor da Etapa 2 continua no repositório:
`sbatch scripts/reconstruir_resultados.sbatch` (requer o pack Guix 832008 extraído; ver `reproducibility/README.md`).
Numa cópia limpa do commit, ele apaga as saídas comparadas e confere a integridade dos dados brutos. Depois refaz o
piloto, as médias por job, os cadernos RMarkdown da E2, as tabelas, as figuras e o deck, e classifica cada arquivo
contra o Git. Os relatórios de cada execução ficam em `reproducibility/reconstrucao/`.
