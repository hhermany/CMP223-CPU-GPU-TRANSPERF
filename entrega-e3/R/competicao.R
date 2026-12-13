# Comparação "competitiva" dos 11 hosts no mesmo espaço (pedido do autor, 22/11; feedback da apresentação da E2:
# "qual host é melhor, em qual momento, pageable ou pinned").
# Base nas aulas:
#  - Aula 19, checklist: barras/categorias na ordem do melhor para o pior; curvas na mesma escala; IC quando o eixo
#    mostra média; origem em (0,0); comparar no mesmo gráfico; menos de 6 curvas por gráfico.
#  - Aula 19 (Jain): gráfico de linha só para variável contínua; categorias -> pontos/barras; rótulo direto.
#  - Anotação de 16/11: hosts do pior para o melhor hardware; 18/11: geom_jitter para comparar as máquinas e mostrar
#    os experimentos (cada job).
# F8: quem é mais rápido num tamanho: um ponto por host (média das médias de job) com IC95%, cada job como ponto
#     claro (jitter), hosts ordenados do mais rápido (topo) ao mais lento em cada painel. Painéis: memória × direção.
#     Buffer grande (256 MiB): vazão a partir de zero, com o teto do enlace. Buffer pequeno (4 KiB): tempo a partir de
#     zero (a vazão de todos fica perto de zero). São pontos, não curvas: os 11 hosts cabem sem cruzar.
# F9: em qual momento: posição (1 a 11) de cada host em cada tamanho; em azul o 1º grupo (sem diferença detectada
#     para o líder, Welch, Holm nos 55 pares). Fora do corpo do relatório (decisão do autor, 22/11).
# Uso: Rscript entrega-e3/R/competicao.R <ranking-host-condicao.csv> <medias-por-job.csv> <hardware.csv> <saida>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE)
r <- read_csv(a[1], show_col_types = FALSE); pj <- read_csv(a[2], show_col_types = FALSE)
hw <- read_csv(a[3], show_col_types = FALSE); out <- a[4]; dir.create(out, showWarnings = FALSE, recursive = TRUE)
ordem <- hw$host
rot <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), paste(b / 2^10, "KiB"))
gbs <- function(b, us) b / (us * 1e3)
nome <- hw |> transmute(host, rotulo = sprintf("%s · %s · Gen%d ×%d", host, gpu, gen, lanes), teto = link_reference_GBps)
cond <- function(m, d) paste(m, ifelse(d == "H2D", "CPU→GPU", "GPU→CPU"))

# 1º grupo (R-001, R-003): o líder e os hosts sem diferença detectada PARA O LÍDER (Welch com correção de Holm na
# família dos 55 pares da condição), calculado em sumarios.R (coluna primeiro_grupo). Não se formam grupos encadeando vizinhos.
g <- r |> filter(k == 1) |> mutate(grupo = ifelse(primeiro_grupo, 1L, 2L)) |>
  left_join(nome, by = "host") |>
  mutate(vazao = gbs(bytes, media), v_inf = gbs(bytes, ic_sup), v_sup = gbs(bytes, ic_inf),
         painel = cond(memoria, direcao), tamanho = factor(rot(bytes), levels = rot(sort(unique(bytes)))))
write_csv(g |> select(memoria, direcao, bytes, host, rank, grupo, vazao, v_inf, v_sup, J), file.path(out, "competicao-grupos.csv"))

