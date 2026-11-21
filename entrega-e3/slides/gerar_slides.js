// Gera os slides da apresentação final da E3 (10 min, 8 slides) a partir das tabelas e figuras de entrega-e3/.
// Todos os números vêm dos CSVs gerados por construir.sbatch: com a campanha 2, basta rodar de novo.
// Uso, na raiz do repositório: node entrega-e3/slides/gerar_slides.js <dir-verificacao-da-campanha>
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const E = "entrega-e3";
const VER = process.argv[2] || path.join(E, "dados", fs.readFileSync(path.join(E, "CAMPANHA-USADA.txt"), "utf8").trim());
const OUT = path.join(E, "slides", "CMP223-E3-GrupoH-apresentacao.pptx");

// ---------- leitura dos CSVs (sem dependências externas) ----------
function csv(file) {
  const txt = fs.readFileSync(file, "utf8").trim().split(/\r?\n/);
  const split = (l) => { const o = []; let c = "", q = false;
    for (const ch of l) { if (ch === '"') q = !q; else if (ch === "," && !q) { o.push(c); c = ""; } else c += ch; }
    o.push(c); return o; };
  const h = split(txt[0]);
  return txt.slice(1).map((l) => Object.fromEntries(split(l).map((v, i) => [h[i], v])));
}
const rk = csv(path.join(E, "tabelas", "ranking-host-condicao.csv"));
const hosts = csv(path.join(E, "tabelas", "tabela-hosts.csv"));
const ficha = csv(path.join(E, "tabelas", "ficha-hosts.csv"));
const dec = csv(path.join(E, "tabelas", "decisoes-ranking.csv"))[0];
const resumo = JSON.parse(fs.readFileSync(path.join(VER, "verificacao-resumo.json"), "utf8"));

const n = (x, d = 1) => Number(x).toLocaleString("pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d });
const rotB = (b) => (b >= 2 ** 20 ? `${b / 2 ** 20} MiB` : `${b / 2 ** 10} KiB`);

// Líder por tamanho no recorte central (pinned, CPU→GPU, 1 chamada), agrupando tamanhos vizinhos com o mesmo líder.
const central = rk.filter((r) => r.memoria === "pinned" && r.direcao === "H2D" && r.k === "1");
const lideres = central.filter((r) => r.rank === "1").sort((a, b) => a.bytes - b.bytes);
const faixas = [];
for (const r of lideres) {
  const ult = faixas[faixas.length - 1];
  if (ult && ult.host === r.host) ult.ate = Number(r.bytes); else faixas.push({ host: r.host, de: Number(r.bytes), ate: Number(r.bytes) });
}
const txtFaixa = (f) => (f.de === f.ate ? rotB(f.de) : `${rotB(f.de)} a ${rotB(f.ate)}`);
const val = (h, b) => central.find((r) => r.host === h && Number(r.bytes) === b);
const lider1k = lideres[0], lider256 = lideres[lideres.length - 1];
const amd1k = ["lunaris", "sirius"].map((h) => Number(val(h, 1024).media));
const razaoAmd = Math.min(...amd1k) / Number(lider1k.media);
const gb256 = 268435456 / (Number(lider256.media) * 1e-6) / 1e9;
const ganhos = ficha.map((f) => Number(f.pageable_menos_pinned_256MiB_ms));
const alfas = ficha.map((f) => Number(f.alfa_us_por_chamada));
const amdErro = ficha.filter((f) => ["sirius", "lunaris"].includes(f.host)).map((f) => Number(f.erro_rel_mediano_modelo)).sort((a, b) => a - b);
const naoLideram = hosts.filter((h) => Number(h.mais_rapido) === 0).map((h) => h.host);

const TAKE = `O host mais rápido depende do tamanho da cópia: ${faixas.map((f) => `${f.host} em ${txtFaixa(f)}`).join("; ")}.`;

// ---------- tema ----------
const THEME = { name: "CMP223 E3", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "1F2A30", lt1: "FFFFFF", dk2: "33454F", lt2: "EEF2F0", accent1: "1B7837", accent2: "5AAE61",
            accent3: "A6DBA0", accent4: "762A83", accent5: "9970AB", accent6: "C2A5CF", hlink: "1B7837", folHlink: "762A83" } };
const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.title = "CMP223 E3 - Grupo H";
pres.author = "Henrique Hermany";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const W = 10, M = 0.5;

