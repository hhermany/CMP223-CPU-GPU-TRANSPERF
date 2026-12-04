# Leitura exploratória dos pilotos verificados

A tabela em etapa2-resultados/validacao-2026-10-17/leitura-comparativa/table.md foi gerada por scripts/resumir_pilotos_leitura.py, a partir de sete campanhasCSV validadas. O JSON acompanhante preserva identificadores, SHA256dosCSV, N eJ. São256MiB,K1 e um job selecionado por nó; não representa o desenho todo nem substitui os três jobs anteriores de poti2/lunaris na análise de variabilidade entre jobs. Não há IC inferencial nessa tabela.

## Observações

Nas sete campanhas selecionadas, a taxa agregada das janelas foi maior com memória pinned, tanto emH2D como emD2H, para esta condição específica. A magnitude variou: no cidia,H2Dpageable7,540 versuspinned7,886GB/s;D2H4,555 versus8,544GB/s. Essa diferença de padrões entre direções merece investigação como possível interação memória×direção. Um job por nó não estabelece significância, equivalência ou universalidade. Não extrapolar para cópias pequenas ou outrosK.

Poti2 apresentouH2Dpageable14,759 versuspinned23,886GB/s eD2H14,297 versus26,054GB/s. A análise anterior de sequência, em outra condição(64KiB,pageable,D2H,K1), associou latência à condição anterior, inclusive com validação por job/bloco. Portanto, o estado antecedente continua relevante: o fatorial randomizado possui uma distribuição de históricos; isso não é automaticamente estado estacionário sem memória. Preservar essa distinção no estimando formal.

Os contrastes entre nós descrevem plataformas completas. Não separar causalmente efeito de fabricante, GPU, CPU, NUMA, PCIe ou driver com esse desenho. Cidia tem dois nósNUMA, enquanto poti2/lunaris só apresentaram um nóNUMA visível: uma política local não se generaliza sem conferir a topologia da GPU selecionada.

## Hipóteses e próximas decisões

Aquecimento, realocações, caches, frequências e escalonamento são explicações possíveis para os padrões, não causas demonstradas. Não remover modalidades lentas nem valores extremos. Antes deN/J formal, explicitar se a pergunta é desempenho sob sequência randomizada ou desempenho em estado controlado e verificar controles/replicação. Logs, histogramas com classes alternativas,ECDF e sequência devem apoiar essa decisão. Ausência de evidência de perturbação não comprova custo zero de observação.

A inclusão do ambienteGuix na análise resolve uma parte da reprodução computacional; não resolve a variabilidade física nem a suficiência amostral. Os limites e as tentativas que falharam permanecem no diário.
