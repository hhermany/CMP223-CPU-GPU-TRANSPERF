"""Confere cada arquivo/link do runtime contra o pack validado e sela o inventário."""
import json,os,platform,tarfile,hashlib,argparse,subprocess
from pathlib import Path
from fluxo_etapa2 import sha,save
root=Path.cwd();parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--archive',type=Path,default=root/'environments/guix-isolated-830422/analysis-runtime.tar.gz')
parser.add_argument('--archive-sha256',default='80c1f349a932599d2fc5ece190ffece6e3935a2b6201b048ab027cb174027c46')
parser.add_argument('--runtime',type=Path,default=root/'environments/guix-pack-extracted-832008')
parser.add_argument('--output',type=Path)
parser.add_argument('--extract',action='store_true',help='Extract to a new runtime directory; refuses to overwrite one')
a=parser.parse_args();assert os.getenv('SLURM_JOB_ID')
archive=a.archive.resolve();runtime=a.runtime.resolve();assert sha(archive)==a.archive_sha256
with tarfile.open(archive) as t:
    for m in t:
        p=Path(m.name);assert not p.is_absolute() and '..' not in p.parts
        assert m.isfile() or m.isdir() or m.issym() or m.islnk()
        if m.issym() or m.islnk():
            link=Path(m.linkname)
            if link.is_absolute():assert str(link).startswith('/gnu/store/')
            else:
                target=Path(os.path.normpath(str(p.parent/link if m.issym() else link)))
                assert not target.is_absolute() and '..' not in target.parts
if a.extract:
    runtime.mkdir(parents=True,exist_ok=False)
    subprocess.run(['tar','--no-same-owner','-xf',str(archive),'-C',str(runtime)],check=True)
assert runtime.is_dir()
records={}
with tarfile.open(archive) as t:
    for m in t:
        rel=str(Path(m.name));p=runtime/rel
        assert not Path(rel).is_absolute() and '..' not in Path(rel).parts
        if m.isfile() or m.islnk():
            digest=hashlib.sha256(t.extractfile(m).read()).hexdigest();assert not p.is_symlink() and sha(p)==digest,rel
            records[rel]={'type':'file','sha256':digest}
        elif m.issym():
            assert p.is_symlink() and os.readlink(p)==m.linkname,rel
            records[rel]={'type':'symlink','target':m.linkname}
        else:assert m.isdir(),('Unsupported member',m.name)
from analisar_com_Guix_pack import verify_runtime
verify_runtime(runtime,records)
folder=(a.output or root/'environments'/('guix-analysis-descriptor-'+os.environ['SLURM_JOB_ID'])).resolve();folder.mkdir(parents=True,exist_ok=False)
inventory=folder/'runtime-inventory.json';save(inventory,records)
descriptor=folder/'environment.json';save(descriptor,{'archive':str(archive),'archive_sha256':sha(archive),'runtime':str(runtime),'inventory':str(inventory),'inventory_sha256':sha(inventory),'architecture':platform.machine(),'validation_reference':'Source pack R/RMarkdown validation: guix-pack-validation-20261017T211834Z. Runtime audit here is not an end-to-end test on the destination host.','files_and_links':len(records)})
print('DESCRIPTOR',descriptor,sha(descriptor),flush=True)
