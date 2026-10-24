# Roteiro revisado — apresentação da Etapa 2

**Estado:** roteiro e base de gráficos preparados; o arquivo PowerPoint ainda não foi atualizado. Os valores e o estado da calibração devem permanecer exploratórios e datados. A revisão humana do autor continua necessária.

**Base:** branch `etapa2-metodologia-2026-10-11`, revisão científica de 24/10/2026 e rubrica de Etapa 2 do `Projeto.pdf` (seções 3, 3.1 e 5.3). A apresentação deve conservar o modelo visual da Etapa 1 e incluir a declaração de IA abaixo.

## 1. Transferências RAM–GPU: progresso e validação dos métodos

- Na tela: título do projeto, autor/equipe, disciplina e data.
- Fala: apresentar a pergunta e o progresso da Etapa 2; os dados continuam preliminares.
- Visual: capa preservando o modelo da Etapa 1.

## 2. Pergunta, objeto e estimando

- Na tela: como volume, memória host, direção e fracionamento se relacionam com latência e banda observada pelo host?
- Definir a unidade usada no dimensionamento como média de latência por condição/job, com peso igual entre jobs no mesmo nó.
- Fala: banda e latência vêm das mesmas observações; não são evidências independentes.
- Fonte: `manuscript/etapa2-parcial.md`, seções 1 e 3.

## 3. Desenho fatorial e ordem

- Na tela: B tem dez volumes, de 1 KiB a 256 MiB; M = pageable/pinned; D = H2D/D2H; K = 1/4/16/64 chamadas.
- O fatorial completo tem 160 condições. K divide o mesmo B em chamadas de B/K bytes; não transfere K×B.
- A ordem conjunta é aleatorizada; seed e ordem efetiva ficam registrados.
- Visual: tabela pequena dos quatro fatores, sem sugerir que K multiplica o volume.
- Fonte: `manuscript/etapa2-parcial.md`, seção 3.

## 4. O que a medição inclui

- Na tela: janela cobre as K cópias e a sincronização final; alocação, inicialização, aquecimento e validação ficam fora.
- Banda efetiva = B [bytes] / (T [ms] × 10⁶), em GB/s decimais.
- Fala: a latência observada inclui chamadas, eventual staging e espera final; não é tempo isolado do link PCIe.
- Fonte: `manuscript/etapa2-parcial.md`, seção 3; protocolo `completion-sync-v2`.

## 5. Cobertura e composição da base

- Na tela: 20 jobs, 89.600 medições e oito nós físicos na revisão principal.
- Seis nós têm J=3 e N=30: Cidia, Hype5, Lunaris, Poti2, Saude e Sirius. Beagle e Blaise têm J=1 e N=10.
- O inventário cobre 11/11 famílias; três famílias adicionais são cobertura técnica e não entram como replicação na base de 20 jobs.
- Fala: N mede repetições dentro do job; J mede execuções entre jobs.
- Visual: diagrama de cobertura separando base revisada e inventário técnico.
- Fonte: `docs/REVISAO-CIENTIFICA-2026-10-24.md`, “Conjunto e integridade”; `manuscript/etapa2-parcial.md`, seções 2–3.

## 6. H2D: contraste descritivo em B=256 MiB e K=1

- Na tela: barras pageable/pinned para Cidia, Hype5, Lunaris, Poti2, Saude e Sirius.
- Usar `presentation/etapa2/dados-graficos.json`, H2D; unidade GB/s; J=3 e N=30 por plataforma.
- Fala: cada barra resume ΣB/ΣT por job e depois usa peso igual entre jobs. Não há intervalo de confiança nesta figura; diferenças entre plataformas não isolam efeito causal.
- Fonte: `manuscript/scientific-review-20261024/entre-jobs/between-job-summary.csv`; hash registrado em `dados-graficos.json`.

## 7. D2H: comparação complementar

- Na tela: mesmo conjunto, condição e escala de leitura do slide H2D.
- Usar `presentation/etapa2/dados-graficos.json`, D2H.
- Fala: comparar a mudança entre direções sem declarar efeito universal de plataforma ou fabricante.
- Fonte e estimando: iguais ao slide 6.

## 8. Precisão observada por nó

