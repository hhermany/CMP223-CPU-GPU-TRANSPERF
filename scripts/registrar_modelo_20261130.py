# Registro de 30/11: o modelo do experimento (Aula 25). Lê os números do build (numeros.csv), não digita.
import csv, subprocess, sys
job = sys.argv[1]
v = {r["macro"]: r["valor"] for r in csv.DictReader(open("entrega-e3/tabelas/numeros.csv", encoding="utf8"))}
g = lambda k: v.get(k, "?")
c = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
res = (f"modelo físico com custo por chamada dependente do pedaço B/K (6 classes): erro mediano {g('nMFErroSeis')}% nos jobs fora do ajuste, "
       f"{g('nMFParSeis')} parâmetros; 3 parâmetros: {g('nMFErroHockney')}%; só estatístico (ANOVA podada em 1%, {g('nMFParAnovaUm')} parâmetros): "
       f"{g('nMFErroAnovaUm')}%; alocação de log t: B {g('nMFVarB')}%, K {g('nMFVarK')}%, B×K {g('nMFVarBK')}%, host {g('nMFVarHost')}%")
open("docs/CADERNO-ETAPA3-PILOTO-P20.md", "a", encoding="utf8").write(f"""
## 30/11/2026: o modelo do experimento (Aula 25)

Na aula de 30/11 o professor disse que construir o modelo do experimento é o mais importante da disciplina, será cobrado na E3 e tem de estar na conclusão (anotação `AULA 30-11`; slides 16 a 31 da Aula 25). O modelo existia (seção 5.7), mas como verificação, não como resultado central. Feito: `entrega-e3/R/modelo_final.R` compara a família estatística (ANOVA em log t, poda pela fração da variação, porque com dezenas de milhares de réplicas todos os termos têm três asteriscos) com a física (custo fixo + custo por chamada + bytes/banda, peso 1/t²), sem e com o custo por chamada por classe de pedaço, e um segundo regime de banda; validação nos jobs pares. Resultado (build {job}, commit {c}): {res}. O segundo regime de banda reduz pouco o erro ({g('nMFErroSeisBanda')}%) e não entra (parcimônia). Texto: seção 5.7 "O modelo do experimento", resumo, Figura M9 (corpo) e M8 (complementar), caderno 7b, slide 5. Pedido de revisão: `docs/PEDIDO-REVISAO-CODEX-MODELO-20261130.md`.
""")
open("docs/ACHADOS-E3.md", "a", encoding="utf8").write(f"""
### A14 (30/11): o modelo do experimento
t = c0 + α(B/K)·K + B/β, por host × memória × direção, ajustado por mínimos quadrados ponderados: {res}. Escolha por parcimônia e validação fora do ajuste (`modelo-final-comparacao.csv`). O modelo vale na faixa medida; a causa física da mudança do custo com o pedaço não foi confirmada (A2). Seção 5.7, slide 5, caderno 7b. Pronto para revisão (build {job}).
""")
p = "entrega-e3/CHECKLIST.md"; s = open(p, encoding="utf8").read()
s += f"""
## Item 42 (30/11): o modelo do experimento (Aula 25)

Pedido do professor na aula de 30/11: construir e explicar o modelo do experimento, com ele na conclusão. Estado: pronta para revisão (build {job}, commit {c}): `entrega-e3/R/modelo_final.R`, seção 5.7, resumo, M9, M8, caderno 7b, slide 5. Falta: revisão do Codex (`docs/PEDIDO-REVISAO-CODEX-MODELO-20261130.md`) e o modelo na conclusão (seção 07, texto do autor; perguntas em `docs/PERGUNTAS-GUIA-AUTOR.md`).
"""
open(p, "w", encoding="utf8").write(s)
p = "docs/PERGUNTAS-GUIA-AUTOR.md"; s = open(p, encoding="utf8").read()
a = "- O que você aprendeu sobre avaliação de desempenho que levaria para outro trabalho?"
assert a in s
s = s.replace(a, a + f"""
- **Obrigatório (aula de 30/11): o modelo do experimento na conclusão.** Em uma ou duas frases: o tempo de uma cópia é
  t = c0 + α·K + B/β, em que o custo de cada chamada α depende do tamanho do pedaço B/K; o modelo prevê os jobs que não
  entraram no ajuste com erro mediano de {g('nMFErroSeis')}% (contra {g('nMFErroHockney')}% sem o pedaço e {g('nMFErroAnovaUm')}% de um modelo só
  estatístico). O que isso diz a quem programa: o custo de cada chamada e a banda são os dois números que importam, e o
  modelo dá os dois para cada máquina (seção 5.7).""")
open(p, "w", encoding="utf8").write(s)
print("REGISTRO_MODELO_OK")
