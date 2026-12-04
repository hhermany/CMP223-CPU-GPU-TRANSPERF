# Aceitação do framework e do workload — Etapa 2

Rubrica de referência: Projeto.pdf e PLANO-ENTREGA-2026-11-08.md. Práticas de aula são aplicadas conforme a pergunta experimental; ferramentas citadas em aula não são automaticamente exigências de instalação. A automação não garante uma nota nem substitui interpretação humana.

| Aspecto | Evidência/critério verificável | Limite atual |
|---|---|---|
| Serviço e métricas | RAM↔GPU, B total, K chamadas, memória pageable/pinned, H2D/D2H; B/(T_ms×10⁶)GB/s e latência até conclusão | Não mede banda brutaPCIe nem kernel de aplicação |
| Correção | Retorno do benchmark, cobertura exata do fatorial, repetição/ordem sem duplicação, integridade de cópias e hashes | D2H registra PASS por linha; H2D usa pós-check byte a byte com abort em divergência. `NOT_DIRECTLY_CHECKED` permanece no CSV por linha; PASS de H2D depende do código de retorno e do log terminal do job |
| DOE | Dez B × dois M × duas D × quatro K; seed, ordem, aquecimento e nó identificados | N intrajob e J entre jobs pendentes; não tratar linhas como réplicas independentes |
| Controles | Slurm exclusivo, uma GPU selecionada, afinidade/NUMA/relógio/software registrados | Política formal ainda requer diagnóstico; snapshot não prova constância térmica/frequência |
| Medição/instrumentação | Janela steady_clock inclui cópias e sync final; pré-sync/alocação/aquecimento fora | Trace e observador periódicos em diagnósticos separados; custo não é presumido zero |
| Rastreabilidade | Fontes/plano/diff/ambiente/CSV com identificadores e hashes; proveniência de figuras | Kernel e driversGPU externos ao ambiente de análise |
| Caderno de testes | Comandos, stdout/stderr, retorno, tempoUTC/monotônico, journal.jsonl; experiment-notes.md por pacote | Observações e hipóteses precisam distinguir fato de inferência; registrar também falhas |
| Análise e DSBOX | Transformação e gráficos em R, ggplot2, ECDF/histograma/sequência, interações/modelos com validação por job/bloco | Classes do histograma e pressupostos devem ser examinados; sem remoção automática de extremos |
| Programação literária | RMarkdown reproduz tabelas e incorpora figuras | Revisão humana de resultados/discussão ainda pendente |
| Reprodução | Engine explicitamente escolhido, ambiente fixado por hash, validação antes de analisar, tar.gz+SHA por bateria | Reprodução de análise não é repetibilidade física; ambienteGuix exige namespaces suportados |
| Entrega e apresentação | Texto/slides/diário/fontes/instruções/declaracão de uso deIA coerentes com os dados reais | Produção/revisão/ensaio pendentes; não enviar automaticamente aoMoodle |

O workload prometido permanece o fatorial de transferência; alterar a sequência, política de memória, warmup ou janela temporal exige versão de protocolo e novos pilotos. A associação com a condição anterior é uma observação exploratória a investigar, não autorização para limpar dados ou escolher somente a modalidade mais rápida.

A campanha formal só pode começar com decisão registrada de N/J, estimando principal e controles por plataforma. O bloqueio n_decision permanece ativo.
