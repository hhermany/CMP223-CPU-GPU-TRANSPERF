# Trace agregado — revisão de 11/10/2026

`CMP223_TRACE=aggregate` (padrão dos planos diagnósticos) registra limites da condição e um evento `transfer_complete` por transferência. Esse evento inclui B, K, timestamps reutilizados do próprio cronômetro e sucesso somente depois da sincronização final. O laço cronometrado é o mesmo usado sem trace: não tem sondas extras por subcópia, alocação de registros ou escrita de logs. A serialização ocorre após fechar a janela. `CMP223_TRACE=chunks` preserva o modo diagnóstico detalhado anterior, com custo explícito; não usar como medição principal.

A agregação perde a duração individual das K chamadas: documentar essa mudança de escopo. O evento não é trace do driver nem prova sobre todas as fases da aplicação. Escrita fora da janela ainda pode alterar o estado entre condições; comparar com/sem trace continua obrigatório. Não prometer interferência zero. Não há coletor de I/O concorrente à medição.

Validação: quatro pares por plataforma, N30, warmup5, B1KiB/1MiB, M2/D2/K1/4/16/64; mesma seed por par, ordem off/on sorteada por par. Dezesseis baterias, 15.360 medições previstas. Coordenador dentro do Slurm, índice `runs/trace-control-aggregate-index.json`. Análise de medianas pareadas e IC t exploratórios entre quatro pares; não usar as linhas como replicações independentes, nem misturar baterias com trace detalhado e agregado. Comparações com controle antigo são descritivas, pois campanhas aconteceram em horários diferentes.

Cinco testes locais de validação/fechamento do pipeline passaram. Compilação CUDA/HIP, cobertura de eventos, análise R e hashes devem ser verificados nos pacotes reais antes de marcar concluído.

## Ambientes

Guix/R testados no draco7/shared (830200), poti3/poti (830201), lunaris/lunaris (830202), draco2/shared (830203). Em todos R4.2.2 funciona; seis pacotes extras não carregáveis nas bibliotecas padrão. Em todos Guix SIGBUS135 e leitura libguile errno5. Mesmo servidor NFS do store. Não atribuir a restrição de partição ou falta de espaço; causa raiz ainda não estabelecida. Alternativa root/current-guix é o mesmo executável e também falha (830205); procura de Guile alternativo encontrou outro erro de I/O. Não alterar o store compartilhado.

Biblioteca CRAN do projeto em preparação em job830224, fora do sistema, com fontes preservadas e versões registradas. Não equivale ao ambiente Guix fixado. Não marcar disponível antes de validar carregamento, gráficos e RMarkdown; não trocar silenciosamente o engine de planos históricos.
