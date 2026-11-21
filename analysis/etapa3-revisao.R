#!/usr/bin/env Rscript
# Revisão pós-aulas 16/18-11. Somente derivados; todos os pontos são preservados.
# Rscript --vanilla analysis/etapa3-revisao.R <dados preparados> <saída> [atlas: true/false]
suppressPackageStartupMessages({library(readr);library(dplyr);library(tidyr);library(ggplot2);library(jsonlite)})
source('analysis/etapa3-estatistica.R')
set.seed(22321) # Jitter e representacao deterministas; nao altera os dados medidos.
options(readr.num_threads=1)
a <- commandArgs(TRUE); stopifnot(length(a)>=2)
input <- a[1]; output <- a[2]; atlas <- length(a)<3 || tolower(a[3])=='true'
dir.create(output,recursive=TRUE,showWarnings=FALSE)
pre <- fromJSON(file.path(input,'preflight.json'))
stopifnot(pre$status=='TECHNICAL_INPUT_PASS_REQUIRES_SCIENTIFIC_REVIEW',pre$removed_observations==0)
d <- read_csv(file.path(input,'medias-por-job.csv'),show_col_types=FALSE)
raw <- read_csv(file.path(input,'observacoes.csv.gz'),show_col_types=FALSE)
stopifnot(nrow(d)==pre$job_condition_cells,nrow(raw)==pre$rows,
          !anyDuplicated(d[c('node','job','bytes','memory','direction','k')]),all(d$n==pre$N))
save_csv <- function(x,f) write_csv(x,file.path(output,f),na='')
hardware <- read_csv('manuscript/etapa3-formal/ambiente/ambiente-hosts.csv',show_col_types=FALSE)
hardware <- hardware |> mutate(gen=as.integer(sub('Gen([0-9]+).*','\\1',enlace)),
                               lanes=as.integer(sub('.*[×x]([0-9]+).*','\\1',enlace)))
stopifnot(!anyNA(hardware$gen),!anyNA(hardware$lanes),n_distinct(hardware$host)==11)
hardware <- hardware |> mutate(link_reference_GBps=case_when(gen==2~5*lanes*.8/8,gen==3~8*lanes*128/130/8,gen==4~16*lanes*128/130/8,TRUE~NA_real_)) |>
  arrange(link_reference_GBps,host) |> mutate(hardware_order=row_number(),
     order_basis='capacidade de referencia do enlace observado; empates por nome; nao e ranking global de hardware',
     controlled='B/M/D/K; janela; warmup; seed/ordem; politica CPU0; solicitacao Slurm',
     observed='CPU/GPU/BusID/runtime/kernel/topologia/enlace; snapshots, sem estabilidade continua garantida',
     not_controlled='driver/kernel/firmware/servicos/frequencia/temperatura durante cada copia')
hosts <- hardware$host
save_csv(hardware,'hardware-ordem-e-controles.csv')
as_host <- function(v) factor(v,levels=hosts)
keys <- c('node','bytes','memory','direction','k')
s <- d |> group_by(across(all_of(keys))) |> group_modify(~ic_media(.x$mean_ms)) |> ungroup()
stopifnot(nrow(s)==1760)
s <- s |> group_by(bytes,memory,direction,k) |> mutate(rank_descritivo=rank(mean_ms,ties.method='min')) |> ungroup()
save_csv(s,'sumarios-e-ranking-descritivo.csv')
q <- raw |> group_by(across(all_of(keys))) |>
  summarise(observations=n(),raw_mean_ms=mean(elapsed_ms),raw_median_ms=median(elapsed_ms),
            raw_sd_ms=sd(elapsed_ms),raw_cv=sd(elapsed_ms)/mean(elapsed_ms),
            p10=quantile(elapsed_ms,.1,type=7),q25=quantile(elapsed_ms,.25,type=7),
            q75=quantile(elapsed_ms,.75,type=7),p90=quantile(elapsed_ms,.9,type=7),
            SIQR_ms=IQR(elapsed_ms,type=7)/2,skew=assimetria_descritiva(elapsed_ms),
            tukey_flag_count=sum(elapsed_ms<q25-1.5*(q75-q25)|elapsed_ms>q75+1.5*(q75-q25)),
            .groups='drop')
