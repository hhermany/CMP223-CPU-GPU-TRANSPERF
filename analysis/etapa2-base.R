# Alternativa explícita enquanto o Guix do PCAD apresenta erro de I/O.
# Usa apenas pacotes que acompanham R; não instala dependências implicitamente.
a <- commandArgs(TRUE)
stopifnot(length(a) == 2)
campaign <- normalizePath(a[1], mustWork=TRUE)
out <- a[2]
dir.create(out, recursive=TRUE, showWarnings=FALSE)
d <- read.csv(file.path(campaign, "transfer.csv"), stringsAsFactors=FALSE)
stopifnot(nrow(d)>0, all(is.finite(d$GBps)), all(d$GBps>0))
d$condition <- interaction(d$bytes,d$host_memory,d$direction,d$k,drop=TRUE)
groups <- split(d,d$condition)
summary <- do.call(rbind,lapply(groups,function(x) {
 n <- nrow(x); stopifnot(n>=2)
 m <- mean(x$GBps); s <- sd(x$GBps); hw <- qt(.975,n-1)*s/sqrt(n)
 data.frame(bytes=x$bytes[1],host_memory=x$host_memory[1],direction=x$direction[1],k=x$k[1],
 n=n,mean_GBps=m,sd_GBps=s,median_GBps=median(x$GBps),IQR_GBps=IQR(x$GBps),
 halfwidth=hw,relative_halfwidth=hw/m,
 n_projection=max(2,ceiling(1.2*(qt(.975,n-1)*s/(.05*m))^2)))
}))
write.csv(summary,file.path(out,"summary.csv"),row.names=FALSE)
write.csv(d,file.path(out,"figure-data.csv"),row.names=FALSE)
pdf(file.path(out,"bandwidth.pdf"),width=11,height=8)
par(mfrow=c(2,2),mar=c(4,4,3,1))
for (direction in unique(d$direction)) for (memory in unique(d$host_memory)) {
 # Evitar a máscara de nomes entre a variável do loop e a coluna.
 s <- summary[summary$direction==direction & summary$host_memory==memory,]
 limits <- range(c(s$mean_GBps-s$halfwidth,s$mean_GBps+s$halfwidth))
 plot(range(s$bytes),limits,type="n",log="x",xlab="B total (bytes; log10)",ylab="Banda efetiva (GB/s)",main=paste(direction,memory))
 for (j in seq_along(unique(s$k))) {
  z <- s[s$k==unique(s$k)[j],]; z <- z[order(z$bytes),]
  lines(z$bytes,z$mean_GBps,col=j,type="b",pch=j)
  arrows(z$bytes,z$mean_GBps-z$halfwidth,z$bytes,z$mean_GBps+z$halfwidth,angle=90,code=3,length=.025,col=j)
 }
 legend("topleft",legend=paste("K",unique(s$k)),col=seq_along(unique(s$k)),lty=1,cex=.7)
}
dev.off()
# Uma página por B e gráficos separados por condição: não misturar distribuições.
for (kind in c("histograms","sequence","lag","qq")) {
 pdf(file.path(out,paste0(kind,".pdf")),width=12,height=9)
 for (b in sort(unique(d$bytes))) {
  par(mfrow=c(4,4),mar=c(3,3,2,1))
  for (x in groups) if (x$bytes[1]==b) {
   x <- x[order(x$repetition),]; y <- x$GBps
   title <- paste(b,x$direction[1],x$host_memory[1],"K",x$k[1])
   if(kind=="histograms") hist(y,breaks="FD",main=title,xlab="GB/s",col="grey")
   if(kind=="sequence") plot(x$repetition,y,type="b",main=title,xlab="Repetição",ylab="GB/s")
   if(kind=="lag") plot(head(y,-1),tail(y,-1),main=title,xlab="GB/s t-1",ylab="GB/s t")
   if(kind=="qq") {qqnorm(y,main=title); qqline(y)}
  }
 }
 dev.off()
}
diagnostics <- do.call(rbind,lapply(groups,function(x) {
 y <- x$GBps[order(x$repetition)]
 data.frame(condition=as.character(x$condition[1]),n=length(y),
 lag1=if(sd(y)>0 && length(y)>3) cor(head(y,-1),tail(y,-1)) else NA_real_,
 unique_elapsed=length(unique(x$elapsed_ms)),elapsed_min_ms=min(x$elapsed_ms))
}))
write.csv(diagnostics,file.path(out,"diagnostics.csv"),row.names=FALSE)
# Modelo exploratório com interações. Validação por repetição inteira, evitando
# separar linhas da mesma repetição entre treino e teste. Não é prova causal.
d$M <- factor(d$host_memory); d$D <- factor(d$direction)
d$B <- d$bytes/1e6; d$K <- d$k
if(length(unique(d$B))>=3 && length(unique(d$K))>=2 && nlevels(d$M)==2 && nlevels(d$D)==2 && max(d$repetition)>=5) {
 train <- d[d$repetition %% 5 != 0,]; test <- d[d$repetition %% 5 == 0,]
 fit <- lm(elapsed_ms ~ (B+K+M+D)^2,data=train)
 pred <- predict(fit,newdata=test)
 write.csv(data.frame(test,predicted_ms=pred,residual_ms=test$elapsed_ms-pred),file.path(out,"heldout-predictions.csv"),row.names=FALSE)
 capture.output(summary(fit),file=file.path(out,"model.txt"))
 capture.output(c(RMSE_ms=sqrt(mean((test$elapsed_ms-pred)^2)),MAE_ms=mean(abs(test$elapsed_ms-pred))),file=file.path(out,"prediction-error.txt"))
 pdf(file.path(out,"model-diagnostics.pdf")); par(mfrow=c(2,2)); plot(fit); dev.off()
} else writeLines("Modelo omitido: desenho ou N insuficiente para validação por repetição.",file.path(out,"model.txt"))
capture.output(sessionInfo(),file=file.path(out,"R-session.txt"))
writeLines(c(paste("campaign",campaign),"engine=R-base; Guix indisponível: ver diagnóstico de I/O.",
 "IC95% t condicionado à independência; N é projeção preliminar, não decisão.",
 "Histogramas com regra FD: inspecionar sensibilidade às classes; N pequeno não confirma modos.",
 "O estudo compara plataformas, não isola efeitos de fabricante.",
 "Modelo exploratório: verificar resíduos, previsões negativas, extrapolação e dependência.",
 "A validação temporal dentro do mesmo job não mede generalização entre jobs.",
 "Trace diagnóstico separado: chamadas medidas CUDA/HIP e limites de condição; exclui warmup, validação e driver. Quantificar perturbação antes de interpretar."),file.path(out,"limitations.txt"))
