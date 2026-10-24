"""Exporta o recorte descritivo dos slides, com proveniência e sem transcrição manual."""
import argparse, csv, hashlib, json
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('source', type=Path)
p.add_argument('output', type=Path)
a = p.parse_args()
rows = list(csv.DictReader(a.source.open()))
nodes = ('cidia', 'hype5', 'lunaris', 'poti2', 'saude', 'sirius')
data = {}
for direction in ('H2D', 'D2H'):
    data[direction] = {}
    for memory in ('pageable', 'pinned'):
        values = []
        for node in nodes:
            selected = [r for r in rows if r['node'] == node and
                        r['direction'] == direction and r['host_memory'] == memory and
                        int(r['bytes']) == 268435456 and int(r['k']) == 1]
            assert len(selected) == 1, (direction, memory, node)
            r = selected[0]
            assert int(r['jobs']) == 3 and int(r['min_n']) == int(r['max_n']) == 30, r
            values.append(float(r['mean_job_window_rate_GBps']))
        data[direction][memory] = values
result = {'source': str(a.source), 'source_sha256': hashlib.sha256(a.source.read_bytes()).hexdigest(),
          'review_date': '2026-10-24', 'categories': list(nodes), 'jobs_per_node': 3,
          'repetitions_per_job': 30, 'bytes': 268435456, 'k': 1,
          'estimand': 'equal-weight mean between jobs of sum(bytes)/sum(elapsed_ms)/1e6',
          'scope': 'descriptive selected condition for six platforms with J=3 and N=30; cross-platform differences are confounded; no confidence intervals in these bars',
          'nodes_not_estimated_for_between_job_precision': ['beagle', 'blaise'],
          'data': data}
a.output.parent.mkdir(parents=True, exist_ok=True)
a.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(a.output)