temporal <- d |> arrange(node,bytes,memory,direction,k,started_utc,index) |>
  group_by(across(all_of(keys))) |>
  summarise(lag1_jobs=lag1_descritivo(mean_ms),
            last_first_ratio=mean(tail(mean_ms,ceiling(n()/2)))/mean(head(mean_ms,floor(n()/2))),
            .groups='drop')
qc <- s |> left_join(q,by=keys) |> left_join(temporal,by=keys) |>
  mutate(flag_precision=(hi_ms-lo_ms)/2/mean_ms>.05,
         flag_dependency=!is.na(lag1_jobs)&abs(lag1_jobs)>.3,
         flag_drift=abs(last_first_ratio-1)>.05,
         action=if_else(flag_precision|flag_dependency|flag_drift,'REVIEW_KEEP_ALL_DATA','KEEP_REVIEW_DISTRIBUTION'),
         limits='flags descritivos exploratorios; nao sao testes nem motivos de exclusao; nenhum modo atribuido automaticamente')
save_csv(qc,'diagnosticos-todas-1760-condicoes.csv')
save_csv(d,'dispersao-dentro-dos-70720-jobs-condicoes.csv')

# Bloqueio real: dentro do mesmo job, observar A e B no mesmo contexto de alocação.
pair_keys <- c('node','job','bytes','direction','k')
wm <- d |> select(all_of(pair_keys),memory,mean_ms) |> pivot_wider(names_from=memory,values_from=mean_ms)
stopifnot(nrow(wm)==nrow(d)/2,!anyNA(wm$pageable),!anyNA(wm$pinned))
mem <- wm |> group_by(node,bytes,direction,k) |> group_modify(~ic_diferenca_pareada(.x$pinned,.x$pageable)) |> ungroup() |>
  mutate(p_holm=p.adjust(p,'holm'),definition='Diff = pageable - pinned; positivo favorece pinned',
         block='job no mesmo host; ordem das condicoes randomizada; nao remove historia/deriva',family=paste0('Holm global das ',n(),' comparacoes de memoria'))
save_csv(mem,'memoria-diferencas-bloqueadas.csv')
wk <- d |> select(node,job,bytes,memory,direction,k,mean_ms) |> mutate(k=paste0('k',k)) |> pivot_wider(names_from=k,values_from=mean_ms)
kk <- bind_rows(lapply(c(4,16,64),function(level) wk |> group_by(node,bytes,memory,direction) |>
  group_modify(~ic_diferenca_pareada(.x$k1,.x[[paste0('k',level)]])) |> ungroup() |> mutate(k=level))) |>
  mutate(p_holm=p.adjust(p,'holm'),definition='Diff = tempo K - tempo K1; mesmo volume total B',block='job no mesmo host',family=paste0('Holm global das ',n(),' comparacoes de K'))
save_csv(kk,'fracionamento-diferencas-bloqueadas.csv')
wd <- d |> select(node,job,bytes,memory,direction,k,mean_ms) |> pivot_wider(names_from=direction,values_from=mean_ms)
direction <- wd |> group_by(node,bytes,memory,k) |> group_modify(~ic_diferenca_pareada(.x$H2D,.x$D2H)) |> ungroup() |>
  mutate(p_holm=p.adjust(p,'holm'),definition='Diff = D2H - H2D',block='job no mesmo host',family=paste0('Holm global das ',n(),' comparacoes de direcao'))
save_csv(direction,'direcao-diferencas-bloqueadas.csv')

# Hosts distintos NÃO compartilham um bloco demonstrado. Welch; J desigual é preservado.
cross <- d |> group_by(bytes,memory,direction,k) |> group_modify(function(g,key){
  pairs <- combn(hosts,2,simplify=FALSE)
  bind_rows(lapply(pairs,function(ab){
    z <- ic_diferenca_welch(g$mean_ms[g$node==ab[1]],g$mean_ms[g$node==ab[2]])
    cbind(host_A=ab[1],host_B=ab[2],z)
  }))
}) |> ungroup() |> group_by(bytes,memory,direction,k) |> mutate(p_holm=p.adjust(p,'holm')) |> ungroup() |>
  mutate(definition='Diff = B - A; positivo favorece A',block='nenhum pareamento entre hosts',
         family='Holm de 55 pares dentro de cada condicao; exploratorio; sem controle global de 8800',
         conclusion=case_when(p_holm>=.05~'diferenca nao detectada; equivalencia nao demonstrada',diff_ms>0~'menor media em A',TRUE~'menor media em B'))
