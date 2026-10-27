# Continuar o CMP223 sem reiniciar o trabalho

## Passagem solicitada para o Claude

O autor pediu commit/push do trabalho incompleto e passagem para outro assistente. Ler [HANDOFF-PARA-CLAUDE.md](HANDOFF-PARA-CLAUDE.md) para caminhos exatos das cópias, arquivos versionados, itens ignorados e pendências. A cópia completa atual está neste checkout do Mac; o snapshot experimental PCAD e o checkout antigo do VSCode são versões diferentes. Nenhuma nova campanha ou reconstrução de slides foi iniciada nesta passagem.

## Validação e próxima tarefa vigentes

Ler [DECISOES-ANTES-DA-APRESENTACAO-ETAPA2.md](docs/DECISOES-ANTES-DA-APRESENTACAO-ETAPA2.md). A identidade dos arquivos exatos da Etapa1 foi reconferida. O novo caderno `manuscript/base-cientifica-v3-20261026/CADERNO.md` contém curvas centrais e800 contrastes pareados das quinze coletas preservadas. O coletor local foi corrigido para metadados do protocolo executado; os quinze manifests antigos e o snapshot PCAD não foram reescritos. A prioridade seguinte é implantar a onda Cidia/Sirius em novo snapshot com plano P20 e duração integral por host, vinculando índices/falhas existentes. Ainda não houve submissão ou nova coleta. Não reconstruir slides/pacotes nem repetir a auditoria histórica em lugar dessa implantação.

## Parecer vigente: candidata em revisão

Ler primeiro `docs/PARECER-CRITICO-ETAPA2-20261026.md`. A validação técnica anterior não certifica a qualidade acadêmica. A seleção de resultados, demonstração dos métodos e direção N/J da Etapa 3 precisam de revisão. A branch padrão GitHub `main` não contém a revisão; não a considerar entregue apenas por existir no ramo Codex.

## Entrada atual

Ler `PROJETO.json`, este arquivo, `workflow/entrega-etapa2.json`, `docs/COMPARATIVO-ETAPAS-1-2-3.md` e `docs/FUNDAMENTACAO-AMOSTRAGEM.md`. Conferir branch/HEAD/árvore e executar `python3 scripts/verificar_estado_projeto.py --require-clean`. A branch consolidada é `codex/etapa2-auditoria-2026-10-26`. Não sobrescrever checkouts antigos do VSCode/PCAD. Edições, commits/publicação e campanhas estão autorizados; Moodle exige pedido específico.

## Decisão metodológica atual

O autor solicitou justificativa concreta de contagens, N/J e tempo Slurm. O plano científico revisto é `workflow/plano-amostragem-v3-revisado-20261026.json`: **piloto J20/N30**, com orientação de Kalibera/Jones e tolerância explícita para incerteza do desvio, seguido de escolha de N/J pelo custo e precisão antes da campanha final. O teto1,4 é escolha de planejamento declarada, não regra de Jain. O J8 original é proveniência operacional imutável; não encerra o dimensionamento.

**Novas submissões estão retidas** por `workflow/revisao-metodo-v3.json`, também instalado no snapshot PCAD. O dispatcher verifica essa retenção. Não iniciar o coordenador antigo. A próxima ação é implantar o plano revisto em novo snapshot, relacionando os pilotos compatíveis e usando tempo completo por host. Jobs já enviados continuam; consultar a fila antes de qualquer ação. Não modificar arquivos que `source.json` dos jobs ativos verifica.

## O que está concluído

- Etapa1 PDF/PPTX idênticos à tag; o Git inteiro do tar divergia. Inventário/transcrição preservados. Config/entrada atuais incluem as onze configurações; Snakefile/config antigos foram arquivados.
- Auditoria histórica encerrada:38 campanhas v2/153.600 observações,3.200 médias reconstruídas. Coortes separadas; Draco/Sirius preservados. Brutos no arquivo versionado de 38 campanhas. Não repetir a auditoria sem mudança de input ou pergunta nova.
- Aulas recebidas e Aula19 estudadas;33 figuras reais por API. Modelos quantitativos:5.760 previsões em jobs retidos, falhas dos modelos globais relatadas. Projeções v2 não são orçamento v3 ou jobs restantes.
- Diagnóstico legado833252/833253; versão limpa v3 validada833261/Cidia e833262/Sirius:264 casos de falha detectados e512 observações positivas/backend. Não demonstra erro físico histórico. V3 mudou preparação e permanece separado de v2.
- Deck ativo definido em `PROJETO.json`: **10 slides totais para 10 minutos, sem apêndices**, no modelo mais recente do VS Code (26/10, 10h20). PDF com as mesmas dez páginas; roteiro de 9min20s e cálculos completos nas notas. Versões de 29/13 slides são históricas. Não ampliar o deck por causa de novos detalhes.

