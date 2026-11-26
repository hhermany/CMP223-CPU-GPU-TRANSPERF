# Tema comum de todas as figuras (docs/regras/graficos-e-estatistica.md, "Legendas dentro da figura").
# Pedido do autor (21/11): legendas centralizadas, quebradas em linhas legíveis, com espaço em relação ao gráfico.
# Uso no início de cada script: source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))
suppressMessages(library(ggplot2))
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