stopifnot(nrow(cross)==8800)
save_csv(cross,'hosts-contrastes-welch.csv')

theme_e3 <- theme_bw(base_size=11)+theme(panel.grid.minor=element_blank(),legend.position='bottom',axis.text.x=element_text(angle=45,hjust=1))
label_size <- function(b) ifelse(b<1048576,paste(b/1024,'KiB'),paste(b/1048576,'MiB'))
save_plot <- function(p,name,w=13,h=8){ggsave(file.path(output,paste0(name,'.png')),p,width=w,height=h,dpi=160,bg='white');ggsave(file.path(output,paste0(name,'.pdf')),p,width=w,height=h,device=cairo_pdf)}
for(regime in c('pequenas','grandes')) {
  sizes <- if(regime=='pequenas') c(1024,65536) else c(1048576,268435456)
  multiplier <- if(regime=='pequenas') 1000 else 1
  unit <- if(regime=='pequenas') 'us' else 'ms'
  dd <- d |> filter(k==1,direction=='H2D',bytes %in% sizes) |> mutate(node=as_host(node),size=factor(label_size(bytes),levels=label_size(sizes)),y=mean_ms*multiplier)
  ss <- s |> filter(k==1,direction=='H2D',bytes %in% sizes) |> mutate(node=as_host(node),size=factor(label_size(bytes),levels=label_size(sizes)))
  p <- ggplot(dd,aes(node,y))+geom_jitter(width=.12,height=0,alpha=.28,size=.7,color='#566575')+
    geom_errorbar(data=ss,aes(y=mean_ms*multiplier,ymin=lo_ms*multiplier,ymax=hi_ms*multiplier),width=.18,color='#A92735')+
    geom_point(data=ss,aes(y=mean_ms*multiplier),color='#A92735',size=2)+
    facet_grid(size~memory,scales='free_y')+scale_y_continuous(limits=c(0,NA),expand=expansion(mult=c(0,.08)))+
    labs(title='O tempo depende do host e do tamanho da copia',subtitle='H2D, K=1. Cinza: media de cada job; vermelho: media e IC95% t entre jobs.',x='Hosts em ordem de capacidade do enlace observado (empates por nome)',y=paste('Tempo (',unit,')',sep=''),caption='Todas as observacoes mantidas. IC individual; nao e desvio padrao. Comparacao entre sistemas completos.')+theme_e3
  save_plot(p,paste0('tempos-absolutos-',regime))
  bp <- ggplot(dd,aes(node,y))+geom_boxplot(width=.55,outlier.shape=NA,fill='#E5E9EE')+
    geom_jitter(width=.1,height=0,size=.6,alpha=.35)+facet_grid(size~memory,scales='free_y')+scale_y_continuous(limits=c(0,NA),expand=expansion(mult=c(0,.08)))+
    labs(title='Distribuicao das medias de job: boxplot acompanhado dos pontos',subtitle='Nao substitui histograma; mediana/IQR descrevem dispersao, nao IC da media.',x='Hosts em ordem fixa de enlace',y=paste('Tempo (',unit,')',sep=''),caption='Bigodes Tukey 1,5 IQR; pontos extremos visiveis no jitter e preservados. Forma deve ser lida no atlas.')+theme_e3
  save_plot(bp,paste0('boxplots-jobs-',regime))
}

# Demonstração da aula: alternativas e diferença bloqueada na mesma unidade absoluta.
blocked_plot <- wm |> filter(node %in% c('poti2','grace2','lunaris'),bytes %in% c(1024,268435456),direction=='H2D',k==1) |>
  transmute(node,job,bytes,Pinned=pinned,Pageable=pageable,Diff=pageable-pinned) |>
  pivot_longer(c(Pinned,Pageable,Diff),names_to='alternative',values_to='time_ms') |>
  mutate(alternative=factor(alternative,levels=c('Pinned','Pageable','Diff')),panel=paste(node,label_size(bytes)))
