# Nota de continuação para a próxima IA (05/11/2026)

Leia antes: `docs/historico/PASSAGEM-OUTRA-IA-20261104.md` (regras do autor, mapa do repositório, comandos) e
`docs/historico/AUDITORIA-ETAPA3-20261104.md` (achados contra o enunciado e o que foi corrigido). Este arquivo diz o que mudou
desde então, por quê, e o que falta no PPT e no PDF.

## Antes de tudo: como trabalhar

- **Edite e publique só pelo PCAD** (`~/cmp223-etapa3`, branch `etapa3`). Em 04/11, cinco commits foram feitos direto
  no GitHub; o PCAD e o GitHub divergiram e foi preciso rebasear. Se precisar editar, faça no PCAD e dê push de lá.
  Antes de começar: `git fetch origin && git status -sb` no PCAD.
- **Termos da Etapa 1 e pergunta literal** (ver a passagem). Número só de script versionado. Coleta nova só com plano
  commitado antes e autorização do autor.
- **Texto para quem nunca viu o trabalho:** cada sigla, símbolo, eixo e número explicado no próprio slide ou na legenda;
  nada "jogado". Depois de qualquer mudança no deck, exporte as imagens no Keynote e confira slide por slide
  (sobreposição, corte, linha que quebra).
- **Renders e reconstrução:** evite os nós draco6 e draco7 (travaram no caderno de modelos em 04 e 05/11):
  `sbatch --exclude=bali2,draco6,draco7 ...`.

## O que foi feito desde a passagem de 04/11, e por quê

| Mudança | Por quê | Onde |
|---|---|---|
| Teste do Cidia concluído: duas GPUs juntas dão 1,9× uma; um kernel lê a memória do host a 11,7 GB/s contra 7,9 da cópia; no controle (Poti2), 1,00× | Localizar o limite de ~50% sem privilégio: é de cada GPU e está no motor de cópia (candidato: MaxReadReq) | `diagnosticos/cidia-concorrencia-20261104/`, relatório (caso do Cidia, conclusões), slide 7 |
| "Limite comum ao nó" trocado por "o mesmo em todas as GPUs do nó" | A expressão se lia como gargalo compartilhado, e o teste mostrou que no Cidia não é | relatório Seção 5, tabela de resposta, slide 7 |
| Refino de clareza do deck: η_link com nome e fórmula explicada, legenda do gráfico de dimensionamento, Holm e bootstrap por extenso, faixas e n½ explicados no slide 9 | Pedido do autor: nada sem explicação | `scripts/deck_etapa2_conteudo.py` |
| Deck da Etapa 3 refeito a partir do conteúdo da Etapa 2, com conclusões, recomendações, limitações e uso de IA | Mesmos números nas duas apresentações; critérios CONCL, DISC e o requisito de IA | `scripts/montar_deck_etapa3.py` |
| `report-etapa2/`: resumo e andamento alinhados aos termos e resultados atuais | Era entregável da Etapa 2 com termos e números antigos | `report-etapa2/sections/` |
| Correções vindas dos commits do GitHub mantidas: `\long\def` em `\rascunho` e `\acompletar` (texto com vários parágrafos quebrava a compilação) e tabelas do andamento mais estreitas | Erros de compilação no Overleaf | `report-etapa2/main.tex`, `report/relatorio.tex` |
| Tabelas de resposta e de desvios mais estreitas | A soma das colunas passava da largura do texto | `analysis/sintese_resposta.py`, `report/sections/04-projeto-experimental.tex` |
| Figuras com mais espaço entre painéis; legenda da validação cruzada declara a comparação descritiva (3 jobs, sem IC, como no plano) | Rótulos do eixo x se encostavam ("256 MiB1 KiB") | `analysis/figuras_relatorio.R` |
| Reconstrução 835381 do commit `e296d4b`: 71 idênticos, 2 idênticos exceto metadados, 1 diferente (auditoria das saídas, desatualizada e regenerada), 0 não regenerados | Garantir que tudo se refaz a partir dos dados | `reproducibility/reconstrucao/RELATORIO-835381.txt` |

## O que fazer no PPT

Decks: conteúdo em `scripts/deck_etapa2_conteudo.py`; gerar com `python3 scripts/montar_deck_etapa2.py` e
`python3 scripts/montar_deck_etapa3.py` (o da Etapa 3 reaproveita o da Etapa 2). O modelo visual tem exatamente 10
slides. Blocos aceitos: `tabela`, `texto`, `destaque`, `legenda`, `fig` e `fluxo` (coordenadas em cm; área útil de
x = 1,4 a 31,6 e y = 3,4 a 16,2).

1. **Slide 4:** o texto dentro do gráfico de dimensionamento (`fig-dimensionamento`) fica pequeno no slide. Aumente as
   fontes da figura 19 em `analysis/figuras_relatorio.R` ou dê mais altura à figura.
2. **Slide 7 (Cidia):** quando os administradores responderem com o `lspci -vvv` de af:00.0 e d8:00.0, leia as linhas
   DevCtl (MaxPayload, MaxReadReq) e LnkSta, registre em `diagnosticos/cidia-concorrencia-20261104/RESULTADO.md` e
   atualize a caixa do Cidia e a nota do orador. Se o MaxReadReq for 128 ou 256 bytes, ele é a explicação provável
   do H2D; se for 512 ou mais, a causa continua em aberto, e o texto deve dizer isso.