## Evidências v3 e execução

Fonte do lote já submetido:commit `3266ab97b5900be84cadc951aaeb2c115c1e99b9`, diretório `/home/users/hhermany/cmp223-v3-campanhas-20261026T200145Z`. N30/warm-up5/grade160; alocação exclusiva, uma CPU permitida registrada/vinculada, clocks observados sem fixação. Há onze plataformas no escopo; o primeiro lote envolve Cidia/Sirius/Saude/Draco3.

- `v3-start-20261026.tar.gz`:validação limpa e três primeiras coletas/14.400 observações; arquivo imutável.
- `v3-review-20261026.tar.gz`:oito jobs completos/38.400 observações, recorte usado em `manuscript/fundamentacao-20261026/`; tempo e exemplo reproduzíveis por `analysis/fundamentar_campanha.py`.
- Draco833268:timeout20min, parcial preservada separadamente e fora da amostragem. Retry833275 e segundo índice833277 completaram em22min42s/22min41s, ambos originalmente com teto60min. Dados íntegros no recorte `v3-progress-20261026.tar.gz`,12jobs/57.600 observações. A janela derivada para o próximo Draco é30min; Cidia/Saude/Sirius20/20/10min. Dispatcher lê a tabela por host; a retenção permanece até implantar J20.
- `workflow/estado-campanhas-v3.json` e consultas datadas são históricos até nova consulta. Recibos e brutos novos devem ir para novo arquivo, sem sobrescrever os anteriores.

## Próximas ações objetivas

1. Consultar squeue/sacct e resultados do lote. Preservar completos e falhas com IDs/hash; não repetir índices automaticamente. Respeitar normal10 tarefas submetidas/5 executando e uma coleta por host.
2. Implantar o plano J20/N30 revisto em novo snapshot de execução; revisar duração/controles próprios de cada host. Só então retirar a retenção. Não promover J15 pontual,20/48/etc histórico ou J20 piloto à amostra formal.
3. No piloto fixado, revisar sequência/deriva/dependência e custos; documentar N/J/seed/população antes da campanha separada. Pilotos ficam fora da média final. Fechamento técnico, execução e precisão observada são estados diferentes.
4. O enunciado não estabelece mínimo numérico de jobs. Isso não certifica a prontidão da parcial: mostrar resultados das métricas principais, métodos aplicados e um caminho viável para a final continua necessário. Os 220 jobs são o orçamento proposto de piloto J20, não a quantidade final suficiente. Recorte final da apresentação: 15 completos/72.000 observações, fila vazia em 26/10 às 19:05 BRT; 205 pilotos ainda por concluir, sujeitos à implantação do plano. Não aguardar a campanha inteira para entregar a parcial.
5. Pacote da parcial:usar recibo por hash/commit após extração e reexecução. Ensaio/revisão do autor e envio Moodle não foram realizados. A entrega parcial pode relatar honestamente que o dimensionamento final continua em andamento.

## Organizacao de git - 27/10/2026 (Claude, via controle de tela no SecureCRT)

