#!/usr/bin/env python3
"""Descoberta automática dos hosts com GPU do PCAD e resolução da configuração de cada um.

Pedido do autor: o workload roda em qualquer host do PCAD sem lista escrita à mão. Se entrar um host novo com uma
placa nova, ele entra sozinho.

- descobrir(): lê o Slurm (`sinfo`) no momento em que a campanha é preparada; guarda os nós com GPU (gres gpu), a
  partição de cada um e os nós fora do ar com o motivo. O resultado vai para `hosts.json` do snapshot, com hash.
- plataformas(): junta a descoberta com o que o plano fixar (opcional: partição, J, grupo de semente, backend).
  Plano com "hosts": "auto" não precisa listar host nenhum.
- backend_detectado(): dentro do job, decide CUDA ou HIP pelo fabricante da GPU lido do sistema (sysfs).
- validacao_para(): escolhe a validação funcional do mesmo backend no snapshot.

Teste local, sem PCAD: CMP223_SINFO_FILE (saída gravada do sinfo) e CMP223_SYSFS (árvore /sys falsa) — ver
scripts/testar_hosts_auto.py.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ESTADOS_FORA = re.compile(r'^(down|drain|drng|fail|maint|unk|boot|resv|inval|futr|npc|plnd|pow)', re.I)
SINFO = ['sinfo', '-h', '-N', '-o', '%N|%P|%G|%t']


def _sinfo_texto():
    f = os.environ.get('CMP223_SINFO_FILE')
    if f:
        return Path(f).read_text()
    return subprocess.check_output(SINFO, text=True)


def descobrir():
    """{'hosts': {nó: {particoes, gres, estado}}, 'fora': {nó: motivo}, 'comando': ...} a partir do sinfo."""
    hosts, fora = {}, {}
    for linha in _sinfo_texto().splitlines():
        if not linha.strip():
            continue
        no, part, gres, estado = (linha.split('|') + ['', '', '', ''])[:4]
        part = part.rstrip('*')
        if 'gpu' not in gres:
            continue
        if ESTADOS_FORA.match(estado.rstrip('*~#!%$@^-')):
            fora[no] = f'estado Slurm {estado}'
            continue
        h = hosts.setdefault(no, dict(particoes=[], gres=gres, estado=estado))
        if part not in h['particoes']:
            h['particoes'].append(part)
    for no in fora:
        hosts.pop(no, None)
    return dict(hosts=hosts, fora=fora, comando=' '.join(SINFO))


def selecionar(plan, descoberta):
    """Hosts da campanha. A escolha é do autor, feita depois de ver a lista (`hosts_auto.py listar`):
    - plan['hosts'] = lista de nós, ou "auto" (todos os nós com GPU no ar), ou ausente (nós de plan['platforms']);
    - plan['particoes'] = lista de partições: entram todos os nós com GPU no ar dessas partições.
    Nó escolhido que está fora do ar ou não existe no Slurm: erro com o motivo, antes de qualquer submissão."""
    h = plan.get('hosts')
    nos = set()
    if h == 'auto':
        nos |= set(descoberta['hosts'])
    elif isinstance(h, list):
        nos |= set(h)
    if plan.get('particoes'):
        nos |= {n for n, c in descoberta['hosts'].items() if set(c['particoes']) & set(plan['particoes'])}
    if h is None and not plan.get('particoes'):
        nos |= set(plan.get('platforms', {}))
    ruins = {n: descoberta['fora'].get(n, 'não aparece no Slurm com GPU') for n in nos if n not in descoberta['hosts']}
    # Campanha com hosts fixos (os 11 do estudo): com "esperar_fora_do_ar": true, um host escolhido que está fora do ar
    # entra assim mesmo, desde que o plano diga a partição dele. Os jobs ficam na fila do Slurm até ele voltar, como
    # nas campanhas anteriores. Host que não existe no Slurm continua recusado.
    if plan.get('esperar_fora_do_ar'):
        ruins = {n: m for n, m in ruins.items()
                 if not (n in descoberta['fora'] and 'partition' in plan.get('platforms', {}).get(n, {}))}
    if ruins:
        raise SystemExit('Hosts escolhidos indisponíveis: ' + json.dumps(ruins, ensure_ascii=False))
    if not nos:
        raise SystemExit('Nenhum host escolhido')
    return sorted(nos)


def listar(descoberta):
    """Tabela para o autor escolher: nó, partições, GPUs (gres) e estado; e os nós fora do ar com o motivo."""
    hs = sorted(descoberta['hosts'].items())
    wn = max([len('nó')] + [len(n) for n, _ in hs]) + 2
    wp = max([len('partições')] + [len(','.join(c['particoes'])) for _, c in hs]) + 2
    wg = max([len('GPUs (gres)')] + [len(c['gres']) for _, c in hs]) + 2
    linhas = ['HOSTS COM GPU DISPONÍVEIS (sinfo)', f"{'nó':<{wn}}{'partições':<{wp}}{'GPUs (gres)':<{wg}}estado"]
    for n, c in hs:
        linhas.append(f"{n:<{wn}}{','.join(c['particoes']):<{wp}}{c['gres']:<{wg}}{c['estado']}")
    if descoberta['fora']:
        linhas += ['', 'FORA DO AR (não entram)'] + [f'{n:<12}{m}' for n, m in sorted(descoberta['fora'].items())]
    linhas += ['', 'Escolha no plano: "hosts": ["nó", ...] ou "particoes": ["partição", ...] ou "hosts": "auto";',
               'ou na preparação: preparar_snapshot_piloto_v3.py ... --hosts a,b  /  --particoes p,q']
    return '\n'.join(linhas)


def particao_de(no, particoes):
    """Partição do nó: a que é prefixo do nome do nó (beagle→beagle, tupi4→tupi); senão a primeira listada."""
    proprias = [p for p in particoes if no.startswith(p)]
    return max(proprias, key=len) if proprias else particoes[0]


def plataformas(plan, descoberta):
    """Configuração por host: o que o plano fixar vale; o resto vem da descoberta.

    Grupo de semente: o do plano (`platforms` ou `seed_groups`); host sem grupo recebe o próximo número livre, em
    ordem alfabética, e isso fica registrado. Backend: o do plano, se houver; senão é detectado no job.
    """
    fixos = plan.get('platforms', {})
    grupos = dict(plan.get('seed_groups', {}))
    grupos.update({n: c['seed_group'] for n, c in fixos.items() if 'seed_group' in c})
    nos = selecionar(plan, descoberta)
    prox = max(grupos.values(), default=0) + 1
    out = {}
    for no in nos:
        c = dict(fixos.get(no, {}))
        origem = {k: 'plano' for k in c}
        if 'partition' not in c:
            if no not in descoberta['hosts']:
                raise SystemExit(f'{no}: sem partição no plano e fora da descoberta do Slurm')
            c['partition'] = particao_de(no, descoberta['hosts'][no]['particoes']); origem['partition'] = 'sinfo'
        if 'seed_group' not in c:
            if no in grupos:
                c['seed_group'] = grupos[no]; origem['seed_group'] = 'plano (seed_groups)'
            else:
                c['seed_group'] = prox; prox += 1; origem['seed_group'] = 'novo: próximo número livre'
        c.setdefault('backend', None)
        if origem.get('backend') is None:
            origem['backend'] = 'plano' if c['backend'] else 'detectado no job (fabricante da GPU)'
        c['origem'] = origem
        out[no] = c
    return out


def semente(plan, cfg, index):
    """Semente do job: seed_base + índice + passo × seed_group. O passo vem do plano (seed_group_stride; 100 nos planos
    antigos). O passo precisa ser maior que o maior índice possível (J mais reposições), senão dois hosts repetem
    semente; preparar_snapshot_piloto_v3.py confere isso antes de preparar."""
    return plan['seed_base'] + index + plan.get('seed_group_stride', 100) * cfg['seed_group']


def indice_maximo(plan, no):
    """Maior índice que um host pode usar: J mais as reposições permitidas (arredondadas para cima)."""
    import math
    J = J_de(plan, no)
    return J + math.ceil(J * (plan.get('verificacao') or {}).get('reposicao_max_frac', 0))


def J_de(plan, no):
    """J do host: J_per_platform[nó] (ou um número único em J_per_platform); senão J_default (R-005)."""
    J = plan.get('J_per_platform')
    if isinstance(J, dict):
        J = J.get(no)
    if J is None:
        J = plan.get('J_default')
    return J or _erro(f'{no}: sem J no plano (J_per_platform ou J_default)')


def _erro(msg):
    raise SystemExit(msg)


def carregar_hosts(root, plan):
    """Plataformas do snapshot (hosts.json, gravado na preparação); snapshots antigos usam o plano."""
    f = Path(root) / 'hosts.json'
    if f.exists():
        return json.loads(f.read_text())['plataformas']
    return plan['platforms']


BACKEND_DE = {'nvidia': 'cuda', 'amd': 'hip'}


def backend_detectado(gpus, do_plano=None):
    """CUDA para NVIDIA, HIP para AMD (R-004).
    - Um fabricante só: o backend dele; se o plano fixou outro, erro.
    - Dois fabricantes no nó: vale o backend do plano, desde que exista GPU desse fabricante; sem ele, erro.
    - Nenhuma GPU NVIDIA ou AMD: erro."""
    fab = sorted({g['vendor'] for g in gpus})
    if not fab:
        raise ValueError('nenhuma GPU NVIDIA ou AMD no sysfs')
    possiveis = {BACKEND_DE[f] for f in fab}
    if do_plano:
        if do_plano not in possiveis:
            raise ValueError(f'backend do plano {do_plano} sem GPU desse fabricante no nó (fabricantes {fab})')
        return do_plano
    if len(fab) > 1:
        raise ValueError(f'fabricantes diferentes no nó {fab}: declarar "backend" do host no plano')
    return BACKEND_DE[fab[0]]


def validacao_para(root, backend):
    """Pasta de validação funcional (validation/validation-<nó>) que passou para este backend."""
    for f in sorted((Path(root) / 'validation').glob('validation-*/result.json')):
        v = json.loads(f.read_text())
        if v.get('backend') == backend and v.get('all_passed'):
            return f
    raise ValueError(f'sem validação funcional aprovada para {backend} no snapshot')


if __name__ == '__main__':
    # python3 scripts/hosts_auto.py listar          -> lista para escolher
    # python3 scripts/hosts_auto.py resolver PLANO  -> o que a campanha usaria (sem submeter nada)
    d = descobrir()
    if sys.argv[1:2] == ['listar'] or not sys.argv[1:]:
        print(listar(d))
    elif sys.argv[1] == 'resolver':
        plan = json.loads(Path(sys.argv[2]).read_text())
        print(json.dumps(plataformas(plan, d), indent=2, ensure_ascii=False))
    else:
        sys.exit('uso: hosts_auto.py listar | resolver <plano.json>')
