# Pedido de revisão ao Codex (03/12/2026)

Cole o bloco abaixo na sessão do Codex (skill `revisor-cmp223`). Ele junta tudo o que espera revisão. Os pedidos de
28/11 e 30/11 continuam válidos e estão incluídos aqui, para uma revisão só.

---

Revise a Etapa 3 do CMP223 no PCAD (`~/cmp223-etapa3`, branch `etapa3`). Alvo: o HEAD atual, que deve conter o
commit da cola gerada (03/12) e o build com o relógio nos 11 hosts. Siga `docs/regras/` e registre os achados em
`~/cmp223-revisao/ACHADOS.md`, no formato de sempre (R-NNN, evidência, regra, gravidade, correção, estado). Não edite a
entrega nem o Git compartilhado. Rode o R só por Slurm.

1. **Achados abertos R-017 a R-020.** Feche ou reabra cada um com evidência no HEAD atual:
   - R-017: as figuras do relatório são geradas pelo build; os PDFs estão em `report/`;
   - R-018: limitação das sementes antigas no caderno e na seção 4;
   - R-019: o pacote final (`scripts/empacotar_etapa3_final.sbatch`) leva plano, fontes e análise referidos;
   - R-020: `docs/regras/auditoria-eixos.md` atualizado em 03/12 com o mapa das figuras em uso.
2. **Modelo do experimento (item 42; commits 091c378, 992583e, 2f6f273).**
   - Confira `entrega-e3/R/modelo_final.R`: ANOVA em log t com poda pela fração da variação, modelo físico com custo por chamada pelo tamanho do pedaço (6 classes), validação nos jobs pares.
   - Confira a contagem do AIC e a rejeição do 2º regime de banda.
   - Confira a coerência com a seção 5.7, o resumo, M8, M9, o caderno 7b e o slide 5.
   - Detalhes: `docs/PEDIDO-REVISAO-CODEX-MODELO-20261130.md`.
3. **Auditoria de técnicas e ferramentas (item 43; commits 400932e, 3b53dde).**
   - `entrega-e3/R/projeto.R`: plano por `expand.grid`, sementes, permutações e sha256 do plano contra `CAMPANHA.json`.
   - `entrega-e3/R/relogio.R`, `workflow/relogio-host.sbatch` e `scripts/relogio_importar_sondas.py`: a sonda da campanha de outubro só entra para host sem medida nova.
   - Histogramas em fração das medidas.
   - `docs/AUDITORIA-TECNICAS-FERRAMENTAS-20261202.md`: cada técnica tem uso real?
4. **Item 44 (commits 9b724b5, 424e4ac, 74e7166 e os de 03/12 à noite).**
   - Corte do corpo para 15 páginas: material movido para o complementar, com referências cruzadas (`xr`) sem quebra.
   - Ferramentas iguais no README, na seção 8 e no slide 8.
   - Resíduos M1–M4 e M8 em PNG.
   - Pacote Moodle (`scripts/empacotar_moodle.sbatch`, limite de 13 MB).
   - Travas de marcas de revisão.
   - Os textos em `\rascunho{}` e `[REVISAR]` são rascunhos do construtor para o autor reescrever: revise só fatos e números, não o estilo.
5. **Cola da apresentação.** `scripts/gerar_cola.py` gera `entrega-e3/COLA-APRESENTACAO.md` a partir de `numeros.csv`. Confira 5 números quaisquer contra as tabelas de origem e os dois números marcados entre colchetes (B11 e B13 em `docs/ACHADOS-E3.md`).

Ao fim, escreva em `ACHADOS.md` o consolidado: o que fechou, o que abriu e o que bloqueia a entrega de 13/12.
