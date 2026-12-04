# Revisão e consolidação — 23/10/2026

Releitura direta de Projeto.pdf e do PDF da proposta dentro de hhermany-corrigida.tar.gz. Hashes em manuscript/references/stage1-comparison.json. H2D principal e D2H complementar preservados; mudança de janela para sincronização final explicitada; aquecimento não fracionado por direção esclarecido; planejamento N/J separado; razão PCIe contextual.

Auditoria revelou três campanhas selecionadas com hash nativo/ldd registrados e seis sem esse bloco ampliado. Os três hashes foram comparados a executáveis arquivados e coincidem. A tabela software-evidence-v2 distingue metadados observados de ligação verificada ao binário. Não reescrever manifestos antigos ou presumir bibliotecas de carga dinâmica.

Figura entre-jobs: margens esquerdas ampliadas e resolução aumentada para melhorar separação dos títulos/ticks. Números/tabelas não foram alterados por essa mudança gráfica. Validação numérica e inspeção visual são separadas.

Novo caderno relatorio-parcial.Rmd reúne texto interpretativo, figuras reconstruídas, planejamento, sensibilidade e proveniência. Renderização Guix via job832819, versão042830Z; ainda conferir status e apresentação visual. Não declarar interpretação humana validada pelo autor; relatório exige sua revisão antes da entrega.

Consolidação de evidências: archive de24baterias e provaGuix041721Z incorporados a reproducibility/evidence-archives; PDFs de requisitos/proposta preservados em references. Versão final deve conter a integralidade necessária ao TF, incluindo apresentação e runtime disponibilizado uma vez; o pacote de preparação não será rotulado como entrega final. Sem commit/push/envioMoodle.

Estado de pilotos na consulta01:28: primeiro cidiaN30 concluído e analisado, ainda aguardando revisão local; segundo832817/análise832818 em execução/dependência, run20261023T042728Z-dccba608. Controlador832811 segue; hype832816afterok832811. Beagle832807/808 e blaise832809/810 ainda aguardam. Não duplicar.


## Verificação final da consolidação

Job832820: GUIX_PARTIAL_NUMERIC_REPRODUCTION_PASS,12tabelas+noveambientes e relatório renderizado;356hashes internos eSHAexterno conferidos após download. HTML em manuscript/rendered/relatorio-parcial.html, origem043415Z explícita. Tabelas revisadas no painelestreito, cabeçalhosabreviados, códigoexpansível; quatrofigurasincorporadas. Margensdasduasfigurasentrejobsampliadas. Semalterarresultadosnuméricos.

Correção de inventário multiGPU: driver associado ao BusID do benchmark com normalização hexadecimal, não à primeiraGPU listada; cidia/hype5/saude agora têm a versão corretamente extraída do inventário do dispositivo correspondente. Binário/lddcontinua3/9campanhasselecionadas, limiteexplicitado.

Primeirojobcidia832813/832814 validado localmente:4800medições/160condições/N30,411hashes internosPASS, B/Tconferido. Pinnedmenormédia63/80pares; setecondiçõesCV>10%,duas|lag1|>0,5,umcontrasteentre metades>10%; sinalizadoresdescritivos, semexclusãooucausalidade. Aguardar trêsjobs para análiseentreexecuções. Dados e revisão em etapa2-resultados/consolidacao-2026-10-23/cidia-primeiro-job-review.

Atualização01:42: doisjobs cidiaN30baixados e validados4800cada/160condições,411hashesinternoscada;9.600medidasnovas,aguardarjob3paraJ3. Job3832821/832822,run20261023T043957Z-847c5a72. Controller832811ativo;saude/siriusaseguir,hypecontroller832816afterok. Beagle832807/808,blaise832809/810pendentes. Bundleconsolidado044030ZS8c34bf297f09729b277791363694b844b85aad72b5d27e65a2157b7cb273c94a,920arquivos,12tabelas+noveambientesreplayLOCALPASSemextraçãolimpa. ContémHTMLrevisado,PDFproposta/requisitos,provasarquivadas24baterias/Guix. HTMLveiodobundle043415ZGuix832820PASS,356hashesinternos;READMEeproveniênciadistinguemversões. Servidorlocal8765session63664mantidoparapreview;tabreportTabentregável. Semcommit/push/Moodle.
