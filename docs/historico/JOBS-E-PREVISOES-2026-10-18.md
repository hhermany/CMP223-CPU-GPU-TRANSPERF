# Jobs e referências de liberação —18/10/2026

Consulta diretaPCAD às00:15:47, America/Sao_Paulo(UTC−03). squeue --start devolveuN/Apara todos os nossos jobs: não há horário de início calculado disponível. Os términos abaixo são os limites/alocações correntes observados, não reserva de acesso para nossa conta. Podem terminar antes; prioridades, reservas ou novos jobs podem ocupar o nó depois.

| Partição | Jobs nossos pendentes | Dependência/estado | Referência observada para liberação |
|---|---|---|---|
| grace | 832072 | Coleta grace2; Resources | Alocação atualgrace2 termina18/10às00:19:06 |
| lunaris | 832015,832018,832020 | Primeiro Priority; seguintes Dependency | Alocação atual termina18/10às18:22:50 |
| shared | 832016,832019,832021,832022,832073,832076 | Análises/revisões e submissor; todos Dependency | Após predecessores; não é espera de liberaçãoGPU nesta partição |
| tupi | Ainda sem novo job de coleta; stage832076emshared vai submeter | Depende do término de832073; escolherá nó disponível | Primeiro término corrente entre os seis nós: tupi4às05:32:35de18/10 |
| blaise | Nenhum nosso agendado nesta consulta | Cobertura ainda a agendar | Alocação atual termina18/10às13:45:42 |
| beagle | Nenhum nosso agendado nesta consulta | Cobertura ainda a agendar | Alocação atual termina18/10às15:59:56 |

Dez jobs nossos pendentes, nenhum rodando nessa consulta. Não confundir os cancelados832067/832068com a futura coleta tupi. Stage832076depende de832073e não representa uma reserva de nó tupi. A referência anterior tupi6às01:57mudou: nova alocação831539passou a ocupartupi6até19/10às00:13:57. Isso demonstra por que fim de um job não garante entrada do nosso.

Demais términos correntes tupi: tupi2 18/10 15:34:12; tupi5 15:49:35; tupi3 17:14:19; tupi1 21:17:17; tupi6 19/10 00:13:57. Todos são horários deSãoPaulo. Fonte completa e argumentos/códigos de retorno em etapa2-resultados/queue-review-20261018T031547Z.json.

Nenhuma submissão, alteração de prioridade ou cancelamento foi feito nesta rodada. Reconsultar antes de relatar como estado atual.
