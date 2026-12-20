# GridScope • Windows engineering package

[Engineering log](Engineering-log.md) · [Dashboard](index.html) · [Regression results](checks.txt)

A campus-inspired, synthetic study. For 12 buses at node 67, 900 kW over 00–04 delivered the same 3.6 MWh/day as 1,800 kW over 18–20 with no additional annual flagged timestamps. Two three-phase sensors at 61 and 83 achieved 0.191% held-out error given the simulated 0.226% accuracy assumption. This is a planning exercise. No campus data or physical testing.

## Reproduce on Windows

Use PowerShell in this directory. On the original PC, the working interpreter is ..\work\env\Scripts\python.exe. A fresh installation can use the following. Keep the project on a case-insensitive filesystem because the upstream DSS includes use mixed case.

~~~powershell
py -3.10 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -m pip install platformio==6.2.0
& $py grid.py
& $py phasor.py
& $py visibility.py
& $py placement123.py
& $py transmission.py verify
& $py verify.py
& $py dashboard.py
~~~

The original study installed OpenDSSDirect.py[extras]. Pinned transitive dependencies are recorded. The WLS library may print pandas SettingWithCopy warnings. Every trial checks the estimator success flag. The receiver and regression tests require assertions enabled. No cloud execution, no GitHub remote. Use a fresh copy for regeneration as outputs are replaced.

