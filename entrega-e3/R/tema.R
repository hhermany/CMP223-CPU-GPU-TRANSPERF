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
# Uma cor por host (pedido do autor, 13/12), a mesma em todas as figuras que comparam os onze hosts (benchmark F12,
# reinício F13 e slides): Tableau 10 + preto, tons e luminâncias diferentes; o host também vai escrito ou com símbolo.
COR_HOST <- c(beagle = "#9C755F", draco3 = "#79706E", blaise = "#B07AA1", cidia = "#76B7B2", hype5 = "#FF9DA7", saude = "#C9A227",
              grace2 = "#59A14F", lunaris = "#E15759", poti2 = "#F28E2B", sirius = "#1E1E1E", tupi4 = "#4E79A7")
tema_cmp223 <- function(base = 9) {
  theme_bw(base_size = base) +
    # Sem legenda dentro da figura (autor, 12/12): no relatório, o texto solto abaixo do eixo parecia parte do corpo do
    # texto. A legenda é só a do LaTeX (\\caption), que já diz o recorte; a campanha está no início da Seção 5.
    theme(plot.caption = element_blank(),
          plot.caption.position = "plot",
          plot.title = element_text(hjust = 0.5, face = "bold"),
          plot.title.position = "plot",
          legend.position = "top") +
    # Legenda centrada na figura inteira, não no painel (autor, 12/12): com rótulos longos à esquerda (hosts), o centro do
    # painel fica à direita do centro da figura. legend.location existe a partir do ggplot2 3.5 (o pack Guix tem o 4.0.1).
    if (utils::packageVersion("ggplot2") >= "3.5.0") theme(legend.location = "plot") else theme()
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
# facet_wrap com o eixo x numerado em todos os painéis, não só na última linha (autor, 13/12: "por que só os últimos
# gráficos têm as medidas no eixo x?"). O argumento axes existe a partir do ggplot2 3.5.0 (o PCAD usa 4.0.1).
facet_todos_x <- function(...) {
  if (utils::packageVersion("ggplot2") >= "3.5.0") facet_wrap(..., axes = "all_x") else facet_wrap(...)
}
# Nome do host com a inicial maiúscula nos títulos dos painéis (o mesmo nome do texto e das tabelas).
ROTULO_HOST <- as_labeller(function(h) paste0(toupper(substr(h, 1, 1)), substring(h, 2)))
