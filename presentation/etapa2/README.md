# Apresentação da Etapa 2 — versão inicial

Criada em 23/10/2026. Doze slides editáveis, com notas de fala e fontes nas notas.

Atualização: modelo adaptado aos layouts, elementos e logo do PowerPoint efetivamente entregue na Etapa 1, confirmado pelo pacote baixado do Moodle com hash idêntico ao arquivo fornecido. Fundo cinza, identidade vermelha/preta, título e rodapés preservados. Todos os slides adaptados renderizados e inspecionados. `adaptar-modelo-etapa1.js` registra a adaptação no editor; requer `refText` contendo `references/template-etapa1.json`. `criacao-slides.js` é a versão inicial anterior ao ajuste de modelo, não o visual atual.

`dados-graficos.json` foi regenerado de `manuscript/scientific-review-20261024/entre-jobs/between-job-summary.csv`, com hash da fonte, seis plataformas com J=3, N=30, B=256 MiB e K=1. As barras são descritivas, sem intervalos de confiança; diferenças entre plataformas também refletem CPU, GPU, PCIe, driver e sistema operacional. Beagle e Blaise ficam fora desse gráfico porque J=1 não estima variabilidade entre jobs.

Artefato no chat: `artifact_rOmW3krwel6MCRq4vfSfk0geuA66FstH`.

O arquivo PowerPoint ainda contém os gráficos antigos de Poti2 e Lunaris; ele não reflete os dados atuais de seis plataformas e não deve ser usado como apresentação atualizada. A revisão do deck precisa substituir os gráficos, atualizar o estado da calibração e incluir a declaração de IA exigida pelo Projeto.pdf.

Os 12 slides foram inspecionados visualmente na versão inicial. Gráficos são editáveis; valores devem continuar ligados aos CSVs e à definição do estimador. Esta é uma versão preliminar para revisão do autor, não uma entrega final aprovada.

O conteúdo planejado para a revisão do deck está em `roteiro-etapa2-20261024.md`: cobertura, medição, gráficos H2D/D2H de seis plataformas, precisão, modelos, dificuldades, reprodutibilidade, calibração e declaração de IA. O roteiro não substitui a edição e inspeção visual do PPTX.

Antes de entregar: atualizar o estado das plataformas e dos pilotos, inserir resultados revisados, ajustar a duração ao tempo oficial e ensaiar a apresentação. Revisão humana e interpretação pelo autor permanecem necessárias.

O arquivo `criacao-slides.js` preserva o código inicial usado no editor. Não o executar sobre uma apresentação não vazia. As notas detalhadas estão no artefato editável.
