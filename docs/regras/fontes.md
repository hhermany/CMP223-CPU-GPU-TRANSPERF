# Fontes que valem como base

Só estas fontes sustentam regras e afirmações. Se algo não está aqui, nem nos dados, nem no Git, pergunta-se ao autor.

## Aulas e materiais do curso

| Aula | Assunto | Onde está |
|---|---|---|
| 13 | Metodologia em 2 fases (piloto, depois formal) | `docs/fontes/aulas/` (a preencher pelo autor) |
| 19 | Arte da apresentação de dados; checklist de bons gráficos | `docs/fontes/aulas/` |
| 20 (16/11) | Sumário de dados medidos: valor esperado, média, mediana, COV, SIQR, quantis | `docs/fontes/aulas/`; resumo em `docs/AULAS-16-18-NOV-2026.md` |
| 21 (18/11) | Comparar alternativas com IC; blocking pela diferença | idem |
| 22 (18/11) | Verificação das medidas; taxa de rejeição; roteiro do Jain em 9 passos | idem |
| 23 a 26 (23/11 a 07/12) | Regressão, diagnóstico, modelos lineares, fatorial com replicação | a preencher após cada aula |

- **Anotações do autor em cada aula:** `docs/fontes/anotacoes/`, um arquivo por aula, com o texto do autor.
- **Enunciado e critérios da Etapa 3:** `docs/fontes/enunciado/`.
- **Feedback e notas da Etapa 2:** `docs/FEEDBACK-ETAPA2-E-RUMO-ETAPA3.md`. As notas por critério estão em
  `pergunta-e-criterios.md`.
- **Livro-base:** Jain, *The Art of Computer Systems Performance Analysis* (1991).

## Dados e código (fonte de todo número)

- **Dados brutos:**
  - `dados/campanhas/formal-20261028/`: campanha 1, com SHA-256;
  - `~/cmp223-etapa3-runs/formal2-20261121/`: campanha 2.
- **Pipeline:** `entrega-e3/construir.sbatch` gera `entrega-e3/tabelas/`, `entrega-e3/figuras/` e
  `entrega-e3/caderno/`.
- **Ordem e controles de hardware:** `manuscript/etapa3-revisao-20261121/hardware-ordem-e-controles.csv`.

## O que não é fonte

- Conversas com agentes, resumos feitos por agentes sem conferência e documentos antigos de `docs/` que
  contradizem esta pasta.
- Números lembrados de memória, sem um arquivo que os gere.
