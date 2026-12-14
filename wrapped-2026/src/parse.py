import csv,re,gzip,json,sys,io,datetime
import fitdecode
base='/tmp/claude-0/s/635705567392/scratchpad/strava/'
r=list(csv.reader(open(base+'activities.csv',encoding='utf-8')))
rows=[x for x in r[1:] if re.search(r'\b2026\b',x[1])]
MES={'ene':1,'feb':2,'mar':3,'abr':4,'may':5,'jun':6,'jul':7,'ago':8,'sept':9,'sep':9,'oct':10,'nov':11,'dic':12}
out=[]
for x in rows:
    d,m,y,t=re.match(r'(\d+) (\w+) (\d{4}), (.+)',x[1]).groups()
    dt=datetime.datetime.strptime(f'{y}-{MES[m]:02d}-{int(d):02d} {t}','%Y-%m-%d %H:%M:%S')
    a=dict(id=x[0],dt=dt.isoformat(),name=x[2],type=x[3],elapsed=float(x[15]),moving=float(x[16]),dist=float(x[17]),vmax=float(x[18] or 0),
      elev=float(x[20] or 0),elevneg=float(x[21] or 0),cal=float(x[34] or 0),file=x[12],hrmax_csv=x[30],hravg_csv=x[31])
    fp=base+x[12]
    pts=[];hr=[]
    try:
        raw=gzip.open(fp).read() if fp.endswith('.gz') else open(fp,'rb').read()
        with fitdecode.FitReader(io.BytesIO(raw)) as f:
            for fr in f:
                if fr.frame_type==fitdecode.FIT_FRAME_DATA and fr.name=='record':
                    g=lambda n: fr.get_value(n) if fr.has_field(n) else None
                    lat,lon=g('position_lat'),g('position_long')
                    ts=g('timestamp')
                    if lat is not None and lon is not None:
                        pts.append((lat*180/2**31,lon*180/2**31,g('altitude') if g('altitude') is not None else g('enhanced_altitude'),ts.timestamp() if ts else None))
                    h=g('heart_rate')
                    if h: hr.append((ts.timestamp() if ts else None,h))
    except Exception as e:
        a['err']=str(e)
    a['pts']=pts;a['hr']=hr
    out.append(a)
json.dump(out,open('acts.json','w'))
print(len(out),sum(1 for a in out if a['pts']),sum(1 for a in out if a['hr']),[a['err'] for a in out if 'err' in a][:3])
