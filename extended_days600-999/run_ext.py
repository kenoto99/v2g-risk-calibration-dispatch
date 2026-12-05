import subprocess,sys,json
from pathlib import Path
for n,e in [('ac_engine','0.3'),('ac69','0.2'),('ac69','0.3')]:
    q=json.loads(Path(f'fear_{n}_210_10_{e}.json').read_text())['quantiles']['0.9']
    subprocess.run([sys.executable,'variable.py',n,'400','600','2.75','.1','.001',e,str(q)],check=True,stdout=subprocess.DEVNULL); print(n,e,flush=True)
