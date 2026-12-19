import json
from html import escape
from pathlib import Path
d=json.loads(Path('output/receipt.json').read_text())['sensitivity'][0]['scenarios']
labels={'baseline':'Baseline','hospital':'Hospital removed','damage':'Damage screen','combined':'Both restrictions'}
rows=[]
for i,(k,label) in enumerate(labels.items()):
 r=d[k]; n=r['reached']; y=130+i*58
 rows.append(f'<text x="32" y="{y+14}" class="row">{escape(label)}</text><rect x="225" y="{y}" width="{49*7}" height="20" fill="#f0b48b"/><rect x="225" y="{y}" width="{n*7}" height="20" fill="#26676b"/><text x="585" y="{y+14}" class="row">{n} / 49</text><text x="726" y="{y+14}" class="row">+{r["median_added_km_among_reached"]:.2f} km</text>')
Path('output/ahr-summary.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="410" viewBox="0 0 880 410" role="img" aria-labelledby="title desc">
<title id="title">Ahr 2021 hospital access scenario</title><desc id="desc">Four simulations with 49 baseline-reachable settlement centres. Removing Maria-Hilf alone leaves all 49 connected. Applying the damage screen leaves 25 connected; adding the hospital restriction lengthens remaining paths without disconnecting additional centres.</desc>
<style>text{{font-family:Arial,sans-serif;fill:#162d33}}.row{{font-size:16px}}.sub{{font-size:13px}}</style>
<rect width="880" height="410" fill="#fcfdfd"/><text x="32" y="49" font-size="28" font-weight="bold">Deleting a destination can lengthen remaining routes</text>
<text x="32" y="77" font-size="16">Ahr 2021 · model stress test, not observed road closures</text>
<text x="225" y="114" class="sub">Modeled connected</text><text x="590" y="114" class="sub">Connected</text><text x="720" y="114" class="sub">Median added distance*</text>
{''.join(rows)}
<text x="32" y="374" class="sub">* Among still-connected points, relative to baseline. Counts refer to settlement centres, not people.</text>
<text x="32" y="395" class="sub">Jan 2021 OSM · 16 July DLR affected areas · 17 July Ahrweiler district evacuation notice</text>
</svg>''')
