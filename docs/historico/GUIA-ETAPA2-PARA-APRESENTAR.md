> Roteiro histórico. Para o deck revisado de 13 slides e a defesa atual, usar `GUIA-DEFESA-ETAPA2.md` e `COMPARATIVO-ETAPAS-1-2-3.md`.

# Guia para entender e apresentar a Etapa 2

Este guia acompanha `manuscript/etapa2-parcial.md` e a apresentação de nove slides. Ele resume a história do trabalho e explica o que os resultados permitem dizer.

## A ideia em uma frase

Medimos quanto tempo o host observa para concluir cópias entre RAM e GPU e estudamos como esse tempo varia com o volume transferido, o tipo de memória do host, a direção e o número de chamadas.

O microbenchmark usa cópias CUDA/HIP bloqueantes. Não executa um kernel de aplicação. Portanto, o resultado descreve esse serviço de transferência nas máquinas observadas; não mede o desempenho de um programa completo nem isola o enlace PCIe.

## O que veio da Etapa 1 e como avançou

| O que a proposta previa | O que foi feito | Estado real |
|---|---|---|
| H2D como objeto principal e D2H como medida complementar | Ambas as direções são coletadas no mesmo protocolo. | Implementado. |
| Fatorial B × M × D × K, com 160 combinações | Dez volumes, duas modalidades de memória, duas direções e quatro valores de K. K divide B: o total transferido continua igual. | Implementado. |
| Tempo e banda efetiva como métricas | O cronômetro do host cobre as K chamadas e a sincronização final. A banda é B/T em GB/s decimais. | Implementado no protocolo `completion-sync-v2`. |
| Ordem aleatória, seed e aquecimento | A ordem e a seed são registradas; cinco aquecimentos são excluídos do CSV. | Implementado. Os aquecimentos transferem o B inteiro em ambas as direções, mesmo quando a condição medida usa K chamadas. |
| Escolher repetições para atingir precisão de 5% | A meta é um IC95% por condição com semi-amplitude relativa de até 5%. | Pendente: J=3 não atinge a meta em todas as condições; J=1 não estima variação entre jobs. |
| Registrar a plataforma e permitir auditar os dados | Slurm, identificação de GPU/BusID, software, logs, snapshots, dados e hashes são preservados, com lacunas explicitadas. | Parcial: não há controle ou telemetria contínua de clock, temperatura e link durante cada cópia. |

A Etapa 1 lista onze configurações host/GPU e nove modelos distintos. O PDF, o slide 4 do PPTX e o inventário integral identificam Lunaris e Sirius como RX 7900 XT. Para a cobertura primária, usar um host representante por modelo, sem repetir GPUs iguais; Lunaris representa RX 7900 XT e os dados de Sirius são caracterização adicional. O rótulo genérico “AMD Radeon Graphics” foi o que o runtime registrou em uma execução de Sirius. Beagle/Saude continuam como contraste suplementar da proposta. O plano de dez blocos em onze hosts foi supersedido; não é exigência da Etapa 1.

Uma mudança metodológica ocorreu em relação à descrição inicial da proposta: `completion-sync-v2` inclui a sincronização final e mede até a conclusão observada pelo host. Para os seis jobs mais antigos, o catálogo liga cada execução ao hash de um fonte que contém essa janela, e o `stderr` dos jobs de referência a confirma. Os manifests ainda descrevem só as cópias; registre essa contradição. A evidência sustenta compatibilidade da janela no nível da fonte, mas faltam metadados do binário para provar a identidade do executável compilado. Eles permanecem na base principal preliminar com essa limitação; coletas antigas que não incluem a sincronização ficam separadas.

## Quais experimentos contam para cada conclusão

| Conjunto | Quantidade | Para que serve | O que não representa |
|---|---|---|---|
| Base principal revisada | 20 jobs, 89.600 medidas, oito nós. Seis nós têm J=3/N=30; Beagle e Blaise têm J=1/N=10. | Resultados preliminares da Etapa 2 e diagnóstico da precisão. | A campanha final aprovada; nenhum nó J=3 atinge 5% nas 160 condições. |
| Calibração de 24–25/10 | Dez jobs em dez configurações host, 48.000 tempos, J=1/N=30. Há modelos repetidos; Sirius foi reportado genericamente. Draco3/K20m não entrou neste bloco, embora tenha bateria técnica N=10 em shared. | Verificar a execução e descrever padrões que orientam o próximo desenho. | Repetição entre jobs, dimensionamento final ou novos resultados principais. |
| Job Slurm 833139 | Uma execução CPU-only de `analysis/etapa2.R` e do RMarkdown para uma campanha Tupi4. | Demonstrar uma parte da reexecução da análise. | Nova medição de GPU ou reprodução integral do projeto. |

Assim, a resposta direta é: **os testes de 25/10 são de calibração, não são os experimentos finais de nenhum host**. A base de 20 jobs é a evidência principal da parcial, mas também não fecha o estudo nem a meta de precisão.

## O que os gráficos mostram

**Gráfico principal — uma condição da base revisada.** Com B=256 MiB e K=1, a banda `ΣB/ΣT` de pinned é maior que a de pageable nas duas direções, nos seis nós com J=3. Cada barra dá peso igual aos três jobs. Isso mostra um contraste nesse recorte. O gráfico não tem intervalo de confiança e não representa as outras 159 condições.