# Tamanho grande: a grandeza que importa é a vazão (GB/s), com o teto do enlace. Tamanho pequeno: a vazão fica perto de
# zero em todos (o tempo é dominado pelo custo fixo de cada chamada, não pelo enlace), então o eixo passa a ser o tempo medido (µs), menor = melhor.
f8 <- function(B, vazao_no_eixo) {
  d <- g |> filter(bytes == B) |>
    mutate(x = if (vazao_no_eixo) vazao else media, x_inf = if (vazao_no_eixo) v_inf else ic_inf,
           x_sup = if (vazao_no_eixo) v_sup else ic_sup) |> group_by(painel) |>
    mutate(y = factor(paste(rotulo, painel, sep = "@"), levels = paste(rotulo, painel, sep = "@")[order(rank)])) |> ungroup() |>
    mutate(lider = ifelse(grupo == 1, "1º grupo (sem diferença detectada para o líder; Welch, Holm nos 55 pares)", "demais"))
  j <- pj |> filter(k == 1, bytes == B, !reprovado) |> mutate(painel = cond(memoria, direcao),
                                                              x = if (vazao_no_eixo) gbs(bytes, media_job) else media_job) |>
    inner_join(d |> select(host, painel, y), by = c("host", "painel"))
  p <- ggplot(d, aes(x, y)) +
    geom_jitter(data = j, height = .18, width = 0, size = .5, colour = "grey70")
  if (vazao_no_eixo) p <- p + geom_point(aes(teto, y), shape = "|", size = 3, colour = "grey40")
  p + geom_errorbar(aes(xmin = x_inf, xmax = x_sup), width = .4, linewidth = .4, orientation = "y") +
    geom_point(aes(colour = lider), size = 1.8) +
    facet_wrap(~painel, scales = "free_y", ncol = 2) +
    scale_y_discrete(limits = rev, labels = function(x) sub("@.*", "", x)) +
    scale_x_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .03))) +
    scale_colour_manual(values = c("1º grupo (sem diferença detectada para o líder; Welch, Holm nos 55 pares)" = COR_AZUL, "demais" = "#1E1E1E")) +
    labs(x = if (vazao_no_eixo) "vazão efetiva B / tempo (GB/s)" else "tempo médio da transferência (µs)", y = NULL, colour = NULL,
         title = sprintf("Quem transfere mais rápido com B = %s (K = 1)", rot(B)),
         caption = legenda(if (vazao_no_eixo) "Ponto = B dividido pela média das médias de job (jobs aprovados); traço = IC95%; pontos cinza = cada job. Barra vertical cinza = banda de referência do enlace PCIe negociado."
                           else "Ponto = média das médias de job (jobs aprovados); traço = IC95%; pontos cinza = cada job. Em buffers pequenos o tempo é dominado pelo custo fixo de cada chamada, por isso o eixo é o tempo (menor = melhor).",
                           "Hosts do mais rápido (topo) ao mais lento em cada painel; azul = líder e hosts sem diferença detectada para ele (Welch, Holm nos 55 pares da condição).",
                           largura = 120)) +
    tema_cmp223(9) + theme(panel.grid.major.y = element_blank())
}
for (B in c(max(g$bytes), 4096)) {
  grande <- B == max(g$bytes); sfx <- if (grande) "grande" else "pequeno"
  ggsave(file.path(out, sprintf("F8-competicao-%s.pdf", sfx)), f8(B, grande), width = 11, height = 6.5, device = cairo_pdf)
  ggsave(file.path(out, sprintf("F8-competicao-%s.png", sfx)), f8(B, grande), width = 11, height = 6.5, dpi = 170)
}

d9 <- g |> mutate(host = factor(host, levels = ordem),
                  grp = factor(ifelse(grupo == 1, "1º grupo", "demais"), levels = c("1º grupo", "demais")))
p9 <- ggplot(d9, aes(tamanho, host, fill = grp)) +
  geom_tile(colour = "white", linewidth = .6) +
  geom_text(aes(label = rank, colour = grupo == 1), size = 2.6, show.legend = FALSE) +
  facet_wrap(~painel, ncol = 2) +
  scale_fill_manual(values = c("1º grupo" = COR_AZUL, "demais" = "grey92"), drop = FALSE) +
  scale_colour_manual(values = c(`TRUE` = "white", `FALSE` = "#1E1E1E")) +
  labs(x = "tamanho do buffer B", y = "host (do pior enlace, embaixo, ao melhor, em cima)", fill = NULL,
       title = "Posição de cada host em cada tamanho (K = 1)",
       caption = legenda("Número = posição no ranking pela média das médias de job (jobs aprovados; 1 = mais rápido).",
                         "Vermelho = 1º grupo: o líder e os hosts sem diferença detectada para ele (Welch nas médias de job, Holm nos 55 pares da condição).",
                         largura = 120)) +
  tema_cmp223(9) + theme(axis.text.x = element_text(angle = 45, hjust = 1), panel.grid = element_blank())
