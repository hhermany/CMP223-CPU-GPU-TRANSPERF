# Regras para agentes (Etapa 3, vigentes desde 21/11/2026; atualizadas em 03/12/2026)

**Antes de qualquer ação, ler `docs/regras/README.md` e os arquivos que ele indica.** Eles valem sobre qualquer outro
documento. O que valia nas Etapas 1 e 2 está em `docs/historico/AGENTS-etapas-1-2.md`, só como registro.

- **Estado do trabalho:** só `entrega-e3/CHECKLIST.md`. Histórico datado: `docs/CADERNO-ETAPA3-PILOTO-P20.md`.
- **Papéis:** o Claude constrói, o Codex revisa e o Henrique decide (`docs/regras/fluxo-de-trabalho.md`). Quem revisa
  não edita `entrega-e3/`, `report/`, scripts nem campanhas: registra os achados em `~/cmp223-revisao/ACHADOS.md`, fora
  do repositório (skill `.agents/skills/revisor-cmp223/`). Pedido de revisão vigente: `docs/PEDIDO-REVISAO-CODEX-20261203.md`.
- **Regras de gráficos e de estatística:** `docs/regras/graficos-e-estatistica.md`. Slides: `docs/regras/slides.md`, seção "Travas fixas" (título e pergunta da E2 palavra por palavra, um deck só, 6 a 8 slides, sem receita de texto de IA); `python3 scripts/conferir_slides.py` tem de dar `SLIDES_CONFERIDOS_OK` antes de entregar o deck.
- **Números:** todo número vem de `sbatch entrega-e3/construir.sbatch` (`entrega-e3/tabelas/numeros.csv`); nada é
  digitado à mão no relatório, nos slides nem na cola.
- **Textos de interpretação:** desde 03/12, o construtor redige e marca (`\rascunho{}` no relatório, `[REVISAR]` no
  caderno); o Henrique reescreve com as próprias palavras. O pacote final não sai com marcas.
- **Nada some:** dados, jobs reprovados e versões anteriores não são apagados; o histórico vai para `historico/` ou
  `docs/historico/`.
- **Execução:** R e benchmark só via Slurm, nunca no nó de acesso; push só a partir do PCAD, sem force.
