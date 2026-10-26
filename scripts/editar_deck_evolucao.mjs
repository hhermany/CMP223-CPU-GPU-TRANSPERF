// Edit the existing native deck; preserve its charts, tables, theme and sources.
import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {FileBlob,PresentationFile} from '@oai/artifact-tool';
const root=path.resolve(process.argv[2]||'.');
const modules='/Users/hhermany/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
process.env.RUNTIME_NODE_MODULES ||= modules;
const skill='/Users/hhermany/.codex/plugins/cache/openai-primary-runtime/presentations/26.1020.11618/skills/presentations';
const python='/Users/hhermany/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3';
const build=path.join(root,'.work/deck-etapa2-fundamentado');await fs.mkdir(build,{recursive:true});
const source=path.join(root,'presentation/etapa2/CMP223-Etapa2-Parcial-revisada.pptx');
const deck=await PresentationFile.importPptx(await FileBlob.load(source));
const original=[...deck.slides.items];
const data=JSON.parse(await fs.readFile(path.join(root,'manuscript/balanco-etapas-20261026/deck-data.json'),'utf8'));
const scope=JSON.parse(await fs.readFile(path.join(root,'workflow/escopo-etapa2.json'),'utf8'));
const progress=JSON.parse(await fs.readFile(path.join(root,'presentation/etapa2/estado-campanhas-v3-do-deck.json'),'utf8'));
const wallBudget=JSON.parse(await fs.readFile(path.join(root,'workflow/janelas-v3-20261026.json'),'utf8'));
const basisData=JSON.parse(await fs.readFile(path.join(root,'manuscript/fundamentacao-20261026/fundamentacao.json'),'utf8'));
const before=await deck.inspect({kind:'textbox,table,chart,notes',maxChars:100000});
await fs.writeFile(path.join(build,'before.json'),JSON.stringify(before,null,2));
const FONT='Arial',ink='#142C46';
function text(sl,value,x,y,w,h,size=26,bold=false,color=ink){
 const o=sl.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 o.text=value;o.text.style={typeface:FONT,fontSize:size,bold,color};return o;
}
function slide(title,subtitle,notes=''){
 const s=deck.slides.add();s.background.fill='#FFFFFF';
 text(s,title,55,35,1160,70,40,true);text(s,subtitle,57,108,1160,55,23,false,'#455467');
 text(s,'CMP223 · Henrique Hermany · Etapa 2',55,679,1000,24,15,false,'#657387');
 text(s,'0',1170,679,45,24,15);
 s.speakerNotes.text=notes+'\nFontes e contas: docs/FUNDAMENTACAO-AMOSTRAGEM.md; manuscript/fundamentacao-20261026/; docs/COMPARATIVO-ETAPAS-1-2-3.md. Uso de IA declarado na apresentação.';
 return s;
}
function table(s,values,widths,y=182,height=380,size=25){
 const t=s.tables.add({rows:values.length,columns:values[0].length,left:57,top:y,width:1160,height,values,columnWidths:widths});
 for(let r=0;r<values.length;r++)for(let c=0;c<values[0].length;c++){
  const cell=t.getCell(r,c);cell.fill=r===0?ink:r%2?'#F0F4F8':'#FFFFFF';
  cell.text.style={typeface:FONT,fontSize:size,bold:r===0,color:r===0?'#FFFFFF':ink};
 }
 t.cells.block({row:0,column:0,rowCount:values.length,columnCount:values[0].length}).assign({margins:{top:2,bottom:2,left:8,right:8}});
 t.borders.assign({fill:'#DDE4EC',width:.5,style:'solid'});return t;
}
function note(s,v){text(s,v,60,606,1150,62,20,false,'#455467');}
function replace(index,oldValue,newValue){
 const matches=before.records.filter(r=>r.kind==='textbox'&&r.slideIndex===index&&r.text===oldValue);
 if(matches.length!==1)throw new Error('Text anchor mismatch: '+oldValue.slice(0,80));
 deck.resolve(matches[0].id).text=newValue;
}

