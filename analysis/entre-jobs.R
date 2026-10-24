# Análise descritiva entre jobs; somente campanhas previamente validadas.
# Base R permite validar estatística sem instalar pacotes; produção mantém R/Guix registrado.
a <- commandArgs(TRUE); stopifnot(length(a)==2)
index <- normalizePath(a[1],mustWork=TRUE); idx <- read.csv(index,stringsAsFactors=FALSE)
out <- a[2]; stopifnot(!dir.exists(out)); dir.create(out,recursive=TRUE)
stopifnot(all(c('node','block','run','campaign') %in% names(idx)),!anyDuplicated(idx$run))
keys <- c('bytes','host_memory','direction','k')
data <- list(); means <- list(); temporal <- list()
for(i in seq_len(nrow(idx))) {
 d <- read.csv(file.path(dirname(index),idx$campaign[i],'transfer.csv'),stringsAsFactors=FALSE)
 stopifnot(nrow(d)>0,all(is.finite(d$elapsed_ms)),all(d$elapsed_ms>0),all(d$operation_status=='OK'))
 d <- d[order(d$repetition,d$condition_order),];d$node<-idx$node[i];d$job<-idx$run[i];d$block<-idx$block[i]
 data[[i]] <- d
 groups <- split(d,interaction(d[keys],drop=TRUE))
 means[[i]] <- do.call(rbind,lapply(groups,function(z){
  x<-z$elapsed_ms
  cbind(z[1,c('node','job','block',keys)],n=nrow(z),mean_ms=mean(x),median_ms=median(x),
        mean_rate_GBps=mean(z$GBps),window_rate_GBps=sum(z$bytes)/sum(x)/1e6)
 }))
 temporal[[i]] <- do.call(rbind,lapply(groups,function(z){
  z<-z[order(z$repetition),];x<-z$elapsed_ms;n<-length(x);h<-floor(n/2)
  cbind(z[1,c('node','job','block',keys)],n=n,
        lag1=if(n>2&&sd(x)>0)cor(head(x,-1),tail(x,-1))else NA_real_,
        late_early_median_ratio=if(h>0)median(tail(x,h))/median(head(x,h))else NA_real_)
 }))
}
j <- do.call(rbind,means);t <- do.call(rbind,temporal)
stopifnot(!anyDuplicated(j[c('node','job',keys)]))
write.csv(j,file.path(out,'job-condition-summary.csv'),row.names=FALSE)
write.csv(t,file.path(out,'temporal-diagnostics.csv'),row.names=FALSE)
# Equal weight per job. Conditional t interval is a sensitivity calculation, not approved inference.
groups <- split(j,interaction(j[c('node',keys)],drop=TRUE))
s <- do.call(rbind,lapply(groups,function(z){
 J<-nrow(z);x<-z$mean_ms;h<-if(J>1)qt(.975,J-1)*sd(x)/sqrt(J)else NA_real_
 cbind(z[1,c('node',keys)],jobs=J,min_n=min(z$n),max_n=max(z$n),
       mean_job_ms=mean(x),sd_between_jobs_ms=if(J>1)sd(x)else NA_real_,
       conditional_t_lower_ms=mean(x)-h,conditional_t_upper_ms=mean(x)+h,
       mean_job_window_rate_GBps=mean(z$window_rate_GBps),
       mean_job_mean_rate_GBps=mean(z$mean_rate_GBps),
       relative_conditional_halfwidth=h/mean(x))
}))
write.csv(s,file.path(out,'between-job-summary.csv'),row.names=FALSE)
# Paired contrast within the same job; no pooling individual rows as independent replicas.
pairs <- merge(j[j$host_memory=='pinned',],j[j$host_memory=='pageable',],
 by=c('node','job','block','bytes','direction','k'),suffixes=c('_pinned','_pageable'))
