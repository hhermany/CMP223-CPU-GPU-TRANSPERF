# Por que placas de mesma geração e lanes entregam vazões diferentes (pedido do autor, 13/12/2026): a vazão de cada host
# ao longo das campanhas, separada pelo boot do nó em que cada job rodou.
# Achado que motivou a análise (docs/ACHADOS-E3.md, A6): Tupi4 e Poti2 entregavam cerca de 24 GB/s (pinned, CPU→GPU,
# 256 MiB) até 03/11 e 18,7 GB/s na campanha final, com GPU, driver, kernel, linha de comando do kernel e enlace
# registrados iguais e o mesmo resultado com as duas versões do código (teste A/B no mesmo job). Aqui se pergunta se a
# mudança acompanha o reinício de cada nó, usando o horário do boot que cada job gravou (utc − monotonic).
# Análise retrospectiva, descritiva, feita depois de ver o achado: não há regra registrada antes. Para cada host, as
# épocas de boot cobertas por jobs; a diferença entre épocas consecutivas é a diferença das médias de job (Welch, IC95%),
# em GB/s, sem razão entre alternativas. Todos os jobs completos de cada campanha com o mesmo benchmark entram (a
# verificação R1/R2 só existe na campanha final); a campanha de afinidade NUMA fica de fora, porque muda a CPU.
# Entrada: tabelas/vazao-por-job-reinicio.csv.gz (analysis/vazao_por_reinicio.py).
# Saídas: tabelas/reinicio-por-boot.csv, reinicio-mudancas.csv, reinicio-tamanhos.csv; figuras/F13-reinicio.pdf.
# Uso: Rscript entrega-e3/R/reinicio.R <tabelas> <hardware.csv> <figuras>
suppressMessages({library(readr); library(dplyr); library(tidyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE); tab <- a[1]; hw <- read_csv(a[2], show_col_types = FALSE); fig <- a[3]
dir.create(fig, showWarnings = FALSE, recursive = TRUE)
nome <- function(h) paste0(toupper(substr(h, 1, 1)), substring(h, 2))
GRANDE <- 2^28

d <- read_csv(file.path(tab, "vazao-por-job-reinicio.csv.gz"), show_col_types = FALSE,
              col_types = cols(job = col_character(), utc = col_datetime(), boot = col_datetime())) |>
  mutate(vazao = bytes / (media_ms * 1e6))
# Épocas de boot: o boot calculado varia alguns segundos entre jobs (ajuste do relógio); boots a menos de 6 h são o mesmo.
epocas <- d |> distinct(host, boot) |> arrange(host, boot) |> group_by(host) |>
  mutate(epoca = cumsum(c(TRUE, diff(as.numeric(boot)) > 6 * 3600))) |>
  group_by(host, epoca) |> mutate(boot_epoca = min(boot)) |> ungroup()
d <- d |> left_join(epocas, by = c("host", "boot"))

ic <- function(x) { n <- length(x); if (n < 2) return(c(NA, NA)); mean(x) + c(-1, 1) * qt(.975, n - 1) * sd(x) / sqrt(n) }
g <- d |> filter(memoria == "pinned", bytes == GRANDE)
por_boot <- g |> group_by(host, epoca, boot_epoca, direcao) |>
  summarise(n_jobs = n(), primeiro_job = min(utc), ultimo_job = max(utc), campanhas = paste(sort(unique(campanha)), collapse = " "),
            ic_inf = ic(vazao)[1], ic_sup = ic(vazao)[2], vazao = mean(vazao), .groups = "drop")
write_csv(por_boot, file.path(tab, "reinicio-por-boot.csv"))

# Diferença entre épocas consecutivas do mesmo host (depois − antes), por direção.
welch <- function(x, y) { t <- t.test(y, x); c(mean(y) - mean(x), t$conf.int) }
mud <- g |> group_by(host, direcao) |> filter(n_distinct(epoca) > 1) |> group_modify(function(z, k) {
  es <- sort(unique(z$epoca))
  bind_rows(lapply(seq_along(es)[-1], function(i) {
    x <- z$vazao[z$epoca == es[i - 1]]; y <- z$vazao[z$epoca == es[i]]; w <- welch(x, y)
    tibble(boot = min(z$boot_epoca[z$epoca == es[i]]), antes = mean(x), depois = mean(y), dif = w[1], dif_inf = w[2], dif_sup = w[3],
           dif_rel = w[1] / mean(x), jobs_antes = length(x), jobs_depois = length(y))
  }))
}) |> ungroup()
write_csv(mud, file.path(tab, "reinicio-mudancas.csv"))

# Perfil por tamanho nos hosts em que a vazão mudou com o reinício (|diferença| acima de 5%, IC sem o zero): diferença
# de tempo depois − antes em cada tamanho, pinned e pageable, nas duas direções, K = 1 (Welch nas médias de job).
mudou <- mud |> filter(abs(dif_rel) > .05, dif_inf * dif_sup > 0) |> distinct(host, boot_mud = boot)
tams <- d |> inner_join(mudou, by = "host") |> group_by(host) |>
  mutate(fase = ifelse(boot_epoca >= boot_mud, "depois", "antes")) |>
  filter(epoca >= max(epoca[fase == "antes"])) |> ungroup() |>
  group_by(host, memoria, direcao, bytes) |> group_modify(function(z, k) {
    x <- z$media_ms[z$fase == "antes"] * 1e3; y <- z$media_ms[z$fase == "depois"] * 1e3; w <- welch(x, y)
    tibble(antes_us = mean(x), depois_us = mean(y), dif_us = w[1], dif_inf_us = w[2], dif_sup_us = w[3])
  }) |> ungroup()
write_csv(tams, file.path(tab, "reinicio-tamanhos.csv"))

# F13: vazão de cada job (pinned, CPU→GPU, 256 MiB, K = 1) pela data, um painel por host, na ordem do enlace; linhas
# pontilhadas nos boots dos nós dentro do período dos dados. Eixo a partir de zero; mesma cor de cada host do F12.
ordem <- hw$host
h2d <- g |> filter(direcao == "H2D") |> mutate(host = factor(host, ordem))
lim <- range(h2d$utc)
boots <- epocas |> group_by(host, epoca) |> summarise(b = min(boot), .groups = "drop") |>
  filter(b > lim[1], b < lim[2]) |> mutate(host = factor(host, ordem))
rot <- hw |> mutate(r = sprintf("%s · %s\nGen%d ×%d", nome(host), gpu, gen, lanes)) |> pull(r, host)
p <- ggplot(h2d, aes(utc, vazao, colour = host)) +
  geom_vline(data = boots, aes(xintercept = b), linetype = "22", colour = "grey35", linewidth = .4) +
  geom_point(size = .9, alpha = .8) +
  facet_todos_x(~host, ncol = 4, labeller = as_labeller(rot)) +
  scale_colour_manual(values = COR_HOST, guide = "none") +
  scale_y_continuous(limits = c(0, 30), breaks = c(0, 10, 20, 30), expand = expansion(mult = c(0, .02))) +
  scale_x_datetime(date_breaks = "2 weeks", date_labels = "%d/%m", expand = expansion(mult = .06)) +
  labs(x = "data de execução do job, em 2026 (tracejado: reinício do nó)", y = "vazão (GB/s)") +
  tema_cmp223(8) + theme(panel.grid.minor = element_blank(), strip.text = element_text(size = 7, lineheight = .95))
ggsave(file.path(fig, "F13-reinicio.pdf"), p, width = 7, height = 4.4, device = cairo_pdf)
ggsave(file.path(fig, "F13-reinicio.png"), p, width = 7, height = 4.4, dpi = 200)
cat("REINICIO_OK", nrow(mudou), "hosts com mudança;", nrow(mud), "pares de épocas\n")
