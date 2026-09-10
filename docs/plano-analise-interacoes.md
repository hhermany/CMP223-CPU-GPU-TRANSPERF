# Plano de análise de interações entre fatores

**Nota de escopo — leia antes de usar este documento:** este arquivo registra
decisões e planejamento originados da aula de Design of Experiments de
09/09/2026 (Prof. Lucas Schnorr). **Não faz parte do conteúdo da proposta
(Etapa 1/2) e não deve ser incluído no material enviado para gerar o PDF da
proposta** — é planejamento interno do projeto, registrado no repositório
para rastreabilidade, não para publicação nesta etapa. Ver
`docs/desenho-experimental.md` e `docs/metricas.md` para o desenho já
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
- **Efeito principal de um fator isolado**: extraído fixando os outros 3
  fatores na condição-base (H2D, pinned, K=1) e observando como a resposta
  muda ao longo dos níveis do fator de interesse — sobre os dados já
  coletados pela campanha B×M×D×K, não uma coleta extra.
- **Interação de 2ª ordem entre um par de fatores**: extraída comparando
  como o efeito de um fator muda entre os níveis do outro — também sobre os
  mesmos dados. Os 6 pares possíveis entre os 4 fatores primários: B×M,
  B×D, B×K, M×D, M×K, D×K.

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
máquina (pendência já registrada em `docs/desenho-experimental.md`, seção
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
`docs/inventario-maquinas.md` já registra as duas com GPU idêntica (GeForce
GTX 1080 Ti) — e `beagle`, já medido, é o **único caso entre as 8 máquinas
já medidas em que o link PCIe real fica abaixo do máximo suportado pela
própria placa**: spec do fabricante é Gen3 x16, `beagle` mede Gen2 x8 (ver
`docs/inventario-maquinas.md` e `docs/referencias.md`, referência 14).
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
não isolado — ver `docs/desenho-experimental.md`, seção "Comparações entre
plataformas"). Vale a pena perseguir depois de fechar B/N com o Prof. Lucas
e rodar a campanha formal B×M×D×K — não antes.
