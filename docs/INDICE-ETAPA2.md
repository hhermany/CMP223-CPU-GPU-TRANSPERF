> **Atualização de escopo de 26/10:** o pedido direto atual preserva as 11 plataformas prometidas, incluindo Draco e Sirius. A interpretação de escolher somente um host por modelo está superada. Ler `docs/RETOMADA-VERIFICADA-2026-10-26.md` e `workflow/escopo-etapa2.json`; esses arquivos registram a nova auditoria, seus limites e a próxima ação.

# Etapa 2 — ponto de entrada vigente

## Candidata revisada de 26/10/2026

Branch: `codex/etapa2-auditoria-2026-10-26`. Os registros abaixo desta seção são históricos; os slides de nove páginas e os pacotes antigos não são a candidata atual.

1. [Comparativo Etapas 1, 2 e 3](COMPARATIVO-ETAPAS-1-2-3.md): compromissos completos do PDF/PPTX/Git entregue, resultados, mudanças, amostragem e prognóstico.
2. [Manuscrito parcial](../manuscript/etapa2-parcial.md): ambiente, desenho e discussão; seção 9 integra os testes H2D e os modelos quantitativos.
3. [Guia de defesa](GUIA-DEFESA-ETAPA2.md): fala sugerida, gráficos e perguntas metodológicas.
4. [Apresentação revisada](../presentation/etapa2/CMP223-Etapa2-Parcial-revisada.pptx): dez slides de exposição e três apêndices, gráficos e tabelas nativos, notas e declaração de IA.
5. [Caderno visual](../manuscript/apresentacao-dados-20261026/CADERNO.md): 33 figuras dos onze jobs suplementares N30.
6. [Balanço numérico](../manuscript/balanco-etapas-20261026/): contrastes, planejamento condicional, PCIe, modelos e dados do deck.
7. [Evidência H2D](../manuscript/evidence/h2d-adversarial-20261026/): jobs Cidia/CUDA e Sirius/HIP, 120 casos funcionais fora da base de desempenho.
8. [Inventário da proposta e coortes](comparativo-etapas/), [rubrica](MATRIZ-REQUISITOS-ETAPA2.md), [aulas](SINCRONIZACAO-AULAS-2026-10-26.md) e [uso de IA](uso-de-ia.md).

### Reconstruir e conferir

```sh
python3 scripts/reproduzir_candidata_etapa2.py --out /tmp/cmp223-reexecucao-nova
```

Usar destino novo. Requer Python, NumPy e Matplotlib nas versões de `reproducibility/requirements-apresentacao-dados.txt`. Extrai os brutos versionados, reconstrói 3.200 médias, reexecuta as duas análises Python, compara onze CSVs numéricos e seis séries dos gráficos do deck. Não requer Git, GPU, Slurm ou o SDK privado de autoria dos slides. Não reexecuta todos os scripts R históricos nem repete medições físicas. Ambientes e recibos R acompanham o projeto.

Após commit e árvore limpa, `python3 scripts/preparar_candidata_revisada.py` cria um `.tgz` com todos os arquivos rastreados, inventário e SHA256, extrai os bytes arquivados e executa a conferência acima. `../entregas/ultima-candidata-revisada.json` identifica pacote e commit exatos. O estado consolidado está em `workflow/entrega-etapa2.json` e os recibos em `docs/entrega-revisada-20261026/`.

### Próximas ações

A revisão de coortes terminou para descrição da parcial, sem autorização de agrupamento formal. O protótipo H2D passou nos casos definidos em CUDA/HIP; a versão limpa e o efeito da preparação sobre estado/cache permanecem para a Etapa 3. Revisão e ensaio pelo autor continuam pendentes. Não reiniciar o controlador histórico de 110 jobs nem auditorias encerradas sem nova falha, entrada ou pergunta.

## Histórico anterior à candidata revisada

**Tomada de contexto e consolidação de 26/10:** ler primeiro `../CONTINUAR-AQUI.md`, `ASSUNCAO-ETAPA2-2026-10-26.md` e `../workflow/entrega-etapa2.json`. Os registros abaixo preservam suas datas. A rubrica vigente está cruzada em `MATRIZ-REQUISITOS-ETAPA2.md`; a classificação das 38 campanhas está em `retomada-20261026/`. Aprovação formal não é condição automática para concluir a parcial.

## Estado revisto em 26/10/2026

A Etapa 2 pratica a proposta entregue e registra alterações de protocolo justificadas pelos pilotos. A auditoria cruzada está em `docs/AUDITORIA-CRUZADA-ETAPA1-GIT-HANDOVERS-2026-10-25.md`.

### Escopo recebido da Etapa 1

