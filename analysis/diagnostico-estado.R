a<-commandArgs(TRUE); stopifnot(length(a)==2)
idx<-read.csv(a[1],stringsAsFactors=FALSE); out<-a[2]
dir.create(out,recursive=TRUE,showWarnings=FALSE)
d<-do.call(rbind,lapply(seq_len(nrow(idx)),function(i){
 z<-read.csv(file.path(dirname(normalizePath(a[1])),idx$campaign[i],'transfer.csv'))
 z<-z[order(z$repetition,z$condition_order),]
 for(v in c('bytes','host_memory','direction','k'))z[[paste0('previous_',v)]]<-c(NA,head(z[[v]],-1))
 for(v in c('node','block','bind','sample'))z[[v]]<-idx[[v]][i]
 z
}))
stopifnot(nrow(d)==nrow(idx)*32*60,all(d$elapsed_ms>0))
d$log_ms<-log(d$elapsed_ms)
j<-aggregate(log_ms~node+block+bind+sample+bytes+host_memory+direction+k,d,mean)
write.csv(j,file.path(out,'job-means-log-ms.csv'),row.names=FALSE)
g<-split(j,interaction(j$node,j$bytes,j$host_memory,j$direction,j$k,drop=TRUE))
effects<-do.call(rbind,lapply(g,function(z){
 res<-list()
 for(effect in c('binding_unobserved','observer_unbound','observer_bound','binding_observed')){
  dif<-sapply(sort(unique(z$block)),function(b){
    w<-z[z$block==b,]
    val<-function(bind,sample)w$log_ms[w$bind==bind & w$sample==sample]
    switch(effect,binding_unobserved=val(1,0)-val(0,0),observer_unbound=val(0,1)-val(0,0),
      observer_bound=val(1,1)-val(1,0),binding_observed=val(1,1)-val(0,1))
  })
  nb<-length(dif); stopifnot(nb>=2,all(is.finite(dif)))
  m<-mean(dif); h<-qt(.975,nb-1)*sd(dif)/sqrt(nb)
  res[[effect]]<-data.frame(z[1,c('node','bytes','host_memory','direction','k')],effect=effect,
       blocks=nb,percent=100*expm1(m),lower=100*expm1(m-h),upper=100*expm1(m+h))
 }
 do.call(rbind,res)
}))
write.csv(effects,file.path(out,'paired-effects-exploratory.csv'),row.names=FALSE)
g<-split(d,interaction(d$node,d$block,d$bind,d$sample,d$bytes,d$host_memory,d$direction,d$k,drop=TRUE))
temporal<-do.call(rbind,lapply(g,function(z){
 z<-z[order(z$repetition),]; x<-z$log_ms
 data.frame(z[1,c('node','block','bind','sample','bytes','host_memory','direction','k')],
 lag1=if(sd(x)>0)cor(head(x,-1),tail(x,-1)) else NA_real_,
 late_early_ratio=exp(median(tail(x,30))-median(head(x,30))))
}))
write.csv(temporal,file.path(out,'temporal.csv'),row.names=FALSE)
targets<-d[(d$node=='poti2' & d$bytes==65536 & d$k==1 | d$node=='lunaris' & d$bytes==268435456 & d$k==4) & d$host_memory=='pageable' & d$direction=='D2H',]
write.csv(targets,file.path(out,'anomaly-data-with-predecessor.csv'),row.names=FALSE)
carry<-list(); cv<-list()
for(node in unique(targets$node)){
 z<-targets[targets$node==node & !is.na(targets$previous_bytes),]
 for(b in unique(z$block)) for(bind in 0:1)for(sample in 0:1){
  w<-z[z$block==b & z$bind==bind & z$sample==sample,]
  f<-lm(log_ms~factor(previous_bytes),data=w)
  for(pb in unique(w$previous_bytes)){
   v<-w[w$previous_bytes==pb,]
   carry[[length(carry)+1]]<-data.frame(node=node,block=b,bind=bind,sample=sample,previous_bytes=pb,
       n=nrow(v),mean_ms=mean(v$elapsed_ms),median_ms=median(v$elapsed_ms),
       descriptive_R2_log=summary(f)$r.squared)
  }
 }
 # Hold out the entire seed/block, including all four arms, to avoid matching
 # the identical random schedule across arms in training and test.
 for(b in unique(z$block))for(type in c('constant','previous_size')){
  train<-z[z$block!=b,];test<-z[z$block==b,]
  f<-lm(if(type=='constant')log_ms~1 else log_ms~factor(previous_bytes),data=train)
  pred<-predict(f,newdata=test)
  cv[[length(cv)+1]]<-data.frame(node=node,model=type,heldout_block=b,
      rows=nrow(test),RMSE_log=sqrt(mean((pred-test$log_ms)^2)),
      median_absolute_relative_error=median(abs(exp(pred-test$log_ms)-1)))
 }
}
write.csv(do.call(rbind,carry),file.path(out,'previous-size-association.csv'),row.names=FALSE)
write.csv(do.call(rbind,cv),file.path(out,'previous-size-heldout-block.csv'),row.names=FALSE)
pdf(file.path(out,'anomaly-sequences.pdf'),width=11,height=8)
cols<-c('#0072B2','#D55E00','#009E73','#CC79A7')
for(node in c('poti2','lunaris')){
 b<-if(node=='poti2')65536 else 268435456; kk<-if(node=='poti2')1 else 4
 z<-d[d$node==node & d$bytes==b & d$k==kk & d$host_memory=='pageable' & d$direction=='D2H',]
 par(mfrow=c(3,2),mar=c(4,4,3,1))
 for(block in 1:3){
  v<-z[z$block==block,]; if(!nrow(v))next; arms<-interaction(v$bind,v$sample)
  plot(range(v$repetition),range(v$elapsed_ms),type='n',xlab='Repetição',ylab='Latência (ms)',main=paste(node,'B',b,'K',kk,'bloco',block))
  for(i in seq_along(levels(arms))){w<-v[arms==levels(arms)[i],];w<-w[order(w$repetition),];lines(w$repetition,w$elapsed_ms,col=cols[i],lty=i);points(w$repetition,w$elapsed_ms,col=cols[i],pch=i,cex=.4)}
  legend('topright',legend=c('CPU livre / sem observador','CPU fixa / sem observador','CPU livre / observador','CPU fixa / observador'),col=cols,lty=1:4,pch=1:4,cex=.55,bty='n')
  plot(range(v$elapsed_ms),c(0,1),type='n',xlab='Latência (ms)',ylab='Fração acumulada',main='ECDF por braço; mesma escala no bloco')
  for(i in seq_along(levels(arms)))lines(ecdf(v$elapsed_ms[arms==levels(arms)[i]]),col=cols[i],lty=i,verticals=TRUE,do.points=FALSE)
 }
}
dev.off()
capture.output(sessionInfo(),file=file.path(out,'R-session.txt'))
writeLines(c('# Diagnóstico exploratório de estado',
 paste(nrow(idx),'baterias de 24 planejadas, 32 condições, 60 repetições; consultar blocos por plataforma no índice. Quatro braços CPU livre/fixa × observador desligado/ligado.'),
 'Efeito positivo indica maior latência. IC95% t das diferenças log entre jobs por condição, df=blocos-1: largos, individuais e sem correção de multiplicidade.',
 'Dois ou três blocos não garantem independência nem equivalência. Bloco3 lunaris, quando disponível, é de outra data por interrupção do controlador.',
 'Fixar primeira CPU permitida não é pinning NUMA próximo da GPU; não confundir as políticas.',
 'Amostras de estado não têm ligação temporal exata com cada linha CSV; sensores misturados não estabelecem causa térmica.',
 'Previous_size refere-se à condição medida anterior na ordem registrada; há alocação/aquecimento/validação entre medidas. Não equivale à última operação GPU nem prova causalidade de cache/alocador.',
 'Associação com predecessor é exploração pós-piloto; validação retém bloco/seed completo, sem compartilhar a mesma ordem entre treino e teste. Não aumentar N para esconder multimodalidade.',
 'Não remover extremos; não ajustar N pela significância. Resultados não são campanha formal.'),file.path(out,'LIMITACOES.md'))
