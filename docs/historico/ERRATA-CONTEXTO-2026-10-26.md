> **Atualização de escopo de 26/10:** o pedido direto atual preserva as 11 plataformas prometidas, incluindo Draco e Sirius. A interpretação de escolher somente um host por modelo está superada. Ler `docs/historico/RETOMADA-VERIFICADA-2026-10-26.md` e `workflow/escopo-etapa2.json`; esses arquivos registram a nova auditoria, seus limites e a próxima ação.

# Errata de contexto e decisões persistentes

**Registrada:** 26/10/2026  
**Escopo:** corrigir notas de estado da Etapa 2 que elevaram um rótulo genérico de campanha a uma dúvida sobre o inventário físico e converteram `n0` em quantidade de jobs sem base.

## Fontes canônicas conferidas

- A proposta da Etapa 1, [PDF entregue](../proposal/etapa1/CMP223-Etapa1-Proposta-ACM2_14.pdf), lista Lunaris e Sirius como Radeon RX 7900 XT na tabela de plataformas (p. 2).
- A [apresentação entregue da Etapa 1](../presentation/etapa1/CMP223-Etapa1-PPT.pptx), slide 4, mostra `lunaris | RX 7900 XT | HIP` e `sirius | RX 7900 XT | HIP`.
- O inventário integral do PCAD, [`docs/historico/inventario-maquinas.md`](inventario-maquinas.md), lista `lunaris` com duas RX 7900 XT e `sirius` com uma RX 7900 XT. O levantamento cobre todos os nós observados nas partições do cluster.

## Estado corrigido

1. Há onze configurações host/GPU nomeadas na Etapa 1 e **nove modelos distintos**: GTX 1080 Ti, RTX 2080 Ti, RTX 4070, RTX 4090, L40S, Radeon RX 7900 XT, Tesla K80, Tesla K20m e Tesla P100-SXM2. Lunaris e Sirius são duas partições com o mesmo modelo RX 7900 XT; Sirius não acrescenta uma décima GPU.
2. Algumas saídas de execução no Sirius registram `AMD Radeon Graphics`, um nome genérico do runtime. Isso descreve o campo coletado naquela execução; não sobrepõe o modelo identificado pela proposta da Etapa 1 e pelo inventário do PCAD. Ao relatar aquela campanha, preservar a limitação do campo de telemetria sem reabrir a contagem de modelos.
3. O primeiro bloco de calibração cobre oito dos nove modelos distintos: GTX 1080 Ti, RTX 2080 Ti, RTX 4070, RTX 4090, L40S, RX 7900 XT, Tesla K80 e Tesla P100. Tesla K20m não aparece nesse bloco. A bateria técnica B/M/D/K N=10 do K20m foi executada em Draco3 pela rota `shared`; portanto, todos os nove modelos já têm pelo menos uma execução técnica conhecida. O bloco de dez hosts não representa dez modelos.
4. Sirius e Draco são assuntos diferentes: Sirius está identificado como RX 7900 XT, duplicando Lunaris; Draco3 contém Tesla K20m, cujo piloto existe em `shared`. A K20m é obrigatória no escopo prometido. Uma restrição histórica na partição dedicada `draco` é questão de agendamento/acesso, não de identidade ou ausência de experimento. A auditoria do piloto e a reposição autorizada em 26/10 estão em `docs/historico/K20M-ETAPA2-2026-10-26.md`.
5. `n0=10` na Etapa 1 significa dez observações por condição no piloto. A proposta não fixa `J=10` nem noventa jobs. O cálculo anterior `9 modelos × 10 jobs = 90` veio de uma escolha operacional sem justificativa suficiente e está retirado. A amostra necessária `n_p` deve vir da fórmula da Etapa 1 aplicada aos dados elegíveis e após revisar dependência; a conversão para jobs depende de como as repetições forem agrupadas e precisa ser explicitada à parte.

## Próximo trabalho metodológico

Usar a auditoria cruzada como base; verificar elegibilidade dos resultados existentes por fatores, níveis, janela cronometrada, integridade, ordem e dependência; calcular `n_p` para cada uma das onze plataformas; e planejar apenas as medições que faltarem. Manter `N` (observações por condição dentro de um job) separado de `J` (jobs). Não submeter campanha formal sem decisão de amostragem rastreável.

As notas e auditorias com data anterior que chamavam o SKU do Sirius de desconhecido ficam como registros do que seus autores sabiam naquele momento. Elas não descrevem o estado atual após esta correção. Dados brutos, manifests e arquivos históricos não são reescritos para ocultar o nome genérico que foi coletado.