- A Etapa 1 lista **11 configurações host/GPU e 9 modelos distintos**. O PDF e o slide 4 da apresentação identificam Lunaris e Sirius como Radeon RX 7900 XT; o inventário integral do PCAD confirma RX 7900 XT nas duas partições. Beagle/Saude também repetem GTX 1080 Ti. A proposta usa Beagle/Saude como contraste suplementar de link, sem interpretação causal.
- O escopo vigente mantém as 11 configurações da Etapa 1, com o mesmo B/M/D/K, CUDA em NVIDIA e HIP em AMD. Sirius e Lunaris são hosts distintos com o mesmo modelo; ambos permanecem no escopo. O coletor ter gravado `AMD Radeon Graphics` em uma campanha específica é uma limitação daquele campo, não incerteza sobre o inventário. Ver `docs/ERRATA-CONTEXTO-2026-10-26.md`.
- B×M×D×K e níveis permanecem: B com dez volumes (1 KiB–256 MiB), M pageable/pinned, D H2D/D2H e K=1/4/16/64; C=160 condições.
- A proposta não fixa `J=10`. Prevê piloto `n0=10` observações por condição, projeção para IC95% e erro relativo de 5%, e fixação conservadora de `n_p` antes da coleta formal, sem parada opcional.

### Evidência experimental

- **Base principal exploratória:** 20 jobs, 89.600 medidas, oito nós. Cidia, Hype5, Lunaris, Poti2, Saude e Sirius têm J=3/N=30; Beagle e Blaise têm J=1/N=10. Nenhum nó com J=3 atinge a meta individual de semi-amplitude relativa de 5% em todas as 160 condições; J=1 não estima variabilidade entre jobs.
- **Cobertura técnica de modelos:** há uma bateria B/M/D/K conhecida para cada um dos nove modelos da Etapa 1. Sirius é RX 7900 XT, igual à Lunaris; o Tesla K20m foi executado em Draco3/`shared` com N=10. Isso não significa campanha formal nem precisão suficiente.
- **Significado de N e J:** N=30 são 30 medições temporizadas por condição dentro de cada job; 160 condições geram 4.800 tempos por job. J conta jobs separados no mesmo nó/protocolo. Portanto, N=30 não são 30 jobs nem prova de suficiência estatística.
- **Calibração de 24–25/10:** dez jobs concluídos, N=30/condição, J=1/job, 160 condições, 48.000 tempos. É suplementar, fica fora da base principal e não é a campanha final. São dez configurações host e oito modelos distintos neste bloco; o campo do coletor no Sirius é genérico, enquanto a Etapa 1 e o inventário o identificam como RX 7900 XT. K20m não está nesse bloco, mas tem bateria técnica anterior. O plano antigo de 10 jobs por 11 configurações (110 jobs) foi supersedido. O cálculo prévio de 90 jobs também foi retirado: `n0=10` são observações por condição, não uma decisão de jobs. Ver auditoria cruzada e errata.
- Consulta Slurm de 26/10 às 12:41:24 UTC: o piloto K20m 832013 e sua análise 832014 estão `COMPLETED/0:0`; a tentativa posterior 833051 está `CANCELLED` sem alocação nem início; Draco3 aparece `idle` em `shared` com `gpu:k20m:1`. A K20m permanece obrigatória no escopo. A retomada específica e a nova evidência estão em `docs/K20M-ETAPA2-2026-10-26.md`.
- **Retomada K20m concluída em 26/10:** coleta 833207/Draco3/shared e análise 833208/Draco2/shared terminaram `COMPLETED/0:0`. São 4.800 tempos, 160 condições e N=30, com clock preflight e auditoria de hashes aprovados. A cobertura técnica N=30 alcança onze configurações/nove modelos, em datas identificadas; os 20 jobs da base histórica e os dez de 24–25/10 mantêm seus recortes. Novos resultados e diagnóstico foram incorporados ao manuscrito e ao slide 8. Dimensionamento formal segue pendente.
- Os pacotes do bloco 1 passaram pelas verificações arquivadas de completude/integridade; a evidência não converte J=1 em replicação entre jobs nem aprova validade estatística.

### DOE, medição e análise

- A correção de randomização de D ocorreu em `d9495b6`, antes da tag da proposta; não é desvio posterior da Etapa 1.
- `completion-sync-v2` é uma emenda após a proposta: a janela mede K cópias mais sincronização explícita final. É a versão uniforme a congelar para a Etapa 3. Nos seis jobs antigos, hashes dos fontes sustentam essa janela, mas alguns manifests ainda dizem apenas “cópias bloqueantes” e falta hash do binário; mantê-los na base principal preliminar com a ressalva e avaliar sensibilidade, sem declarar identidade binária provada.
- Cinco warm-ups são executados como transferências do B inteiro nas duas direções, antes de cada condição; não reproduzem as K chamadas da condição medida. Descrever fielmente e decidir se o protocolo futuro mantém esse aquecimento; não há evidência para alterar retroativamente dados.
- A análise atual usa média de latência por condição dentro do job e peso igual entre jobs; banda é derivada/complementar. Esse estimando e sua unidade de replicação ainda devem ser congelados antes do dimensionamento formal.
- Reexecução Guix/R do job 833139 abrange uma campanha Tupi4. É reexecução analítica parcial, não repetição física nem reprodução ponta a ponta.