ggsave(file.path(out, "F9-posicao-por-tamanho.pdf"), p9, width = 11, height = 7, device = cairo_pdf)
ggsave(file.path(out, "F9-posicao-por-tamanho.png"), p9, width = 11, height = 7, dpi = 170)

# F10: o tempo, em leitura direta (pedido do autor, 22/11: "o tempo é a unidade decisiva"). Para cada tamanho, uma
# barra por host com o tempo médio a partir de zero, do mais rápido (topo) ao mais lento, o valor escrito na barra e
# quanto tempo a mais cada host leva que o 1º (diferença em µs ou ms, nunca razão). Aula 19: barras para comparar
# categorias, ordem do melhor para o pior, IC95% na média, rótulo direto; anotação de 18/11: cada job como ponto.
# 11 barras passam em 1 o limite de 10 da Aula 19 (Jain): são os 11 hosts do estudo, nenhum pode sair.
fmt_t <- function(us) ifelse(us >= 1000, sprintf("%s ms", formatC(us / 1000, format = "f", digits = 2, decimal.mark = ",")),
                             sprintf("%s µs", formatC(us, format = "f", digits = 1, decimal.mark = ",")))
eixo_t <- function(x) sapply(x, function(v) if (is.na(v)) NA else if (v == 0) "0" else if (v >= 1000)
  paste(formatC(v / 1000, format = "fg", decimal.mark = ","), "ms") else paste(formatC(v, format = "fg", decimal.mark = ","), "µs"))
