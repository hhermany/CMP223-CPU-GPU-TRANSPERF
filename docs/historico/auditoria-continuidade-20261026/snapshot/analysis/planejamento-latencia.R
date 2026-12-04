# Planejamento exploratório por média de latência por job; não aprova coleta formal.
a<-commandArgs(TRUE);stopifnot(length(a)==2)
d<-read.csv(a[1],stringsAsFactors=FALSE);out<-a[2];stopifnot(!dir.exists(out));dir.create(out,recursive=TRUE)
stopifnot(all(d$mean_ms>0),all(d$n==30),!anyDuplicated(d[c('node','job','bytes','host_memory','direction','k')]))
needed<-function(cv,target=.05){v<-2:10000;hit<-which(qt(.975,v-1)*cv*sqrt(1.2)/sqrt(v)<=target);if(length(hit))v[hit[1]] else NA_integer_}
g<-split(d,interaction(d[c('node','bytes','host_memory','direction','k')],drop=TRUE))
r<-do.call(rbind,lapply(g,function(z){x<-z$mean_ms;J<-length(x);stopifnot(J>=3);cv<-sd(x)/mean(x);uppercv<-cv*sqrt((J-1)/qchisq(.05,J-1));cbind(z[1,c('node','bytes','host_memory','direction','k')],pilot_jobs=J,mean_ms=mean(x),cv_jobs=cv,conditional_relative_halfwidth=qt(.975,J-1)*cv/sqrt(J),projected_J=needed(cv),projected_J_sigma_upper_sensitivity=needed(uppercv))}))
write.csv(r,file.path(out,'planning-latency.csv'),row.names=FALSE)
s<-do.call(rbind,lapply(split(r,r$node),function(z)data.frame(node=z$node[1],conditions=nrow(z),median_projected_J=median(z$projected_J),max_projected_J=max(z$projected_J),max_sigma_upper_sensitivity=max(z$projected_J_sigma_upper_sensitivity))))
write.csv(s,file.path(out,'planning-summary.csv'),row.names=FALSE)
writeLines(c('EXPLORATORY_NOT_APPROVED','Target: arithmetic mean elapsed_ms within job, equal weight between jobs.','Individual 95% t interval; relative halfwidth5%; variance inflation1.2.','J calculation plugs pilot CV into prospective t formula; not power, assurance, simultaneous coverage or stopping rule.','Upper-sigma sensitivity assumes independent normal job means; denominator mean uncertainty ignored. With J3 it is a warning about weak planning, not a guaranteed upper bound on J.','Temporal dependence and platform/protocol changes require review. N30 fixed here; this calculation does not establish N optimal.','No outlier removal; max across all160conditions reported without selective dropping.'),file.path(out,'LIMITATIONS.txt'))
capture.output(sessionInfo(),file=file.path(out,'R-session.txt'));print(s)
