if not __debug__:
    raise RuntimeError("Run without -O so data integrity checks remain active.")

from pathlib import Path
import math,json,zipfile,tempfile,re
import osmium, networkx as nx, shapefile
from shapely import Point, LineString, make_valid, union_all, prepare
from shapely.geometry import shape
from shapely import transform
from shapely.strtree import STRtree
from pyproj import Transformer,CRS
ROOT=Path('data')
with tempfile.TemporaryDirectory() as td:
 with zipfile.ZipFile(ROOT/'dlr.zip') as z:
  for n in z.namelist():
   if n.endswith(('.shp','.shx','.dbf','.prj')):
    assert '/' not in n
    z.extract(n,td)
 f=next(Path(td).glob('*.shp'))
 proj=Transformer.from_crs(CRS.from_wkt(f.with_suffix('.prj').read_text()),25832,always_xy=True)
 polys=[make_valid(transform(shape(s.__geo_interface__), proj.transform, interleaved=False)) for s in shapefile.Reader(str(f)).shapes()]
haz=union_all(polys); prepare(haz); xmin,ymin,xmax,ymax=haz.bounds
g=Transformer.from_crs(4326,25832,always_xy=True)
car={'motorway','motorway_link','trunk','trunk_link','primary','primary_link','secondary','secondary_link','tertiary','tertiary_link','unclassified','residential','living_street','service'}
places={}; hospitals={}; all_edges=[]; coords={}
def near(x,y,r=12000):return xmin-r<=x<=xmax+r and ymin-r<=y<=ymax+r
def local(n):
 return 6.5<n.lon<7.5 and 50.0<n.lat<51
def store_hospital(key,tags,xy):
 if near(*xy):hospitals[key]=(tags.get('name',''),xy)
class Source(osmium.SimpleHandler):
 def node(self,n):
  if not local(n.location): return
  t=n.tags
  if t.get('amenity')=='hospital' or t.get('healthcare')=='hospital':
   store_hospital('n'+str(n.id),t,g.transform(n.location.lon,n.location.lat))
  if t.get('place') in ('town','village') and t.get('name'):
   xy=g.transform(n.location.lon,n.location.lat)
   if near(*xy) and haz.distance(Point(xy))<=3000: places[n.id]=(t['name'],xy)
 def way(self,w):
  h=w.tags.get('highway')
  is_h=w.tags.get('amenity')=='hospital' or w.tags.get('healthcare')=='hospital'
  if not is_h and (h not in car or w.tags.get('motor_vehicle',w.tags.get('access','')) in ('no','private')):return
  ns=[(n.ref,n.lon,n.lat) for n in w.nodes if n.location.valid() and local(n.location)]
  if is_h and len(ns)>2:
   store_hospital('w'+str(w.id),w.tags,g.transform(sum(n[1] for n in ns)/len(ns),sum(n[2] for n in ns)/len(ns)))
  if h not in car or len(ns)!=len(w.nodes):return
  for a,b in zip(ns,ns[1:]):
   ia,*xa=a; ib,*xb=b
   p=g.transform(*xa);q=g.transform(*xb)
   if ia==ib or (not near(*p) and not near(*q)):continue
   d=math.dist(p,q)
   if d==0:continue
   line=LineString([p,q])
   x=haz.intersection(line).length if haz.intersects(line) else 0
   all_edges.append((ia,ib,d,x));coords[ia]=p;coords[ib]=q
s=Source();s.apply_file(str(ROOT/'ahr.pbf'),locations=True,idx='sparse_file_array')
def run(halo,limit,exclude_specialty=False):
 graph=nx.Graph(); removed=nx.Graph()
 for i,j,d,x in all_edges:
  if not (near(*coords[i],halo) and near(*coords[j],halo)):continue
  graph.add_edge(i,j,weight=d)
  removed.add_nodes_from((i,j))
  if x<limit: removed.add_edge(i,j,weight=d)
 ids=sorted(graph); points=[Point(coords[k]) for k in ids]; tree=STRtree(points)
 def snap(xy):
  point=Point(xy);ix=int(tree.nearest(point))
  return ids[ix] if point.distance(points[ix])<=500 else None
 hs={i:(name,snap(p)) for i,(name,p) in hospitals.items() if near(*p,halo)}
 hs={i:(n,j) for i,(n,j) in hs.items() if j is not None and not
     (exclude_specialty and re.search(r'Ehrenwall|Brohltal',n,re.I))}
 non_m={j for n,j in hs.values() if not re.search(r'maria.{0,3}hilf',n,re.I)}
 if not any(re.search(r'maria.{0,3}hilf',n,re.I) for n,j in hs.values()):raise ValueError(hs)
 sets=(set(j for n,j in hs.values()),non_m)
 out={}; ref={}
 for title,net,hset in [('baseline',graph,sets[0]),('hospital',graph,sets[1]),('damage',removed,sets[0]),('combined',removed,sets[1])]:
  costs=nx.multi_source_dijkstra_path_length(net,hset,weight='weight')
  r={str(i):round(costs[snap(xy)]/1000,4) for i,(name,xy) in places.items() if snap(xy) in costs}
  if not ref:ref=r
  dif=[r[i]-v for i,v in ref.items() if i in r]
  out[title]={'reached':len(dif),'disconnected':len(ref)-len(dif),'median_added_km_among_reached':None if not dif else round(__import__('statistics').median(dif),4),'max_added_km':None if not dif else round(max(dif),4),'km_by_origin':r}
 assert all(out['combined']['reached']<=out[k]['reached']<=out['baseline']['reached'] for k in ('damage','hospital'))
 return {'excludes_two_documented_specialty_sites':exclude_specialty,'halo_m':halo,'threshold_m':limit,'nodes':len(graph),'edges':graph.number_of_edges(),'removed_edges':graph.number_of_edges()-removed.number_of_edges(),'origins':{str(k):v[0] for k,v in places.items()},'candidate_hospital_features':{k:v[0] for k,v in hs.items()},'scenarios':out}
print(json.dumps({'polygons':len(polys),'affected_area_km2':haz.area/1e6,'sensitivity':[run(h,t) for h in (8000,12000) for t in (2,10)],'posthoc_roster_sensitivity':[run(h,2,True) for h in (8000,12000)]},indent=2,sort_keys=True))
