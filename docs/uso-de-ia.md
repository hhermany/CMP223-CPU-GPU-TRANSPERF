# Uso de inteligência artificial

Resumo vigente para a Etapa 3 (03/12/2026). A seção 9 do relatório é a declaração oficial; abaixo, o registro por
sessão desde a Etapa 1, mantido sem edição.

## Etapa 3 (21/11 a 13/12/2026)

- **Agentes:**
  - Claude Code (Anthropic, Claude Opus 5.5) constrói a entrega;
  - ChatGPT/Codex (OpenAI) revisa de forma independente (`docs/regras/fluxo-de-trabalho.md`, `.agents/skills/revisor-cmp223/`);
  - o Henrique decide e defende o trabalho.
- **Autonomia supervisionada:**
  - cada resultado vai para um commit;
  - nenhuma coleta começa sem o plano registrado e aprovado pelo autor;
  - nenhuma medição é sintetizada: todos os dados vêm dos jobs Slurm registrados em `dados/campanhas/`.
- **O que os agentes fizeram:**
  - o build da entrega: `entrega-e3/construir.sbatch` e `entrega-e3/R/`;
  - a verificação dos jobs, o modelo do experimento, as figuras, as tabelas e o caderno;
  - os slides (`entrega-e3/slides/gerar_slides_e3.py`) e a cola da apresentação (`scripts/gerar_cola.py`);
  - o relatório no template ACM.
  - Desde 03/12, a pedido do autor, o Claude Code também redige os textos de interpretação, conclusão e recomendações. Esses textos ficam marcados (`\rascunho{}` no relatório, `[REVISAR]` no caderno) para o autor reescrever com as próprias palavras, e o pacote final não sai com marcas.
- **Critérios de aceitação:**
  - todo número sai de script versionado (`entrega-e3/tabelas/numeros.csv` → macros do relatório);
  - o build reprova número digitado à mão (`scripts/auditar_numeros_digitados.py`);
  - toda afirmação aponta para um arquivo (`docs/TRILHA-DE-AUDITORIA.md`);
  - toda mudança de método é registrada antes da coleta que ela afeta;
  - os achados do revisor recebem um ID (R-NNN) e são corrigidos citando esse ID no commit.
- **Erros dos agentes corrigidos na E3:** cada um está registrado com data em `docs/CADERNO-ETAPA3-PILOTO-P20.md`.
  - a identidade visual do deck de 21/11, refeito a partir do deck da E2;
  - o histograma em contagem, passado para fração das medidas;
  - números digitados no material complementar, barrados pela auditoria e trocados por macro;
  - a sonda do relógio, que faltava na campanha final e foi medida nos 11 hosts.

# Registro por sessão (Etapas 1 a 3, até 02/12/2026)

## Atualização: apresentação de evolução e protocolo v3

O autor solicitou incorporar comparativos, achados, mudanças e planejamento ao PPT, corrigir a continuidade do Git e iniciar campanhas por host. O agente editou por importação o deck anterior, acrescentou quadros nativos e fontes científicas nas notas, organizou o contrato `historico/PROJETO.json` e a configuração das onze plataformas, preservando o histórico. Recriou por API os gráficos cujos workbooks o importador não manteve, usando as mesmas séries completas dos CSVs.

O agente implementou a versão limpa v3 CUDA/HIP, seu validador adversarial, o worker que reutiliza o coletor e um dispatcher leve de passagem única. Validou em Slurm833261/833262 e iniciou o lote finito por host. Esses dados e diagnósticos não foram misturados à base v2; o primeiro arquivo preservado contém três coletas/14.400 observações. Escreveu análise de planejamento e testes de quantis/projeções, sem produzir medições por IA. A escolha J8 é operacional e declarada; a decisão formal continua aberta.

Entradas: fontes e dados reais, requisitos/aulas, fontes primárias Jain/Kalibera-Jones e manual PCAD, estado efetivo do Slurm. Critérios: casos corretos/errados, hashes, grade, reexecução, comparação numérica, inspeção das renderizações e contrato de arquivos. Revisão/ensaio humanos e Moodle não executados.

