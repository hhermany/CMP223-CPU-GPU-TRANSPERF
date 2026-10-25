# Etapa 2 — pontos de entrada

Estado atualizado em 25/10/2026: apresentação final com 9 slides para 12 minutos, corrigida e inspecionada slide a slide no Keynote; 4 testes específicos e a suíte completa de 27 testes passaram. A preparação `../entregas/CMP223-Etapa2-preparacao-20261025T195914Z.tar.gz` foi gerada do commit limpo `9b0bef0a989d399e9620fbafb824ea2306c04675`; em extração limpa, os 2.196 hashes e 27 testes passaram. SHA-256: `ee6ea44202adca0972518436ae184f3b793cce5f1d2eb0407c8d2a6fcdbc3efa`. Dez pares de calibração concluídos (48.000 medições; 800 contrastes descritivos), ainda exploratórios, J=1 por nó e fora da base revisada de 20 jobs/89.600 medições. Tupi4 833110/833111 foi confirmado completo pelo worker às 17:18:55 UTC. O Draco3 segue bloqueado conforme a última fila consultada às 16:46 UTC; não foi feita nova consulta remota nesta atualização. O render RMarkdown Slurm 833139 concluiu em `shared`/`draco4` para uma campanha Tupi4, com recibo e hashes: é reexecução analítica parcial, não reprodução física ou de ponta a ponta. A Etapa 2 ainda não foi enviada ao Moodle; revisão das notas e ensaio pelo grupo permanecem pendentes. Consulte `docs/REPRODUTIBILIDADE-ETAPA2.md`, `docs/VALIDACAO-CIENTIFICA-ETAPA2-ETAPA3-2026-10-25.md` e o estado consolidado `docs/scientific-validation-20261025/calibration-state-20261025T171900Z.json`.

Para continuar em outro chat ou com outro agente: ler primeiro `docs/RETOMADA-PARA-CONTINUACAO.md`, `docs/PENDENCIAS-ETAPA2.json` e o catálogo `docs/retomada/evidence-index.json`. O catálogo tem data da observação, localização das baterias externas e hashes; os estados históricos abaixo devem ser confrontados com ele.

- `docs/AUDITORIA-METODOLOGICA-2026-10-23.md`: método, evidências e ajustes pendentes.
- `docs/PROTOCOLO-E-PLANEJAMENTO-2026-10-23.md`: janela, estimando e dimensionamento candidato.
- `docs/CONTROLES-E-LIMITES-PCAD.md`: controles possíveis, observáveis e inacessíveis.
- `docs/REPRODUCAO-FLUXO-GUIX.md`: coleta e análise no PCAD.
- `scripts/fluxo_etapa2.py`: orquestração, logs, validação, análise e arquivo por bateria.
- `scripts/reproduzir_analise_parcial.py`: reconstrução da análise arquivada, sem GPU.
- `scripts/preparar_pacote_parcial.py`: pacote revisável, agora incluindo apresentação.
- `manuscript/etapa2-parcial.md`: redação de trabalho; `manuscript/rendered/relatorio-parcial.html`: relatório de origem identificada.
- `presentation/etapa2/CMP223-Etapa2-Parcial.pptx`: apresentação parcial de 9 slides para 12 minutos, com os resultados principais e a calibração suplementar em telas separadas.
- `presentation/etapa2/CMP223-Etapa2-fonte.pptx`: deck editável de 12 slides usado na reconstrução reprodutível.
- `presentation/etapa2/dados-graficos.json`: valores descritivos dos gráficos e hash da fonte; regenerar por `scripts/preparar_dados_slides.py`.
- `scripts/auditar_calibracao_bloco1.py` e `manuscript/evidence/calibration-20261024/`: auditoria histórica reproduzível de oito pares.
- `scripts/auditar_calibracao_poti2_833023.py`, `scripts/auditar_calibracao_tupi4_833110.py`, ambas as campanhas e `manuscript/evidence/calibration-20261025/`: bruto, snapshots e auditoria dos dez pares, 48.000 medições e 800 contrastes descritivos; J=1, fora da base principal.
- `docs/REPRODUTIBILIDADE-ETAPA2.md` e `manuscript/evidence/rmarkdown-render-20261025-job833139/`: explicação do que a Aula 13 significa para este projeto, recibo e hashes do render de uma campanha Tupi4.

