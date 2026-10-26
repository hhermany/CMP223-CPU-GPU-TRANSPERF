# Fechamento da apresentação de dez minutos

Pedido do autor: incorporar o comparativo e os achados anexados em **9–10 slides totais**, usando o modelo mais recente do VS Code, e entregar PPTX/PDF após conferência.

Resultado: dez slides, sem apêndices; roteiro de 9min20s. Métodos e fontes completos nas notas. Modelo por caminho, data e hash em `modelo.json`.

## Quantos jobs?

| Pergunta | Resposta no recorte |
|---|---|
| Novos jobs para entregar a parcial da Etapa 2? | **Zero.** A seção 3 pede progresso e validação com resultados preliminares. |
| Orçamento do piloto prospectivo? | **20 por configuração**, N30; onze configurações = **220**. |
| Quantos completos e quantos faltam no piloto? | **15 completos / 72.000 observações; 205 por concluir**. Fila vazia em 26/10 às 19h05 BRT. |
| Quantos jobs na campanha final? | Ainda não fixado. Dimensionar por host com variância e custo do piloto, antes da coleta final. |
| Os J históricos 20/48/21/28/63/22 são esse orçamento? | Não. São projeções condicionais v2 com J3, N30, pior condição e sensibilidade de variância ×1,2. |

O piloto J20 usa orientação de Kalibera/Jones (§9.1) e critério próprio explícito: sob normalidade, o limite superior individual de 95% de σ deve ser no máximo 1,4 vezes o desvio observado. O menor P é 19; arredonda-se a 20, com fator 1,3704. A tolerância 1,4 é escolha declarada de planejamento, não regra de Jain ou garantia simultânea para 160 condições. N30 é inicial; rever N/J pelo custo e pelos níveis de variação. A campanha final terá amostra/seed fixadas antes da coleta, com o piloto fora da estimativa final.

## Correções desta entrega

- Dez slides com os sete compromissos e as onze configurações; detalhes nas notas, sem apêndices.
- Modelo cinza/vermelho do VS Code restaurado; capa, fundo, logo e rodapés preservados.
- Histograma e precisão dos experimentos, duas séries nativas conferíveis e sete tabelas editáveis.
- Recorte final do lote já enviado preservado por hash; nenhuma nova submissão nesta revisão.
- PDF com as mesmas dez páginas, revisão visual e entrada única atualizada no Git.

## Evidência

`notas.json`: roteiro e método por slide. `apresentacao.json`: revisão estrutural, visual e numérica. `pacote.json`: recibo da extração/reexecução, após congelamento em commit. Recibos valem somente para seus hashes/commit.

Resultado preliminar, independência não estabelecida por IDs de jobs, precisão global não alcançada nas bases J3 e modelos globais inadequados continuam declarados. Revisão/ensaio do autor e envio ao Moodle não são simulados.

O pacote validado tem 2440 arquivos e usa a fonte `d50bcc6f68f4bcc1a9d6c0d5df28fa624991db43`. O commit posterior registra este recibo/estado e não é falsamente apresentado como incluído no arquivo. Hash do `.tgz`: `a1be9568558004ebf54d96ab72b40039f65dfd9003ba21ce8fb92f641623bd97`.