- Na tela: condições das 160 com semi-amplitude relativa de até 5%: Cidia 30, Hype5 36, Lunaris 131, Poti2 139, Saude 119, Sirius 95.
- Beagle e Blaise: não estimável entre jobs, pois J=1.
- Fala: intervalos t de 95% individuais sobre médias de latência por job; não são cobertura simultânea das 160 condições nem taxa global de acerto.
- Conclusão: nenhum nó replicado atende à meta de 5% em todas as condições.
- Fonte: `docs/REVISAO-CIENTIFICA-2026-10-24.md`, “Precisão observada e repetições”.

## 9. Modelos, resíduos e interpretação

- Na tela: modelos com interações melhoram sobre o aditivo; referência exploratória por condição tem erro menor no holdout observado.
- Visual: tabela resumida ou gráfico de erro por nó, sem p-valores e sem apresentação de R² como validação.
- Fala: referência por condição é exploratória, foi incluída após a primeira análise e não prevê plataformas/tamanhos novos. Resíduos têm caudas e heterogeneidade; extremos foram preservados.
- Fonte: `docs/REVISAO-CIENTIFICA-2026-10-24.md`, “Modelos e pressupostos”.

## 10. Dificuldades, correções e limites de controle

- Na tela: sincronização final incluída na janela; identificação de GPU pelo BusID; correção do transporte da fonte do relógio para o scratch; falhas mantidas no registro.
- Fala: snapshots pré/pós não provam estabilidade durante cada cópia; observador e trace ficam fora da região cronometrada; nenhum fator não observado deve ser inventado.
- Visual: dificuldade → ajuste/evidência → limite remanescente.
- Fonte: seção 5 do manuscrito e `docs/CONTROLES-E-LIMITES-PCAD.md`.

## 11. Reprodutibilidade e programação literal

- Na tela: dados, código, ambiente, hashes, logs e interpretação estão vinculados por bateria; coleta GPU e análise posterior são fases distintas.
- Evidência numérica: Python/NumPy conferiu 3.200 médias e 8.640 previsões; Guix/R reproduziu 17 tabelas e 1.656 hashes.
- Fala: a reprodução numérica valida os artefatos examinados, não os pressupostos nem uma nova campanha física.
- Fonte: `docs/REVISAO-CIENTIFICA-2026-10-24.md`, “Verificações e limites”; seção 6 do manuscrito.

## 12. Calibração e próximos passos

- Na tela: plano prospectivo de dez blocos completos, N=30 por condição, ordem de plataforma aleatorizada; calibração separada da campanha formal.
- Fotografia da fila: 24/10/2026, 19:29 UTC. Pares Cidia 833002/833003, Sirius 833004/833005 e Lunaris 833013/833014 concluíram tecnicamente, mas aguardam revisão científica. Beagle 833006, Blaise 833016 e Poti2 833023 aguardavam recursos; análises/revisão aguardavam dependências; controlador 833011 estava em execução.
- Fala: a fotografia é temporal; os seis jobs não foram incorporados à base de 20. Não houve aprovação formal.
- Fonte: `docs/scientific-validation-20261024/calibration-state-20261024T192940Z.json`.

## 13. Uso de IA e responsabilidade

- Agente: ChatGPT/Codex; modo semiautônomo, sob objetivo e autorização do autor.
- Dados: repositório Git, dados/manifests/logs, evidências PCAD, `Projeto.pdf`, materiais do curso e artefatos da Etapa 1.
- Método: cruzamento de afirmações com fontes e hashes; propostas sem evidência foram retiradas ou qualificadas; resultados numéricos conferidos com Python/NumPy e Guix/R.
- Auxílio incidiu parcialmente nas seções 1–7 do manuscrito, sínteses/tabelas, revisão documental e organização do pacote. Nenhuma medição foi criada por IA.
- Revisão do autor e interpretação humana permanecem pendentes. Não apresentar a declaração como aprovação concluída.
- Fonte: seção 6 do manuscrito e `Projeto.pdf`, seção 5.3.

## Verificação antes de apresentar

1. Atualizar os estados do Slurm e revisar cientificamente cada novo par concluído.
2. Reconstruir os gráficos editáveis a partir do `dados-graficos.json` e conferir legenda, ordem e unidade.
3. Conferir notas, referências, declaração de IA, duração oficial e identidade visual da Etapa 1.
4. O autor revisa interpretação, dados e apresentação. Não enviar arquivos ao Moodle sem instrução específica.
