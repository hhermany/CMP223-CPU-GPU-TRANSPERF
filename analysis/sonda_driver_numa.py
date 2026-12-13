"""Sonda (13/12): o que os pacotes dos jobs registram sobre driver da GPU e nó NUMA, por host."""
import sys, re, tarfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from comum_campanha import registro
camp = Path(sys.argv[1]); reg = registro(camp)
for node in ['saude', 'lunaris', 'poti2', 'sirius', 'tupi4', 'beagle']:
    e = sorted((x for x in reg if x['node'] == node and x['status'] == 'COMPLETO'), key=lambda x: x['started_utc'])[0]
    with tarfile.open(camp / e['archive']) as t:
        nomes = [m.name for m in t.getmembers() if m.isfile()]
        print('==', node, len(nomes), 'membros')
        for m in t.getmembers():
            if not m.isfile() or m.size > 3_000_000: continue
            txt = t.extractfile(m).read().decode(errors='replace')
            for l in txt.splitlines():
                if re.search(r'(?i)driver.?version|amdgpu.*version|^version:|numa.?node|NUMA node\(s\)|Kernel driver|DRIVER', l):
                    print('  ', m.name.split('/')[-1], '|', l.strip()[:150])
