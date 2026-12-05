import numpy as np, importlib,json,sys
from adaptive import SHAPE

def run(module,H,N=20,offset=450,power=2.75,unc=.1,ledger=.001,error=.1):
 m=importlib.import_module(module); P=np.array(m.P); Q=np.array(m.Q); site=17 if len(P)==33 else 64; z=(np.array(m.R)+1j*np.array(m.X))/12.66**2
 d={k:v[offset:offset+N] for k,v in np.load('new_scenarios.npz').items()}; err=np.load("errors.npy")[:,offset:offset+N]; realized=np.zeros((4,N)); residuals=[]; margin=np.array([float(x) for x in sys.argv[8].split(",")]) if len(sys.argv)>8 else np.zeros(3); mode=sys.argv[9] if len(sys.argv)>9 else "test"; r=np.load(f'aggregate_dispatch_{module}_100_5.0.npz'); a,b=d['arrival'],d['departure']; E=d['initial_soc']*110; target=d['target_soc']*110; init=E.copy(); pb=r['ch']-r['dis']; budgets=[.005]*4; daily=np.zeros((4,N,5)); ref=np.zeros((N,4)); counts=np.zeros(4,int); calls=0; spent=np.zeros((4,N)); T=np.zeros((4,*E.shape)); capcycle=np.maximum(0,220*.7632-(target-init))*.95/(2*(24//H))
 def ev(t,x,lm,cf):
  nonlocal calls
  pv=np.clip(cf,0,1)[:,None]*P*.5; p=lm[:,None]*SHAPE[t]*P-pv; q=lm[:,None]*SHAPE[t]*Q; cap=np.sqrt(np.maximum(0,(.55*P)**2-pv**2)); p[:,site]+=x+pb[t]; lim=250-abs(pb[t]); qs=[]
  for f in [r['f'][t],0,.5,1]:
   for qb in [r['q'][t],-lim,0,lim]:
    qq=q-f*cap; qq[:,site]-=qb; qs.append(qq)
  v,l,ok=m.solve(np.tile(p,(16,1)),np.concatenate(qs)); assert ok.all(); calls+=16*N; I=abs((v[:,m.parent[1:]]-v[:,1:])/z)*1000/(np.sqrt(3)*12.66); v=abs(v); s=(np.maximum(0,.95-v)+np.maximum(0,v-1.05)).sum(1)+np.maximum(0,I/200-1).sum(1); ix=np.argmin((s+1e-9*l).reshape(16,N),axis=0)*N+np.arange(N); return np.stack([s,l,(v.min(1)>=.95)&(v.max(1)<=1.05),I.max(1)<=200],1)[ix]
 for t in range(0,24,H):
  cs=[]; start=E.copy()
  for k in range(t,t+H):
   c=np.minimum(11,np.maximum(0,target-E)/.95)*((a<=k)&(k<b)); cs.append(c); E+=.95*c
  dis=np.minimum.reduce([np.full_like(E,power),np.maximum(0,start-22)*.95,capcycle])*((a<=t)&(b>=t+H)&(np.sum(cs,axis=0)<1e-9)); dis=np.minimum(dis,11*.95**2); recharge=dis/.95**2; assert recharge.max()<=11; assert (start-dis/.95).min()>=22-1e-8; assert np.max(abs(start-dis/.95+.95*recharge-start))<1e-8
  levels=np.array([.25,.5,.75,1.]); ds=levels[:,None,None]*dis; delta=np.zeros((4,3,N)); stress=np.zeros((3,N)); actualbase=np.zeros((N,4)); actualcand=np.zeros((4,N,4)); lm=d['load_multiplier'][:,t]; cf=d['pv_capacity_factor'][:,t]
  for j,c in enumerate(cs):
   k=t+j; x=c.sum(1); shifts=ds.sum(2)*(-1 if j==0 else 1/.95**2); base_now=ev(k,x,d['load_multiplier'][:,k],d['pv_capacity_factor'][:,k]); actualbase+=base_now
   for g in range(4): actualcand[g]+=ev(k,x+shifts[g],d['load_multiplier'][:,k],d['pv_capacity_factor'][:,k])
   xf=(c*(a<=t)).sum(1)
   for si,(l,p) in enumerate([(1,1),(1+unc,1-unc),(1-unc,1+unc)]):
    ll=d['load_multiplier'][:,k]*np.maximum(0,1+error*err[0,:,k])*l if j else lm; pp=d['pv_capacity_factor'][:,k]*np.maximum(0,1+error*err[1,:,k])*p if j else cf
    base_forecast=ev(k,xf,ll,pp)[:,0]; stress[si]+=base_forecast
    for g in range(4): delta[g,si]+=ev(k,xf+shifts[g],ll,pp)[:,0]-base_forecast
  ref+=actualbase; eligible=dis.sum(1)>1e-9; residuals.extend((actualcand[-1,:,0]-actualbase[:,0]-delta[-1].max(0))[eligible].tolist()); pred=np.clip(stress.max(0)/.10,0,1); D=delta.max(1)
  for i in range(4):
   effective=np.minimum(.005*(1-pred)**2,np.maximum(0,ledger-spent[i])); alpha=pred if i in (1,3) else 0.; effective=effective-margin[0]*alpha
   allowed=(D<=effective[None,:]+1e-10)&eligible[None,:]
   if i in (0,1): allowed[:3]=False
   choice=np.max(np.where(allowed,np.arange(1,5)[:,None],0),axis=0); accept=choice>0; g=np.maximum(choice-1,0); ix=np.arange(N); selected=actualcand[g,ix]; chosen=ds[g,ix]; spent[i]+=np.maximum(0,D[g,ix])*accept; realized[i]+=np.maximum(0,selected[:,0]-actualbase[:,0])*accept; counts[i]+=accept.sum(); daily[i,:,:4]+=np.where(accept[:,None],selected,actualbase); daily[i,:,4]+=chosen.sum(1)*accept; T[i]+=.95*np.sum(cs,axis=0)+2*chosen/.95*accept[:,None]
 assert spent.max()<=ledger+1e-8; assert T.max()<=220*.7632+1e-8; assert np.max(abs(np.maximum(0,target-E).sum(1)-np.maximum(0,target-init-.95*11*(b-a)).sum(1)))<1e-7
 def stats(x):return dict(mean=float(x[:,0].mean()),cvar90=float(np.sort(x[:,0])[-int(np.ceil(N*.1)):].mean()),loss=float(x[:,1].mean()),voltage=float(x[:,2].mean()/24),thermal=float(x[:,3].mean()/24))
 out=dict(network=module,H=H,N=N,offset=offset,power=power,uncertainty=unc,ledger=ledger,calls=calls,baseline=stats(ref),results=[dict(budget=b,policy=["fixed_unscaled","fixed_adaptive","variable_unscaled","variable_adaptive"][i],max_spent=float(spent[i].max()),mean_spent=float(spent[i].mean()),**stats(daily[i]),export=float(daily[i,:,4].mean()),accepted=int(counts[i])) for i,b in enumerate(budgets)]); name=f'fear_{module}_{offset}_{N}_{error}'; out.update(margin=margin.tolist(),quantiles={str(q):float(max(0,np.quantile(residuals,q))) for q in [.9,.95,.99]},eligible=len(residuals));
 for i,row in enumerate(out['results']): row.update(realized_max=float(realized[i].max()),exceed=int((realized[i]>ledger+1e-10).sum()))
 np.savez(name+'.npz',daily=daily,baseline=ref,spent=spent,realized=realized); open(name+'.json','w').write(json.dumps(out,indent=2)); print(json.dumps(out),flush=True)
if __name__=='__main__':run(sys.argv[1],2,int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6]),float(sys.argv[7]))