pres.defineSlideMaster({ title: "CAPA", background: { color: THEME.colors.dk1 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: M, y: 1.2, w: W - 2 * M, h: 1.4, fontSize: 36, bold: true, color: C.background1, valign: "bottom" }, text: "" } }] });
pres.defineSlideMaster({ title: "CONTEUDO", background: { color: THEME.colors.lt1 },
  slideNumber: { x: W - 0.9, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: THEME.colors.dk2 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: M, y: 0.25, w: W - 2 * M, h: 0.7, fontSize: 26, bold: true, color: C.text1, valign: "middle" }, text: "" } }] });

const txt = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, fontSize: 14, color: C.text1, margin: 0 }, o));
const card = (s, x, y, w, h, fill) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { color: fill } });
const stat = (s, x, y, w, big, small, fill = C.background2) => {
  card(s, x, y, w, 1.3, fill);
  txt(s, big, { x: x + 0.15, y: y + 0.1, w: w - 0.3, h: 0.6, fontSize: 28, bold: true, color: C.accent1, fontFace: THEME.headFontFace });
  txt(s, small, { x: x + 0.15, y: y + 0.68, w: w - 0.3, h: 0.55, fontSize: 11, color: C.text2 });
};

// ---------- 1. Pergunta e take away ----------
let s = pres.addSlide({ masterName: "CAPA" });
s.addText("Qual host do PCAD copia mais rápido entre RAM e GPU?", { placeholder: "title" });
txt(s, TAKE, { x: M, y: 2.85, w: W - 2 * M, h: 0.9, fontSize: 18, color: C.accent3 });
txt(s, "Henrique Hermany · Grupo H · CMP223 Análise de Desempenho · PPGC/UFRGS · 2026", { x: M, y: 4.8, w: W - 2 * M, h: 0.4, fontSize: 12, color: C.background2 });
s.addNotes(`Take away logo no início. ${TAKE} Os ${naoLideram.length} hosts com enlace Gen2/Gen3 não são os mais rápidos em nenhuma das 160 condições.`);

// ---------- 2. Como medimos ----------
s = pres.addSlide({ masterName: "CONTEUDO" });
s.addText("Como medimos: um projeto fatorial em 11 hosts", { placeholder: "title" });
stat(s, M, 1.15, 2.0, "11", "hosts do PCAD, cada um com uma GPU");
stat(s, M + 2.15, 1.15, 2.0, "160", "condições: 10 tamanhos × 2 memórias × 2 direções × 4 chamadas");
stat(s, M, 2.55, 2.0, String(resumo.jobs), "jobs Slurm em nó exclusivo (J de 12 a 115 por host)");
stat(s, M + 2.15, 2.55, 2.0, "30", "repetições por condição em cada job, em ordem sorteada");
const passos = ["Plano do experimento (JSON gerado por código)", "Jobs Slurm: compila e mede CUDA/HIP", "Verificação das medidas no próprio job",
  "Dados brutos com SHA-256 no Git", "R + ggplot no Guix: sumários, IC, gráficos", "Relatório e slides gerados por um comando"];
passos.forEach((p, i) => {
  const y = 1.15 + i * 0.6;
  s.addShape(pres.shapes.OVAL, { x: 5.1, y, w: 0.42, h: 0.42, fill: { color: C.accent1 }, line: { color: C.accent1 } });
  txt(s, String(i + 1), { x: 5.1, y, w: 0.42, h: 0.42, fontSize: 14, bold: true, color: C.background1, align: "center", valign: "middle" });
  txt(s, p, { x: 5.65, y: y - 0.02, w: 3.9, h: 0.46, fontSize: 13, valign: "middle" });
});
txt(s, "Métrica: tempo de uma transferência (µs), com sincronização ao fim de cada cópia.", { x: M, y: 4.0, w: 4.2, h: 0.6, fontSize: 12, color: C.text2 });
s.addNotes("Fatores e níveis fixados antes da coleta; J por host calculado no piloto para IC de ±5% da média. Fluxo à direita: da coleta até o slide, tudo reproduzível com um comando.");

// ---------- 3. Os hosts ----------
s = pres.addSlide({ masterName: "CONTEUDO" });
s.addText("Os 11 hosts, do pior para o melhor enlace PCIe", { placeholder: "title" });
const hdr = ["Host", "GPU", "PCIe", "Banda ref. (GB/s)", "1º lugar (de 160)"].map((t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 } } }));
const linhas = hosts.map((h) => [h.host, h.gpu, h.pcie.replace("$\\times$", "×"), h.banda_ref, h.mais_rapido].map((t, j) => ({
  text: String(t), options: { color: C.text1, bold: j === 4 && Number(t) > 0, fill: { color: Number(h.mais_rapido) > 0 ? THEME.colors.lt2 : THEME.colors.lt1 } } })));
