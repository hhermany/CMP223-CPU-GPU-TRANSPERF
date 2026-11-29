# Atualiza o estado das linhas do CHECKLIST que ainda falavam da campanha de 28/10 ou da campanha 2 (29/11).
# Só muda a última coluna (estado) e as seções de ordem e de corte; as peças e as bases ficam como estão.
p = "entrega-e3/CHECKLIST.md"; L = open(p, encoding="utf8").read().split("\n")
B = "campanha 3, build 841833"
novo = {
 "1": f"✔ {B} · no corpo como F10 (item 33)",
 "2": f"✔ {B}",
 "3": f"✔ {B} · falta o parágrafo do Henrique (05a)",
 "6": f"✔ {B} · meta em 1.751 de 1.760",
 "7": f"✔ {B} · verificação dentro do job: 57 de 485 reprovados e repostos",
 "8": "pronta para revisão (29/11): `caderno/caderno-e3.Rmd` completo (seções 1 a 10: pergunta, verificação, forma, ranking, competição, dois picos, configuração média, diferenças no mesmo job, NUMA, modelo, testes registrados, reprodução, achados), tema comum e eixos desde zero · falta o texto do autor nos campos \"Interpretação do autor\"",
 "12": f"✔ {B}", "13": f"✔ {B}", "14": f"✔ {B}", "15": f"✔ {B}",
 "17": f"✔ {B} · no relatório (seções 5.6 a 5.8) e no caderno (6b)",
 "19": "✔ renderizado no build (`CADERNO_OK`) · falta o texto do autor (ver item 8)",
 "21": f"✔ {B} · no relatório (5.1) e no caderno (4b)",
 "22": f"✔ {B}",
 "29": "✔ teste integrado, piloto do aquecimento (R = 0, Jain) e campanha 3 concluída (485 jobs, 428 aprovados, 22 a 24/11)",
 "32": f"✔ versão escolhida pelo autor em 22/11 (F10 + A10, F8 grande, F8 pequeno, F5; F9 fora do corpo), {B}",
 "39": "em uso · A2 encerrado (causa não confirmada: P1 2 de 4, P2 não), A6 decidido (nó, não código), A11 a A13 registrados",
}
for i, l in enumerate(L):
    if l.startswith("| ") and l.count("|") >= 6:
        n = l.split("|")[1].strip()
        if n in novo:
            c = l.split("|"); c[-2] = " " + novo[n] + " "; L[i] = "|".join(c)
s = "\n".join(L)
s = s.replace("5. Piloto para escolher o número de passadas de aquecimento (item 29).", "5. ✔ Piloto para escolher o número de passadas de aquecimento (item 29).")
s = s.replace("6. Campanha 3 nos 11 hosts (item 29).", "6. ✔ Campanha 3 nos 11 hosts (item 29).")
s = s.replace("7. Relatório e slides a partir dos da E2, corrigindo cada linha de `norte-etapa2.md` (itens 9, 10, 23, 24).",
              "7. Relatório e slides a partir dos da E2, corrigindo cada linha de `norte-etapa2.md` (itens 9, 10, 23, 24): em andamento; o que falta está em `CONFERENCIA-FINAL.md`.")
s = s.replace("- O relatório tem 31 páginas.", "- Histórico (21/11): o relatório tinha 31 páginas. Em 29/11: o texto vai até a página 17 (referências começam na 17), depois da seção dos dois picos; o corte final é do autor (Discussão, Conclusões e Uso de IA).")
s = s.replace("## Resultados dos itens 12 a 15 (campanha de 28/10, jobs aprovados)", "## Resultados dos itens 12 a 15 (histórico: campanha de 28/10, jobs aprovados; os valores atuais estão no relatório e no caderno)")
s = s.replace("**Para retomar o trabalho, leia só este arquivo.**", "**Para retomar o trabalho, leia este arquivo e `CONFERENCIA-FINAL.md` (conferência completa de 29/11: enunciado, feedback do Lucas, pedidos do autor, pendências por dono e a cola dos achados para a apresentação).**")
open(p, "w", encoding="utf8").write(s)
print("CHECKLIST_OK")
