# Uso de inteligência artificial

## ChatGPT

O ChatGPT foi utilizado como apoio ao planejamento metodológico, à organização da documentação e à elaboração ou revisão de scripts auxiliares.

O uso ocorreu passo a passo. Sugestões foram avaliadas pelo autor antes de serem incorporadas ou executadas. Materiais da disciplina, referências, configurações e saídas de comandos foram fornecidos para contextualizar as discussões.

A seleção final do conteúdo, as decisões metodológicas, a execução dos comandos, a interpretação dos dados e a validação permanecem sob responsabilidade do autor.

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
   em `docs/objeto-e-escopo.md`, `docs/metodologia.md`, `docs/metricas.md`, `docs/desenho-experimental.md`,
   `docs/checklist-pre-campanha.md`, `docs/reprodutibilidade.md` e `docs/referencias.md` relacionadas à
   extensão AMD/ROCm e à correção de trechos desatualizados (linguagem no futuro descrevendo decisões que
   já haviam sido tomadas e executadas).
