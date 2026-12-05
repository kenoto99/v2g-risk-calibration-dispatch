"""Pre-specified statistics for a held-out run of the frozen controller.
Usage: python stats.py <folder with fear_*.npz/json> <first day> <number of days>
  first test set:      python stats.py ../v555 500 100
  extended evaluation: python stats.py ../extended_days600-999 600 400
Tests: exact two-sided conditional McNemar test (C1 vs C4) on daily budget exceedance, Bonferroni x3;
paired percentile bootstrap (20000 resamples, seed 555) of the mean gap E_C4 - 0.25 E_C1.
CVaR90 and CVaR95 are the means of the largest 10% and 5% of the daily severity values."""
import sys, json, math, pathlib, numpy as np
folder, off, N = pathlib.Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
conds = [("ac_engine", "0.3", "33-bus, sigma 0.30"), ("ac69", "0.2", "69-bus, sigma 0.20"), ("ac69", "0.3", "69-bus, sigma 0.30")]
BUDGET = 0.001 + 1e-10
out = []
for n, e, lab in conds:
    z = np.load(folder / f"fear_{n}_{off}_{N}_{e}.npz"); j = json.load(open(folder / f"fear_{n}_{off}_{N}_{e}.json"))
    d, r, base, sp = z["daily"], z["realized"], z["baseline"], z["spent"]
    k90, k95 = N // 10, N // 20
    def net(x):
        s = np.sort(x[:, 0])
        return dict(mean_severity=float(s.mean()), cvar90=float(s[-k90:].mean()), cvar95=float(s[-k95:].mean()), max_severity=float(s[-1]),
                    voltage_pct=float(x[:, 2].mean() / 24 * 100), thermal_pct=float(x[:, 3].mean() / 24 * 100), loss_kwh_day=float(x[:, 1].mean()))
    row = dict(condition=lab, days=N, calls=j["calls"], margin_m90=j["margin"][0], reference=net(base), controllers=[])
    for i in range(4):
        row["controllers"].append(dict(name=f"C{i+1}", exceed_days=int((r[i] > BUDGET).sum()), accepted_blocks=j["results"][i]["accepted"],
            export_kwh_day=float(d[i, :, 4].mean()), max_predicted_ledger=float(sp[i].max()), median_realized_ledger=float(np.median(r[i])),
            max_realized_ledger=float(r[i].max()), **net(d[i])))
    a, b = r[0] > BUDGET, r[3] > BUDGET
    u, v = int((a & ~b).sum()), int((~a & b).sum()); m = u + v
    p = min(1.0, 2 * sum(math.comb(m, k) for k in range(min(u, v) + 1)) / 2 ** m)
    rng = np.random.default_rng(555); ix = rng.integers(0, N, (20000, N)); gap = d[3, :, 4] - 0.25 * d[0, :, 4]
    row["C4_vs_C1"] = dict(both=int((a & b).sum()), improved=u, worsened=v, neither=int((~a & ~b).sum()), p=p, p_bonferroni=min(1.0, 3 * p),
        retention_pct=float(d[3, :, 4].mean() / d[0, :, 4].mean() * 100), mean_gap=float(gap.mean()), gap_ci95=np.quantile(gap[ix].mean(1), [0.025, 0.975]).tolist())
    out.append(row)
print(json.dumps(out, indent=2))
