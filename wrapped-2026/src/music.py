import numpy as np, subprocess, wave
SR=32000
rng=np.random.default_rng(7)
def midi(n): return 440*2**((n-69)/12)
def env(n,a,r,sr=SR):
    e=np.ones(n);ia=int(a*sr);ir=int(r*sr)
    if ia>0:e[:ia]=np.linspace(0,1,ia)
    if ir>0:e[-ir:]*=np.linspace(1,0,ir)
    return e
def tone(f,dur,kind='saw',a=.01,r=.1):
    n=int(dur*SR);t=np.arange(n)/SR
    if kind=='saw': x=sum(((f*k*t)%1*2-1)/k for k in (1,))*1.0+0.5*(((f*1.005*t)%1)*2-1)
    elif kind=='sine': x=np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)
    elif kind=='tri': x=2*np.abs(2*((f*t)%1)-1)-1
    elif kind=='pluck': x=(np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t)+.25*np.sin(6*np.pi*f*t))*np.exp(-t*6)
    return x*env(n,a,r)
def lp(x,c):  # one-pole lowpass
    y=np.zeros_like(x);a=c;p=0
    for i in range(len(x)):
        p+=a*(x[i]-p);y[i]=p
    return y
def kick(): 
    t=np.arange(int(.25*SR))/SR;f=120*np.exp(-t*25)+45
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*12)
def hat(): 
    n=int(.05*SR);return rng.standard_normal(n)*np.exp(-np.arange(n)/SR*90)*.25
def snare():
    n=int(.18*SR);t=np.arange(n)/SR;return (rng.standard_normal(n)*.5+np.sin(2*np.pi*190*t)*.4)*np.exp(-t*22)
def place(buf,x,pos):
    pos=int(pos*SR);m=min(len(x),len(buf)-pos)
    if m>0: buf[pos:pos+m]+=x[:m]
MIN=[0,2,3,5,7,8,10];MAJ=[0,2,4,5,7,9,11];DOR=[0,2,3,5,7,9,10]
def deg(root,scale,d):
    o,i=divmod(d,7);return root+scale[i]+12*o
# name,bpm,root,scale,progression(degrees),drums,arp style,lead
T=[('intro',100,57,MIN,[0,5,3,4],'soft','pluck'),
   ('horas',108,55,DOR,[0,3,0,4],'pulse','pluck'),
   ('km',124,57,MIN,[0,5,2,6],'four','saw'),
   ('paises',96,52,DOR,[0,6,3,4],'soft','pluck'),
   ('desnivel',116,50,MIN,[0,2,5,4],'build','saw'),
   ('corazon',84,57,MAJ,[0,4,5,3],'heart','sine'),
   ('records',128,55,MIN,[0,5,6,4],'four','saw'),
   ('ficha',112,60,MAJ,[0,4,5,3],'pulse','pluck'),
   ('final',92,57,MIN,[0,5,3,4],'soft','sine')]
def gen(name,bpm,root,sc,prog,drum,lead):
    beat=60/bpm;bars=8;L=bars*4*beat;tail=2.0
    buf=np.zeros(int((L+tail)*SR))
    for b in range(bars):
        d=prog[b%4];t0=b*4*beat
        tri=[deg(root,sc,d+k) for k in (0,2,4)]
        for n in tri:  # pad
            place(buf,tone(midi(n),4*beat+.4,'tri',a=.3,r=.6)*.12,t0)
        bn=deg(root-24,sc,d)
        for q in range(8):
            if drum in('four','build','pulse') or q%2==0:
                place(buf,tone(midi(bn),beat*.5,'sine',a=.005,r=.1)*.32,t0+q*beat/2)
        arp=[tri[0],tri[1],tri[2],tri[1]+12,tri[2],tri[1],tri[0]+12,tri[1]]
        for q in range(8 if drum!='heart' else 4):
            step=beat/2 if drum!='heart' else beat
            n=arp[q]+12
            place(buf,tone(midi(n),step*1.6,lead if lead!='saw' else 'pluck',a=.004,r=.08)*.2,t0+q*step)
        for q in range(4):
            tt=t0+q*beat
            if drum in('four','build'):
                place(buf,kick()*.9,tt)
                place(buf,hat(),tt+beat/2)
                if q%2==1:place(buf,snare()*.5,tt)
                if drum=='build':
                    for h in range(2):place(buf,hat(),tt+beat/4+h*beat/2)
            elif drum=='pulse':
                if q%2==0:place(buf,kick()*.7,tt)
                place(buf,hat(),tt+beat/2)
                if q==3: place(buf,snare()*.35,tt)
            elif drum=='heart':
                if q%2==0:place(buf,kick()*.6,tt);place(buf,kick()*.35,tt+beat*.28)
            elif drum=='soft':
                if q==0:place(buf,kick()*.5,tt)
                place(buf,hat()*.6,tt+beat/2)
    # fold tail para loop sin cortes
    x=buf[:int(L*SR)].copy();tl=buf[int(L*SR):]
    x[:len(tl)]+=tl
    x=lp(x,.45) if drum!='four' else x
    x-=x.mean();x/=np.abs(x).max()*1.15
    return x
for name,*p in T:
    x=gen(name,*p)
    wv=(x*32767).astype(np.int16)
    with wave.open(f'music/{name}.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(wv.tobytes())
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'music/{name}.wav','-b:a','80k','-ar','32000',f'music/{name}.mp3'])
    print(name,len(x)/SR)
