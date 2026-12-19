from pathlib import Path
from urllib.request import urlopen, Request
from concurrent.futures import ThreadPoolExecutor
import hashlib
P=Path("data"); P.mkdir(exist_ok=True)
url="https://download.geofabrik.de/europe/germany/rheinland-pfalz/rheinland-pfalz-210101.osm.pbf"
size=177434211; step=8<<20; etag='"a936e63-5b7e10de21c00"'
def part(i):
 j=min(i+step,size)-1
 for n in range(3):
  try:
   with urlopen(Request(url,headers={"Range":f"bytes={i}-{j}","If-Range":etag}),timeout=90) as f:
    if f.headers.get('Content-Range')!=f'bytes {i}-{j}/{size}' or f.headers.get('ETag')!=etag: raise ValueError(dict(f.headers))
    b=f.read()
    if len(b)!=j-i+1: raise IOError('short range')
    return b
  except Exception:
   if n==2: raise
with ThreadPoolExecutor(8) as e, (P/'ahr.pbf.tmp').open('wb') as out:
 for b in e.map(part,range(0,size,step)): out.write(b)
(P/'ahr.pbf.tmp').replace(P/'ahr.pbf')
with urlopen("https://activations.zki.dlr.de/images/products/ACT152/P28/Floods_damage_Manually_detected_16-07-2021.zip",timeout=90) as f:
 (P/'dlr.zip').write_bytes(f.read())
for name in ('ahr.pbf','dlr.zip'):
 with (P/name).open('rb') as f: print(name, hashlib.file_digest(f,'sha256').hexdigest())
