# Entrega da Etapa 3: checklist

Prazo: Moodle até 13/12/2026. Apresentação: 14 ou 16/12, 10 minutos, 6 a 8 slides.

Tudo o que vai para a entrega fica nesta pasta. Tudo o que é de dados é gerado por um comando:

`sbatch entrega-e3/construir.sbatch [dir-campanha]`

Um item só ganha ✔ quando a peça final existe nesta pasta e foi conferida. Não vale ter só um texto sobre ela.

| # | Peça | Arquivo | Estado |
|---|---|---|---|
| 1 | Gráfico central: ranking dos 11 hosts, tempo desde zero, IC95%, ordem de hardware | `figuras/F1-ranking-pinned-H2D-K1.pdf` (+ atlas `figuras/A1-ranking-todas-condicoes.pdf`) | ✔ campanha 28/10 · refazer com campanha 2 |
| 2 | Tabelas do ambiente: hosts do pior para o melhor enlace + fatores controlados/observados/não controlados | `tabelas/tabela-hosts.tex`, `tabelas/tabela-fatores.tex` | ✔ campanha 28/10 · refazer com campanha 2 |
| 3 | Média ou mediana (Aula 20): histogramas + 3 critérios + decisão | `figuras/F2-histogramas-media-mediana.pdf`, `tabelas/decisao-media-mediana.tex` | ✔ campanha 28/10 · falta o parágrafo do Henrique |
| 4 | Causa das distribuições bimodais | — | pendente |
| 5 | Ficha de cada host: latência 1 KiB, vazão 256 MiB, modelo t = c0 + α·K + B/β e ganho do pinned por blocking | `tabelas/ficha-hosts.tex` | ✔ campanha 28/10 · revisar o modelo após as aulas 23-30/11 |
| 6 | Precisão por host só com jobs aprovados (meta ±5%) | `tabelas/precisao-por-host.csv` | ✔ campanha 28/10 · refazer com campanha 2 |
| 7 | Verificação das medidas (gráficos V1-V4, taxa de rejeição) | `dados/<campanha>/verificacao-*.png` → copiar as escolhidas para `figuras/` | ✔ campanha 28/10 · campanha 2 rodando |
| 8 | Caderno final Rmd (código + interpretação do Henrique) | — | pendente |
| 9 | Relatório ACM | `report/` → PDF aqui | pendente |
| 10 | Slides (8): take away no 1º e no último, workflow, hosts, resultado, média e verificação, ficha, dificuldades | `slides/CMP223-E3-GrupoH-apresentacao.pptx` (+ .pdf), gerados por `node entrega-e3/slides/gerar_slides.js` | ✔ campanha 28/10 · regerar com campanha 2 · ensaiar |
| 11 | Pacote .tgz final conferido numa cópia limpa | — | pendente |