pairs$latency_ratio_pinned_over_pageable<-pairs$mean_ms_pinned/pairs$mean_ms_pageable
write.csv(pairs,file.path(out,'paired-memory-by-job.csv'),row.names=FALSE)
# Complete-job holdout; both estimands retained explicitly.
cv<-list(); diagnostics<-list()
for(node in unique(j$node)) {
 z<-j[j$node==node,];z$B<-factor(z$bytes);z$M<-factor(z$host_memory);z$D<-factor(z$direction);z$K<-factor(z$k)
 z$log_mean_ms<-log(z$mean_ms)
 forms<-list(additive=log_mean_ms~B+M+D+K,
             interactions=log_mean_ms~B+M+D+K+B:K+B:M+B:D+M:K)
 if(length(unique(z$job))>=3)for(name in names(forms))for(job in unique(z$job)){
  train<-z[z$job!=job,];test<-z[z$job==job,];fit<-lm(forms[[name]],data=train)
  pred<-predict(fit,newdata=test);stopifnot(all(is.finite(pred)))
  cv[[length(cv)+1]]<-data.frame(node=node,model=name,heldout_job=job,cells=nrow(test),
      RMSE_log=sqrt(mean((pred-test$log_mean_ms)^2)),
      median_absolute_relative_error=median(abs(exp(pred-test$log_mean_ms)-1)))
  residual<-test$log_mean_ms-pred
  diagnostics[[length(diagnostics)+1]]<-data.frame(node=node,model=name,heldout_job=job,
      mean_log_error=mean(residual),sd_log_error=sd(residual),
      fitted_abs_error_correlation=cor(pred,abs(residual)),rank=fit$rank)
 }
 # Descriptive latency plot: every point is one job/condition, with no intrajob CI bars.
 png(file.path(out,paste0(node,'-between-jobs.png')),width=2500,height=1800,res=180)
 par(mfrow=c(2,2),mar=c(6.5,6.2,3.8,1),oma=c(3,0,2,0),mgp=c(2.8,.8,0))
 for(m in c('pageable','pinned'))for(direction in c('H2D','D2H')){
  v<-z[z$host_memory==m&z$direction==direction&z$k==1,];ticks<-sort(unique(v$bytes));jobs<-unique(v$job)
  plot(range(ticks),range(z$mean_ms[z$k==1]),log='xy',type='n',xaxt='n',yaxt='n',
       xlab='',ylab='Latência média por job (ms; log)',main=paste(node,m,direction,'K=1'))
  axis(1,at=ticks,labels=c('1 KiB','4 KiB','16 KiB','64 KiB','256 KiB','1 MiB','4 MiB','16 MiB','64 MiB','256 MiB'),las=2,cex.axis=.8)
  mtext('Volume total B (escala log)',side=1,line=4.8)
  yticks<-c(.001,.002,.005,.01,.02,.05,.1,.2,.5,1,2,5,10,20,50)
  yrange<-range(z$mean_ms[z$k==1]);yticks<-yticks[yticks>=yrange[1]&yticks<=yrange[2]]
  axis(2,at=yticks,labels=format(yticks,trim=TRUE,scientific=FALSE),las=1,cex.axis=.8)
  abline(h=yticks,col='grey91',lty=3)
  palette<-c('#0072B2','#D55E00','#009E73','#CC79A7')
  for(b in seq_along(jobs)){
   w<-v[v$job==jobs[b],];w<-w[order(w$bytes),];lines(w$bytes,w$mean_ms,col=palette[(b-1)%%4+1],lwd=1)
   points(w$bytes,w$mean_ms,col=palette[(b-1)%%4+1],pch=c(16,17,15,18)[(b-1)%%4+1],cex=.7)
  }
  legend('topleft',legend=paste('Job',seq_along(jobs)),col=rep(palette,length.out=length(jobs)),pch=rep(c(16,17,15,18),length.out=length(jobs)),lty=1,bty='n',cex=.8)
 }
 mtext('PILOTOS: escalas Y iguais nos quatro painéis. Linhas ligam condições medidas; não indicam interpolação física.',side=1,outer=TRUE,line=.5,cex=.75)
 mtext(paste('Um ponto por job/condição; sem IC intrajob. Identificadores e hashes: índice/proveniência.',node),side=3,outer=TRUE,cex=.85)
 dev.off()
}
if(length(cv))write.csv(do.call(rbind,cv),file.path(out,'whole-job-holdout.csv'),row.names=FALSE)
if(length(diagnostics))write.csv(do.call(rbind,diagnostics),file.path(out,'heldout-diagnostics.csv'),row.names=FALSE)
capture.output(sessionInfo(),file=file.path(out,'R-session.txt'))
writeLines(c('# Análise entre jobs — exploratória',
 'Média aritmética de latência por job; taxa da janela=ΣB/ΣT. Média das taxas permanece separada.',
 'Um job é unidade de agregação; igualdade de peso por job. Não se afirma independência entre jobs por construção.',
 'IC t calculado apenas como análise condicional: pressupõe independência entre jobs e distribuição apropriada das médias; J=3 é evidência limitada. Não é autorização de N/J.',
 'Curvas mostram K=1 para legibilidade; CSVs e modelos usam todos os K e 160 condições. Não são resultados formais.',
 'Modelos de log da média aritmética não equivalem à média do log usada em modelos-piloto.R; não comparar erros como se o alvo fosse idêntico.',
 'Holdout retém job inteiro. Termos escolhidos antes desta execução a partir do desenho; desenvolvimento continua exploratório e precisa confirmação prospectiva.',
 'Correlações entre ajuste e erro absoluto, sequência e lag1 são diagnósticos, não provas automáticas de pressupostos ou causas.',
 'Sem p-valores confirmatórios, sem exclusão de extremos e sem parada por significância.',
 'Nenhuma decisão formal deve ser tomada a partir desta execução local isolada.'),file.path(out,'LIMITACOES.md'))
