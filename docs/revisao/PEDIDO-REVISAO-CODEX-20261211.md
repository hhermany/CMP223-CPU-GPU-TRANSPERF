# Pedido de revisão ao Codex: rodada final antes do pacote (11/12/2026)

Commit de referência: a85067d (ramo `etapa3`). Substitui o pedido de 09/12, que continua valendo nos itens que não
foram revistos. Papel: revisor independente. Registrar achados em `~/cmp223-revisao/ACHADOS.md` com ID novo (R-043 em
diante) e fechar R-039 a R-042 se resolvidos. A última revisão registrada é de 07/12 (2ad63af).

## O que mudou desde a última revisão (07/12 → 11/12)

1. **Relatório reescrito (09/12):** sem limite de páginas, figuras e tabelas de volta ao corpo, nova seção
   Aprendizados, Ferramentas em lista (3.3), alvo de precisão como fórmula (4.3), seção de reprodutibilidade sem link.
2. **Formato (10/12):** relatório e complementar com `acmsmall,nonacm`. Mesmo template 2.14; saem o periódico, o
   volume e o DOI fictícios do sample. Decisão do autor.
3. **Uso de IA (10/12):** o item 6 credita ao autor o desenho do workload, o fluxograma original e o deck da E2
   (relatório e slide 8).
4. **Auditoria pela tabela de critérios (10/12, a3ae2e6):**
   - figuras do relatório salvas em 7 in, legíveis no PDF (F5, G1, G2, G3, G4, F2), e M9 com os rótulos numa
     coluna;
   - Figura 1 refeita da campanha final (`entrega-e3/R/dimensionamento.R`, F1d), no lugar da campanha de 28/10;
   - tamanhos grandes das Figuras 6 e 9 em ms, como as legendas e o texto;
   - frase da direção com o sinal correto ($t_{H2D} - t_{D2H}$ vai de … a …);
   - recomendação (2) com o custo medido por chamada (`nFracPorChamada*`), o mesmo da Tabela 5, e não o α do modelo;
   - título do caderno igual ao do trabalho;
   - "nenhuma medição rodou no nó de acesso".
5. **Build 844455:** tabelas idênticas às anteriores; só mudaram as figuras e o caderno.
6. **Cópia limpa 844472:** COPIA_LIMPA_REPRODUZ_OK, 0 tabelas diferentes. O script agora pede 16 CPUs, como o
   `construir.sbatch`; o 844445, com 1 CPU, estourou 6 h.

## Conferir, nesta ordem

1. **R-040 e R-041:** confirmar que foram resolvidos depois de 07/12 e fechá-los. Ver a robustez em
   `entrega-e3/tabelas/modelo-v5-robustez.csv` e a checagem de convergência do NNLS em `entrega-e3/R/modelo_comum.R`.
2. **Figuras no PDF (`report/relatorio.pdf`):** a letra é legível no tamanho impresso? Nenhum rótulo cortado ou
   sobreposto? Unidade do eixo igual à da legenda e à do texto? Eixo de grandeza medida a partir de zero (as
   diferenças, com o zero marcado)?
3. **Figura 1 (F1d):** J do plano, aprovados e meta (1.751 de 1.760) batem com `precisao-por-host.csv` e com o
   texto da 4.6?
4. **Coerência de números entre seções:** resumo, 5.x, 7 e slides. Os casos de dupla leitura (1.311 por IC contra
   1.310 com Holm) estão declarados?
5. **Uso de IA (seção final e slide 8):** os 6 itens do enunciado (5.3) estão presentes e verdadeiros.
6. **Formato:** `nonacm` atende 5.1 (template `sample-acmsmall.tex` 2.14)? Há alguma outra divergência do sample?
7. **Textos do autor:** os trechos `\rascunho` e `[REVISAR]` ainda estão marcados de propósito, à espera do autor.
   Não reescrever; apontar só erro de fato ou número sem base.
8. **Pacote:** depois que o autor aprovar os textos, o construtor roda `FINAL=1 sbatch scripts/empacotar_moodle.sbatch`.
   Conferir o pacote resultante como no pedido de 09/12, item 6.

## Atualização de 12/12 (revisão do autor no PDF)

Commits f254b05, d5c4834 e seguintes. Conferir também:

9. **Seção 3.3 e Tabela 2 (nova):** fixado, observado e não controlado por host, gerado por
   `analysis/tabela_controles.py` a partir de `repeticoes_formal.py` e `tabela_ambiente.py` na campanha final. Os
   valores batem com os pacotes? A frase "nenhum variou dentro de um host, exceto a temperatura" é verdadeira?
10. **Paleta das figuras do relatório:** Okabe-Ito em `entrega-e3/R/tema.R` (`COR_*`). Os slides continuam com a
    identidade da E2 (G1s, G3s, F10s, M13s). Alguma legenda do texto ainda fala de "vermelho"?
11. **Resumo, conclusões e aprendizados reescritos:** cada afirmação tem base, e cada número vem de macro?
12. **Texto enxugado:** as frases cortadas para eliminar últimas linhas curtas perderam algum sentido?