// The import preserves chart caches but omits their embedded source workbooks.
// Re-author these three charts from the complete preserved CSV-derived arrays;
// do not keep references to missing workbooks or fabricate original formulas.
const oldCharts=before.records.filter(r=>r.kind==='chart');
if(oldCharts.length!==3)throw new Error('Expected exactly three source charts');
deck.delete(oldCharts.map(r=>r.id));
const {applyPresentationChartFont}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
function chart(s,type,options){const c=s.charts.add(type,options);applyPresentationChartFont(c,{fontFamily:FONT});return c;}
function axis(title,max){return {title:{text:title,textStyle:{fontSize:18,fill:ink}},min:0,...(max!==undefined?{max}:{}),textStyle:{fontSize:17,fill:ink},numberFormatCode:'0.00',majorGridlines:{fill:'#E6EAF0',width:.5,style:'solid'}};}
const colors=['#0072B2','#D55E00','#555555','#AA3377'];
const rawseries=[];
for(const [i,[d,m]] of [['H2D','pageable'],['H2D','pinned'],['D2H','pageable'],['D2H','pinned']].entries()){
 const rows=data.raw_draco_256MiB_K1.filter(r=>r.direction===d&&r.host_memory===m).sort((a,b)=>Number(a.repetition)-Number(b.repetition));
 rawseries.push({name:d+' '+m,xValues:rows.map(r=>Number(r.repetition)),values:rows.map(r=>Number(r.elapsed_ms)),line:{fill:colors[i],width:1.5,style:'solid'},marker:{symbol:['circle','square','diamond','triangle'][i],size:4,fill:colors[i]}});
}
chart(original[3],'scatter',{position:{left:65,top:180,width:1140,height:410},series:rawseries,scatterOptions:{style:'lineWithMarkers'},hasLegend:true,legend:{position:'bottom',textStyle:{fontSize:18}},xAxis:{...axis('Repetição dentro do job',30),min:1,numberFormatCode:'0'},yAxis:{...axis('Latência até conclusão (ms)'),numberFormatCode:'0.0'}});
chart(original[4],'bar',{position:{left:65,top:180,width:760,height:410},categories:data.draco_sturges.map(r=>Number(r.left_ms).toFixed(3)+'–'+Number(r.right_ms).toFixed(3)),series:[{name:'Massa por classe',values:data.draco_sturges.map(r=>Number(Number(r.probability).toPrecision(15))),fill:'#0072B2'}],hasLegend:false,barOptions:{direction:'column',gapWidth:0},xAxis:{title:'Intervalo de latência (ms)',textStyle:{fontSize:17}},yAxis:axis('Probabilidade por classe',1)});
const precisionRows=data.precision.filter(r=>Number(r.jobs)===3).sort((a,b)=>a.node.localeCompare(b.node));
chart(original[6],'bar',{position:{left:65,top:175,width:1140,height:410},categories:precisionRows.map(r=>r.node),series:[{name:'Condições na meta',values:precisionRows.map(r=>Number(r.conditional_halfwidth_le_5pct)),fill:'#0072B2'}],hasLegend:false,barOptions:{direction:'column'},xAxis:{textStyle:{fontSize:22}},yAxis:{...axis('Condições com semi-amplitude ≤5%',160),numberFormatCode:'0'},dataLabels:{showValue:true,position:'outEnd',textStyle:{fontSize:20}}});

const exec=slide('Proposta e execução do experimento','Compromissos da Etapa 1 confrontados com evidências da Etapa 2',
 'PDF da proposta §§1–7 e PPTX slides1–9, preservados por hash. A tabela foi solicitada pelo autor; dividida em duas páginas para manter legibilidade. Fatores e onze plataformas já existiam na proposta.');
