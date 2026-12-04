# Regras da Etapa 3 (vigentes a partir de 21/11/2026)

Quem for trabalhar neste projeto, pessoa ou agente, lê esta pasta inteira **antes de qualquer ação**. Tudo o que
contradiz esta pasta perde. Documentos antigos em `docs/` são histórico.

Ordem de leitura:

0. `norte-etapa2.md`: o ponto de partida é a E2 entregue e as notas dela; a E3 corrige essa entrega, não cria outra.
1. `pergunta-e-criterios.md`: o que o trabalho responde e como será avaliado.
2. `graficos-e-estatistica.md`: regras fixas das aulas e do feedback para todo número, tabela e gráfico.
3. `slides.md`: identidade visual e roteiro da apresentação final.
4. `fluxo-de-trabalho.md`: papéis (construção, revisão, decisão), ciclo de revisão e proibições.
5. `fontes.md`: as únicas fontes que valem como base.
6. `coleta-e-controle.md`: regras de coleta, controle da plataforma, registro e checagem do workload (aulas 1 a 13,
   anotações do autor, feedback do professor).
7. `mapa-fontes.md`: cada arquivo do material do curso e a regra em que ele virou.
8. `auditoria-eixos.md`: cada figura, os dois eixos, se começa em zero e a justificativa da única exceção.
9. `verificacao-dos-jobs.md`: como cada job é aprovado ou reprovado (regras R1/R2, sem IA e sem olho), reposição,
   reprodução da decisão e os testes que provam que funciona.
10. `desenho-e-comparacoes.md`: o fatorial (160 condições × 11 hosts × J jobs × 30 repetições), o que é comparado com o
    quê, e por que bastam poucos gráficos.

Estado do trabalho: **só** `entrega-e3/CHECKLIST.md`. Histórico datado de decisões: `docs/CADERNO-ETAPA3-PILOTO-P20.md`.

## Regras que valem para tudo

- **Nada sem fonte.** Toda afirmação de resultado aponta para um arquivo de dados ou de tabela gerado pelo
  pipeline. Toda regra de método aponta para uma aula ou para o feedback (`fontes.md`). Sem fonte, não se afirma:
  pergunta-se ao autor.
- **Nada some.** Dados, jobs reprovados, versões anteriores e o trabalho já feito não são apagados nem
  desconstruídos. Uma peça só é refeita quando um problema registrado justifica; o resto continua como está.
- **Peça pronta é a peça final na pasta `entrega-e3/` ou `report/`**, gerada por `sbatch entrega-e3/construir.sbatch`.
  Texto descrevendo o que será feito não conta como pronto.
- **Pronto = revisado.** Só ganha ✔ no checklist o que passou pela revisão (`fluxo-de-trabalho.md`).
- **A interpretação final é do autor.** Os parágrafos de interpretação, a conclusão e as recomendações são do
  Henrique (critério LIT: "interpretação humana"). Desde 03/12, a pedido dele, o construtor redige esses textos,
  coesos e concisos, marcados (`\rascunho{}` no relatório, `[REVISAR]` no caderno), e o Henrique os reescreve com as
  próprias palavras. O pacote final não sai com marcas (`scripts/empacotar_etapa3_final.sbatch`).
- **Respostas ao autor:** em português, curtas e diretas. Primeiro o resultado, depois o próximo passo.
- **Prazo:** Moodle até 13/12/2026, 23:59 (envio feito pelo autor). Apresentação em 14 ou 16/12.
