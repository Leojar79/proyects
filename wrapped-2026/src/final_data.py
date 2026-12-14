import json,math,datetime,collections
import geopandas as gpd
import warnings;warnings.filterwarnings('ignore')
A=json.load(open('acts_slim.json'));T=json.load(open('tracks.json'))
raw=json.load(open('acts.json'))
def hav(a,b,c,d):
    p=math.pi/180;x=math.sin((c-a)*p/2)**2+math.cos(a*p)*math.cos(c*p)*math.sin((d-b)*p/2)**2;return 2*6371*math.asin(math.sqrt(x))
alt=[(p[2],a['dt'][:10]) for a in raw for p in a['pts'] if p[2] is not None]
hi=max(alt);lo=min(alt)
runs=[a for a in A if a['type']=='Carrera'];rides=[a for a in A if a['type']=='Bicicleta']
D={}
D['n']=len(A);D['hours_moving']=sum(a['moving'] for a in A)/3600;D['hours_elapsed']=sum(a['elapsed'] for a in A)/3600
for k,L in(('run',runs),('bike',rides)):
    D[k]=dict(n=len(L),km=sum(a['dist'] for a in L)/1000,h=sum(a['moving'] for a in L)/3600,elev=sum(a['elev'] for a in L),cal=sum(a['cal'] for a in L))
D['km']=D['run']['km']+D['bike']['km'];D['elev']=sum(a['elev'] for a in A);D['cal']=sum(a['cal'] for a in A)
D['bike_ind']=sum(1 for a in rides if a['dist']==0)
L=max(runs,key=lambda a:a['dist']);D['longest_run']=dict(km=L['dist']/1000,d=L['d'],h=L['moving'],country=L['country'])
L=max(rides,key=lambda a:a['dist']);D['longest_ride']=dict(km=L['dist']/1000,d=L['d'],h=L['moving'])
L=max(rides,key=lambda a:a['vmax']);D['top_speed']=dict(kmh=L['vmax']*3.6,d=L['d'])
L=max(A,key=lambda a:a['elev']);D['top_climb']=dict(m=L['elev'],d=L['d'],type=L['type'],km=L['dist']/1000)
for k in('b1k','b5k','b10k','bhm'):
    b=min((a[k] for a in A if a.get(k)),key=lambda x:x[0]);D[k]=dict(s=b[0],d=b[1])
m=collections.Counter(a['d'][:7] for a in A);D['months']=[m.get(f'2026-{i:02d}',0) for i in range(1,13)]
mk=collections.defaultdict(float)
for a in A: mk[a['d'][:7]]+=a['dist']/1000
D['month_km']=[round(mk.get(f'2026-{i:02d}',0),1) for i in range(1,13)]
D['alt_hi']=dict(m=hi[0],d=hi[1]);D['alt_lo']=dict(m=lo[0],d=lo[1])
wd=collections.Counter(datetime.date.fromisoformat(a['d']).weekday() for a in A);D['weekdays']=[wd.get(i,0) for i in range(7)]
days=sorted(set(a['d'] for a in A));
best=cur=1;
for i in range(1,len(days)):
    if (datetime.date.fromisoformat(days[i])-datetime.date.fromisoformat(days[i-1])).days==1:cur+=1;best=max(best,cur)
    else:cur=1
D['streak']=best;D['active_days']=len(days)
D['countries']=dict(collections.Counter(a['country'] for a in A if a['country']))
D['nogps']=sum(1 for a in A if not a['country'])
D['cmp']=dict(
 cali_bogota=hav(3.4516,-76.5320,4.7110,-74.0721),
 cali_cartagena=hav(3.4516,-76.5320,10.3910,-75.4794),
 cali_cdmx=hav(3.4516,-76.5320,19.4326,-99.1332),
 cali_ciudadmexico_to_cali=0)
w=gpd.read_file(gpd.datasets.get_path('naturalearth_lowres'))
sel=w[w.name.isin(['Colombia','Mexico','Venezuela','Ecuador','Peru','Brazil','Panama','Guatemala','Belize','Honduras','Nicaragua','Costa Rica','United States of America','El Salvador','Cuba'])]
sel=sel.copy();sel['geometry']=sel.geometry.simplify(.15)
polys={}
for _,r in sel.iterrows():
    g=r.geometry;gs=list(g.geoms) if g.geom_type=='MultiPolygon' else [g]
    polys[r['name']]=[[[round(x,2),round(y,2)] for x,y in p.exterior.coords] for p in gs if p.area>.3]
D['polys']=polys;D['tracks']=T
json.dump(D,open('data.json','w'))
print({k:v for k,v in D.items() if k not in('polys','tracks')})
print(len(json.dumps(D))/1024,'KB')
