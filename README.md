# GridScope | Charging 12 electric buses

A 5 MVA transformer serves a campus and a bus depot. Can it handle 12 chargers at once?

**At 150 kW per bus, the evening load exceeded the transformer rating.** Cutting each charger to 75 kW brought the load below the rating. Starting at midnight left more room for other loads.

## Three ways to charge the fleet

![Charging power by bus and hour](powerworld/fleet/schedule.png)

Each bus receives **300 kWh**. Sharing power and rotating groups both cut the depot peak from **1,800 to 900 kW**.

## PowerWorld load flow

![Twelve separate charger loads connected to the depot in PowerWorld](powerworld/fleet/peak/one-line.jpg)

Each arrow along the bottom is a separate charger. In the rotation below, the teal readings show which six buses are charging. Gray readings show zero power.

| Midnight to 02:00 · buses 01–06 | 02:00 to 04:00 · buses 07–12 |
|---|---|
| ![First group charging](powerworld/fleet/group_a/one-line.jpg) | ![Second group charging](powerworld/fleet/group_b/one-line.jpg) |

[Open the four PowerWorld views](powerworld/README.md) · [Individual charger readings](powerworld/fleet/fleet.csv) · [All 12 at 75 kW](powerworld/fleet/night/one-line.jpg)

| PowerWorld case | Campus MW | Charging MW | Transformer MVA | Loading | Losses |
|---|---:|---:|---:|---:|---:|
| [Evening without charging](powerworld/fleet/base/) | 3.6 | 0 | 3.902 | 78.0% | 51.0 kW |
| [All chargers at full power](powerworld/fleet/peak/) | 3.6 | 1.8 | 5.705 | 114.1% | 93.3 kW |
| [Half power, same evening demand](powerworld/fleet/limited/) | 3.6 | 0.9 | 4.792 | 95.8% | 68.4 kW |
| [Half power after midnight](powerworld/fleet/night/) | 1.9 | 0.9 | 2.916 | 58.3% | 24.2 kW |

The third row isolates the effect of charger power. The overnight result also benefits from lower campus demand.

[Run the checks](REPRODUCE.md) · [Offline dashboard](study/index.html)

## A year of charging

On the IEEE 123-node feeder, the midnight schedule cut peak demand from **5.78 to 3.85 MVA**. Hours above 5 MVA fell from **640 to zero**. The same 48 hours exceeded the voltage limit with or without overnight charging.

![One-minute OpenDSS results for a high-demand day](study/figures/charging.png)

OpenDSS tested six schedules over a year at hourly intervals and one day at one-minute intervals. This larger feeder model is separate from the seven-bus PowerWorld circuit.

[Annual results](study/summary.csv) · [Charging capacity by location](study/hosting.png) · [OpenDSS code](study/grid.py)

## Where to measure voltage

Two sensors at buses **61 and 83** reduced voltage error from 1.37% to 0.19% across 200 test conditions, measured as root mean square error. The model used 0.226% sensor error from simulated waveforms.

| Six-channel sensor board | Measurement tests |
|---|---|
| ![KiCad rendering of the analog board](study/figures/assembly.png) | ![Phase step response and voltage error by sensor count](study/figures/accuracy.png) |

The board is an untested low-voltage prototype. See the [hardware limits](REPRODUCE.md#prototype-interface) before use.

[KiCad project](hardware/analog.kicad_pro) · [FreeCAD enclosure](hardware/GridScope.FCStd) · [Firmware](firmware/src/) · [Sensor placement](study/placement123.py)

The models use synthetic demand inspired by [UCI’s campus microgrid](https://www.apep.uci.edu/PDF/Microgrid_Research_UCI_Microgrid_UCIMG_090921.pdf). No campus operating data was used.

