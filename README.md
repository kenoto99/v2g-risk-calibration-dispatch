# State-dependent risk calibration and variable V2G dispatch

Code, synthetic data and raw outputs for the manuscript "State-dependent risk calibration and
variable V2G dispatch for coordinated EV-PV-BESS operation in active distribution networks".

The study screens two-hour vehicle-to-grid (V2G) discharge and recovery transactions with
nonlinear AC power flow against a daily budget of incremental network risk, on balanced 33-bus
and 69-bus radial feeders with PV generation and a battery energy storage system (BESS).
Everything here is simulation. No field measurements are included.

## Contents

| Path | Purpose |
|---|---|
| `v555/ac_engine.py` | 33-bus feeder (Baran and Wu data), backward/forward sweep power flow |
| `v555/ac69.py` | 69-bus feeder (MATPOWER `case69` data), backward/forward sweep power flow |
| `v555/adaptive.py` | Daily load shape used by the controller code (its stand-alone analysis needs a file that is not part of this archive) |
| `v555/variable.py` | The four controllers C1 to C4, AC screening, ledgers and daily outputs |
| `v555/run554.py`, `v555/run555.py` | Pilot run (days 480 to 499) and frozen final run (days 500 to 599) |
| `v555/stats555.py`, `v555/statistics555.json` | Original statistics script and its output for the final run |
| `v555/new_scenarios.npz`, `v555/errors.npy` | 1000 synthetic days (load, PV, EV data) and forecast-error draws |
| `v555/aggregate_dispatch_*.npz` | Fixed BESS and reactive schedules |
| `v555/fear_*_210_10_*.json` | Calibration outputs (days 210 to 219), source of the margin m90 |
| `v555/fear_*_480_20_*`, `v555/fear_*_500_100_*` | Pilot and final held-out outputs |
| `v555/protocol.txt`, `v555/NOTES_v554_v555.md` | Frozen protocol and the authors' run notes |
| `extended_days600-999/` | Post hoc run on days 600 to 999: protocol, run script and outputs |
| `opendss_check/` | Cross-check of the power-flow solver against OpenDSS on 216 hourly operating points |
| `analysis/stats.py` | Pre-specified statistics for either held-out set |
| `analysis/make_figures.py` | Result figures of the manuscript |

The scenario generator that produced `new_scenarios.npz` and `errors.npy` is not part of this
archive. The files themselves are included, so every reported number can be recomputed.

## Reproduce

```bash
pip install -r requirements.txt
cd v555
OPENBLAS_NUM_THREADS=1 python run555.py        # three conditions, about 40 s
cd ../analysis
python stats.py ../v555 500 100                # statistics of the final test set
python make_figures.py ../v555                 # fig_tradeoff.pdf, fig_ledger.pdf
```

`run555.py` rewrites the `fear_*_500_100_*` files in `v555/`. A repeated run reproduced the
stored `.npz` arrays exactly (maximum absolute difference 0).

Extended evaluation (days 600 to 999, 400 days per condition, about 2.5 min):

```bash
cp extended_days600-999/run_ext.py v555/ && cd v555
OPENBLAS_NUM_THREADS=1 python run_ext.py       # writes fear_*_600_400_* into v555/
cd ../analysis && python stats.py ../extended_days600-999 600 400
```

## Design of the evaluation

| Days | Use |
|---|---|
| 210 to 219 | Calibration of the empirical margin m90 |
| 480 to 499 | Exploratory pilot |
| 500 to 599 | Frozen final test, analysis fixed in `v555/protocol.txt` |
| 600 to 999 | Post hoc repetition, decided after the final test was known (`extended_days600-999/protocol_ext.txt`) |

Controllers: C1 fixed power without margin, C2 fixed power with the state-dependent margin,
C3 variable power without margin, C4 variable power with the margin.

## Main outcome

The combined controller C4 keeps most of the exported energy of C1 but does not reduce the
number of days on which the realized risk budget is exceeded by a statistically significant
amount, on either held-out set. The results establish neither absolute voltage security nor a
joint gain in risk and flexibility. See the manuscript for the full discussion and limitations.

## Citation and license

Please cite the archive using `CITATION.cff` (release v1.0.0: https://doi.org/10.5281/zenodo.24866226). The code and data are released under the MIT
License (see `LICENSE`).