Rechecagem em 25/10/2026 às 09:01:28 UTC confirmou que os pós-checks H2D passaram nos sete jobs (código 0, marcador terminal `benchmark_status=PASS`, nenhum `verification=FAIL`, fonte arquivada com hash fixado). O campo CSV por linha continua `NOT_DIRECTLY_CHECKED`, pois é emitido antes do `memcmp`; ver `calibration-block1-audit.json`. Na mesma consulta somente leitura, o controlador 833011 seguia `RUNNING` após 16h25; Poti2/Grace2 esperavam recursos e Draco3 833051 seguia impedido por associação de grupo na partição. Não houve submissões, alterações de jobs ou novas medições.

Não executar benchmark no frontend. Usar alocação Slurm e planos apropriados ao nó. Preservar os snapshots dos jobs em andamento; ajustes na árvore de trabalho valem para novas execuções, sem reescrever baterias arquivadas. Não usar projeções intrajob antigas como aprovação de N/J para a média de latência entre jobs. O ambiente Guix de análise não fixa kernel, driver ou hardware.

O repositório contém fontes e evidências selecionadas. Os arquivos integrais de baterias, runtime externo e índices operacionais continuam identificados separadamente; não presumir que todo arquivo não rastreado deva entrar no Git.

## Revisão científica de 24/10/2026

Ler primeiro `REVISAO-CIENTIFICA-2026-10-24.md`: 89.600 medições em 20 jobs analisados, modelos e precisão conferidos independentemente, inventário de 11/11 famílias. Nenhum nó replicado atinge precisão de 5% em todas as condições. `workflow/calibracao-prospectiva-2026-10-24.json` fixa 10 novos jobs com N=30 por nó em 11 nós, em blocos completos, como calibração; submissão e resultados devem ser confirmados nos registros operacionais. O protocolo não aprova a campanha formal. A análise automatizada não substitui interpretação científica.

Emenda: usar `workflow/calibracao-prospectiva-2026-10-24-v2.json`. A primeira tentativa 832990 falhou porque a fonte de relógio não foi para o scratch antes da medição; logs preservados. Não retomar automaticamente o índice antigo. A revisão Guix 832988 validou 17 tabelas e 1.656 hashes. Confirmar IDs e estado da v2 no registro operacional, sem presumir sucesso.


## Retomada operacional confirmada em 24/10/2026

Correção `92416c31fd486ddd93d6ae5939562c6365639f32` publicada e hash remoto conferido. O controlador 833011 foi retomado em shared/draco4 com o índice `runs/calibration-calibracao-20261024-v2.json`; a análise 833015 foi encadeada em shared/draco2, com destino `runs/calibration-scientific-review-20261024-v2-resumed`. Não duplicar submissões. O adaptador consultou estados RUNNING/PENDING; logs completos estão em `runs/scheduler-adapter-833011.jsonl`. Na fotografia inicial, Sirius 833004/833005 concluiu 4.800 linhas com N=30 e preflight do relógio com retorno zero; Cidia 833002 coletou, com análise 833003 em andamento; Lunaris 833013/833014 iniciou; Beagle 833006/833007 aguardava recursos/dependência. Estados são históricos e devem ser reconsultados. Evidência: `docs/scientific-validation-20261024/calibration-resume-check.json`. Consultar `CALIBRACAO-OPERACAO-2026-10-24.md` para retomar, preservando índice, falhas e arquivos. Precisão e aprovação formal continuam pendentes.

### Fotografia posterior da fila — 24/10/2026, 19:29 UTC

`docs/scientific-validation-20261024/calibration-state-20261024T192940Z.json` registra `sacct` confirmando como concluídos, com retorno 0:0, os pares Cidia 833002/833003, Sirius 833004/833005 e Lunaris 833013/833014. Esses seis jobs ainda aguardam revisão científica e não integram a base revisada de 20 jobs. O controlador 833011 estava em execução; Beagle 833006, Blaise 833016 e Poti2 833023 aguardavam recursos, e análises/revisão aguardavam dependências. A fila é temporal e precisa ser consultada novamente antes da entrega.

### Fotografia atualizada da calibração — 25/10/2026, 00:38 UTC

`docs/scientific-validation-20261025/calibration-state-20261025T003845Z.json` registra consulta somente leitura ao Slurm, ao índice v2 e à proveniência dos jobs. Sete pares do primeiro bloco estão marcados como tecnicamente completos: Cidia 833002/833003, Sirius 833004/833005, Beagle 833006/833007, Lunaris 833013/833014, Blaise 833016/833017, Saude 833018/833019 e Hype5 833048/833049. Todos aguardam revisão científica e continuam fora dos 20 jobs da base revisada.

