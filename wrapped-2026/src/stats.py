import json,math,collections,datetime,bisect
import geopandas as gpd
from shapely.geometry import Point
import warnings;warnings.filterwarnings('ignore')
A=json.load(open('acts.json'))
w=gpd.read_file(gpd.datasets.get_path('naturalearth_lowres'))
def country(lat,lon):
    p=Point(lon,lat)
    m=w[w.contains(p)]
    if len(m): return m.iloc[0]['name']
    d=w.distance(p); return w.loc[d.idxmin(),'name']
def hav(a,b,c,d):
    R=6371;p=math.pi/180
    x=math.sin((c-a)*p/2)**2+math.cos(a*p)*math.cos(c*p)*math.sin((d-b)*p/2)**2
    return 2*R*math.asin(math.sqrt(x))
# best efforts por distancia desde FIT (distancia acumulada de record no guardada -> uso haversine acumulada)
def best(pts,D):
    t=[p[3] for p in pts]; cum=[0]
    for i in range(1,len(pts)):
        cum.append(cum[-1]+hav(pts[i-1][0],pts[i-1][1],pts[i][0],pts[i][1])*1000)
    if cum[-1]<D: return None
    b=None;j=0
    for i in range(len(pts)):
        # buscar j mínimo tal que cum[j]-cum[i]>=D
        k=bisect.bisect_left(cum,cum[i]+D)
        if k>=len(pts): break
        # interpolar
        f=(cum[i]+D-cum[k-1])/max(cum[k]-cum[k-1],1e-9)
        tt=t[k-1]+f*(t[k]-t[k-1])-t[i]
        if b is None or tt<b[0]: b=(tt,i)
    return b
res=dict(acts=[])
for a in A:
    pts=a['pts']
    c=None
    if pts: c=country(pts[0][0],pts[0][1])
    a['country']=c
    a['d']=a['dt'][:10]
    if pts and a['type']=='Carrera':
        a['b1k']=best(pts,1000); a['b5k']=best(pts,5000); a['b10k']=best(pts,10000); a['bhm']=best(pts,21097.5)
for a in A:
    for k in ('b1k','b5k','b10k','bhm'):
        if a.get(k): a[k]=[a[k][0],a['d']]
json.dump([{k:v for k,v in a.items() if k not in('pts','hr')} for a in A],open('acts_slim.json','w'))
# simplified tracks for map (por país)
def simp(pts,n=60):
    s=max(1,len(pts)//n);return [[round(p[0],4),round(p[1],4)] for p in pts[::s]]
tracks=[{'c':a['country'],'t':a['type'],'p':simp(a['pts'])} for a in A if a['pts']]
json.dump(tracks,open('tracks.json','w'))
