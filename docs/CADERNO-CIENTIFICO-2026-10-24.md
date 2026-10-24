# Caderno de revisão — 24/10/2026

Pergunta: os pilotos replicados sustentam a precisão anunciada e modelos adequados?

Evidência:20jobs/89.600medições, cada campanha validada; verificação independente de3.200médias e8.640predições. Resultado: nenhum nó J3 atinge5% em todas160condições; J1 não estima dispersão entre jobs. Interações melhoram muito sobre o aditivo, mas referência exploratória por condição é melhor no grid. QQ e resíduos expõem caudas/dispersão. Não apagar extremos nem aceitar pressupostos por R².

Percepção: erros de modelagem e variabilidade são problemas distintos. Repetir medições não corrige automaticamente um modelo estruturalmente inadequado. A linha de base por condição ajuda a distinguir isso, sem explicar mecanismo causal. Casos com picos isolados não provam bi/trimodalidade; classes do histograma importam.

Correção técnica: Cidia tinha fallback ausente de PCIe quando sysfs indisponível; havia consulta arquivada de duas GPUs. Corrigido pelo BusID normalizado, com teste onde a GPU medida é a segunda linha. Não inferir que Gen3 esteve constante durante todas as janelas.

Decisão: orçamento prospectivo fixo10novosjobs N30 em cada11nós, blocos completos e ordem randomizada; seeds e fontes fixados antes da coleta. Objetivo é calibrar e avaliar dependência entre blocos. Não prometer precisão5%, não parar por significância/resultado. Falhas preservadas interrompem para diagnóstico. Essa decisão não é aprovação formal.

Instrumentação: novo diagnóstico do relógio antes do benchmark/aquecimento; trace e observador periódico desligados na região principal. Guix é análise externa fixada; fontes por bateria limitadas ao necessário para execução, sem duplicar PDFs/resultados anteriores. A validação local do relógio no Mac não prova comportamento dos nós Linux.

Registros: logs locais em etapa2-resultados/revisao-cientifica-2026-10-24; comandos remotos em sessão SecureCRT com logging. IDs reais e retornos serão registrados após submissão; não presumir execução a partir de um plano.

Achado de contexto:14snapshots pareados; clocksourcetsc igual pré/pós,13pares com limites de frequência amostrada diferentes, Beagle sem frequência legível;14com alteração em sensores identificados. Não inferir estabilidade de governorperformance ou causa de outliers.

Reprodução: Guix832988 PASS em17tabelas e1.656hashes, diferença máxima1,04e-13. Locale do shell avisou ausência, mas a sessão R registrou UTF-8 e o PDF de Cidia exibiu acentos corretamente; avisos mantidos.

Falha operacional:832992(Cidia) e832994(Sirius) falharam antes da medição porque fonteclock não entrou no scratch;832990interrompeu e832991recusou coorte incompleta. Beagle832996/97cancelados ainda pendentes. Corrigir transporte do fonte, testar estágio real do script gerado e publicar emenda v2, sem selecionar resultados. Preservar a tentativa e reconciliar seu índice operacional com backup, sem editar os arquivos de bateria.


## Retomada operacional confirmada em 24/10/2026

Correção 92416c31fd486ddd93d6ae5939562c6365639f32 publicada e hash remoto conferido. Controlador retomado 833011 em shared/draco4, usando o mesmo índice runs/calibration-calibracao-20261024-v2.json; análise posterior 833015 em shared/draco2 após o controlador, com destino novo runs/calibration-scientific-review-20261024-v2-resumed. Não duplicar submissões. O adaptador consultou RUNNING/PENDING com sucesso; logs completos em runs/scheduler-adapter-833011.jsonl. Sirius 833004/833005 concluído, 4.800 linhas/N30 e preflight de relógio retorno zero. Cidia 833002 coletou; análise 833003 em andamento na consulta. Lunaris 833013/833014 iniciou; Beagle 833006/833007 aguarda recursos/dependência. Estados são históricos e devem ser reconsultados. Evidência datada: docs/scientific-validation-20261024/calibration-resume-check.json. Consultar CALIBRACAO-OPERACAO-2026-10-24.md para retomar em caso de timeout, preservando índice, falhas e arquivos. Precisão e aprovação formal continuam pendentes.
