from pathlib import Path
import csv,html
root=Path(__file__).resolve().parent
data=list(csv.DictReader((root/'dispersion.csv').open()))
body="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Lottery96 · Ten coefficients</title>
<style>body{font:16px/1.5 system-ui;color:#172c40;max-width:980px;margin:4% auto;padding:0 16px} h1{line-height:1.15} h2{margin-bottom:3px} section{break-inside:avoid} .line{display:grid;grid-template-columns:125px 1fr 85px;align-items:center;font-variant-numeric:tabular-nums;padding:3px 4px;border-bottom:1px solid #e8eef5} .track{height:10px;position:relative;background:#edf3f7;border-radius:4px} .bar,.dot{position:absolute;background:currentColor;border-radius:4px;height:10px} .dot{height:16px;width:4px;top:-3px;margin-left:-2px;background:#10273c} .bar{opacity:.52} b{text-align:right} small{color:#516275} .ref{background:#e7f7f2;color:#006b5b}.stress{color:#a34807;background:#fff3e8} @media(max-width:540px){.line{font-size:13px;grid-template-columns:95px 1fr 64px}}</style>
<small>LOTTERY96 &nbsp; / &nbsp; APPLE M2 &nbsp; / &nbsp; 60 ROUNDS EACH</small>
<h1>Native proof timings across ten coefficients</h1>
<p>Dots and numbers show median milliseconds. Bars span the middle 50% of runs. Each panel uses its own time scale. Hover over a row for its quartiles.</p>
<p>The green reference is 1/30. The orange stress case uses D = 23. All other cases use D = 100 million. M = 2³² − 1.</p>"""
for metric,title in [('witness_ms','Native witness'),('prove_ms','Prover alone'),('total_ms','Total proof generation'),('verify_ms','Verification including decompression')]:
 rows=[r for r in data if r['metric']==metric]
 lo=min(float(r['q25']) for r in rows)*.99
 hi=max(float(r['q75']) for r in rows)*1.01
 body+=f'<section><h2>{title}</h2><small>Displayed range {lo:.2f} to {hi:.2f} ms</small>'
 for j,r in enumerate(rows):
  a,m,b=[float(r[k]) for k in ('q25','median','q75')]
  name={0:'1/M',9:'(M−1)/M'}.get(j,r['fraction'])
  cl={0:'stress',3:'ref'}.get(j,'')
  x,y,z=[100*(v-lo)/(hi-lo) for v in (a,m,b)]
  body+=f'<div class="line {cl}" title="25th to 75th percentile · {a:.3f} to {b:.3f} ms"><span>{name}</span><div class="track"><div class="bar" style="left:{x}%;width:{z-x}%"></div><div class="dot" style="left:{y}%"></div></div><b>{m:.3f}</b></div>'
 body+='</section>'
body+='<p>One full depth-40 PoL circuit and one key pair. All 600 measured proofs verified. Total generation includes serialization, witness, proving and encoding. Verification is separate. The benchmark excludes rate derivation and wallet scanning.</p>'
(root/'comparison.html').write_text(body)
