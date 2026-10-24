# Exploração pré-formal. Unidade entre execuções: job, não linha do CSV.
a <- commandArgs(TRUE); stopifnot(length(a)==2)
idx <- read.csv(a[1],stringsAsFactors=FALSE); out <- a[2]
dir.create(out,recursive=TRUE,showWarnings=FALSE)
d <- do.call(rbind,lapply(seq_len(nrow(idx)),function(i){
 z <- read.csv(file.path(dirname(normalizePath(a[1])),idx$campaign[i],'transfer.csv'))
 z <- z[order(z$repetition,z$condition_order),]
 z$previous_bytes <- c(NA,head(z$bytes,-1))
 z$node <- idx$node[i]; z$block <- idx$block[i]; z
}))
stopifnot(all(is.finite(d$elapsed_ms)),all(d$elapsed_ms>0))
d$log_ms <- log(d$elapsed_ms)
j <- aggregate(log_ms~node+block+bytes+host_memory+direction+k,d,mean)
write.csv(j,file.path(out,'job-mean-log-latency.csv'),row.names=FALSE)
allcv <- list(); diag <- list(); effects <- list()
pdf(file.path(out,'model-diagnostics.pdf'),width=11,height=8)
for(node in unique(j$node)) {
 z <- j[j$node==node,]
 z$B <- factor(z$bytes); z$M <- factor(z$host_memory); z$D <- factor(z$direction); z$K <- factor(z$k)
 z$logB <- log2(z$bytes); z$logK <- log2(z$k); z$block <- factor(z$block)
 forms <- list(additive=log_ms~B+M+D+K,
    interactions=log_ms~B+M+D+K+B:K+B:M+B:D+M:K,
    quantitative=log_ms~(logB+I(logB^2)+logK+I(logK^2)+M+D)+logB:logK+logB:M+logB:D+M:logK)
 for(name in names(forms)) {
   fit <- lm(update(forms[[name]],.~.+block),data=z)
   # SS/df descriptive only: do not publish naive p-values from dependent cells.
   tab <- anova(fit); tab <- tab[,c('Df','Sum Sq','Mean Sq'),drop=FALSE]
   write.csv(tab,file.path(out,paste0(node,'-',name,'-anova-descriptive.csv')))
   co <- coef(fit)
   effects[[length(effects)+1]] <- data.frame(node=node,model=name,term=names(co),coefficient=unname(co))
   capture.output(summary(fit)[c('call','terms','sigma','r.squared','adj.r.squared')],file=file.path(out,paste0(node,'-',name,'-fit.txt')))
   res <- residuals(fit); pred <- fitted(fit)
   par(mfrow=c(2,2),mar=c(4,4,3,1))
   plot(pred,res,xlab='Ajuste log(ms)',ylab='Resíduo',main=paste(node,name)); abline(h=0,lty=2)
   qqnorm(res,main='QQ: resíduos entre jobs/condições'); qqline(res)
   plot(pred,sqrt(abs(res)),xlab='Ajuste',ylab='sqrt(|resíduo|)',main='Dispersão; heterocedasticidade')
   plot(seq_along(res),res,xlab='Índice agrupado (não tempo)',ylab='Resíduo',main='Estrutura por bloco/condição')
   diag[[length(diag)+1]] <- data.frame(node=node,model=name,rows=nrow(z),jobs=nlevels(z$block),rank=fit$rank,
      residual_df=df.residual(fit),R2=summary(fit)$r.squared,
      fitted_absres_correlation=cor(pred,abs(res)),singular=anyNA(co))
   for(b in levels(z$block)) {
     train <- z[z$block!=b,]; test <- z[z$block==b,]
     # No held-out job effect fitted to test data. Entire job remains unseen.
     f <- lm(forms[[name]],data=train); predictions <- predict(f,newdata=test)
     allcv[[length(allcv)+1]] <- data.frame(node=node,model=name,heldout_job=b,
        cells=nrow(test),RMSE_log=sqrt(mean((predictions-test$log_ms)^2)),
        median_absolute_relative_error=median(abs(exp(predictions-test$log_ms)-1)))
   }
 }
}
dev.off()
write.csv(do.call(rbind,allcv),file.path(out,'leave-one-job-out.csv'),row.names=FALSE)
write.csv(do.call(rbind,diag),file.path(out,'model-diagnostics.csv'),row.names=FALSE)
write.csv(do.call(rbind,effects),file.path(out,'coefficients.csv'),row.names=FALSE)
# Temporal order within each condition/job is scientifically distinct from model row order.
g <- split(d,interaction(d$node,d$block,d$bytes,d$host_memory,d$direction,d$k,drop=TRUE))
t <- do.call(rbind,lapply(g,function(z){
 z <- z[order(z$repetition),]; x <- z$log_ms; n <- length(x)
 data.frame(z[1,c('node','block','bytes','host_memory','direction','k')],n=n,
    lag1=if(n>2 && sd(x)>0)cor(head(x,-1),tail(x,-1)) else NA_real_,
    late_early_latency_ratio=exp(median(tail(x,floor(n/2)))-median(head(x,floor(n/2)))))
}))
write.csv(t,file.path(out,'temporal-diagnostics.csv'),row.names=FALSE)
target<-d[d$node=='poti2' & d$bytes==65536 & d$k==1 & d$host_memory=='pageable' & d$direction=='D2H' & !is.na(d$previous_bytes),]
write.csv(target,file.path(out,'full-grid-anomaly-with-predecessor.csv'),row.names=FALSE)
if(nrow(target)){
 target$previous_logB<-log2(target$previous_bytes)
 sums<-aggregate(elapsed_ms~block+previous_bytes,target,function(x)c(n=length(x),mean=mean(x),median=median(x)))
 write.csv(sums,file.path(out,'full-grid-previous-size-summary.csv'),row.names=FALSE)
 cvprev<-list()
 for(b in unique(target$block))for(type in c('constant','linear_previous_logB')){
  train<-target[target$block!=b,];test<-target[target$block==b,]
  f<-lm(if(type=='constant')log_ms~1 else log_ms~previous_logB,data=train)
  pred<-predict(f,newdata=test)
  cvprev[[length(cvprev)+1]]<-data.frame(heldout_job=b,model=type,n=nrow(test),
       RMSE_log=sqrt(mean((pred-test$log_ms)^2)),median_absolute_relative_error=median(abs(exp(pred-test$log_ms)-1)))
 }
 write.csv(do.call(rbind,cvprev),file.path(out,'full-grid-predecessor-heldout-job.csv'),row.names=FALSE)
}
capture.output(sessionInfo(),file=file.path(out,'R-session.txt'))
writeLines(c('# Modelos exploratórios do piloto',
 'Latência modelada em log(ms); médias de log por condição e job. Três jobs por plataforma: evidência limitada.',
 'Modelos aditivo, interações prioritárias B×K/B×M/B×D/M×K e quantitativo com termos quadráticos em log2(B),log2(K).',
 'Validação retém um job completo por vez; não dividir aleatoriamente linhas da mesma execução.',
 'ANOVA apresenta SS/df descritivos. Sem p-valores confirmatórios: condições do mesmo job compartilham estado e podem ter dependência.',
 'R² de ajuste não substitui predição em jobs retidos; QQ e dispersão precisam inspeção. Sem seleção automática por significância.',
 'A análise do predecessor no caso poti2 pageable/D2H/64KiB/K1 foi adicionada após observar o diagnóstico de20baterias. Reexamina o piloto de dez tamanhos; é exploração cruzada, não validação confirmatória preregistrada.',
 'O tamanho da condição anterior medida é covariável associativa; existem aquecimento/alocação/validação entre medições. Não estabelece mecanismo causal de cache, alocador, frequência ou driver.',
 'Não misturar estes pilotos com coleta formal; revisar protocolo se controles mudarem.'),file.path(out,'LIMITACOES.md'))
