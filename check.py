"""Verify a local replay against the published summary and regenerate the comparison."""
import hashlib
import csv
import json
import math
import sys
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent
TABLE = ROOT / "summary.csv"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def extract(path):
    data = json.loads(path.read_text())
    for sample in data['sensitivity']:
        cases = sample['scenarios']
        roads = cases['damage']['km_by_origin']
        both = cases['combined']['km_by_origin']
        require(roads.keys() == both.keys() and len(both) == 25, 'Reachable set changed')
        require(sum(v > roads[k] for k, v in both.items()) == 14, 'Route comparison changed')
        require(cases['combined']['disconnected'] == 24, 'Different disconnection count')
    require(len(data['sensitivity']) == 4, 'Incomplete scenario panel')
    return [(label, cases[key]['median_added_km_among_reached']) for key,label in
            [('baseline','Baseline'),('hospital','Hospital removed'),('damage','Roads screened'),('combined','Both restrictions')]]


MEASURE = 'Ahr Valley | Median extra distance among reachable settlements (km)'


def render(rows):
    height = len(rows)*41 + 82
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 {height}" width="860" height="{height}" role="img">',
           f'<title>{escape(MEASURE)}</title>',
           '<rect width="100%" height="100%" rx="10" fill="#f2f7fa"/>',
           '<g font-family="Arial, sans-serif" fill="#10304b" font-size="16">',
           f'<text x="22" y="34" font-size="18" font-weight="bold">{escape(MEASURE)}</text>']
    scale = 486 / max(value for _, value in rows)
    for i, (label, value) in enumerate(rows):
        y = 60 + 41*i
        color = '#146c73' if i%2 == 0 else '#265487'
        svg += [f'<text x="22" y="{y+16}">{escape(label)}</text>',
                f'<rect x="262" y="{y}" width="{scale*value:.3f}" height="21" rx="3" fill="{color}"/>',
                f'<text x="831" y="{y+16}" text-anchor="end" font-weight="bold">{value:.2f}</text>']
    return '\n'.join(svg+['</g></svg>',''])


if __name__ == '__main__':
    require(hashlib.sha256(TABLE.read_bytes()).hexdigest() == "24c5ee54f972b4369674c97cf4237c6ba6516c4cdb28d55031ef97e7ccf1abcc", "Summary checksum mismatch")
    with TABLE.open() as f:
        rows = [(x['comparison'], float(x['value'])) for x in csv.DictReader(f)]
    require(len(dict(rows)) == len(rows) and all(math.isfinite(v) and v >= 0 for _,v in rows), 'Invalid table')
    if len(sys.argv) > 1:
        actual = extract(Path(sys.argv[1]))
        require(len(rows) == len(actual), 'Different number of rows')
        for (key, n), (name, val) in zip(rows, actual):
            require(key == name and math.isclose(n, val, abs_tol=1e-7), key)
        print('Replay agrees with the reference summary')
    (ROOT/'comparison.svg').write_text(render(rows), encoding='utf8')
