"""Exporta o recorte descritivo dos slides, com proveniência e sem transcrição manual."""
import argparse, csv, hashlib, json
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('source', type=Path)
p.add_argument('output', type=Path)
a = p.parse_args()
rows = list(csv.DictReader(a.source.open()))
data = {}
for direction in ('H2D', 'D2H'):
    data[direction] = {}
    for memory in ('pageable', 'pinned'):
        values = []
        for node in ('poti2', 'lunaris'):
            selected = [r for r in rows if r['node'] == node and
                        r['direction'] == direction and r['host_memory'] == memory and
                        int(r['bytes']) == 268435456 and int(r['k']) == 1]
            assert len(selected) == 1, (direction, memory, node)
            r = selected[0]
            assert int(r['jobs']) == 3 and int(r['min_n']) == int(r['max_n']) == 30
            values.append(float(r['mean_job_window_rate_GBps']))
        data[direction][memory] = values
result = {'source': str(a.source), 'source_sha256': hashlib.sha256(a.source.read_bytes()).hexdigest(),
          'categories': ['poti2', 'lunaris'], 'bytes': 268435456, 'k': 1,
          'estimand': 'equal-weight mean between jobs of sum(bytes)/sum(elapsed_ms)/1e6',
          'scope': 'descriptive selected condition; no confidence intervals in these bars',
          'data': data}
a.output.parent.mkdir(parents=True, exist_ok=True)
a.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(a.output)
