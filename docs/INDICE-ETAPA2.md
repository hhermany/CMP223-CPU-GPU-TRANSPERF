# Índice atual da Etapa 2

**Candidata em revisão:** [parecer crítico](PARECER-CRITICO-ETAPA2-20261026.md). Validação técnica não é aprovação acadêmica; o parecer tem precedência sobre descrições anteriores de prontidão.

A entrada normativa da cópia atual é `../PROJETO.json`. Documentos datados/decks anteriores são históricos, com evidência ligada aos seus hashes. [Precedência e retomada](HISTORICO-E-ESTADO-ATUAL.md).

## Entender e apresentar

- [Comparativo integral Etapas1/2/3](COMPARATIVO-ETAPAS-1-2-3.md).
- [PowerPoint atual](../presentation/etapa2/CMP223-Etapa2-Apresentacao-10min.pptx) e [PDF](../presentation/etapa2/CMP223-Etapa2-Apresentacao-10min.pdf):10 slides totais, sem apêndices; roteiro de 9min20s para apresentação de10min.
- [Guia de defesa](GUIA-DEFESA-ETAPA2.md) e [fundamentação de N/J](FUNDAMENTACAO-AMOSTRAGEM.md).
- [Manuscrito](../manuscript/etapa2-parcial.md), [rubrica](MATRIZ-REQUISITOS-ETAPA2.md), [aulas](SINCRONIZACAO-AULAS-2026-10-26.md) e [IA](uso-de-ia.md).

## Evidência e execução

- V2:38 campanhas congeladas, caderno de 33 figuras em `manuscript/apresentacao-dados-20261026/`, balanço/modelos em `manuscript/balanco-etapas-20261026/`.
- V3:fontes limpos em `benchmark/v3/`, plano/snapshot em `workflow/`, validação e primeiras três campanhas preservadas em `reproducibility/evidence-archives/v3-start-20261026.tar.gz`.
- `docs/apresentacao-10min-20261026/`: modelo, notas, revisão das dez páginas e recibo do pacote extraído. `docs/evolucao-20261026/` e demais recibos datados preservam revisões anteriores.
- `analysis/dimensionar_v3.py`: quantis t/qui-quadrado testados e projeções por médias de jobs; não aprova formal automaticamente.
- `pcad/submeter_restante_v3.py`: passagem limitada de submissão no diretório do lote, respeitando a cota e índices já registrados.

## Conferir e reconstruir

`python3 scripts/verificar_estado_projeto.py --require-clean` confere contrato e fontes atuais. `python3 scripts/reproduzir_candidata_etapa2.py --out DESTINO_NOVO` reconstrói o recorte entregue, incluindo dados iniciais v3, sem Slurm/GPU. Após commit, o empacotador cria o `.tgz` e valida uma extração nova; o recibo identifica exatamente a fonte e o arquivo. Reexecução física, todos os scripts R e SDK privado de autoria do PPTX não são prometidos por esse comando.

O próximo passo científico é terminar o lote finito por host e fixar N/J da campanha separada. A próxima ação acadêmica da parcial é revisão/ensaio do autor. Nenhum host está declarado cientificamente concluído apenas por terminar jobs; Moodle não submetido.

Revisão de duração/modelo e recorte final15 jobs: `apresentacao-10min-20261026/`. Os detalhes metodológicos estão nas notas e nos cadernos, não em slides adicionais.
