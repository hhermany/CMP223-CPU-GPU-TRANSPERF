# Avanços locais — 18/10/2026

Usuário autorizou atividades que não dependem da fila. Esta rodada não consultou servidores nem submeteu jobs; não atualizar o estado das filas por inferência. Apresentação continua adiada. Referência anterior: REDACAO-ANALISE-E-PACOTE-2026-10-17.md.

## Ambiente descrito a partir de evidências

Novo scripts/gerar_ambientes_pilotos.py valida sete campanhas selecionadas, identificaCPU/GPU/BusID/kernel/link observado/NUMAvisíveis e gera Markdown+JSONcom hashes das fontes. Fontes copiadas integralmente em manuscript/evidence/inputs para reconstrução independente; source-index.json identifica entradas relativas. A tabela foi incorporada ao texto por marcadores, preservando a discussão. São sete ambientes observados, não cobertura completa das onze famílias. Modelo genéricoAMDRadeonGraphics no sirius permanece genérico; PCIe do cidia fica indisponível porque seu manifesto só preserva sysfs_path unavailable. Não usar dados de outra execução para preencher esse campo silenciosamente.

Texto atualizado: manuscript/etapa2-parcial.md. Não foram inventadas versões de driver/compilador: constam dos inventários/logs, ainda sem quadro consolidado de versões neste texto. Parâmetros externos e limitações permanecem explícitos. Snapshot local do fluxo inclui texto/figuras/metadados, mas ignora manuscript/**/inputs para não duplicar dados históricos em cada nova bateria. Builder do pacote inclui essas entradas, pois são necessárias à reprodução da tabela. Alterações locais ainda não implantadasPCAD.

## Guix preparado, sem alegar execução

scripts/validar_parcial_em_guix.py confere ambiente e manifesto do pacote e prepara reprodução da análise em namespace privado, somente após alocaçãoSlurm. Guarda argumentos/stdout/stderr/ambiente/status/pacote, sem benchmarkGPU e sem instalação. CLI e sintaxe preparados; execução real Linux/Guix permanece pendente de vaga. Instruções: VALIDACAO-PARCIAL-GUIX-PREPARADA.md. Não chamar essa preparação de validação emGuix aprovada. Onze testes de proteção locais passaram; código novoGuix foi apenas compilado sintaticamente, não executado.

## Novo pacote e teste limpo

entregas/CMP223-Etapa2-preparacao-20261018T030520Z.tar.gz
SHA2564d09ca48b86bf4f64a54fc95928039d4f801a98def5436d7cc0807ece3f03652

Contém752arquivos verificados: texto, fontes, análise de seis jobs, sete campanhas para ambiente (sobreposição com os seis jobs), figuras/logs e roteiros. Não é arquivo integral de todas as campanhas, runtimeGuix ou entrega final. Pacote anterior validado continua preservado; ultima-preparacao.json aponta esta versão.

Extração em diretório novo/tmp e execução do comando único passaram: seis tabelas numéricas (960/320/480/960/12/12linhas) e proveniência das sete plataformas reproduzidas. Tolerâncias relativas1e-10/absolutas1e-12, mesmoRlocal4.6.1. Saída e erros, comando/retorno, versãoR, comparação e pacote reconstruído preservados em etapa2-resultados/reproducao-limpa-20261018T030520Z. Prova vinculada ao hash externo em .tar.gz.validation.json. Isso não demonstra reprodução física ou execução desta nova análise emGuix.

## Ponto de retomada

Sem nova coleta e sem nova conclusão sobre anomalias/N/J. Consultar noPCAD os IDs já registrados antes de novas submissões: grace832072/832073, stage-tupi832076 e cadeia lunaris832015–832022. Esse é estado histórico, não consulta atual. Para continuar localmente, revisar texto/rubrica/bibliografia; para concluir a validaçãoGuix, usar roteiro novo quando houver vaga e conferir os artefatos resultantes. Sem commit/push/envio aoMoodle.
