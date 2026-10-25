# Roteiro de apresentação — Etapa 2

**Versão:** 14 slides, atualizada em 25/10/2026. É uma apresentação parcial: a base principal foi revisada; a calibração nova permanece exploratória e a campanha formal não foi aprovada. A sequência apresenta objeto, desenho, medição, resultados, limites, reprodutibilidade e estado do trabalho conforme os requisitos da Etapa 2.

## Narrativa por slide

1. **Abertura.** Situar o problema: medir o custo observado pelo host nas transferências RAM–GPU e mostrar o que foi verificado desde a proposta.
2. **Objeto e escopo.** Estudar o serviço de cópias bloqueantes sem kernel de aplicação. H2D é a pergunta principal; D2H é complementar.
3. **DOE.** Mostrar os quatro fatores: volume B, memória host M, direção D e fracionamento K. O fatorial contém 160 condições. K divide o mesmo B em partes B/K; não multiplica o volume. Explicar a randomização e o registro da seed.
4. **Medição.** `steady_clock` envolve as chamadas e a sincronização final. Aquecimento, alocação e validação ficam fora da janela. Banda efetiva é B/(T em ms × 10⁶), em GB/s decimais; inclui API, staging possível e espera, não apenas o enlace PCIe.
5. **Ambiente.** Diferenciar cobertura técnica (11 famílias) da base estatística revisada (20 jobs, oito nós). CPU, GPU, PCIe, sistema, driver e topologia variam juntos; comparar nós não isola causalmente um componente.
6. **Resultado principal H2D.** Fixar B=256 MiB/K=1 nos seis nós J=3/N=30. Cada barra agrega ΣB/ΣT por job com peso igual entre jobs. Pinned é maior nesse recorte; o gráfico não tem intervalo de confiança e não representa as 160 condições.
7. **Resultado complementar D2H.** Usar a mesma condição e agregação. Enfatizar que os dois gráficos derivam das mesmas medições e não demonstram ganho universal.
8. **Calibração do primeiro bloco.** Apresentar a tabela dos sete nós, B=256 MiB/K=1 e os 33.600 tempos registrados. Cinco warm-ups por condição foram excluídos antes do CSV; as linhas tabuladas são tentativas medidas. O pós-check H2D byte a byte passou em nível de job nos sete logs, enquanto o CSV mantém `NOT_DIRECTLY_CHECKED` por linha porque o campo é gravado antes da checagem. Pinned supera pageable neste recorte, mas J=1 e a revisão científica pendente impedem tratar o resultado como conclusão aprovada ou inseri-lo na base principal.
9. **Diagnóstico de Poti2.** Mostrar o caso pageable/D2H/64 KiB/K=1. A validação retém três blocos/seeds inteiros; o erro relativo absoluto mediano por bloco foi 2,29–4,04% com volume da condição anterior e 14,37–15,64% no modelo constante. O caso foi selecionado após os pilotos; Lunaris não reproduziu melhora material. É um sinal preditivo local, sem causa demonstrada e sem generalização automática.
10. **N e J.** N conta repetições dentro do job e J conta jobs independentes no mesmo nó/protocolo. Os novos jobs da calibração aumentam N para 30 em sete nós, mas J continua 1. Nenhum nó J=3 chega à meta de 5% em todas as condições; Beagle e Blaise J=1 não estimam precisão entre jobs.
11. **Proveniência e reprodução.** Coleta nativa e análise posterior são separadas. O fluxo registra código, hash, versões, comandos, stdout/stderr, dados e falhas. Guix/R reproduziu 17 tabelas e 1.656 hashes; Python/NumPy conferiu 3.200 médias e 8.640 previsões. Isso verifica os artefatos numéricos examinados, não as premissas do desenho ou a repetição física.
12. **Dificuldades e soluções.** Uma primeira tentativa de calibração parou antes do benchmark porque `clock_resolution.cpp` não chegou ao scratch. O estágio foi corrigido e o script Slurm gerado foi testado; logs e tentativa original foram preservados. A correção não demonstra funcionamento de todo caminho em toda plataforma.
13. **Estado e próximos passos.** A auditoria técnica dos sete pares passou, mas a revisão científica está pendente. Na fotografia PCAD de 03:26 UTC, o controlador 833011 ainda estava ativo; Poti2/Grace2 esperavam recursos; Draco3 aparecia em `sacct` mas não em `squeue`; Tupi4 não tinha entrada operacional. Não há ETA confiável. Completar a revisão dos pacotes, resolver os registros de fila e acesso, atualizar precisão apenas depois da aceitação científica e finalizar o render do caderno.
14. **Uso de IA.** Declarar ferramenta, dados, modo de uso, método e critério de aceitação/rejeição. Nenhuma medição foi gerada por IA. O autor ainda precisa revisar a interpretação e validar a versão final.

## Perguntas para o ensaio

- O que exatamente mede a banda B/T e que parte da operação fica dentro da janela?
- Por que N=30 com J=1 não permite estimar variabilidade entre jobs?
- Qual é a diferença entre uma execução tecnicamente íntegra e uma conclusão científica revisada?
- O que os gráficos permitem afirmar e o que fatores de sistema confundidos impedem concluir?
- Como os dados, fontes e resultados podem ser reconstruídos? Qual validação ainda está pendente?

## Verificações antes da apresentação

1. Abrir o PPTX atual no Keynote e percorrer todos os 14 slides; a tabela, o gráfico do diagnóstico e a ordem foram reconstruídos e exigem conferência nesta versão.
2. Ler as notas do apresentador e confirmar que cada frase corresponde à fonte citada.
3. Reconsultar o estado do Slurm perto da apresentação, pois a fotografia registrada é temporal.
4. Revisar os dados, referências e interpretação; ensaiar com tempo cronometrado.

O deck é revisável e não foi enviado ao Moodle. A campanha formal, a revisão humana final e o render final do caderno ainda estão pendentes.