table(exec,[['Etapa 1 entregue','Situação na Etapa 2'],
 ['Transferências RAM↔GPU; foco H2D','Executado em CUDA/HIP; tempo de cópia em memória, sem kernel de aplicação'],
 ['Onze configurações, incluindo Draco e Sirius','Todas com cobertura técnica; onze configurações e nove modelos de GPU'],
 ['Volume, memória, direção e chamadas','Fatorial de 160 condições por plataforma executado; desenho preservado'],
 ['Tempo e banda efetiva','Implementados e conferidos; banda deriva do mesmo tempo medido']],[455,705],180,380,26);
note(exec,'Cobertura técnica demonstra execução do desenho; a precisão e a validação têm critérios próprios');

const validation=slide('Revisão das escolhas experimentais','O que a evidência exigiu revisar para preparar a entrega final',
 'Compromissos: Etapa1 PDF§4/4.1/5/7 e slides6–9. Resultados do balanco quantitativo e dos testesGPU identificados. Os 5760 são previsões, não novas medições.');
table(validation,[['Etapa 1 entregue','Situação na Etapa 2'],
 ['IC95%; semi-amplitude relativa ≤5%','Meta não atingida em todas as 160 condições; N/J em revisão'],
 ['Volume e chamadas quantitativos','5.760 previsões com jobs retidos; os dois modelos globais simples tiveram falhas'],
 ['Integridade e reprodutibilidade','Brutos preservados; análise reexecutada; verificador H2D testado com falhas reais injetadas']],[455,705],180,360,27);
note(validation,'A parcial apresenta resultados e revisão do método; não declara a campanha confirmatória concluída');

const changes=slide('Mudanças motivadas pelos testes','Emendas e esclarecimentos preservados no código e no relato');
table(changes,[['Tema','Decisão atual'],
 ['Janela','K chamadas + espera final pela conclusão da GPU'],
 ['Aquecimento','Cinco pares H2D/D2H de B inteiro; não repetem a divisão K medida'],
 ['Replicação','N dentro do job; J entre alocações, com contexto compartilhado identificado'],
 ['Dimensionamento','Dispersão e precisão por plataforma; 90/110 jobs não são regra científica'],
 ['Apresentação dos dados','Histogramas, ECDF, sequência e dispersão; extremos preservados nos CSVs']],[330,830],175,395,25);
note(changes,'Nova preparação v3 é identificada separadamente; os resultados históricos v2 permanecem preliminares');

const science=slide('Fundamento do número de jobs','Média de latência por condição; cada job recebe o mesmo peso',
 'Jain2017cap13slides9,34–35: https://www.cse.wustl.edu/~jain/cse567-17/ftp/k_13cs.pdf. Kalibera/Jones2013§§9.1–9.3: https://kar.kent.ac.uk/33611/45/p63-kaliber.pdf. Aplicação: médias por job; a fórmula depende de independência/estabilidade e adequação distributiva. Meta individual, não simultânea. Piloto dimensiona; campanha separada estima resultado final.');
const ex=basisData.worked_examples.find(r=>r.node==='cidia');
text(science,'h relativo = t(0,975; J−1) × s jobs / (√J × média jobs)',65,185,1140,60,31,true);
text(science,'Cidia v3 · 1 KiB / pageable / D2H / K1 · N30 / J3',65,265,1140,45,27,true);
table(science,[['Dado ou cálculo','Resultado'],
 ['Média / desvio das médias dos jobs','0,007400 ms / 0,000651 ms'],
 ['CV entre jobs / semi-amplitude atual','8,797% / 21,85%'],
 ['Menor J projetado, mantendo esse CV','15 jobs → 4,872%'],
 ['Sensibilidade à incerteza do piloto J3','323 jobs; não é orçamento recomendado']],[690,470],330,235,24);
note(science,'Jain, cap. 13; Kalibera/Jones, §9 · projeção pontual e sensibilidade não garantem precisão futura');

