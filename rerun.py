"""Run all 20 orders separately with the delivered interpreter; compare with frozen outputs."""
import subprocess,sys,json
from pathlib import Path
base=Path(__file__).resolve().parent
app=Path(sys.argv[1]).resolve()/'01 可执行程序'/'程序文件'
dest=Path(sys.argv[2]).resolve()
dest.mkdir(parents=True,exist_ok=False)
for row in json.loads((base/'evidence/样例来源.json').read_text('utf8')):
    f=base/'evidence'/row['path']
    if f.suffix.lower()=='.prjpcb':continue
    order=f.parent if f.suffix.lower()=='.pcbdoc' else f
    subprocess.run([app/'python.exe','-E','-s','-B',app/'cli.py',order,dest/(f.name+'.json'),'--timeout','650'],cwd=app,check=True)
subprocess.run([sys.executable,base/'verify.py',dest],check=True)
