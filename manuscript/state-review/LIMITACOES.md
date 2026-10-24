# Diagnóstico exploratório de estado
24 baterias de 24 planejadas, 32 condições, 60 repetições; consultar blocos por plataforma no índice. Quatro braços CPU livre/fixa × observador desligado/ligado.
Efeito positivo indica maior latência. IC95% t das diferenças log entre jobs por condição, df=blocos-1: largos, individuais e sem correção de multiplicidade.
Dois ou três blocos não garantem independência nem equivalência. Bloco3 lunaris, quando disponível, é de outra data por interrupção do controlador.
Fixar primeira CPU permitida não é pinning NUMA próximo da GPU; não confundir as políticas.
Amostras de estado não têm ligação temporal exata com cada linha CSV; sensores misturados não estabelecem causa térmica.
Previous_size refere-se à condição medida anterior na ordem registrada; há alocação/aquecimento/validação entre medidas. Não equivale à última operação GPU nem prova causalidade de cache/alocador.
Associação com predecessor é exploração pós-piloto; validação retém bloco/seed completo, sem compartilhar a mesma ordem entre treino e teste. Não aumentar N para esconder multimodalidade.
Não remover extremos; não ajustar N pela significância. Resultados não são campanha formal.
