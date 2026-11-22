# Sumários por host × condição e ranking dos 11 hosts (Aulas 20 e 21; feedback da E2).
# Unidade estatística: o job (média das N repetições do job). IC95% t com J−1 graus de liberdade.
# Entrada: saídas de analysis/verificar_campanha.py (amostras em ordem + aprovação de cada job).
# Uso: Rscript entrega-e3/R/sumarios.R <dir-verificacao> <hardware.csv> <saida-tabelas>
suppressMessages({library(readr); library(dplyr); library(tidyr)})
a <- commandArgs(trailingOnly = TRUE); ver <- a[1]; hw <- read_csv(a[2], show_col_types = FALSE); out <- a[3]
dir.create(out, showWarnings = FALSE, recursive = TRUE)
ordem <- hw$host                                           # pior → melhor enlace, ordem fixa do projeto
jobs <- read_csv(file.path(ver, "verificacao-jobs.csv"), show_col_types = FALSE) |> select(host, indice, reprovado)
am <- read_csv(file.path(ver, "verificacao-amostras.csv.gz"), show_col_types = FALSE) |>
  mutate(us = ms * 1000)

# Média de cada job (unidade) e forma das medidas brutas (histograma antes da média, Aula 20).
por_job <- am |> group_by(host, indice, memoria, bytes, direcao, k) |>
  summarise(media_job = mean(us), mediana_job = median(us), .groups = "drop") |>
  left_join(jobs, by = c("host", "indice"))
write_csv(por_job, file.path(out, "medias-por-job.csv"))   # para os gráficos que mostram cada job (anotação de 18/11)
forma <- am |> semi_join(jobs |> filter(!reprovado), by = c("host", "indice")) |>
  group_by(host, memoria, bytes, direcao, k) |>
  summarise(assimetria = { x <- us; m <- mean(x); mean((x - m)^3) / mean((x - m)^2)^1.5 },
            q1 = quantile(us, .25), mediana_bruta = median(us), q3 = quantile(us, .75), .groups = "drop")

resumo <- function(d) d |> group_by(host, memoria, bytes, direcao, k) |>
  summarise(J = n(), media = mean(media_job), dp_jobs = sd(media_job),
            mediana = mean(mediana_job),
            semi_ic = qt(.975, J - 1) * dp_jobs / sqrt(J), .groups = "drop") |>
  mutate(ic_inf = media - semi_ic, ic_sup = media + semi_ic, cov = dp_jobs / media,
         precisao_rel = semi_ic / media, meta_5pct = precisao_rel <= 0.05)

s_aprov <- resumo(por_job |> filter(!reprovado)) |> mutate(base = "aprovados")
s_todos <- resumo(por_job) |> mutate(base = "todos")

