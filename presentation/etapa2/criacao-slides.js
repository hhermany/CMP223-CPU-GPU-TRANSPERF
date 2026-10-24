
await artifactSession.run(async ({ presentation, session }) => {
 if(presentation.slides.items.length) throw new Error('Deck already contains slides; inspect before rebuilding');
 const dark='#102A43', muted='#486581', teal='#087E8B', orange='#C96428';
 const text=(s,content,x,y,w,h,size=28,bold=false,color=dark)=>{const sh=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});sh.text=content;sh.text.style={fontFamily:'Arial',fontSize:size,bold,color};return sh;};
 const slide=(title,body,note)=>{const s=presentation.slides.add({width:1280,height:720});s.background.fill='#FFFFFF';text(s,title,66,46,1140,100,44,true);if(body)body.forEach((v,i)=>text(s,v,76,190+i*126,1110,108,29));text(s,'CMP223 · Etapa 2 · Resultados preliminares · 23/10/2026',72,671,1080,28,18,false,muted);text(s,String(presentation.slides.items.length),1190,671,40,28,18,false,muted);s.speakerNotes.text=note;return s;};
 let s=slide('Transferências RAM–GPU',null,'Abertura sugerida: vou mostrar o progresso e como validei o método, sem apresentar pilotos como resultados finais. Fonte: proposta entregue, proposal/etapa1/CMP223-Etapa1-Proposta-ACM2_14.pdf; Projeto.pdf seção3.');
 text(s,'Progresso e validação dos métodos',76,200,1100,90,48,true,teal);text(s,'Henrique Hermany · Grupo H',76,360,1100,58,32);text(s,'Análise de Desempenho de Sistemas Computacionais',76,430,1100,58,28,false,muted);
 slide('Pergunta e objeto do estudo',[
 'Como o volume, a memória host e o fracionamento afetam o custo H2D?',
 'D2H permite observar assimetrias do caminho.',
 'Microbenchmark CUDA/HIP: cópias bloqueantes, sem kernels na janela.'
 ],'Fala: o objeto é o serviço de transferência, não uma aplicação completa. H2D é o foco da Etapa1; D2H é complementar. Não atribuir diferenças entre hosts apenas à GPU. Fonte: PDF Etapa1 seções1–2; manuscript/etapa2-parcial.md.');
 slide('Desenho experimental',[
 'B: 10 volumes, de 1 KiB a 256 MiB · M: pageable ou pinned',
 'D: H2D ou D2H · K: 1, 4, 16 ou 64 chamadas',
 '160 condições; ordem conjunta randomizada e seed registrada'
 ],'Explicar: K divide o mesmo total B, não multiplica o volume. Cinco aquecimentos não fracionados por direção antes da condição; isso não reproduz K. Fonte: benchmark/gpu_transfer_benchmark.cu, loop warmup e condition_order; proposta seção4.');
 slide('Janela de medição',[
 'Fora: alocação, inicialização, aquecimento e sincronização prévia',
 'Dentro: K chamadas de cópia + sincronização final',
 'Banda efetiva = B / (T em ms × 10⁶), em GB/s decimais'
 ],'Mudança justificada: a proposta terminava no retorno da última chamada; completion-sync-v2 observa conclusão com sincronização final dentro da janela. Não misturar janelas. Relógio std::chrono::steady_clock. A banda inclui API, staging e espera; não mede apenas PCIe. Fonte: benchmark e manifest.fixed_condition.');
 slide('Ambientes observados no PCAD',[
 'Nove das onze famílias têm piloto validado.',
 'CUDA e HIP; coleta nativa em x86_64 e ARM.',
 'CPU, GPU, Bus ID, link e software registrados por execução.'
 ],'Cobertura: poti2,lunaris,cidia,saude,sirius,hype5,draco3,grace2,tupi4. Beagle/blaise aguardavam recursos em23/10. GRACE usa Neoverse-V2+L40S. Comparar sistemas completos; snapshots não provam estabilidade contínua. Fonte: manuscript/evidence/ambientes-provenance.json. Atualizar antes da apresentação.');
 const chart=(direction,values,note)=>{const t=slide(direction+' · efeito da memória host',null,note);text(t,'B = 256 MiB · K = 1 · média de ΣB/ΣT por job',76,150,1100,42,26,false,muted);t.charts.add('bar',{position:{left:100,top:212,width:1050,height:370},categories:['poti2','lunaris'],series:[{name:'pageable',values:values[0],fill:orange},{name:'pinned',values:values[1],fill:teal}],barOptions:{direction:'column',grouping:'clustered',gapWidth:100},hasLegend:true,legend:{position:'bottom',textStyle:{fontSize:22}},yAxis:{title:'GB/s',min:0,max:30,majorUnit:10,numberFormatCode:'0',textStyle:{fontSize:22},majorGridlines:{fill:'#D9E2EC',width:1}},xAxis:{textStyle:{fontSize:24}},dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.00',textStyle:{fontSize:22}}});text(t,'3 jobs por plataforma · 30 repetições por condição em cada job',76,606,1120,46,23,false,muted);return t;};
 chart('H2D',[[14.7707,17.3456],[23.8888,27.5650]],'Fala: nesta condição selecionada, pinned apresentou banda maior. São médias de taxas ΣB/ΣT calculadas dentro de cada job e depois promediadas com peso igual. Não são média de B/T nem prova de melhoria em todas as condições. Não adicionar barras intrajob como incerteza entre jobs. Fonte: pilot-analysis/analysis/job-condition-summary.csv e between-job-summary.csv, B268435456,K1,H2D; J3,N30. Arredondamento visual a2casas.');
 chart('D2H',[[14.2788,17.5978],[26.1478,27.5235]],'D2H é comparação complementar. A magnitude varia por memória e plataforma; não há efeito universal de fabricante. Mesma agregação da figura H2D e mesma seleção de B/K. Fonte: pilot-analysis/analysis/job-condition-summary.csv e between-job-summary.csv, B268435456,K1,D2H; J3,N30.');
 slide('Anomalias: investigar antes de concluir',[
 'Histogramas dependem das classes; examinar sequência e ECDF.',
 '24 baterias compararam afinidade e observador periódico.',
 'Associação com a condição anterior não demonstra causa.'
 ],'Fala: alguns regimes motivaram diagnóstico, não exclusão de extremos. Três blocos por plataforma; terceiro lunaris em outra data. Primeira CPU permitida não significa NUMA próximo da GPU. Observador/trace permanecem fora da medição principal. Fonte: state-review/LIMITACOES.md; reproducibility/evidence-archives/review-state-20261018T181746Z.tar.gz.');
 slide('Repetições dentro e entre jobs',[
 'N: repetições de uma condição dentro do job.',
 'J: execuções separadas no mesmo nó e protocolo.',
 'Novos pilotos N=30/J=3 ampliam a evidência entre execuções.'
 ],'Fala: separar jobs não garante independência; verificar deriva e dependência. Planejamento atual usa média de latência por job, alvo individual5%/95%t, mas estimativa com3jobs é frágil. Não apresentar J28/21 como plano aprovado. Controlador832811 em cidia/saude/sirius; hype832816 encadeado. Fonte: docs/PROTOCOLO-E-PLANEJAMENTO-2026-10-23.md e planning/planning-latency.csv. Atualizar execução antes de apresentar.');
 slide('Reprodutibilidade em duas fases',[
 'Coleta: plano, fontes, inventário, comandos, stdout e stderr.',
 'Análise posterior: R, Tidyverse, ggplot2 e RMarkdown.',
 '12 tabelas e nove ambientes reconstruídos no Guix.'
 ],'Fala: benchmark nativo separado da análise. RuntimeGuix fixado por hashes e namespace privado; drivers/kernel/hardware externos. Pacotes por bateria e diário preservam falhas e proveniência. Rbase usado no complemento; principal usaTidyverse/ggplot2. Fonte: validações832815/832820 e arquivos de evidência. Reprodução da análise não equivale à repetição física.');
 slide('Dificuldades e limites atuais',[
 'Janela de tempo revisada; resultados antigos separados.',
 'Inventários antigos incompletos: limitação explícita, sem preencher por suposição.',
 'Cobertura e dimensionamento formal ainda em andamento.'
 ],'Dificuldades com Guix compartilhado tratadas por runtime isolado validado; não afirmar reparo administrativo do store. Três campanhas selecionadas possuem hash nativo/ldd no manifesto, conferidos em binários arquivados; seis antigas têm metadados menos completos. Múltiplas GPUs exigem associação por BusID. Fonte: software-evidence-v2/binary-audit.json e docs/REVISAO-CONSOLIDACAO-2026-10-23.md.');
 slide('Progresso e próximos passos',[
 'Método validado e resultados preliminares interpretáveis.',
 'Concluir pilotos replicados, precisão e cobertura; integrar novos resultados.',
 'Apoio de IA documentado; revisão e interpretação pelo autor antes da entrega.'
 ],'Fechar: Etapa2 demonstra progresso e validação; não precisa fingir análise final. IA: Codex/OpenAI auxiliou programação, organização, análise e redação, com autonomia autorizada por etapas; recebeu fontes, PDFs, logs e dados. Aceitação: validações automáticas, hashes, conferências independentes e revisão do autor ainda necessária. Não declarar revisão humana concluída. Fonte: Projeto.pdf seções3,5.3,6; manuscript/etapa2-parcial.md. Preparar respostas sobre B/T, sincronização final, N/J, NUMA e limites de causalidade.');
 nodeRepl.write({slideCount:presentation.slides.items.length});
}, {artifactType:'presentation'});

