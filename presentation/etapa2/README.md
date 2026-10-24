# Apresentação da Etapa 2 — versão inicial

Criada em 23/10/2026. Doze slides editáveis, com notas de fala e fontes nas notas.

Atualização: modelo adaptado aos layouts, elementos e logo do PowerPoint efetivamente entregue na Etapa 1, confirmado pelo pacote baixado do Moodle com hash idêntico ao arquivo fornecido. Fundo cinza, identidade vermelha/preta, título e rodapés preservados. Todos os slides adaptados renderizados e inspecionados. `adaptar-modelo-etapa1.js` registra a adaptação no editor; requer `refText` contendo `references/template-etapa1.json`. `criacao-slides.js` é a versão inicial anterior ao ajuste de modelo, não o visual atual.

Os valores dos gráficos atuais são lidos do CSV por `scripts/preparar_dados_slides.py` e registrados com hash em `dados-graficos.json`. São barras descritivas do recorte selecionado, sem intervalos de confiança; não usá-las sozinhas como inferência. A comparação de variabilidade permanece nas análises entre jobs.

Artefato no chat: `artifact_rOmW3krwel6MCRq4vfSfk0geuA66FstH`.

Resultados principais apresentados: três jobs de poti2 e três de lunaris, 30 repetições por condição e job. As barras usam B=256 MiB, K=1 e média entre jobs de ΣB/ΣT. H2D é o foco; D2H é complementar. Resultados do Cidia ainda não incorporados aos gráficos.

Os 12 slides foram inspecionados visualmente. Gráficos são editáveis; valores devem continuar ligados aos CSVs e à definição do estimador. Esta é uma versão preliminar para revisão do autor, não uma entrega final aprovada.

Sequência: pergunta; desenho; medição; ambientes; H2D; D2H; anomalias; N/J; reprodução; dificuldades; próximos passos, precedidos da abertura.

Antes de entregar: atualizar o estado das plataformas e dos pilotos, inserir resultados revisados, ajustar a duração ao tempo oficial e ensaiar a apresentação. Revisão humana e interpretação pelo autor permanecem necessárias.

O arquivo `criacao-slides.js` preserva o código inicial usado no editor. Não o executar sobre uma apresentação não vazia. As notas detalhadas estão no artefato editável.
