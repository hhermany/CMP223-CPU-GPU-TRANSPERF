# Passagem para outra IA no Mac do autor: slides da Etapa 2 e outras tarefas (02/11/2026)

Leia antes: `docs/historico/RETOMADA-ETAPA3-20261101.md` (seção 0) e `docs/historico/AVALIACAO-ETAPA2-20261102.md`.

## Regras do projeto (do autor)

- **Git:** commits e pushes só no PCAD (`~/cmp223-etapa3`). O clone do Mac só recebe. **Não faça commit nem push no
  Mac.** Arquivos que você criar no Mac (PPTX, PDF) ficam no Mac até o autor decidir como versioná-los.
- **Nenhuma informação de empregador** do autor em nenhum material. E-mail: sempre e só `hhhermany@gmail.com`.
- **Números:** só os que estão em `report/sections/*.tex`, `report/tabelas/*.tex` ou `docs/historico/AVALIACAO-ETAPA2-20261102.md`.
  Não arredonde de outro jeito nem invente. Na dúvida, deixe `[CONFERIR]` no slide.
- **Texto simples**, sem excesso de prosa. Português. Unidades: KiB, MiB, GB/s, µs, como no relatório.
- **Entrega no Moodle:** só o autor, até 08/11/2026, 23h59. Apresentações em 09 e 11/11.

## Atualização de 03/11/2026: o deck já existe

O deck denso de 10 slides está pronto: `presentation/etapa2-final/CMP223-Etapa2-Apresentacao.pptx`, com as falas,
os números e as perguntas prováveis nas notas do orador. A fonte do conteúdo é `scripts/deck_etapa2_conteudo.py`, e o
deck é gerado no PCAD. Se você ajustar o visual no Mac, faça numa cópia e não altere os números. O rascunho da Etapa 3
está em `historico/presentation-etapa3-novembro/`.

## Tarefa principal (histórico): deck de 10 slides (cerca de 9 minutos)

| Item | Onde |
|---|---|
| Roteiro (slides, figuras, tempos, falas, perguntas) | `presentation/etapa2-final/ROTEIRO.md` |
| Modelo visual (manter fundo, faixa, fontes, rodapé, marca INF/UFRGS) | `presentation/etapa2/CMP223-Etapa2-Entrega.pptx` (último deck entregue, 30/10) e `presentation/etapa1/CMP223-Etapa1-PPT.pptx` |
| Figuras para slides (PNG, 200 dpi, fundo branco) | `report/figuras/png/` |
| Mesmas figuras em PDF vetorial | `report/figuras/*.pdf` |
| Tabela de resposta (slide 4) | `report/sections/05-resultados.tex`, tabela `tab:resposta` |
| Ficha por configuração | `report/tabelas/ficha.tex` e `manuscript/etapa3-formal/resposta/ficha-configuracoes.csv` |
| Hipóteses do Cidia (slide 8) | `diagnosticos/cidia-banda-20261102/RESULTADO.md` |
| Dificuldades (slide 9) | `report-etapa2/sections/10-andamento.tex`, tabela `tab:dificuldades` |

Saídas esperadas, no Mac: `presentation/etapa2-final/CMP223-Etapa2-Apresentacao.pptx` (editável, falas nas notas do
orador) e o PDF correspondente. Um slide por ideia; no máximo uma figura por slide; título que diga a conclusão
(por exemplo, "O sistema importa mais que a GPU"), não o assunto.

**Ponto obrigatório no slide 8 (Cidia):** a investigação tem um limite. Como usuário, `lspci -vvv` responde
*access denied*, e MaxPayload e MaxReadReq só um administrador lê. Isso fica como informação e pedido aos
administradores do PCAD, não como pedido ao professor.

## Outras tarefas possíveis no Mac

- **Overleaf:** os zips estão em `~/Downloads/CMP223-Overleaf/`. Se estiverem mais antigos que o commit atual, peça
  ao autor zips novos (são gerados no PCAD por `scripts/empacotar_overleaf.py`). Importação: New Project → Upload
  Project. Arquivo principal: `main.tex` (Etapas 1 e 2) e `relatorio.tex` (Etapa 3). Compilador: pdfLaTeX + BibTeX.
- **Revisão de texto:** marcadores `\acompletar{...}` em vermelho são pendências: Hype5 e Poti2, DOI, avaliação
  pessoal do autor, declaração de uso de IA.

## Estado em 02/11/2026, noite

- Campanha formal concluída e analisada; o relatório responde à pergunta fator por fator.
- Complementares completas em 10 hosts (Hype5 terminou em 02/11, noite). Teste da cópia pela CPU em 8 hosts (P2 compatível).
- Na fila: Tupi4 (cópia pela CPU e IOMMU). Saude: nó travado (job 835030), depende dos administradores.
- Poti2 fora do ar desde 29/10/2026 (`Node unexpectedly rebooted`).
