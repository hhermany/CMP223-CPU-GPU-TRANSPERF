# Apresentação da Etapa2

O arquivo ativo é **CMP223-Etapa2-Entrega-final.pptx**, indicado em `PROJETO.json`:17 slides principais e12 apêndices. Os decks anteriores permanecem como histórico/fonte; não substituem a entrada atual.

| Slides | Conteúdo |
|---|---|
| 1–4 | Serviço/janela e comparativo Etapa1→Etapa2 |
| 5–10 | Memória/chamadas, distribuição/extremos, precisão, integridade, emendas e modelos |
| 11–13 | Contagens distintas, cálculo real de J e fundamento do piloto revisto |
| 14–16 | Projeções históricas das onze configurações, duração Slurm por host e progresso no recorte |
| 17 | Reprodutibilidade, Etapa3 e uso de IA |
| 18–24 | Grade, sequência Draco, inventário, cenário histórico, etapas, Git e pressupostos |
| 25–29 | Workload, matriz de falhas, benchmarks comparáveis, média/IC e custo N/J |

## Dados e interpretação

As três figuras históricas mantêm CSVs v2 reais. O novo gráfico v3 apresenta média/limites IC95% individuais entre jobs na mesma condição; os segmentos verticais são calculados da tabela, não observações adicionais. N30 e J3/J2/J3 identificados; normalidade/independência não demonstradas com poucos jobs. Caches numéricos são confrontados com reexecução. Sem misturar v2/v3 ou ajustar pontos para encaixar curvas.

O exemplo Cidia15/323 explica a instabilidade de dimensionar com J3. A tabela histórica20/48/21/28/63/22 usa v2 e sensibilidade de variância×1,2. O novo piloto J20/N30 tem critério explícito, mas não determina o J final. Fontes e contas em `docs/FUNDAMENTACAO-AMOSTRAGEM.md`, `docs/REVISAO-METRICAS-E-GRAFICOS.md` e `manuscript/fundamentacao-20261026/`.

O progresso do slide16 é o recorte operacional preservado de12jobs/57.600 observações, datado e separado da fila atual. O exemplo estatístico e a média/IC usam o recorte anterior de oito jobs/38.400 observações. Jobs podem avançar depois do congelamento. Consultar `workflow/estado-campanhas-v3.json` e nova consulta Slurm para operar; não reconstruir slides a cada mudança da fila.

## Fonte editável e reprodução

`scripts/editar_deck_evolucao.mjs` importa o deck anterior de13 slides e edita/adiciona objetos nativos. Autoria depende de `@oai/artifact-tool`2.8.99 e auxiliares privados do runtime Codex, com caminhos explícitos; não são dependências públicas incluídas. Tabelas/gráficos permanecem editáveis no PPTX e dados/contas podem ser conferidos sem o SDK.

`python3 scripts/reproduzir_candidata_etapa2.py --out /tmp/cmp223-reexecucao-nova` confere os dados dos gráficos e refaz as contas, sem GPU/Slurm. Validação do deck em `docs/revisao-metodo-20261026/apresentacao.json`; não constitui ensaio do autor nem inspeção no aplicativo PowerPoint. O guia de defesa apoia a preparação oral.
