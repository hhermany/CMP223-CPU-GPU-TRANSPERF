# Renderiza o caderno final da E3 (entrega-e3/caderno/caderno-e3.Rmd) em HTML autocontido.
# Uso, na raiz do repositório: Rscript entrega-e3/R/caderno.R <dir-verificacao> <hardware.csv>
a <- commandArgs(trailingOnly = TRUE)
rmarkdown::render("entrega-e3/caderno/caderno-e3.Rmd", knit_root_dir = getwd(), output_dir = "entrega-e3/caderno",
                  params = list(dados = a[1], hw = a[2]), quiet = TRUE)
cat("CADERNO_OK\n")
