# Apresentação da Etapa 2

`CMP223-Etapa2-Parcial.pptx` contém **9 slides**, organizados para uma exposição de aproximadamente 12 minutos. A apresentação cobre objeto, desenho e métrica, proveniência e escopo de reprodutibilidade, resultados principais, calibração suplementar, limites, estado da Etapa 3 e transparência de IA. Os slides 3 e 4 condensam vários parâmetros e evidências; as notas guardam qualificações e detalhes que não cabem na fala curta.

## Conteúdo e dados

**Correção de cobertura:** a proposta da Etapa 1 lista 11 configurações host/GPU e 9 modelos nomeados. O primeiro bloco da calibração tem 10 hosts e repete modelos; não deve ser descrito como 10 ou 11 modelos. A campanha final deve usar um host por GPU física distinta. O coletor de Sirius não confirma o SKU: se sua GPU for diferente da RX 7900 XT de Lunaris, a matriz terá um modelo adicional. O plano antigo de dez blocos em onze hosts está supersedido; a auditoria cruzada documenta a decisão e a situação por modelo.

- Slides 2–3: pergunta; fatores B/M/D/K, 160 condições, ordem e seed, cinco warm-ups excluídos; janela de tempo e banda efetiva decimal observada pelo host.
- Slide 4: inventário PCAD, base principal e proveniência; diferencia verificações numéricas anteriores de uma reexecução analítica feita em uma única campanha Tupi4.
- Slide 5: H2D e D2H em uma figura comum, B=256 MiB/K=1, seis nós J=3/N=30; médias descritivas com peso igual por job e sem intervalos de confiança.
- Slide 6: gráfico da calibração suplementar: mediana da razão de banda `pinned/pageable` por volume e direção. Cada ponto resume 40 contrastes no nível de host (dez configurações × quatro valores de K); há modelos repetidos e Sirius não tem SKU confirmado. Os jobs são compartilhados, J=1 por host e não há intervalo entre jobs. H2D muda de razão mediana abaixo de 1 até 64 KiB para acima de 1 a partir de 256 KiB; D2H fica acima de 1 nos dez volumes. São 48.000 tempos, fora da base principal. A tabela por host e a auditoria de integridade continuam no manuscrito e no caderno.
- Slide 7: falha operacional preservada e diagnóstico exploratório selecionado em Poti2, sem interpretação causal.
- Slide 8: resultados parciais da Etapa 2, significado de N/J, precisão observada e limites da calibração.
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

O script preserva a identidade visual e a fonte numérica, atualiza caches OOXML, gera a figura combinada H2D/D2H, gera o gráfico de interação da calibração e reorganiza os nove slides. As figuras exportadas são PNG para compatibilidade com Keynote e PowerPoint; os textos e valores da tabela do manuscrito permanecem editáveis no próprio documento.

## Verificação registrada

A suíte em `scripts/test_apresentacao_etapa2.py` valida a ordem e contagem de slides, dados e texto científico, vínculo das figuras, descrição de escopo, notas e declaração de IA. A versão tem nove slides ativos para 12 minutos. A tela de status explica que N=30 são repetições por condição dentro do job (4.800 tempos/job), enquanto J=1 significa um job por host na calibração; a proposta antiga 10×11 está supersedida. O gráfico principal mostra uma condição dos seis nós com J=3/N=30; o gráfico suplementar mostra como o contraste varia com B e direção. Ambos são descritivos e sem intervalos de confiança. A palavra “reprodutibilidade” foi qualificada como “reexecução analítica parcial”, e “GPURAM” foi corrigido para “GPU”. Inspecionar visualmente todos os nove slides da versão reconstruída; o grupo deve revisar as notas e ensaiar. Esta apresentação corresponde à entrega parcial da Etapa 2; não afirma campanha formal concluída.
