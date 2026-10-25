# Apresentação da Etapa 2

O arquivo `CMP223-Etapa2-Parcial.pptx` tem 14 slides e preserva a identidade visual do deck da Etapa 1. A versão revisada corrige afirmações de cobertura e N/J, atualiza os gráficos da base principal, apresenta a calibração em uma tabela própria depois desses gráficos e inclui a declaração de uso de IA exigida pelo `Projeto.pdf` (slide 14 e notas).

A comparação com a entrega original está documentada em `docs/CONTINUIDADE-ETAPA1-ETAPA2.md`. O deck mantém formato 16:9, fundo cinza em gradiente, títulos de seção vermelhos, rodapé vermelho e logo. O conteúdo acrescenta resultados observados, limites de `N/J`, diagnóstico e calibração. A fonte de trabalho é o deck versionado no Git atual; o `.tgz` da Etapa 1 serve como referência histórica.

## Dados e estimandos dos gráficos

`dados-graficos.json` é gerado por `scripts/preparar_dados_slides.py` a partir de `manuscript/scientific-review-20261024/entre-jobs/between-job-summary.csv`. O hash da fonte está no próprio JSON. Os slides 6 e 7 mostram H2D e D2H para Cidia, Hype5, Lunaris, Poti2, Saude e Sirius, na condição B=256 MiB e K=1. Para exibição consistente no Keynote e PowerPoint, as figuras são PNGs; os caches numéricos dos gráficos OOXML também são atualizados, e `dados-graficos.json` permanece a fonte legível dos valores.

Cada valor é a média, com peso igual entre jobs, de ΣB/ΣT por job. Cada plataforma tem J=3 jobs e N=30 por condição. As barras são descritivas e não têm intervalos de confiança. As diferenças entre nós incluem CPU, GPU, PCIe, driver, sistema e topologia; não isolam efeito causal de um componente. Beagle e Blaise não entram nesses gráficos porque J=1 na base revisada e não estima variabilidade entre jobs.

O slide 8 mostra a condição de calibração B=256 MiB/K=1 nos oito nós auditados, com pageable/pinned para H2D e D2H. Cada número é ΣB/ΣT em um job, sem média entre jobs. Os 8 pacotes têm 38.400 linhas no total, N=30 em 160 condições por nó; cinco warm-ups por condição foram descartados antes da gravação dos CSVs. São tentativas medidas reais, mas ainda exploratórias: J=1, revisão descritiva por IA concluída, confirmação humana pendente e exclusão explícita da base de 20 jobs/89.600 medidas. Os oito comandos terminaram com retorno 0 e `benchmark_status=PASS`, sem `verification=FAIL`; o código fixa um `memcmp` pós-H2D que aborta o processo em caso de divergência. A auditoria classifica esse resultado como PASS por job em 8/8, mantendo `NOT_DIRECTLY_CHECKED` no campo CSV por linha, gravado antes da checagem. Em B=256 MiB/K=1, pinned > pageable nos oito jobs; no conjunto dos volumes, a mediana varia com B e D. Tudo é descritivo, sem efeito causal ou conclusão geral. A tabela foi criada com formas de texto editáveis no PowerPoint/Keynote. Hashes, dados e explicação estão em `manuscript/evidence/calibration-20261024/` e `manuscript/etapa2-parcial.md`.

## Conteúdo metodológico

- Slides 2–4: pergunta, fatores B/M/D/K, fatorial de 160 condições, janela de medição e definição de banda efetiva observada pelo host.
- Slides 5–7: cobertura técnica versus base revisada e comparação descritiva H2D/D2H.
- Slide 8: dados suplementares da calibração, com warm-ups separados, J/N e status de revisão explícitos.
- Slide 9: caso de Poti2 com erro de validação por bloco para os modelos com/sem volume anterior; caso pós-piloto sem conclusão causal.
- Slides 10–13: N/J e precisão, proveniência/reprodução, dificuldades e próximos passos da Etapa 2.
- Slide 14: ferramentas atuais e históricas, autonomia, dados, método/critério de uso, conferência computacional, artefatos assistidos e revisão humana pendente.

## Construção e verificação

O deck-fonte editável de 12 slides está preservado em `CMP223-Etapa2-fonte.pptx`. Para recalcular os dados dos gráficos, executar `python3 scripts/preparar_dados_slides.py <CSV> <JSON>`. Para reconstruir a apresentação revisada a partir da fonte e do JSON, executar:

```sh
python3 scripts/atualizar_apresentacao_etapa2.py \
  presentation/etapa2/CMP223-Etapa2-fonte.pptx \
  /tmp/CMP223-Etapa2-Parcial-reconstruida.pptx \
  --data presentation/etapa2/dados-graficos.json
```

O script preserva layouts, cores e imagens; atualiza textos e caches numéricos, renderiza os gráficos PNG com Matplotlib 3.9.4, insere a declaração de IA e adiciona a tabela da calibração após os gráficos principais. Os temas usam Arial para evitar substituição de fontes no Keynote. A suíte completa tem 25 testes e passou em 25/10/2026; verifica a reconstrução a partir da fonte, dados e caches numéricos, ordem dos slides, valores da tabela, imagens PNG, conteúdo das notas, pós-check H2D e cobertura das posições aleatorizadas. A versão atualizada foi aberta no Keynote e todos os 14 slides foram conferidos visualmente; gráficos, tabela de calibração (slide 8), diagnóstico de Poti2 (slide 9), progresso/pendências (slide 13) e declaração de IA (slide 14) cabem e permanecem legíveis. O autor ainda deve revisar interpretação, ênfase e notas e ensaiar.

Para reconstruir os gráficos, instalar as versões listadas em `requirements-deck.txt` e executar o script de atualização acima. Os gráficos da base principal são imagens para compatibilidade de renderização no Keynote; para editá-los, alterar a fonte tabular e regenerar `dados-graficos.json` e o deck. A tabela de calibração é composta de formas nativas editáveis.

Esta apresentação continua parcial. A revisão humana do autor, a aprovação científica da campanha formal e o envio ao Moodle permanecem pendentes.
