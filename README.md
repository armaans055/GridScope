# GridScope · EV bus charging and grid visibility

**Can a 4.16 kV feeder charge 12 buses overnight, and where should operators measure voltage?**

In the IEEE 123-node simulation, moving 3.6 MWh of charging from the evening peak to midnight cut peak demand **33.5%** and eliminated **640 annual overload hours**. Two simulated phasor sensors at buses **61 and 83** brought held-out voltage estimation error below a 0.20% design target.

[Reproduce the study](REPRODUCE.md) · [Engineering log](Engineering-log.md) · [Regression checks](checks.txt) · [Simulation data](summary.csv)

## PowerWorld Simulator 24 · AC load flow

![PowerWorld one-line showing two 115 kV paths, a 5 MVA transformer and separate campus and EV feeders](powerworld/peak/one-line.jpg)

**The transformer overloads before the voltage alarm trips.** The seven-bus model reached **114.1%** transformer loading with evening charging, while the minimum voltage stayed at **0.9804 pu**. With lower overnight campus demand and 900 kW of charging, loading fell to **58.3%**. Opening either supply path at peak also overloaded the remaining 5 MVA path.

**[Five solved cases and circuit diagrams](powerworld/README.md)** · [PowerWorld case](powerworld/peak/grid.pwb) · [Editable one-line](powerworld/peak/grid.pwd) · [Branch flows](powerworld/peak/branches.aux) · [Load-flow results](powerworld/results.csv)

| Analog acquisition board · KiCad 10 | Feeder demand · OpenDSS |
|:--:|:--:|
| ![Oblique KiCad render of six identical analog channels](figures/assembly.png) | ![One-minute comparison of evening and overnight source demand](figures/charging.png) |

