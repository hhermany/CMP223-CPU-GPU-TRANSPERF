# Revisão e sensibilidade — fechamento desta rodada

Usuário pediu executar revisão pela rubrica, referências, interpretação, sensibilidade e critérios, e ao final informar jobs/partições/previsões. Não foram submetidos/cancelados jobs nem feitas alterações administrativas. Consulta PCAD por SecureCRT registrada às00:15:47de18/10/2026(SãoPaulo). Sem commit/push/envio; apresentação permanece adiada.

## Produzido

- REVISAO-RUBRICA-E-DECISOES-2026-10-18.md: pesos conferidos, evidências/lacunas, afirmações auditadas e critérios para aceitar baterias/fechar controles/N/J. Não é previsão de nota ou aprovação formal.
- CADERNO-INTERPRETACAO-2026-10-18.md: hipóteses, suporte/contradições, limites e observações futuras necessárias.
- manuscript/references/referencias-verificadas.bib e fontes-verificadas.json: cinco materiais locais com capa/metadados/hash. Autoria capa versus metadados diverge em duas apresentações; mantida explícita. Ano de criaçãoPDFnão foi usado como ano de publicação. Créditos/dados editoriais ainda a confirmar.
- analysis/sensibilidade-pilotos.R: quatro escolhas de classes, resumos média/mediana e média(B/T)/ΣB/ΣT. Primeira execução teve erro de sintaxeR(else sem espaço), preservada comlogs e saída parcial; corrigida e executada em pasta nova v2. Sem nova coleta.

## Resultados e validação

Média/mediana invertem direção descritiva pinned/pageable em15/240pares lunaris e0/240poti2. Diferença máxima relativa média das taxas versusΣB/ΣT:19,0066%/13,5804%; medianas0,0396%/0,2686%. Não é teste estatístico nem evidência de erro de um estimando. Conferência independente emPythonrecalculou contagens e máximos a partir dosCSVbrutos:PASS.

Duas figuras2400×1800foram inspecionadas visualmente. Terceiro job poti2FDproduziu67classes para30observações; classes finas alteram a aparência. Contagem de picos internos de barras é apenas diagnóstico, não número de modos populacionais; bordas/platôs não estão incluídos nesse contador. Não identificar mecanismo causal pela figura nem apagar extremos.

Resultados estão em etapa2-resultados/sensibilidade-2026-10-18-v2 e cópia manuscript/sensitivity; texto atualizado com resultados/figuras. Rawdos seis jobs permanece no pacote da análise entre jobs. Execução localR4.6.1, não análiseGuixnova.

Pacote atualizado: entregas/CMP223-Etapa2-preparacao-20261018T031459Z.tar.gz
SHA256ebc74c615f5abe53fa435c44d1afa3ca1fcd980d49f31929053ec4a6351a1a72

768arquivos de entrada verificados e reprodução em diretório novo passou: seis tabelas da análise entre jobs, quatro tabelas de sensibilidade e proveniência dos sete ambientes. Logs/retorno/comparação/R-session em etapa2-resultados/reproducao-limpa-20261018T031459Z; prova .tar.gz.validation.json. Não é pacote final nem validação física/Guix.

## Fila

Dez jobs próprios pendentes, nenhum rodando na consulta. squeue --startN/Apara todos. Grace832072(Resources) e análise832073; lunaris832015(Priority),832018/832020(dependências), análises832016/832019/832021e revisão832022; stage-tupi832076depende da análisegrace. Sharedtem seis jobs dependentes. Tupi ainda será submetido pelo stage, não possui novo jobGPUagendado. Beagle/blaise ainda sem jobs próprios nesta consulta.

Referências de término das alocações de terceiros,18/10SãoPaulo: grace2 00:19:06; tupi4 05:32:35(primeiro entre tupi na consulta); blaise13:45:42; beagle15:59:56; lunaris18:22:50. Não são previsões garantidas de início nosso. Tupi6mudou de ocupação e agora tem alocação até19/10às00:13:57, mostrando instabilidade da estimativa de liberação. Fonte completa local queue-review-20261018T031547Z.json e tabela JOBS-E-PREVISOES-2026-10-18.md.

Campanha formal segue bloqueada; N/J, quatro famílias e diagnósticos não foram declarados concluídos. Reconsultar fila antes de agir.