writeLines(c("<!doctype html><meta charset='utf-8'><title>CMP223: análise reproduzível</title>",
 "<h1>Caderno de análise da bateria</h1>",paste("<p>Campanha:",basename(campaign),"</p>"),
 "<p>Transferências bloqueantes RAM–GPU: fatores B, M, D e K; banda B/T.</p>",
 "<p>Figuras, tabelas e diagnósticos são gerados pelo código preservado no pacote.</p>",
 "<ul><li><a href='summary.csv'>Resumo e projeção preliminar de N</a></li><li><a href='bandwidth.pdf'>Banda e IC95%</a></li><li><a href='histograms.pdf'>Histogramas por condição</a></li><li><a href='sequence.pdf'>Sequência temporal</a></li><li><a href='lag.pdf'>Lag</a></li><li><a href='qq.pdf'>QQ</a></li><li><a href='diagnostics.csv'>Diagnósticos</a></li><li><a href='model.txt'>Modelo exploratório</a></li><li><a href='limitations.txt'>Limitações metodológicas</a></li></ul>",
 "<h2>Interpretação científica pendente</h2><p>Examinar variabilidade, multimodalidade, interações e controles; justificar N antes da coleta formal. Registrar conclusões e hipóteses refutadas no diário.</p>"),file.path(out,"report.html"))
cat("ANALYSIS_PASS",nrow(d),"rows",nrow(summary),"conditions\n")
