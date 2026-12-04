# Base técnica para continuar a Etapa 2

Registro de estudo e aplicação em 26/10/2026. Este texto liga conceitos às decisões deste benchmark; não representa certificação, leitura integral dos livros ou aprovação humana dos resultados.

## 1. Serviço, instrumento e resposta

O serviço observado é a transferência RAM↔GPU. A unidade de resposta é `elapsed_ms` para B bytes totais divididos em K chamadas. O experimento varia B, M, D e K, com 160 condições por plataforma. As onze configurações físicas continuam identificadas separadamente.

Na função `measure_copy_chunked` dos dois backends, há sincronização antes do início do relógio, K cópias e sincronização final antes do fim. A resposta inclui chamadas, staging possível e espera final. Alocação, inicialização e verificação ficam fora. A implementação foi lida diretamente nesta retomada. As cinco iterações de aquecimento executam pares H2D/D2H de B inteiro; não reproduzem o fracionamento K.

A documentação oficial de [sincronização CUDA](https://docs.nvidia.com/cuda/cuda-runtime-api/api-sync-behavior.html) explica que o retorno de H2D com memória pageable pode ocorrer antes do término do DMA. Isso sustenta identificar a janela `completion-sync-v2`; retirar a espera alteraria o que se mede. A documentação [histórica oficial do HIP](https://rocm.github.io/hip/Synchonization.html) descreve sincronização com o host e com o stream. A referência HIP atual respondeu HTTP 429 nesta consulta; a semântica deve ser conferida também na versão registrada em cada campanha, sem pressupor equivalência total com CUDA.

`GBps = B / (elapsed_ms × 10^6)` usa GB/s decimais. Para B constante, média de B/T, B/média(T) e mediana de B/T respondem a perguntas distintas. A taxa agregada das janelas é ΣB/ΣT; não inclui intervalos entre condições. Uma razão com capacidade teórica PCIe é contextual e não mede utilização do barramento.

## 2. Amostragem e unidade de repetição

Definição operacional usada na análise exploratória: média aritmética da latência em cada condição/job, seguida de média com peso igual entre jobs da mesma plataforma/coorte. Com `y[j,i]`, `m[j] = soma_i(y[j,i])/N[j]` e `m = soma_j(m[j])/J`. Quando N varia, agrupar todas as linhas daria pesos diferentes aos jobs; essa decisão precisa ser explícita.

Sob pressupostos apropriados para médias de jobs independentes, a semilargura t condicional é `h = t(0,975; J−1) × sd(m[j])/sqrt(J)`. J=1 não estima o desvio entre jobs. J=3 fornece uma estimativa muito instável. N=30 não corrige, por si só, essa limitação. A meta individual de 5% em IC95% pertence ao planejamento da proposta; não é uma exigência adicional encontrada na rubrica da parcial nem cobertura simultânea das 160 condições.

O [capítulo 13 oficial de Raj Jain, versão 2013](https://www.cs.wustl.edu/~jain/cse567-13/ftp/k_13cs.pdf) foi obtido nesta retomada (41 páginas). Foram consultadas as partes sobre IC e dimensionamento e inspecionados visualmente os slides 13-34/35: o exemplo 13.11 usa média 20, desvio 5, z=1,96 e erro de 5%, chegando a 96,04 e arredondando para 97 observações. A relação é entre dispersão, erro e observações; sua aplicação aos jobs depende da unidade amostral. O slide de dimensionamento usa aproximação normal; não apresentar esse exemplo como fórmula t exata para qualquer amostra pequena. Não foi lido o livro inteiro.

Em um modelo ilustrativo balanceado `y[j,i] = μ + u[j] + e[j,i]`, com componentes independentes, `Var(m) = σ²_entre/J + σ²_dentro/(J×N)`. Aumentar N não elimina o primeiro termo. Com dependência residual, a variância da média interna contém covariâncias adicionais. Esta é uma aplicação algébrica explicativa, não um modelo já ajustado aos dados locais.

[Kalibera e Jones, §§3 e 9](https://kar.kent.ac.uk/33611/45/p63-kaliber.pdf), distinguem níveis de repetição, seus componentes de variância e custos. Aplicação aqui: examinar alocação/processo/observação e justificar N/J por plataforma. Seus números para JVM/SPEC não fixam quantidades no PCAD. Nenhum orçamento de 90/110 jobs é aprovado por esta leitura.

## 3. Validade e análise

- Sucesso de Slurm e hash correto verificam aspectos operacionais. Não provam independência, ausência de viés ou correspondência perfeita entre instrumento e serviço pretendido.
- O H2D histórico pré-preenche o dispositivo com os mesmos bytes medidos. O pós-check pode passar se a cópia medida for omitida. É um contraexemplo da força do verificador; não é falha física observada. A correção futura requer caso negativo detectado, dados distinguíveis e avaliação da mudança de estado antes da janela.
- A análise de coortes precisa considerar fontes, janela, warm-up, seed/ordem, software e controles. Hashes de fonte diferentes exigem comparação semântica; o mesmo hash também não prova estados ambientais iguais.
- Extremos permanecem. Sequência, ECDF, histogramas sob mais de uma regra, deriva e autocorrelação ajudam o diagnóstico; limiares descritivos não viram aprovação automática. [Hoefler e Belli, §§3.1 e 4.2.2](https://spcl.inf.ethz.ch/Publications/.pdf/hoefler-scientific-benchmarking.pdf), discutem dispersão, estimandos, relato e planejamento pela precisão. A regra de parada escolhida deve ficar identificada.
- O R usa fatores categóricos e interações na exploração. O alvo `log(média da latência)` difere de `média(log latência)`. A validação por job retido evita repartir linhas do mesmo job entre treino e teste, mas não estabelece generalização temporal ou causalidade. O tratamento quantitativo B/K prometido requer justificativa ou complemento separado.
- Comparações entre plataformas variam CPU, GPU, driver, SO e topologia em conjunto. Mesmo Beagle/Saude ou Lunaris/Sirius não isolam causalmente GPU ou PCIe.

## 4. Ferramentas e limites de execução

O fluxo usa benchmark CUDA/HIP nativo, Slurm para medições e análise CPU identificada, manifests/CSV/logs/hashes e R/Guix/RMarkdown para análise e caderno. Guix fixa parte do ambiente de usuário; não encapsula hardware, driver ou kernel. A arquitetura ARM de Grace requer coleta nativa e análise em ambiente compatível ou separado.

O RMarkdown existente é por bateria; o manuscrito integra coortes. O job 833139 documenta a renderização de uma campanha, não a reexecução integral de todas as análises. Neste Mac, `Rscript` não está no PATH. A próxima reexecução R precisa usar o runtime identificado, sem reiniciar instalação de ambiente já disponível no PCAD.

O empacotador revisado `scripts/preparar_candidata_revisada.py` copia todos os arquivos rastreados após commit/árvore limpa, registra inventário/checksums e reexecuta o recorte declarado numa extração nova. `scripts/preparar_pacote_parcial.py` encaminha para ele; a lógica antiga que reintroduzia estados de fila/Draco permanece apenas no histórico Git. Runtime, banco de objetos Git e SDK privado de autoria dos slides não são incluídos; dependências e alcance estão declarados.

## 5. Onde o aprendizado vira execução

1. `workflow/entrega-etapa2.json`: critérios da parcial e estados separados da aprovação formal.
2. `docs/historico/MATRIZ-REQUISITOS-ETAPA2.md`: evidência, lacuna e critério de término por rubrica.
3. `scripts/mapear_coortes_etapa2.py`: classificação reproduzível dos metadados auditados, com fonte e hash.
4. `docs/historico/retomada-20261026/platform-eligibility.csv`: inventário por plataforma; agrupamento inferencial segue pendente.

Os materiais recebidos foram lidos diretamente na continuação e cruzados em `docs/historico/SINCRONIZACAO-AULAS-2026-10-26.md`; o inventário delimita PDFs, Aula19, conteúdos externos e vídeo sem transcrição. `docs/historico/COMPARATIVO-ETAPAS-1-2-3.md` integra o conhecimento aos achados, novos modelos quantitativos e diagnóstico H2D real em CUDA/HIP. O protocolo forte continua protótipo, sem aprovação formal.
