# Roteiro revisado — apresentação da Etapa 2

**Estado:** deck OOXML de 13 slides atualizado em 25/10/2026 a partir dos dados e da revisão científica versionados. A campanha formal não está aprovada. Os 13 slides foram conferidos visualmente no Keynote; o autor ainda precisa revisar interpretação/notas e ensaiar.

## 1. Pergunta e progresso

Apresentar o microbenchmark de cópias bloqueantes RAM–GPU e a pergunta sobre latência e banda observada pelo host. H2D é o foco; D2H é comparação complementar. Os resultados continuam preliminares.

## 2. Fatores e desenho

B tem dez volumes (1 KiB–256 MiB); M é pageable/pinned; D é H2D/D2H; K é 1/4/16/64. O fatorial completo tem 160 condições. A ordem conjunta é randomizada e seed/ordem efetiva ficam registradas. K divide o mesmo B em partes B/K; não transfere K×B.

## 3. Medição e métrica

`steady_clock` cobre as K chamadas e a sincronização final. Sincronização prévia, alocação, inicialização, aquecimento e validação ficam fora. Banda efetiva = B bytes / (T em ms × 10⁶), em GB/s decimais. O tempo inclui chamadas, possível staging e espera; não é o tempo isolado do link PCIe.

## 4. Ambiente e cobertura

O inventário técnico cobre 11/11 famílias; a base científica revisada é de 20 jobs em oito nós. Seis nós têm J=3/N=30; Beagle e Blaise têm J=1/N=10. Draco, Grace e Tupi têm cobertura técnica sem replicação na base de 20. Diferenças entre plataformas comparam sistemas completos e não isolam causalmente CPU, GPU ou geração PCIe.

## 5–6. Resultados H2D e D2H

Os gráficos usam B=256 MiB e K=1 em Cidia, Hype5, Lunaris, Poti2, Saude e Sirius. Cada barra é a média com peso igual entre jobs de ΣB/ΣT. Não há intervalos de confiança. Pinned supera pageable na condição selecionada nos seis nós; isso não é uma conclusão universal sobre todos os volumes, chamadas, sistemas ou aplicações. Latência e banda derivam das mesmas observações.

## 7. Anomalias e controles

Histogramas dependem da regra de classes; sequência e ECDF complementam a inspeção. Extremos e falhas são preservados. Snapshots pré/pós, exclusividade solicitada e monitoramento não provam frequência, temperatura ou ausência de interferência constantes. Associação temporal não demonstra causa.

## 8. N/J e precisão

N são repetições intrajob; J são jobs separados no mesmo nó/protocolo. Com J=3, nenhum nó alcança semi-amplitude relativa de 5% em todas as 160 condições. Beagle/Blaise com J=1 não estimam variância entre jobs. A calibração atual tem N=30/J=1 nos pares completos; não muda a tabela de precisão.

## 9. Reprodutibilidade e programação literal

O repositório preserva scripts, manifestos, fontes, diffs, hashes, logs, dados, versões e falhas. A revisão em Guix/R reproduziu 17 tabelas e 1.656 hashes; conferência independente Python/NumPy reproduziu 3.200 médias e 8.640 predições. Esses resultados validam artefatos numéricos examinados, não pressupostos nem repetição física. RMarkdown liga código, tabelas, figuras e interpretação; a renderização local do caderno revisado ainda depende do runtime R configurado.

## 10. Dificuldades

A janela foi corrigida para cobrir sincronização final; protocolos antigos permanecem separados. Uma primeira tentativa da calibração falhou antes da medição porque `clock_resolution.cpp` não chegou ao scratch; a fonte foi adicionada ao estágio e o script Slurm gerado foi exercitado em teste isolado. A tentativa original e seus logs foram preservados. Isso não prova funcionamento de cada caminho em toda plataforma.

## 11–12. Estado e próximos passos

Fotografia de 25/10/2026 01:21 UTC: sete pares de coleta/análise completos com `0:0` e ainda sob revisão científica; controlador 833011 em execução; revisão 833015 e coletas de Poti2, Draco3 e Grace2 pendentes; Tupi4 ainda não aparece no índice operacional. Não acrescentar os novos dados à análise até revisar fonte/diff/hash, ambiente, integridade e diagnósticos. Não duplicar submissões. A campanha formal continua não aprovada.

## 13. Uso de IA

Identificar ChatGPT/Codex (OpenAI), modo semiautônomo autorizado, dados fornecidos, método de cruzamento com código/hashes/logs/rubrica, critérios de rejeição/qualificação, conferências Python/NumPy e Guix/R e partes assistidas (seções 1–7, scripts, tabelas, sínteses e slides). Nenhuma medição foi criada por IA. A validação humana final pelo autor ainda não foi realizada e deve ocorrer antes da entrega. Detalhes também estão em `docs/uso-de-ia.md` e nas notas do slide.

## Conferência final

1. Testes automáticos confirmam categorias/valores contra o JSON; as figuras PNG foram conferidas nos slides 6 e 7 no Keynote.
2. Keynote exibiu os 13 slides sem cortes; o slide 13 foi verificado sem transbordamento. O autor deve revisar as notas e a interpretação.
3. Confirmar os status da fila e os limites da interpretação perto da data da apresentação.
4. O autor revisa o trabalho, interpreta resultados e ensaia. Não enviar ao Moodle sem instrução específica.
