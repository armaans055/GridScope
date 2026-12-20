# PowerWorld Simulator 24 | Seven-bus AC load flow

Open the **grid.pwb** case and its matching **grid.pwd** diagram from the same scenario folder. Use Run Mode → Solve Power Flow to recompute. Each image below is a native Simulator export. The red disk on the main transformer indicates loading above its 5 MVA rating. Bus voltages are per unit.

## Evening simultaneous charging

![PowerWorld peak load flow](peak/one-line.jpg)

[Case](peak/grid.pwb) · [Editable one-line](peak/grid.pwd) · [Bus voltages and angles](peak/buses.aux) · [Branch MW and Mvar](peak/branches.aux) · [Solver output](peak/flow.log)

## Operating limits

| Case | Grid MW | Loss kW | Transformer MVA | Loading | Heaviest path MVA | Depot pu |
|---|---:|---:|---:|---:|---:|---:|
| [Evening without EVs](base/) | 3.651 | 51.0 | 3.902 | 78.0% | 2.115 | 0.99374 |
| [Evening + 1.8 MW](peak/) | 5.493 | 93.3 | 5.705 | 114.1% | 3.097 | 0.98404 |
| [Overnight + 0.9 MW](night/) | 2.824 | 24.2 | 2.916 | 58.3% | 1.577 | 1.00237 |
| [North open at peak](north_out/) | 5.513 | 113.2 | 5.709 | 114.2% | 5.808 | 0.97405 |
| [South open at peak](south_out/) | 5.506 | 106.1 | 5.708 | 114.2% | 5.790 | 0.97707 |

**The transformer limits evening charging even with both supply paths available.** Adding 1.8 MW at the same campus demand raises real losses by 42.3 kW. Each single line outage also overloads the other path. The lowest bus voltage among all five scenarios is 0.97032 pu. A 0.95 pu alarm alone misses every overload.

## Overnight charging

![PowerWorld overnight load flow](night/one-line.jpg)

## Line contingencies at the evening peak

| North source breaker open | South source breaker open |
|---|---|
| ![North line outage](north_out/one-line.jpg) | ![South line outage](south_out/one-line.jpg) |

## Modeling and verification

This is a synthetic, balanced positive-sequence extension of the two-bus transmission model. The 1.02 pu slack feeds two parallel 115 kV paths through buses 2 and 3. Bus 4 feeds the 4.16 kV bus 5 through a 5 MVA transformer with 0.8% resistance and 5.5% reactance on its own base. Separate branches feed campus bus 6 and depot bus 7. The evening campus load is 3.6 MW + 1.2 Mvar. Overnight it is 1.9 MW + 0.64 Mvar. EV load is unity power factor. No solar generation is assumed in these snapshots. The night comparison includes lower background demand. The annual OpenDSS study tests the complete energy schedules separately.

Each outage opens only branch 1–2 or 1–3. The intermediate bus remains connected at the receiving end. Path loading uses the source terminal. Transformer loading uses the high-side terminal. Each apparent power equals the magnitude of the complex MW + jMvar flow. PowerWorld's oneline gauges display current utilization, which can differ slightly from the MVA ratios.

[check.py](check.py) sums real losses from both terminals of each branch. The largest complex mismatch between grid injection and specified demand plus losses was 0.935 kVA. [Full precision summary](results.csv).

## Regenerate

In a fresh directory copy the powerworld folder and its parent source.raw. From powerworld run python prepare_layout.py then python run.py. Open the regenerated run.aux in Simulator 24. This file contains local absolute paths, so regenerate it after moving. Use a scratch copy without prior solver outputs to avoid overwrite prompts. The script imports PTI 33, loads network.axd, saves the native diagram, solves a +0.2 MW warm-up, restores the specified load, solves rectangular Newton AC power flow and saves each case and image. Run python check.py after all five branches.aux files appear. Logs may include preceding solves in the same session.

The original.axd template came from PowerWorld auto-insertion. The network.axd file adjusts the voltage labels and display precision. The individual layout.axd files are alternate auto-insertion inputs. The [original two-bus sweeps](../transmission.csv) cover a different network and omit the distribution transformer.
