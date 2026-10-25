# Etapa 2 — pontos de entrada

Estado: preparação e pilotos; campanha formal ainda depende de decisão sobre precisão e controles. Prazo confirmado na atividade “Etapa 2: Parcial” do Moodle em 24/10/2026: 08/11/2026 às 23h59. A atividade ainda constava sem envio registrado nessa consulta. Este índice não transforma resultados exploratórios em resultados formais.

Para continuar em outro chat ou com outro agente: ler primeiro `docs/RETOMADA-PARA-CONTINUACAO.md`, `docs/PENDENCIAS-ETAPA2.json` e o catálogo `docs/retomada/evidence-index.json`. O catálogo tem data da observação, localização das baterias externas e hashes; os estados históricos abaixo devem ser confrontados com ele.

- `docs/AUDITORIA-METODOLOGICA-2026-10-23.md`: método, evidências e ajustes pendentes.
- `docs/PROTOCOLO-E-PLANEJAMENTO-2026-10-23.md`: janela, estimando e dimensionamento candidato.
- `docs/CONTROLES-E-LIMITES-PCAD.md`: controles possíveis, observáveis e inacessíveis.
- `docs/REPRODUCAO-FLUXO-GUIX.md`: coleta e análise no PCAD.
- `scripts/fluxo_etapa2.py`: orquestração, logs, validação, análise e arquivo por bateria.
- `scripts/reproduzir_analise_parcial.py`: reconstrução da análise arquivada, sem GPU.
- `scripts/preparar_pacote_parcial.py`: pacote revisável, agora incluindo apresentação.
- `manuscript/etapa2-parcial.md`: redação de trabalho; `manuscript/rendered/relatorio-parcial.html`: relatório de origem identificada.
- `presentation/etapa2/CMP223-Etapa2-Parcial.pptx`: slides preliminares no modelo da Etapa 1.
- `presentation/etapa2/dados-graficos.json`: valores descritivos dos gráficos e hash da fonte; regenerar por `scripts/preparar_dados_slides.py`.

Não executar benchmark no frontend. Usar alocação Slurm e planos apropriados ao nó. Preservar os snapshots dos jobs em andamento; ajustes na árvore de trabalho valem para novas execuções, sem reescrever baterias arquivadas. Não usar projeções intrajob antigas como aprovação de N/J para a média de latência entre jobs. O ambiente Guix de análise não fixa kernel, driver ou hardware.

O repositório contém fontes e evidências selecionadas. Os arquivos integrais de baterias, runtime externo e índices operacionais continuam identificados separadamente; não presumir que todo arquivo não rastreado deva entrar no Git.

## Revisão científica de 24/10/2026

Ler primeiro `REVISAO-CIENTIFICA-2026-10-24.md`: 89.600 medições em 20 jobs analisados, modelos e precisão conferidos independentemente, inventário de 11/11 famílias. Nenhum nó replicado atinge precisão de 5% em todas as condições. `workflow/calibracao-prospectiva-2026-10-24.json` fixa 10 novos jobs com N=30 por nó em 11 nós, em blocos completos, como calibração; submissão e resultados devem ser confirmados nos registros operacionais. O protocolo não aprova a campanha formal. A análise automatizada não substitui interpretação científica.

Emenda: usar `workflow/calibracao-prospectiva-2026-10-24-v2.json`. A primeira tentativa 832990 falhou porque a fonte de relógio não foi para o scratch antes da medição; logs preservados. Não retomar automaticamente o índice antigo. A revisão Guix 832988 validou 17 tabelas e 1.656 hashes. Confirmar IDs e estado da v2 no registro operacional, sem presumir sucesso.


## Retomada operacional confirmada em 24/10/2026

Correção `92416c31fd486ddd93d6ae5939562c6365639f32` publicada e hash remoto conferido. O controlador 833011 foi retomado em shared/draco4 com o índice `runs/calibration-calibracao-20261024-v2.json`; a análise 833015 foi encadeada em shared/draco2, com destino `runs/calibration-scientific-review-20261024-v2-resumed`. Não duplicar submissões. O adaptador consultou estados RUNNING/PENDING; logs completos estão em `runs/scheduler-adapter-833011.jsonl`. Na fotografia inicial, Sirius 833004/833005 concluiu 4.800 linhas com N=30 e preflight do relógio com retorno zero; Cidia 833002 coletou, com análise 833003 em andamento; Lunaris 833013/833014 iniciou; Beagle 833006/833007 aguardava recursos/dependência. Estados são históricos e devem ser reconsultados. Evidência: `docs/scientific-validation-20261024/calibration-resume-check.json`. Consultar `CALIBRACAO-OPERACAO-2026-10-24.md` para retomar, preservando índice, falhas e arquivos. Precisão e aprovação formal continuam pendentes.

### Fotografia posterior da fila — 24/10/2026, 19:29 UTC

`docs/scientific-validation-20261024/calibration-state-20261024T192940Z.json` registra `sacct` confirmando como concluídos, com retorno 0:0, os pares Cidia 833002/833003, Sirius 833004/833005 e Lunaris 833013/833014. Esses seis jobs ainda aguardam revisão científica e não integram a base revisada de 20 jobs. O controlador 833011 estava em execução; Beagle 833006, Blaise 833016 e Poti2 833023 aguardavam recursos, e análises/revisão aguardavam dependências. A fila é temporal e precisa ser consultada novamente antes da entrega.
