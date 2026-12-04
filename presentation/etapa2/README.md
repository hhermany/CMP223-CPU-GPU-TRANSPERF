> **Candidata em revisão científica e de apresentação.** O parecer em `docs/historico/PARECER-CRITICO-ETAPA2-20261026.md` substitui a conclusão anterior de prontidão. Os arquivos abaixo permanecem como a versão examinada, sem alteração dos seus hashes.

# Apresentação atual: 10 minutos

**Arquivos ativos:** `CMP223-Etapa 2-Apresentacao-10min.pptx` e `CMP223-Etapa 2-Apresentacao-10min.pdf`, definidos em `historico/PROJETO.json`. São **dez slides totais, sem apêndices**. Roteiro: 9min20s, com 40s de margem; o ensaio do autor continua necessário.

Modelo: último PPTX do VS Code, modificado em 26/10/2026 às 10h20, `CMP223-Etapa 2-Parcial.pptx`, SHA256 `bf366a8a9024f7d1b1132eba2a0c210df17b86fb7e1db33b1d187f23ed14684a`. Fundo cinza em gradiente, faixa vermelha, Arial, capa, rodapé e marca INF/UFRGS preservados. O modelo tem nove slides ativos e cinco partes XML órfãs; o novo PPTX tem dez slides ativos e dez partes.

| Slide | Assunto | Tempo |
|---|---|---:|
| 1 | Objeto, fatores e escopo | 30s |
| 2 | Comparativo: execução dos quatro primeiros compromissos | 60s |
| 3 | Comparativo: precisão, modelos, integridade e correção documental | 55s |
| 4 | Pinned e fracionamento: tendências e exceções | 50s |
| 5 | Histograma real do Draco e extremo preservado | 55s |
| 6 | Verificador antigo, testes de falha e emendas | 55s |
| 7 | Precisão entre jobs e falhas dos modelos globais | 65s |
| 8 | Projeção histórica de J nas onze configurações e limites | 80s |
| 9 | Justificativa do piloto, progresso e janelas Slurm | 65s |
| 10 | Entrega parcial, pendências da final e reprodutibilidade/IA | 45s |

Métodos completos, exemplo numérico de J, fontes e alcance ficam nas notas/cadernos. `docs/historico/GUIA-DEFESA-ETAPA2.md` reúne as falas. Não acrescentar apêndices para acomodar detalhes.

## Dados e recorte

Dois gráficos nativos: histograma de trinta tempos do Draco e contagem de condições na meta entre seis hosts históricos J3/N30. Valores reconstruídos de CSVs reais e conferidos nos caches do PPTX. Sete tabelas editáveis. Nenhum ponto ajustado manualmente.

O slide 9 congela quinze jobs v3 completos/72.000 observações, fila vazia às 19h05 BRT de 26/10: Cidia 8, Saude 2, Sirius 3 e Draco 2. Fonte: `estado-campanhas-v3-10min.json` e arquivo de evidência por hash. Plano de piloto J20/N30 nas onze configurações: 220 jobs, 205 por concluir. Isso não fixa o J da campanha final. O enunciado não fixa mínimo de jobs; a prontidão acadêmica depende da demonstração científica e não foi certificada.

Próximas janelas Cidia/Saude/Sirius/Draco:20/20/10/30min, calculadas do job completo em `workflow/janelas-v3-20261026.json`. Draco completou duas tentativas de 22min42s/22min41s sob teto provisório de 60min; 30min é planejamento da próxima coleta, não execução já observada nesse teto. Sete outros ambientes ainda precisam calibrar sua duração; não extrapolar os quatro limites.

## Autoria, PDF e reprodução

`scripts/montar_etapa2_10min.mjs` importa o modelo, edita/reutiliza os slides e duplica um para atingir dez. Dependência de autoria: `@oai/artifact-tool` 2.8.99 e auxiliares do runtime Codex, com caminhos explícitos. A conferência numérica dos gráficos não exige esse SDK.

O PDF usa as mesmas renderizações de 2560×1440 dos dez slides, com texto pesquisável retirado do OOXML final. Conserva a aparência; os objetos editáveis estão no PPTX. O exportador PDF nativo do SDK está sem dados de fontes padrão; `scripts/exportar_pdf_slides.py` usa ReportLab sem gerar ou retocar gráficos científicos.

`python3 scripts/reproduzir_candidata_etapa2.py --out DESTINO_NOVO` reconstrói o recorte e confere números sem GPU/Slurm. Recibos atuais em `docs/historico/apresentacao-10min-20261026/`. Não é inspeção no aplicativo PowerPoint nem ensaio humano. A versão de 29 slides foi substituída; versões anteriores são fontes/histórico.