# Ranking por condição: menor média = 1. Diferença para o host seguinte e para o líder por Welch nas médias de job,
# com correção de Holm sobre os 55 pares de hosts de cada condição, antes de selecionar pelo ranking (R-001). O 1º grupo é o líder mais os hosts sem diferença
# detectada para ele (R-003): não se encadeiam vizinhos.
welch_prox <- function(d, pj) {
  # R-001 (revisão de e9aa92d): a família da condição são os 55 pares de hosts (11 × 10 / 2). Os 55 testes de Welch
  # são calculados ANTES de olhar o ranking e corrigidos por Holm uma única vez; as decisões contra o vizinho e contra
  # o líder leem o valor p ajustado do par correspondente. Selecionar os pares pelo ranking e depois corrigir só
  # esses deixava o erro tipo I em 14,8% numa simulação com hosts iguais (revisão independente, 22/11).
  # Os IC95% desenhados (dif_inf, dif_sup) são individuais; a classificação usa os p ajustados.
  d <- arrange(d, media); hs <- d$host
  pares <- t(combn(hs, 2))
  pv <- apply(pares, 1, function(h) t.test(pj$media_job[pj$host == h[1]], pj$media_job[pj$host == h[2]], var.equal = FALSE)$p.value)
  padj <- p.adjust(pv, "holm")
  p_par <- function(a, b) { i <- which((pares[, 1] == a & pares[, 2] == b) | (pares[, 1] == b & pares[, 2] == a)); padj[i] }
  d$dif_prox <- NA_real_; d$dif_inf <- NA_real_; d$dif_sup <- NA_real_; d$p_prox_holm <- NA_real_
  d$dif_lider <- 0; d$p_lider_holm <- NA_real_
  xl <- pj$media_job[pj$host == hs[1]]
  for (i in seq_len(nrow(d) - 1)) {
    x <- pj$media_job[pj$host == hs[i]]; y <- pj$media_job[pj$host == hs[i + 1]]
    t <- t.test(y, x, var.equal = FALSE)
    d$dif_prox[i] <- mean(y) - mean(x); d$dif_inf[i] <- t$conf.int[1]; d$dif_sup[i] <- t$conf.int[2]
    d$p_prox_holm[i] <- p_par(hs[i], hs[i + 1])
    d$dif_lider[i + 1] <- mean(y) - mean(xl); d$p_lider_holm[i + 1] <- p_par(hs[1], hs[i + 1])
  }
  d |> mutate(rank = row_number(), familia_holm = nrow(pares),
              distinguivel_do_proximo = !is.na(p_prox_holm) & p_prox_holm < 0.05 & dif_prox > 0,
              primeiro_grupo = rank == 1 | (!is.na(p_lider_holm) & p_lider_holm >= 0.05))
}
rank_de <- function(s, pj) s |> group_by(memoria, bytes, direcao, k) |>
  group_modify(~ welch_prox(.x, pj |> semi_join(.y, by = c("memoria", "bytes", "direcao", "k")))) |> ungroup()
r_aprov <- rank_de(s_aprov |> select(-base), por_job |> filter(!reprovado))
r_todos <- rank_de(s_todos |> select(-base), por_job) |> select(host, memoria, bytes, direcao, k, rank_todos = rank)
r_med <- s_aprov |> group_by(memoria, bytes, direcao, k) |> mutate(rank_mediana = rank(mediana, ties.method = "first")) |>
  ungroup() |> select(host, memoria, bytes, direcao, k, rank_mediana)

final <- r_aprov |> left_join(r_todos, by = c("host", "memoria", "bytes", "direcao", "k")) |>
  left_join(r_med, by = c("host", "memoria", "bytes", "direcao", "k")) |>
  left_join(forma, by = c("host", "memoria", "bytes", "direcao", "k")) |>
  mutate(host = factor(host, levels = ordem)) |> arrange(memoria, direcao, k, bytes, rank)
write_csv(final, file.path(out, "ranking-host-condicao.csv"))

# Resumos de decisão (escritos para o caderno e o relatório).
dec <- tibble(
  condicoes = n_distinct(paste(final$memoria, final$bytes, final$direcao, final$k)),
  host_condicao = nrow(final),
  meta_5pct_atingida = sum(final$meta_5pct),
  lider_igual_media_mediana = sum(final$rank == 1 & final$rank_mediana == 1),
  lider_igual_aprovados_todos = sum(final$rank == 1 & final$rank_todos == 1),
  posicoes_iguais_media_mediana = sum(final$rank == final$rank_mediana),
  posicoes_iguais_aprovados_todos = sum(final$rank == final$rank_todos),
  lider_distinguivel_do_segundo = sum(final$rank == 1 & final$distinguivel_do_proximo, na.rm = TRUE),
  hosts_no_primeiro_grupo_mediana = median(table(paste(final$memoria, final$bytes, final$direcao, final$k)[final$primeiro_grupo])),
  correcao = "Welch com Holm sobre os 55 pares de hosts de cada condição")
write_csv(dec, file.path(out, "decisoes-ranking.csv"))
precisao <- final |> group_by(host) |>
  summarise(J_aprovados = max(J), condicoes = n(), na_meta = sum(meta_5pct), pior_precisao = max(precisao_rel), .groups = "drop")
write_csv(precisao, file.path(out, "precisao-por-host.csv"))
lideres <- final |> filter(rank == 1) |> count(host, name = "condicoes_em_1o") |> arrange(desc(condicoes_em_1o))
write_csv(lideres, file.path(out, "lideres.csv"))
print(dec); print(precisao); print(lideres)
