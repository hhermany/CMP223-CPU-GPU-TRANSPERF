# D1: diagrama do desenho do experimento e das comparações (item 34; docs/regras/desenho-e-comparacoes.md).
# À esquerda, a hierarquia da coleta: host (fator observado) > jobs (réplicas) > repetições > 160 condições sorteadas.
# À direita, as duas comparações: entre hosts na mesma condição; dentro do host, pela diferença no mesmo job.
# Os números variáveis (J por host) vêm da tabela de precisão do pipeline; nada digitado à mão.
# Uso: Rscript entrega-e3/R/diagrama_doe.R <precisao-por-host.csv> <saida-figuras>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE)
p <- read_csv(a[1], show_col_types = FALSE); out <- a[2]; dir.create(out, showWarnings = FALSE, recursive = TRUE)
nh <- nrow(p); jmin <- min(p$J_aprovados); jmax <- max(p$J_aprovados)

caixa <- function(x, y, w, h, titulo, texto, escura = FALSE) tibble(x, y, w, h, titulo, texto, escura)
cx <- bind_rows(
  caixa(2.6, 8.2, 4.6, 1.3, sprintf("%d hosts (configurações)", nh), "fator observado: não se sorteia; GPU, PCIe, CPU e driver vêm juntos"),
  caixa(2.6, 6.1, 4.6, 1.3, "J jobs por host (réplicas)", sprintf("de %d a %d jobs aprovados, em horários diferentes; o job é a unidade", jmin, jmax)),
  caixa(2.6, 4.0, 4.6, 1.3, "N = 30 repetições por job", "a média das 30 é 1 valor por condição e job"),
  caixa(2.6, 1.7, 4.6, 1.7, "160 condições, ordem sorteada a cada repetição",
        "B (10 tamanhos) × M (pageable, pinned) ×\nD (CPU→GPU, GPU→CPU) × K (1, 4, 16, 64)\nfatores manipulados: efeito causal dentro do host"),
  caixa(8.3, 6.9, 4.4, 2.0, "Entre hosts: na mesma condição",
        sprintf("os %d hosts são ordenados em cada uma das 160 condições (160 rankings, IC95%%, Welch);\nnunca \"host A pageable × host B pinned\"", nh), escura = TRUE),
  caixa(8.3, 3.4, 4.4, 2.0, "Dentro do host: no mesmo job",
        "efeito de M, D e K pela diferença B − A medida no mesmo job (blocking), em µs ou ms; nunca razão", escura = TRUE))
setas <- tibble(x = 2.6, xend = 2.6, y = c(7.55, 5.45, 3.35), yend = c(6.75, 4.65, 2.55))
p1 <- ggplot(cx) +
  geom_rect(aes(xmin = x - w / 2, xmax = x + w / 2, ymin = y - h / 2, ymax = y + h / 2, fill = escura), colour = NA) +
  geom_text(aes(x, y + h / 2 - .28, label = titulo, colour = escura), fontface = "bold", size = 3.4, vjust = 1) +
  geom_text(aes(x, y - .12, label = sapply(texto, function(t) paste(unlist(lapply(strsplit(t, "\n")[[1]], strwrap, width = 56)), collapse = "\n")), colour = escura),
            size = 2.7, lineheight = .95, vjust = .5) +
  geom_segment(data = setas, aes(x = x, xend = xend, y = y, yend = yend), arrow = arrow(length = unit(2, "mm")),
               linewidth = .5, colour = "#C60000") +
  annotate("segment", x = 4.95, xend = 6.05, y = 1.9, yend = 6.4, arrow = arrow(length = unit(2, "mm")), colour = "grey40", linewidth = .4) +
  annotate("segment", x = 4.95, xend = 6.05, y = 1.6, yend = 3.2, arrow = arrow(length = unit(2, "mm")), colour = "grey40", linewidth = .4) +
  scale_fill_manual(values = c(`TRUE` = "#1E1E1E", `FALSE` = "#F2F2F2"), guide = "none") +
  scale_colour_manual(values = c(`TRUE` = "white", `FALSE` = "#1E1E1E"), guide = "none") +
  coord_cartesian(xlim = c(0.2, 10.6), ylim = c(0.7, 9.0), expand = FALSE) +
  labs(caption = legenda("Cada caixa clara é um nível da coleta; as escuras são o que se compara.",
                         "A comparação muda um fator e mantém os outros fixos.", largura = 110)) +
  theme_void(base_size = 10) +
  theme(plot.caption = element_text(hjust = .5, size = 8.5, lineheight = 1.2, margin = margin(t = 6)),
        plot.background = element_rect(fill = "white", colour = NA))
