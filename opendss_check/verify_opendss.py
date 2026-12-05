"""Run external OpenDSS comparison of exported balanced three-phase snapshots."""
from pathlib import Path
import csv,json
import numpy as np
ROOT=Path(__file__).resolve().parent

def commands(d):
    yield 'Clear'
    yield 'New Circuit.paper3 bus1=b1.1.2.3 basekv=12.66 pu=1 phases=3 MVAsc3=1e9 MVAsc1=1e9'
    for j,k in enumerate(d['parent'][1:],1):
        r,x=d['R'][j-1],d['X'][j-1]
        yield f'New Line.l{j} bus1=b{k+1}.1.2.3 bus2=b{j+1}.1.2.3 phases=3 length=1 units=km r1={r} x1={x} r0={r} x0={x} c1=0 c0=0'
        yield f'New Load.p{j} bus1=b{j+1}.1.2.3 phases=3 conn=wye kv=12.66 model=1 kW=0 kvar=0 vminpu=0.01 vmaxpu=2'
    yield 'Set voltagebases=[12.66]'
    yield 'CalcVoltageBases'
    yield 'Set mode=snapshot controlmode=off maxiterations=200 tolerance=1e-10'

def run():
    import opendssdirect as dss
    rows=[]
    for i,r in enumerate(csv.DictReader((ROOT/'results.csv').open())):
        with np.load(ROOT/f'case_{i}.npz') as d:
            for cmd in commands(d): dss.Text.Command(cmd)
            vv=[]; losses=[]; currents=[]
            for t in range(24):
                for j in range(1,len(d['parent'])):
                    dss.Text.Command(f"Edit Load.p{j} kW={d['p'][t,j]:.15g} kvar={d['q'][t,j]:.15g}")
                dss.Solution.Solve()
                if not dss.Solution.Converged(): raise RuntimeError(f'Nonconvergence case {i} hour {t}')
                v=[]
                for j in range(len(d['parent'])):
                    dss.Circuit.SetActiveBus(f'b{j+1}')
                    v.append(float(np.mean(dss.Bus.puVmagAngle()[::2])))
                vv.append(v); loss=0.; peak=0.
                for j in range(1,len(v)):
                    dss.Circuit.SetActiveElement(f'Line.l{j}')
                    loss+=dss.CktElement.Losses()[0]/1000
                    peak=max(peak,max(dss.CktElement.CurrentsMagAng()[::2]))
                losses.append(loss); currents.append(peak)
            err=float(np.max(abs(np.array(vv)-d['voltage']))); le=float(np.max(abs(np.array(losses)-d['loss'])))
            rows.append(dict(network=r['network'],method=r['method'],hours=24,voltage_error_pu=err,max_hourly_loss_error_kw=le,daily_loss_kwh=sum(losses),max_current_A=max(currents),passed=bool(err<=1e-5 and le<=.01)))
            (ROOT/'opendss_results.json').write_text(json.dumps(rows,indent=2))
            print(rows[-1],flush=True)
    if not all(r['passed'] for r in rows): raise SystemExit('Comparison tolerance exceeded')
if __name__=='__main__': run()
