"""Entrada atual do empacotador; implementação legada permanece no histórico Git.

A versão atual usa estado/conteúdo versionados, não snapshots antigos de fila,
e verifica uma extração real. Não aceita o recorte legado --analysis.
"""
from preparar_candidata_revisada import main

if __name__ == '__main__':
    main()
