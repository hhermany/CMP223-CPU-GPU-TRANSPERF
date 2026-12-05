# Sensibilidade da média à exclusão dos jobs reprovados (achado R-021 da revisão de 04/12/2026).
#
# A frase "a exclusão custa precisão, mas não desloca a estimativa" era forte demais: em algumas condições, a média só
# com os jobs aprovados difere da média com todos os jobs. Aqui se mede, para cada host × condição, a diferença
# relativa Δ = (média dos aprovados − média de todos) / média de todos, e se ela cabe na meia-largura do IC95% dos
# aprovados. A leitura é condicional: a estimativa principal é a dos aprovados, pela regra fixada antes da coleta; a
# base com todos os jobs é a sensibilidade.
# Uso: Rscript entrega-e3/R/sensibilidade_aprovados.R <medias-por-job.csv> <hardware-ordem.csv> <tabelas> <figuras>
invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))
suppressMessages({library(readr); library(dplyr); library(tidyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE); ordem <- read_csv(a[2], show_col_types = FALSE)$host; tab <- a[3]; fig <- a[4]
virg <- function(x, d = 1) formatC(x, format = "f", digits = d, decimal.mark = ",", big.mark = ".")
nome <- function(h) tools::toTitleCase(h)
tamanho <- function(b) ifelse(b >= 2^20, paste0(b / 2^20, "~MiB"), paste0(b / 2^10, "~KiB"))

mj <- read_csv(a[1], show_col_types = FALSE)
resumo <- function(x) x |> summarise(n = n(), media = mean(media_job), semi = qt(.975, n() - 1) * sd(media_job) / sqrt(n()), .groups = "drop")
ap <- mj |> filter(!reprovado) |> group_by(host, memoria, direcao, bytes, k) |> resumo()
to <- mj |> group_by(host, memoria, direcao, bytes, k) |> resumo()
s <- inner_join(ap, to, by = c("host", "memoria", "direcao", "bytes", "k"), suffix = c("_aprov", "_todos")) |>
  mutate(delta_pct = 100 * (media_aprov - media_todos) / media_todos, meia_ic_aprov_pct = 100 * semi_aprov / media_aprov,
         fora_do_ic = abs(media_aprov - media_todos) > semi_aprov, reprovados = n_todos - n_aprov)
write_csv(s, file.path(tab, "sensibilidade-aprovados-todos.csv"))
ph <- s |> group_by(host) |>
  summarise(reprovados = first(reprovados), mediana_abs_delta_pct = median(abs(delta_pct)),
            delta_extremo_pct = delta_pct[which.max(abs(delta_pct))],
            condicao_extrema = { i <- which.max(abs(delta_pct)); paste(memoria[i], direcao[i], bytes[i], "K", k[i]) },
            condicoes_acima_1pct = sum(abs(delta_pct) > 1), condicoes_fora_do_ic = sum(fora_do_ic), .groups = "drop") |>
  mutate(host = factor(host, ordem)) |> arrange(host)
write_csv(ph, file.path(tab, "sensibilidade-aprovados-todos-por-host.csv"))

# Tabela LaTeX para o material complementar
linhas <- with(ph |> filter(reprovados > 0), sprintf("%s & %d & %s & %s & %d & %d \\\\", nome(as.character(host)), reprovados,
  virg(mediana_abs_delta_pct, 2), virg(delta_extremo_pct, 2), condicoes_acima_1pct, condicoes_fora_do_ic))
writeLines(c("% Gerado por entrega-e3/R/sensibilidade_aprovados.R (campanha final; Δ = (aprovados − todos)/todos).",
  "\\begin{tabular}{@{}lrrrrr@{}}", "\\toprule",
  "Host & Reprovados & Mediana de $|\\Delta|$ (\\%) & $\\Delta$ extremo (\\%) & Condições com $|\\Delta| > 1\\%$ & Fora do IC \\\\ \\midrule",
  linhas, "\\bottomrule", "\\end{tabular}"), file.path(tab, "sensibilidade-aprovados-todos.tex"))

# Figura: Δ de cada uma das 160 condições, por host; mostra os negativos e a linha do zero
fd <- s |> filter(reprovados > 0) |> mutate(host = factor(host, ordem), memoria = factor(memoria, c("pinned", "pageable")))
p <- ggplot(fd, aes(host, delta_pct, shape = memoria, colour = memoria)) + geom_hline(yintercept = 0, colour = "grey30") +
  geom_hline(yintercept = c(-1, 1), colour = "grey60", linetype = 2) +
  geom_jitter(width = .2, height = 0, size = 1.2, alpha = .7) +
  scale_colour_manual(values = c(pinned = "#C60000", pageable = "#1E1E1E")) + scale_shape_manual(values = c(pinned = 16, pageable = 17)) +
  labs(x = NULL, y = "Δ = (aprovados − todos) / todos (%)", colour = NULL, shape = NULL,
       caption = legenda("Campanha final; um ponto por condição (160 por host), só os hosts com algum job reprovado. Valores negativos: a média só com os aprovados é menor que a média com todos os jobs. Tracejado em ±1%.")) +
  tema_cmp223(11) + theme(legend.position = "bottom")
ggsave(file.path(fig, "S1-sensibilidade-aprovados-todos.pdf"), p, width = 9, height = 5)
ggsave(file.path(fig, "S1-sensibilidade-aprovados-todos.png"), p, width = 9, height = 5, dpi = 150)

ext <- s[which.max(abs(s$delta_pct)), ]
v <- tibble::tribble(~macro, ~valor,
  "nSensDeltaMaxAbs", virg(abs(ext$delta_pct), 2), "nSensDeltaMaxSinal", virg(ext$delta_pct, 2),
  "nSensDeltaMaxHost", nome(ext$host), "nSensDeltaMaxCond", paste0(ext$memoria, ", ", ifelse(ext$direcao == "H2D", "CPU$\\rightarrow$GPU", "GPU$\\rightarrow$CPU"), ", ", tamanho(ext$bytes), ", K = ", ext$k),
  "nSensCondAcimaUm", as.character(sum(abs(s$delta_pct) > 1)), "nSensCondForaIC", as.character(sum(s$fora_do_ic)),
  "nSensCondTotal", formatC(nrow(s), format = "d", big.mark = "."),
  "nSensMedianaAbs", virg(median(abs(s$delta_pct[s$reprovados > 0])), 2),
  "nSensPorHost", paste0(nome(as.character(ph$host[ph$reprovados > 0])), " ", virg(ph$delta_extremo_pct[ph$reprovados > 0], 2), "%", collapse = "; "))
write_csv(v |> mutate(origem = "sensibilidade-aprovados-todos.csv (entrega-e3/R/sensibilidade_aprovados.R)"), file.path(tab, "sensibilidade-valores.csv"))
print(ph, width = 200); cat("SENSIBILIDADE_OK\n")