**Gráfico da calibração — como o contraste varia com o tamanho.** Cada ponto mostra a mediana da razão entre a banda de pinned e a de pageable. A linha horizontal em 1 marca igualdade. Em H2D, a mediana fica abaixo de 1 até 64 KiB e acima de 1 a partir de 256 KiB. Em D2H, fica acima de 1 nos dez volumes. Cada ponto resume 40 contrastes no nível de host (dez configurações × quatro valores de K); há modelos repetidos, inclusive Lunaris/Sirius (RX 7900 XT), e os jobs são compartilhados. São descrições, não 40 réplicas independentes. Essa figura sugere interação entre tamanho e direção, mas J=1 impede medir a variação entre jobs.

**Histogramas, ECDF e sequência.** O PDF reconstruído no job 833139 tem dez páginas: uma para cada volume B, com 16 painéis por página para direção, memória e K. É uma campanha Tupi4 com N=30 dentro de um único job, não a base principal de 20 jobs. Os histogramas mostram que as repetições se concentram em faixas diferentes conforme a condição; alguns painéis também têm caudas ou valores isolados. Como cada painel usa escala própria e oito classes, alturas e formas não devem ser comparadas diretamente entre condições nem usadas para declarar multimodalidade. A ECDF permite ler a distribuição sem escolher classes; a sequência ajuda a procurar mudanças na ordem de execução. Nenhuma dessas figuras estima a variação entre jobs ou, sozinha, prova precisão, deriva ou causa. A precisão é avaliada separadamente, usando os jobs como unidade entre execuções.

## Repetição, replicação e precisão

- **N** é o número de repetições de cada condição dentro de um job. Hoje, a maioria dos jobs analisados tem N=30.
- **J** é o número de jobs separados no mesmo nó e protocolo. A base principal tem J=3 em seis nós. A calibração de 25/10 tem J=1 em cada nó.
- Trinta linhas no mesmo job não equivalem a trinta jobs independentes. N não substitui J.
- A meta de 5% é individual por condição. Se a conclusão final exigir 95% de cobertura simultânea para as 160 condições, essa regra ainda precisa ser definida antes da campanha formal.

## Reprodutibilidade no sentido prático

Para este projeto, outra pessoa deve conseguir obter o código, os parâmetros, a ordem e a seed; identificar a máquina e as versões usadas; encontrar dados brutos, logs e validações; executar novamente a análise; e conferir como cada tabela, figura e conclusão foi produzida. Para repetir a medição física, ela também precisa de acesso autorizado a uma alocação Slurm e a uma GPU compatível. Repetir o protocolo não significa obter números bit a bit idênticos em hardware e condições diferentes.

O estado atual é **rastreabilidade forte e reexecução analítica parcial**. A análise foi reexecutada para uma campanha Tupi4, mas não para todas as campanhas e saídas em um único fluxo limpo. Nenhuma nova coleta independente foi feita pelo job 833139. A replicação física e a reconstrução integral permanecem para a Etapa 3.

## O que precisa ser fechado para a Etapa 3

1. Confirmar a pergunta e o estimando principal: hoje, média de latência por condição dentro de cada job e peso igual entre jobs do mesmo nó. A banda `ΣB/ΣT` é complementar e deriva das mesmas observações.
2. Decidir como a meta de 5% se aplica às 160 condições e calcular J por nó com os dados entre jobs. Não chamar os dez jobs de calibração de tamanho amostral final.
3. Fixar protocolo, aquecimentos, critérios de validade e controles acessíveis. Hoje os cinco warm-ups transferem B inteiro em ambas as direções, mesmo quando a condição medida usa K chamadas. Não há evidência atual de que isso invalide as medições; se forem alterados para espelhar K, testar a mudança em piloto separado e versionar o protocolo.
4. Escolher, antes da campanha, um representante para cada um dos nove modelos identificados. Lunaris representa RX 7900 XT; Sirius é o mesmo modelo. A K20m é obrigatória no escopo e já tem piloto em Draco3/shared; seus resultados preliminares e a retomada estão em `docs/historico/K20M-ETAPA2-2026-10-26.md`.
5. Rodar a campanha formal apenas depois de registrar o desenho, preservar cada execução e reconstruir a análise completa do conjunto final.
6. Ler o roteiro, explicar os limites e ensaiar. A análise e a apresentação assistidas por IA não substituem a responsabilidade do grupo de interpretar e defender o trabalho.

## Resumo oral de 30 segundos

> A Etapa 2 retoma o microbenchmark da proposta e mede transferências RAM–GPU em 160 combinações de volume, memória, direção e fracionamento. A base principal tem 20 jobs, mas a meta de precisão de 5% ainda não foi atingida. Os testes de 25/10 são uma calibração separada, com apenas um job por nó. Eles sugerem que o contraste entre memória pinned e pageable depende do volume e da direção, mas ainda não permitem uma conclusão final. Para a Etapa 3, falta fechar a replicação, executar a campanha aprovada e reconstruir a análise completa.

## Arquivos e formato de entrega

- Manuscrito: `manuscript/etapa2-parcial.md`.
- Caderno de análise: `analysis/etapa2.Rmd`.
- Slides: `presentation/etapa2/CMP223-Etapa2-Parcial.pptx` — nove slides ativos, previstos para 12 minutos.
- Evidências e notas: `docs/historico/CADERNO-CIENTIFICO-2026-10-24.md`, `docs/historico/REPRODUTIBILIDADE-ETAPA2.md` e `docs/historico/VALIDACAO-CIENTIFICA-ETAPA2-ETAPA3-2026-10-25.md`.

O repositório não contém um PDF de relatório da Etapa 2. O `Projeto.pdf` pede a entrega do diretório de trabalho em `.tgz` e não exige um PDF separado para a parcial. O PDF de requisitos e a proposta em PDF da Etapa 1 são fontes, não relatórios atuais.