Beagle e Blaise têm 4.800 linhas, 160 condições e N=30 cada; os validadores automatizados passaram e os checksums dos dois pacotes conferem. Isso não aprova a calibração nem altera a análise de precisão, pois ainda é J=1 por nó. Poti2 833023/833024, Draco3 833051/833052 e Grace2 833061/833062 permanecem submetidos/pendentes; o controlador 833011 continua em execução. Tupi4 está no plano de 11 nós, mas ainda não aparece no índice operacional.

A proveniência dos sete pares registra árvores de trabalho não limpas. Os arquivos `git-at-submission.json`, `source.diff` e `source-hashes.json` devem ser usados para revisão exata. Blaise e Saude usam HEAD `e545484`; os outros pares registram `6572782`, `92416c3` ou `2f3ca52`. O checkout do PCAD está em `2f3ca52`, um commit próprio após `e545484`; o branch local atual tem seis commits próprios desde esse ponto comum. O diff de `2f3ca52` foi inspecionado e não foi integrado automaticamente: ele reduz os gráficos a duas plataformas e remove o roteiro e a fotografia operacional que permanecem no branch local.

## Atualização da entrega e fila — 25/10/2026, 01:21 UTC

A consulta somente leitura mais recente confirmou sete pares de coleta/análise completos com `0:0`, mas ainda aguardando revisão científica e fora da base de 20 jobs. O controlador 833011 segue em execução; a revisão 833015 e pares de Poti2, Draco3 e Grace2 estão pendentes. Tupi4 ainda não aparece no índice operacional. Detalhes: `docs/scientific-validation-20261025/calibration-state-20261025T012142Z.json` e caderno científico.

O deck atualizado contém 9 slides para 12 minutos: gráficos H2D/D2H dos seis nós J=3/N=30, calibração exploratória em tabela separada, diagnóstico selecionado em Poti2, limites de precisão e declaração de IA. A versão reconstruída passou em 4 testes específicos, foi inspecionada slide a slide no Keynote e a suíte completa passou em 27 testes. A preparação `.tgz` desta versão ainda depende de commit, extração limpa e conferência de hashes. A revisão crítica está em `docs/VALIDACAO-CIENTIFICA-ETAPA2-ETAPA3-2026-10-25.md`; a aderência às aulas está em `docs/ADERENCIA-AULAS-LUCAS.md`. O RMarkdown foi reexecutado uma vez em Slurm/Guix na campanha Tupi4; não se afirma render completo de todas as campanhas/análises nem reprodução física. Ver recibo e definição de escopo em `docs/REPRODUTIBILIDADE-ETAPA2.md`.

O pacote `../entregas/CMP223-Etapa2-preparacao-20261025T021300Z.tar.gz` foi gerado do commit `7614c4be1497bf031d4964aafee3de14438b1f83`. O SHA-256 externo é `bbed6652876851fa92db431367912681f4c70bcf3a424377595152091de20690`; após extração limpa, os 1.987 hashes do manifesto passaram. A preparação inclui arquivos rastreados desse commit e seis jobs suplementares exploratórios, não o runtime Guix externo. A validação foi registrada após a geração, por isso este registro está no commit seguinte.

### Estado PCAD atualizado — 25/10/2026, 02:41 UTC

Sete de 110 coletas planejadas estão tecnicamente completas e permanecem fora da base revisada até revisão científica. O controlador 833011 segue ativo; Poti2 e Grace2 aguardam recursos. Draco3 833051 tem bloqueio explícito por associação de grupo à partição `draco`; a estimativa de início do Slurm conflita com esse motivo e não serve como ETA. Tupi4 ainda não consta no índice/fila operacional. A campanha não tem data de conclusão confiável. Evidência e comandos: `docs/scientific-validation-20261025/calibration-state-20261025T024109Z.json`; registro interpretativo em `docs/CADERNO-CIENTIFICO-2026-10-24.md`.

O pacote revisado foi regenerado do commit `51a0d0b9352b89a92181094c8ab8f789d3b5df2a` em `../entregas/CMP223-Etapa2-preparacao-20261025T0241Z.tar.gz` (SHA-256 `4d48de38aa676607a12703eac26ccc0d013d3cefcc5a6e4b9734e92da86aea4a`). A extração limpa passou nos 1.989 hashes do manifesto; PPTX final tem 13 slides e o suplemento permanece exploratório, `formal=false`. A validação está registrada no caderno após a geração.

### Auditoria dos resultados de calibração — 25/10/2026

