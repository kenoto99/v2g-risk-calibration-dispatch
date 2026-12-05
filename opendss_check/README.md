# OpenDSS cross-check of the power-flow solver

Nine cases (216 hourly operating points) of net bus injections on the 33-bus and 69-bus feeders,
exported from earlier dispatch runs that used the same backward/forward sweep solver and the same
feeder data as `v555/ac_engine.py` and `v555/ac69.py`. Each `case_*.npz` holds the injections
(`p`, `q` in kW and kvar), the branch data (`R`, `X`, `parent`) and the reference solver results
(`voltage`, `loss`).

Run `pip install -r requirements.txt` and `python verify_opendss.py`. The loads are balanced
three-phase constant-power loads with signed injections, the lines have no capacitance and the
source is near ideal. Only line losses are compared.

Result with OpenDSSDirect.py 0.9.4 (`opendss_results.json`): the largest differences over the
216 hours were 2.4e-9 p.u. in bus voltage magnitude, 8.4e-7 kW in hourly line losses and
4.3e-7 A in the largest branch current. The nominal-load cases of both feeders agree to within
4.1e-9 p.u.

The check covers the solver and the feeder data. It does not cover the operating points of the
final experiment in `v555/`, which are not stored hour by hour.
