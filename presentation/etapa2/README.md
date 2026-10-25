# Apresentação da Etapa 2

O arquivo `CMP223-Etapa2-Parcial.pptx` tem 13 slides e preserva a identidade visual do deck da Etapa 1. A versão revisada corrige afirmações de cobertura e N/J, substitui os gráficos antigos, registra o estado da calibração e adiciona a declaração de uso de IA exigida pelo `Projeto.pdf` (slide 13 e notas).

A comparação com a entrega original está documentada em `docs/CONTINUIDADE-ETAPA1-ETAPA2.md`. O deck mantém formato 16:9, fundo cinza em gradiente, títulos de seção vermelhos, rodapé vermelho e logo. O conteúdo acrescenta resultados observados, limites de `N/J`, diagnóstico e calibração. A fonte de trabalho é o deck versionado no Git atual; o `.tgz` da Etapa 1 serve como referência histórica.

## Dados e estimandos dos gráficos

`dados-graficos.json` é gerado por `scripts/preparar_dados_slides.py` a partir de `manuscript/scientific-review-20261024/entre-jobs/between-job-summary.csv`. O hash da fonte está no próprio JSON. Os slides 6 e 7 mostram H2D e D2H para Cidia, Hype5, Lunaris, Poti2, Saude e Sirius, na condição B=256 MiB e K=1. Para exibição consistente no Keynote e PowerPoint, as figuras são PNGs; os caches numéricos dos gráficos OOXML também são atualizados, e `dados-graficos.json` permanece a fonte legível dos valores.

Cada valor é a média, com peso igual entre jobs, de ΣB/ΣT por job. Cada plataforma tem J=3 jobs e N=30 por condição. As barras são descritivas e não têm intervalos de confiança. As diferenças entre nós incluem CPU, GPU, PCIe, driver, sistema e topologia; não isolam efeito causal de um componente. Beagle e Blaise não entram nesses gráficos porque J=1 na base revisada e não estima variabilidade entre jobs. A calibração iniciada depois permanece separada.

## Conteúdo metodológico

- Slides 2–4: pergunta, fatores B/M/D/K, fatorial de 160 condições, janela de medição e definição de banda efetiva observada pelo host.
- Slides 5–7: cobertura técnica versus base revisada e comparação descritiva H2D/D2H.
- Slides 8–11: diagnóstico de distribuição, N/J, reprodutibilidade, dificuldades e limites dos controles.
- Slide 12: precisão observada e próximos passos da calibração.
- Slide 13: ferramentas atuais e históricas, autonomia, dados, método/critério de uso, conferência computacional, artefatos assistidos e revisão humana pendente.

## Construção e verificação

O deck-fonte editável de 12 slides está preservado em `CMP223-Etapa2-fonte.pptx`. Para recalcular os dados dos gráficos, executar `python3 scripts/preparar_dados_slides.py <CSV> <JSON>`. Para reconstruir a apresentação revisada a partir da fonte e do JSON, executar:

```sh
python3 scripts/atualizar_apresentacao_etapa2.py \
  presentation/etapa2/CMP223-Etapa2-fonte.pptx \
  /tmp/CMP223-Etapa2-Parcial-reconstruida.pptx \
  --data presentation/etapa2/dados-graficos.json
```

O script preserva layouts, cores e imagens; atualiza textos e caches numéricos, renderiza os gráficos PNG com Matplotlib 3.9.4, duplica o layout/notas do último slide e insere a declaração completa como slide 13. Os temas usam Arial para evitar substituição de fontes no Keynote. Os testes verificam a reconstrução a partir da fonte, os dados/cache numéricos, as imagens PNG no deck entregue e o conteúdo da declaração. Os 13 slides foram inspecionados visualmente no Keynote; os gráficos 6–7 e o texto 13 foram conferidos em detalhe. O autor ainda deve revisar a interpretação, a ênfase e as notas e ensaiar.

Para reconstruir os gráficos, instalar as versões listadas em `requirements-deck.txt` e executar o script de atualização acima. A figura é uma imagem; para editar os dados, alterar a fonte tabular e regenerar `dados-graficos.json` e o deck.

Esta apresentação continua parcial. A revisão humana do autor, a aprovação científica da campanha formal e o envio ao Moodle permanecem pendentes.
