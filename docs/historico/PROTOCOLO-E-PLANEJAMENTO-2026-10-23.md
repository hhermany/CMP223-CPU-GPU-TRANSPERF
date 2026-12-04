# Protocolo de referência e planejamento — 23/10/2026

## Decisões metodológicas desta rodada

O objeto continua sendo transferência bloqueante RAM↔GPU, sem kernel de aplicação. O protocolo completion-sync-v2 mede chamadas de cópia e sincronização final; sincronização prévia, alocação, inicialização, aquecimento e integridade ficam fora da janela. K divide o mesmo volumeB. Manter fatorial160condições, aquecimento5 e randomização conjunta por repetição com seedregistrada.

Estimando principal proposto para o planejamento atual: média aritmética de elapsed_ms por condição dentro do job, seguida da média com peso igual entre jobs no mesmo nó físico/protocolo. Representa serviço sob ordem randomizada; não significa estado estacionário isolado de histórico. BandaΣB/ΣT, médiaB/T e mediana/distribuição são complementares distintas e não intercambiáveis. A nova proposta não transporta o dimensionamento anterior de médiaB/T.

Política de referência mantida nos pilotos: afinidade livre dentro da alocação e política de memória do sistema, observador periódico e trace desligados na medição principal. Isso descreve a configuração, não garante ausência de migração/perturbação. Não impor primeiraCPU como controleNUMA. Fixar CPU/NUMA por proximidade real constituirá nova versão e exigirá novos pilotos se adotado. Snapshots pre/post, relógio monotônico, alocação exclusiva conferida e estado acessível registrados semroot. Frequência, turbo, térmica, driver, kernel, governor e atividades externas não são considerados controlados só por leitura de snapshot. Dados sob regimes distintos são preservados e discutidos; nenhum extremo será descartado por conveniência.

## Planejamento recalculado

Entradas: seis jobs completos de poti2/lunaris,N30,160condições cada; hashes em etapa2-resultados/planejamento-latencia-2026-10-23/provenance.json. Rbase reproduzível em analysis/planejamento-latencia.R. Meta exploratória individual: semilargura relativa5%,IC95%t, inflação da variância1,2. J é calculado comCVentrejobs e tprospectivo. Não é garantia de cobertura simultânea, regra de parada por significância ou justificativa para independência presumida.

| Nó | Condições | J mediano projetado | J máximo projetado | Máximo na sensibilidade de sigma superior |
|---|---:|---:|---:|---:|
| poti2 |160|3|28|495|
| lunaris |160|3|21|352|

A sensibilidade usa limite unilateral95%da variância sob normalidade e independência dos três meios dejob, mantendo médiaestimada fixa. É um alerta de planejamento frágil; ignora incerteza do denominador e não fornece garantia do Jnecessário. Não adotar495/352como plano nem28/21como decisão aprovada. Todos os160resultados estão preservados, sem escolher apenas condiçõesfavoráveis.

N30 é a resolução do piloto atual, não um ótimo demonstrado. Dependência temporal dentro e entrejobs deve ser avaliada. Para as demaisplataformas,J1/N10não fornece variânciaentrejobs. Ação concreta: controlador832811 coleta trêsjobs separados N30 emcidia,saude,sirius, com seeds23101/23102/23103, análiseGuix e arquivo automático após cadajob. Não misturar N10cobertura ao novo conjuntoN30 sem declarar alteração da duração/carga. Labels e checkpoints impedem repetição acidental em retomadas normais; revisar IDs se houver interrupção no instante da submissão antes do checkpoint.

## Pendências que realmente impedem a campanha formal

- Revisar os novos trêsjobs por plataforma e suas distribuições/deriva; ampliar outrasplataformas.
- Fechar unidade/objetivo de precisão e dimensionamento por nó com análise de sensibilidade.
- Completar beagle/blaise e inventários reais; não extrapolar por nome de partição.
- Conferir contornos de validade e a versão final antes de marcar decisãoformal aprovada.

A revisão das anomalias foi feita, mas causas continuam parcialmente desconhecidas. Não é necessário inventar causa para reportar resultadosparciais; é necessário declarar limites. Etapa2 é entrega parcial e permite comunicar o estado científico sem apresentar pilotos como campanhaformal.
