#!/usr/bin/env python3
"""Cria um git bundle com TODO o histórico (commits, datas, autores, mensagens, ramos) e só os arquivos pequenos de
texto e código (sem tabelas .csv, registros .jsonl e hashes, que estão no último commit). Os arquivos grandes ou binários (dados brutos, PDFs, figuras, pacotes) saem do histórico, mas o
caminho de cada um continua listado em HISTORICO-GIT.txt; o conteúdo deles está no último commit ou tem SHA-256.

Uso, na raiz do repositório: python3 scripts/historico_filtrado.py <saida.bundle> [limite_bytes=100000]
Só biblioteca padrão. Saída: HISTORICO_FILTRADO_OK <bytes> <blobs mantidos> <blobs fora>.
"""
import os, subprocess, sys, tempfile

TEXTO = {'.md', '.txt', '.tex', '.bib', '.R', '.r', '.Rmd', '.py', '.sh', '.sbatch', '.cu', '.cpp', '.c', '.h', '.hpp',
         '.json', '.yml', '.yaml', '.scm', '.nix', '.lock', '.cfg', '.toml', '.mk', '.cff',
         '.mjs', '.js', '.cls', '.bst', '.gitignore', '.gitattributes', ''}
FORA = ('manuscript/', 'docs/historico/', 'historico/', 'reproducibility/evidence-archives/', 'presentation/', 'proposal/',
        'dados/', 'results/', 'campaigns/')   # evidências antigas e dados: listados em HISTORICO-GIT.txt
saida = sys.argv[1]
limite = int(sys.argv[2]) if len(sys.argv) > 2 else 100_000


def ext(caminho):
    base = os.path.basename(caminho)
    if base in ('Makefile', 'Snakefile', 'LICENSE', 'Dockerfile', '.gitignore', '.gitattributes'):
        return ''
    _, e = os.path.splitext(base)
    return e if e else '.semext'


# 1) Fluxo sem dados: commits com "M modo <sha> caminho"
fluxo = subprocess.run(['git', 'fast-export', '--all', '--no-data', '--signed-tags=strip', '--reencode=yes',
                        '--tag-of-filtered-object=drop'], check=True, capture_output=True).stdout
# 2) Varre o fluxo respeitando os blocos "data N" (mensagens podem conter qualquer texto)
linhas = []   # (tipo, conteúdo)
i = 0
usos = {}     # sha -> conjunto de caminhos
while i < len(fluxo):
    j = fluxo.index(b'\n', i)
    linha = fluxo[i:j]
    if linha.startswith(b'data '):
        n = int(linha[5:])
        linhas.append(('raw', fluxo[i:j + 1 + n]))
        i = j + 1 + n
        continue
    if linha.startswith(b'M ') and not linha.startswith(b'M 160000'):
        partes = linha.split(b' ', 3)
        caminho = partes[3].decode('utf-8', 'surrogateescape')
        if caminho.startswith('"'):
            caminho = caminho.strip('"')
        usos.setdefault(partes[2].decode(), set()).add(caminho)
        linhas.append(('M', partes))
    else:
        linhas.append(('raw', linha + b'\n'))
    i = j + 1
# 3) Tamanho de cada blob e decisão
shas = list(usos)
chk = subprocess.run(['git', 'cat-file', '--batch-check'], input='\n'.join(shas).encode() + b'\n',
                     check=True, capture_output=True).stdout.decode().splitlines()
tam = {l.split()[0]: int(l.split()[2]) for l in chk if len(l.split()) == 3}
manter = {s for s in shas if tam.get(s, limite + 1) <= limite and all(ext(c) in TEXTO and not c.startswith(FORA) for c in usos[s])}
marca = {s: 50_000_000 + k for k, s in enumerate(sorted(manter))}   # longe das marcas dos commits do fast-export
# 4) Novo fluxo: blobs mantidos com marca, depois os commits com as referências trocadas
with tempfile.TemporaryDirectory(dir=os.path.expanduser('~')) as d:
    novo = os.path.join(d, 'fluxo')
    with open(novo, 'wb') as out:
        cat = subprocess.Popen(['git', 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        for s in sorted(manter):
            cat.stdin.write(s.encode() + b'\n'); cat.stdin.flush()
            cab = cat.stdout.readline().split()
            n = int(cab[2]); conteudo = cat.stdout.read(n); cat.stdout.read(1)
            out.write(b'blob\nmark :%d\ndata %d\n' % (marca[s], n) + conteudo + b'\n')
        cat.stdin.close(); cat.wait()
        for tipo, c in linhas:
            if tipo == 'raw':
                out.write(c)
            else:
                s = c[2].decode()
                if s in marca:
                    out.write(b' '.join([c[0], c[1], b':%d' % marca[s], c[3]]) + b'\n')
    repo = os.path.join(d, 'repo.git')
    subprocess.run(['git', 'init', '-q', '--bare', repo], check=True)
    with open(novo, 'rb') as f:
        subprocess.run(['git', '--git-dir', repo, 'fast-import', '--quiet'], stdin=f, check=True)
    subprocess.run(['git', '--git-dir', repo, 'gc', '-q', '--aggressive', '--prune=now'], check=True)
    subprocess.run(['git', '--git-dir', repo, 'bundle', 'create', os.path.abspath(saida), '--all'], check=True,
                   capture_output=True)
print(f'HISTORICO_FILTRADO_OK {os.path.getsize(saida)} {len(manter)} {len(shas) - len(manter)}')