f10 <- function(m, dd, tamanhos, titulo, tt = 2.5) {
  d <- g |> filter(memoria == m, direcao == dd, bytes %in% tamanhos) |> group_by(bytes) |>
    mutate(dif = media - min(media), y = factor(paste(host, bytes), levels = paste(host, bytes)[order(-rank)]),
           txt = ifelse(rank == 1, paste0(fmt_t(media), " (1º)"), paste0(fmt_t(media), " (+", fmt_t(dif), ")")),
           lider = ifelse(grupo == 1, "1º grupo (sem diferença detectada para o líder; Welch, Holm nos 55 pares)", "demais"),
           painel = factor(paste("B =", rot(bytes)), levels = paste("B =", rot(sort(unique(bytes)))))) |> ungroup()
  j <- pj |> filter(k == 1, memoria == m, direcao == dd, bytes %in% tamanhos, !reprovado) |>
    inner_join(d |> select(host, bytes, y, painel), by = c("host", "bytes"))
  d <- d |> left_join(j |> group_by(host, bytes) |> summarise(jmax = max(media_job), .groups = "drop"), by = c("host", "bytes")) |>
    mutate(xlab = pmax(ic_sup, coalesce(jmax, ic_sup)))   # texto depois do job mais lento, fora dos pontos
  ggplot(d, aes(media, y)) +
    geom_col(aes(fill = lider), width = .7) +
    geom_jitter(data = j, aes(media_job, y), height = .15, width = 0, size = .4, colour = "grey30", alpha = .6) +
    geom_errorbar(aes(xmin = ic_inf, xmax = ic_sup), width = .35, linewidth = .35, orientation = "y") +
    geom_text(aes(x = xlab, label = txt), hjust = -0.05, size = tt) +
    facet_wrap(~painel, scales = "free", ncol = length(tamanhos)) +
    scale_y_discrete(labels = function(x) sub(" [0-9]+$", "", x)) +
    scale_x_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .55)), labels = eixo_t) +
    scale_fill_manual(values = c("1º grupo (sem diferença detectada para o líder; Welch, Holm nos 55 pares)" = COR_AZUL, "demais" = "grey70")) +
    labs(x = "tempo médio da transferência (cada painel com a sua escala, sempre a partir de zero)", y = NULL, fill = NULL,
         title = titulo,
         caption = legenda("Barra = média das médias de job (jobs aprovados); traço = IC95%; pontos = cada job. Texto = tempo médio e, entre parênteses,",
                           "quanto tempo a mais que o 1º colocado. Hosts do mais rápido (topo) ao mais lento em cada tamanho.",
                           "São 11 barras, uma acima do limite de 10 da Aula 19: são os 11 hosts do estudo.", largura = 120)) +
    tema_cmp223(9) + theme(panel.grid.major.y = element_blank())
}
tres <- c(4096, 2^20, max(g$bytes))
# F10 do relatório (03/12, pedido do autor: "qual host é melhor em cada tipo de memória e em cada tamanho"): as duas
# memórias, uma em cada linha, nos três tamanhos. Cada tamanho tem a mesma escala nas duas memórias (geom_blank com o
# maior IC da coluna), para a comparação pinned × pageable ser visual; cada coluna começa em zero.
f10m <- function(dd, tamanhos, titulo, tt = 2.4) {
  d <- g |> filter(direcao == dd, bytes %in% tamanhos) |> group_by(memoria, bytes) |>
    mutate(dif = media - min(media), y = factor(paste(host, memoria, bytes), levels = paste(host, memoria, bytes)[order(-rank)]),
           txt = ifelse(rank == 1, paste0(fmt_t(media), " (1º)"), paste0(fmt_t(media), " (+", fmt_t(dif), ")")),
           lider = ifelse(grupo == 1, "1º grupo (sem diferença detectada para o líder; Welch, Holm nos 55 pares)", "demais")) |>
    ungroup() |>
    mutate(painel = factor(paste0(memoria, ", B = ", rot(bytes)),
                           levels = paste0(rep(c("pinned", "pageable"), each = length(tamanhos)), ", B = ", rot(sort(tamanhos)))))
  j <- pj |> filter(k == 1, direcao == dd, bytes %in% tamanhos, !reprovado) |>
    inner_join(d |> select(host, memoria, bytes, y, painel), by = c("host", "memoria", "bytes"))
  # O texto começa depois do IC e do job mais lento do host, para não ficar sobre os pontos (Sirius e Lunaris em 4 KiB).
  d <- d |> left_join(j |> group_by(host, memoria, bytes) |> summarise(jmax = max(media_job), .groups = "drop"),
                      by = c("host", "memoria", "bytes")) |> mutate(xlab = pmax(ic_sup, coalesce(jmax, ic_sup)))
  esc <- d |> group_by(bytes) |> mutate(xmax = max(xlab)) |> ungroup() |> select(painel, y, xmax)
  ggplot(d, aes(media, y)) +
    geom_blank(data = esc, aes(xmax, y)) +
    geom_col(aes(fill = lider), width = .7) +
    geom_jitter(data = j, aes(media_job, y), height = .15, width = 0, size = .35, colour = "grey30", alpha = .6) +
    geom_errorbar(aes(xmin = ic_inf, xmax = ic_sup), width = .35, linewidth = .35, orientation = "y") +
    geom_text(aes(x = xlab, label = txt), hjust = -0.05, size = tt) +
    facet_wrap(~painel, scales = "free", ncol = length(tamanhos)) +
    scale_y_discrete(labels = function(x) sub(" [a-z]+ [0-9]+$", "", x)) +
    scale_x_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .55)), labels = eixo_t) +
    scale_fill_manual(values = c("1º grupo (sem diferença detectada para o líder; Welch, Holm nos 55 pares)" = COR_AZUL, "demais" = "grey70")) +
    labs(x = "tempo médio da transferência (o mesmo tamanho tem a mesma escala nas duas memórias; sempre a partir de zero)", y = NULL, fill = NULL,
         title = titulo,
         caption = legenda("Barra = média das médias de job (jobs aprovados); traço = IC95%; pontos = cada job. Texto = tempo médio e, entre parênteses,",
                           "quanto tempo a mais que o 1º colocado da mesma memória. Hosts do mais rápido (topo) ao mais lento em cada painel.",
                           "São 11 barras, uma acima do limite de 10 da Aula 19: são os 11 hosts do estudo.", largura = 120)) +
    tema_cmp223(9) + theme(panel.grid.major.y = element_blank())
}
# Salva no tamanho em que entra no relatório (largura do texto, 5,4 × 3,6 pol), com a letra definida em pontos: na
# versão anterior (12 × 8,2 pol reduzida à largura do texto) o texto saía com cerca de 3 pt (achado R-026). Título e
# legenda longa ficam na legenda LaTeX.
p10 <- f10m("H2D", tres, NULL, tt = 6.3 / .pt) + labs(caption = NULL, x = "tempo médio (o mesmo tamanho tem a mesma escala nas duas memórias; a partir de zero)") +
  scale_fill_manual(values = c("1º grupo (sem diferença detectada para o líder; Welch, Holm nos 55 pares)" = COR_AZUL, "demais" = "grey70"),
                    labels = c("1º grupo (sem diferença detectada para o líder; Welch, Holm nos 55 pares)" = "1º grupo: sem diferença detectada para o líder", "demais" = "demais")) +
  scale_x_continuous(limits = c(0, NA), expand = expansion(mult = c(0, 2.45)), n.breaks = 3, labels = eixo_t) +
  theme(text = element_text(size = 7), axis.text = element_text(size = 6.5), axis.title = element_text(size = 7), strip.text = element_text(size = 7),
        legend.text = element_text(size = 7), legend.key.size = unit(3, "mm"), legend.margin = margin(0, 0, 0, 0), legend.box.spacing = unit(1, "mm"),
        panel.spacing = unit(2, "mm"), plot.margin = margin(1, 3, 1, 1), panel.grid.minor = element_blank())