### Próximas decisões e trabalho

1. Reconciliar os seis manifests/fontes antigos e documentar a sensibilidade da base.
2. Preservar as onze configurações prometidas e seus nove modelos físicos, conforme Etapa 1 e pedido atual. Manter Sirius e Lunaris identificados separadamente; manter Draco3/K20m e auditar sua evidência existente.
3. Definir unidade de replicação, dependência temporal/entre jobs, estimando e dimensão amostral que cumpra (ou reporte honestamente não cumprir) a precisão-alvo.
4. Auditar se os dados existentes podem alimentar o dimensionamento da Etapa 1 e calcular `n_p` por plataforma; planejar apenas coletas faltantes. Não converter `n0` em número de jobs sem definir a unidade de execução.
5. O PPTX foi reconstruído com a correção de Sirius e os nove slides ativos foram inspecionados no Keynote em 26/10. As 27 verificações e o pacote candidato citados nos registros anteriores pertencem ao build anterior; não foram repetidos após esta mudança. O `.tgz` atual ainda precisa ser reconstruído e validado antes de ser tratado como candidato.

Não há justificativa documental para o plano de 10 blocos × 11 hosts. `workflow/calibracao-prospectiva-2026-10-25-uniforme-v3.json` registra uma interpretação superada; ver auditoria cruzada e a nota de cobertura. A correção de contexto em 3b744cd não submeteu benchmark. Na retomada posterior de 26/10, o usuário autorizou a bateria K20m se Draco3 estivesse livre; a coleta 833207 foi iniciada em `shared`, com análise 833208. O registro anterior dos 27 testes pertence a outro build e não valida automaticamente o pacote após essas alterações.

## Arquivos para ler

- `docs/AUDITORIA-CRUZADA-ETAPA1-GIT-HANDOVERS-2026-10-25.md` — promessa versus Git, testes, modelos, DOE e recomendação de repetição.
- `manuscript/etapa2-parcial.md` — manuscrito parcial; afirmações de cobertura revisadas; ainda não foi renderizado nesta revisão.
- `docs/VALIDACAO-CIENTIFICA-ETAPA2-ETAPA3-2026-10-25.md` — validação científica e pendências da Etapa 3.
- `docs/ADERENCIA-AULAS-LUCAS.md` — aplicação dos conteúdos consultados nas aulas.
- `docs/AUDITORIA-JANELA-MEDIDA-BASE-ETAPA2-2026-10-25.md` — evidência e limites dos seis jobs antigos.
- `docs/REPRODUTIBILIDADE-ETAPA2.md` — escopo realmente reexecutado.
- `docs/REVISAO-CIENTIFICA-2026-10-24.md` e `docs/CADERNO-CIENTIFICO-2026-10-24.md` — resultados, precisão e histórico.
- `presentation/etapa2/CMP223-Etapa2-Parcial.pptx` e `presentation/etapa2/roteiro-etapa2-20261024.md` — deck de 9 slides e roteiro; os 9 slides foram inspecionados visualmente no Keynote após reconstrução em 26/10.

## Git e entrega

Branch de trabalho: `etapa2-metodologia-2026-10-11`. A retomada de 26/10 consultou o PCAD, executou a bateria K20m e fez `fetch` do GitHub para conferir a relação entre o branch publicado e o local. O plano, os comandos e os resultados dessa coleta estão identificados em `docs/K20M-ETAPA2-2026-10-26.md`; o commit remoto usado no experimento e seu snapshot não devem ser confundidos com o HEAD posterior da documentação.

**Publicação Git concluída pelo PCAD:** a chave dedicada foi autorizada pelo usuário e cadastrada no GitHub com escrita apenas neste repositório. Autenticação, fetch, push efetivo e `ls-remote` passaram; o branch recebeu `90316d7` em 26/10 às 11h25 (14:25 UTC), incluindo `fbe5910` e as correções anteriores. Recibo: `docs/scientific-validation-20261026/k20m-833207/pcad-publication-receipt-90316d7.json`. As falhas anteriores do Mac e do PCAD sem a chave autorizada são históricas; não reabrir esse diagnóstico sem novo erro observado. O checkout de execução no PCAD permaneceu em `2f3ca52`; seus arquivos não foram substituídos pelo envio dos objetos Git. Consultar o estado em `docs/scientific-validation-20261026/k20m-833207/git-publication-status.json`.

**Pacote anterior, desatualizado:** `../entregas/CMP223-Etapa2-candidata-20261026T043350Z.tar.gz`, SHA-256 `8c1d5755de770e7d6c1ac683a9045a1b45f363ee26767fd93e810ed3ca90e96c`, deriva de `8666513`. Os 2.204 hashes e os 27 testes foram conferidos naquele build. As correções posteriores e os resultados K20m exigem reconstrução e validação de uma nova versão antes da entrega. Nenhum arquivo foi submetido ao Moodle.
