# Etapa 2 — pontos de entrada

Estado: preparação e pilotos; campanha formal ainda depende de decisão de precisão e controles. Prazo informado: 08/11/2026. Este índice não transforma resultados exploratórios em resultados formais.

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

## Revisão científica de24/10/2026

Ler primeiro `REVISAO-CIENTIFICA-2026-10-24.md`:89.600medidas/20jobs analisadas, modelos e precisão conferidos independentemente, inventário11/11. Não há precisão5% em todas as condições de nenhum nó replicado. `workflow/calibracao-prospectiva-2026-10-24.json` fixa10novosjobs N30 por nó em11nós, em blocos completos, como calibração; submissão e resultados devem ser confirmados nos registros operacionais. O protocolo não aprova a campanha formal. A análise posterior automatizada não substitui interpretação científica.

Emenda: usar `workflow/calibracao-prospectiva-2026-10-24-v2.json`. A primeira tentativa832990falhou por fonte de relógio ausente no scratch antes da medição; logs preservados. Não retomar automaticamente seu índice antigo. Revisão Guix832988 validou17tabelas e1.656hashes. Confirmar IDs/estado da v2 no registro operacional, sem presumir sucesso.


## Retomada operacional confirmada em 24/10/2026

Correção 92416c31fd486ddd93d6ae5939562c6365639f32 publicada e hash remoto conferido. Controlador retomado 833011 em shared/draco4, usando o mesmo índice runs/calibration-calibracao-20261024-v2.json; análise posterior 833015 em shared/draco2 após o controlador, com destino novo runs/calibration-scientific-review-20261024-v2-resumed. Não duplicar submissões. O adaptador consultou RUNNING/PENDING com sucesso; logs completos em runs/scheduler-adapter-833011.jsonl. Sirius 833004/833005 concluído, 4.800 linhas/N30 e preflight de relógio retorno zero. Cidia 833002 coletou; análise 833003 em andamento na consulta. Lunaris 833013/833014 iniciou; Beagle 833006/833007 aguarda recursos/dependência. Estados são históricos e devem ser reconsultados. Evidência datada: docs/scientific-validation-20261024/calibration-resume-check.json. Consultar CALIBRACAO-OPERACAO-2026-10-24.md para retomar em caso de timeout, preservando índice, falhas e arquivos. Precisão e aprovação formal continuam pendentes.
