# Apresentação da Etapa 2

O arquivo `CMP223-Etapa2-Parcial.pptx` tem 14 slides e preserva a identidade visual do deck da Etapa 1. A versão revisada corrige afirmações de cobertura e N/J, atualiza os gráficos da base principal, apresenta a calibração de nove nós em uma tabela própria depois desses gráficos e inclui a declaração de uso de IA exigida pelo `Projeto.pdf` (slide 14 e notas).

A comparação com a entrega original está documentada em `docs/CONTINUIDADE-ETAPA1-ETAPA2.md`. O deck mantém formato 16:9, fundo cinza em gradiente, títulos de seção vermelhos, rodapé vermelho e logo. O conteúdo acrescenta resultados observados, limites de `N/J`, diagnóstico e calibração. A fonte de trabalho é o deck versionado no Git atual; o `.tgz` da Etapa 1 serve como referência histórica.

## Dados e estimandos dos gráficos

`dados-graficos.json` é gerado por `scripts/preparar_dados_slides.py` a partir de `manuscript/scientific-review-20261024/entre-jobs/between-job-summary.csv`. O hash da fonte está no próprio JSON. Os slides 6 e 7 mostram H2D e D2H para Cidia, Hype5, Lunaris, Poti2, Saude e Sirius, na condição B=256 MiB e K=1. Para exibição consistente no Keynote e PowerPoint, as figuras são PNGs; os caches numéricos dos gráficos OOXML também são atualizados, e `dados-graficos.json` permanece a fonte legível dos valores.

Cada valor é a média, com peso igual entre jobs, de ΣB/ΣT por job. Cada plataforma tem J=3 jobs e N=30 por condição. As barras são descritivas e não têm intervalos de confiança. As diferenças entre nós incluem CPU, GPU, PCIe, driver, sistema e topologia; não isolam efeito causal de um componente. Beagle e Blaise não entram nesses gráficos porque J=1 na base revisada e não estima variabilidade entre jobs.

O slide 8 mostra a condição de calibração B=256 MiB/K=1 nos nove nós auditados, com pageable/pinned para H2D e D2H. Cada número é ΣB/ΣT em um job, sem média entre jobs. Os nove pacotes têm 43.200 linhas no total, N=30 em 160 condições por nó; cinco warm-ups por condição foram descartados antes da gravação dos CSVs. São tentativas medidas reais, ainda exploratórias: J=1, revisão técnica/descritiva por IA concluída, confirmação humana pendente e exclusão explícita da base revisada de 20 jobs/89.600 medidas. Os nove comandos terminaram com retorno 0 e `benchmark_status=PASS`, sem `verification=FAIL`; o código fixado aborta se o `memcmp` pós-H2D detecta divergência. A auditoria classifica H2D como PASS por job em 9/9, mantendo `NOT_DIRECTLY_CHECKED` no campo CSV por linha, gravado antes da checagem; D2H conserva `PASS` por linha. Para B=256 MiB/K=1, pinned > pageable nos nove jobs. No conjunto de 720 contrastes, a mediana depende de B e D: H2D é <1 até 64 KiB e >1 a partir de 256 KiB; D2H é >1 em todas as faixas. Tudo é descritivo; J=1 não estima variação entre jobs e não sustenta efeito causal ou conclusão geral. Os dados novos, proveniência e análise estão em `campaigns/pcad-poti2-job833023_20261025T155942Z/`, `manuscript/evidence/calibration-20261025/` e `docs/scientific-validation-20261025/`; os oito pares anteriores continuam documentados em `manuscript/evidence/calibration-20261024/`.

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

O script preserva layouts, cores e imagens; atualiza textos e caches numéricos, renderiza os gráficos PNG com Matplotlib 3.9.4, insere a declaração de IA e adiciona a tabela da calibração após os gráficos principais. Os temas usam Arial. A suíte completa tem 25 testes e passou após a reconstrução. O PPTX passou no verificador de pacote, na importação pelo Artifact Tool e na geometria do layout (14 slides, 16:9, zero achados); todos os slides foram renderizados e inspecionados individualmente em tamanho integral pelo Artifact Tool. A tabela de calibração (slide 8), diagnóstico de Poti2 (slide 9), estado operacional (slide 13) e declaração de IA (slide 14) estão legíveis e sem cortes. A revisão crítica de resultados e limites está registrada em `docs/VALIDACAO-CIENTIFICA-ETAPA2-ETAPA3-2026-10-25.md`; ainda cabe ao grupo aprovar a redação final e ensaiar a exposição.

Para reconstruir os gráficos, instalar as versões listadas em `requirements-deck.txt` e executar o script de atualização acima. Os gráficos da base principal são imagens para compatibilidade de renderização no Keynote; para editá-los, alterar a fonte tabular e regenerar `dados-graficos.json` e o deck. A tabela de calibração é composta de formas nativas editáveis.

Esta apresentação continua parcial. A revisão humana do autor, a aprovação científica da campanha formal e o envio ao Moodle permanecem pendentes.
