# Próxima validação da análise complementar no Guix

Estado em18/10/2026: **preparada, não executada e não submetida**. Não confundir a execução local R4.6.1 dos scripts entre-jobs com as validações anteriores do fluxo principal no R4.5.2/Guix.

scripts/validar_parcial_em_guix.py aceita bundle extraído, descriptor, SHA256 esperado e diretório novo de saída. Exige alocação Slurm antes de criar a saída; não submete jobs e não instala nada. Deve ser executado quando houver vaga, em nó Linux x86_64 compatível com o runtime de análise já validado. Não executar no frontend nem no graceARM com esse runtime.

A validação proposta confere hashes do descriptor, pack, inventário e arquivos/links do runtime; confere o manifesto do bundle; executa apenas a reprodução da análise em namespace privado, com logs/ambiente registrados, e compara seis tabelas numéricas mais a proveniência das sete plataformas. Preserva falha e empacota o resultado. Não executa benchmarkGPU, não altera configurações globais e não aprova N/J.

Interface, dentro de uma alocação:

    python3 scripts/validar_parcial_em_guix.py --bundle PASTA_EXTRAIDA --descriptor ARQUIVO_JSON --descriptor-sha256 SHA256_CONFERIDO --out NOVA_PASTA

O descriptor utilizado anteriormente era environments/guix-analysis-descriptor-832024/environment.json, SHA25695737f7ce1e3bc952f9b037db1bc0a4c8228e1981e63cf93a29361b6dce3928f. Verificar caminhos/bytes reais antes de usar; esta instrução não substitui conferência de estado. Não usar nome do arquivo como garantia de integridade. A saída aprovada deve ser GUIX_PARTIAL_NUMERIC_REPRODUCTION_PASS, com comparação e logs preservados. Sintaxe do novo script foi conferida localmente; funcionamento real em Linux/Guix permanece pendente.

Kernel/driver/hardware continuam dependências externas. A análise complementar usa baseR; o fluxo principal usaR/Tidyverse/ggplot2/RMarkdown. A comparação numérica entre versões pode revelar diferenças que devem ser examinadas, sem aumentar tolerâncias apenas para obterPASS. Figuras não precisam ter bytes idênticos entre versões, mas devem manter significado, dados e legibilidade.
