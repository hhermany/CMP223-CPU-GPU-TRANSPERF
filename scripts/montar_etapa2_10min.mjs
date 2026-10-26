// Ten slides from the latest VS Code template; all plotted values come from CSV analyses.
import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {execFileSync} from 'node:child_process';
import {PresentationFile,FileBlob} from '@oai/artifact-tool';

async function main(){
 const root=path.resolve(process.argv[2]||'.');
 const output=path.resolve(process.argv[3]||path.join(root,'presentation/etapa2/CMP223-Etapa2-Apresentacao-10min.pptx'));
 const build=path.join(root,'.work/deck-10min');await fs.mkdir(build,{recursive:true});
 const skill='/Users/hhermany/.codex/plugins/cache/openai-primary-runtime/presentations/26.1020.11618/skills/presentations';
 const python='/Users/hhermany/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3';
 process.env.RUNTIME_NODE_MODULES||='/Users/hhermany/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
 const source=path.join(root,'presentation/etapa2/CMP223-Etapa2-Parcial.pptx');
 const deck=await PresentationFile.importPptx(await FileBlob.load(source));
 const original=[...deck.slides.items];
 if(original.length!==9)throw Error('Expected nine active slides in the verified VS Code template');
 const extra=original[8].duplicate();
 deck.slides.reorder([...original,extra].map(s=>'sl/'+s.id));
 const slides=[...deck.slides.items];
 const before=await deck.inspect({kind:'textbox,shape,chart,image,table',maxChars:250000});
 await fs.writeFile(path.join(build,'before.json'),JSON.stringify(before,null,2));
 const data=JSON.parse(await fs.readFile(path.join(root,'manuscript/balanco-etapas-20261026/deck-data.json'),'utf8'));
 const scope=JSON.parse(await fs.readFile(path.join(root,'workflow/escopo-etapa2.json'),'utf8'));
 const progress=JSON.parse(await fs.readFile(path.join(root,'presentation/etapa2/estado-campanhas-v3-10min.json'),'utf8'));
 const wall=JSON.parse(await fs.readFile(path.join(root,'workflow/janelas-v3-20261026.json'),'utf8'));
 const {applyPresentationChartFont,finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
 const FONT='Arial',INK='#1E1E1E',RED='#C60000',GRAY='#555555';
 function text(s,value,x,y,w,h,size=25,bold=false,color=INK){
  const o=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
  o.text=value;o.text.style={typeface:FONT,fontSize:size,bold,color};return o;
 }
 // Preserve imported background, title/kicker frames, footer, red strip and INF/UFRGS logo.
 for(const r of before.records){
  if(r.slideIndex===0)continue;
  const p=r.position||{};
  const keep=(r.kind==='textbox'&&(p.top<50||(p.top>=60&&p.top<100)||p.top>=670))||
   (r.kind==='shape'&&p.top>=695)||(r.kind==='image'&&p.left>=1190&&p.top>=617);
  if(!keep)deck.delete([r.id]);
 }
 function header(i,kicker,title){
  const records=before.records.filter(r=>r.slideIndex===i&&r.kind==='textbox');
  const k=records.find(r=>r.position.top<50),t=records.find(r=>r.position.top>50&&r.position.top<145);
  const ko=deck.resolve(k.id),to=deck.resolve(t.id);
  ko.text=kicker;ko.text.style={typeface:FONT,fontSize:13.33,bold:true,color:RED};
  to.text=title;to.text.style={typeface:FONT,fontSize:29.33,bold:true,color:INK};
 }
 function table(s,values,{x=60,y=175,w=1150,h=340,widths=[430,720],size=24}={}){
  const t=s.tables.add({rows:values.length,columns:values[0].length,left:x,top:y,width:w,height:h,values,columnWidths:widths});
  for(let r=0;r<values.length;r++)for(let c=0;c<values[0].length;c++){
   const cell=t.getCell(r,c);cell.fill=r===0?RED:r%2?'#FFFFFF':'#EEEEEE';
   cell.text.style={typeface:FONT,fontSize:size,bold:r===0,color:r===0?'#FFFFFF':INK};
  }
  const verticalMargin=values.length>10?2:5;
  t.cells.block({row:0,column:0,rowCount:values.length,columnCount:values[0].length}).assign({margins:{left:12,right:12,top:verticalMargin,bottom:verticalMargin}});
  t.borders.assign({fill:'#D2D2D2',width:.5,style:'solid'});return t;
 }
 function foot(s,v){text(s,v,62,615,1100,44,18,false,GRAY);}
 function axis(title,max){return {title:{text:title,textStyle:{fontSize:18,fill:INK}},min:0,...(max===undefined?{}:{max}),textStyle:{fontSize:17,fill:INK},numberFormatCode:'0.0',majorGridlines:{fill:'#DDDDDD',width:.5,style:'solid'}};}
 function chart(s,options){const c=s.charts.add('bar',options);applyPresentationChartFont(c,{fontFamily:FONT});return c;}
 const notes=[];
 function note(i,seconds,speech,method){
  const n={slide:i+1,seconds,speech,method};notes.push(n);
  slides[i].speakerNotes.text=`TEMPO SUGERIDO: ${seconds}s\nFALA\n${speech}\n\nMÉTODO E FONTES\n${method}`;
 }
 // 1: retain the actual source cover and its framing, replacing text in place.
 header(0,'ETAPA 2 · RESULTADOS PARCIAIS','Custo de transferência entre RAM e GPU');
 for(const [anchor,value] of [
  ['Transferência RAM → GPU','Transferências RAM ↔ GPU'],
  ['Tempo até conclusão e banda efetiva nas plataformas do PCAD','Tempo até conclusão e banda efetiva; foco em H2D'],
  ['Resultados · limites · reexecução analítica parcial','Da proposta aos resultados:\no que se confirmou\ne o que mudou'],
  ['Medições experimentais em sistemas reais do PCAD\n(infraestrutura computacional do GPPD/UFRGS)','11 configurações · 9 modelos de GPU · CUDA/HIP\n160 condições por configuração']
 ]){
  const found=before.records.find(r=>r.slideIndex===0&&r.text===anchor);if(!found)throw Error('Cover anchor missing');
  deck.resolve(found.id).text=value;
 }
 text(slides[0],'B: 1 KiB–256 MiB · M: pageable/pinned · D: H2D/D2H · K: 1/4/16/64',62,527,1140,42,22,true);
 text(slides[0],'PCAD / GPPD–UFRGS · cópias em memória, sem kernel de aplicação',62,580,1120,38,22);
 note(0,30,'O estudo mede o custo de transferir dados entre RAM e GPU. A pergunta é como volume, memória do host, direção e número de chamadas se associam ao tempo até conclusão. Vou mostrar o que avançou desde a proposta, os limites encontrados e como planejamos a coleta final.',
  'Etapa 1: PDF/PPTX da tag etapa1-2026-09-10; hashes em workflow/escopo-etapa2.json. B: 1 KiB a 256 MiB, razão 4; M: pageable/pinned; D: H2D/D2H; K: 1/4/16/64 chamadas, dividindo o mesmo B. H2D é principal. O serviço é transferência RAM/VRAM, sem leitura de arquivos nem aplicação. São onze configurações e nove modelos, preservando Draco e Sirius; não há redução para um host por modelo.');

 // 2 and 3: all seven requested commitments, split for readable comparison.
 header(1,'ETAPA 1 → ETAPA 2','O desenho prometido foi executado');
 table(slides[1],[['Etapa 1 entregue','Situação na Etapa 2'],
  ['RAM ↔ GPU; foco em H2D','CUDA e HIP executados; medição da cópia em memória'],
  ['11 configurações; Draco e Sirius','Todas preservadas, com cobertura técnica; 9 modelos de GPU'],
  ['Volume, memória, direção e chamadas','Fatorial de 160 condições executado por configuração'],
  ['Tempo e banda efetiva','Conferidos; banda deriva do tempo e do volume transferido']
 ],{h:365,size:25});
 text(slides[1],'160 condições = 10 volumes × 2 memórias × 2 direções × 4 K',63,565,1125,45,25,true);
 foot(slides[1],'Cobertura técnica do desenho; a precisão estatística é avaliada separadamente.');
 note(1,60,'A proposta não foi substituída. Executamos as onze configurações, incluindo Draco e Sirius, usando CUDA nas NVIDIA e HIP nas AMD. O cruzamento dos quatro fatores gera 160 condições por configuração. Também conferimos tempo e banda: a banda é calculada a partir do mesmo tempo, portanto não é uma segunda evidência independente.',
  'Fontes: docs/COMPARATIVO-ETAPAS-1-2-3.md; workflow/escopo-etapa2.json; matriz de coortes em docs/retomada-20261026/. Brutos históricos v2: 38 campanhas e 153.600 observações em coortes distintas; 20 jobs na base principal (89.600 linhas), 7 pilotos técnicos adicionais (11.200) e 11 suplementares N30 (52.800). Executar a grade não demonstra precisão, causalidade nem comparabilidade completa entre arquiteturas. Banda decimal GB/s = B/(T_ms × 10^6).');

 header(2,'ETAPA 1 → ETAPA 2','A validação exigiu corrigir escolhas');
 table(slides[2],[['Etapa 1 entregue','Situação na Etapa 2'],
  ['IC95%; semi-amplitude ≤5%','Meta ainda não atingida em todas as condições; rever N e J'],
  ['Volume e chamadas quantitativos','Dois modelos globais avaliados em jobs retidos; falhas relevantes'],
  ['Integridade e reprodutibilidade','Brutos preservados, análise reexecutada e falhas injetadas nas GPUs']
 ],{h:310,size:25});
 text(slides[2],'Git do tar: README/config antigos divergiam da entrega.',63,519,1130,43,24,true);
 text(slides[2],'PDF/PPTX conferem com a tag; PROJETO.json define o estado atual.',63,563,1130,43,24);
 foot(slides[2],'Histórico preservado; entrada única, fontes versionadas e pacote reexecutável.');
 note(2,55,'Os resultados obrigaram a rever a suficiência da amostra e a força do teste de integridade. Os modelos quantitativos também foram testados fora dos jobs usados no ajuste. Houve um problema de continuidade: o PDF e os slides entregues coincidiam com a tag, mas partes do Git do tar descreviam desenhos antigos. Corrigimos a entrada atual e arquivamos o histórico para evitar que uma retomada escolha o plano errado.',
  'PDF/PPTX entregues imutáveis por hash; o Git inteiro do tar não coincide com a tag. workflow/config.yaml deriva do escopo; versões antigas estão em workflow/historico/. PROJETO.json aponta ao protocolo, plano e apresentação correntes. scripts/verificar_estado_projeto.py e scripts/reproduzir_candidata_etapa2.py conferem artefatos, onze plataformas, brutos, tabelas e séries dos gráficos. Reexecução analítica não repete fisicamente os experimentos nem aprova pressupostos.');

 header(3,'RESULTADOS PRELIMINARES','Pinned e fracionamento: evidência com exceções');
 table(slides[3],[['Comparação nas mesmas condições','Resultado por plataforma'],
  ['Pinned × pageable\nMenor latência média com pinned','61 a 80 dos 80 pares comparáveis'],
  ['K > 1 × K = 1, mantendo B\nMaior latência com mais chamadas','114 a 120 dos 120 contrastes']
 ],{y:185,h:290,widths:[640,510],size:27});
 text(slides[3],'Pinned ajuda em muitas condições; fracionar geralmente custa mais.',63,520,1130,70,27,true);
 foot(slides[3],'11 campanhas suplementares v2 · J1/N30 por configuração · resultados descritivos; exceções preservadas.');
 note(3,50,'Nas onze campanhas suplementares, pinned apresentou menor média em 61 a 80 dos 80 pares por plataforma. Para o mesmo volume, mais chamadas foram mais lentas em 114 a 120 dos 120 contrastes. Isso sustenta duas tendências descritivas, com exceções. Não permite afirmar que pinned sempre ajuda nem que identificamos isoladamente um efeito causal da GPU.',
  'Fonte: manuscript/balanco-etapas-20261026/platform-findings.csv e deck-data.json, gerados de CSVs reais. Cada plataforma tem J1/N30 nessa coorte. 80 pares: B10 × D2 × K4; 120 contrastes K: B10 × M2 × D2 × 3 níveis acima de K1. Mesmos B/M/D/K conforme o contraste. Extremos e exceções não foram removidos. Os intervalos 61–80 e 114–120 são mínimos/máximos entre plataformas, não ICs ou contagens agregadas de réplicas.');

 header(4,'DISTRIBUIÇÃO DOS DADOS','Um extremo real muda o planejamento');
 const hist=data.draco_sturges;
 chart(slides[4],{position:{left:60,top:190,width:795,height:380},categories:hist.map(r=>Number(r.left_ms).toFixed(3)+'–'+Number(r.right_ms).toFixed(3)),
  series:[{name:'Probabilidade por classe',values:hist.map(r=>Number(Number(r.probability).toPrecision(15))),fill:RED}],hasLegend:false,
  barOptions:{direction:'column',gapWidth:0},xAxis:{title:{text:'Intervalo de latência (ms)',textStyle:{fontSize:18}},textStyle:{fontSize:13}},yAxis:axis('Probabilidade por classe',1)});
 text(slides[4],'Draco3 / K20m',890,195,320,42,27,true);
 text(slides[4],'64 KiB · pageable\nH2D · K4 · N30/J1',890,250,310,90,24);
 const lat=data.draco_selected.map(r=>Number(r.elapsed_ms)).sort((a,b)=>a-b);
 const average=lat.reduce((a,b)=>a+b,0)/lat.length,median=(lat[14]+lat[15])/2,max=Math.max(...lat);
 text(slides[4],`Média: ${average.toFixed(6)} ms\nMediana: ${median.toFixed(6)} ms\nMáximo: ${max.toFixed(6)} ms`.replaceAll('.',','),890,370,320,120,23,true);
 text(slides[4],'O extremo foi preservado.',65,577,1110,36,26,true);
 foot(slides[4],'Job 833207 · histograma Sturges, 6 classes · CSV/API; sem causa atribuída ao extremo.');
 note(4,55,'Este histograma vem de trinta tempos reais no Draco. Vinte e nove ficam na primeira classe e um chega a aproximadamente 0,601 milissegundo. A média sobe para 0,0826, enquanto a mediana fica em 0,0654. O extremo foi mantido. Ele mostra por que um número arbitrário de repetições pode gerar um planejamento instável; não identificamos a causa desse pico.',
  'Fonte: manuscript/balanco-etapas-20261026/deck-data.json, chaves draco_selected e draco_sturges, reconstruídas por analysis/balanco_etapas.py do CSV transfer.csv do job 833207 no arquivo congelado de 38 campanhas. Seis classes pela regra de Sturges; massas somam 1, larguras iguais. Mediana e média calculadas dos trinta tempos, sem filtro. Histograma é de uma condição/job, não distribuição entre alocações nem inferência populacional. Companion preserva ECDF, sequência, dispersão e sensibilidade Freedman–Diaconis (449 classes); não escolher classe para ocultar extremo. v2: NOT_DIRECTLY_CHECKED por linha; pós-check legado e sua limitação preservados.');

 header(5,'INSTRUMENTO E EMENDAS','O teste antigo aceitava cópias omitidas');
 table(slides[5],[['Diagnóstico por backend','CUDA / Cidia','HIP / Sirius'],
  ['Falhas aceitas pelo verificador antigo','22 de 22','22 de 22'],
  ['Falhas detectadas pelo protótipo forte','22 de 22','22 de 22'],
  ['Controles sem falha','Passaram','Passaram']
 ],{h:250,widths:[640,255,255],size:24});
 text(slides[5],'Isso demonstra a fraqueza do teste; não prova falha nas cópias históricas.',63,450,1140,68,25,true);
 text(slides[5],'Janela: K cópias + espera final. Aquecimento: 5 pares H2D/D2H\nde B inteiro, com K1. Versão v3 com preparação distinguível.',63,536,1130,70,24);
 foot(slides[5],'Legado: 833252/833253. V3: 833261/833262; 264 falhas detectadas e 512 observações corretas/backend; fora dos tempos.');
 note(5,55,'No teste adversarial, o verificador antigo aceitou 22 falhas injetadas por backend; o protótipo forte detectou as mesmas 22. Os controles passaram. Isso identifica uma fraqueza do teste, sem provar que as cópias antigas estavam erradas. A versão limpa foi depois validada com uma matriz maior. Também registramos a janela real e o aquecimento real, mantendo os resultados históricos separados da nova preparação.',
  'Jobs 833252/Cidia/CUDA e 833253/Sirius/HIP: comparação legado/protótipo. 22 casos adversariais por variante/backend; controles sem falha passaram. V3 limpa: jobs833261/833262, 264 casos negativos e512 observações positivas/backend. Negativos:2warmups×3B×2M×2D×11combinaçõesK/falha. Controles:4invocações×128linhas. Diagnósticos excluídos da base de tempos. Janela começa após pre-sync e inclui K cópias bloqueantes mais sync final observado pelo host. Cinco aquecimentos usam B inteiro nas duas direções, K1. V3 altera padrões/sentinela fora da janela; sem pooling v2/v3 automático. Fontes benchmark/v3 e arquivos v3-start.');

 header(6,'PRECISÃO E MODELOS','N30 e J3 não bastaram para toda a grade');
 const prec=data.precision.filter(r=>Number(r.jobs)===3).sort((a,b)=>a.node.localeCompare(b.node));
 chart(slides[6],{position:{left:60,top:180,width:775,height:370},categories:prec.map(r=>r.node),series:[{name:'Condições na meta',values:prec.map(r=>Number(r.conditional_halfwidth_le_5pct)),fill:RED}],hasLegend:false,
  barOptions:{direction:'column',gapWidth:50},xAxis:{textStyle:{fontSize:18}},yAxis:{...axis('Condições com IC95%/5% (de 160)',160),majorUnit:40,numberFormatCode:'0'},
  dataLabels:{showValue:true,position:'outEnd',textStyle:{fontSize:20}}});
 text(slides[6],'Modelos quantitativos',875,185,340,42,25,true);
 text(slides[6],'5.760 previsões\nem jobs retidos\n\nLinear: valores ≤0\nLog global: erro\nmediano 54%–64%',875,250,330,235,25);
 text(slides[6],'N = observações por condição/job; J = jobs/alocações.',63,568,1140,41,25,true);
 foot(slides[6],'Base v2 J3/N30 · nenhum dos seis hosts atingiu as 160 condições · IC individual e condicional.');
 note(6,65,'A meta de precisão foi verificada entre médias de jobs. Nenhuma das seis plataformas com três jobs cumpriu as 160 condições; o melhor caso teve 139. N30 significa trinta observações por condição dentro de cada job. J mede alocações. Um job sozinho não estima a variação entre alocações. Os modelos globais também falharam: o linear previu tempos não positivos e o logarítmico teve erros medianos de aproximadamente 54 a 64 por cento.',
  'Fonte: manuscript/balanco-etapas-20261026/deck-data.json, chave precision, e quantitative-model-summary.csv no mesmo diretório. Cidia30,Hype36,Lunaris131,Poti139,Saude119,Sirius95 de160. ICt95 entre médias de J3, pesos iguais, condicional a estabilidade/independência/adequação distributiva; cobertura individual, não simultânea para160. Modelo linear B/K e logB/logK com interação, separados por M/D; retenção de jobs inteiros,5760previsões/144ajustes. Erro relativo mediano global log53,5–63,6%; arredondamento54–64%. Sem seleção de casos favoráveis. Próxima análise por regimes/interações/resíduos, sem declarar modelo validado.');

 header(7,'QUANTOS JOBS?','Projeção histórica: ponto de partida, com limites');
 const pmap=Object.fromEntries(data.planning.map(r=>[r.node,String(r.projected_J_all_conditions)]));
 table(slides[7],[['Configuração / GPU','J total*'],...scope.platforms.map(p=>[p.target_node+' / '+p.gpu_model,pmap[p.target_node]||'—'])],
  {x:60,y:168,w:665,h:432,widths:[535,130],size:21});
 text(slides[7],'h = t × CVjobs / √J',765,178,445,50,30,true);
 text(slides[7],'Meta: IC95% / h ≤5%\n\nV2: apenas J3, N30\nPior das 160 condições\nVariância ×1,2: sensibilidade',765,253,440,185,24);
 text(slides[7],'J final v3 ainda não fechado.',765,493,435,70,27,true,RED);
 foot(slides[7],'* J total condicional, não jobs restantes. — = sem projeção segura. Jain, cap.13; Kalibera/Jones, §9.');
 note(7,80,'Aqui estão as projeções históricas para as onze configurações. Elas variam de vinte a sessenta e três jobs onde há três alocações comparáveis; nas demais não temos projeção segura. Não são jobs que faltam nem uma garantia. A conta relaciona a dispersão entre médias de jobs, a confiança e o erro de cinco por cento. Usamos a pior condição e uma sensibilidade de variância de vinte por cento. Como o instrumento mudou, esses números precisam ser recalibrados para v3.',
  'Fonte: conditional-planning.csv, scopeJSON e docs/FUNDAMENTACAO-AMOSTRAGEM.md. Saude63,Cidia20,Poti28,Lunaris21,Sirius22,Hype48. Beagle/Tupi/Grace/Draco/Blaise sem projeção elegível. Resolver menorJ inteiro≥3 com t(.975,J−1)*CV_piloto*sqrt(1.2)/sqrt(J)≤.05, máximo nas160. Variância×1,2 é sensibilidade escolhida, não correção comprovada nem regra de Jain. Fórmula sem inflação para estimativa pontual; fator aparece no cenário tabelado. Cada média de job recebe mesmo peso; independência não decorre de IDs diferentes. Partição é rota de alocação, não nova réplica. Jain cap13 slides9/34–35: https://www.cse.wustl.edu/~jain/cse567-17/ftp/k_13cs.pdf . Kalibera/Jones2013§9: https://kar.kent.ac.uk/33611/45/p63-kaliber.pdf . Exemplo v3 Cidia1KiB/pageable/D2H/K1: média0,007399544ms,s0,000650954ms,CV8,7972%;J3h21,85%;mantidoCV,J15h4,872%. Incerteza deσ comJ3 pode elevar sensibilidade para323, que não é orçamento recomendado.');

 header(8,'COLETA E TEMPO SLURM','Piloto definido; campanha final será dimensionada');
 const total=progress.platforms.reduce((s,p)=>s+p.completed,0);
 text(slides[8],'Piloto v3: J20 × 11 configurações = 220 jobs (N30)',63,160,1140,46,29,true);
 table(slides[8],[['Host com dados v3','Completos / 20','Próximo limite N30'],...['cidia','saude','sirius','draco3'].map(n=>[n,String(progress.platforms.find(p=>p.node===n).completed)+' / 20',String(wall.nodes.find(p=>p.node===n).requested_seconds/60)+' min'])],
  {y:225,h:240,widths:[540,260,350],size:24});
 text(slides[8],`${total} completos; fila vazia. Piloto: ${220-total} por concluir.`,63,488,1140,40,24);
 text(slides[8],'P20: limite superior 95% de σ = 1,37s (critério ≤1,4s, sob normalidade).',63,535,1140,40,23);
 text(slides[8],'Campanha final: fixar N/J antes da coleta; piloto fora da estimativa.',63,579,1140,37,25,true,RED);
 foot(slides[8],`${progress.observed_local} · Kalibera/Jones §9; NIST · J20 é piloto; novas submissões retidas para implantar o plano.`);
 note(8,65,`O piloto foi revisto para vinte jobs por configuração, totalizando 220. Esse é o orçamento inicial para estimar variância e custo, não a amostra final suficiente. No recorte há ${total} completos, sem jobs restantes na fila. O critério declarado limita o limite superior do desvio a 1,4 vezes o desvio observado, sob normalidade; com vinte jobs ele fica em 1,37. O tempo Slurm considera o job inteiro. Draco completou duas execuções em cerca de 22 minutos e 42 segundos; o próximo limite calculado é 30 minutos. Isso não impede a entrega parcial da Etapa 2.`,
  `Recorte operacional ${progress.observed_local}, fonte ${progress.source_archive},SHA256 ${progress.source_archive_sha256}. ${total}jobs×4800observações. J20/N30 em workflow/plano-amostragem-v3-revisado-20261026.json; os primeiros jobs compatíveis contam no piloto, não na futura média formal. P20: Kalibera/Jones§9.1 orienta20 inicialmente,30sepossível, sem regra universal. Critério próprio upperσ95/s≤1.4 exigeP19,arredondado20; fatorP20=1.3704,P8=1.797,P3=4.415, normalidade individual, não simultâneo160. NIST https://www.itl.nist.gov/div898/handbook/prc/section2/prc231.htm . EscolherN/J por custo J(N)*(início+N*grade), fixarantes da campanha; piloto excluído daestimativa final. ${220-total}não completos no plano todo, ${220-total-progress.already_submitted_incomplete}ainda não submetidos. Semnovojobpara§3doProjeto(parcial), não representa dispensa daEtapa3. Tempo:U99individual normal+120sreserva, arredondado5min,mín10; fila não entra em--time. Draco833268timeout20m12s preservado;833275/833277completaram22m42/41comtetoprovisório60min;30minépróximolimite,nãoaindaexecuçãoa30. Cidia/Saude20min,Sirius10. Seteoutrosambientesainda precisamcalibrar duração; nãoextrapolarlimitesdosquatro. Semsubmissõesnovasnestarevisãodeapresentação.`);

 header(9,'ETAPA 2 → ETAPA 3','O que entregamos e o que falta concluir');
 table(slides[9],[['Etapa 2: evidência já produzida','Etapa 3: fechamento do estudo'],
  ['Desenho executado; tendências e exceções','Completar piloto por host; fixar N/J, seeds e população'],
  ['Instrumento corrigido e validado','Executar campanhas e relatar a precisão alcançada'],
  ['Modelos globais e limites avaliados','Estudar regimes/interações e comparar com incerteza'],
  ['Brutos, código, gráficos e reexecução','Consolidar recomendações e relatório final ACM']
 ],{h:330,widths:[550,600],size:24});
 text(slides[9],'Reprodução: CSVs reais → APIs → tabelas/gráficos; fontes e hashes no Git.',63,537,1140,50,23,true);
 text(slides[9],'IA auxiliou código, análise, redação e slides. Revisão e defesa cabem ao autor.',63,591,1120,53,21);
 note(9,45,'A Etapa2 entrega resultados preliminares rastreáveis e validação do método, incluindo o que não funcionou. Para a final, falta concluir o piloto, fixar a amostragem antes da campanha, medir por host e avaliar precisão e modelos por regimes. Os dados, fontes e cálculos estão preservados para retomada e reprodução. A IA auxiliou o trabalho; a interpretação e a defesa continuam sendo responsabilidade do autor.',
  'Rubrica: Projeto.pdf§3(parcial), docs/MATRIZ-REQUISITOS-ETAPA2.md. Reprodutibilidade histórica Guix/R job833139 tem escopo de uma campanha Tupi4; não confundir comrecoleta física ouestudo completo. ReplayPython atualreconstrói3200médias/38campanhas,33figuras,tabelas,sériesnativasPPTX,evidênciafuncionalv3ecustos. IA: ChatGPT/Codex nesta revisão; ClaudeCode/Cowork e Perplexity em etapas anteriores conforme declaração preservada. Nenhuma medição foi sintetizada por IA. Média de banda não é inverso da média de latência automaticamente. Formal: piloto separado, pressupostos econtexto, precisão individualreal, sempararsignificância/remoçãoextremos. Não declara aprovaçãocientífica,humanareview ouenvioMoodle.');

 for(let i=0;i<slides.length;i++)text(slides[i],`${i+1}/10`,593,697,94,20,14,true,'#FFFFFF');
 await fs.writeFile(path.join(build,'notes.json'),JSON.stringify(notes,null,2));
 await fs.writeFile(path.join(root,'docs/apresentacao-10min-20261026/notas.json'),JSON.stringify(notes,null,2)+'\n');
 for(const [i,s] of slides.entries()){
  const b=await deck.export({slide:s,format:'png',scale:2});await fs.writeFile(path.join(build,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await b.arrayBuffer()));
 }
 const draft=path.join(build,'draft.pptx');await(await PresentationFile.exportPptx(deck)).save(draft);
 const tables=[2,3,4,6,8,9,10];
 await finalizePresentation({workspaceDir:root,candidatePath:draft,finalPath:output,pythonExecutable:python,
  integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
  layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
  layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit',...tables.flatMap(n=>['--require-native-table-slide',String(n)])],
  explicitTotalSlideCount:10,requiredNativeTableOwnerSlides:tables,requiredNativeChartOwnerSlides:[5,7],materializeLiteralChartWorkbooks:true,
  fontPolicy:{basis:'reference',families:[FONT],referencePath:source,referenceSha256:'bf366a8a9024f7d1b1132eba2a0c210df17b86fb7e1db33b1d187f23ed14684a'},
  verifyArtifactToolImport:true,receiptPath:path.join(build,'final-check.validation.json')});
 // SDK native PDF export lacks its packaged standard-font data. Use the same
 // high-resolution slide renders, with a searchable text layer from final OOXML.
 execFileSync(python,[path.join(root,'scripts/exportar_pdf_slides.py'),'--pptx',output,'--renders',build,'--output',output.replace(/\.pptx$/,'.pdf')]);
 console.log(JSON.stringify({pptx:output,pdf:output.replace(/\.pptx$/,'.pdf'),slides:10,seconds:notes.reduce((s,n)=>s+n.seconds,0),appendix:0}));
}
try{await main();}catch(e){console.error(e.message);process.exitCode=1;}
