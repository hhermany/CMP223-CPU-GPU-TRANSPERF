# Roteiro de 7 slides / 10 minutos

Rascunho de conteúdo, não deck final. Regra atual do autor: 6–8 slides totais. Montar depois da revisão dos gráficos, com o take away sustentado pelos recortes e a incerteza. Não fazer a tabela de hardware competir com uma explicação oral de 935 palavras.

## Mensagem geral a desenvolver

**A plataforma de menor tempo depende do regime: em H2D/pinned/K=1, o Poti2 lidera a média em 1 KiB e o Sirius em 256 MiB. No Poti2, pageable é ligeiramente mais rápido no primeiro recorte, enquanto pinned reduz o tempo no segundo. Fracionar o mesmo volume aumenta o custo nos exemplos verificados. Esses resultados orientam a configuração medida; o nome da GPU sozinho não resolve a escolha.**

Isso é uma síntese condicionada aos dados do PCAD, não uma regra universal de fabricante. Validar os contrastes relevantes antes de usar “melhor” no sentido inferencial; ranking por ponto não é equivalência entre vizinhos.

1. **Pergunta e conclusão geral — 45 s.** Uma frase sobre objeto, uma frase de conclusão; informar sistemas completos, não fabricantes isolados.
2. **Como o tempo foi medido — 75 s.** Esquema janela K chamadas + sincronização; B/K; fatorial 160 condições, 442 jobs, N30. Workflow visível: plano -> coleta preservada -> validação técnica -> diagnóstico -> sumário/IC/contrastes -> conclusão.
3. **Qual host é mais rápido em cópias pequenas — 90 s.** Um gráfico absoluto com unidade e IC, ordem fixa de hardware/enlace; um recorte comparável. Explicar J e ponto por job uma vez.
4. **A recomendação muda nas cópias grandes — 90 s.** Gráfico de tempo absoluto ou throughput; tabela de hardware muito curta com GPU/CPU/enlace e referência ao companion; comparação de sistemas completos.
5. **Memória e fracionamento: a diferença sob o mesmo job — 90 s.** Um exemplo A/B/Diff em tempo, com blocking real e zero identificado. Definir B total e B/K; não dizer 64 MiB por pedaço ao ler o eixo B. Mostrar efeito prático com magnitude e IC.
6. **Variabilidade e validação: o que limita a conclusão — 90 s.** Histograma/boxplot escolhido após inspecionar a forma, sequência de um caso relevante, distinção dispersão/IC. Preservar anomalia Lunaris, mudança pequena no Poti2 e limitações dos instrumentos; selecionar uma história que caiba na figura.
7. **Conclusão, recomendação e reprodutibilidade — 60 s.** Retomar pergunta e responder com regimes, host e limite; uma linha para o comando do companion e acesso aos dados. Declaração de IA e responsabilidade com link ao relato detalhado, sem atribuir revisão humana não realizada.

Total de fala proposto: 540 s (9 min), 60 s de margem. Os 160 gráficos de distribuição ficam no companion, não em apêndices que violem o limite de slides. Ensaio deve testar a leitura por uma pessoa que não acompanhou o trabalho e as perguntas de N/J, média, IC, blocking, causalidade e anomalias.
