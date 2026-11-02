# Projeto experimental da campanha formal gerado por código (estilo DoE.base::fac.design do ERAD 2020).
# O pacote DoE.base não está no pack Guix 832008 e não se instala nada no PCAD; o fatorial completo é gerado com
# expand.grid, que produz a mesma tabela. A ordem aleatória das 160 condições não é sorteada aqui: o benchmark a
# sorteia a cada repetição (mt19937_64 com a semente do job, std::shuffle), e a ordem realizada fica gravada na
# coluna condition_order de cada transfer.csv (verificada em analysis/repeticoes_formal.py).
# Saídas: <dir>/projeto-experimental-formal-condicoes.csv (160 linhas) e <dir>/projeto-experimental-formal-jobs.csv
# (um job por linha, com a semente e, se o registro for dado, o job realizado).
# Uso: Rscript --vanilla analysis/projeto_experimental.R <plano.json> <dir de saída> [registro.jsonl]
suppressPackageStartupMessages({library(jsonlite); library(dplyr); library(readr)})
a <- commandArgs(trailingOnly = TRUE); plano <- fromJSON(a[1], simplifyVector = FALSE); out <- a[2]
dir.create(out, showWarnings = FALSE, recursive = TRUE)
set.seed(20261028)  # só para a coluna ordem_exemplo; a ordem usada nas coletas é a do benchmark
cond <- expand.grid(B_bytes = unlist(plano$B_bytes), M = c("pageable", "pinned"), D = c("H2D", "D2H"), K = c(1, 4, 16, 64),
                    KEEP.OUT.ATTRS = FALSE, stringsAsFactors = FALSE) |>
  mutate(condicao = row_number(), bytes_por_copia = B_bytes / K, ordem_exemplo = sample(n()), N_repeticoes = plano$N,
         aquecimentos = plano$warmup)
stopifnot(nrow(cond) == 160, all(cond$B_bytes %% cond$K == 0))
write_csv(cond, file.path(out, "projeto-experimental-formal-condicoes.csv"))
J <- plano$J_per_platform
jobs <- bind_rows(lapply(names(plano$platforms), function(h) {
  p <- plano$platforms[[h]]
  tibble(host = h, indice = seq_len(J[[h]]), semente = plano$seed_base + seq_len(J[[h]]) + 100 * p$seed_group,
         particao = p$partition, backend = p$backend, teto_s = plano$walltime$seconds_by_node[[h]])
}))
if (length(a) >= 3) {
  r <- stream_in(file(a[3]), verbose = FALSE) |> as_tibble()
  r <- r |> filter(status == "COMPLETO") |> transmute(host = node, indice = as.integer(index), semente_realizada = as.numeric(seed),
                                                      job_slurm = slurm_job_id, inicio_utc = started_utc)
  jobs <- left_join(jobs, r, by = c("host", "indice"))
  stopifnot(all(jobs$semente == jobs$semente_realizada, na.rm = TRUE))
  cat("jobs planejados:", nrow(jobs), " realizados:", sum(!is.na(jobs$job_slurm)), " sementes iguais ao plano: sim\n")
}
write_csv(jobs, file.path(out, "projeto-experimental-formal-jobs.csv"))
print(count(jobs, host, name = "J"))
