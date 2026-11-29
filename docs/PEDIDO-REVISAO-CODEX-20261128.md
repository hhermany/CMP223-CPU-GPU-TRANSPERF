# Pedido de revisão ao Codex, 28/11/2026

Base: commit 2ff43c7, campanha 3 (`entrega-e3/CAMPANHA-FINAL.txt`), build 841831. Revisar e registrar achados em `~/cmp223-revisao/ACHADOS.md` (R-021 em diante).

## O que mudou desde 22/11
1. Build preso à campanha 3 (`CAMPANHA-FINAL.txt` + trava; A12): conferir que nenhuma tabela ou figura vem da campanha de 28/10 sem dizer.
2. Material complementar (c1) sem número digitado: `R/complementares.R`, auditoria `--estrito` cobrindo 0*.tex e c1*.tex.
3. Teste do limiar (pedaço de 16 KiB, P1/P2) e A/B de versões: texto em 05 e 06; conferir que "não confirmado" está dito como tal.
4. Dois picos (item 4, A13): `R/picos.R`, texto em 05a, figuras P1 (corpo) e P2 (c1). Conferir as regras, a ordem das explicações e se o texto não afirma causa física.
5. Cópia limpa (item 20): a verificação de 28/10 agora é regenerada no build (falha do job 841827).
6. Slides refeitos sobre o deck da E2 (item 10).