const counts=slide('Condições, observações e jobs','Cada número responde a uma pergunta diferente',
 'A grade160 vem da proposta. Uma repetição percorre todas160 condições em ordem sorteada. N30 produz4800janelas, mas só uma média/job/condição. J mede replicação no nível da alocação; datas/estabilidade/dependência precisam ser examinadas. A hipótese de independência não é consequência do ID Slurm.');
table(counts,[['Quantidade','Como é obtida','Finalidade'],
 ['160 condições','10 B × 2 M × 2 D × 4 K','Cobrir os fatores prometidos'],
 ['N30 / 4.800 janelas','30 observações em cada condição/job','Estimar a média interna e sua variação'],
 ['J alocações','J médias por condição, pesos iguais','Estimar variação entre execuções'],
 ['264 casos de falha/backend','Combinações de fatores e falhas','Validar o instrumento; fora dos tempos']],[300,455,405],180,355,25);
note(counts,'Os onze ambientes são analisados separadamente; a partição identifica a rota de alocação');

const pilot=slide('Dimensionamento do piloto e da campanha','Revisão de J8; a quantidade final depende da variância e do custo',
 'Kalibera/Jones2013§9.1 sugere20 inicialmente e30 se possível, sem regra universal. Projeto fixa tolerância de planejamento upper_sigma95/sample_sd<=1.4 sob normalidade individual: mínimo19, arredondado20. Fatores chi-square calculados viaNIST. N30 é inicial, não ótimo formal. Selecionar N pelo custo J(N)*(inicio+N*grade), diagnosticar dependência; fixar N/J/seeds antes da coleta final e excluir piloto dessa estimativa. Plano revisado ainda não implantado; loteJ8 existente preservado.');
table(pilot,[['Piloto de P jobs','Limite superior 95% de σ / desvio observado'],
 ['P3','4,42×'],['P8','1,80×'],['P20','1,37×; critério declarado ≤1,40×']],[400,760],175,245,26);
text(pilot,'Piloto revisto: 20 alocações × N30 × 160 condições\nDepois: escolher N/J pelo custo e precisão, antes da campanha\nJ20 não é uma declaração de suficiência da amostra final',65,460,1140,125,27,true);
note(pilot,'Kalibera/Jones, §9; NIST · tolerância 1,40 é escolha declarada do projeto; cálculo individual e condicional');

const estimates=slide('Projeções históricas por plataforma','J total com N30; cenário v2 que será recalculado no protocolo v3',
 'CV entre médias de3jobs, t prospectivo, pior160condições, variância×1.2. Não é regraJain ou garantia de precisão. Cinco plataformas sem projeção elegível nesta análise. Partição é rota de alocação; não constitui réplica. Dados:conditional-planning.csv e scopeJSON.');
const planMap=Object.fromEntries(data.planning.map(r=>[r.node,String(r.projected_J_all_conditions)]));
table(estimates,[['Plataforma / GPU','Projeção condicional de J total'],...scope.platforms.map(p=>[p.target_node+' / '+p.gpu_model,planMap[p.target_node]||'Ainda não estimável com segurança'])],[650,510],165,420,22);
note(estimates,'Apenas três jobs no cálculo; variância ×1,2 é sensibilidade escolhida. Não são jobs restantes');

const campaign=slide('Campanhas por host: execução e encerramento','O recurso disponível pode avançar sem esperar as outras plataformas',
 'Estado Slurm datado em workflow/estado-campanhas-v3.json. O lote v3 é calibração finita J8/N30, não campanha confirmatória. Respeitar normalMaxSubmit10/MaxJobs5 observado; nenhum dado sintético. Concluir coleta e atingir precisão são estados diferentes.');
