# Item 4: "vale a pena usar average configuration?" (anotação da aula de 16/11, Aula 20).
# A aula usa a mediana para caracterizar uma configuração típica. A pergunta aqui é se um "host médio"
# (média ou mediana das 11 médias de host) representa algum host real. Se nenhum host fica perto dele,
# o número descreve uma máquina que não existe e não responde à pergunta do trabalho.
# A mediana de 11 hosts é sempre um host real (o 6º colocado); conta-se quantos hosts diferentes ocupam esse lugar.
# Critério fixado antes de olhar o resultado: um host "fica perto" se a média dele está a até ±10% da configuração média.
# Uso: Rscript entrega-e3/R/configuracao_media.R <ranking-host-condicao.csv> <dir-tabelas>
suppressMessages({library(readr); library(dplyr)})
a <- commandArgs(trailingOnly = TRUE); rk <- read_csv(a[1], show_col_types = FALSE); tab <- a[2]
cfg <- rk |> group_by(memoria, bytes, direcao, k) |>
  summarise(hosts = n(), media_dos_hosts = mean(media), mediana_dos_hosts = median(media),
            min_host = host[which.min(media)], min = min(media), max_host = host[which.max(media)], max = max(media),
            host_mais_proximo = host[which.min(abs(media - mean(media)))],
            dist_rel_mais_proximo = min(abs(media - mean(media))) / mean(media),
            hosts_ate_10pct = sum(abs(media - mean(media)) <= 0.10 * mean(media)),
            host_mediano = host[order(media)][ceiling(n() / 2)],
            .groups = "drop")
write_csv(cfg, file.path(tab, "configuracao-media.csv"))
res <- tibble(
  condicoes = nrow(cfg),
  sem_host_a_10pct_da_media = sum(cfg$hosts_ate_10pct == 0),
  mediana_hosts_a_10pct_da_media = median(cfg$hosts_ate_10pct),
  hosts_diferentes_como_mediano = n_distinct(cfg$host_mediano),
  amplitude_mediana_max_menos_min_rel = median((cfg$max - cfg$min) / cfg$media_dos_hosts))
write_csv(res, file.path(tab, "configuracao-media-resumo.csv"))
v <- function(x, dig) formatC(x, format = "f", digits = dig, decimal.mark = ",")
rot <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), paste(b / 2^10, "KiB"))
c0 <- cfg |> filter(memoria == "pinned", direcao == "H2D", k == 1) |> arrange(bytes)
writeLines(c("% Gerado por entrega-e3/R/configuracao_media.R. Pinned, CPU->GPU, 1 chamada; tempo médio em microssegundos.",
  "\\begin{tabular}{l rrrr l r}", "\\toprule",
  "Tamanho & Host médio & Mais rápido & Mais lento & Hosts a $\\pm$10\\% & Host mais próximo & Distância \\\\ \\midrule",
  sprintf("%s & %s & %s (%s) & %s (%s) & %d de %d & %s & %s\\%% \\\\", rot(c0$bytes), v(c0$media_dos_hosts, 1),
          v(c0$min, 1), c0$min_host, v(c0$max, 1), c0$max_host, c0$hosts_ate_10pct, c0$hosts, c0$host_mais_proximo,
          v(100 * c0$dist_rel_mais_proximo, 0)),
  "\\bottomrule", "\\end{tabular}"), file.path(tab, "configuracao-media.tex"))
print(res); print(c0, width = 200)
