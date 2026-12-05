import numpy as np
# IEEE 33-bus Baran-Wu commonly used radial data: ohm, kW, kvar.
R=[.0922,.493,.366,.3811,.819,.1872,0.7114,1.03,1.044,.1966,.3744,1.468,.5416,.591,.7463,1.289,.732,.164,1.5042,.4095,.7089,.4512,.898, .896,.203,.2842,1.059,.8042,.5075,.9744,.3105,.341]
X=[.047,.2511,.1864,.1941,.707,.6188,0.2351,.74,.74,.065,.1238,1.155,.7129,.526,.545,1.721,.574,.1565,1.3554,.4784,.9373,.3083,.7091,.7011,.1034,.1447,.9337,.7006,.2585,.963,.3619,.5302]
P=[0,100,90,120,60,60,200,200,60,60,45,60,60,120,60,60,60,90,90,90,90,90,90,420,420,60,60,60,120,200,150,210,60]
Q=[0,60,40,80,30,20,100,100,20,20,30,35,35,80,10,20,20,40,40,40,40,40,50,200,200,25,25,20,70,600,70,100,40]
parent=np.array([-1]+list(range(17))+[1,18,19,20,2,22,23,5,25,26,27,28,29,30,31])
def solve(p,q,tol=1e-10,maxiter=100):
    s=(np.asarray(p)+1j*np.asarray(q))/1000 # 1 MVA base
    z=(np.array(R)+1j*np.array(X))/12.66**2
    v=np.ones_like(s,dtype=complex)
    for k in range(maxiter):
        i=np.conj(s/v); i[:,0]=0
        for j in range(32,0,-1): i[:,parent[j]]+=i[:,j]
        w=np.ones_like(v)
        for j in range(1,33): w[:,j]=w[:,parent[j]]-z[j-1]*i[:,j]
        err=np.max(abs(w-v),axis=1); v=w
        if np.max(err)<tol: break
    loss=np.sum(abs(i[:,1:])**2*z.real,axis=1)*1000
    return v,loss,err<tol
if __name__=='__main__':
    import json
    from pathlib import Path
    d=np.load('results/scenarios.npz'); m=d['load_multiplier'].reshape(-1); pv=d['pv_capacity_factor'].reshape(-1)
    p=m[:,None]*np.array(P); q=m[:,None]*np.array(Q)
    # Illustrative PV allocation proportional to nominal active load; no EV/BESS dispatch.
    v,l,c=solve(p,q); vp,lp,cp=solve(p-pv[:,None]*np.array(P)*.5,q)
    def summary(v,l,c):
        return dict(points=len(l),converged=int(c.sum()),voltage_compliant=int((c&(abs(v).min(1)>=.95)&(abs(v).max(1)<=1.05)).sum()),minimum_voltage=float(abs(v).min()),mean_daily_loss_kwh=float(l.reshape(-1,24).sum(1).mean()))
    vb,lb,cb=solve(np.array(P)[None,:],np.array(Q)[None,:]); out={'nominal':summary(vb,np.tile(lb,24),np.tile(cb,24)) if False else {'loss_kw':float(lb[0]),'min_voltage':float(abs(vb).min())},'load_only':summary(v,l,c),'pv_only':summary(vp,lp,cp)}
    Path('results/ac33_summary.json').write_text(json.dumps(out,indent=2)); print(out)