table(campaign,[['Host','Jobs completos no recorte','Piloto revisto'],...progress.platforms.map(p=>[p.node,String(p.completed),'J20 / N30'])],[340,420,400],180,275,26);
text(campaign,'Doze jobs completos / 57.600 observações preservadas\nDraco: 22min42s e 22min41s completos; próximo limite: 30 min\nNovas submissões aguardam implantação do plano revisto',65,485,1140,115,26,true);
note(campaign,'Recorte datado: 18:22 BRT de 26/10 · J20 ainda não integralmente submetido');
campaign.speakerNotes.text='Fonte: '+progress.source_archive+'; SHA256 '+progress.source_archive_sha256+'. Recorte operacional de doze jobs completos, não fila ao vivo. Draco833275/833277 completaram22min42/41s. O exemplo estatístico e gráficoIC mantêm o recorte anterior de oito jobs, identificado por arquivo. Draco833268 é timeout censurado, fora das médias. PlanejamentoJ20 revisado, não implantado integralmente; novas submissões retidas para corrigir plano e tempo. Outros sete ambientes seguem no escopo.';

const runtime=slide('Tempo solicitado ao Slurm por host','Dimensionar a alocação pelo job completo, incluindo preparação e verificação',
 'Contabilidade sacct e manifests dos oito jobs completos preservados. Mesmo protocolo/N30. Limite unilateral99% de predição individual normal: mean(T)+t(.99,P-1)*sd(T)*sqrt(1+1/P); somar120s de reserva de engenharia e arredondar5min, mínimo10min. Condicional a duração estável/iid, não garantia ou cobertura da bateria. Draco timeout é censura;60min é teto provisório da repetição já enviada, não estimativa validada. Fila é tempo de calendário separado.');
const mmss=v=>String(Math.floor(v/60))+':'+String(v%60).padStart(2,'0');
const hostOrder=['cidia','saude','sirius','draco3'];
table(runtime,[['Host / jobs completos','Duração (min:s)','Próximo limite N30'],...hostOrder.map(n=>{const r=wallBudget.nodes.find(v=>v.node===n);return [n+' · '+r.complete_jobs,mmss(Math.min(...r.observed_seconds))+'–'+mmss(Math.max(...r.observed_seconds)),String(r.requested_seconds/60)+' min'];})],[390,350,420],175,300,25);
text(runtime,'Predição individual 99% + 2 min de reserva; arredondar em 5 min\nPiloto J20, sem fila: Cidia 5,11h; Saude 4,76h; Sirius 1,31h; Draco 7,56h',65,505,1140,80,24,true);
note(runtime,'Slurm/CSV reais · recorte 18:22 BRT · timeout Draco20min preservado; limite revisto com duas execuções');
runtime.speakerNotes.text='Fonte:workflow/janelas-v3-20261026.json e v3-progress-20261026.tar.gz;12jobs/57600observações, N30 e mesmo protocolo. Predição unilateral99% individual normal, +120s reserva e arredondar5min (mínimo10min); pressupostos de estabilidade/iid e mesma configuração, não garantia para bateria/falhas. Draco:833275=1362s e833277=1361s; U99 calculado+reserva arredonda30min. Timeout833268 é censurado e permanece separado. Teto60min foi usado nas duas tentativas já submetidas; não foi uma estimativa comprovada. Fila não entra em --time e exige prazo de calendário adicional.';


const workloadSlide=slide('Apêndice · custo do workload completo','N30 / grade160 / warm-up5 · contabilidade das chamadas, sem supor tráfego físico',
 'Fonte: benchmark/v3 e analysis/fundamentar_campanha.py. SumB=357913600bytes; payload medido=N30*16*sumB=171798528000bytes. Warm-up10B/janela, prefillB e pós-H2D0.5B/janela em média. API payloadtotal=2147481600000bytes≈1.953TiB; não tráfegoPCIe medido. CPUs, alocação, pinning e verificação também custam.');
table(workloadSlide,[['Componente','Quantidade por job'],
 ['Janelas / chamadas medidas','4.800 / 102.000'],['Payload medido','~160 GiB'],
 ['Aquecimento + preparação + pós-check','~1,953 TiB incluindo a medição; 12,5× o payload medido'],
 ['Todas as chamadas de cópia','157.200'],['Janela medida versus duração Slurm','Cidia: soma 32,47s versus job15min18s']],[590,570],175,355,24);
