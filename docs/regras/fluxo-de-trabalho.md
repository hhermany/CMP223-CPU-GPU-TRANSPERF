# Fluxo de trabalho: construção, revisão e decisão

Três papéis separados. Nenhum papel revisa o próprio trabalho.

| Papel | Faz | Escreve em | Não escreve em |
|---|---|---|---|
| **Construção** | Scripts, figuras, tabelas, relatório, caderno, comando de reprodução e campanhas no PCAD | `entrega-e3/`, `report/`, `analysis/`, `scripts/`, `workflow/`, Git | Registro de revisão |
| **Revisão** | Audita cada peça marcada "pronta para revisão" contra estas regras, os dados e as aulas | Registro de revisão (fora do Git, ver abaixo) | `entrega-e3/`, `report/`, scripts e campanhas |
| **Decisão (autor)** | Decide as escolhas abertas; reescreve com as próprias palavras a interpretação, a conclusão e as recomendações (rascunhos marcados do construtor); ensaia; envia ao Moodle | Seus parágrafos; respostas às perguntas de decisão | — |

## Ciclo de uma peça

1. Quem constrói termina a peça, gera pelo `construir.sbatch` e marca no `entrega-e3/CHECKLIST.md`: **pronta para
   revisão**, com o commit.
2. Quem revisa registra os achados numerados no registro de revisão. Cada achado tem:
   - **ID** (R-001, R-002, ...) e a **peça** (arquivo e página ou figura);
   - **evidência** (número, arquivo, linha ou página);
   - **regra violada** (de `graficos-e-estatistica.md`, `slides.md` ou uma aula);
   - **gravidade**: bloqueia (erro de número, de regra ou de método), importante (clareza, base não declarada)
     ou menor;
   - **correção sugerida**.
3. Quem constrói corrige ou responde com dados por que não corrige, e cita o ID no commit.
4. Quem revisa confere e fecha o achado. Só então a peça ganha ✔ no checklist.
5. Escolhas que mudam o resultado ou o texto do autor viram **pergunta de decisão**: curta, com a recomendação, e
   vão para o autor. Nenhum agente decide no lugar dele.

**Registro de revisão:** pasta `~/cmp223-revisao/` no PCAD, fora do repositório. O arquivo principal é
`ACHADOS.md`, uma linha por achado, com estado aberto/corrigido/fechado. Ele não entra na entrega.

## Proibido

- Apagar dados, jobs, versões ou trabalho anterior, ou reescrever o que funciona sem um achado que justifique.
- Afirmar número ou causa sem fonte. Escrever "empate" quando a diferença só não foi detectada.
- Usar razão no eixo, eixo que não começa em zero ou barras de desvio padrão.
- Criar identidade visual nova para os slides.
- Deixar texto de interpretação, conclusão ou recomendação do construtor sem marca (`\rascunho{}` ou `[REVISAR]`): desde 03/12 o construtor redige, mas a versão final é do autor.
- Rodar benchmark no nó de acesso, enviar ao Moodle ou escrever ao professor.
- Usar a mesma sessão de terminal que outro agente está usando, ou mexer em arquivos que outro agente está editando.
- Pôr credenciais em arquivos, em chat ou em commits.
- Incluir nos commits linhas de coautoria ou de sessão de agentes.

## Entrega de cada sessão de trabalho

Ao terminar, a sessão deixa:

- o checklist atualizado;
- uma entrada no caderno datado, quando houver decisão ou resultado novo;
- uma resposta curta ao autor, dizendo o que ficou pronto, o que falta e o próximo passo.

## Material das aulas: nunca pedir de novo ao Henrique

Todo o material do curso já foi entregue pelo autor e está no PCAD, em `~/cmp223-fontes/`:
- slides e textos das aulas, os links das aulas 14 a 19 (Data Science in a Box, com GitHub e YouTube);
- as anotações de aula do autor, o enunciado, as notas e o feedback.

O índice é `~/cmp223-fontes/INDICE.md` (cópia em `docs/fontes/INDICE.md`). Antes de qualquer pergunta sobre uma aula,
procurar ali. Se faltar algo, dizer qual arquivo falta, nunca pedir "o material".
