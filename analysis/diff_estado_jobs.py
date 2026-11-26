#!/usr/bin/env python3
"""Compara o estado do nó registrado por dois grupos de jobs (só lê os pacotes).

Uso: python3 analysis/diff_estado_jobs.py <pacote-A.tar.gz>[,<outro>...] <pacote-B.tar.gz>[,<outro>...]
Lê state-before.json, state-after.json, cmdline.txt, lsmod.txt, nvidia-smi.txt e pcie_query.txt de cada pacote
(inclusive dentro do .tar.gz interno), achata os JSON em chave=valor e lista as chaves cujo valor é o mesmo em todos os
jobs de um grupo e diferente no outro (constantes por grupo que mudaram). Ignora campos que variam por natureza
(horário, PID, contadores, cgroup do job).
Motivo (26/11/2026): Poti2 e Tupi4 ficaram mais lentos a partir de 1 MiB na campanha 3; procurar o que mudou no nó.
"""
import io, json, re, sys, tarfile

ALVOS = ('state-before.json', 'state-after.json', 'cmdline.txt', 'lsmod.txt', 'nvidia-smi.txt', 'pcie_query.txt')
VOLATIL = re.compile(r'(?i)(time|date|utc|pid|uptime|jiffies|count|stat|loadavg|idle|irq|softirq|ctxt|intr|btime|'
                     r'processes|procs|cgroup|job|slurm|memfree|memavailable|cached|buffers|dirty|anon|slab|pages|'
                     r'nr_|pgfault|pgmaj|cur_freq|temperature|temp|power\.draw|fan|psi|pressure|avg|total=|some|full|'
                     r'uuid|serial|inode|kb|bytes|used|free|clocks\.(sm|mem|gr)|utilization|energy)')


def achata(x, pre=''):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from achata(v, f'{pre}.{k}' if pre else str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from achata(v, f'{pre}[{i}]')
    else:
        yield pre, str(x)


def textos(tf, prof=0):
    for m in tf.getmembers():
        if not m.isfile():
            continue
        base = m.name.rsplit('/', 1)[-1]
        if base in ALVOS:
            yield base, tf.extractfile(m).read().decode('utf-8', 'replace')
        elif base.endswith('.tar.gz') and prof == 0:
            yield from textos(tarfile.open(fileobj=io.BytesIO(tf.extractfile(m).read())), 1)


def estado(pacote):
    d = {}
    for base, txt in textos(tarfile.open(pacote)):
        if base.endswith('.json'):
            try:
                for k, v in achata(json.loads(txt)):
                    d[f'{base}:{k}'] = v
            except json.JSONDecodeError:
                pass
        else:
            for i, linha in enumerate(l.strip() for l in txt.splitlines() if l.strip()):
                if base == 'lsmod.txt':
                    d[f'lsmod:{linha.split()[0]}'] = 'carregado'
                elif base == 'nvidia-smi.txt' and ':' in linha:
                    k, v = linha.split(':', 1)
                    d[f'nvidia-smi:{k.strip()}'] = v.strip()
                else:
                    d[f'{base}:{i}'] = linha
    return d


def main():
    ga = [estado(p) for p in sys.argv[1].split(',')]
    gb = [estado(p) for p in sys.argv[2].split(',')]
    chaves = set().union(*ga, *gb)
    n = 0
    for k in sorted(chaves):
        if VOLATIL.search(k):
            continue
        va = {g.get(k, '(ausente)') for g in ga}
        vb = {g.get(k, '(ausente)') for g in gb}
        if len(va) == 1 and len(vb) == 1 and va != vb:
            a, b = va.pop(), vb.pop()
            if '(ausente)' in (a, b) and not k.startswith('lsmod'):
                continue                      # campo novo ou removido no registro, não no nó
            print(f'{k}\n    A: {a[:150]}\n    B: {b[:150]}')
            n += 1
    print(f'DIFF_ESTADO_OK {n} campos constantes por grupo que mudaram')


if __name__ == '__main__':
    main()
