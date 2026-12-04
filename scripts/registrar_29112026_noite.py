# Registro do trabalho de 29/11 à noite: slides com texto maior e IA no slide 8, ensaio do pacote, seção 08.
p = "entrega-e3/CONFERENCIA-FINAL.md"; s = open(p, encoding="utf8").read()
rep = [
 ("| PRES 6: fonte pequena, informação densa | 8 slides, a maior parte do texto entre 14 e 20 pt; mas o slide 7 usa 13 e 11 pt, o slide 8 tem uma linha em 12 pt, e o texto dentro das figuras dos slides 2 e 4 é pequeno no projetor | ⏳ (P3) |",
  "| PRES 6: fonte pequena, informação densa | 8 slides, texto entre 14 e 20 pt em todos (slide 7 passou de 13 e 11 para 14 pt em 29/11); figuras dos slides 2 e 4 refeitas em versão de slide com letra maior (D1s, F10s) | ✔ |"),
 ("| Uso de IA documentado no relatório **e na apresentação**, com os 6 itens | ⏳ | relatório: seção 9 com os 6 itens (falta o item 5 do autor); slide 8 só remete à seção 9 (ver P4) |",
  "| Uso de IA documentado no relatório **e na apresentação**, com os 6 itens | ⏳ | relatório: seção 9 com os 6 itens (falta o item 5 do autor); slide 8 com os 6 itens em uma linha cada (29/11) |"),
 ("| Claude | Slides: aumentar o texto das figuras dos slides 2 e 4 e pôr os 6 itens de uso de IA no slide 8 (seção 4, itens P3 e P4) | depois da sua resposta sobre P3 |",
  "| Claude | ✔ Slides: texto maior nas figuras dos slides 2 e 4, slide 7 em 14 pt, 6 itens de IA no slide 8 (29/11) | feito |"),
]
for a, b in rep:
    assert s.count(a) == 1, a[:60]; s = s.replace(a, b)
s += """
## 7. Trabalho de 29/11 à noite

- **Slides (P3, P4):** versões de slide das figuras com letra maior (`D1s-desenho-slide.png` refeita, `F10s-tempo-3-tamanhos-slide.png` nova, em `entrega-e3/R/diagrama_doe.R` e `competicao.R`); slide 7 em 14 pt; slide 8 com os 6 itens de uso de IA. Deck gerado de novo a partir do build 841913; `validate.py` sem erro.
- **Seção 08 do relatório:** passou a apontar o caderno da E3 (`entrega-e3/caderno/caderno-e3.Rmd`) e os comandos de reprodução; antes apontava só os cadernos da campanha de 28/10.
- **Ensaio do pacote (job do `scripts/ensaio_tamanho_pacote.sbatch`):** pacote principal sem `dados/` = 145 MB; sem `dados/`, `manuscript/` (material da E2 e das calibrações) e `reproducibility/evidence-archives` = 43 MB; histórico do Git (`git bundle` do `etapa3`) = 895 MB, verificado. Os dados brutos (727 MB) e o pack Guix (502 MB) já saem em arquivos separados. Para a decisão D2/D3: se o Moodle aceitar 145 MB, o principal vai inteiro; se não, o principal enxuto (43 MB) vai ao Moodle e o resto (dados, pack, histórico e as duas pastas) à RNP, com o link e os SHA-256 no README.
- **Apoio ao autor:** `docs/PERGUNTAS-GUIA-AUTOR.md` (perguntas e números para 05a, 07, 09 e o caderno) e `docs/historico/PROPOSTA-CORTE-15-PAGINAS.md` (cinco movimentos para o complementar, cerca de 2,3 páginas; o relatório tem 19 páginas e as referências começam na 18).
"""
open(p, "w", encoding="utf8").write(s)
p = "entrega-e3/CHECKLIST.md"; L = open(p, encoding="utf8").read().split("\n")
for i, l in enumerate(L):
    if l.startswith("| 10 | Slides"):
        c = l.split("|"); c[-2] = " refeitos sobre o deck da E2; 29/11: figuras de slide com letra maior (D1s, F10s), slide 7 em 14 pt, 6 itens de IA no slide 8 · pronta para revisão "; L[i] = "|".join(c)
open(p, "w", encoding="utf8").write("\n".join(L))
print("REGISTRO_OK")