## Commits desde 22/11
```
2ff43c7 Build 841831 sobre a campanha 3: dois picos (PICOS_OK, NUMEROS_OK 389, AUDITORIA_NUMEROS_OK)
8df5ff2 E3 item 4: por que ha dois picos (picos.R, macros, texto 05a, figuras P1/P2); copia limpa regenera a verificacao de 28/10 (841827)
5e6cc2a Build 841826 sobre a campanha 3: limiar encerrado (P2 com Sirius)
b70fa0e R-019/item 20: teste de copia limpa usa a campanha da entrega (CAMPANHA-FINAL.txt), nao 28/10
a6f6426 R-018: sementes de 28/10 descritas com precisao (ordem e padrao de integridade; campanha final sem sobreposicao); R-020: auditoria-eixos com F10, A10, M1-M7, G4 e destinos atuais
c805190 Dados brutos do A/B (841310, 841311) e referencias de host do Poti2 e do Tupi4 (preflight da campanha 3), que estavam fora do Git
034c1f0 Limiar encerrado: P2 nao confirmada no Sirius (degrau inverte sem incluir zero); 5.5 ajustada
22e32d9 Slides: slide 5 com o resultado do limiar (2 de 4, causa nao confirmada); notas do slide 7 com o A/B; deck regerado (build 841724)
6549628 Build 841724 sobre a campanha 3: limiar P1 2 de 4, P2 Lunaris
802abd5 numeros-permitidos: classes do histograma no complementar
169a753 Corte do relatorio: F2, F3, tabela de dispersao e F4 para o material complementar (corpo 18 -> 16 paginas)
3a9e8bf Limiar: P1 em 2 de 4 NVIDIA (nao confirmada pelo criterio registrado); P2 nao confirmada no Lunaris; A/B Tupi4 confirma no, nao codigo; 5.5 por macros
da27d2e A/B Poti2 (841311): mesmas medidas nas duas versoes; causa e o no, nao o codigo; 06 e achados A6 atualizados
5c7bc59 Build 841412 sobre a campanha 3: macros do limiar (P1 no Grace2)
5a213d2 ACHADOS A2: P1 confirmada no Grace2
356a458 Limiar do pedaco: P1 confirmada no Grace2 (salto de 20 para 24 KiB, job 841411); texto 5.5 por macro
4613c68 Item 11: teste do pacote final PACOTE_OK (841385); falta o PDF do relatorio
8f62549 Deck da entrega (campanha 3) no Git; checklist 40-41 e caderno: auditoria do complementar e trava da campanha
bae44ff Build 841378 sobre a campanha 3 (campanha3-20261122): substitui as saidas da campanha de 28/10 commitadas por engano em 88e9cc0 e 39b83b0
3dc5180 Slides: deck rejeitado de 21/11 movido para arquivo-rejeitado-20261121 (sem apagar)
3ab4b17 Build: campanha 3 como padrao em entrega-e3/CAMPANHA-FINAL.txt, com trava (builds 841348/841350/841377 rodaram por engano a campanha de 28/10)
15e6836 Material complementar: numeros da campanha final por macro, campanha de 28/10 e complementares por diferenca (complementares.R), tabelas de precisao/ficha/resposta/complementares atualizadas, alocacao M7; auditoria cobre o c1
33ef1f7 D1s regenerada (job 841352)
679f980 D1s: titulos mais curtos e menores (fonte do no mais larga cortava o titulo)
39b83b0 Build 841350: figuras de slide D1s, G1s, G3s (CONTRASTES_OK, DIAGRAMA_OK, AUDITORIA_NUMEROS_OK)
4432766 Slides 2 e 6: versoes para slide do diagrama D1 e dos contrastes G1/G3 (3 hosts, fonte grande)
88e9cc0 Build 841348 sobre a campanha 3 (ENTREGA_E3_DADOS_OK, CADERNO_OK, AUDITORIA_NUMEROS_OK)
6d04f59 Limitacoes: sementes (B17) e Poti2/Tupi4 em aberto; slide 7 com as dificuldades da E3; submissao do limiar em rodizio
cbb58b8 Caderno e checklist: builds travados, correcoes, build completo
394de9b Build 841337 sobre a campanha 3 (ENTREGA_E3_DADOS_OK, CADERNO_OK, AUDITORIA_NUMEROS_OK)
e008aa7 Slides: titulo do slide 6 cabia cortado
33c4bfc Caderno: include_graphics com rel_path = FALSE (841336)
c81b060 Caderno: include_graphics vetorizado (841334 falhou no render), tabelas da investigacao dos residuos; teste 3 com dados reais
cd5691a M5/M6 com o modelo corrigido (custo por chamada por classe de pedaco): intervalo de predicao honesto
089b8e9 R no Guix com 1 thread de BLAS (env -i apagava a variavel; 841307/841318 travados em no carregado)
acfa1cf Teste do limiar: mesma GPU da campanha 3 (pci-bus-id do pacote), submissao respeitando o limite de jobs do usuario
a39d1f4 Investigacao dos residuos: 5 testes (experimento x modelo), modelo com custo por chamada por tamanho de pedaco, G4, fator B/K declarado; tabela no relatorio e slide 5; plano do teste do limiar registrado antes da coleta; teste A/B Poti2/Tupi4; BLAS com 1 thread no build
dcbae00 Anotacoes de 23/11 e 25/11 aplicadas: M5/M6 (IC e predicao nos 11 hosts), interacoes de dois fatores, confint e plot() no caderno, Cook; F5 com teto PCIe; procedencia nas legendas; perguntas-guia do autor
9b73c05 Build 841302 sobre a campanha 3: tabelas, figuras, numeros e caderno
48766aa Campanha 3: dados brutos unidos (485 jobs, 11 hosts; UNIAO.json e SHA256SUMS)
46c4911 Relatorio: numeros da campanha final por macro (sem numeros digitados), Holm e alocacao de variacao no pipeline, auditoria de numeros no build; detalhes de ambiente, dimensionamento e comparacoes no material complementar
bebbcba Modelo linear revisto (Aulas 23 a 25): WLS com IC, diagnostico de residuos, interacao host e regimes pageable; fontes aulas 23-25; slides E3; c1 sem razoes
9469387 Item 9: todo número do relatório vem de numeros.tex (gerado por entrega-e3/R/numeros.R); afinidade NUMA como diferença de tempo; seção de verificação com a campanha 3; construir falha se faltar macro
3cf1ab9 Regras: causas reais das notas da E2 (e-mail do professor, 24/11); pacote confere que tudo o que relatório, slides e README citam está no .tgz; união dos dois snapshots da campanha 3
```

## Achados R-017 a R-020: corrigidos, para fechar
- R-017: F10 presente no relatorio e compila (build 841833).
- R-018: secao 06 corrigida (sementes B17), commit a6f6426.
- R-019: copia limpa com a campanha 3 reproduz: job 841832, tabelas iguais, 0 diferentes. O job 841827 falhou porque a verificacao de 28/10 e gerada e fica fora do Git; corrigido em 8df5ff2 (o build a regenera).
- R-020: docs/regras/auditoria-eixos.md atualizado, commit a6f6426.
