# GridScope

Can a campus depot charge overnight without overloading its feeder? How much measurement accuracy buys a useful improvement in visibility?

Recommendation   |   Move the 3.6 MWh charging block to 00:00–04:00. The annual model adds zero flagged hours under this schedule. For an illustrative 0.20% estimation target, test two sensors at buses 61 and 83. All engineering runs used synthetic inputs. Hardware validation remains open.

## 1. Study boundary

19 December 2026 | Windows workstation. Local source and isolated Python environment. No GitHub publication. The UCI microgrid motivates the case. All profiles are synthetic and the circuit is the [IEEE 123-node benchmark](https://github.com/tshort/OpenDSS/tree/master/Distrib/IEEETestCases/123Bus). No campus operating records are used.

The 4.16 kV master represents a stiff source and a 5 MVA regulating bank. Use 5 MVA as a planning screen. Separate the distribution study from a balanced estimation experiment and a transmission sensitivity model. Keep prototype hardware isolated from utility conductors.

## 2. Feeder experiment

At bus 67, twelve 150 kW ports charge for two hours from 18:00 or share 600 kW for six hours from 22:00. Both supply 300 kWh per vehicle at the meter. A 600 kW solar profile peaks at noon. The baseline retains solar. Net constant power at the primary bus omits charger transformers and conversion losses.

OpenDSS solves each snapshot with settled regulator controls. Demand follows daytime and evening Gaussian peaks with seasonal scaling. Annual runs sample hourly, so they miss intra-hour events. Limits are 0.95–1.05 pu and 5,000 kVA at the source. Cable ampacity, protection and interconnection approval remain outside this screen.

At one-minute resolution, simultaneous charging reaches 5,780 kVA and breaches limits for 120 minutes. Managed charging and baseline each peak at 3,846 kVA and flag three minutes. The 15,000 kvar/pu local droop controller at unity reference, capped at ±750 kvar, reaches 5,969 kVA. Absorbing reactive power can worsen the source constraint.

Annual flagged hours out of 8,760 are 48 baseline, 735 simultaneous, 129 managed and 732 with droop. Managed voltage peaks at 1.05042 pu. Retain the strict flags and check regulator settings before committing capacity.

The hosting sweep raises net demand in 50 kW increments with regulators retaining prior taps. Bus 67 accepts 1,050 kW at full base demand. At 1,100 kW the source reaches 5,006 kVA. This is a site screen, not a sum of simultaneous allowances.

## 3. Signal chain

ngspice 47 evaluated three buffered 1 kΩ / 100 nF poles. Gain is −0.019 dB at 60 Hz, −41.56 dB at 7.68 kHz and −59.11 dB at 15.30 kHz. The Python transfer function agrees within 0.001 dB at all three frequencies.

At 15,360 samples/s a centered 100 ms fit searches 54–66 Hz and compensates nominal complex gain. Inputs include 0.2% gain bias, 2 µs offset, white noise and quantization. Across 58/60/62 Hz and individual 10% harmonics 2–50, worst steady TVE is 0.226%, below a [1% screening threshold](https://oss.mx/data/documents/Sinopsis%20C37.118%20%281y2%29%202011.pdf). A +10° step peaks at 8.33% and returns below 1% at +50 ms by center timestamp. Add 50 ms for data collection. The splice omits filter settling. These are synthetic tests only.

## 4. Estimation and placement

On the independent six-bus balanced circuit, OpenDSS and [pandapower](https://arxiv.org/abs/1709.06743) agree within 1.33 × 10⁻⁷ pu in complex voltage. Identical branches use 0.09 + j0.12 Ω, zero shunt and 4.16 kV. This checks sign, units and phase conventions before adding noise.

The five candidate buses have load P/Q pseudo-measurements with standard deviations of 80 kW and 40 kvar. The reference voltage has 0.002 pu uncertainty. Split the simulated worst steady TVE equally in variance between magnitude and angle as a sensitivity assumption. Fixed calibration bias in real devices is correlated and requires a separate test.

Enumerate all 32 subsets per accuracy. Minimize the trace of linearized complex voltage covariance at each budget, then run pandapower nonlinear WLS for 20 common random trials per winning set. Across four accuracies and six budgets all 480 solves converged. With 0.226% TVE the estimated RMS error falls from 0.274% pu without PMUs to 0.192% at bus 3 and 0.150% at buses 3 and 5. Five sensors at 1% yield 0.228%. In this example two better sensors beat five noisier ones. These numbers apply to the balanced model only.

## 5. Mechanical and electrical review

The 101.6 × 121.92 mm two-layer analog board has six divider and clamp networks, six dual amplifiers, three poles per channel and keyed-by-label signal rows. KiCad 10.0.9 reports zero DRC violations and zero unconnected pads. That check only covers the encoded layout. Verify the pin map against connections.csv and independently review before building.

FreeCAD 26.3 checks three solid bodies for overlap. Moving the lid bosses outward removed an initial collision with the board. The tray slides onto a free 35 mm rail end. Check print tolerances, restraint, wiring clearance and component heights on a physical sample. Keep the enclosure and analog prototype on an isolated bench.

## 6. [PowerWorld Simulator 24](https://www.powerworld.com/download-purchase/demo-software)

The education edition solved a synthetic 115 kV equivalent with a 1.02 pu slack and two parallel 5 MVA paths. On a 100 MVA base their impedances are 0.08 + j0.60 and 0.10 + j0.70 pu. The 3.6 MW / 1.2 Mvar load approximates the scale of the distribution peak. This is a separate static stress test without iterative transmission–distribution coupling.

Open each path in turn and compare against the intact grid. At 5.4 MW the most loaded sending end carries 2.999 MVA intact, 5.611 MVA with path 1 out and 5.597 MVA with path 2 out. Respective voltages are 1.01367, 1.00563 and 1.00810 pu. Transfer capacity binds before low voltage.

The AUX script sweeps 61 load points and two sets of 49 reactive injection points per topology. The QV plots invert a reactive injection sweep along the solved branch. They do not establish a collapse margin. These are scripted AC solutions, without the PVQV add-on workflow.

The first solve in each original sweep showed up to 0.000547 pu deviation from the two-bus closed form. Starting each topology at 3.3 MW before recording data reduced the worst deviation to 0.0000227 pu. All 480 power flows succeeded including warm-ups. The archive retains the native base case, raw models, simulator log, all 477 exports and the verification code.

## 7. IEEE 123 placement

Use 400 simulated snapshots to estimate covariance, then hold out 200 more. Each snapshot varies base load, individual loads and net depot power. Normalize each phase by the magnitude of its training mean voltage. Greedily select the three-phase primary bus with greatest reduction in posterior trace and estimate voltages by linear conditional expectation.

At modeled 0.226% TVE, held-out complex RMSE is 1.369% without observations, 0.297% at bus 61, 0.191% with 61 and 83, and 0.161% after adding 151. For an illustrative 0.20% error target, start with two instruments. At 0.10% TVE, the selected pair changes to 57 and 72. This greedy study cannot certify a global optimum. Field access, telemetry availability, time correlation and common GNSS error could change the ranking.

## 8. Embedded prototype

The Teensy 4.1 build uses a separate AD7606 board, GNSS RMC and PPS inputs and native Ethernet. The timer alternates integer tick counts to approximate 15,360 samples/s. A six-channel ring buffer feeds a 60 frame/s estimator. A local C++ fixture at 58–62 Hz measured under 0.003% TVE on ideal quantized signals. This fixture omits the biases in the Python study.

A Python receiver verified configuration and data lengths, frequency and CRC for six local UDP datagrams generated by the C++ encoder. Further tests must measure PPS-to-conversion jitter, SPI alignment, packet loss, deadline misses, transducer calibration and third-party concentrator compatibility. No device was flashed or attached.

## 9. Final operating recommendation

Charge at 900 kW from midnight to 04:00 if all twelve vehicles are available. At 75 kW per bus each receives 300 kWh at the meter. Validate dwell times, charger efficiency and departure state of charge before translating this into dispatch instructions.

The annual peak falls from 5.780 to 3.847 MVA. During the recommended charging interval the peak is 2.849 MVA. The 640 overload hours disappear. Every one of the remaining 48 voltage flags occurs at a baseline timestamp. A 400 kW alternative from 21:00 to 06:00 flags 65 hours. The earlier 600 kW schedule adds 81 flagged hours. Control history matters, so the lowest charging power does not automatically win.

The expanded hosting map covers 125 numbered sites including 66 three-phase primary locations, three two-phase sites, 55 single-phase sites and the 480 V delta secondary. At 610 the secondary transformer imposes a 150 kVA ceiling. A grounded wye trial did not converge there. Matching the modeled delta connection corrected the issue. A zero entry means the first 50 kW increment failed. Only three-phase primary sites are comparable candidates for the modeled depot.

## 10. Timing budget and verification

Twenty thousand independent draws of ±0.1% resistor and ±1% capacitor variation give 0.145% 95th percentile TVE at 2 µs timing offset and 0.255% at 5 µs. At 25 µs the 95th percentile passes 1%. The design target is ≤2 µs at conversion and ≤0.25% calibrated steady TVE. These are engineering targets. The tolerance study isolates passive components and clock error, so do not add its totals to the separate waveform test.

KiCad reports zero ERC errors or warnings, zero DRC violations and zero schematic parity issues. The custom symbols have passive pins. ERC cannot establish amplifier stability, input safety or timing. The ADC, GNSS and Ethernet controller are external modules. The 3D case covers the analog board only.

## 11. Reproduction and interview notes

Open index.html for the graphical report. README.md describes the environment, runs, hardware harness, budget and limits. Run verify.py to check equal energy, baseline timestamp equivalence, hosting coverage, cross-tool agreement, signal accuracy, placement sweeps, PowerWorld convergence, KiCad reports and local UDP decoding.

A useful APEP discussion starts with why the 900 kW schedule outperformed the 400 kW schedule. Ask whether anonymized bus arrival, departure and feeder voltage traces could test that sensitivity. [UCI describes](https://www.apep.uci.edu/PDF/Microgrid_Research_UCI_Microgrid_UCIMG_090921.pdf) electric bus infrastructure and a 2 MW / 500 kWh substation battery. The battery is context only and contributes no simulated energy.

[OpenPMU](https://sites.ecse.rpi.edu/~vanfrl/documents/publications/conference/2013/CP052_OpenPMU.pdf) motivates the separation of synchronized acquisition and estimation. [OpenEdgePMU](https://www.mdpi.com/1996-1073/16/6/2756) provides a benchmark for expandable edge processing. GridScope instead evaluates an explicit accuracy budget against sensor placement and feeder impacts. No side-by-side hardware performance or purchase-cost advantage has been established.

## 12. Handoff

The final six schedules cover 61,200 time steps across minute and hourly runs. The 900 kW case matches every flagged baseline timestamp. Its charging-window peak is 2.849 MVA. The comparison is conditional on the assumed fleet availability, demand profile and regulator behavior.

The unquoted one-off budget is $200, including $60 for analog hardware, $35 for the ADC, $40 for controller and Ethernet, $30 for GNSS, $15 for the enclosure and $20 for power and wiring. It excludes isolated transducers, labor, instrumentation, tax, shipping and certification. No components were ordered.

Use the report’s bus lookup to examine the 125 numbered sites. The project package also includes a native PowerWorld case, KiCad files, FreeCAD and STEP models, firmware source and bench build, simulation inputs, outputs, a rerun guide and regression checks. The software and CAD were exercised on Windows. Physical construction, calibration, safety review, and live interoperability remain open.