---

# Uso de inteligência artificial

## Estado vigente da candidata revisada — 26/10/2026

O autor autorizou continuidade, edições, commits e uso do PCAD. O Codex desktop escreveu o comparativo integral da proposta/Git, `analysis/balanco_etapas.py`, o diagnóstico `scripts/validar_h2d_adversarial.py`, o gerador JavaScript do novo deck e o fluxo Python de pacote/reexecução. Também integrou texto, estado e guia de defesa. As entradas foram arquivos reais da Etapa 1, fontes/CSVs/manifests/logs preservados, aulas/enunciado e evidência dos jobs identificados; os handovers foram contexto histórico.

Houve novas execuções funcionais em GPU: Cidia/CUDA 833252 e Sirius/HIP 833253. O agente inseriu falhas controladas em fontes diagnósticas e comparou o legado com um protótipo forte. Esses 120 casos e seus tempos permanecem separados dos dados de desempenho. Efeitos, modelos, histograma e gráficos do deck foram calculados dos CSVs por APIs; não foram criadas ou corrigidas medições para favorecer gráficos, ajuste ou precisão. O protótipo não foi promovido silenciosamente a benchmark de produção.

Critérios: preservação/hash dos insumos, casos negativos/positivos, reexecução das transformações, comparação numérica, retenção de jobs para avaliação dos modelos e inspeção das treze renderizações. O deck atual é `CMP223-Etapa2-Parcial-revisada.pptx`; a declaração aparece no slide 10. Recibos em `docs/historico/entrega-revisada-20261026/`. Conteúdo, código e redação têm auxílio de IA; revisão técnica automática não é validação humana. O autor ainda precisa revisar a interpretação e ensaiar. Nenhum envio ao Moodle foi realizado.

As entradas abaixo preservam datas e estágios anteriores; referências a nove slides, ausência de nova medição ou materiais não reabertos descrevem aqueles momentos e não substituem esta atualização.

Esta declaração consolida o histórico declarado na proposta da Etapa 1 e o auxílio usado nas etapas posteriores; as contribuições, datas e limites ficam separados abaixo.

## ChatGPT

### Identificação e autonomia

Foi utilizado ChatGPT/Codex (OpenAI), um agente de linguagem e código, em modo semiautônomo. O autor definiu o objetivo, autorizou a leitura/edição do projeto e pediu a continuação da Etapa 2; o agente iterou sobre os arquivos, executou verificações locais e consultou estados do PCAD por uma sessão SSH já autenticada. Não houve aprovação humana passo a passo de cada alteração. O envio ao Moodle não foi autorizado nem realizado.

### Dados e materiais fornecidos

O agente consultou a branch Git `etapa2-metodologia-2026-10-11`, fontes e documentação rastreadas, dados/manifestos/logs de campanhas, evidências operacionais do PCAD, `Projeto.pdf`, materiais e índice de aulas do Moodle e artefatos da Etapa 1 fornecidos pelo autor. Também utilizou saídas de `squeue`/`sacct` e códigos/estados de jobs que ficaram registrados no SecureCRT. Nenhuma credencial foi incluída em arquivos do projeto.

### Método e critérios de aceitação/rejeição

Para afirmações sobre métricas, desenho, ambiente, fila e resultados, o agente cruzou o texto com código, CSVs, manifestos, hashes, registros operacionais e requisitos da disciplina. Conteúdo sem evidência direta foi removido ou qualificado como histórico, exploratório, pendente ou não estimável. Integridade do pipeline foi mantida separada de validade científica; jobs com `COMPLETED` não foram automaticamente aceitos; resultados com `J=1` não foram usados para afirmar precisão entre jobs; comparações entre plataformas não foram apresentadas como efeito causal. Sugestões de texto e código só são elegíveis quando preservam esses limites e podem ser reproduzidas a partir de fontes identificadas.

### Verificação e responsabilidade humana

