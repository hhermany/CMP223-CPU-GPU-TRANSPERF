# Revisão descritiva completa; não presume independência nem seleciona significância.
a<-commandArgs(TRUE);stopifnot(length(a)==3)
idx<-read.csv(a[1],stringsAsFactors=FALSE); prior<-read.csv(file.path(a[2],'job-condition-summary.csv'),stringsAsFactors=FALSE)
out<-a[3];stopifnot(!dir.exists(out));dir.create(out,recursive=TRUE)
all<-list();series<-list();contexts<-list()
for(i in seq_len(nrow(idx))){
 d<-read.csv(file.path(dirname(a[1]),idx$campaign[i],'transfer.csv'),stringsAsFactors=FALSE)
 d$node<-idx$node[i];d$job<-idx$run[i];d<-d[order(d$repetition,d$condition_order),];all[[i]]<-d
 for(z in split(d,interaction(d[c('bytes','host_memory','direction','k')],drop=TRUE))){
  x<-z$elapsed_ms;n<-length(x);h<-n%/%2;ac<-sapply(1:5,function(l)if(n>l+2&&sd(head(x,-l))>0&&sd(tail(x,-l))>0)cor(head(x,-l),tail(x,-l))else NA_real_)
  series[[length(series)+1]]<-cbind(z[1,c('node','job','bytes','host_memory','direction','k')],n=n,mean_ms=mean(x),median_ms=median(x),cv=sd(x)/mean(x),minimum_ms=min(x),maximum_ms=max(x),lag1=ac[1],max_absolute_lag1_to5=max(abs(ac),na.rm=TRUE),late_early_mean_ratio=mean(tail(x,h))/mean(head(x,h)),late_early_median_ratio=median(tail(x,h))/median(head(x,h)))
 }
}
d<-do.call(rbind,all);s<-do.call(rbind,series);write.csv(s,file.path(out,'serial-diagnostics.csv'),row.names=FALSE)
summary<-do.call(rbind,lapply(split(s,s$node),function(z)data.frame(node=z$node[1],jobs=length(unique(z$job)),series=nrow(z),cv_over_10pct=sum(z$cv>.1),abs_lag1_over_half=sum(abs(z$lag1)>.5,na.rm=TRUE),early_late_median_over_10pct=sum(abs(z$late_early_median_ratio-1)>.1),max_cv=max(z$cv),max_abs_lag1=max(abs(z$lag1),na.rm=TRUE))))
write.csv(summary,file.path(out,'serial-summary.csv'),row.names=FALSE)
# Precision is a conditional description, not assurance or a sequential stopping rule.
b<-read.csv(file.path(a[2],'between-job-summary.csv'),stringsAsFactors=FALSE)
ps<-do.call(rbind,lapply(split(b,b$node),function(z){J<-unique(z$jobs);data.frame(node=z$node[1],jobs=J,conditions=nrow(z),conditional_halfwidth_le_5pct=if(J>1)sum(z$relative_conditional_halfwidth<=.05)else NA,median_relative_halfwidth=if(J>1)median(z$relative_conditional_halfwidth)else NA,max_relative_halfwidth=if(J>1)max(z$relative_conditional_halfwidth)else NA)}))
write.csv(ps,file.path(out,'precision-current.csv'),row.names=FALSE)
# Describe block dependence without using a small-sample autocorrelation as a test.
bt<-do.call(rbind,lapply(split(prior,interaction(prior[c('node','bytes','host_memory','direction','k')],drop=TRUE)),function(z){
 z<-z[order(z$block),];x<-z$mean_ms;J<-length(x);h<-J%/%2
 ac<-if(J>=4&&sd(head(x,-1))>0&&sd(tail(x,-1))>0)cor(head(x,-1),tail(x,-1))else NA_real_
 cbind(z[1,c('node','bytes','host_memory','direction','k')],jobs=J,block_lag1=ac,
       late_early_jobmean_ratio=if(J>=4)mean(tail(x,h))/mean(head(x,h))else NA_real_,
       maximum_to_minimum_jobmean=max(x)/min(x))
}))
write.csv(bt,file.path(out,'between-job-temporal-diagnostics.csv'),row.names=FALSE)
# Held-out job predictions: tails of error and residual diagnostics, not only median.
predictions<-list();modelrows<-list()
for(node in unique(prior$node)){
 z<-prior[prior$node==node,];if(length(unique(z$job))<3)next
 z$B<-factor(z$bytes);z$M<-factor(z$host_memory);z$D<-factor(z$direction);z$K<-factor(z$k);z$y<-log(z$mean_ms)
 forms<-list(additive=y~B+M+D+K,interactions=y~B+M+D+K+B:K+B:M+B:D+M:K,cellmean_reference=NULL)
 pdf(file.path(out,paste0(node,'-model-diagnostics.pdf')),width=10,height=8)
 for(nm in names(forms))for(job in unique(z$job)){
  tr<-z[z$job!=job,];te<-z[z$job==job,]
  if(nm=='cellmean_reference'){
   key<-function(q)paste(q$bytes,q$host_memory,q$direction,q$k,sep=':')
   lookup<-tapply(tr$mean_ms,key(tr),mean);pp<-log(unname(lookup[key(te)]))
   fitted_train<-log(unname(lookup[key(tr)]));residual_train<-tr$y-fitted_train
  }else{
   fit<-lm(forms[[nm]],tr);pp<-predict(fit,te);fitted_train<-fitted(fit);residual_train<-residuals(fit)
  }
  err<-te$y-pp;rel<-abs(exp(pp-te$y)-1)
  modelrows[[length(modelrows)+1]]<-data.frame(node=node,model=nm,heldout_job=job,median_relative_error=median(rel),p90_relative_error=unname(quantile(rel,.9)),maximum_relative_error=max(rel),residual_fitted_correlation=cor(pp,err),absolute_residual_fitted_correlation=cor(pp,abs(err)))
  predictions[[length(predictions)+1]]<-cbind(te[c('node','job','bytes','host_memory','direction','k')],model=nm,observed_log_ms=te$y,predicted_log_ms=pp,residual_log_ms=err,absolute_relative_error=rel)
  par(mfrow=c(2,2),mar=c(4,4,3,1));plot(fitted_train,residual_train,xlab='Ajuste log(ms)',ylab='Resíduo treino',main=paste(node,nm,'treino'));abline(h=0,col='grey')
  qqnorm(residual_train,main='QQ resíduos treino');qqline(residual_train,col='red')
  plot(pp,err,xlab='Predição log(ms)',ylab='Resíduo job retido',main=basename(job));abline(h=0,col='grey')
  plot(pp,sqrt(abs(err)),xlab='Predição log(ms)',ylab='Raiz do |resíduo|',main='Escala-localização no job retido')
 }
 dev.off()
}
write.csv(do.call(rbind,modelrows),file.path(out,'model-diagnostic-summary.csv'),row.names=FALSE)
write.csv(do.call(rbind,predictions),file.path(out,'heldout-predictions.csv'),row.names=FALSE)
# Transparent post-hoc diagnostic selection; every series remains in tables.
selected<-list();bins<-list()
for(node in unique(s$node)){
 q<-s[s$node==node,];choose<-unique(c(which.max(q$cv),which.max(abs(q$lag1)),which.max(abs(q$late_early_median_ratio-1))))
 pdf(file.path(out,paste0(node,'-anomalies.pdf')),width=11,height=8)
 for(i in choose){
  cell<-q[i,];v<-d[d$node==node & d$bytes==cell$bytes & d$host_memory==cell$host_memory & d$direction==cell$direction & d$k==cell$k,];jobs<-unique(v$job);selected[[length(selected)+1]]<-cbind(cell,selection='post-hoc max CV/|lag1|/early-late; not a confirmatory sample')
  par(mfrow=c(2,2),mar=c(4,4,3,1),oma=c(0,0,2,0));cols<-if(length(jobs)<=3)c('#0072B2','#D55E00','#009E73')else hcl.colors(length(jobs),'Dark 3')
  plot(range(v$repetition),range(v$elapsed_ms),type='n',xlab='Repetição',ylab='Latência (ms)',main='Sequência por job')
  for(j in seq_along(jobs)){w<-v[v$job==jobs[j],];w<-w[order(w$repetition),];lines(w$repetition,w$elapsed_ms,col=cols[j],type='b',pch=j)}
  legend('topleft',legend=paste('Job',seq_along(jobs)),col=cols[seq_along(jobs)],pch=seq_along(jobs),lty=1,bty='n',cex=.7)
  plot(ecdf(v$elapsed_ms),verticals=TRUE,do.points=FALSE,main='ECDF agrupada; cores por job',xlab='Latência (ms)',ylab='Fração acumulada')
  for(j in seq_along(jobs))lines(ecdf(v$elapsed_ms[v$job==jobs[j]]),col=cols[j],do.points=FALSE)
  # Histograms of the flagged job only: avoid mixing jobs as a cause of modes.
  x<-v$elapsed_ms[v$job==cell$job]
  for(method in c('Sturges','FD')){hh<-hist(x,breaks=method,main=paste('Job sinalizado:',method),xlab='Latência (ms)',ylab='Contagem',col='grey85',border='grey40');rug(x,col='grey20');bins[[length(bins)+1]]<-cbind(cell[c('node','job','bytes','host_memory','direction','k')],method=method,bins=length(hh$counts))}
  mtext(paste(node,'B=',cell$bytes,cell$host_memory,cell$direction,'K=',cell$k,'; seleção pós-piloto'),outer=TRUE)
 }
 dev.off()
}
write.csv(do.call(rbind,selected),file.path(out,'selected-anomaly-cases.csv'),row.names=FALSE)
write.csv(do.call(rbind,bins),file.path(out,'histogram-sensitivity.csv'),row.names=FALSE)
writeLines(c('Exploratory descriptive flags only: CV>.1, |lag1|>.5, early/late median change>.1 are not tests or exclusion rules.',
 'Jobs are analysed separately per physical node. J1 does not estimate between-job precision. J3 conditional t intervals require assumptions not demonstrated by this output.',
 'Residual plots inspect heteroscedasticity, skewness and error structure; no p-value selection or claim of normality/independence.',
 'Post-hoc cases are selected from all series by maximum CV, |lag1| and early/late difference; selection is recorded. Histograms never combine jobs.',
 'Clock/NUMA/thermal causes require aligned evidence or prospective intervention. No observations removed.'),file.path(out,'LIMITATIONS.txt'))
capture.output(sessionInfo(),file=file.path(out,'R-session.txt'));print(ps);print(summary)