3. **Opcional, mas valoriza o critério ARTE:** um gráfico de barras do teste do Cidia (cópia de uma GPU, duas GPUs
   juntas, leitura pelo kernel, no Cidia e no Poti2), gerado por script a partir de
   `manuscript/etapa3-formal/cidia-concorrencia/resultado.json`. Pode entrar no slide 7 no lugar da caixa de texto e no
   relatório.
4. **Notas do orador:** o total está em cerca de 9 min 30 s (campo `tempo` de cada slide). Se mudar um slide, ajuste a
   fala e o tempo.
5. **Deck da Etapa 3:** a apresentação final ainda não tem data nem duração definidas; se for mais longa, cabe um slide
   a mais (o modelo tem 10, então seria preciso ampliar o gerador, que hoje exige 10).

## O que fazer no PDF

1. **Compilar no Overleaf** os zips `CMP223-Etapa3-Relatorio-overleaf-<commit>.zip` e
   `CMP223-Etapa2-Parcial-overleaf-<commit>.zip` (gerar com `python3 scripts/empacotar_overleaf.py` no PCAD, depois do
   commit). Não há LaTeX no PCAD nem no Mac. Conferir avisos de overfull box, tabelas largas, posição das figuras e se
   todas as referências (`\ref`, `\cite`) resolvem.
2. **Blocos do autor:** a declaração pessoal na seção de IA (`report/sections/09-uso-de-ia.tex`) e a reflexão no
   andamento da Etapa 2 (`report-etapa2/sections/10-andamento.tex`) estão em `\rascunho{...}` (azul). Só o autor
   escreve esses textos; não substitua.
3. **DOI:** o `\acompletar` da Seção de reprodutibilidade sai quando o autor publicar no Zenodo
   (`sbatch scripts/preparar_zenodo.sbatch` gera o pacote; o validado é anterior às correções e precisa ser gerado de
   novo). Publicar só com instrução do autor.
4. **Cidia:** quando chegar a leitura dos administradores, atualizar o parágrafo "O caso do Cidia" (Seção 5) e a
   recomendação das conclusões, como no item 2 do PPT.
5. **PDF final:** commitar em `report/relatorio.pdf`; ele entra no pacote de entrega (`scripts/empacotar_etapa3_final.sbatch`).

## Pendências

| Pendência | Quem | Prazo |
|---|---|---|
| Declaração pessoal (IA) e reflexão do andamento | autor | antes de enviar |
| Compilar e conferir os PDFs no Overleaf | autor, com apoio da IA para corrigir erros | antes de enviar |
| Enviar a Etapa 2 ao Moodle (deck, PDF parcial e .tgz de `scripts/empacotar_etapa2_final.sbatch`, gerado depois dos ajustes finais) | autor | 08/11/2026, 23:59 |
| Apresentação da Etapa 2 | autor | 09 ou 11/11 |
| Decidir a publicação no Zenodo | autor | antes da Etapa 3 |
| Resposta dos administradores sobre o Cidia (e-mail enviado em 04/11) | PCAD, depois IA | — |
| Saude: em 05/11 reiniciou com registro inválido no Slurm; o job 835052 (cópia pela CPU) roda sozinho se o nó voltar; aí incorporar ao estudo da cópia pela CPU e, se possível, à auditoria do enlace | PCAD, depois IA | — |
| Itens 1 e 3 do PPT (fontes do slide 4; gráfico do Cidia) | IA | quando o autor pedir |

## Atualização de 06/11/2026

- **Resposta dos administradores (05/11) incorporada:** MaxReadReq 512 bytes e MaxPayload 128 bytes nas duas GPUs do
  Cidia (dados em `dados/diagnosticos/cidia-concorrencia-20261104/lspci-administradores-20261105/`). Pela regra
  registrada, a causa do limite do motor de cópia segue em aberto; relatório, slide 7, deck da Etapa 3, andamento da
  Etapa 2 e `RESULTADO.md` atualizados. O item 2 do PPT e o item 4 do PDF acima estão feitos.
- **Saude de volta (06/11), com duas GPUs:** cópia pela CPU (job 835052: 9,86 GB/s) e auditoria do enlace (job 835510:
  76%) feitas e incorporadas. A auditoria cobre os 11 hosts. O teto min(β, m) da cópia pageable vale em 21 de 22 casos
  (exceção: Saude em D2H, 14% acima); relatório, slide 8 e README corrigidos.
- Continua pendente para a IA: itens 1 e 3 do PPT (fontes do slide 4; gráfico opcional do Cidia) e o apoio à
  compilação no Overleaf.

## Atualização de 06/11/2026, noite: deck reorganizado pelo enunciado

O deck da Etapa 2 foi reorganizado para seguir, na ordem, o que o enunciado pede (crítica do autor: os requisitos não
apareciam explícitos). Slides: 1 pergunta, roteiro e progresso; 2 ambiente de teste; 3 projeto experimental; 4 validação
dos métodos (cada escolha da Etapa 1: adequada ou não, evidência, ajuste); 5 a 7 resultados preliminares (tendência,
gargalo, comparação); 8 resposta à pergunta; 9 dificuldades e soluções; 10 reprodutibilidade e auditoria. Os acréscimos
do autor na versão `CMP223-Etapa2-Apresentacao-v6_2.pptx` (faixa do slide 1, níveis de B por extenso, caixa "Mesmo custo
fixo", semente registrada) foram incorporados ao gerador. **Edite o conteúdo em `scripts/deck_etapa2_conteudo.py`, não no
.pptx**: o .pptx é regenerado e edições feitas nele se perdem. Documentos novos: `docs/TRILHA-DE-AUDITORIA.md` e
`docs/historico/ETAPA2-REQUISITOS.md`.