Há verificações automatizadas e cruzamentos computacionais identificados nos respectivos relatórios, incluindo testes Python, hashes, conferência Python/NumPy e reprodução R/Guix documentadas. Esses controles não substituem a validação por um membro humano do grupo. A leitura final das interpretações, dos slides e do pacote pelo autor ainda está pendente; não se afirma que essa revisão humana já ocorreu. O autor deve verificar resultados e argumentos, editar ou rejeitar o texto e assumir a interpretação acadêmica antes de entregar.

### Artefatos com auxílio de IA

O auxílio foi parcial nas seções 1–7 de `manuscript/etapa2-parcial.md`, em revisões e tabelas de `docs/historico/REVISAO-CIENTIFICA-2026-10-24.md`, nos cadernos e mapeamentos metodológicos, em scripts auxiliares de análise/atualização de apresentação, nos slides da Etapa 2 e na documentação do pacote. Os resultados numéricos vêm dos dados e scripts identificados; a IA não gerou medições nem substituiu o benchmark. A declaração resumida também aparece no slide 9 do deck de nove slides ativos.

## Perplexity (Etapa 1) — uso declarado na proposta entregue

A proposta da Etapa 1 identifica ChatGPT, Claude Code e Perplexity como apoio passo a passo ao planejamento, revisão de texto, desenvolvimento de scripts e auditoria documental. Essa descrição é preservada como declaração histórica do autor, conforme `docs/historico/CONTINUIDADE-ETAPA1-ETAPA2.md`. Os prompts, dados exatos fornecidos ao Perplexity e a contribuição individual por arquivo não foram reconstruídos nesta revisão; não atribuímos a ele trabalho adicional.

## Claude (Anthropic) — extensão AMD/ROCm e auditoria do repositório (2026-09-07)

1. **Identificação do agente**: Claude (modelo da família Claude Sonnet, via Claude Code/Cowork, Anthropic).

2. **Autonomia**: mista. As decisões de escopo (estender a AMD/ROCm, incluir nós "Tesla" do PCAD, priorizar
   automação de detecção de acelerador, tratar a comparação medido-vs-teórico de PCIe como central) foram
   dadas explicitamente pelo autor, com base em feedback verbal do Prof. Lucas Mello Schnorr. A partir
   dessas diretrizes, a produção de código e documentação (leitura do repositório, escrita dos arquivos,
   verificação de consistência) foi executada de forma autônoma pelo Claude, sem confirmação passo a passo
   de cada arquivo individual — mas dentro do escopo explicitamente definido pelo autor, e sujeita à
   revisão final do autor antes de qualquer commit (ver item 5).

3. **Dados fornecidos**: PDFs das aulas da disciplina (epistemologia, pesquisa reprodutível, panorama de
   metodologia científica, e os três decks de Jain sobre erros comuns/seleção de técnica/seleção de
   métricas); o documento oficial de critérios de avaliação do TF (`Projeto.pdf`); a transcrição do
   feedback verbal do Prof. Lucas de 2026-09-04; e um `.zip` do estado real deste repositório no GitHub
   (obtido via "Download ZIP", já que o ambiente do Claude não tinha acesso direto de rede ao GitHub nem
   ao cluster PCAD).

4. **Fluxo de trabalho e critérios de aceitação/rejeição**: cada arquivo novo ou modificado foi produzido
   somente após leitura do código e da documentação já existentes no repositório (não a partir de
   suposições) — por exemplo, a interface de linha de comando e o esquema de colunas do CSV do benchmark
   HIP foram copiados exatamente do `.cu` real, não de um desenho genérico. Uma inconsistência real e
   pré-existente foi encontrada e corrigida neste processo: `scripts/coletar_campanha.py` gravava
   qualquer código-fonte de benchmark preservado sempre como `benchmark_source.cu`, mesmo que a extensão
   real fosse outra — corrigido para preservar a extensão original. Conteúdo que dependia de uma
   informação não verificável a partir do repositório (ex.: nome exato da partição Slurm dos nós AMD/Tesla
   do PCAD, ou o comportamento real de `rocm-smi` numa GPU AMD física) foi explicitamente marcado como
   pendente de verificação em vez de assumido.