The study uses synthetic loads inspired by [UCI’s campus microgrid](https://www.apep.uci.edu/PDF/Microgrid_Research_UCI_Microgrid_UCIMG_090921.pdf). The feeder, transmission equivalent and sensor tests use no campus operating data. The hardware is a CAD and firmware prototype awaiting bench validation.

## Charging strategy

Each bus takes 300 kWh at the meter. The model places the depot at bus 67 with 600 kW of rooftop solar. Six scenarios each run for 1,440 one-minute samples and 8,760 hourly samples. The annual comparison holds daily charging energy constant across all five charging cases.

| Annual case | Peak MVA | Hours above 5 MVA | Hours outside any limit |
|---|---:|---:|---:|
| Solar with no EV load | 3.847 | 0 | 48 |
| 1,800 kW from 18–20 | 5.780 | 640 | 735 |
| 1,800 kW with Volt-VAR | 5.990 | 730 | 732 |
| 600 kW from 22–04 | 3.847 | 0 | 129 |
| 400 kW from 21–06 | 3.847 | 0 | 65 |
| **900 kW from 00–04** | **3.847** | **0** | **48** |

**Decision.** Allocate 75 kW per vehicle for four hours if the fleet is available. All 48 remaining voltage flags occurred at the same timestamps as the baseline. Starting earlier at lower power introduced extra voltage flags. The tested Volt-VAR controller absorbed reactive power and increased apparent demand during the evening peak.

**Siting.** At full base load, bus 67 accepted 1,050 kW. The next 50 kW increment pushed source demand to 5,006 kVA. Each site was tested independently against 0.95–1.05 pu and a 5 MVA source screen based on the regulating bank. Line ampacity, protection and actual vehicle dwell times still require review.

<details>
<summary>Explore the 125-site hosting map and daily traces</summary>

![Hosting headroom in kW at each numbered site](hosting.png)
![One-minute source power and minimum voltage for all schedules](dispatch.png)

[Site results](hosting.csv) · [OpenDSS model and controls](grid.py) · [Feeder provenance](feeder/provenance.csv)
</details>

## Two-bus transmission sensitivity · PV, QV and N−1

**Neither path can carry the full modeled peak alone.** In a separate 115 kV equivalent, both paths are rated 5 MVA. At 5.4 MW and 1.2 Mvar, losing either path puts the survivor above 111% loading even though depot voltage stays above 1.00 pu. An operator watching voltage alone would miss the overload.

![Single-line comparison of intact service and each path outage, calculated from PowerWorld bus phasors](figures/outages.png)

The diagram uses solved PowerWorld 24 bus phasors and branch impedances. Open [depot.pwb](depot.pwb) and [depot.pwd](depot.pwd) together for the editable base-case one-line. [View the native PowerWorld image](figures/powerworld-native.jpg).

![PowerWorld voltage versus added MW and reactive injection versus voltage](transmission.png)

The scripted study ran 477 operating points plus three warm-ups. The maximum voltage discrepancy against an independent two-bus solution was **0.000023 pu**. The QV curves cover the solved branch only. The transmission model is a separate sensitivity test and does not establish a collapse margin.

[AC sweep and analytical check](transmission.py) · [Solved points](transmission.csv) · [Base network](source.raw) · [Simulator log](powerworld.log)

## From sensor accuracy to placement

The Python estimator fits a sinusoid over a centered 100 ms window and corrects the analog filter response. Worst steady-state total vector error (TVE) was **0.226%** across 58, 60 and 62 Hz and individual 10% harmonics through order 50. A 10° step produced **8.33%** peak TVE and returned below 1% at the +50 ms window center. The estimator needs another 50 ms to collect the centered window.

![Phase step response and held-out error by sensor count and measurement accuracy](figures/accuracy.png)

**Design choice.** Use that worst synthetic steady TVE as the assumed RMS noise level, split equally in variance between magnitude and angle. A fixed calibration bias could behave differently. On the unbalanced feeder, greedy covariance reduction over 400 training states selected these sites.

| Sensors | Buses | Complex voltage RMSE on 200 held-out states |
|---:|---|---:|
| 0 | Prior only | 1.369% |
| 1 | 61 | 0.297% |
| **2** | **61, 83** | **0.191%** |
| 3 | 61, 83, 151 | 0.161% |

A separate six-bus balanced experiment checked OpenDSS against pandapower to **1.33 × 10⁻⁷ pu**. Exhaustive search across 32 subsets per accuracy and 480 nonlinear weighted least-squares trials showed that two 0.226% sensors achieved 0.150% RMSE, compared with 0.228% for five 1% sensors. The full feeder uses greedy search and carries no global optimality guarantee.

[Signal tests](phasor.py) · [IEEE 123 placement](placement123.py) · [Balanced WLS](visibility.py) · [WLS plots](visibility.png) · [Solver agreement](agreement.csv)

## Hardware and embedded implementation

| Six-channel front end | Implementation and test evidence |
|:--:|:--|
| ![Top view of three voltage and three current channels](board.png) | **Analog** · Three buffered RC poles per channel. ngspice predicted −41.56 dB at the 7.68 kHz Nyquist frequency.<br><br>**Acquisition** · External AD7606, GNSS PPS and Teensy 4.1. Target 15,360 samples/s and 60 reports/s.<br><br>**Transport** · C++ firmware compiled. Python verified one CFG-2 and five DATA frames over UDP loopback, including CRC.<br><br>**CAD** · Zero reported ERC, DRC, connectivity or schematic parity issues. FreeCAD checks tray, lid and PCB envelope for overlap. |

**Timing budget.** In 20,000 passive-component tolerance draws, 95th-percentile TVE rose from 0.145% at 2 µs offset to 0.255% at 5 µs. That sets a 2 µs conversion-timing target for the bench test.

**Bench only.** The board accepts isolated low-voltage signals. Never connect mains or current-output CTs directly. The $200 planning allowance excludes transducers, labor and certification. Physical accuracy, timing, safety and third-party C37.118 interoperability remain unverified.

[KiCad project](analog.kicad_pro) · [Schematic](analog.kicad_sch) · [PCB](analog.kicad_pcb) · [FreeCAD](GridScope.FCStd) · [STEP](GridScope.step) · [Firmware](firmware/src) · [ngspice](filter.cir) · [Tolerance results](tolerance.csv)

## Run the checks

With Python 3.10 on Windows, run these commands from the repository root. Open **index.html** locally for the offline dashboard and bus lookup.

~~~powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python verify.py
.\.venv\Scripts\python portfolio.py
~~~

The checks validate saved study results and exercise the UDP fixture. [Full rebuild instructions](REPRODUCE.md) cover the simulators, CAD generators, firmware build and experimental assumptions.