note(workloadSlide,'Compilação, alocação/pinning, padrões, aquecimento e conferência precisam caber em --time');

const faultCounts=slide('Apêndice · cobertura dos testes de integridade','Quantidade deriva da matriz de falhas, não de uma meta de precisão',
 'Por backend:2warmups(0/5)*3B(1KiB/4KiB/1MiB)*2M*2D*11combinaçõesK/falha=264. K1:skip-all/skip-first (2); outros3K:essasfalhas+rotate (3cada) total11. RotaçãoK1 seria identidade. Controles2warmups*2seeds=4invocações, cada128observações (N2*B4*M2*D2*K4), total512; B4inclui256MiB. Não detecta necessariamente todasfalhas; não fornece probabilidade física.');
table(faultCounts,[['Casos por backend','Conta'],
 ['264 negativos','2 warm-ups × 3 volumes × 2 memórias × 2 direções × 11 K/falha'],
 ['11 combinações K/falha','2 em K1 + 3 em K4 + 3 em K16 + 3 em K64'],
 ['512 observações positivas','4 invocações corretas × 128 linhas cada'],
 ['Cobertura','Omissão total/parcial e ordem; controles incluem 256 MiB']],[430,730],175,340,25);
note(faultCounts,'Jobs833261/CUDA e833262/HIP · diagnósticos fora da base de desempenho; fontes preservadas');

const related=slide('Apêndice · literatura e benchmarks comparáveis','O que fundamenta o método e o que precisa ser medido no PCAD',
 'Van WerkhovenCCGrid2014DOI10.1109/CCGrid.2014.16§V.A: médias de grande número deexecuções, sem N explícito; streams16MB–1GB não equivalem a nossasKchamadas. SHOCgithubvetter/shoc master-2025 BusSpeedDownload.cu:passesconfigurável, pinnedopcional, cudaEvents; contagem não éJSlurm. Jaincap13:erro/confiança/dispersão. Kalibera/JonesISMM2013§9:níveis/custo/variância. URLs/hashes emdocs/revisao-metodo-20261026/fontes.json.');
table(related,[['Fonte','Aplicação neste projeto'],
 ['Jain · cap. 13','Precisão da média em função de dispersão, confiança e amostra'],
 ['Kalibera/Jones · ISMM2013, §9','Níveis de repetição, piloto e escolha pelo custo/variância'],
 ['Van Werkhoven et al. · CCGrid2014','Modelo de custo por chamada/byte; medir parâmetros por direção'],
 ['SHOC · BusSpeedDownload','Microbenchmark de transferência; passes e pinned configuráveis']],[470,690],175,345,24);
note(related,'Nenhuma dessas fontes determina o J final das nossas onze configurações; a janela deve ser comparável');

const meanCI=slide('Apêndice · médias com incerteza explícita','v3 · 1 KiB / pageable / D2H / K1 · N30 por job · IC95% individual entre jobs',
 'Fonte: manuscript/fundamentacao-20261026/media-ic-1KiB.csv reconstruído de oito jobs. Cidia J3/Saude J2/Sirius J3; N30. Ponto central: média de médias_job. Limites: média ± t(.975,J-1)*sd(médias)/sqrt(J). Segmentos verticais são calculados da tabela e conferidos nos caches numéricos do PPTX; não são observações adicionais. Normalidade/independência não estabelecidas; ICs condicionais. CPU/GPU/runtime/backend diferem; sem inferência causal de GPU ou CUDA/HIP.');
