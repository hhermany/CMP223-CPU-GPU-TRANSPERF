# Entender e defender a parcial

Roteiro de apoio ao autor, preparado em 26/10/2026. Não registra ensaio realizado nem validação humana. O [comparativo completo](COMPARATIVO-ETAPAS-1-2-3.md) contém fontes e números por plataforma.

## A explicação de um minuto

“Medimos o serviço de copiar dados da RAM para a memória da GPU e de volta. Cruzamos tamanho total, tipo de memória, direção e quantidade de chamadas, sem executar uma aplicação. Mantivemos as onze configurações propostas. Os pilotos mostram que agrupar cópias e usar memória pinned pode ajudar, mas o efeito depende da condição. Revelaram também precisão insuficiente entre jobs e uma fraqueza na checagem H2D. A parcial apresenta esses resultados, a solução prototipada e as decisões para uma campanha final comparável, dimensionada e reexecutável.”

## Fala sugerida: dez slides, cerca de 12 minutos

| Slide | Tempo | Mensagem |
|---|---:|---|
| 1 | 0:40 | Custo é tempo de transferência em memória. Os dados precisam chegar à GPU para uma aplicação usá-los. |
| 2 | 1:10 | K chamadas mais espera final pelo host; não é DMA isolado nem leitura de arquivo. Banda transforma o mesmo tempo. |
| 3 | 1:20 | 160 condições. 64MiB/K64 significa 64 chamadas de 1MiB. N30 é 30 janelas/condição; J é jobs. |
| 4 | 1:10 | Draco: quatro séries com valores reais. Não generalizar esse recorte a todos os volumes ou estimar incerteza entre jobs. |
| 5 | 1:20 | Extremo preservado. O histograma muda com classes; FD449/N30 não define forma populacional. Causa desconhecida. |
| 6 | 1:20 | Pinned menor em 61–80/80 pares por host; K>1 mais lento em 114–120/120 contrastes. Evidência descritiva condicional. |
| 7 | 1:10 | J3 não bastou para a meta nas 160 condições. IC é por condição e depende dos pressupostos. |
| 8 | 1:30 | Verificador legado aceitava cópias omitidas porque a GPU já continha os bytes esperados. Protótipo detectou os casos nos dois backends; não constatamos erro físico histórico. |
| 9 | 1:30 | Dois modelos quantitativos globais falharam em jobs retidos. Final exige protocolo limpo, controles, N/J, coleta e análise de regimes. |
| 10 | 0:50 | Brutos, código, caderno e reexecução com alcance declarado. IA auxiliou; autor revisa e assume a defesa. |

Slides 11–13 são apêndices. Tempos são sugestão, não exigência atribuída ao professor.

## Perguntas que precisamos responder

**O que é pinned?** Memória do host registrada/alocada para não ser paginada durante seu uso, permitindo outro caminho no runtime. Pageable pode exigir staging. Medimos cópia com buffers preparados; não medimos todo o custo de obter/liberar pinned nem provamos que compensa em qualquer aplicação.

**Por que não basta GB/s?** A taxa vem de B/T. Média de taxas e taxa agregada ΣB/ΣT não são iguais em geral. Planejamos média de latência por condição; dimensionador legado de taxa não aprova outro estimando.

**Por que N30 não resolve?** Observações da mesma alocação compartilham contexto. Não medem sozinhas variação entre jobs/dias/estado. J3 permite uma estimativa inicial com poucos graus de liberdade; jobs distintos também não garantem independência.

**Quantos jobs faltam?** Não há orçamento final aprovado. Cenários condicionais de J total com N30: Cidia20, Hype48, Lunaris21, Poti28, Saude63 e Sirius22. Usam a pior condição e variância histórica ×1,2, hipótese de sensibilidade. Cinco plataformas não têm projeção defensável nesta análise. Nova versão do protocolo pode exigir recalibração; não subtrair cegamente o que já rodou.

**A Etapa 2 falhou?** A parcial exige progresso e validação das escolhas. Executamos o desenho, analisamos dados e encontramos limites que precisam alterar a preparação da final. Esses achados documentados são resultados metodológicos. Não são resultados confirmatórios.

**Por que dois hosts da mesma GPU?** Foram prometidos como configurações distintas. CPU, link, topologia, driver e compartilhamento mudam. Não são réplicas intercambiáveis nem identificam isoladamente efeito da GPU.

**H2D invalida todos os dados?** O teste demonstra fraqueza do verificador; não demonstra erro nas cópias históricas. Dados ficam preservados e preliminares, com ressalva. A final exige versão limpa e testes de cópias corretas/erradas, incluindo efeito da preparação fora da janela.

**Qual hipótese foi refutada?** A suficiência do verificador foi contrariada nos casos testados. Há contraexemplos a “pinned sempre vence”. As duas formas globais simples não foram adequadas. Essas regras universais não eram promessas da proposta. Efeitos condicionais de memória/granularidade têm apoio descritivo, sem certificação causal ou universal.

**Onde entram as aulas?** Desenho fatorial, ordem/seed, estimando, fronteira da medição, N/J, histogramas/ECDF/sequência, modelos avaliados por jobs, código e interpretação no caderno, ambientes, falhas, brutos e hashes. O mapa por material está em `SINCRONIZACAO-AULAS-2026-10-26.md`.

**O que recomendar agora?** Agrupar transferências e considerar pinned têm apoio nos recortes medidos. Recomendação quantitativa final precisa dizer tamanho, direção, sistema, custo de preparação e incerteza. Não há uma GPU vencedora geral ou extrapolação para velocidade de aplicações.

## Revisão antes de entregar

Ler slides/notas e comparativo; reproduzir uma figura e localizar seu CSV; conferir declaração de IA; ensaiar N/J, janela e integridade sem ler. Conferir o `.tgz` no recibo de validação. O envio ao Moodle ainda não foi realizado.