ggsave(file.path(out, "D1-desenho-do-experimento.pdf"), p1, width = 9, height = 4.6, device = cairo_pdf)
ggsave(file.path(out, "D1-desenho-do-experimento.png"), p1, width = 9, height = 4.6, dpi = 200)
# Versão para slide (feedback da E2: "fonte muito pequena"): a mesma estrutura, com textos curtos e letra maior.
# A legenda completa fica na figura do relatório (D1) e nas notas do slide.
cs <- bind_rows(
  caixa(2.6, 8.3, 4.8, 1.4, sprintf("%d hosts", nh), "fator observado: GPU, PCIe,\nCPU e driver vêm juntos"),
  caixa(2.6, 6.3, 4.8, 1.4, "J jobs por host (réplicas)", sprintf("de %d a %d aprovados;\no job é a unidade", jmin, jmax)),
  caixa(2.6, 4.3, 4.8, 1.4, "30 repetições por job", "média das 30 = 1 valor\npor condição e job"),
  caixa(2.6, 2.0, 4.8, 2.2, "160 condições sorteadas", "B (10) × M (2) × D (2) × K (4)\na cada repetição;\nefeito causal dentro do host"),
  caixa(8.4, 6.9, 4.4, 2.2, "Entre hosts", "mesma condição:\n160 rankings, IC95%, Welch", escura = TRUE),
  caixa(8.4, 3.3, 4.4, 2.2, "Dentro do host", "mesmo job: diferença B − A\nem µs ou ms, nunca razão", escura = TRUE))
ss <- tibble(x = 2.6, xend = 2.6, y = c(7.6, 5.6, 3.6), yend = c(7.0, 5.0, 3.1))
p2 <- ggplot(cs) +
  geom_rect(aes(xmin = x - w / 2, xmax = x + w / 2, ymin = y - h / 2, ymax = y + h / 2, fill = escura), colour = NA) +
  geom_text(aes(x, y + h / 2 - .18, label = titulo, colour = escura), fontface = "bold", size = texto_slide * 15 / 14, vjust = 1) +
  geom_text(aes(x, y - .3, label = texto, colour = escura), size = texto_slide, lineheight = .9, vjust = .5) +
  geom_segment(data = ss, aes(x = x, xend = xend, y = y, yend = yend), arrow = arrow(length = unit(2.5, "mm")), linewidth = .7, colour = "#C60000") +
  annotate("segment", x = 5.05, xend = 6.15, y = 2.3, yend = 6.5, arrow = arrow(length = unit(2.5, "mm")), colour = "grey40", linewidth = .5) +
  annotate("segment", x = 5.05, xend = 6.15, y = 1.8, yend = 3.0, arrow = arrow(length = unit(2.5, "mm")), colour = "grey40", linewidth = .5) +
  scale_fill_manual(values = c(`TRUE` = "#1E1E1E", `FALSE` = "#F2F2F2"), guide = "none") +
  scale_colour_manual(values = c(`TRUE` = "white", `FALSE` = "#1E1E1E"), guide = "none") +
  coord_cartesian(xlim = c(0.1, 10.7), ylim = c(0.8, 9.1), expand = FALSE) +
  theme_void() + theme(plot.background = element_rect(fill = "white", colour = NA), plot.margin = margin(2, 2, 2, 2))
salva_slide(p2, file.path(out, "D1s-desenho-slide.png"), 8.3, 5.15)   # tamanho exato no slide 2; texto de 14 pt (R-026)
cat("DIAGRAMA_OK\n")