49. Branch de trabalho correta agora: `etapa2-auditoria-2026-10-26` (local e `origin/codex/etapa2-auditoria-2026-10-26`), commit mais recente `2da0e20`. Removidas: branch `etapa2-metodologia-2026-10-11` (local e remota) e os refs soltos `codex-local/etapa2-90316d7` e `codex-local/etapa2-status-e6b9407`. Nada foi perdido: confirmado com `git log <ref> --not etapa2-auditoria-2026-10-26` que todas tinham zero commits exclusivos (conteudo ja estava contido na branch atual).
50. Dados que so existiam em disco no PCAD (`workflow/`, `campaigns/`, `analysis/validar_R_multino.py`, `controle-trace.R`, `docs/diario/`, `scripts/submeter_controle_trace.py`) foram commitados e enviados ao GitHub. `runs/` e `environments/` (2.3G e 11G de artefatos operacionais locais) foram adicionados ao `.gitignore`: continuam em disco, nao fazem parte do versionamento.
51. `main` nao foi tocado (segue em `17fd634`, igual ao GitHub). Nenhum merge foi feito: a trava do parecer critico (`docs/PARECER-CRITICO-ETAPA2-20261026.md`) continua valendo ate corrigir as lacunas cientificas/de apresentacao.
52. Para qualquer sessao de IA que continuar este trabalho: a branch ativa e unica para a Etapa 2 e `codex/etapa2-auditoria-2026-10-26`. So existem 3 branches no repositorio: essa, `main` e `pcad-guix-slurm-automation` (infraestrutura Guix/Slurm, nao relacionada, nao mexida). Detalhes completos da operacao de limpeza no Project do Claude, doc `claude/organizacao-git-2026-10-27.md`.

## Mescla de etapa2-entrega - 27/10/2026 (Claude, via controle de tela)

53. A branch `etapa2-entrega` (8 commits, criada pela sessao do VS Code a partir do mesmo handoff 894a5c1, construindo o deck `CMP223-Etapa2-Entrega.pptx` e a figura de resultado principal com dados da base v3) foi mesclada em `etapa2-auditoria-2026-10-26` sem conflitos (merge automatico, nenhum arquivo em comum com os commits de limpeza de git). Commit de merge `9f8f36e`, enviado a `codex/etapa2-auditoria-2026-10-26`.
54. A partir de agora ha uma unica branch de continuidade: `codex/etapa2-auditoria-2026-10-26`. `etapa2-entrega` fica preservada no GitHub como historico (nao apagada, mesma filosofia de dados imutaveis), mas nao deve receber novos commits - qualquer sessao de IA que a tinha como referencia deve sincronizar com `codex/etapa2-auditoria-2026-10-26` dali em diante.
55. `PROJETO.json` apos o merge: `presentation.path` agora aponta para `CMP223-Etapa2-Entrega.pptx` (o deck anterior de 10min vira `source_deck`/referencia). `pdf_status: PENDING_AUTHOR_EXPORT` - o PCAD nao tem conversor PPTX->PDF instalado; o Henrique precisa exportar o PDF manualmente a partir do pptx quando for revisar.

## Correcao do verificador de estado + rename de branch - 27/10/2026 (Claude, via controle de tela)

56. `scripts/verificar_estado_projeto.py` estava quebrado: a checagem `if 'pdf' in pres:` (linha 39) disparava mesmo com `pdf: null` (chave presente, valor nulo - o caso normal apos a mescla da etapa2-entrega, com `pdf_status: PENDING_AUTHOR_EXPORT`), tentando `from pypdf import PdfReader` (modulo ausente, `ModuleNotFoundError`) e em seguida `r/pres['pdf']` com `pres['pdf']=None` (que tambem quebraria com `TypeError`). Corrigido para `if pres.get('pdf'):`, que so valida o PDF quando ha de fato um caminho preenchido. Commit `17e0312`.
57. Pacote `pypdf` (6.21.2) instalado via `pip3 install --user --break-system-packages pypdf` no `$HOME` do hhermany no PCAD (nao em escopo de sistema - nao afeta outros usuarios). Necessario para quando o Henrique exportar o PDF manualmente e o script `verificar_estado_projeto.py` precisar comparar paginas do PDF x slides do pptx.
58. Branch local renomeada de `etapa2-auditoria-2026-10-26` para `codex/etapa2-auditoria-2026-10-26` (`git branch -m`), batendo exatamente com `state['branch']` em `PROJETO.json` e com o nome no GitHub - o proprio `verificar_estado_projeto.py` checa `branch==state['branch']` literalmente e estava falhando por essa diferenca de nome local vs remoto. Upstream tracking preservado (`origin/codex/etapa2-auditoria-2026-10-26`). Daqui para frente, push direto: `git push origin codex/etapa2-auditoria-2026-10-26` (sem refspec de renomeacao).
59. `python3 scripts/verificar_estado_projeto.py --require-clean` agora roda limpo: `status: PASS`, `platforms: 11`, `git_clean: true`. Pendencias legitimas que o script reporta (nao sao bugs): `scientific_inference_approved: false` e `human_review: PENDING` - aguardam decisao humana (Henrique/Prof. Lucas), nao correcao de codigo.
