# Plano de análise de interações entre fatores

**Nota de escopo — leia antes de usar este documento:** este arquivo registra
decisões e planejamento originados da aula de Design of Experiments de
09/09/2026 (Prof. Lucas Schnorr). **Não faz parte do conteúdo da proposta
(Etapa 1/2) e não deve ser incluído no material enviado para gerar o PDF da
proposta** — é planejamento interno do projeto, registrado no repositório
para rastreabilidade, não para publicação nesta etapa. Ver
`docs/historico/desenho-experimental.md` e `docs/historico/metricas.md` para o desenho já
fechado (B, M, D, K) que *é* parte da proposta.

## 1. Interações entre os 4 fatores primários (B, M, D, K)

A aula de 09/09/2026 enfatizou: fatores são os parâmetros que afetam a
resposta, e uma pergunta central do DoE é *"mudar dois fatores ao mesmo tempo
causa qual impacto?"* — ou seja, se o efeito de um fator muda dependendo do
nível de outro (interação), em vez de os dois fatores contribuírem de forma
simplesmente aditiva.

**O desenho B×M×D×K já fechado (rodadas 12–16) responde a essa pergunta sem
precisar de nenhum experimento adicional.** Isso é o ponto central deste
documento, porque evita a preocupação levantada por Henrique de que testar
"cada fator isolado, depois dois fatores juntos" multiplicaria o número de
execuções exponencialmente:

- Um desenho fatorial **completo** (todas as combinações de todos os
  níveis de todos os fatores, como o B×M×D×K já definido — 10×2×2×4 = 160
  condições, cada uma repetida N vezes) contém, dentro dos mesmos dados
  coletados uma única vez, tanto o **efeito principal** de cada fator
  isolado quanto **todas as interações de 2ª ordem** entre pares de
  fatores — sem precisar rodar campanhas separadas para "fator isolado" e
  para "dois fatores juntos". É exatamente o motivo pelo qual a disciplina
  recomenda fatorial completo em vez de OFAT (*One Factor At a Time*): OFAT
  não consegue estimar interação nenhuma; fatorial completo estima todas de
  uma vez, com o mesmo número de execuções que já estava planejado.
- **Efeito principal de um fator isolado (definição corrigida em
  2026-09-10 — ver "Correção: definição de efeito principal" abaixo)**:
  extraído **marginalizando** (calculando a média da resposta) sobre todos
  os níveis dos outros 3 fatores, para cada nível do fator de interesse, e
  comparando essas médias marginais entre si — sobre os dados já coletados
  pela campanha B×M×D×K, não uma coleta extra. **Não** é a resposta numa
  única condição-base fixa (H2D, pinned, K=1) variando só o fator de
  interesse — essa é uma comparação condicional, útil como diagnóstico
  pontual, mas não o efeito principal de um desenho fatorial balanceado.
- **Interação de 2ª ordem entre um par de fatores**: extraída comparando
  como o efeito de um fator muda entre os níveis do outro — também sobre os
  mesmos dados. Os 6 pares possíveis entre os 4 fatores primários: B×M,
  B×D, B×K, M×D, M×K, D×K. Ver "Pares de interação priorizados" abaixo para
  quais desses pares têm justificativa teórica prévia, em vez de serem
  todos igualmente prováveis a priori.

### Correção: definição de efeito principal (2026-09-10)

A versão original deste documento (rodada 17) definia "efeito principal de
um fator" como fixar os outros 3 fatores numa condição-base (H2D, pinned,
K=1) e observar como a resposta varia ao longo dos níveis do fator de
interesse. Henrique identificou, revisando este documento à luz da aula de
DoE, que essa definição está **errada**: o que ela descreve é uma
comparação **condicional**, calculada num único ponto fixo do espaço dos
outros fatores — não um efeito principal no sentido do desenho fatorial.

Num desenho fatorial completo e balanceado (mesmo $n_c$ em toda condição,
como este projeto usa), o efeito principal correto de um fator é a
diferença entre as **médias marginais** da resposta em cada nível desse
fator — a média sendo tomada sobre **todas** as combinações dos demais
fatores, não sobre uma condição-base isolada. Por exemplo, o efeito
principal de M (pageable vs. pinned) é a diferença entre (a) a média de
todas as observações com M=pageable, através de todos os níveis de B, D e K,
e (b) a mesma média para M=pinned — não a diferença entre pageable e pinned
observada só em H2D/K=1.

