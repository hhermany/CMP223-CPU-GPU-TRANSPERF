a<-commandArgs(TRUE);stopifnot(length(a)==3)
rmarkdown::render(a[1],output_file='caderno.html',output_dir=a[3],intermediates_dir=a[3],params=list(campaign=a[2],output=a[3]),quiet=TRUE)
