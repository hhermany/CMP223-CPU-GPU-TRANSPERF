# CMP223 — Transferências RAM–GPU no PCAD

Estudo de volume B, memória M, direção D e chamadas K no tempo de conclusão de cópias CUDA/HIP. H2D é principal; D2H complementar. Onze configurações e nove modelos de GPU, incluindo Draco3 e Sirius. Não há kernel de aplicação ou leitura de arquivos na janela.

## Começar e retomar

**[PROJETO.json](PROJETO.json)** é a entrada atual. Ler [CONTINUAR-AQUI.md](CONTINUAR-AQUI.md), conferir branch/HEAD/árvore e executar:

```sh
python3 scripts/verificar_estado_projeto.py --require-clean
```

A configuração corrente deriva do escopo das onze plataformas. O Snakefile/config anteriores estão preservados em `workflow/historico/`. Documentos datados e handovers são evidência histórica, não decisões atuais. [Precedência e continuidade](docs/HISTORICO-E-ESTADO-ATUAL.md).

## Etapa 2: candidata em revisão

[**Decisões antes da nova apresentação**](docs/DECISOES-ANTES-DA-APRESENTACAO-ETAPA2.md) é a continuidade vigente: grade mantida, correção dos metadados, análise pareada e próxima onda Cidia/Sirius definida antes de reconstruir os artefatos. O [caderno científico v3](manuscript/base-cientifica-v3-20261026/CADERNO.md) acrescenta curvas de latência/banda, 800 contrastes pareados e diagnóstico de distribuição/ordem dos quinze jobs completos. Não aprova a amostra final. Os arquivos exatos da Etapa1 indicados pelo autor foram reconferidos e são idênticos aos preservados.

[**Parecer crítico vigente**](docs/PARECER-CRITICO-ETAPA2-20261026.md): o pacote passou na conferência técnica, mas a apresentação e o relato precisam demonstrar melhor resultados de desempenho, ambiente/métodos e direção da campanha final. O rótulo anterior de prontidão foi retirado. A revisão está no ramo Codex; a branch padrão `main` ainda não a contém.

### Evolução da proposta

- [Comparativo completo Etapas 1, 2 e 3](docs/COMPARATIVO-ETAPAS-1-2-3.md).
- [PowerPoint atual](presentation/etapa2/CMP223-Etapa2-Apresentacao-10min.pptx) e [PDF](presentation/etapa2/CMP223-Etapa2-Apresentacao-10min.pdf): **10 slides totais, sem apêndices**, para 10 minutos; modelo mais recente do VS Code, tabelas/gráficos editáveis e fontes nas notas.
- [Guia de defesa](docs/GUIA-DEFESA-ETAPA2.md), [manuscrito](manuscript/etapa2-parcial.md) e [rubrica](docs/MATRIZ-REQUISITOS-ETAPA2.md).
- [Fundamentação de N/J](docs/FUNDAMENTACAO-AMOSTRAGEM.md), com Jain e Kalibera/Jones, hipóteses e fórmulas.
- [Caderno visual](manuscript/apresentacao-dados-20261026/CADERNO.md): 33 figuras dos onze jobs suplementares v2, preservando extremos e coortes.

A base histórica v2 tem 38 campanhas/153.600 observações: 20 principais/89.600, sete pilotos técnicos/11.200 e onze suplementares/52.800. Nenhuma das seis plataformas J3 demonstrou a meta em todas as 160 condições. As projeções históricas não são orçamento v3 ou jobs restantes.

## Instrumento prospectivo e campanhas por host

`benchmark/v3/` contém **completion-sync-v3-integrity**, sem hooks de falha na produção. Mantém K cópias + sincronização final e cinco aquecimentos de B inteiro; modifica padrão/sentinela e escreve H2D PASS após conferir a cópia. A preparação mudou: não agrupar automaticamente v2/v3.

Validação em CUDA/Cidia 833261 e HIP/Sirius 833262: 264 casos adversariais e 512 observações positivas por backend. Fontes, logs e as primeiras três coletas v3 completas/14.400 observações estão no arquivo versionado `reproducibility/evidence-archives/v3-start-20261026.tar.gz`, com hash e índice em `docs/evolucao-20261026/`. Esse é um recorte histórico; a situação atual do Slurm exige nova consulta.

O plano científico revisto está em `workflow/plano-amostragem-v3-revisado-20261026.json`: piloto J20/N30, com critério explícito para a incerteza do desvio e análise de custo N/J antes da campanha final. O J8 original fica imutável como proveniência dos jobs já submetidos. `workflow/revisao-metodo-v3.json` retém novas submissões até implantar a revisão; jobs já enviados continuam. O dispatcher respeita essa retenção e a QoS normal. [Fundamentação e exemplos](docs/FUNDAMENTACAO-AMOSTRAGEM.md).

Os recortes `v3-review-20261026.tar.gz` (oito jobs) e `v3-progress-20261026.tar.gz` (doze) são históricos. A base atual preservada é `v3-presentation-20261026T2206Z.tar.gz`: quinze jobs/72.000 observações. A contabilidade reconferida em26/10 às20:57BRT está em `docs/validacao-base-20261026/`; fila vazia. Cidia/Saude/Sirius mantêm, no mesmo N30 e política descrita,20/20/10min. Draco completou duas coletas em22min41–42s após o timeout20min; o próximo limite derivado é30min. O dispatcher lê `workflow/janelas-v3-20261026.json`; continua retido até implantação do plano revisto.

## Reexecutar a análise

```sh
python3 scripts/reproduzir_candidata_etapa2.py --out /tmp/cmp223-reexecucao-nova
```

Usar destino novo. Dependências diretas: `reproducibility/requirements-apresentacao-dados.txt` (Python observado: 3.9.6, NumPy 2.0.2, Matplotlib 3.9.4). O comando extrai os arquivos versionados, reconstrói 3.200 médias principais, regenera figuras/balanço, confere tabelas numéricas e as duas séries do PPTX ativo (histograma e precisão), tabelas de IC suplementares e evidências/planejamento v3, fundamentação e custos. Não exige Git, GPU, Slurm ou SDK privado dos slides. Não reexecuta todo script R histórico nem repete medições físicas; fontes/ambientes/recibos R são preservados.

Após commit e árvore limpa, `python3 scripts/preparar_candidata_revisada.py` cria `.tgz` com todos os arquivos rastreados e valida os bytes extraídos. O recibo `../entregas/ultima-candidata-revisada.json` identifica hash e commit; o estado aponta à versão correspondente. Runtime e banco Git não são incluídos. Autoria do PPTX usa SDK privado declarado no README da apresentação; os dados podem ser conferidos sem ele.

Uso de IA em [docs/uso-de-ia.md](docs/uso-de-ia.md). Revisão e ensaio do autor pendentes; Moodle não submetido. A entrega parcial e a aprovação da campanha formal são estados distintos.

## Jobs e duração da apresentação

O enunciado não estabelece mínimo numérico de jobs para a parcial. Isso não certifica que esta candidata já demonstre progresso e validação suficientes. O piloto prospectivo é J20/N30 por configuração:220 jobs nas onze. Recorte final:15 completos/72.000 observações, fila vazia;205 pilotos por concluir. O J da campanha final ainda depende de variância/custo. Não confundir projeções históricas v2 com orçamento v3. [Roteiro cronometrado e respostas](docs/GUIA-DEFESA-ETAPA2.md).