Os sete pacotes foram recebidos via SFTP e passaram na checagem técnica independente: hashes externos/remotos e internos, plano v2, 21 fontes fixadas, `source.diff`, 160 condições × 30 medições e status das operações. Cinco warm-ups por condição foram excluídos do CSV; as 33.600 linhas são tempos medidos, não aquecimentos. A tabela de B=256 MiB/K=1 pode ser usada como resultado exploratório separado: pinned teve ΣB/ΣT maior nos sete nós nas duas direções. Limites: J=1, H2D sem checagem direta de conteúdo e revisão científica pendente. A nova seção do manuscrito e o slide 8 mantêm a separação da base revisada de 20 jobs/89.600 medidas. O slide 14 traz a declaração de IA.

Na fotografia PCAD de 25/10 às 04:00:09 UTC, os mesmos sete pares seguem completos; 833011 continua `RUNNING` após 11h23, Poti2/Grace2 aguardam recursos, Draco3 833051 segue `PENDING` com restrição explícita de grupo na partição `draco`, e Tupi4 continua sem registro operacional. A fila não dá ETA confiável. Evidência: `docs/scientific-validation-20261025/calibration-state-20261025T040009Z.json`. Não houve lançamento de benchmark nem mudança em jobs.

Histórico das preparações e suas validações está registrado no fim de `docs/CADERNO-CIENTIFICO-2026-10-24.md`. Para a versão vigente, use somente o artefato e o SHA-256 indicados no início deste índice; cada pacote tem seu próprio manifesto e precisa ser revalidado depois de qualquer alteração.

## Moodle e estado PCAD rechecados — 25/10/2026, 14:57 UTC

A sessão autenticada permitiu leitura direta da Aula 13: capítulo de 19 páginas e PDF de slides de 79 páginas/builds. A validação aplicada ao projeto e seus limites estão em `docs/ADERENCIA-AULAS-LUCAS.md` e `docs/VALIDACAO-CIENTIFICA-ETAPA2-ETAPA3-2026-10-25.md`. Prazos confirmados: Etapa 2 em 08/11/2026 às 23h59 e Etapa 3 em 13/12/2026 às 23h59; Grupo H, sem envio registrado na consulta. O pacote não foi submetido.

A fila Slurm, observada por leitura somente às 14:57:32 UTC, mantém oito pares completos fora da base revisada e o controlador 833011 `RUNNING` após 22:21:07. Poti2 833023 e Tupi4 833110 aguardam recursos; análises 833024, 833052 e 833111 dependem das respectivas coletas; revisão 833015 depende do fluxo. `scontrol` confirma Draco3 833051 pendente por associação de grupo à partição `draco`. Nenhuma ETA é confiável. Evidência: `docs/scientific-validation-20261025/calibration-state-20261025T145732Z.json`. Nenhum job foi iniciado, retomado, cancelado ou alterado.

## Estado PCAD atualizado — 25/10/2026, 16:02 UTC

Consulta somente leitura em SecureCRT: oito de onze pares continuam completos. Poti2 833023 começou às 15:59:39 UTC e estava `RUNNING` havia 2:36; ainda sem resultado. O controlador 833011 estava `RUNNING` havia 23:25:49. Tupi4 833110 aguardava recursos e Draco3 833051 permanecia `PENDING` pela restrição de grupo da partição. Análises/revisão continuam dependentes. Nenhum job foi alterado ou submetido e nenhum dado entrou na base principal. Evidência: `docs/scientific-validation-20261025/calibration-state-20261025T160215Z.json`. A preparação atual contém este estado e foi validada após extração.


## Estado PCAD/Poti2 mais recente — 25/10/2026, 16:46 UTC

A consulta autenticada de leitura confirma nove pares completos (43.200 medidas); Poti2 833023/833024 concluiu. O conjunto foi auditado e produz 720 contrastes descritivos, sem ser incorporado à base principal de 20 jobs. Controlador 833011 `TIMEOUT`; revisão 833015 `FAILED` por asserção que exige a coorte completa; Draco3 833051 bloqueado por grupo na partição; Tupi4 833110 aguarda recursos. Ver `docs/scientific-validation-20261025/calibration-state-20261025T164600Z.json` e `docs/scientific-validation-20261025/calibration-failures-20261025T164600Z.md`. A Etapa 2 aparece no Moodle como Grupo H, prazo 08/11/2026 às 23:59 e “Nada foi enviado”. A parcial requer o diretório `.tgz`; não consta PDF separado como requisito.
