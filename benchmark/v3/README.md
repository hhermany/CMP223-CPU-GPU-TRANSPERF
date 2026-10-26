# completion-sync-v3-integrity

Protocolo prospectivo, separado dos fontes v2 históricos em `benchmark/`. Mantém B/M/D/K, ordem conjunta por seed, cinco pares de aquecimento de B inteiro e janela K cópias + sincronização final.

Após aquecer, prepara bytes por posição/geração e uma sentinela complementar em cada destino. Em H2D o dispositivo recebe a sentinela; em D2H recebe os bytes esperados e o host conserva a sentinela. A preparação e o pós-check ficam fora do relógio. H2D só escreve a linha PASS depois do pós-check. Não há hooks de injeção de falha nos fontes de produção; o validador gera um executável diagnóstico separado.

A mudança altera conteúdo e preparação/estado dos buffers. Os tempos v2 e v3 não são agrupados automaticamente. A nova campanha mede o serviço sob esta preparação declarada; igualdade de desempenho entre versões não é condição para escolher um verificador válido.

`scripts/validar_protocolo_v3.py` exige Slurm e testa fontes limpos em ambos os tipos de memória, K1/4/16/64, quatro tamanhos incluindo os extremos, duas seeds, duas repetições e warm-up0/5. Também injeta omissões/permutação de chunks nas duas direções em três tamanhos. Resultado funcional não aprova independência ou tamanho da amostra.
