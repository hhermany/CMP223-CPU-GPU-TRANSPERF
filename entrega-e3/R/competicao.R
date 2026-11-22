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
# F9: em qual momento: posição (1 a 11) de cada host em cada tamanho; hosts cuja diferença para o vizinho não foi
#     detectada (IC95% da diferença de Welch contém zero) ficam no mesmo grupo e com a mesma cor.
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

# Grupos de desempenho: em cada condição, segue a ordem do ranking; começa grupo novo quando a diferença para o
# host anterior foi detectada (IC95% de Welch acima de zero).
g <- r |> filter(k == 1) |> group_by(memoria, bytes, direcao) |> arrange(rank, .by_group = TRUE) |>
  mutate(grupo = cumsum(c(TRUE, head(distinguivel_do_proximo, -1) %in% TRUE))) |> ungroup() |>
  left_join(nome, by = "host") |>
  mutate(vazao = gbs(bytes, media), v_inf = gbs(bytes, ic_sup), v_sup = gbs(bytes, ic_inf),
         painel = cond(memoria, direcao), tamanho = factor(rot(bytes), levels = rot(sort(unique(bytes)))))
write_csv(g |> select(memoria, direcao, bytes, host, rank, grupo, vazao, v_inf, v_sup, J), file.path(out, "competicao-grupos.csv"))

# Tamanho grande: a grandeza que importa é a vazão (GB/s), com o teto do enlace. Tamanho pequeno: a vazão fica perto de
# zero em todos (o tempo é dominado pela latência), então o eixo passa a ser o tempo medido (µs), menor = melhor.
f8 <- function(B, vazao_no_eixo) {
  d <- g |> filter(bytes == B) |>
    mutate(x = if (vazao_no_eixo) vazao else media, x_inf = if (vazao_no_eixo) v_inf else ic_inf,
           x_sup = if (vazao_no_eixo) v_sup else ic_sup) |> group_by(painel) |>
    mutate(y = factor(paste(rotulo, painel, sep = "@"), levels = paste(rotulo, painel, sep = "@")[order(rank)])) |> ungroup() |>
    mutate(lider = ifelse(grupo == 1, "1º grupo (diferença entre eles não detectada)", "demais"))
  j <- pj |> filter(k == 1, bytes == B, !reprovado) |> mutate(painel = cond(memoria, direcao),
                                                              x = if (vazao_no_eixo) gbs(bytes, media_job) else media_job) |>
    inner_join(d |> select(host, painel, y), by = c("host", "painel"))
  p <- ggplot(d, aes(x, y)) +
    geom_jitter(data = j, height = .18, width = 0, size = .5, colour = "grey70")
  if (vazao_no_eixo) p <- p + geom_point(aes(teto, y), shape = "|", size = 3, colour = "grey40")
  p + geom_errorbarh(aes(xmin = x_inf, xmax = x_sup), height = .4, linewidth = .4) +
    geom_point(aes(colour = lider), size = 1.8) +
    facet_wrap(~painel, scales = "free_y", ncol = 2) +
    scale_y_discrete(limits = rev, labels = function(x) sub("@.*", "", x)) +
    scale_x_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .03))) +
    scale_colour_manual(values = c("1º grupo (diferença entre eles não detectada)" = "#C60000", "demais" = "#1E1E1E")) +
    labs(x = if (vazao_no_eixo) "vazão efetiva B / tempo (GB/s)" else "tempo médio da transferência (µs)", y = NULL, colour = NULL,
         title = sprintf("Quem transfere mais rápido com B = %s (K = 1)", rot(B)),
         caption = legenda(if (vazao_no_eixo) "Ponto = B dividido pela média das médias de job (jobs aprovados); traço = IC95%; pontos cinza = cada job. Barra vertical cinza = banda de referência do enlace PCIe negociado."
                           else "Ponto = média das médias de job (jobs aprovados); traço = IC95%; pontos cinza = cada job. Em buffers pequenos o tempo é dominado pela latência, por isso o eixo é o tempo (menor = melhor).",
                           "Hosts do mais rápido (topo) ao mais lento em cada painel; vermelho = hosts sem diferença detectada para o primeiro.",
                           largura = 120)) +
    tema_cmp223(9) + theme(panel.grid.major.y = element_blank())
}
for (B in c(max(g$bytes), 4096)) {
  grande <- B == max(g$bytes); sfx <- if (grande) "grande" else "pequeno"
  ggsave(file.path(out, sprintf("F8-competicao-%s.pdf", sfx)), f8(B, grande), width = 11, height = 6.5, device = cairo_pdf)
  ggsave(file.path(out, sprintf("F8-competicao-%s.png", sfx)), f8(B, grande), width = 11, height = 6.5, dpi = 170)
}

d9 <- g |> mutate(host = factor(host, levels = ordem), grp = factor(pmin(grupo, 6), levels = 1:6,
                  labels = c("1º", "2º", "3º", "4º", "5º", "6º ou pior")))
p9 <- ggplot(d9, aes(tamanho, host, fill = grp)) +
  geom_tile(colour = "white", linewidth = .6) +
  geom_text(aes(label = rank, colour = grupo <= 2), size = 2.6, show.legend = FALSE) +
  facet_wrap(~painel, ncol = 2) +
  scale_fill_manual(values = c("1º" = "#C60000", "2º" = "#E06666", "3º" = "#F2B8B8", "4º" = "grey75", "5º" = "grey85", "6º ou pior" = "grey95"), drop = FALSE) +
  scale_colour_manual(values = c(`TRUE` = "white", `FALSE` = "#1E1E1E")) +
  labs(x = "tamanho do buffer B", y = "host (do pior enlace, embaixo, ao melhor, em cima)", fill = "grupo de desempenho",
       title = "Posição de cada host em cada tamanho (K = 1)",
       caption = legenda("Número = posição no ranking pela média das médias de job (jobs aprovados; 1 = mais rápido).",
                         "Cor = grupo: hosts seguidos no ranking cuja diferença não foi detectada (IC95% de Welch contém zero) ficam no mesmo grupo.",
                         largura = 120)) +
  tema_cmp223(9) + theme(axis.text.x = element_text(angle = 45, hjust = 1), panel.grid = element_blank())
ggsave(file.path(out, "F9-posicao-por-tamanho.pdf"), p9, width = 11, height = 7, device = cairo_pdf)
ggsave(file.path(out, "F9-posicao-por-tamanho.png"), p9, width = 11, height = 7, dpi = 170)
cat("COMPETICAO_OK\n")
