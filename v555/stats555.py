import numpy as np,json,math
from pathlib import Path
out=[]
for f in sorted(Path('.').glob('fear_*_500_100_*.npz')):
 z=np.load(f); d=z['daily']; r=z['realized']; a,b=r[[0,3]]>.001+1e-10; u=int((a&~b).sum()); v=int((~a&b).sum()); n=u+v; p=min(1,2*sum(math.comb(n,k) for k in range(min(u,v)+1))/2**n); rng=np.random.default_rng(555); ix=rng.integers(0,100,(20000,100)); gap=d[3,:,4]-.25*d[0,:,4]; row=dict(file=f.name, improved=u,worsened=v,p=p,adjusted=min(1,3*p),gap_ci=np.quantile(gap[ix].mean(1),[.025,.975]).tolist(),retention=float(d[3,:,4].mean()/d[0,:,4].mean()*100),policies=[])
 for i in range(4):
  x=d[i]; s=np.sort(x[:,0]); row['policies'].append(dict(exceed=int((r[i]>.001+1e-10).sum()),export=float(x[:,4].mean()),mean=float(s.mean()),cvar90=float(s[-10:].mean()),cvar95=float(s[-5:].mean()),cvar99=float(s[-1]),loss=float(x[:,1].mean()),voltage=float(x[:,2].mean()/24),thermal=float(x[:,3].mean()/24),max_risk=float(r[i].max())))
 row['calls']=json.load(open(f.with_suffix('.json')))['calls'];out.append(row)
Path('statistics555.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
