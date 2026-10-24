# Caderno de revisão — 24/10/2026

Pergunta: os pilotos replicados sustentam a precisão anunciada e modelos adequados?

Evidência:20jobs/89.600medições, cada campanha validada; verificação independente de3.200médias e8.640predições. Resultado: nenhum nó J3 atinge5% em todas160condições; J1 não estima dispersão entre jobs. Interações melhoram muito sobre o aditivo, mas referência exploratória por condição é melhor no grid. QQ e resíduos expõem caudas/dispersão. Não apagar extremos nem aceitar pressupostos por R².

Percepção: erros de modelagem e variabilidade são problemas distintos. Repetir medições não corrige automaticamente um modelo estruturalmente inadequado. A linha de base por condição ajuda a distinguir isso, sem explicar mecanismo causal. Casos com picos isolados não provam bi/trimodalidade; classes do histograma importam.

Correção técnica: Cidia tinha fallback ausente de PCIe quando sysfs indisponível; havia consulta arquivada de duas GPUs. Corrigido pelo BusID normalizado, com teste onde a GPU medida é a segunda linha. Não inferir que Gen3 esteve constante durante todas as janelas.

Decisão: orçamento prospectivo fixo10novosjobs N30 em cada11nós, blocos completos e ordem randomizada; seeds e fontes fixados antes da coleta. Objetivo é calibrar e avaliar dependência entre blocos. Não prometer precisão5%, não parar por significância/resultado. Falhas preservadas interrompem para diagnóstico. Essa decisão não é aprovação formal.

Instrumentação: novo diagnóstico do relógio antes do benchmark/aquecimento; trace e observador periódico desligados na região principal. Guix é análise externa fixada; fontes por bateria limitadas ao necessário para execução, sem duplicar PDFs/resultados anteriores. A validação local do relógio no Mac não prova comportamento dos nós Linux.

Registros: logs locais em etapa2-resultados/revisao-cientifica-2026-10-24; comandos remotos em sessão SecureCRT com logging. IDs reais e retornos serão registrados após submissão; não presumir execução a partir de um plano.