5. **Verificação/validação humana**: nenhuma alteração foi ou será enviada ao repositório remoto pelo
   Claude diretamente — o ambiente usado não tem acesso de rede ao GitHub. O autor recebeu o pacote de
   alterações, é responsável por revisar o diff antes de aplicá-lo ao repositório local e por executar
   `git add`/`git commit`/`git push`. A validação em hardware real (compilação com `hipcc`, execução em
   nó AMD/Tesla do PCAD) também depende de acesso do autor ao cluster e ainda não foi feita — ver
   `benchmark/README.md`, seção "Verificação pendente".

6. **Declaração por seção/artefato**: esta entrada cobre especificamente os arquivos
   `benchmark/gpu_transfer_benchmark_hip.cpp`, `scripts/gpu_transfer_preflight_rocm.sh`, as edições em
   `jobs/pcad_transfer_formal.slurm` e `pcad/executar_campanha_pcad.py` (detecção automática de
   acelerador), a correção em `scripts/coletar_campanha.py` (extensão do `benchmark_source`), e as edições
   em `docs/historico/objeto-e-escopo.md`, `docs/historico/metodologia.md`, `docs/historico/metricas.md`, `docs/historico/desenho-experimental.md`,
   `docs/historico/checklist-pre-campanha.md`, `docs/historico/reprodutibilidade.md` e `docs/historico/referencias.md` relacionadas à
   extensão AMD/ROCm e à correção de trechos desatualizados (linguagem no futuro descrevendo decisões que
   já haviam sido tomadas e executadas).


## Codex no aplicativo desktop — continuidade de 26/10/2026

Henrique autorizou assumir a continuidade, editar e fazer commits. Esta sessão leu `Projeto.pdf`, os dois handovers, artefatos da Etapa 1 e o repositório; consultou Git/fila via SSH no PCAD e fontes primárias de método/semântica das APIs. Os handovers foram usados como material histórico. Os originais das aulas/Moodle não foram reabertos nesta tomada de contexto.

A contribuição inclui reconciliação do histórico, preservação da auditoria anterior e seus brutos congelados, classificação computacional de coortes, matriz da rubrica e base técnica aplicada. Código e saídas novos estão identificados no diff e em `docs/historico/retomada-20261026/`. Não houve nova medição física nesta tomada de contexto. As verificações computacionais têm alcance registrado nos recibos; não constituem revisão humana. A interpretação final, o deck e o pacote ainda requerem leitura do autor.

### Continuação: aulas e apresentação dos dados

Após o pedido de sincronização com as aulas, o agente leu diretamente os 19 PDFs locais (590 páginas físicas com slides incrementais), o cronograma, o PDF da Aula 19 no leitor autenticado (26 páginas/13 slides), o manual PCAD e conteúdos pertinentes dos links DSBox. O inventário e o alcance estão em `docs/historico/aulas-20261026/`; não se afirma ter assistido ao vídeo Knuth, cuja transcrição não estava disponível, nem completado exercícios externos.

O agente escreveu `analysis/apresentacao_dados.py`, o caderno/figuras/CSVs gerados em `manuscript/apresentacao-dados-20261026/`, e o cruzamento `docs/historico/SINCRONIZACAO-AULAS-2026-10-26.md`. Os dados de entrada são onze campanhas suplementares N30 já coletadas, preservadas no arquivo de 38 campanhas; não são valores criados pelo modelo. Métodos de classes, seleção pós-coleta por CV, métricas, N/J, transformações e limites estão explícitos. A revisão de controles corrige a disponibilidade documentada no PCAD; não mudou o estado do cluster nem retroativamente o protocolo dos dados.

Critérios computacionais de aceitação: hashes das entradas, fatorial e ordem completos, zero remoções/imputações, estatísticas comparadas a resultados preservados, soma das probabilidades e reexecução dos artefatos. A inspeção visual é do agente. A validação e interpretação humana exigidas pelo enunciado continuam pendentes; publicar o código não equivale a essa validação.


