# Tema comum de todas as figuras (docs/regras/graficos-e-estatistica.md, "Legendas dentro da figura").
# Pedido do autor (21/11): legendas centralizadas, quebradas em linhas legíveis, com espaço em relação ao gráfico.
# Uso no início de cada script: source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))
suppressMessages(library(ggplot2))
# Paleta das figuras do RELATÓRIO (pedido do autor, 12/12): o PDF não segue a identidade visual dos slides; as cores
# servem ao leitor. Okabe-Ito, segura para os três tipos de daltonismo e distinguível impressa em tons de cinza
# (azul escuro × laranja claro); conferida com o validador de paleta (separação CVD >= 13 ΔE). Ordinais (K) usam uma
# rampa de um só tom, do claro ao escuro. Os slides mantêm a identidade da E2 (vermelho C60000 e cinza escuro).
COR_AZUL <- "#0072B2"; COR_LARANJA <- "#E69F00"; COR_AZUL_CLARO <- "#56B4E9"; COR_VERMELHAO <- "#D55E00"; COR_ROXO <- "#CC79A7"
COR_DEMAIS <- "grey55"
COR_K <- c("4" = "#6BAED6", "16" = "#2171B5", "64" = "#08306B")
tema_cmp223 <- function(base = 9) {
  theme_bw(base_size = base) +
    theme(plot.caption = element_text(hjust = 0.5, size = rel(0.9), lineheight = 1.2, margin = margin(t = 10)),
          plot.caption.position = "plot",
          plot.title = element_text(hjust = 0.5, face = "bold"),
          plot.title.position = "plot",
          legend.position = "top")
}
# Quebra o texto da legenda em linhas de até `largura` caracteres, sem cortar palavras.
# Proveniência (anotação da Aula 13): toda figura diz de que campanha vêm os dados; construir.sbatch exporta CMP223_CAMPANHA.
legenda <- function(..., largura = 100) {
  camp <- Sys.getenv("CMP223_CAMPANHA")
  txt <- paste(...); if (nzchar(camp)) txt <- paste0(txt, " Dados: ", camp, ".")
  paste(strwrap(txt, width = largura), collapse = "\n")
}
# Figuras de slide (achado R-026, 04/12): cada figura é salva no tamanho exato em que aparece no slide, para que a letra
# do arquivo seja a letra projetada; todo texto tem pelo menos FONTE_SLIDE pt (a regra do corpo dos slides) e o valor
# fica num .fonte.json ao lado do PNG, conferido por scripts/conferir_slides.py contra o tamanho colocado no slide.
FONTE_SLIDE <- 14
tema_slide <- function() {
  f <- FONTE_SLIDE
  theme_bw(base_size = f) +
    theme(text = element_text(size = f), axis.text = element_text(size = f, colour = "grey15"), axis.title = element_text(size = f),
          strip.text = element_text(size = f), legend.text = element_text(size = f), legend.title = element_text(size = f),
          plot.caption = element_text(size = f, hjust = 0.5, lineheight = 1.1, margin = margin(t = 6)), plot.caption.position = "plot",
          legend.position = "top", panel.grid.minor = element_blank(), plot.margin = margin(4, 8, 4, 4))
}
texto_slide <- FONTE_SLIDE / ggplot2::.pt   # tamanho de geom_text em mm para FONTE_SLIDE pt
salva_slide <- function(p, arquivo, largura, altura) {
  ggsave(arquivo, p, width = largura, height = altura, dpi = 200)
  writeLines(sprintf('{"largura_in": %s, "altura_in": %s, "menor_fonte_pt": %s}', largura, altura, FONTE_SLIDE),
             sub("\\.png$", ".fonte.json", arquivo))
}
