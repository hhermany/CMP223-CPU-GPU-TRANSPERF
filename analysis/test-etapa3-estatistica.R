source('analysis/etapa3-estatistica.R')
# Bloqueio remove efeito comum conhecido; não inventar pares independentes.
a <- c(10,20,30,40); b <- a+2
z <- ic_diferenca_pareada(a,b)
stopifnot(z$diff_ms==2,z$lo_ms==2,z$hi_ms==2,z$sd_diff==0)
z <- ic_diferenca_pareada(a,a)
stopifnot(z$p==1,z$lo_ms==0,z$hi_ms==0)
w <- ic_diferenca_welch(a,b)
stopifnot(w$diff_ms==2,w$hi_ms>w$lo_ms,w$lo_ms<0)
# IC da média depende de sqrt(J); não usar SD como barra de incerteza.
x <- ic_media(a)
stopifnot(abs(x$se_ms-sd(a)/sqrt(length(a)))<1e-12,x$J==4)
cat('PAIRED_AND_WELCH_SEMANTICS_PASS\n')
