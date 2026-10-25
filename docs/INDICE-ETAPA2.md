# Etapa 2 — ponto de entrada

## Estado científico em 25/10/2026

A Etapa 2 põe em prática as perguntas e fatores prometidos na Etapa 1, registra correções motivadas pelos experimentos e deixa um protocolo mais claro para a Etapa 3.

- **Base principal preliminar:** 20 jobs, 89.600 medições, oito nós. Cidia, Hype5, Lunaris, Poti2, Saude e Sirius têm J=3/N=30; Beagle e Blaise têm J=1/N=10, sem estimativa de variação entre jobs.
- **Auditoria dos seis jobs de 11/10:** os fontes preservados mostram a mesma janela medida dos outros 14 jobs: K cópias mais sincronização final, com pré-sincronização fora do relógio. Esses seis permanecem na base. Não há snapshots pareados nem metadados do binário para eles; isso limita a proveniência, sem provar que os executáveis eram idênticos.
- **Calibração de 25/10:** dez pares completos, 48.000 tempos, J=1 por nó; suplemento descritivo separado, fora da base principal. Não é experimento final nem campanha formal. Draco3 ainda é uma pendência operacional no último estado registrado.
- **Precisão:** nenhum dos seis nós com J=3 atende a meta de semi-amplitude relativa de 5% em todas as 160 condições. Não declarar N=30/J=3 suficientes nem usar projeções antigas como aprovação de N/J.
- **Carga:** B/M/D/K, com K dividindo o mesmo volume B; cinco warm-ups transferem B inteiro nas duas direções. Esse detalhe não espelha K, mas não há evidência de que invalide os resultados atuais. Congelar a decisão ou avaliá-la em piloto versionado antes da Etapa 3.
- **Gráficos:** o deck tem nove slides para cerca de 12 minutos. O slide 6 apresenta a interação pinned/pageable por volume e direção; os histogramas PDF são diagnósticos de uma campanha Tupi4/J=1, não gráficos da base principal. Escalas livres e classes limitam comparações de altura/modos; ECDF e sequência ajudam a contextualizar, mas não provam causa nem precisão entre jobs.
- **Reprodutibilidade:** o job Slurm 833139 reexecutou o R/RMarkdown de uma campanha Tupi4. Isso comprova reexecução analítica parcial, não repetição física nem reconstrução integral do estudo.
- **Validação local:** 4 testes do deck, 27 testes da suíte e `git diff --check` passaram nesta revisão. O PPTX foi inspecionado no Keynote e o PDF de histogramas no Preview.

## O que falta

1. Revisão e ensaio oral pelo grupo, incluindo a capacidade de explicar estimando, B/M/D/K, N versus J, limitações dos histogramas e o que os resultados permitem concluir.
2. Congelar por escrito protocolo, controles, dimensionamento, cobertura e critérios de aceitação da campanha formal da Etapa 3. Não lançar novos benchmarks até isso estar aprovado.
3. Completar a calibração operacional/estatística conforme o protocolo que vier a ser aprovado; resolver Draco3 ou registrar a redução de escopo.
4. Submeter no Moodle o arquivo `.tgz` revisado. Nenhuma submissão foi feita nesta revisão. O Projeto.pdf não pede um PDF de relatório separado para a entrega parcial; o PDF de histogramas é material de diagnóstico.

## Arquivos para ler

- `docs/GUIA-ETAPA2-PARA-APRESENTAR.md` — explicação direta dos resultados, gráficos e pontos para a fala.
- `manuscript/etapa2-parcial.md` — promessas da Etapa 1, método, resultados, limites e plano.
- `docs/VALIDACAO-CIENTIFICA-ETAPA2-ETAPA3-2026-10-25.md` — crítica científica e rubricada, com separação entre base, suplemento e campanha formal.
- `docs/AUDITORIA-JANELA-MEDIDA-BASE-ETAPA2-2026-10-25.md` — evidência da janela nos seis jobs antigos.
- `docs/ADERENCIA-AULAS-LUCAS.md` — relação entre conteúdos do Moodle e decisões do projeto.
- `docs/REPRODUTIBILIDADE-ETAPA2.md` — o que foi e o que não foi reexecutado.
- `docs/REVISAO-CIENTIFICA-2026-10-24.md` — precisão, distribuições, modelos e diagnóstico da base de 20 jobs.
- `docs/CADERNO-CIENTIFICO-2026-10-24.md` — histórico de evidências, decisões e limitações.
- `presentation/etapa2/CMP223-Etapa2-Parcial.pptx` e `presentation/etapa2/roteiro-etapa2-20261024.md` — deck e fala.
- `analysis/etapa2.Rmd` e `manuscript/evidence/rmarkdown-render-20261025-job833139/` — caderno e recibo do render parcial.

## Pacote e execução

O pacote revisável `.tgz`, seu hash SHA-256 e commit de origem ficam registrados em `../entregas/ultima-preparacao.json`. O relatório exato de extração, hashes e testes está em `docs/scientific-validation-20261025/final-package-validation-20261025T215822Z.json`. A preparação não é submissão final nem comprovante de envio ao Moodle. Revalidar o arquivo específico depois de qualquer alteração.

Coletas físicas pertencem aos nós alocados pelas partições Slurm autorizadas. Não executar benchmark no frontend/login do PCAD. Falhas e dados brutos devem permanecer preservados; correções de código valem para execuções futuras, sem reescrever medições arquivadas.

A última fotografia operacional consolidada é datada e não equivale a consulta ao vivo. Ver `docs/scientific-validation-20261025/calibration-state-20261025T171900Z.json` e conferir o estado atual antes de qualquer decisão de fila.
