# Twelve chargers in PowerWorld

Run `./Compare.ps1` from this folder in PowerShell on a Windows PC with PowerWorld Simulator 24. It opens four solved views and compares the line and charger readings with the saved results. To open one view manually, select its grid.pwb case and matching grid.pwd diagram.

| Charging schedule | Case | Diagram | Individual readings |
|---|---|---|---|
| 18–20 · All 12 at 150 kW | [Case](fleet/peak/grid.pwb) | [Diagram](fleet/peak/grid.pwd) | [MW](fleet/peak/chargers.aux) |
| 00–04 · All 12 at 75 kW | [Case](fleet/night/grid.pwb) | [Diagram](fleet/night/grid.pwd) | [MW](fleet/night/chargers.aux) |
| 00–02 · Buses 01–06 at 150 kW | [Case](fleet/group_a/grid.pwb) | [Diagram](fleet/group_a/grid.pwd) | [MW](fleet/group_a/chargers.aux) |
| 02–04 · Buses 07–12 at 150 kW | [Case](fleet/group_b/grid.pwb) | [Diagram](fleet/group_b/grid.pwd) | [MW](fleet/group_b/chargers.aux) |

## How to read the diagram

The depot line has 12 separate load arrows. Each number is a charger ID paired with the same bus number. Select a load on electrical bus 7 to inspect or change its power. A reading of 0.150 MW means 150 kW. Gray indicates a waiting or finished charger in the saved view. The colors are fixed for each snapshot. Read the MW fields after editing a case.

### Midnight to 02:00

![The first six chargers are active](fleet/group_a/one-line.jpg)

### 02:00 to 04:00

![The last six chargers are active](fleet/group_b/one-line.jpg)

Both groups draw 900 kW in total. The line feeding the depot carries about 0.902 MW because some power is lost in the line.

## Model limits and checks

The 12 loads share one 4.16 kV connection. They represent charger input power. The model omits individual cable losses, charger conversion losses and battery state of charge. The four views are separate AC solutions. The [schedule chart](fleet/schedule.png) applies those readings to the planned time windows. Both overnight rotations assume the same 1.9 MW campus load.

[All eight cases](fleet/fleet.csv) include a [fixed-demand comparison](fleet/limited/), [no charging](fleet/base/) and [north](fleet/north_out/) and [south](fleet/south_out/) outages. The original combined-load cases remain in this parent folder for comparison.

To rebuild, use a scratch copy of fleet with only the Python scripts, source.raw and network.axd. Run `python run.py` there, open the generated run.aux in Simulator 24 and wait for the eight exports. Run `python schedule.py` to check IDs, power balance, energy and peak demand, and regenerate the chart.
