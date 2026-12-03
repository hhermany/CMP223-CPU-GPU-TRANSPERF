# Projeto experimental da campanha da entrega, gerado por código e conferido contra o que rodou (critério DOE do
# enunciado: "código que produz o projeto"; Aula 9 e ERAD 2020, Aula 13: projeto em CSV -> execução -> CSV -> R).
# Antes, só a campanha de 28/10 tinha a tabela do projeto (analysis/projeto_experimental.R); a campanha final não.
#  1. As 160 condições (fatorial completo B x M x D x K, expand.grid: o DoE.base do exemplo do ERAD não está no pack Guix).
#  2. Os jobs planejados por host (J do plano) com a semente pela regra do plano (seed_base + índice + passo x grupo).
#  3. Conferência contra o registro da campanha: cada job realizado tem a semente da regra (inclusive as reposições,
#     índices acima de J, pedidas pelo próprio workload quando um job reprova).
#  4. Conferência contra as medidas (verificacao-amostras.csv.gz): em cada repetição de cada job, a ordem das 160
#     condições é uma permutação de 1..160 com as 160 condições; conta quantas ordens distintas houve.
# Saídas: projeto-condicoes.csv, projeto-jobs.csv, projeto-valores.csv (macros nProj*).
# Uso: Rscript entrega-e3/R/projeto.R <plano.json> <dir-campanha> <dir-verificacao> <dir-tabelas>
suppressPackageStartupMessages({library(jsonlite); library(dplyr); library(readr)})
a <- commandArgs(trailingOnly = TRUE); plano <- fromJSON(a[1], simplifyVector = FALSE); camp <- a[2]; ver <- a[3]; tab <- a[4]
passo <- if (is.null(plano$seed_group_stride)) 100 else plano$seed_group_stride
cond <- expand.grid(B_bytes = unlist(plano$B_bytes), M = c("pageable", "pinned"), D = c("H2D", "D2H"), K = c(1, 4, 16, 64),
                    KEEP.OUT.ATTRS = FALSE, stringsAsFactors = FALSE) |>
  mutate(condicao = row_number(), bytes_por_copia = B_bytes / K, N_repeticoes = plano$N, aquecimentos = plano$warmup)
stopifnot(nrow(cond) == 160, all(cond$B_bytes %% cond$K == 0))
write_csv(cond, file.path(tab, "projeto-condicoes.csv"))
Jp <- unlist(plano$J_per_platform)   # J por host (nome diferente da coluna J, para não confundir no mutate)
grupo <- vapply(plano$platforms, function(p) as.numeric(p$seed_group), numeric(1))
plan <- bind_rows(lapply(names(Jp), function(h) tibble(host = h, indice = seq_len(Jp[[h]]), J = Jp[[h]]))) |>
  mutate(semente_plano = plano$seed_base + indice + passo * grupo[host])
reg <- stream_in(file(Sys.glob(file.path(camp, "registro-*.jsonl"))[1]), verbose = FALSE) |> as_tibble() |>
  filter(status == "COMPLETO") |>
  transmute(host = node, indice = as.integer(index), semente = as.numeric(seed), job_slurm = slurm_job_id, inicio_utc = started_utc)
jobs <- full_join(plan, reg, by = c("host", "indice")) |>
  mutate(J = unname(Jp[host]), reposicao = indice > J,
         semente_regra = plano$seed_base + indice + passo * grupo[host], semente_ok = semente == semente_regra) |>
  arrange(match(host, names(Jp)), indice)
write_csv(jobs, file.path(tab, "projeto-jobs.csv"))
real <- jobs |> filter(!is.na(job_slurm))
stopifnot(all(real$semente_ok), !anyDuplicated(real$semente))
# Ordem das condições em cada repetição: permutação de 1..160 com as 160 condições, conferida nas medidas
am <- read_csv(file.path(ver, "verificacao-amostras.csv.gz"), col_select = c(host, indice, memoria, bytes, direcao, k, repeticao, ordem),
               show_col_types = FALSE)
rp <- am |> group_by(host, indice, repeticao) |>
  summarise(n = n(), ordens = n_distinct(ordem), min = min(ordem), max = max(ordem),
            conds = n_distinct(memoria, bytes, direcao, k),
            seq = paste(paste(memoria, bytes, direcao, k)[order(ordem)], collapse = "|"), .groups = "drop")
ok_perm <- with(rp, n == 160 & ordens == 160 & min == 1 & max == 160 & conds == 160)
stopifnot(all(ok_perm))
int <- function(x) format(x, big.mark = ".", decimal.mark = ",")
o <- "projeto-*.csv (entrega-e3/R/projeto.R)"
val <- tibble(macro = c("nProjCondicoes", "nProjJobsPlano", "nProjJobsReal", "nProjReposicoes", "nProjSementesOk",
                        "nProjRepeticoes", "nProjPermutacoesOk", "nProjOrdensDistintas", "nProjPasso"),
              valor = c(int(nrow(cond)), int(nrow(plan)), int(nrow(real)), int(sum(real$reposicao)), int(sum(real$semente_ok)),
                        int(nrow(rp)), int(sum(ok_perm)), int(n_distinct(rp$seq)), int(passo)),
              origem = o)
write_csv(val, file.path(tab, "projeto-valores.csv"))
cat("PROJETO_OK condicoes", nrow(cond), "jobs plano", nrow(plan), "realizados", nrow(real), "reposicoes", sum(real$reposicao),
    "repeticoes", nrow(rp), "ordens distintas", n_distinct(rp$seq), "\n")
