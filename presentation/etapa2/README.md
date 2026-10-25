# Apresentação da Etapa 2

`CMP223-Etapa2-Parcial.pptx` contém **9 slides**, organizados para uma exposição de aproximadamente 12 minutos. A apresentação cobre objeto, desenho e métrica, proveniência e escopo de reprodutibilidade, resultados principais, calibração suplementar, limites, estado da Etapa 3 e transparência de IA. Os slides 3 e 4 condensam vários parâmetros e evidências; as notas guardam qualificações e detalhes que não cabem na fala curta.

## Conteúdo e dados

- Slides 2–3: pergunta; fatores B/M/D/K, 160 condições, ordem e seed, cinco warm-ups excluídos; janela de tempo e banda efetiva decimal observada pelo host.
- Slide 4: inventário PCAD, base principal e proveniência; diferencia verificações numéricas anteriores de uma reexecução analítica feita em uma única campanha Tupi4.
- Slide 5: H2D e D2H em uma figura comum, B=256 MiB/K=1, seis nós J=3/N=30; médias descritivas com peso igual por job e sem intervalos de confiança.
- Slide 6: tabela da calibração suplementar de dez nós (J=1/N=30, 48.000 tempos e 800 contrastes pareados ao longo de B/D/K), fora da base principal e sem inferência entre jobs. H2D pós-check passou no nível dos dez jobs; o CSV preserva `NOT_DIRECTLY_CHECKED` por linha.
- Slide 7: falha operacional preservada e diagnóstico exploratório selecionado em Poti2, sem interpretação causal.
- Slide 8: o que está pronto e o que falta para a Etapa 3.
- Slide 9: declaração de uso de IA e responsabilidade dos integrantes.

## Significado e limite de reprodutibilidade

A Aula 13 orienta documentar automaticamente desenho/coleta e tornar a análise posterior reexecutável, ligando dados, transformações, tabelas/figuras e interpretação. O projeto tem rastreabilidade forte e verificações numéricas independentes. Slurm 833139 também reexecutou `analysis/etapa2.R` e renderizou `analysis/etapa2.Rmd` no Guix/R fixado para **uma campanha Tupi4**, gerando HTML e duas figuras. Isso é reprodutibilidade computacional parcial: não repete as medições físicas, não faz uma nova réplica independente e não executa todo o estudo de ponta a ponta. O job/escopo, ambientes, inputs, outputs, avisos e hashes estão em `manuscript/evidence/rmarkdown-render-20261025-job833139/` e `docs/REPRODUTIBILIDADE-ETAPA2.md`.

## Roteiro de 12 minutos

`roteiro-etapa2-20261024.md` contém a distribuição de tempo por slide e o foco de cada fala. A média é cerca de 1 min 20 s por slide, com mais tempo para desenho, resultados e calibração. Não é necessário ler cada número da tabela: destacar a condição, dizer que é exploratória/J=1 e encaminhar as demais células ao manuscrito.

## Reconstrução

`CMP223-Etapa2-fonte.pptx` é o deck editável de origem. Para atualizar os dados, gere `dados-graficos.json` a partir da tabela entre jobs e depois execute:

```sh
python3 scripts/atualizar_apresentacao_etapa2.py \
  presentation/etapa2/CMP223-Etapa2-fonte.pptx \
  /tmp/CMP223-Etapa2-Parcial-reconstruida.pptx \
  --data presentation/etapa2/dados-graficos.json
```

O script preserva a identidade visual e a fonte numérica, atualiza caches OOXML, gera a figura combinada H2D/D2H, insere a tabela da calibração e reorganiza os nove slides. As figuras exportadas são PNG para compatibilidade com Keynote e PowerPoint; a tabela é formada por caixas editáveis.

## Verificação registrada

A suíte em `scripts/test_apresentacao_etapa2.py` valida a ordem e contagem de slides, dados e texto científico, relação/hash das figuras, tabela de dez nós, notas e declaração de IA. A versão final foi aberta e os nove slides foram inspecionados individualmente no Keynote. Gráfico, tabela, texto do protocolo, proveniência, abertura, limites, próximos passos e transparência de IA cabem sem cortes. A palavra “reprodutibilidade” foi qualificada como “reexecução analítica parcial”, e “GPURAM” foi corrigido para “GPU”. O grupo ainda precisa revisar as notas e ensaiar. Esta apresentação é parcial; a campanha formal e o envio ao Moodle permanecem pendentes.
