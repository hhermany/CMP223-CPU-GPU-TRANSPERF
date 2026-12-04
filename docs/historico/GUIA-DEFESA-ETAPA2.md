# Guia de defesa da Etapa 2 — 30/10/2026

Apresentação: `presentation/etapa2/CMP223-Etapa2-Entrega.pptx`, 10 slides, ≈ 9 min 25 s (o tempo sugerido de cada slide está nas notas). A fala completa e as fontes de cada número estão nas notas do PPTX; aqui ficam a frase-chave de cada slide e as respostas para as perguntas prováveis.

## Roteiro: uma frase por slide

| # | Slide | Tempo | Frase-chave |
|---|---|---:|---|
| 1 | Título | 30 s | "Medimos o custo de copiar dados entre RAM e GPU em 11 configurações; a campanha formal já foi executada." |
| 2 | Etapa 1 → 2 | 55 s | "A proposta não foi trocada: 11 configurações, 160 condições, e a campanha formal com 442 jobs." |
| 3 | O que mudou e o que está cumprido | 55 s | "A meta de Jain foi atingida em 1.750 de 1.760 combinações; erramos uma conta e corrigimos com errata." |
| 4 | Resultado principal | 80 s | "O volume decide se pinned compensa: até 16 KiB não compensa; em 256 MiB dá 1,6 vez mais banda." |
| 5 | Pinned e fracionamento | 50 s | "Nos 11 hosts, pinned ganha em 62 a 80 de 80 pares e fracionar custa mais em 115 a 120 de 120." |
| 6 | Banda e enlace PCIe | 55 s | "Mesma GPU, 4 vezes de diferença: comparar GPUs aqui é comparar sistemas." |
| 7 | Dois tipos de variabilidade | 55 s | "Picos raros dentro do job, que a mediana absorve, e um job inteiro diferente, que só a replicação revela." |
| 8 | Instrumento | 55 s | "O verificador antigo aceitava cópias omitidas; o v3 detecta todas as falhas injetadas." |
| 9 | Quantos jobs | 80 s | "A meta é a mesma; o número de jobs depende da variabilidade de cada host: de 12 a 115." |
| 10 | Adiantado e orientação | 50 s | "A Etapa 3 está adiantada; queremos sua orientação em quatro pontos." |

## Perguntas prováveis e respostas curtas

**Por que 30 repetições por job, e não mais?**
Porque cada repetição da grade custa de 7 a 60 s conforme o host, quase tanto quanto abrir um job (≈ 36 s). Com esse custo, mais repetições não barateiam a meta, e mais jobs também cobrem a variação entre alocações. Chegamos a propor 100 repetições, com uma conta de custo errada; o primeiro job mostrou o erro, e a proposta foi retirada por errata. Fonte: caderno, "ERRATA: custo por repetição".

**Como vocês definiram o número de jobs de cada host?**
Pela fórmula de Jain para o IC da média, com a média de cada job como unidade: o menor J com t(0,975; J−1) · CV / √J ≤ 5%, na pior das 160 condições. O CV veio do piloto de 20 jobs por host, com o desvio no limite superior de 95%, para levar em conta a incerteza do próprio piloto. Fonte: `docs/DECISAO-CAMPANHA-FORMAL-ETAPA3.md`.

**Isso funcionou na prática, ou é só projeção?**
Funcionou e foi testado duas vezes em dados novos, com a previsão registrada no Git antes de rodar. No Lunaris, 159/160 condições na meta; na campanha formal, 1.750/1.760.

**A mediana não é uma escolha feita depois de ver os dados?**
Não. Ela foi definida antes da coleta formal, como estimando secundário, e a média continua sendo o principal, como na proposta. Os dois são sempre reportados. A mediana é calculada dentro de cada job e o IC continua entre jobs, para não tratar repetições como réplicas independentes. Fonte: decisão de 28/10, commit `bb79474`.

**Por que não remover o job anômalo do Lunaris?**
Porque remover dados para atingir a meta é o que a aula de pesquisa reprodutível critica, e o plano proibia isso antes da coleta. Aquele job foi uma alocação real que se comportou diferente; é exatamente a variação que repetir jobs deve revelar. Ele está identificado, investigado e relatado. É uma das perguntas que levamos ao professor.

**O que causou a lentidão daquele job?**
Não sabemos. Comparamos 1.382 campos do estado do host antes e depois do job com os outros 27, e nada se destaca. Só o caminho pageable D2H ficou lento, o que sugere algo no host durante o job, mas sem monitoramento contínuo não dá para afirmar.

**Por que o Beagle é tão mais lento que o Saude, se a GPU é a mesma?**
O enlace PCIe registrado é diferente: o Beagle está em Gen2 com 8 vias, o Saude em Gen3 com 16. A banda observada (3,2 contra 12 GB/s) é compatível com essa diferença. O enlace foi lido depois de cada job, não durante as cópias, e CPU e chipset também mudam; por isso falamos em associação, não em causa isolada.

**Pinned é sempre melhor?**
Não. Até 16 KiB em H2D, pinned é ligeiramente mais lento nas GPUs NVIDIA; a partir de 64 KiB, ganha de 1,5 a 2,9 vezes. Há interação entre volume e memória.

**Os resultados valem para aplicações reais?**
Não diretamente. O workload é o primitivo de cópia, sem kernel de aplicação, e mede o tempo até a conclusão observado pelo host. É um limite declarado desde a proposta.

**Os intervalos são simultâneos para as 160 condições?**
Não. São intervalos individuais por condição. Com 160 condições, algumas fora da meta são esperadas mesmo com o J certo.

**Como alguém refaz o estudo?**
Cada job gera um `.tar.gz` com o CSV, os metadados e o SHA256, e uma linha no registro da campanha. Os planos, as análises e as figuras estão versionados; as figuras são geradas em R no pack Guix via Slurm. Fonte: `README.md`.

**Qual foi o papel da IA?**
Auxiliou código, análise, redação e slides; as decisões científicas e a defesa são do autor. Os erros da IA e as correções estão em `docs/uso-de-ia.md`. Nenhuma medição foi sintetizada.

## O que pedir ao professor (slide 10)

1. A média das medianas por job é um estimando secundário adequado para a Etapa 3?
2. O job anômalo do Lunaris deve ser só relatado, ou também repetido numa coleta separada?
3. Faz sentido normalizar as comparações entre hosts pelo enlace PCIe?
4. Que abordagem de modelos por regime de volume ele sugere?