s.addTable([hdr, ...linhas], { x: M, y: 1.05, w: 6.2, colW: [1.1, 1.5, 1.2, 1.2, 1.2], fontSize: 11, fontFace: THEME.bodyFontFace,
  border: { type: "solid", pt: 0.5, color: "CCCCCC" }, rowH: 0.3 });
card(s, 7.0, 1.05, 2.5, 3.9, THEME.colors.lt2);
txt(s, "O que a tabela mostra", { x: 7.15, y: 1.2, w: 2.2, h: 0.4, fontSize: 14, bold: true });
txt(s, `Os ${naoLideram.length} hosts com PCIe Gen2 ou Gen3 nunca são os mais rápidos. Todos os 1º lugares ficam com os hosts Gen4.`,
  { x: 7.15, y: 1.65, w: 2.2, h: 1.6, fontSize: 13 });
txt(s, "Comparamos sistemas completos: GPU, CPU, enlace e driver mudam juntos.", { x: 7.15, y: 3.4, w: 2.2, h: 1.2, fontSize: 12, color: C.text2 });
s.addNotes("A ordem desta tabela é a ordem de todos os gráficos. Fatores controlados, observados e não controlados estão no relatório.");

// ---------- 4. Resposta ----------
s = pres.addSlide({ masterName: "CONTEUDO" });
s.addText("A resposta depende do tamanho da cópia", { placeholder: "title" });
s.addImage({ path: path.join(E, "figuras", "F1s-ranking-slide.png"), x: M, y: 0.95, w: 7.0, h: 3.5 });
card(s, 7.7, 0.95, 1.8, 3.5, THEME.colors.lt2);
txt(s, faixas.map((f) => `${txtFaixa(f)}: ${f.host}`).join("\n"), { x: 7.82, y: 1.05, w: 1.6, h: 1.7, fontSize: 12, bold: true, color: C.accent1, paraSpaceAfter: 6 });
txt(s, `${lider1k.host}: ${n(lider1k.media, 2)} µs em 1 KiB. As AMD levam ${n(razaoAmd, 0)} vezes mais.`, { x: 7.82, y: 2.8, w: 1.6, h: 1.5, fontSize: 11 });
txt(s, "CPU→GPU, memória pinned, 1 chamada. Barra = média dos jobs; traço = IC95%; eixo começa em zero.", { x: M, y: 4.55, w: 7.0, h: 0.4, fontSize: 10, color: C.text2 });
s.addNotes(`Gráfico central. Em 256 MiB, ${lider256.host} chega a ${n(gb256, 1)} GB/s. O atlas com as 16 combinações está no anexo do relatório.`);

// ---------- 5. Por que a média e por que confiar ----------
s = pres.addSlide({ masterName: "CONTEUDO" });
s.addText("Por que a média, e por que confiar nas medidas", { placeholder: "title" });
s.addImage({ path: path.join(E, "figuras", "F2s-histogramas-slide.png"), x: M + 1.2, y: 0.95, w: 6.6, h: 2.75 });
const mesmoLider = Number(dec.lider_igual_media_mediana), nCond = Number(dec.condicoes);
stat(s, M, 3.75, 2.1, `${mesmoLider}/${nCond}`, "condições com o mesmo 1º lugar pela média e pela mediana");
stat(s, M + 2.3, 3.75, 2.1, `${dec.meta_5pct_atingida}/${dec.host_condicao}`, "combinações host × condição com IC de até ±5% da média");
stat(s, M + 4.6, 3.75, 2.1, `${resumo.reprovados}/${resumo.jobs}`, "jobs reprovados pela verificação (tendência ou deriva)");
txt(s, "A soma dos tempos tem significado (tempo total gasto), então vale a média (Jain, cap. 12).", { x: M + 6.95, y: 3.85, w: 2.05, h: 1.1, fontSize: 11, color: C.text2 });
s.addNotes("Histograma antes da média. Medidas assimétricas, mas o total tem significado. Jobs reprovados ficam guardados e são repostos pelo workload.");

// ---------- 6. Ficha ----------
s = pres.addSlide({ masterName: "CONTEUDO" });
s.addText("Ficha de cada host", { placeholder: "title" });
const hf = ["Host", "1 KiB (µs)", "256 MiB (GB/s)", "α (µs)", "β (GB/s)", "Pinned ganha em 256 MiB (ms)"].map((t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 } } }));
const lf = ficha.map((f) => [f.host, n(f.lat_1KiB_us, 2), n(f.vazao_256MiB_GBs, 1), n(f.alfa_us_por_chamada, 1), n(f.beta_GBs, 1), n(f.pageable_menos_pinned_256MiB_ms, 1)]
  .map((t) => ({ text: t, options: { color: C.text1 } })));
