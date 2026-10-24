# Caderno de revisão — 24/10/2026

Pergunta: os pilotos replicados sustentam a precisão anunciada e modelos adequados?

Evidência: 20 jobs e 89.600 medições, com cada campanha validada; verificação independente de 3.200 médias e 8.640 predições. Resultado: nenhum nó com J=3 atinge 5% em todas as 160 condições; J=1 não estima dispersão entre jobs. Interações melhoram muito sobre o modelo aditivo, mas a referência exploratória por condição é melhor no grid. Gráficos QQ e resíduos expõem caudas e heterogeneidade. Não apagar extremos nem aceitar pressupostos com base apenas em R².

Percepção: erros de modelagem e variabilidade são problemas distintos. Repetir medições não corrige automaticamente um modelo estruturalmente inadequado. A linha de base por condição ajuda a distinguir isso, sem explicar mecanismo causal. Casos com picos isolados não provam bi/trimodalidade; classes do histograma importam.

Correção técnica: Cidia tinha fallback ausente de PCIe quando sysfs indisponível; havia consulta arquivada de duas GPUs. Corrigido pelo BusID normalizado, com teste onde a GPU medida é a segunda linha. Não inferir que Gen3 esteve constante durante todas as janelas.

Decisão: orçamento prospectivo fixo de 10 novos jobs com N=30 em cada um dos 11 nós, em blocos completos e ordem aleatorizada; seeds e fontes fixados antes da coleta. O objetivo é calibrar e avaliar dependência entre blocos. Não prometer precisão de 5% nem parar por significância ou resultado. Falhas preservadas interrompem a execução para diagnóstico. Essa decisão não é aprovação formal.

Instrumentação: novo diagnóstico do relógio antes do benchmark/aquecimento; trace e observador periódico desligados na região principal. Guix é análise externa fixada; fontes por bateria limitadas ao necessário para execução, sem duplicar PDFs/resultados anteriores. A validação local do relógio no Mac não prova comportamento dos nós Linux.

Registros: logs locais em `etapa2-resultados/revisao-cientifica-2026-10-24`; comandos remotos em sessão SecureCRT com logging. A retomada posterior registrou IDs, estados e retornos em `docs/scientific-validation-20261024/calibration-resume-check.json`; não presumir execução a partir de um plano.

Achado de contexto: 14 snapshots pareados; `clocksource` TSC igual antes/depois; 13 pares com limites de frequência amostrada diferentes; frequência não legível em Beagle; 14 pares com alteração em sensores identificados. Não inferir estabilidade do governor `performance` nem causa de outliers.

Reprodução: Guix 832988 passou em 17 tabelas e 1.656 hashes, com diferença máxima de 1,04×10⁻¹³. O locale do shell avisou ausência, mas a sessão R registrou UTF-8 e o PDF de Cidia exibiu acentos corretamente; os avisos foram mantidos.

Falha operacional: 832992 (Cidia) e 832994 (Sirius) falharam antes da medição porque a fonte de relógio não foi para o scratch; 832990 foi interrompido e 832991 recusou a coorte incompleta. Beagle 832996/832997 foi cancelado e ainda estava pendente no registro. Corrigir o transporte da fonte, testar o estágio real do script gerado e publicar emenda v2, sem selecionar resultados. Preservar a tentativa e reconciliar seu índice operacional com backup, sem editar os arquivos de bateria.


## Retomada operacional confirmada em 24/10/2026

Correção `92416c31fd486ddd93d6ae5939562c6365639f32` publicada e hash remoto conferido. O controlador 833011 foi retomado em shared/draco4 com o índice `runs/calibration-calibracao-20261024-v2.json`; a análise 833015 foi encadeada em shared/draco2, com destino `runs/calibration-scientific-review-20261024-v2-resumed`. Não duplicar submissões. O adaptador consultou estados RUNNING/PENDING; logs completos estão em `runs/scheduler-adapter-833011.jsonl`. Na fotografia inicial, Sirius 833004/833005 concluiu 4.800 linhas com N=30 e preflight do relógio com retorno zero; Cidia 833002 coletou, com análise 833003 em andamento; Lunaris 833013/833014 iniciou; Beagle 833006/833007 aguardava recursos/dependência. Estados são históricos e devem ser reconsultados. Evidência: `docs/scientific-validation-20261024/calibration-resume-check.json`. Consultar `CALIBRACAO-OPERACAO-2026-10-24.md` para retomar, preservando índice, falhas e arquivos. Precisão e aprovação formal continuam pendentes.

### Fotografia posterior da fila — 24/10/2026, 19:29 UTC

`docs/scientific-validation-20261024/calibration-state-20261024T192940Z.json` registra `sacct` confirmando como concluídos, com retorno 0:0, os pares Cidia 833002/833003, Sirius 833004/833005 e Lunaris 833013/833014. Esses seis jobs ainda aguardam revisão científica e não integram a base revisada de 20 jobs. O controlador 833011 estava em execução; Beagle 833006, Blaise 833016 e Poti2 833023 aguardavam recursos, e análises/revisão aguardavam dependências. A fila é temporal e precisa ser consultada novamente antes da entrega.
