# PowerWorld load flow

From this folder, run `./Compare.ps1` in PowerShell on Windows with PowerWorld Simulator 24 installed. It opens two windows, solves both cases and checks each line flow against the saved results. To open a case manually, open its grid.pwb and matching grid.pwd together, then select Run Mode and Solve Power Flow.

## All 12 buses charging at 150 kW each

![Full power at 18:00](peak/one-line.jpg)

[Case](peak/grid.pwb) · [Diagram](peak/grid.pwd) · [Line flows](peak/branches.aux) · [Voltages](peak/buses.aux)

## All 12 buses charging at 75 kW each after midnight

![Managed overnight charging](night/one-line.jpg)

[Case](night/grid.pwb) · [Diagram](night/grid.pwd) · [Line flows](night/branches.aux) · [Voltages](night/buses.aux)

The depot is one combined load at bus 7. Its arrow includes losses on the line, so it reads 1.81 MW for a 1.80 MW load. Two 115 kV paths feed the transformer between buses 4 and 5. The campus and depot operate at 4.16 kV. A voltage of 1.00 pu means rated voltage.

## What changes when only charger power changes?

At the same 3.6 MW campus demand, reducing charging from 1.8 to 0.9 MW cut transformer loading from 114.1% to 95.8%. This leaves little room for additional demand.

[Evening at half power](limited/one-line.jpg) · [Evening without buses](base/one-line.jpg)

## What if a supply line opens?

At full evening demand, opening the [north line](north_out/one-line.jpg) pushed the other path to 5.808 MVA. Opening the [south line](south_out/one-line.jpg) pushed the other path to 5.790 MVA. Each path is rated 5 MVA. Voltage stayed above 0.97 pu in both cases, so a low-voltage alarm alone would miss the overload.

[Six results](results.csv) · [Power balance check](check.py) · [Separate two-bus voltage study](../transmission.png)

## Rebuild the cases

Use a fresh working copy with the parent source.raw file. Run `python prepare_layout.py`, then `python run.py`. Open the generated run.aux in Simulator 24. It imports the networks, solves once with 0.2 MW of extra campus load, restores the specified load and solves again. Run `python check.py` after the exports finish. The largest difference between grid supply and demand plus losses was under 1 kVA.

The inputs are synthetic. The diagrams are PowerWorld exports. The logs use shortened local paths.