### Revisão solicitada pelo autor: números de testes e custo

A crítica de26/10 motivou confrontar as antigas justificativasN com os pilotos pinned/K1, consultar seções primárias deJain/Kalibera/vanWerkhoven e códigoSHOC, derivar contagens funcionais e workload, refazer custoN/J e incorporar duraçãoSlurm real. A IA propôs o critério explícito de incerteza do desvio para o pilotoJ20; trata-se de escolha declarada do projeto, não prescrição da literatura. Gráficos e intervalos usam CSVs reais/API; o exportador que omitiu as barras de erro foi identificado e substituído por segmentos deIC nativos conferidos numericamente. Nenhuma revisão humana, independência estatística ou amostra formal suficiente é presumida.

### Validação da base antes de refazer a apresentação

Após o autor indicar os dois arquivos exatos da Etapa1, o agente reconferiu sua identidade com as cópias preservadas e escreveu `docs/historico/DECISOES-ANTES-DA-APRESENTACAO-ETAPA2.md`. Acrescentou `analysis/validar_base_v3.py`, o caderno gerado, tabelas/curvas de tempo e banda, contrastes pareados por job e diagnósticos dos quinze jobs v3 já preservados. Não gerou medições ou removeu extremos; exemplos e diagnóstico selecionados depois da coleta estão identificados como exploratórios. O código gera figuras por NumPy/Matplotlib e registra fontes/versões/hashes. As pequenas fixtures dos testes de software são artificiais e nunca integram as tabelas/figuras do experimento.

Encontrou o rótulo v2 nos manifestos v3 e corrigiu prospectivamente o coletor para ler metadados do binário executado. Não alterou manifestos antigos, fonte de medição v3 ou snapshot PCAD. Reconciliou durações com consulta de leitura da fila/contabilidade e registrou a próxima onda proposta, ainda sem submissão. Resultados, cálculos de precisão e interpretações são condicionais; a IA não certificou normalidade, independência, suficiência final ou aprovação humana. Os slides/PDF anteriores continuam em revisão e não foram reconstruídos nesta validação.

## Claude Code (Anthropic) — revisão da apresentação da Etapa 2 (26/10/2026)

A pedido do autor, o Claude Code (modelo Claude Opus 5.5) revisou somente em leitura a branch `codex/etapa2-auditoria-2026-10-26` (commit `894a5c1`) e o deck de 10 slides, comparando-os com a matriz de requisitos. O diagnóstico principal foi que o deck não mostrava nenhuma curva de tempo ou banda por volume, embora essa seja a pergunta do estudo. O autor autorizou a edição, feita somente no PCAD, na branch `etapa2-entrega`.

O agente escreveu `analysis/figura_slide_banda.R` (R/ggplot2 no pack Guix 832008, job Slurm 833333 na partição `shared`), que lê o `conditions.csv` já existente do caderno v3 e não gera medições. Escreveu também `scripts/montar_etapa2_entrega.py`, que parte do deck anterior e: troca o slide de orçamento Slurm por um slide de resultado principal (banda H2D/K=1 da Cidia, pinned × pageable); unifica a mensagem sobre número de jobs (v2 × v3); reduz siglas; traduz o rodapé; e reescreve as notas afetadas. Os números citados vêm do caderno v3 (`conditions.csv`, `contrasts.csv`) e foram conferidos contra o CSV. A revisão visual foi feita pelo agente em um PDF exportado pelo Keynote no Mac do autor, só para inspeção; esse PDF não foi versionado.

Não houve nova coleta, exclusão de extremos nem alteração do instrumento, do plano P20 ou do estado formal. A escolha da Cidia e dos pontos de 1 KiB e 256 MiB é ilustrativa e posterior à coleta. Revisão humana, ensaio e envio ao Moodle continuam com o autor.


## Claude Code (Anthropic) — piloto P20, confirmação e campanha formal da Etapa 3 (27 a 30/10/2026)

