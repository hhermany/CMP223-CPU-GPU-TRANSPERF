# Análise do teste do limiar de tamanho de pedaço (plano: workflow/limiar-pedaco-20261126.md). Escrita antes dos resultados.
# Uso: Rscript analysis/limiar_pedaco.R <dados/campanhas/limiar-pedaco-20261126> <entrega-e3/tabelas/ficha-hosts.csv> <saída>
suppressMessages({library(readr); library(dplyr); library(tidyr); library(ggplot2)})
a <- commandArgs(trailingOnly = TRUE); raiz <- a[1]; ficha <- read_csv(a[2], show_col_types = FALSE); out <- a[3]
dir.create(out, showWarnings = FALSE, recursive = TRUE)
le <- function(f) {
  l <- readLines(f); i <- grep("^gpu_name,", l)[1]
  read_csv(I(paste(l[i:length(l)], collapse = "\n")), show_col_types = FALSE) |>
    mutate(host = basename(dirname(dirname(f))), job = basename(dirname(f)), sdma = sub("^transfer-sdma_(.*)\\.csv$", "\\1", basename(f)))
}
d <- bind_rows(lapply(list.files(raiz, "^transfer-sdma_.*\\.csv$", recursive = TRUE, full.names = TRUE), le))
mj <- d |> group_by(host, sdma, job, memoria = host_memory, direcao = direction, bytes) |> summarise(us = mean(elapsed_ms) * 1000, .groups = "drop") |>
  left_join(ficha |> select(host, beta_GBs), by = "host") |> mutate(excesso_us = us - bytes / (beta_GBs * 1e3))
ic <- function(x) { n <- length(x); m <- mean(x); h <- qt(.975, n - 1) * sd(x) / sqrt(n); c(m = m, inf = m - h, sup = m + h) }
res <- mj |> group_by(host, sdma, memoria, direcao, bytes) |>
  summarise(J = n(), m = mean(excesso_us), inf = ic(excesso_us)[["inf"]], sup = ic(excesso_us)[["sup"]], .groups = "drop")
write_csv(res, file.path(out, "limiar-excesso.csv"))
# Saltos entre pedaços vizinhos, pareados por job (blocking)
saltos <- mj |> arrange(bytes) |> group_by(host, sdma, memoria, direcao, job) |>
  mutate(de = lag(bytes), salto = excesso_us - lag(excesso_us)) |> filter(!is.na(salto)) |>
  group_by(host, sdma, memoria, direcao, de, para = bytes) |>
  summarise(J = n(), m = mean(salto), inf = ic(salto)[["inf"]], sup = ic(salto)[["sup"]], .groups = "drop")
write_csv(saltos, file.path(out, "limiar-saltos.csv"))
# P1 (NVIDIA, pinned H2D): o maior salto positivo detectado fica entre 16 e 32 KiB?
p1 <- saltos |> filter(sdma == "na", memoria == "pinned", direcao == "H2D") |> group_by(host) |>
  summarise(maior_de = de[which.max(m)], maior_para = para[which.max(m)], maior_us = max(m),
            detectado = inf[which.max(m)] > 0, dentro_16_32 = maior_de >= 16384 & maior_para <= 32768, .groups = "drop") |>
  mutate(P1 = detectado & dentro_16_32)
write_csv(p1, file.path(out, "limiar-P1.csv"))
# P2 (AMD): o custo da cópia de 64 KiB menos o de 16 KiB (excesso) muda de sinal/some com SDMA desligado?
p2 <- mj |> filter(sdma %in% c("0", "1"), memoria == "pinned", bytes %in% c(16384, 65536)) |>
  select(host, sdma, job, direcao, bytes, excesso_us) |> pivot_wider(names_from = bytes, values_from = excesso_us) |>
  mutate(d = `65536` - `16384`) |> group_by(host, sdma, direcao) |>
  summarise(J = n(), m = mean(d), inf = ic(d)[["inf"]], sup = ic(d)[["sup"]], .groups = "drop")
write_csv(p2, file.path(out, "limiar-P2.csv"))
p <- ggplot(res |> filter(memoria == "pinned"), aes(factor(bytes / 1024), m, colour = sdma, group = sdma)) +
  geom_line() + geom_point() + geom_errorbar(aes(ymin = inf, ymax = sup), width = .2) + facet_grid(direcao ~ host, scales = "free_y") +
  expand_limits(y = 0) + labs(x = "tamanho da cópia (KiB), K = 1", y = "tempo − B/β (µs)", colour = "SDMA") + theme_bw(10)
ggsave(file.path(out, "limiar-excesso.png"), p, width = 12, height = 6, dpi = 140)
cat("LIMIAR_ANALISE_OK\n"); print(as.data.frame(p1)); print(as.data.frame(p2))