ggsave(file.path(out, "F10-tempo-3-tamanhos.pdf"), p10, width = 5.4, height = 3.6, device = cairo_pdf)
ggsave(file.path(out, "F10-tempo-3-tamanhos.png"), p10, width = 5.4, height = 3.6, dpi = 300)
# Tabela do 1º grupo em cada tamanho, memória e direção (K = 1): a resposta "qual host é melhor" nos 10 tamanhos.
# Líder em negrito; depois, os hosts sem diferença detectada para ele (Welch, Holm nos 55 pares), na ordem do ranking.
nm <- c(beagle = "Beagle", draco3 = "Draco3", blaise = "Blaise", cidia = "Cidia", hype5 = "Hype5", saude = "Saude",
        grace2 = "Grace2", lunaris = "Lunaris", poti2 = "Poti2", sirius = "Sirius", tupi4 = "Tupi4")
combos <- c("pinned H2D", "pageable H2D", "pinned D2H", "pageable D2H")
tl <- g |> filter(grupo == 1) |> arrange(bytes, rank) |> group_by(memoria, direcao, bytes) |>
  summarise(hosts = paste(nm[host], collapse = ", "), lider = nm[host[1]], tempo_lider_us = media[1], n_grupo = n(), .groups = "drop") |>
  mutate(combo = paste(memoria, direcao))
write_csv(tl |> select(memoria, direcao, bytes, lider, hosts, n_grupo, tempo_lider_us), file.path(dirname(a[1]), "tabela-lideres.csv"))
# "Poti2 ou Tupi4" (autor, 13/12: os parênteses não diziam se o 2º estava atrás ou junto): o líder, em negrito, teve o
# menor tempo médio; os outros nomes não se distinguem dele (Welch + Holm), então os dados não dizem qual é o mais rápido.
# Autor, 13/12: "Poti2 ou Tupi4" era vago. A célula traz só o host de menor tempo médio; o asterisco (autor, 13/12) diz que o 2º colocado
# não difere dele (Welch + Holm). O tamanho dessas diferenças e a causa estão no texto (macros nEmpate*, numeros.R).
cel <- function(h) { p <- strsplit(h, ", ")[[1]]; paste0("\\textbf{", p[1], "}", if (length(p) > 1) "$^{*}$" else "") }
linhas <- sapply(sort(unique(tl$bytes)), function(b) {
  cs <- sapply(combos, function(cb) { x <- tl |> filter(bytes == b, combo == cb); cel(x$hosts) })
  paste0(ifelse(b >= 2^20, paste0(b / 2^20, "~MiB"), paste0(b / 2^10, "~KiB")), " & ", paste(cs, collapse = " & "), " \\\\")
})
writeLines(c("% Gerada por entrega-e3/R/competicao.R (não editar). 1º grupo por tamanho, memória e direção, K = 1, jobs aprovados.",
             "\\begin{tabular}{@{}lllll@{}}", "\\toprule",
             "& \\multicolumn{2}{c}{CPU$\\rightarrow$GPU} & \\multicolumn{2}{c}{GPU$\\rightarrow$CPU} \\\\",
             "\\cmidrule(lr){2-3}\\cmidrule(l){4-5}",
             "$B$ & pinned & pageable & pinned & pageable \\\\",
             "\\midrule", linhas, "\\bottomrule", "\\end{tabular}"), file.path(dirname(a[1]), "tabela-lideres.tex"))