Pedido do autor: adiantar a Etapa 3 para responder, ainda na Etapa 2, quantos jobs e repetições são necessários para a meta da proposta (IC95% com semi-amplitude relativa ≤ 5%), e depois executar a campanha formal. O Claude Code (modelo Claude Opus 5.5) trabalhou só no PCAD, por SSH e Slurm, nas branches `etapa3-piloto` e `etapa3`; o Mac do autor foi usado apenas para ler resultados e para a revisão visual dos slides no Keynote.

**O que o agente fez:** implantou o piloto P20 em snapshot novo, ligado aos 15 jobs v3 de 26/10 com os mesmos fontes de medição por SHA256; acrescentou ao workload a identificação de cada job (diretório com horário, `IDENTIFICACAO.json`, pacote `.tar.gz` com `.sha256` e registro central, inclusive falhas e tempo esgotado), a pedido do autor; substituiu a rotina externa de submissão por uma corrente de dependências do Slurm (`afterok` + `--kill-on-invalid-dep`); passou o piloto à QoS short; escreveu as análises (`analysis/piloto_p20.py`, `piloto_p20_mediana.py`, `piloto_p20_custo_n.py`, `efeitos_formal.R`); registrou antes da coleta as confirmações e o plano formal; e atualizou os slides 4, 5, 9 e 10 a partir dos arquivos de resultado. Decisões científicas do autor: reaproveitar os 15 jobs v3; J conservador por host; média como estimando principal e média das medianas por job como secundário.

**Erros do agente, detectados e corrigidos com registro no caderno (`docs/CADERNO-ETAPA3-PILOTO-P20.md`):** (1) estimou o custo por repetição só pelas janelas cronometradas (≈ 1 s, quando o real é ≈ 30 s) e recomendou N = 100; o primeiro job da confirmação na Cidia esgotou o tempo, a recomendação foi retirada por errata e N = 30 mantido; (2) o worker não registrava jobs encerrados por tempo; o teste controlado mostrou que o sinal ia só ao shell, e a correção (`exec` + `--signal=B:TERM@60`) foi testada antes do uso; (3) um commit com o script da mediana não foi publicado antes da criação da branch `etapa3`, o que fez a primeira análise formal da mediana falhar; corrigido por merge. Nenhum dado foi alterado, removido ou sintetizado em qualquer dessas correções.

**Validação:** a análise reproduziu o caderno v3 (Cidia J = 8: 160/160, maior h_rel 4,52%); previsões das confirmações registradas em commit antes da coleta; 442 pacotes da campanha formal conferidos por SHA256. A interpretação, a revisão final e o envio ao Moodle continuam com o autor.

## Claude Code — Etapa 3 adiantada (01/11/2026)

A pedido do autor, o Claude Code (Claude Opus 5.5) escreveu e executou, só no PCAD e via Slurm: a extração da tabela de médias por job a partir dos pacotes brutos; o caderno RMarkdown de modelos lineares, comparações pareadas e alocação de variação; a tabela de ambiente a partir dos registros dos jobs; o medidor de validação cruzada (CUDA e HIP) e seu worker; o registro de estado de memória do host para o diagnóstico do Lunaris; os planos das três campanhas complementares, registrados antes da coleta; os scripts de análise dessas campanhas, escritos antes dos resultados; as figuras e tabelas do relatório; e o rascunho do relatório final no template ACM. Decisões científicas continuam do autor. Dois cuidados declarados: o teste de fumaça da validação cruzada foi visto antes do registro do plano, e por isso a comparação é descritiva; e as interpretações das análises exploratórias foram escritas depois de ver os resultados. Erro do agente nesta sessão, sem efeito nos dados: uma verificação local de falhas usava `bc`, ausente no PCAD, e deu um alarme falso; foi refeita em Python. Nenhuma medição foi sintetizada.

