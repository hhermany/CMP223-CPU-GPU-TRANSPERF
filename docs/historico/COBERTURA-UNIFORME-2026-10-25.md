# Auditoria do bloco uniforme e correção do escopo — 25/10/2026

> **Status: interpretação anterior supersedida; identificação corrigida em 26/10.** A Etapa 1 lista 11 configurações e 9 modelos distintos; o PDF, o slide 4 do PPTX e o inventário integral do PCAD identificam Lunaris e Sirius como RX 7900 XT. O manifesto de Sirius usa o rótulo genérico `AMD Radeon Graphics`, limitação da execução registrada, sem criar incerteza sobre o modelo inventariado. A cobertura final deve incluir cada modelo uma vez. A auditoria cruzada e `docs/historico/ERRATA-CONTEXTO-2026-10-26.md` prevalecem sobre as frases antigas deste arquivo. O plano v3 de 10×11 não é ativo.

## Escopo e níveis

A unidade de cobertura primária passa a ser um **modelo distinto de GPU**, com um host representante escolhido antes da campanha confirmatória. Usar o mesmo B/M/D/K, CUDA em NVIDIA e HIP em AMD. Não contar hosts de modelos repetidos como modelos extras. Os contrastes Beagle/Saude (GTX 1080 Ti com links diferentes) e Lunaris/Sirius (ambos rotulados RX 7900 XT na proposta) podem ser descritos à parte porque já estavam previstos/caracterizados na Etapa 1; não exigem novo bloco para completar cobertura de modelo.

O fatorial da Etapa 1 continua em vigor: 10 volumes B, 2 modos de memória M, 2 direções D e 4 valores de K, totalizando 160 condições. K particiona o mesmo B. O protocolo atual `completion-sync-v2` inclui sincronização final dentro da janela e precisa ser aplicado uniformemente se mantido para a Etapa 3.

## O que a evidência do primeiro bloco mostra

Consulta operacional arquivada em `docs/historico/scientific-validation-20261025/uniform-coverage-live-audit-20261025T235210Z.json`, observada às 23:52:10 UTC em 25/10/2026. Naquele instante, dez jobs tinham completado a bateria N=30 nas 160 condições (4.800 linhas por job; 48.000 linhas no total), J=1 por host. As verificações arquivadas confirmaram completude, estado de operação OK, pré-teste de relógio e hash da fonte correspondente ao backend. Isso valida integridade técnica desses pacotes segundo os critérios registrados; não fornece replicação entre jobs nem dimensionamento formal.

| Cobertura do primeiro bloco, por modelo da proposta | Host(s)/observação | Estado |
|---|---|---|
| GTX 1080 Ti | Beagle 833006 e Saude 833018 | Mesmo modelo, duas configurações. Para cobertura primária conta uma vez. |
| Tesla P100-SXM2-16GB | Blaise 833016 | Completo no bloco. |
| RTX 2080 Ti | Cidia 833002 | Completo no bloco. |
| L40S | Grace2 833061 | Completo no bloco. |
| Tesla K80 | Hype5 833048 | Completo no bloco. |
| RX 7900 XT | Lunaris 833013; Sirius 833004 reporta “AMD Radeon Graphics” no manifesto | A Etapa 1 e o inventário identificam ambas as partições como RX 7900 XT. A calibração cobre o modelo por Lunaris; o registro de Sirius mantém a limitação do rótulo de runtime. |
| RTX 4070 | Poti2 833023 | Completo no bloco. |
| RTX 4090 | Tupi4 833110 | Completo no bloco. |
| Tesla K20m | Draco3 | Ausente deste bloco; bateria técnica anterior N=10 (832013/832014) existe em `shared`. |

Assim, o bloco reúne dez hosts e oito modelos físicos distintos (GTX 1080 Ti e RX 7900 XT aparecem duas vezes). O Tesla K20m não está no bloco N=30. No conjunto histórico mais amplo há uma bateria técnica para ele; os nove modelos da proposta têm execução B/M/D/K conhecida.

## A rota Draco3

Às 23:52:10 UTC, o registro arquivado informa que o job 833051 aguardava associação à partição dedicada `draco`; Draco3 aparecia em `shared` com `gpu:k20m:1`, e a bateria técnica 832013/832014 já havia completado no mesmo nó/partição. A consulta é histórica e não foi atualizada nesta revisão. Ela não sustenta declarar o K20m fisicamente indisponível ou automaticamente deixá-lo como trabalho futuro.

A Tesla K20m é alvo obrigatório da Etapa 1. Seu piloto existente aparece na Etapa 2, e a coleta final deve ter dimensionamento e rota autorizada. Em 26/10, Draco3 foi confirmado livre em `shared`; a coleta de reposição 833207 e a análise 833208 concluíram com retorno zero e passaram na auditoria local, com os mesmos fatores, níveis, N=30, warmup=5 e seed da tentativa cancelada. A cobertura técnica N=30 alcança as onze configurações/nove modelos no conjunto 24–26/10, preservando as datas e sem presumir um bloco temporal comum. Ver `docs/historico/K20M-ETAPA2-2026-10-26.md` para evidência e resultado. Essa submissão específica não retoma a emenda v3 de 10×11.

## Interpretação estatística e plano correto

- Dez jobs da calibração: J=1 por host e N=30 por condição; o valor J=10 do plano v3 era uma escolha de orçamento fixo, não cálculo da Etapa 1.
- A proposta pede `n0=10` por condição, estima variância e projeta `n_c,proj`, mas deixa `n_p` sem valor até o piloto e alerta que observações numa mesma alocação podem depender.
- Para a Etapa 3, definir unidade de replicação defensável e escolher um representante por cada um dos nove modelos identificados antes de coletar. Lunaris representa RX 7900 XT na cobertura primária; dimensionar sob o estimando final, sem fixar dez jobs por nó por heurística isolada.
- Comparações entre hosts/plataformas continuam descritivas de sistemas completos; CPU, memória, PCIe, driver, runtime e topologia mudam conjuntamente.

## Proveniência e preservação

Os dados, jobs negados, índices e hashes originais permanecem sem alteração. A evidência estruturada é uma fotografia datada do PCAD, não estado atual. Nenhum novo job foi submetido nesta correção. O JSON v3 permanece como registro da proposta operacional anterior, mas está supersedido pela decisão por modelo único e não autoriza execução.