const ci=basisData.mean_ci_common_condition.sort((a,b)=>a.node.localeCompare(b.node));
chart(meanCI,'scatter',{position:{left:65,top:170,width:1135,height:365},series:ci.map((r,i)=>({name:String(i+1)+' = '+r.node+' · J'+r.J,xValues:[i+1,i+1,i+1],values:[r.mean_us-r.halfwidth_us,r.mean_us,r.mean_us+r.halfwidth_us].map(v=>Number(v.toPrecision(15))),line:{fill:colors[i],width:2,style:'solid'},marker:{symbol:['circle','square','diamond'][i],size:6,fill:colors[i]}})),scatterOptions:{style:'lineWithMarkers'},hasLegend:true,legend:{position:'bottom',textStyle:{fontSize:21}},xAxis:{...axis('Configuração (índice identificado na legenda)',4),majorUnit:1,numberFormatCode:'0'},yAxis:{...axis('Latência média até conclusão (µs)',45),majorUnit:10,numberFormatCode:'0'}});
text(meanCI,'Ponto central: média · extremidades: IC95% entre médias de jobs',70,548,1140,40,24,true);
note(meanCI,'ICs condicionais; N30 e J3/J2/J3. CPU, GPU, driver e backend variam; sem efeito causal isolado');


const costN=slide('Apêndice · custo e repetição dentro do job','Sensibilidade de prefixos N dos mesmos três jobs Cidia; não são novas coletas',
 'Fonte:sensibilidade-N.csv. N10:worstCV.2368399 J89 predictedjob310.3188s total7.67177h; N20 J28 total4.77939h; N30 J15 total3.82778h. Custo modelado linear na grade completa, com início separado. Prefixos sujeitos a ordem/extremos; poucosjobs/independência não demonstrada. Não aprova N30 como ótimo. Kalibera/Jones§9 para custo/variância.');
table(costN,[['N do prefixo','J pontual projetado','Custo total projetado'],['10','89','7,67 h'],['20','28','4,78 h'],['30','15','3,83 h']],[350,400,410],175,245,27);
text(costN,'Escolher N pelo custo de J(N) × [início + N × grade]\nConsiderar variação entre jobs e dentro do job\nRefazer no piloto fixado; conservar extremos e verificar dependência',65,455,1140,125,27,true);
note(costN,'Aumentar N pode reduzir J; o melhor compromisso depende do host. Ainda é análise exploratória');

const git=slide('Apêndice · continuidade verificável no Git','Uma entrada atual; histórico preservado com função explícita');
table(git,[['Problema encontrado','Correção operacional'],
 ['Git do tar diferia da tag; PDF/PPTX coincidiam','Artefatos entregues imutáveis; inventário Git e divergências registrados'],
 ['README/config antigos descreviam outro desenho','PROJETO.json aponta ao estado atual; config deriva das onze plataformas'],
 ['Retomadas escolhiam arquivos ou estados antigos','IDs/hashes/planos explícitos; verificador de contrato e reexecução'],
 ['Checkouts divergentes e saída de experimentos','Fonte em commit; execução isolada; dados/recibos imutáveis; árvore limpa']],[465,695],180,370,25);
note(git,'Documentos datados e handovers continuam como evidência histórica; não atualizam decisões ou fila');

const basis=slide('Apêndice · interpretação do planejamento','Hipóteses estatísticas, alcance e separação das campanhas',
 'Referências primárias e limites de leitura em docs/FUNDAMENTACAO-AMOSTRAGEM.md. FonteJainPDFsha34eecb4b eKaliberaPDFshab50fb850. Não há número universal de jobs.');
text(basis,'Estimando: média das médias de latência dos jobs\nMeta: IC individual de 95%, semi-amplitude relativa de 5%\nPiloto: variância incerta; examinar distribuição, ordem e deriva\nFormal: quantidade e seeds fixadas; piloto fora da estimativa final\nEncerramento: relatar inclusive condições que não atingiram a meta',65,190,1145,280,28);
text(basis,'Jain (2017), cap. 13, slides 9 e 34–35\nKalibera e Jones (2013), ISMM, §§9.1–9.3',65,505,1140,70,24,true);
note(basis,'Não parar por significância, descartar extremos ou converter observações internas em jobs');

