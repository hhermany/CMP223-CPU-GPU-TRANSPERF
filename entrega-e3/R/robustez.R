# Robustez das conclusões (Aulas 21 e 22): três perguntas que o IC por si só não responde.
#  1. Influência de um job: o resultado depende de um único job? Retira-se UM job de cada vez, de qualquer host
#     (leave-one-job-out), e mede-se a maior mudança da média. O 1º lugar é "estável" se nenhuma retirada isolada troca o
#     líder (R-016): nem tirar um job do líder o deixa atrás de outro host, nem tirar um job de outro host o põe à
#     frente do líder. Como critério mais conservador, também se registra o antigo, que combina duas retiradas
#     simultâneas (a pior do líder e a melhor do 2º): loo_max(líder) < loo_min(2º).
#  2. Dependência entre jobs: o IC t supõe médias de job independentes. Mede-se a autocorrelação de lag 1 das médias de
#     job na ordem de execução de cada host (só onde J >= 10); limite de 1%: |r1| > 2,576/sqrt(J).
#  3. Meta de precisão: lista nominal de cada host × condição que não atingiu IC95% de até ±5% da média.
# Jobs aprovados. Nenhum dado é excluído; o resultado entra no relatório como ressalva.
# Uso: Rscript entrega-e3/R/robustez.R <dir-verificacao> <hardware.csv> <dir-tabelas>
suppressMessages({library(readr); library(dplyr); library(tidyr)})
a <- commandArgs(trailingOnly = TRUE); ver <- a[1]; ordem_hw <- read_csv(a[2], show_col_types = FALSE)$host; tab <- a[3]
jobs <- read_csv(file.path(ver, "verificacao-jobs.csv"), show_col_types = FALSE) |> filter(!reprovado) |> select(host, indice)
mj <- read_csv(file.path(ver, "verificacao-amostras.csv.gz"), show_col_types = FALSE) |>
  semi_join(jobs, by = c("host", "indice")) |>
  group_by(host, indice, memoria, bytes, direcao, k) |> summarise(m = mean(ms) * 1000, .groups = "drop")
cond <- c("memoria", "bytes", "direcao", "k")

# 1. leave-one-job-out
loo <- mj |> group_by(host, across(all_of(cond))) |>
  summarise(J = n(), media = mean(m), loo_min = min((sum(m) - m) / (J - 1)), loo_max = max((sum(m) - m) / (J - 1)),
            job_mais_influente = indice[which.max(abs((sum(m) - m) / (J - 1) - mean(m)))], .groups = "drop") |>
  mutate(mudanca_max_rel = pmax(media - loo_min, loo_max - media) / media)
lid <- loo |> group_by(across(all_of(cond))) |> arrange(media, .by_group = TRUE) |>
  summarise(lider = host[1], segundo = host[2],
            # R-016: uma retirada só, de qualquer host
            lider_estavel_um_job = loo_max[1] < min(media[-1]) & all(loo_min[-1] > media[1]),
            # critério combinado (duas retiradas ao mesmo tempo), mais conservador; mantido e declarado como tal
            lider_robusto_combinado = loo_max[1] < loo_min[2], .groups = "drop")
write_csv(loo, file.path(tab, "robustez-loo.csv")); write_csv(lid, file.path(tab, "robustez-lider.csv"))

# 2. lag 1 entre médias de job, na ordem de execução
lag1 <- function(x) { x <- x - mean(x); sum(x[-1] * x[-length(x)]) / sum(x^2) }
dep <- mj |> arrange(indice) |> group_by(host, across(all_of(cond))) |>
  summarise(J = n(), r1 = if (n() >= 10) lag1(m) else NA_real_, .groups = "drop") |>
  mutate(dependente = !is.na(r1) & abs(r1) > 2.576 / sqrt(J))
write_csv(dep, file.path(tab, "robustez-lag-entre-jobs.csv"))

# 3. precisão: falhas nominais
rk <- read_csv(file.path(tab, "ranking-host-condicao.csv"), show_col_types = FALSE)
falhas <- rk |> filter(!meta_5pct) |> select(host, memoria, bytes, direcao, k, J, media, semi_ic, precisao_rel, rank) |>
  mutate(host = factor(host, ordem_hw)) |> arrange(host, memoria, direcao, k, bytes)
write_csv(falhas, file.path(tab, "precisao-falhas.csv"))
rot <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), paste(b / 2^10, "KiB"))
v <- function(x, d) formatC(x, format = "f", digits = d, decimal.mark = ",")
writeLines(c("% Gerado por entrega-e3/R/robustez.R. Combinações host x condição com IC95% maior que ±5% da média (jobs aprovados).",
  "\\begin{tabular}{l l l r r r r r}", "\\toprule",
  "Host & Memória & Direção & K & Tamanho & J & IC95\\% ($\\pm$\\%) & Posição \\\\ \\midrule",
  sprintf("%s & %s & %s & %d & %s & %d & %s & %d \\\\", falhas$host, falhas$memoria, falhas$direcao, as.integer(falhas$k),
          rot(falhas$bytes), as.integer(falhas$J), v(100 * falhas$precisao_rel, 1), as.integer(falhas$rank)),
  "\\bottomrule", "\\end{tabular}"), file.path(tab, "precisao-falhas.tex"))

res <- tibble(
  host_condicao = nrow(loo),
  loo_mudanca_max_mediana = median(loo$mudanca_max_rel), loo_mudanca_max = max(loo$mudanca_max_rel),
  loo_acima_5pct = sum(loo$mudanca_max_rel > 0.05),
  condicoes = nrow(lid), lider_estavel_um_job = sum(lid$lider_estavel_um_job), lider_robusto_combinado = sum(lid$lider_robusto_combinado),
  lag_testadas = sum(!is.na(dep$r1)), lag_dependentes = sum(dep$dependente), lag_esperado_1pct = round(0.01 * sum(!is.na(dep$r1)), 1),
  precisao_falhas = nrow(falhas))
write_csv(res, file.path(tab, "robustez-resumo.csv"))
pd <- dep |> filter(!is.na(r1)) |> group_by(host = factor(host, ordem_hw)) |>
  summarise(J = max(J), testadas = n(), dependentes = sum(dependente), r1_mediano = median(r1), .groups = "drop")
write_csv(pd, file.path(tab, "robustez-lag-por-host.csv"))
print(res, width = 200); print(pd); print(falhas, n = 40)
print(loo |> arrange(desc(mudanca_max_rel)) |> head(10), width = 200)
cat("ROBUSTEZ_OK\n")
