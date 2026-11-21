a <- commandArgs(TRUE)
stopifnot(length(a)==1)
# Resolver antes do render: rmarkdown muda o diretorio ao avaliar parametros.
out <- normalizePath(a[1],mustWork=TRUE)
rmarkdown::render('analysis/caderno-etapa3-revisao.Rmd',output_dir=out,
                  params=list(out=out),knit_root_dir=getwd(),quiet=FALSE)