* grid.py runs six scenarios at each resolution with a new circuit per scenario. No random weather or weekend effects. Absolute profiles, controls and regulator history differ between hourly and minute grids. LoadMult is canceled on the depot so its meter power stays fixed. Solar is a negative load and chargers are ideal constant-power aggregates. All depot vehicles are available from 18–06. Check summary.csv, dispatch.png, hosting.csv and hosting.png. The first failure columns report the next increment beyond capacity. The map excludes named internal nodes. The 610 limit is a nameplate proxy. Other branch ratings are not enforced. No temperature derating, harmonic load flow or fault study.
* placement123.py uses independent lognormal load perturbations (log σ 0.15), common scaling 0.5–1 and net depot −450 to 1,800 kW. Sensor noise is isotropic Gaussian on normalized real and imaginary voltage, with RMS equal to the largest steady simulated TVE. The conditional mean uses empirical cross covariance and linear solves. Sites are added greedily. visibility.py separately enumerates every subset on a balanced radial case, scores the local AC Jacobian information matrix and validates the winners in nonlinear pandapower WLS. Seeded trials are conditional on the chosen operating distribution. No proof of global optimality on IEEE 123.
* ngspice 47 ran filter.cir with buffered ideal sources. On this machine run ..\work\ucrt64\bin\ngspice.exe -b -o spice.log filter.cir from this directory. Else use a local ngspice executable. response.txt is bundled. The input Thevenin resistance is 1 kΩ and the 2:1 divider gain is normalized away. phasor.py corrects the complex transfer, estimates the frequency independently and reports the signal at the window center. Its normalized peak convention cancels in TVE. verify.py additionally produces tolerance.csv. C37.118.1 steady screening does not cover the full frequency, ROCOF, dynamic, reporting latency, environmental or timing test program.
* PowerWorld Simulator Education-Evalution 24 is installed in Program Files under PowerWorld. Open depot.pwb for the intact case. The exported study.aux uses absolute paths. Run **python transmission.py prepare** after moving, then open study.aux in Simulator in a fresh working copy without old pw/*.aux or powerworld.log. Wait for 480 successful solves in powerworld.log. Then run **python transmission.py verify**. Each point is independently checked using the high-voltage root of u² − (E² − 2 Re(S Z*))u + |S Z|² = 0, u = |V|², S in per unit. PV and inverse QV sweeps use scripted rectangular Newton solves. The circuit is a stylized 115 kV equivalent on a 100 MVA base. Two path openings cover the two line contingencies. The base load is independent of OpenDSS. No continuation past the nose, full utility model, PVQV add-on output or utility reliability conclusion.
* Run board.py with KiCad 10 bundled python.exe, then schematic.py with Python 3.10. Open analog.kicad_pro. Run kicad-cli sch erc analog.kicad_sch -o erc.txt and kicad-cli pcb drc analog.kicad_pcb --schematic-parity -o drc.txt. The schematic is a pin map generated from the same manifest as the PCB. Library checks cannot detect shared design mistakes. Reference designators are in the CAD files, channel names on silk. Use FreeCAD 26.3 bundled python.exe to run case_model.py. Inspect GridScope.FCStd or GridScope.step. The tray is for the analog PCB only. The rail interface is an untested slide fit.
* Build firmware with **pio run -d firmware**. bench.hex is a build artifact for review. No flashing was performed. From a Visual Studio x64 developer prompt in firmware, run **cl /EHsc /O2 test.cpp** then **test.exe** and **python receiver.py**. Use a local isolated test network only for live mode. The code sends unencrypted fixed-profile UDP configuration and data, with no command channel, authentication, leap-second handling or independent PDC certification. A custom loopback decoder establishes internal consistency only.

## Prototype interface

**Isolated signal generator bench only. Never attach utility conductors or a current-output CT.** The prototype accepts six ground-referenced low-voltage outputs from independent isolated transducers, including voltage-output CTs with integral burdens. The PCB has no mains isolation, surge qualification or CT shorting hardware. The two small-signal clamp diodes per channel are not a safety barrier. Input dividers assume low output impedance. Verify source loading, rail absorption, common-mode limits, stability, input range and grounding before any build.

| Interface | Connection |
|---|---|
| J1–J6 | VA, VB, VC, IA, IB, IC in order. Pin 1 signal, pin 2 G |
| J7–J12 | Same order to external AD7606 channels 1–6. G to analog return |
| J13 | +9 V, G, −9 V in pin order. Regulated bench rails |
| ADC module | 16-bit AD7606, serial DOUTA, ±5 V, 3.3 V logic, no oversampling. Set unused channels per module instructions |
| Teensy 4.1 | D2 common CONVST A/B, D3 BUSY, D4 RESET, D10 CS, D12 DOUTA, D13 SCLK. Confirm serial straps and timing with a logic analyzer |
| GNSS | 3.3 V PPS to D5, UART TX to RX1 D0, 9600 baud UTC RMC at 1 Hz before next pulse. Verify validity and edge polarity |
| Ethernet | Native Ethernet adapter. Bench 192.168.67.67 to 192.168.67.1 UDP 4712. Run receiver.py --live on the isolated receiver |
| Frame | C37.118.2-style version 2 CFG-2 and DATA, ID 67, time base 15360, 60 frames/s, six rectangular RMS floating phasors, frequency and ROCOF |

The MCU assumes 1 V per engineering unit at the isolated source. Replace with measured voltage and current ratios and phase compensation. A PPS restarts the timer. Interrupt latency, missed deadlines, holdover, SPI mode, module behavior, time quality bits and actual jitter are unverified. Test at least 15,360 conversion strobes per second with scope timestamps and confirm every channel with known RMS and angle. Reject unsynchronized data. Check centered-window latency and frame drops against a reference before using the stream. The firmware estimator fits frequency on VA then shares it across phases. The Python estimator includes a DC term while the MCU assumes zero DC.

## Budget and scope

Planning allowances in USD, one unit, no vendor quotes. PCB 15, six dual amplifiers 30, passives and headers 15, ADC module 35, Teensy and Ethernet 40, GNSS and antenna 30, enclosure and rail hardware 15, power and harness 20. **$200 target** excluding transducers, test equipment, labor, shipping, tax and certification. Actual low-cost status remains unverified. No purchases. connections.csv lists the exact populated analog pin map. A digital carrier, certified isolation and field enclosure are separate future work.

## Source trail

[IEEE test case mirror](https://github.com/tshort/OpenDSS/tree/master/Distrib/IEEETestCases/123Bus) with blob IDs in feeder/provenance.csv • [UCI APEP context](https://www.apep.uci.edu/PDF/Microgrid_Research_UCI_Microgrid_UCIMG_090921.pdf) • [OpenPMU](https://sites.ecse.rpi.edu/~vanfrl/documents/publications/conference/2013/CP052_OpenPMU.pdf) • [OpenEdgePMU](https://www.mdpi.com/1996-1073/16/6/2756) • [pandapower](https://arxiv.org/abs/1709.06743) • [PowerWorld demo](https://www.powerworld.com/download-purchase/demo-software). Review upstream redistribution terms before any publication.
