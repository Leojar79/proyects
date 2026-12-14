import json,base64
t=open('template.html').read()
d=json.load(open('data.json'));d.pop('tracks');d['polys']=d['polys']
au={n:base64.b64encode(open(f'music/{n}.mp3','rb').read()).decode() for n in ['intro','horas','km','paises','desnivel','corazon','records','ficha','final']}
t=t.replace('__DATA__',json.dumps(d,separators=(',',':'))).replace('__AUDIO__',json.dumps(au))
import os;os.makedirs('/home/user/proyects/wrapped-2026',exist_ok=True)
open('/home/user/proyects/wrapped-2026/index.html','w').write(t);print(len(t)/1e6,'MB')