blocked_summary <- blocked_plot |> group_by(panel,alternative) |> group_modify(~ic_media(.x$time_ms)) |> ungroup()
p <- ggplot(blocked_plot,aes(alternative,time_ms))+geom_hline(yintercept=0,color='gray45')+
  geom_jitter(width=.1,height=0,alpha=.3,size=.8)+
  geom_errorbar(data=blocked_summary,aes(y=mean_ms,ymin=lo_ms,ymax=hi_ms),width=.2,color='#A92735')+
  geom_point(data=blocked_summary,aes(y=mean_ms),color='#A92735',size=2)+facet_wrap(~panel,scales='free_y',ncol=3)+
  labs(title='Blocking: comparar pageable e pinned pelo mesmo job',subtitle='Diff = pageable - pinned (ms). IC contendo zero: diferenca nao detectada, nao prova de igualdade.',x=NULL,y='Tempo ou diferenca (ms)',caption='Recortes exploratorios para demonstrar o metodo. Os contrastes completos e p-Holm estao no CSV.')+theme_e3
save_plot(p,'blocking-memoria',13,8)

# Diagnóstico dirigido a todos os hosts: caso de maior COV bruto por host, regra explícita pós-observação.
chosen <- qc |> group_by(node) |> slice_max(raw_cv,n=1,with_ties=FALSE) |> ungroup() |> mutate(selection='maior COV bruto por host, exploratorio pos-coleta')
known_case <- qc |> filter(node=='lunaris',bytes==262144,memory=='pageable',direction=='D2H',k==1) |>
  mutate(selection='caso historico documentado do job 833832; selecao exploratoria explicita')
chosen <- bind_rows(chosen,known_case) |> distinct(across(all_of(keys)),.keep_all=TRUE)
save_csv(chosen,'casos-selecionados-diagnostico.csv')
histogram_meta <- list()
pdf(file.path(output,'diagnosticos-por-host.pdf'),width=13,height=8,onefile=TRUE)
for(i in seq_len(nrow(chosen))){
  z <- chosen[i,]; rr <- raw |> semi_join(z,by=keys) |> arrange(started_utc,index,repetition)
  jj <- d |> semi_join(z,by=keys) |> arrange(started_utc,index)
  v <- rr$elapsed_ms; jv <- jj$mean_ms
  # Vista completa e zoom declarado. O zoom nao altera a coorte nem as estatisticas.
  limits <- unname(quantile(v,c(.005,.995),type=7)); core <- v[v>=limits[1]&v<=limits[2]]
  fd <- 2*IQR(core,type=7)/length(core)^(1/3)
  if(!is.finite(fd)||fd<=0) fd <- diff(limits)/10
  nb <- min(60,max(5,ceiling(diff(limits)/fd)))
  breaks <- seq(min(v),max(v)+.Machine$double.eps,length.out=61)
  focus_breaks <- sort(unique(c(min(v),seq(limits[1],limits[2],length.out=nb+1),max(v))))
  below <- sum(v<limits[1]); above <- sum(v>limits[2])
  histogram_meta[[i]] <- data.frame(node=z$node,bytes=z$bytes,memory=z$memory,direction=z$direction,k=z$k,
    observations=length(v),zoom_lower_ms=limits[1],zoom_upper_ms=limits[2],below_zoom=below,above_zoom=above,
    zoom_classes=nb,zoom_classwidth_ms=diff(limits)/nb,zoom_rule='quantis 0.5-99.5%; FD no centro com 5-60 classes; vista completa preservada')
  par(mfrow=c(2,3),mar=c(4,4,3,1),oma=c(0,0,3,0))
  hist(v,breaks=breaks,probability=TRUE,col='#D9E0E8',border='gray40',main='Vista completa: 60 classes',xlab='Tempo (ms)',ylab='Densidade (1/ms)')
  hist(v,breaks=focus_breaks,probability=TRUE,xlim=limits,col='#D9E0E8',border='gray40',main=paste('Zoom FD:',nb,'classes; caudas',below,'+',above),xlab='Tempo (ms), quantis 0,5%-99,5%',ylab='Densidade (1/ms)')
  plot(ecdf(v),main='ECDF: todas as repeticoes',xlab='Tempo (ms)',ylab='Probabilidade acumulada')
  plot(seq_along(v),v,pch=16,cex=.35,xlab='Ordem: inicio do job, repeticao',ylab='Tempo (ms)',main='Sequencia das repeticoes')
  plot(seq_along(jv),jv,type='b',pch=16,xlab='Job em ordem cronologica',ylab='Media do job (ms)',main='Sequencia entre jobs')
  if(length(jv)>2)plot(head(jv,-1),tail(jv,-1),pch=16,xlab='Media job i (ms)',ylab='Media job i+1 (ms)',main='Lag entre jobs') else plot.new()
  mtext(paste(z$node,label_size(z$bytes),z$memory,z$direction,paste0('K=',z$k),'| COV bruto=',round(z$raw_cv,3),'| sem exclusoes'),outer=TRUE,font=2)
}
dev.off()
save_csv(bind_rows(histogram_meta),'classes-e-janelas-histogramas.csv')
pdf(file.path(output,'histogramas-sensibilidade-zoom.pdf'),width=11,height=5,onefile=TRUE)
for(i in seq_len(nrow(chosen))){
  z <- chosen[i,]; v <- (raw |> semi_join(z,by=keys))$elapsed_ms
  hm <- histogram_meta[[i]]; lim <- c(hm$zoom_lower_ms,hm$zoom_upper_ms)
  par(mfrow=c(1,2),mar=c(4,4,3,1),oma=c(0,0,3,0))
  for(nb2 in c(hm$zoom_classes,max(3,ceiling(hm$zoom_classes/2)))){
    br <- sort(unique(c(min(v),seq(lim[1],lim[2],length.out=nb2+1),max(v))))
    hist(v,breaks=br,probability=TRUE,xlim=lim,col='#D9E0E8',border='gray40',
         main=paste(nb2,'classes; largura',signif(diff(lim)/nb2,3),'ms'),
         xlab='Tempo (ms); mesma janela de zoom',ylab='Densidade (1/ms)')
  }
  mtext(paste(z$node,label_size(z$bytes),z$memory,z$direction,paste0('K=',z$k),
       '| fora do zoom:',hm$below_zoom,'+',hm$above_zoom,'de',length(v),'(mantidos na analise)'),outer=TRUE,font=2,cex=.9)
}
dev.off()
pdf(file.path(output,'qq-medias-de-job.pdf'),width=13,height=8,onefile=TRUE)
par(mfrow=c(3,4),mar=c(4,4,3,1))
for(i in seq_len(nrow(chosen))){
  z <- chosen[i,]; jj <- d |> semi_join(z,by=keys) |> arrange(started_utc,index)
  qqnorm(jj$mean_ms,pch=16,cex=.6,main=paste(z$node,label_size(z$bytes),z$memory,z$direction),ylab='Media do job (ms)',xlab='Quantil normal teorico')
  qqline(jj$mean_ms,col='#A92735')
}
dev.off()