replace(7,'Controles sem falha passaram. A versão limpa e o efeito no estado/cache precisam de validação antes da campanha final',
 'V3 limpo: 264 falhas injetadas detectadas/backend; 512 observações de controle/backend');
original[7].speakerNotes.text+='\nAtualização: v3 limpo jobs833261/Cidia e833262/Sirius,264casos adversariais/backend nas duas direções e512observações positivas/backend. Fonte:benchmark/v3. A preparação mudou; sem pooling v2/v3.';
replace(8,'B/K numéricos; M/D separados; avaliação retendo jobs inteiros','5.760 previsões em jobs retidos; B/K numéricos e M/D separados');
replace(8,'Modelos simples globais falharam na grade completa\n\nPróxima análise: regimes de B/K, interações e resíduos\n\nAntes de coletar: protocolo limpo, controles e N/J por plataforma\n\nDepois: comparações, recomendações e relatório ACM 2.14',
 'Modelos globais simples falharam na grade completa\n\nInvestigar regimes de B/K, interações e resíduos\n\nProtocolo v3 validado; dimensionamento em execução por host\n\nEtapa 3: campanhas, comparações e relatório ACM 2.14');
replace(9,'38 campanhas de desempenho · 153.600 observações auditadas\n33 figuras suplementares a partir dos CSVs preservados\nAnálise R/Guix histórica e reexecução Python com escopo declarado\nUso de IA: leitura, código, análise, redação e revisão assistidos\nRevisão, interpretação e apresentação pelo autor ainda necessárias',
 'Base histórica v2: 38 campanhas e 153.600 observações auditadas\n33 figuras suplementares a partir dos CSVs preservados\nReexecução R/Guix histórica e Python com escopo declarado\nEtapa 3: campanhas por host, precisão e modelos com limites\nUso de IA declarado; autor revisa, interpreta e apresenta');
replace(2,'Desenho prometido e executado','Apêndice · desenho prometido e executado');
const order=[original[0],original[1],exec,validation,original[5],original[4],original[6],original[7],changes,original[8],counts,science,pilot,estimates,runtime,campaign,original[9],original[2],original[3],original[10],original[11],original[12],git,basis,workloadSlide,faultCounts,related,meanCI,costN];
deck.slides.reorder(order.map(s=>'sl/'+s.id));
const after=await deck.inspect({kind:'textbox',maxChars:200000});
for(const r of after.records)if(Math.abs((r.position?.left??0)-1170)<1&&Math.abs((r.position?.top??0)-679)<1)deck.resolve(r.id).text=String(r.slideIndex+1);
for(const [i,s] of deck.slides.items.entries()){
 const png=await deck.export({slide:s,format:'png',scale:1});
 await fs.writeFile(path.join(build,'slide-'+String(i+1).padStart(2,'0')+'.png'),new Uint8Array(await png.arrayBuffer()));
}
const draft=path.join(build,'draft.pptx');await(await PresentationFile.exportPptx(deck)).save(draft);
const tables=[3,4,5,8,9,11,12,13,14,15,16,18,20,21,22,23,25,26,27,29];
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const finalPath=path.resolve(process.argv[3]||path.join(root,'presentation/etapa2/CMP223-Etapa2-Entrega-final.pptx'));
await finalizePresentation({workspaceDir:root,candidatePath:draft,finalPath,pythonExecutable:python,
 integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit',...tables.flatMap(n=>['--require-native-table-slide',String(n)])],
 explicitTotalSlideCount:29,requiredNativeTableOwnerSlides:tables,requiredNativeChartOwnerSlides:[6,7,19,28],
 materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'reference',families:[FONT],referencePath:source,referenceSha256:'60fd7c90c0dd9fbf98a38fb850e9cee697767cb7d7ea32fcf39786dbcadf0bdd'},
 verifyArtifactToolImport:true,receiptPath:path.join(build,path.basename(finalPath)+'.validation.json')});
console.log(JSON.stringify({output:finalPath,slides:29,main:17}));
