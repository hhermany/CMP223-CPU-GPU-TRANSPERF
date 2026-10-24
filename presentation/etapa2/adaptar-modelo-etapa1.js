await artifactSession.run(async ({presentation})=>{
 const ref=JSON.parse(refText);
 ref.images.forEach(i=>i.data=Uint8Array.from(i.data));
 const old=presentation.toProto(), oldIds=presentation.slides.items.map(s=>s.id);
 if(old.slides.length!==12)throw Error('Expected 12 slides');
 const clone=x=>JSON.parse(JSON.stringify(x));
 const txt=e=>(e.paragraphs??[]).map(p=>(p.runs??[]).map(r=>r.text??'').join('')).join('\n');
 function setText(e,t){const p=e.paragraphs[0],r=p.runs[0];r.text=t;p.runs=[r];p.inlineNodes=[];e.paragraphs=[p];}
 const sections=['ETAPA 2 · RESULTADOS PARCIAIS','OBJETO E ESCOPO','DOE','MEDIÇÃO','PCAD / GPPD-UFRGS','RESULTADOS · H2D','RESULTADOS · D2H','DIAGNÓSTICO','REPLICAÇÃO','PROVENIÊNCIA','DIFICULDADES','ETAPA 2'];
 const slides=old.slides.map((s,i)=>{
   const t=clone(ref.slides[i===0?0:1]);t.id='etapa2-template-'+i;t.index=i;t.notesSlide=s.notesSlide;
   for(const e of t.elements){const v=txt(e);if(v.includes('Etapa 1'))setText(e,v.replaceAll('Etapa 1','Etapa 2'));}
   if(i===0){
    for(const e of t.elements){const v=txt(e);
     if(v==='PROPOSTA')setText(e,'ETAPA 2 · RESULTADOS PARCIAIS');
     if(v.startsWith('Problema · objeto'))setText(e,'Pilotos · resultados preliminares · dificuldades · reprodutibilidade');
     if(v.startsWith('Custo da transferência'))setText(e,'Tempo até conclusão e banda efetiva nas plataformas do PCAD');
    }
   } else {
    setText(t.elements.find(e=>e.id==='3'),sections[i]);
    setText(t.elements.find(e=>e.id==='4'),txt(s.elements[0]));
    t.elements.push(...clone(s.elements.filter((e,j)=>j!==0 && e.bbox?.yEmu<6300000)));
   }
   return t;
 });
 ref.slides=slides;ref.charts=old.charts;
 const recolor=x=>{if(!x||typeof x!=='object')return;for(const k of Object.keys(x)){if(k==='value'&&typeof x[k]==='string'){const m={'102A43':'222222','486581':'555555','087E8B':'C00000','C96428':'555555'};if(m[x[k]])x[k]=m[x[k]];}else recolor(x[k]);}};
 for(let i=1;i<slides.length;i++)for(const e of slides[i].elements.slice(6))recolor(e);
 recolor(ref.charts);
 const result=presentation.importSlides(ref);
 if(result.slides.length!==12)throw Error('Import failed');
 presentation.delete(oldIds.map(id=>'sl/'+id));
 nodeRepl.write({slides:presentation.slides.items.length,reference:'Etapa1 entregue; importação de layouts, elementos e logo; conteúdo Etapa2 preservado'});
},{artifactType:'presentation'});
