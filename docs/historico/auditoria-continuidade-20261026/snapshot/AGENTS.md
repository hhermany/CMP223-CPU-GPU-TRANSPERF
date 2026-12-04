# Continuidade do projeto CMP223

Antes de modificar ou submeter experimentos, ler `docs/historico/RETOMADA-PARA-CONTINUACAO.md`, `docs/historico/INDICE-ETAPA2.md`, `docs/historico/PENDENCIAS-ETAPA2.json` e o catálogo `docs/historico/retomada/evidence-index.json`. Eles preservam o contexto, decisões e estado observado; confrontar datas com o estado real do PCAD.

Ler também `docs/historico/ERRATA-CONTEXTO-2026-10-26.md`. Ela corrige notas antigas de cobertura que contradizem a Etapa 1 e a tabela integral de GPUs. O PDF e o PPTX da Etapa 1 e `docs/historico/inventario-maquinas.md` são as fontes de verdade para a lista de modelos e seu mapeamento às partições; rótulos genéricos em um manifesto de campanha descrevem aquele registro, não mudam o inventário físico.

## Decisões científicas que não devem ser reabertas sem nova evidência

- A Etapa 1 lista onze configurações host/GPU e **nove modelos distintos**. A tabela do PDF e o slide 4 do PPTX identificam Lunaris e Sirius como Radeon RX 7900 XT; o inventário completo do PCAD também lista RX 7900 XT em ambas as partições. Sirius **não** é um décimo modelo. O campo genérico `AMD Radeon Graphics` em um manifesto de coleta é uma limitação daquele rótulo de runtime, não uma dúvida sobre o inventário do PCAD.
- Draco é outro assunto: o host Draco3 contém a Tesla K20m, um modelo distinto e obrigatório no escopo da Etapa 1, com bateria técnica B/M/D/K N=10 pela rota `shared`. Uma restrição de acesso à partição `draco` é questão de alocação, não incerteza sobre a GPU nem evidência de que ela nunca foi testada. Não tratar sua participação como opcional nem reduzir o escopo prometido por inferência; conferir `docs/historico/K20M-ETAPA2-2026-10-26.md` para a retomada específica.
- A Etapa 1 fixa `n0=10` **observações por condição** para o piloto e fornece a projeção de `n_p`; não fixa dez jobs por GPU. O número 90, calculado antes como nove modelos × dez jobs, foi retirado: não é decisão do projeto, nem resultado de Jain. Nunca converter `n0` em jobs sem declarar e justificar a unidade de execução.
- O trabalho atual é auditar, com o protocolo e diagnósticos da Etapa 1, se os dados existentes podem alimentar o cálculo de amostra. Só propor novas coletas para lacunas demonstradas; depois calcular `n_p` por modelo e explicitar separadamente observações, `N` intrajob e `J` jobs.
- `completion-sync-v2` é uma emenda registrada da janela medida. Preservar seus dados e tratá-los com o estimando/protocolo identificado; não remover a sincronização nem reclassificar coortes sem análise documental e técnica.

Para toda afirmação quantitativa, citar o arquivo/evidência e a data pertinentes. Se fontes divergirem, conferir primeiro o artefato canônico e adicionar uma errata explícita; não transformar uma nota histórica isolada em pendência atual nem repetir uma pergunta já resolvida pelo usuário.

Trabalhar na branch da Etapa 2 indicada no roteiro. Preservar dados brutos, falhas e snapshots. Não incluir automaticamente arquivos não rastreados, ambientes instalados, resíduos de auditoria ou tarballs históricos. Não executar benchmark no frontend, instalar componentes administrativos nem alterar políticas globais do cluster. Usar Slurm e a conta autorizada.

Registrar comandos, stdout/stderr, retornos, IDs, parâmetros, fontes e hashes; manter caderno de interpretação. Toda afirmação sobre arquivo, plataforma, fila ou resultado deve ser verificada ou marcada como informação histórica. Não confundir integridade/reprodução do pipeline com validade científica, nem observação de parâmetros com controle efetivo. Não aprovar a campanha formal sem evidência e decisão rastreável.

Atualizações devem atingir os arquivos usados pelo framework e a documentação de estado, com validação proporcional. O usuário autoriza avanço no trabalho; não pedir novamente decisões rotineiras já autorizadas. Envio ao Moodle ou comunicação externa exige instrução específica. Não afirmar revisão humana concluída nem inventar resultados, causas ou independência estatística.
