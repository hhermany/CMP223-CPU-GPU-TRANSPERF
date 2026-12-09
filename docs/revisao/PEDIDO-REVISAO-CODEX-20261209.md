# Pedido de revisão ao Codex: texto novo do relatório (09/12/2026)

Commit de referência: a2e93ad (ramo etapa3) e seguintes. Papel: revisor independente; registrar achados em
`~/cmp223-revisao/ACHADOS.md` com ID novo (R-043 em diante) e fechar R-039 a R-042 se resolvidos.

O que mudou (regras do autor de 09/12): o relatório não tem mais limite de páginas; foi reescrito para ser conciso,
legível e completo; figuras e tabelas voltaram do complementar ao corpo; nova seção Aprendizados; seção de
reprodutibilidade sem depender de link; pacote do Moodle refeito (`scripts/empacotar_moodle.sbatch`).

Conferir, nesta ordem:
1. **Coerência do modelo:** resumo, introdução (contribuição iii e H4), 5.2, 5.7 (Equação `eq:modelo`), discussão e
   conclusões usam o modelo final (v5); o modelo de 3 parâmetros só aparece como primeiro passo e no $n_{1/2}$.
2. **Toda afirmação tem base** (campanha, jobs aprovados ou todos) e todo número é macro de `numeros.tex`
   (`python3 scripts/auditar_numeros_digitados.py . --estrito`).
3. **H4 nas conclusões:** "resistiu, mas só depois de refinada" está sustentada pelos números citados?
4. **Aprendizados (07a):** cada item é verdadeiro e tem evidência no caderno datado.
5. **Reprodutibilidade (08):** o que o texto diz que o pacote contém está, de fato, no .tgz do ensaio.
6. **Pacote:** rodar `sbatch scripts/empacotar_moodle.sbatch`; conferir tamanho ≤ 15,5 MiB, LEIA-ME sem link
   como evidência, bundle clonável com as datas, manifesto dos dados brutos e citações sem ausência injustificada.
7. **Complementar:** referências cruzadas (R- e C-) resolvem; nada ficou órfão com a volta das figuras ao corpo.
