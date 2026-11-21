# Fontes que valem como base

Só estas fontes sustentam regras e afirmações. Se algo não está aqui, nem nos dados, nem no Git, pergunta-se ao autor.

## Aulas e materiais do curso

O material completo fica em `~/cmp223-fontes/` no PCAD (fora do Git), com cópia em texto de cada PDF em `texto/`.
O índice está em `docs/fontes/INDICE.md`: correspondência entre aula, encontro e arquivo, e anotações do autor.

- **Enunciado (`Projeto.pdf`):** requisitos das três etapas, critérios e pesos, template ACM, reprodutibilidade,
  declaração de uso de IA e entrega.
- **Cronograma:** encontros 23 a 25 (23/11 a 30/11) sobre regressão e modelos lineares; apresentação final em
  14 ou 16/12.
- **Anotações do autor:** uma por aula, em `~/cmp223-fontes/original/Anotacoes/`.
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