if(atlas){
  pdf(file.path(output,'atlas-distribuicoes-160-condicoes.pdf'),width=13,height=8,onefile=TRUE)
  conditions <- raw |> distinct(bytes,memory,direction,k) |> arrange(bytes,memory,direction,k)
  for(i in seq_len(nrow(conditions))){
    z <- conditions[i,]; dd <- raw |> semi_join(z,by=c('bytes','memory','direction','k')) |> mutate(node=as_host(node))
    pp <- ggplot(dd,aes(elapsed_ms))+geom_histogram(aes(y=after_stat(density)),bins=30,fill='#CFD8E2',color='gray40',linewidth=.2)+
      facet_wrap(~node,scales='free',ncol=4)+labs(title=paste(label_size(z$bytes),z$memory,z$direction,paste0('K=',z$k)),
      subtitle='Todas as repeticoes, agrupadas por host. Mistura entre jobs e descritiva; inferencia usa jobs.',x='Tempo (ms)',y='Densidade (1/ms)',caption='30 classes por painel; sem exclusoes ou truncamento. Nao classificar modos sem sensibilidade de largura e sequencia.')+theme_e3
    print(pp)
  }
  dev.off()
}
counts <- list(input_rows=nrow(raw),jobs=n_distinct(d$job),job_condition_rows=nrow(d),conditions=nrow(s),host_contrasts=nrow(cross),paired_memory=nrow(mem),paired_k=nrow(kk),paired_direction=nrow(direction),technical_rejections=0,removed_points=0,jitter_seed=22321,diagnostic_cases=nrow(chosen),precision_flags=sum(qc$flag_precision),dependency_flags=sum(qc$flag_dependency),drift_flags=sum(qc$flag_drift),distribution_review='REQUIRED_HUMAN_REVIEW_NOT_AUTOMATICALLY_APPROVED',hardware_order=hosts,atlas=atlas)
write_json(counts,file.path(output,'resumo-execucao.json'),auto_unbox=TRUE,pretty=TRUE)
capture.output(sessionInfo(),file=file.path(output,'R-session.txt'))
cat(toJSON(counts,auto_unbox=TRUE,pretty=TRUE),'\n')