s.addTable([hf, ...lf], { x: M, y: 1.0, w: 6.4, colW: [1.0, 0.95, 1.05, 1.05, 0.85, 1.5], fontSize: 11, fontFace: THEME.bodyFontFace,
  border: { type: "solid", pt: 0.5, color: "CCCCCC" }, rowH: 0.29 });
card(s, 7.2, 1.0, 2.3, 3.95, THEME.colors.lt2);
txt(s, "Modelo: t = c₀ + α·K + B/β (α = custo por chamada; β = vazão)", { x: 7.32, y: 1.12, w: 2.1, h: 0.8, fontSize: 13, bold: true });
txt(s, [
  { text: `Cada chamada extra custa de ${n(Math.min(...alfas), 1)} a ${n(Math.max(...alfas), 1)} µs.`, options: { breakLine: true } },
  { text: `Pinned é mais rápido em 256 MiB nos 11 hosts: ${n(Math.min(...ganhos), 1)} a ${n(Math.max(...ganhos), 1)} ms a menos.`, options: { breakLine: true } },
  { text: `Nas AMD o modelo erra mais (erro mediano ${amdErro.map((e) => n(100 * e, 0)).join(" e ")}%).` }], { x: 7.32, y: 2.0, w: 2.1, h: 2.8, fontSize: 12, paraSpaceAfter: 8 });
s.addNotes("α e β iguais aos do caderno de modelos do projeto. Ganho do pinned medido pela diferença dentro do mesmo job (blocking, aula 21).");

// ---------- 7. Dificuldades ----------
s = pres.addSlide({ masterName: "CONTEUDO" });
s.addText("Dificuldades encontradas e como resolvemos", { placeholder: "title" });
const dif = [
  ["Saúde instável", "O tempo deriva dentro do job nas duas campanhas. Detectado pela verificação; job reposto."],
  ["Lunaris: job inteiro lento", "Job 833832 mais lento em pageable D2H. Investigado e relatado, sem remover dados."],
  ["Cidia com concorrência", "Teste dedicado e consulta aos administradores do PCAD."],
  ["Tupi4: meta exigia 2.039 jobs", "Precisão pela mediana por job, decidida antes da coleta."],
  ["Poti2 fora do ar", "Nó reiniciou durante a campanha 2. A fila espera e retoma sem perder dados."],
  ["Medir só a cópia", "Benchmark validado com casos adversariais: o tempo é o da transferência."]];
dif.forEach(([t, d], i) => {
  const x = M + (i % 3) * 3.05, y = 1.05 + Math.floor(i / 3) * 1.95;
  card(s, x, y, 2.85, 1.8, THEME.colors.lt2);
  txt(s, t, { x: x + 0.15, y: y + 0.12, w: 2.55, h: 0.45, fontSize: 14, bold: true, color: C.accent4 });
  txt(s, d, { x: x + 0.15, y: y + 0.6, w: 2.55, h: 1.1, fontSize: 12 });
});
s.addNotes("Cada dificuldade tem registro no Git (caderno e documentos datados).");

// ---------- 8. Conclusão ----------
s = pres.addSlide({ masterName: "CAPA" });
s.addText("Take away", { placeholder: "title" });
txt(s, TAKE, { x: M, y: 2.75, w: W - 2 * M, h: 0.7, fontSize: 16, color: C.accent3 });
txt(s, [
  { text: `Cópias pequenas: ${lider1k.host} (${n(lider1k.media, 1)} µs em 1 KiB); evitar as AMD (cerca de ${n(Math.min(...amd1k), 0)} µs).`, options: { bullet: true, breakLine: true } },
  { text: "Cópias grandes: usar memória pinned; hosts Gen4 chegam a 24–28 GB/s.", options: { bullet: true, breakLine: true } },
  { text: `Não fracionar: cada chamada extra custa ${n(Math.min(...alfas), 1)}–${n(Math.max(...alfas), 1)} µs.`, options: { bullet: true } }],
  { x: M, y: 3.45, w: W - 2 * M, h: 1.2, fontSize: 14, color: C.background1, paraSpaceAfter: 4 });
txt(s, "Reprodução: sbatch entrega-e3/construir.sbatch · Uso de IA (Claude, ChatGPT/Codex) declarado no relatório; interpretação e conclusões do autor.",
  { x: M, y: 4.85, w: W - 2 * M, h: 0.5, fontSize: 10, color: C.background2 });
s.addNotes("Fechar retomando a pergunta. Responder: qual host, em que regime e com que limite.");

(async () => {
  await pres.writeFile({ fileName: OUT });
  const { applyTheme } = require("./apply_theme.js");
  await applyTheme(OUT, THEME);
  console.log("ok", OUT, "|", TAKE);
})();
