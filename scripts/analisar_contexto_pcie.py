"""Razão contextual de banda/link observado; não é contador de utilizaçãoPCIe."""
import csv,json,re,sys
from pathlib import Path

def payload_capacity(speed,width):
    m=re.fullmatch(r'\s*(2\.5|5(?:\.0)?|8(?:\.0)?|16(?:\.0)?|32(?:\.0)?) GT/s(?: PCIe)?\s*',str(speed))
    if not m or not str(width).isdigit() or int(width) not in (1,2,4,8,16,32):return None
    gt=float(m[1]);return gt*int(width)*(.8 if gt<=5 else 128/130)/8

def analyse(campaign,output):
    m=json.loads((campaign/'manifest.json').read_text());links={p['bus_id'].lower():p for p in m.get('pcie_confirmed',[]) if 'bus_id' in p}
    with (campaign/'transfer.csv').open() as f:rows=list(csv.DictReader(f))
    summary=[]
    for bus in sorted({r['pci_bus_id'].lower() for r in rows}):
        p=links.get(bus,{});capacity=payload_capacity(p.get('current_link_speed'),p.get('current_link_width'));rates=[float(r['GBps']) for r in rows if r['pci_bus_id'].lower()==bus]
        summary.append({'pci_bus_id':bus,'observed_speed':p.get('current_link_speed','unavailable'),'observed_width':p.get('current_link_width','unavailable'),
          'observed_payload_GBps':capacity if capacity is not None else '', 'effective_rate_over_observed_payload_min':min(rates)/capacity if capacity else '',
          'effective_rate_over_observed_payload_max':max(rates)/capacity if capacity else '', 'measurements_above_observed_payload':sum(r>capacity for r in rates) if capacity else '',
          'status':'CONTEXT_ONLY_NOT_UTILIZATION' if capacity else 'UNAVAILABLE_UNSUPPORTED_OR_MISSING_LINK',
          'scope':'post-benchmark link snapshot; no link-state observation during each transfer; endpoint payload coding ceiling excludes PCIe protocol overhead'})
    output.mkdir(parents=True,exist_ok=True)
    with (output/'pcie-context-summary.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=summary[0]);w.writeheader();w.writerows(summary)
    (output/'pcie-context-method.json').write_text(json.dumps({'formula':'observed_GT_per_s * lanes * coding_efficiency / 8 = decimal GB/s; effective_rate / observed_payload_GBps',
      'coding':'Gen1/2:8/10; Gen3/4/5:128/130; unknown formats not inferred',
      'interpretation':'Contextual ratio only, not hardware utilization. Ratio >1 flags incompatibility with the snapshot denominator, possible state change/measurement issue; do not clip, discard or call it super-theoretical efficiency.',
      'source':'manifest.pcie_confirmed matched to transfer.csv pci_bus_id; never GPU index0 from a multi-GPU preflight'},indent=2))
if __name__=='__main__':analyse(Path(sys.argv[1]),Path(sys.argv[2]))
