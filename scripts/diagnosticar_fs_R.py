import os
from pathlib import Path
assert os.environ.get('SLURM_JOB_ID')
for d in Path('/tmp').iterdir():
 try:
  if d.name.startswith('Rtmp') and d.stat().st_uid==os.getuid():
   for p in d.glob('*/fs.out'):
    print('LOG',p);print(p.read_text()[-14000:])
   for p in d.glob('fs.out'):
    print('LOG',p);print(p.read_text()[-14000:])
 except OSError as e: print('read-error',d,e)