A diferença importa porque, na presença de interação (e a interação M×K já
está evidenciada com dado real — ver seção "Evidência preliminar" abaixo), a
comparação condicional numa única condição-base pode dar um número
diferente do efeito principal marginal, e pode até mudar de sinal dependendo
de qual condição-base é escolhida — o que tornaria a "condição-base" uma
escolha arbitrária embutida no resultado, exatamente o tipo de decisão que
uma pergunta de defesa ("por que essa condição-base e não outra?") expõe.
A comparação condicional continua útil como diagnóstico complementar (ex.:
"qual o efeito de K especificamente quando os dados já estão pageable, o
caso de pior overhead"), mas não deve ser chamada de "efeito principal".
Isso é uma correção do próprio trabalho anterior deste projeto (rodada 17),
registrada aqui antes que a definição errada vire metodologia do artigo.

### Pares de interação priorizados

Os 6 pares de interação de 2ª ordem entre B, M, D, K são todos computáveis a
partir dos mesmos dados do desenho fatorial completo (nenhum precisa de
coleta separada), mas nem todos têm a mesma justificativa teórica prévia —
reportar os 6 sem distinção seria um convite a *fishing* (procurar padrões
nos dados sem uma pergunta prévia, e depois narrar qualquer um que apareça
como se tivesse sido previsto). Priorização, com a razão de cada uma:

- **M×K** — já **confirmada com dado real** (piloto rodada 15/16, ver seção
  "Evidência preliminar" abaixo): overhead por chamada em `pageable` é ~4×
  maior que em `pinned`, então aumentar K penaliza as duas memórias de forma
  desigual. Prioridade máxima — já tem evidência, falta só reportar
  formalmente sobre a campanha completa.
- **B×K** — motivada pelo próprio modelo de custo por chamada usado para
  fechar os níveis de K (`T_ms = beta0 + alfa·K + G·bytes`,
  `scripts/estimar_overhead_k.py`): o "ponto de virada" overhead↔banda
  medido (~87–223 KiB, ver `docs/historico/desenho-experimental.md`, seção
  "Granularidade (K)") já é, por definição, uma interação entre B e K — o
  efeito de aumentar K muda de "quase irrelevante" para "dominante"
  dependendo de B.
- **B×M** — motivada pelo mecanismo conhecido de *staging* interno do
  driver para memória pageable (cópia adicional host→host antes do
  H2D/D2H real): o custo desse staging tende a ser proporcionalmente mais
  relevante em tamanhos pequenos que em grandes, o que prevê uma interação
  B×M mensurável.
- **B×D** — motivada pela possível assimetria de banda entre H2D e D2H já
  observada informalmente em alguns nós do inventário (ver
  `analysis/resultados-comparativos.md`); se essa assimetria for
  proporcional ao tamanho da transferência, aparece como interação B×D.
- **M×D, D×K** — sem justificativa teórica prévia específica neste projeto;
  continuam computáveis e serão reportadas (o desenho fatorial completo não
  exige escolher só um subconjunto de pares para *calcular*), mas sem
  hipótese prévia — resultado nelas é tratado como exploratório, não
  confirmatório.

Esta priorização não é um compromisso de só calcular os pares listados
primeiro — é uma declaração, feita antes de olhar os dados da campanha
formal, de quais interações o projeto esperava encontrar e por quê. Isso é
o que separa uma interação "prevista e depois confirmada" de uma
"encontrada e depois racionalizada".

### Modelagem: fatores quantitativos vs. qualitativos (decisão de análise)

B e K são fatores **quantitativos** (B é um tamanho em bytes, K é uma
contagem de sub-chamadas — ambos números ordenáveis, com espaçamento
conhecido, geométrico ×4 nos dois casos). M e D são fatores **qualitativos**
binários (pageable/pinned; H2D/D2H — categorias, sem ordem numérica). Essa
distinção já orienta a forma do modelo usado para K (`T_ms = beta0 +
alfa·K + G·bytes`, ajustado por regressão sobre dado real, não uma tabela de
médias por nível — ver `docs/historico/desenho-experimental.md`, seção "Granularidade
(K)"), e a decisão, registrada aqui explicitamente, é **estender esse mesmo
paradigma** para a análise formal da campanha B×M×D×K, em vez de tratar os
4 fatores como categóricos e rodar uma ANOVA N-fatorial cega:

- Um modelo de regressão com B e K como variáveis contínuas/ordinais, e M e
  D como indicadores binários (e seus produtos, para capturar interação —
  ex. um termo `K × indicador(M=pageable)` para M×K), é mais parcimonioso
  (menos parâmetros que uma ANOVA 4-fatorial completa com todos os níveis
  como categorias) e mais interpretável (coeficientes têm significado
  físico direto: "µs adicionais por sub-chamada de K", não "diferença entre
  o nível 3 e o nível 1 de um fator categórico sem estrutura").
- Isso segue diretamente o material da aula de 09/09/2026 (Prof. Lucas),
  que trata um termo de interação como um produto de variáveis
  ($b^{(1,2)} X^{(1)} X^{(2)}$) dentro de um modelo de regressão — não como
  uma célula isolada de uma tabela ANOVA.
- ANOVA continua útil e será usada como verificação cruzada (principalmente
  para M e D, os dois fatores qualitativos, onde uma comparação de médias
  entre 2 níveis é direta), mas o modelo de regressão é o que orienta a
  análise principal, na mesma linha do que a disciplina recomenda para
  desenhos com muitas condições (a aula é explícita sobre ANOVA ficar
  difícil de manejar com muitos fatores/níveis — ver
  `claude/auditoria-repo-e-plano.md` para o resumo da aula).
- Continua pendente de implementação em `analysis/analisar_campanhas.py`
  (ver "O que falta" abaixo) — esta seção registra a decisão de desenho da
  análise, não a implementação em si.

### Evidência preliminar já existente (interação M×K)

O piloto de overhead/banda da rodada 15/16 (job 820374, `poti2`) já
demonstra, com dado real, uma interação entre M e K: o efeito de aumentar K
(overhead por chamada) depende do nível de M —

| Direção/Memória | overhead/chamada (alfa) | banda assintótica |
|---|---:|---:|
| H2D/pinned | 3,82 µs | 23,90 GB/s |
| D2H/pinned | 3,40 µs | 26,29 GB/s |
| H2D/pageable | 16,42 µs | 13,88 GB/s |
| D2H/pageable | 14,45 µs | 13,67 GB/s |

O overhead por chamada em `pageable` é ~4× maior que em `pinned` — ou seja,
aumentar K (mais sub-chamadas, mais overhead acumulado) penaliza `pageable`
muito mais que `pinned`. Isso é uma interação M×K real, medida, não
hipotética — só falta ser reportada com esse nome formal quando a campanha
completa rodar.

### O que falta (pendência de código, não de desenho)

`analysis/analisar_campanhas.py` ainda não tem uma rotina dedicada a extrair
e reportar efeitos principais e tabelas/gráficos de interação para os 6
pares acima — hoje o script reporta principalmente a condição-base
(pinned, K=1). Quando a campanha formal B×M×D×K rodar em pelo menos uma
máquina (pendência já registrada em `docs/historico/desenho-experimental.md`, seção
"Estado de M e K"), esse script precisa ser estendido para produzir essas
tabelas/gráficos. Não é um bloqueio para fechar a proposta — é trabalho de
análise, posterior à coleta.

## 2. Investigação secundária: geração/largura de link PCIe (`beagle` vs. `saude`)

Ideia de Henrique (09/09/2026): usar duas máquinas do inventário com o
**mesmo modelo de GPU** para isolar aproximadamente o efeito de
geração/largura do link PCIe — algo que não é possível dentro de uma única
campanha (GPU é fator secundário, não controlável por campanha), mas que uma
comparação pareada entre duas máquinas parecidas pode aproximar.

**Por que `beagle`/`saude` é um par promissor, com dado real já existente:**
`docs/historico/inventario-maquinas.md` já registra as duas com GPU idêntica (GeForce
GTX 1080 Ti) — e `beagle`, já medido, é o **único caso entre as 8 máquinas
já medidas em que o link PCIe real fica abaixo do máximo suportado pela
própria placa**: spec do fabricante é Gen3 x16, `beagle` mede Gen2 x8 (ver
`docs/historico/inventario-maquinas.md` e `docs/historico/referencias.md`, referência 14).
`saude` tem a mesma GPU mas **ainda não tem nenhuma campanha executada** — se
o link real dela for diferente do `beagle` (ex.: mais perto do Gen3 x16 do
spec), a comparação `beagle` vs. `saude`, com GPU controlada (idêntica) e só
o link PCIe variando, seria o par mais limpo do inventário inteiro para essa
pergunta — mais limpo que qualquer outro par do projeto, onde GPU e link
sempre mudam juntos.

**O que falta para rodar isso** (nada impede, mas nada está pronto):

1. `saude` **não está** em `workflow/config.yaml` (`machines:`) — precisa ser
   adicionada (partição, nodelist, acelerador `cuda`) do mesmo jeito que as
   outras 9 máquinas.
2. Confirmar disponibilidade atual de `saude` no PCAD (`sinfo`/`scontrol`) —
   o inventário existente é de 2026-09-07 e pode estar desatualizado.
3. Rodar preflight + piloto (dimensionar N) + campanha de validação em
   `saude`, mesmo protocolo já usado nas outras 9 máquinas.
4. Comparar `beagle` vs. `saude` explicitamente por essa lente (GPU igual,
   link PCIe diferente) em `analysis/resultados-comparativos.md` — hoje essa
   comparação pareada não existe, só a tabela geral por máquina.

Isso é uma extensão **secundária e exploratória**, fora do escopo da
proposta atual (que trata plataforma como fator secundário, registrado mas
não isolado — ver `docs/historico/desenho-experimental.md`, seção "Comparações entre
plataformas"). Vale a pena perseguir depois de fechar B/N com o Prof. Lucas
e rodar a campanha formal B×M×D×K — não antes.