# Atlas para o material complementar: os 10 tamanhos de cada memória × direção, uma página retrato por combinação,
# com letra legível na largura do texto (a versão paisagem A10 continua para tela).
pdf_a10p <- file.path(out, "A10p-tempo-todos-tamanhos.pdf")
cairo_pdf(pdf_a10p, width = 5.4, height = 8.2, onefile = TRUE)
for (m in c("pinned", "pageable")) for (dd in c("H2D", "D2H"))
  print(f10(m, dd, sort(unique(g$bytes)), sprintf("Tempo por host: %s, %s, K = 1", m, ifelse(dd == "H2D", "CPU→GPU", "GPU→CPU")), tt = 1.75) +
        facet_wrap(~painel, scales = "free", ncol = 2) +
        labs(caption = legenda("Barra = média das médias de job (jobs aprovados); traço = IC95%; pontos = cada job; azul = líder e hosts sem diferença",
                               "detectada para ele (Welch, Holm nos 55 pares). Texto = tempo médio e quanto a mais que o 1º. Cada painel na sua escala, a partir de zero.", largura = 95)) +
        tema_cmp223(6.5) + theme(panel.grid.major.y = element_blank(), legend.position = "none", plot.margin = margin(2, 4, 2, 2)))
invisible(dev.off())
# Versão para slide (feedback da E2: "fonte muito pequena"): o mesmo gráfico, texto maior, sem título e sem legenda
# longa (vão no título do slide e nas notas). Tempo a partir de zero e IC iguais aos da F10.
p10s <- f10("pinned", "H2D", tres, NULL, tt = texto_slide) + labs(caption = NULL, x = "tempo médio (cada painel na sua escala, a partir de zero)") +
  scale_fill_manual(values = c("1º grupo (sem diferença detectada para o líder; Welch, Holm nos 55 pares)" = "#C60000", "demais" = "grey70"),
                    labels = c("1º grupo (sem diferença detectada para o líder; Welch, Holm nos 55 pares)" = "1º grupo: sem diferença detectada para o líder", "demais" = "demais")) +
  scale_x_continuous(limits = c(0, NA), expand = expansion(mult = c(0, 3.3)), n.breaks = 3,
                     labels = function(x) sapply(x, function(v) if (is.na(v)) NA else if (v == 0) "0" else if (v >= 1000) paste(formatC(v / 1000, format = "fg", decimal.mark = ","), "ms") else paste(formatC(v, format = "fg", decimal.mark = ","), "µs"))) +
  tema_slide() + theme(panel.grid.major.y = element_blank())
suppressMessages(salva_slide(p10s, file.path(out, "F10s-tempo-3-tamanhos-slide.png"), 11.85, 4.6))   # tamanho exato no slide 4 (largura = colocação em gerar_slides_e3.py)
# Atlas: os 10 tamanhos, para cada memória × direção (uma página cada).
cairo_pdf(file.path(out, "A10-tempo-todos-tamanhos.pdf"), width = 14, height = 9, onefile = TRUE)
for (m in c("pinned", "pageable")) for (dd in c("H2D", "D2H"))
  print(f10(m, dd, sort(unique(g$bytes)), sprintf("Tempo por host: %s, %s, K = 1", m, ifelse(dd == "H2D", "CPU→GPU", "GPU→CPU"))) +
        facet_wrap(~painel, scales = "free", ncol = 5))
invisible(dev.off())
cat("COMPETICAO_OK\n")
