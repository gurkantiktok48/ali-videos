import numpy as np, soundfile as sf, sys
sr=44100; L=float(sys.argv[2]); bpm=112; spb=60/bpm; n=int(L*sr); a=np.zeros(n); rng=np.random.default_rng(7)
def add(t,x,g):
    s=int(t*sr); e=min(n,s+len(x))
    if s<n: a[s:e]+=x[:e-s]*g
tt=np.arange(int(.35*sr))/sr
kick=np.sin(2*np.pi*(45+90*np.exp(-tt*28))*tt)*np.exp(-tt*9)
sn=rng.standard_normal(int(.18*sr))*np.exp(-np.arange(int(.18*sr))/sr*28)
hh=np.diff(rng.standard_normal(int(.04*sr)+1))*np.exp(-np.arange(int(.04*sr))/sr*120)
bassn=[43.65,43.65,38.9,49.0]
chords=[(261.6,329.6,392),(261.6,329.6,392),(233.1,293.7,349.2),(196,246.9,293.7)]
t=0; bar=0
while t<L:
    for b in range(4):
        tb=t+b*spb
        if b in (0,2): add(tb,kick,.9)
        if b==2: add(tb+spb*.75,kick,.5)
        if b in (1,3): add(tb,sn,.35)
        for k in range(2): add(tb+k*spb/2,hh,.12 if k else .18)
    f=bassn[bar%4]; m=int(4*spb*sr); x=np.arange(m)/sr
    add(t,np.sin(2*np.pi*f*x)*np.minimum(1,x*20)*np.exp(-x*.4),.35)
    for fr in chords[bar%4]: add(t,np.sin(2*np.pi*fr*x)*np.exp(-x*.9)*.5+np.sin(2*np.pi*fr*2*x)*np.exp(-x*2)*.15,.10)
    t+=4*spb; bar+=1
a=a/np.max(np.abs(a))*.7
fade=int(2*sr); a[-fade:]*=np.linspace(1,0,fade); a[:int(.3*sr)]*=np.linspace(0,1,int(.3*sr))
sf.write(sys.argv[1],a.astype(np.float32),sr)
