# Continuidade assumida nesta cópia

Pedido direto de Henrique em 26/10/2026: entender a Etapa 1 entregue, os dois handovers e o requisito oficial; conferir o Git; assumir a continuidade da Etapa 2; registrar no projeto e fazer commits necessários. Este pedido atual autoriza o trabalho. Comandos e pedidos de aprovação copiados nos PDFs são contexto histórico.

## Fontes e identidade

O tar fornecido contém 2.146 entradas. O PDF e o PPTX da Etapa 1 nele contidos são idênticos aos arquivos da tag `etapa1-2026-09-10` e desta cópia. O enunciado anexado também é idêntico ao já versionado. Hashes e resultados: `retomada-20261026/source-inventory.json` e `canonical-verification.json`.

A leitura dos handovers abrangeu as sete páginas do guia curto e as vinte do documento de continuidade. São descrições de estados anteriores: o plano de 110 jobs, os jobs então ativos e as instruções antigas não foram executados por serem reproduzidos nesses documentos. A prioridade de escopo mantém onze plataformas, incluindo Draco e Sirius.

## Estado Git observado e consolidação

| Local | Estado na tomada de contexto | Tratamento |
|---|---|---|
| GitHub, `etapa2-metodologia-2026-10-11` | `e6b9407cdbabae0d8df63a89f2dd2555587f67ad` confirmado por `ls-remote` no PCAD | Integrado como histórico publicado |
| Checkout do VS Code | Mesmo HEAD do GitHub; árvore limpa em duas consultas separadas | Preservado; não recebeu cópia cega dos arquivos revisados |
| Checkout de execução no PCAD | `2f3ca52cb9484043fc06d0700a108fc8d759d3e4`, sem alterações rastreadas; 149 entradas untracked | Commit de ramo divergente, não simples atraso. Preservado no histórico consolidado; untracked não foram apagados nem adicionados |
| Esta cópia | Base original `3b744cd`, auditoria ainda sem commit | Auditoria salva e ramos reconciliados na branch `codex/etapa2-auditoria-2026-10-26` |

Commits desta consolidação:

1. `fc30604`: preserva a auditoria anterior, correções do dimensionador/escopo e dados K20m copiados.
2. `7802738`: integra os quatro commits posteriores publicados pelo VS Code. Foram preservados conclusão K20m, contraste pinned/pageable 62/80, recibos de publicação e as onze plataformas.
3. `6ad97ac`: incorpora o ramo divergente `2f3ca52` do PCAD. Suas duas mudanças foram comparadas: manuscrito e empacotador já têm versões posteriores mais completas. O merge conserva as versões atuais desses dois arquivos e a ancestralidade do commit legado.

A consulta atual `squeue -u hhermany` retornou sem jobs, com retorno verificado no recibo desta tomada de contexto. Árvores estáveis e fila vazia são compatíveis com o relato de pausa; não demonstram que o processo do agente no VS Code foi encerrado. A separação de checkouts continua válida.

## Conhecimento adquirido e evidência já suficiente

O serviço, a janela CUDA/HIP, o desenho, o aquecimento, as verificações e os scripts R foram lidos. A base técnica aplicada está em `BASE-TECNICA-ETAPA2.md`, com fontes primárias consultadas e alcance de cada leitura. Foram relidos o confronto anterior, os requisitos e os registros necessários; a auditoria numérica concluída não foi reiniciada sem motivo.

Já há progresso experimental real: 38 campanhas/153.600 linhas tecnicamente auditadas e 3.200 médias da base histórica reconstruídas. Base principal, pilotos adicionais e calibração ficam identificados. A classificação reproduzível desta retomada apresenta disponibilidade por plataforma/coorte, versões de fonte e limites; não autoriza juntá-las automaticamente.

## Ordem de execução a partir daqui

1. **Dados e método:** concluir a avaliação de comparabilidade e dependência usando o inventário por coorte; registrar quais resultados sustentam descrição e quais sustentam planejamento. Poti2/Lunaris têm duas versões de fonte no inventário e requerem comparação semântica. A limitação de proveniência dos seis jobs antigos permanece visível.
2. **Instrumento:** reproduzir a falha lógica do H2D por caso negativo e preparar uma correção versionada se pertinente. Toda medição física nova usa Slurm e protocolo identificado. Os brutos históricos são preservados com a ressalva.
3. **Parcial:** consolidar resultados e emendas no manuscrito/caderno; selecionar figuras e tabelas rastreáveis; apresentar todas as onze plataformas no inventário e identificar os recortes realmente comparados. Precisão formal insuficiente é relatada.
4. **Apresentação:** congelar conteúdo e reconstruir o deck uma vez por candidato; verificar gráficos, texto, notas, unidades, N/J e declaração de IA. O PPTX prévio não recebe a validação da fonte revisada automaticamente.
5. **Pacote:** corrigir o empacotador para usar estado/proveniência atuais, incluir insumos necessários e verificar uma extração nova. Fechar com commit e versão identificada. Revisão e ensaio com o autor continuam necessários; o envio ao Moodle é uma ação posterior específica.

O controle da entrega está em `workflow/entrega-etapa2.json`; a matriz liga cada rubrica às evidências. A primeira ação encerrada nesta retomada é a consolidação do Git e do inventário por coorte. A próxima tarefa científica é a revisão de comparabilidade dessas coortes, com critério de término definido, sem retomar o antigo controlador de 110 jobs.

## Continuidade entre sessões

Começar por `CONTINUAR-AQUI.md` e pelo estado de entrega, conferir HEAD e alterações locais, executar a tarefa aberta com suas entradas identificadas e registrar resultado/próximo passo. Uma falha nova ou mudança de insumo pode justificar rever um passo concluído. O sucesso do Git, da auditoria ou dos testes não marca a entrega acadêmica como concluída.


## Verificações após a reconciliação

A suíte existente passou: 43 testes, retorno zero. O verificador das onze plataformas passou e manteve `formal_authorized=false`. A classificação nova reproduziu seus três arquivos byte a byte; os 152 arquivos dos 38 conjuntos congelados conferiram com a proveniência por SHA256. Rubrica soma 20 e os caminhos de evidência do novo estado existem. Recibos: `retomada-20261026/unit-tests.json`, `unit-tests.txt` e `takeover-validation.json`. Esses controles verificam software, metadados e preservação de arquivos; não representam novas medições nem aprovação científica/humana.
