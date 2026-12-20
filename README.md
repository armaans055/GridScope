# GridScope | Charging 12 electric buses

A 5 MVA transformer serves a campus and a bus depot. Can it handle 12 chargers at once?

**At 150 kW per bus, the evening load exceeded the transformer rating.** Cutting each charger to 75 kW brought the load below the rating. Starting at midnight left more room for other loads.

## PowerWorld load flow

| All 12 buses at full power | Managed overnight charging |
|---|---|
| ![Evening power flow from grid to campus and depot](powerworld/peak/one-line.jpg) | ![Overnight power flow from grid to campus and depot](powerworld/night/one-line.jpg) |
| 1,800 kW for 2 hours | 900 kW for 4 hours |
| **114.1%** transformer loading | **58.3%** transformer loading |

Both schedules deliver 300 kWh per bus at the meter. The arrows show real power in MW. The transformer rating also accounts for reactive power, so its loading uses MVA.

| PowerWorld case | Campus MW | Charging MW | Transformer MVA | Loading | Losses |
|---|---:|---:|---:|---:|---:|
| [Evening without charging](powerworld/base/) | 3.6 | 0 | 3.902 | 78.0% | 51.0 kW |
| [All chargers at full power](powerworld/peak/) | 3.6 | 1.8 | 5.705 | 114.1% | 93.3 kW |
| [Half power, same evening demand](powerworld/limited/) | 3.6 | 0.9 | 4.792 | 95.8% | 68.4 kW |
| [Half power after midnight](powerworld/night/) | 1.9 | 0.9 | 2.916 | 58.3% | 24.2 kW |

The third row isolates the effect of charger power. The overnight result also benefits from lower campus demand.

[Open both cases in PowerWorld](powerworld/README.md) · [Download results](powerworld/results.csv) · [Run the checks](REPRODUCE.md)

## A year of charging

On the IEEE 123-node feeder, the midnight schedule cut peak demand from **5.78 to 3.85 MVA**. Hours above 5 MVA fell from **640 to zero**. The same 48 hours exceeded the voltage limit with or without overnight charging.

![One-minute OpenDSS results for a high-demand day](figures/charging.png)

OpenDSS tested six schedules over a year at hourly intervals and one day at one-minute intervals. This larger feeder model is separate from the seven-bus PowerWorld circuit.

[Annual results](summary.csv) · [Charging capacity by location](hosting.png) · [OpenDSS code](grid.py)

## Where to measure voltage

Two sensors at buses **61 and 83** reduced average voltage error from 1.37% to 0.19% across 200 test conditions, measured as root mean square error. The model used 0.226% sensor error from simulated waveforms.

| Six-channel sensor board | Measurement tests |
|---|---|
| ![KiCad rendering of the analog board](figures/assembly.png) | ![Phase step response and voltage error by sensor count](figures/accuracy.png) |

The board is a bench prototype for isolated low-voltage signals. The firmware compiled and passed a local network test. Hardware accuracy and timing still need physical tests. Never connect the board directly to mains or a current-output transformer.

[KiCad project](analog.kicad_pro) · [FreeCAD enclosure](GridScope.FCStd) · [Firmware](firmware/src/) · [Sensor placement](placement123.py)

The models use synthetic demand inspired by [UCI’s campus microgrid](https://www.apep.uci.edu/PDF/Microgrid_Research_UCI_Microgrid_UCIMG_090921.pdf). No campus operating data was used.
