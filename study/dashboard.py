"""Generate a portable, offline report with embedded plots and searchable site data."""
from pathlib import Path
import base64,os,pandas as pd
os.chdir(Path(__file__).parent)
s=pd.read_csv('summary.csv').query('samples==8760')
h=pd.read_csv('hosting.csv')
parts=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>GridScope | Depot study</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1080px;padding:5vw 4vw;color:#153849;background:#f3f6f5;font:17px/1.55 system-ui}header{padding:clamp(20px,5vw,55px);background:#10374a;color:white;border-radius:18px}header b{color:#80e2c0;letter-spacing:2px;font-size:13px}h1{font-size:clamp(32px,5vw,54px);line-height:1.08;max-width:760px}header p{max-width:710px}h2{letter-spacing:-.6px}section{margin:24px 0;padding:3%;background:white;border-radius:15px}img{display:block;width:100%;margin:auto}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}td,th{padding:10px;text-align:right;border-bottom:1px solid #dae3e3}td:first-child,th:first-child{text-align:left}tr:last-child{background:#d7f4e8;font-weight:600}div{overflow:auto}input{font:inherit;padding:9px;width:115px}output{display:inline-block;margin:10px;color:#016849;font-weight:700}a{color:#005678}small{font-size:14px} @media print{section{break-inside:avoid}body{padding:0;font-size:12px}header{color:black;background:white}}
</style><header><b>GRIDSCOPE &nbsp; / &nbsp; ENGINEERING STUDY &nbsp; 01</b>
<h1>Charging 12 buses overnight</h1><p>Moving 3.6 MWh to 00:00–04:00 cut the modeled peak from 5.78 to 3.85 MVA. The feeder still crossed its voltage limit during the same 48 hours as the baseline.</p><small>IEEE 123 feeder &nbsp; | &nbsp; Simulated demand and rooftop solar &nbsp; | &nbsp; No UCI operating data</small></header>
<section><h2>01 &nbsp; Charging windows</h2><p>All charging cases deliver 300 kWh per bus per day at the meter. The 900 kW schedule assumes that all buses can stay connected for four hours.</p><div><table><tr><th>Scenario</th><th>Peak MVA</th><th>Overload h</th><th>Flagged h</th><th>New flags vs baseline</th></tr>''']
for r,name in zip(s.itertuples(),['Solar only, no EV','1,800 kW · 18–20','600 kW · 22–04','1,800 kW + Volt-VAR','400 kW · 21–06','900 kW · 00–04']):
    parts.append(f'<tr><td>{name}</td><td>{r.peak_kVA/1000:.3f}</td><td>{r.overloads}</td><td>{r.flagged}</td><td>{r.new_flags}</td></tr>')
def plot(n,alt,w=960):
    data=base64.b64encode(Path(n+('.jpg' if n.endswith('one-line') else '.png')).read_bytes()).decode()
    parts.append(f'<img style="max-width:{w}px" alt="{alt}" src="data:image/{"jpeg" if n.endswith("one-line") else "png"};base64,{data}">')
parts.append('</table></div><p>Flags combine a 5 MVA source ceiling with 0.95–1.05 pu voltage bounds. Reactive absorption increased apparent power. The hourly study uses synthetic seasonal demand. The separate one-minute profile below shows a high-load day.</p>')
plot('../powerworld/fleet/schedule','Three charging schedules')
parts.append('''<h3>Compare the PowerWorld cases</h3>
<label>Charging window <select id="case" style="font:inherit;max-width:100%;padding:6px" onchange="document.querySelectorAll('.flow').forEach((el,i)=>el.hidden=i!==this.selectedIndex)">
<option>18–20 · All 12 at 150 kW</option><option>00–04 · All 12 at 75 kW</option><option>00–02 · Buses 01–06</option><option>02–04 · Buses 07–12</option></select></label>''')
for case,caption in [('peak','1,800 kW · Transformer at 114.1%'),('night','900 kW · Transformer at 58.3%'),('group_a','First six active · 900 kW'),('group_b','Last six active · 900 kW')]:
    parts.append('<div class="flow" '+('hidden' if case!='peak' else '')+'><p>'+caption+'</p>')
    plot('../powerworld/fleet/'+case+'/one-line',caption)
    parts.append('</div>')
parts.append('<h3>OpenDSS daily demand</h3>')
plot('../powerworld/fleet/schedule','Three charging schedules')
plot('dispatch','Daily source kVA and voltage')
parts.append('''</section><section><h2>02 &nbsp; Where can a depot connect?</h2><label>Bus number <input type="number" id="site" value="67"></label><output id="result"></output>
<p>Each dot represents a separate load ramp at full base demand. A zero means the first 50 kW failed. Compare three-phase primary sites for the depot. Line ampacity and protection checks remain open.</p>''')
plot('hosting','Feeder hosting capacity in kW')
parts.append('''</section><section><h2>03 &nbsp; Where do measurements help?</h2><p>For a 0.20% target, two three-phase sensors at 61 and 83 gave 0.191% complex voltage error across 200 held-out snapshots. The model treats the synthetic steady TVE of 0.226% as RMS measurement noise. Real bias can be correlated.</p>''')
plot('placement123','Greedy placement on the IEEE feeder')
parts.append('<p>Independent balanced check · Exhaustive subset search followed by nonlinear pandapower WLS. Buses 3 and 5 refer only to the six-bus test.</p>')
plot('visibility','WLS accuracy and budget curves')
parts.append('''</section><section><h2>04 &nbsp; What happens if one line opens?</h2><p>At 5.4 MW, either line outage overloads the remaining 5 MVA path while voltage stays above 1 pu. PowerWorld solved 477 points in a separate 115 kV model. QV traces show the solved operating branch only.</p>''')
plot('transmission','PowerWorld PV and QV operating curves')
parts.append('''</section><section><h2>05 &nbsp; From voltage to a data frame</h2><p>The six-channel analog prototype feeds external ADC, GNSS and controller modules. A 10° phase step produced 8.33% peak TVE and recovered below 1% at a +50 ms window center. Static screening passed. Physical timing, calibration, protection and third-party interoperability remain unverified.</p>''')
plot('../hardware/board','KiCad rendering of analog prototype',480)
parts.append('''<p><strong>Isolated low-voltage bench only.</strong> No direct grid or current-output CT connections.</p></section><a href="../powerworld/README.md">PowerWorld cases</a><script>const buses='''+h.set_index('bus')[['phases','capacity']].to_json(orient='index')+''';const field=document.querySelector('#site');function update(){const b=buses[field.value];document.querySelector('#result').textContent=b?b.capacity+' kW  /  phase conductors '+b.phases+(field.value==='610'?'  /  480 V secondary':'  /  4.16 kV'):'No numbered site in study'}field.oninput=update;update()</script></html>''')
Path('index.html').write_text(''.join(parts),encoding='utf8')
