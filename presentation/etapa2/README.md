# Apresentação da Etapa 2

## Arquivo vigente: CMP223-Etapa2-Parcial-revisada.pptx

Revisão de 26/10: **13 slides**, sendo 1–10 para exposição e 11–13 para consulta. Os arquivos sem `revisada` e seu gerador Python são históricos. A nova apresentação preserva as onze configurações, incluindo Draco e Sirius; não adota um host por modelo.

| Slides | Conteúdo |
|---|---|
| 1–3 | Pergunta, janela de medição e desenho B/M/D/K já prometido na Etapa 1. |
| 4 | 120 observações brutas Draco3/833207, B256MiB/K1, quatro combinações M/D, N30/J1; linhas ligam observações, sem ajuste. |
| 5 | Histograma de probabilidades Sturges do maior CV desse job; seleção pós-coleta explícita, extremo mantido, sensibilidade a FD. |
| 6–7 | Contrastes descritivos dos onze jobs suplementares e precisão condicional dos seis nós J3 da base principal. |
| 8 | Diagnóstico H2D CUDA/Cidia e HIP/Sirius, jobs 833252/833253. Tempos excluídos da análise de desempenho. |
| 9–10 | Modelos quantitativos, Etapa 3, reprodutibilidade e uso de IA. |
| 11–13 | Inventário das onze configurações, projeções condicionais e comparação das três etapas. |

Fontes numéricas: `manuscript/balanco-etapas-20261026/deck-data.json`, gerado por `analysis/balanco_etapas.py`, com CSVs e proveniência. Não há medições escritas à mão nos gráficos. Probabilidades do histograma foram serializadas com 15 dígitos significativos para compatibilidade do workbook, sem alterar contagens ou tempos brutos.

Três gráficos e seis tabelas são objetos nativos editáveis. Os workbooks incorporados passaram na conferência estrutural; as seis séries dos gráficos são comparadas ao resultado regenerado por `scripts/reproduzir_candidata_etapa2.py`. Os treze slides foram inspecionados individualmente nas imagens renderizadas. Um aviso heurístico de altura estimada da tabela do slide 11 permanece registrado; a renderização inspecionada cabe na página. Não se afirma conferência no PowerPoint nativo, revisão humana ou ensaio. Recibo: `docs/entrega-revisada-20261026/apresentacao.json`.

Autoria: `scripts/construir_deck_etapa2.mjs`, JavaScript/`@oai/artifact-tool` 2.8.99 e auxiliares da skill de apresentações do runtime Codex. Os caminhos locais estão explícitos; esse SDK não é distribuído como dependência pública. O PPTX é editável e seus dados podem ser verificados sem o SDK. As figuras científicas externas usam Matplotlib/NumPy e têm reconstrução independente.

O [guia de defesa](../../docs/GUIA-DEFESA-ETAPA2.md) sugere cerca de 12 minutos, sem atribuir esse tempo ao enunciado. Notas dos slides complementam a fala. Revisão e apresentação pelo autor são as próximas ações.

## Histórico do deck anterior de nove slides

`CMP223-Etapa2-Parcial.pptx` contém **9 slides**, organizados para uma exposição de aproximadamente 12 minutos. A apresentação cobre objeto, desenho e métrica, proveniência e escopo de reprodutibilidade, resultados principais, calibração suplementar, limites, estado da Etapa 3 e transparência de IA. Os slides 3 e 4 condensam vários parâmetros e evidências; as notas guardam qualificações e detalhes que não cabem na fala curta.

## Conteúdo e dados

**Cobertura corrigida em 26/10:** a Etapa 1 e o inventário integral do PCAD identificam 11 configurações e 9 modelos distintos. Lunaris e Sirius têm RX 7900 XT; a campanha de Sirius gravou o nome genérico `AMD Radeon Graphics`, que é uma limitação daquele campo coletado. A cobertura primária usa um representante por modelo, com Lunaris representando RX 7900 XT. O primeiro bloco tem dez hosts, oito modelos distintos e J=1; não é a campanha final. O plano antigo de dez blocos em onze hosts está supersedido. Ver `docs/ERRATA-CONTEXTO-2026-10-26.md`.

**K20m executada em 26/10:** coleta 833207/Draco3/shared e análise 833208/Draco2/shared concluíram e passaram na auditoria local: 4.800 tempos, 160 condições, N=30, clock preflight e hashes conferidos. A cobertura técnica N=30 passa a alcançar as onze configurações/nove modelos no conjunto 24–26/10, com datas preservadas. O slide 8 e suas notas registram a atualização. A figura do slide 6 descreve os dez hosts de 24–25/10; os novos resultados K20m são apresentados separadamente no manuscrito. Dimensionamento formal continua pendente. Ver `docs/K20M-ETAPA2-2026-10-26.md`.

- Slides 2–3: pergunta; fatores B/M/D/K, 160 condições, ordem e seed, cinco warm-ups excluídos; janela de tempo e banda efetiva decimal observada pelo host.
- Slide 4: inventário PCAD, base principal e proveniência; diferencia verificações numéricas anteriores de uma reexecução analítica feita em uma única campanha Tupi4.
- Slide 5: H2D e D2H em uma figura comum, B=256 MiB/K=1, seis nós J=3/N=30; médias descritivas com peso igual por job e sem intervalos de confiança.
- Slide 6: gráfico da calibração suplementar: mediana da razão de banda `pinned/pageable` por volume e direção. Cada ponto resume 40 contrastes no nível de host (dez configurações × quatro valores de K); há modelos repetidos, inclusive Lunaris/Sirius (RX 7900 XT). Os jobs são compartilhados, J=1 por host e não há intervalo entre jobs. H2D muda de razão mediana abaixo de 1 até 64 KiB para acima de 1 a partir de 256 KiB; D2H fica acima de 1 nos dez volumes. São 48.000 tempos, fora da base principal. A tabela por host e a auditoria de integridade continuam no manuscrito e no caderno.
- Slide 7: falha operacional preservada e diagnóstico exploratório selecionado em Poti2, sem interpretação causal.
- Slide 8: resultados parciais, coleta K20m 833207, cobertura técnica nas nove GPUs, significado de N/J, precisão observada e limites da calibração.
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

A suíte em `scripts/test_apresentacao_etapa2.py` valida a ordem e contagem de slides, dados e texto científico, vínculo das figuras, descrição de escopo, notas e declaração de IA. A versão tem nove slides ativos para 12 minutos. A atualização K20m passou nos quatro testes específicos; o slide 8 foi inspecionado no Keynote. A comparação OOXML com 3b744cd mostra mudanças apenas nesse slide e suas notas; os outros oito mantêm a revisão visual anterior. Hash e registro em `docs/scientific-validation-20261026/k20m-833207/presentation-validation.json`. O resultado anterior de 27 verificações e o pacote já validado referem-se a outro build, que ficou desatualizado. O gráfico principal mostra uma condição dos seis nós com J=3/N=30; o gráfico suplementar mostra como o contraste varia com B e direção na coorte de 24–25/10. Ambos são descritivos e sem intervalos de confiança. O grupo deve revisar as notas e ensaiar. Esta apresentação corresponde à entrega parcial da Etapa 2; não afirma campanha formal concluída.
