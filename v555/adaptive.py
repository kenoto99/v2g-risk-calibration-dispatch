"""AC-validated reactive dispatch candidate search; no new hardware."""
import numpy as np,json,importlib
from pathlib import Path
SHAPE=np.array([.65,.60,.58,.56,.57,.62,.72,.82,.88,.92,.95,.97,.95,.93,.92,.94,.98,1,1,.96,.90,.82,.75,.69])
def evaluate(m,start,stop):
 d={k:v[start:stop] for k,v in np.load('results/scenarios.npz').items()}; n=stop-start; P=np.array(m.P); Q=np.array(m.Q); b=len(P); site=17 if b==33 else 64
 p=d['load_multiplier'][:,:,None]*SHAPE[None,:,None]*P; q=d['load_multiplier'][:,:,None]*SHAPE[None,:,None]*Q; pv=d['pv_capacity_factor'][:,:,None]*P*.5; p-=pv
 ev=np.zeros((n,24)); net=p.sum(2)
 for s in range(n):
  for e in range(30):
   need=(d['target_soc'][s,e]-d['initial_soc'][s,e])*110/.95
   slots=np.flatnonzero(d['available'][s,e]); slots=slots[np.argsort(net[s,slots],kind='stable')]
   for t in slots:
    x=min(11,need); ev[s,t]+=x; need-=x
 net+=ev; p[:,:,site]+=ev
 for s in range(n):
  p[s,np.argmin(net[s,:15]),site]+=200/.95; p[s,15+np.argmax(net[s,15:]),site]-=190
 p=p.reshape(-1,b); q=q.reshape(-1,b); cap=np.sqrt(np.maximum(0,(.55*P)**2-pv.reshape(-1,b)**2))
 v,l,c=m.solve(p,q); inj=np.zeros_like(q)
 for _ in range(40):
  new=.5*inj+.5*cap*np.clip((.98-abs(v))/.06,-1,1); delta=np.max(abs(new-inj)); inj=new; v,l,c=m.solve(p,q-inj)
  if delta<1e-5: break
 def metrics(v,l,c):
  a=abs(v); sev=(np.maximum(.95-a,0)+np.maximum(a-1.05,0)).sum(1); return sev,l,a.min(1),a.max(1),c
 base=metrics(v,l,c); best=tuple(x.copy() for x in base)
 for f in [-1,-.5,0,.25,.5,.75,1]:
  cand=metrics(*m.solve(p,q-f*cap)); s,l,lo,hi,c=cand; bs,bl,*_=best
  take=c & ((s<bs-1e-9)|((abs(s-bs)<=1e-9)&(l<bl)))
  best=tuple(np.where(take,x,y) for x,y in zip(cand,best))
 return np.stack(base),np.stack(best)
def run():
 out={}
 for name in ['ac_engine','ac69']:
  m=importlib.import_module(name); chunks=[evaluate(m,i,i+50) for i in range(0,1000,50)]; a=np.concatenate([x[0] for x in chunks],axis=1); b=np.concatenate([x[1] for x in chunks],axis=1)
  def summary(x):
   s,l,lo,hi,c=x; daily=l.reshape(-1,24).sum(1); return dict(loss=daily.mean(),cvar95=np.sort(daily)[-50:].mean(),vvsi=s.sum()/1000,min_v=lo.min(),compliance=((lo>=.95)&(hi<=1.05)&(c==1)).mean()*100,converged=int(c.sum()))
  out[name]={'C5':summary(a),'C6':summary(b)}; np.savez_compressed('results/adaptive_'+name+'.npz',baseline=a,adaptive=b); print(name,out[name],flush=True)
 Path('results/adaptive_summary.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':run()