**Complemento de 01/11/2026, 22h.** O Claude Code rodou um ensaio das análises com dados parciais e encontrou um erro no plano do diagnóstico do Lunaris, escrito pelo próprio agente: a referência do plano (r_j ≈ 2 para o job 833832) não tinha sido calculada, e a regra registrada não detectaria esse job. A regra principal foi mantida, e uma secundária foi acrescentada como desvio declarado, com data e estado da coleta (`docs/historico/DESVIO-DIAGNOSTICO-LUNARIS-20261102.md`). O agente também localizou dez jobs de calibração do Codex de 27/10 sem registro e os empacotou com SHA256, fora das análises.

**Revisão crítica de 02/11/2026.** A pedido do autor, o Claude Code revisou o projeto contra os critérios da Etapa 3, a checklist de gráficos, o capítulo ERAD 2020 e os materiais de exp-hpc.gitlab.io e datasciencebox. Encontrou nos registros dos jobs que, em 4 hosts com dois sockets, o processo de medição rodou no nó NUMA oposto ao da GPU; a escolha da CPU 0 vinha do worker escrito pelo próprio agente. O agente acrescentou ao worker a afinidade como fator (sem mudar o comportamento dos planos anteriores), gerou por código o projeto de um experimento de 40 jobs para medir o efeito, registrou previsão e regra de decisão antes da coleta e escreveu a análise. A decisão de publicar o efeito no relatório e a interpretação são do autor.

**Complemento de 02/11/2026.** A pedido do autor, o Claude Code escreveu a tabela do projeto experimental gerada por código e sua conferência contra o realizado, a extração da distribuição das repetições, do efeito de ordem e do inventário de controles do ambiente, a figura de distribuição, o caderno RMarkdown das campanhas complementares e o documento de controle experimental. Uma primeira versão do histograma, com classes largas demais, foi descartada depois da revisão visual. Todos os números do texto vêm dos arquivos de resultado gerados por esses scripts.

**Erro do agente, 02/11/2026:** o documento de conformidade dizia "repositório público"; a consulta à API pública do GitHub mostrou que ele é privado. Corrigido no mesmo dia, junto com a auditoria de integridade que trouxe para o Git os dados brutos, a receita do ambiente Guix e as licenças escolhidas pelo autor.

## Claude Code (Anthropic) — reescrita do relatório e pacote do Moodle (09/12/2026)

Pedido do autor (09/12): retirar a meta de 15 páginas, reescrever o relatório pelo guia de escrita indicado no
enunciado (Strunk e White, Hirsch, Zobel) e montar um pacote de até 16 MB sem depender de links. O Claude Code
(Claude Opus 5.5) trabalhou no PCAD, por Slurm, e numa cópia de trabalho na nuvem, com conferência no PCAD.

**O que o agente fez:** reescreveu resumo, introdução, resultados, discussão e reprodutibilidade; levou o modelo
final a todas as seções; trouxe de volta ao corpo as figuras e tabelas que tinham ido para o complementar; redigiu
os rascunhos marcados das conclusões, das recomendações e da nova seção de aprendizados (o autor reescreve);
refez `scripts/empacotar_moodle.sbatch` (histórico do Git com datas, bundle do histórico só com texto,
manifesto SHA-256 dos dados brutos, HTML do caderno reduzido, declaração de autoria); escreveu
`scripts/historico_filtrado.py`, `scripts/reduzir_html.py` e `entrega-e3/renderizar_caderno.sbatch`; corrigiu dois
textos do deck (`scripts/corrigir_deck_20261209.py`); e versionou a receita do pack Guix
(`reproducibility/guix-pack-832008/`), cujo script de construção estava só no repositório de preparação.

**Verificação:** nenhum número foi digitado (`auditar_numeros_digitados.py`); relatório compilado sem referência
indefinida; `conferir_slides.py`, `mapa_figuras_hashes.py` e `verificar_dados_git.py` passaram; pacote conferido
numa cópia extraída (obrigatórios, citações, bundle clonável, tamanho). Nenhuma medição foi alterada.
**Erros do agente, corrigidos no mesmo dia:** marcas do fast-export colidindo com as dos commits (o histórico
filtrado falhou na primeira execução) e três rodadas para trazer o pacote abaixo do limite.
