"""Base propia de percusión a 86 BPM (sintetizada, sin derechos de terceros), hecha para el reel 031. Rutas de aquella sesión: ajustarlas."""
import json, sys, numpy as np, scipy.signal as sg, wave
sys.path.insert(0,'/home/claude/lab/repo/video/audio')
from sfx import SR, db
r=np.random.default_rng(31); Q=.69746; sc=json.load(open('timeline31.json')); T=sc[-1][1]+6; N=int(T*SR); mix=np.zeros((N,2)); wet=np.zeros((N,2))
lp=lambda x,f,o=2: sg.lfilter(*sg.butter(o,f/(SR/2)),x); hp=lambda x,f: sg.lfilter(*sg.butter(2,f/(SR/2),'high'),x)
def taiko(f=62,d=1.1,br=900):
    n=int(d*SR); t=np.arange(n)/SR; fr=f*(1+.9*np.exp(-t*38)); y=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*4.6)+.45*np.sin(2*np.pi*np.cumsum(fr*1.59)/SR)*np.exp(-t*9)+.25*np.sin(2*np.pi*np.cumsum(fr*2.3)/SR)*np.exp(-t*14)
    y+=lp(r.standard_normal(n),br)*np.exp(-t*32)*1.3; y=np.tanh(y*1.9); return y/np.abs(y).max()
def aro(d=.12):
    n=int(d*SR); t=np.arange(n)/SR; y=np.sin(2*np.pi*820*t)*np.exp(-t*70)+.6*np.sin(2*np.pi*1340*t)*np.exp(-t*90)+hp(r.standard_normal(n),2500)*np.exp(-t*120)*.6; return y/np.abs(y).max()
def palma(d=.35):
    n=int(d*SR); t=np.arange(n)/SR; x=sg.lfilter(*sg.butter(2,[900/(SR/2),3800/(SR/2)],'band'),r.standard_normal(n)); e=sum(np.where(t>k,np.exp(-(t-k)*(26 if k>.02 else 140)),0) for k in(0,.011,.023)); y=x*e; return y/np.abs(y).max()
def sh(d=.06):
    n=int(d*SR); t=np.arange(n)/SR; y=hp(r.standard_normal(n),6500)*np.exp(-t*65); return y/np.abs(y).max()
def put(x,at,g,pan=.5,rv=.25):
    i=int(at*SR); j=min(N,i+len(x)); 
    if i>=N: return
    s=np.stack([x*np.cos(pan*np.pi/2),x*np.sin(pan*np.pi/2)],1)[:j-i]*1.41*db(g); mix[i:j]+=s; wet[i:j]+=s*rv
G=[taiko(56,1.3,700) for _ in range(3)]; M=[taiko(98,.7,1500) for _ in range(3)]; A=[taiko(150,.45,2400) for _ in range(3)]
fin=[s[1] for s in sc if s[0]=='logo'][0]; n16=int(round(fin/(Q/4)))
sec=[(s[0],s[1],s[1]+s[2]) for s in sc]
def nivel(t):
    for k,(a,b,c) in enumerate(sec):
        if b-.01<=t<c-.01: return {0:1 if t<4*Q-.01 else 2,1:1.5,2:2,3:2,4:1.5,5:2.5,6:3,7:1,8:3}.get(k,0)
    return 0
h=lambda: r.normal(0,.0035)
for i in range(n16):
    t=i*Q/4; L=nivel(t); p=i%16; bar=i//16; v=r.uniform(-1.2,.6)
    if p in(0,6,8) or (p==14 and bar%2): put(G[r.integers(3)],max(0,t+h()),-3+v-(0 if p==0 else 2.5),.5,.22)
    if L>=1.5 and p in(4,12): put(palma(),max(0,t+h()),-11+v,.5,.45)
    if L>=2 and p in(3,7,10,11,15): put(M[r.integers(3)],max(0,t+h()),-10+v-(3 if p in(7,15) else 0),.32,.3)
    if L>=2.5 and p in(2,5,9,13,14): put(A[r.integers(3)],max(0,t+h()),-13+v,.68,.3)
    if L>=1.5 and p%2==0: put(sh(),t,-23+v+(3 if p%4==0 else 0),.6,.1)
    if L>=3 and p%2: put(sh(),t,-27+v,.4,.1)
    if L>=2 and p in(6,): put(aro(),t,-17,.25,.4)
# redobles hacia cada cambio de sección
for k,(a,b,c) in enumerate(sec[1:],1):
    if a in('blockr','outro','logo') or k==1:
        for j in range(8): put(A[j%3],b-Q+j*Q/8,-19+j*1.3,.35+.04*j,.3)
# bordón grave en re con quinta y armónicos que respiran por compás
t=np.arange(N)/SR; env=np.interp(t,[0,.8,fin-.2,fin,fin+.01,T],[0,1,1,1,0,0])
seq=[36.71,36.71,43.65,32.70]; f=np.array([seq[int(x/(4*Q))%4] for x in t[::480]]).repeat(480)[:N]; f=np.pad(f,(0,N-len(f)),'edge'); f=sg.filtfilt(*sg.butter(1,12/(SR/2)),f)
ph=2*np.pi*np.cumsum(f)/SR; saw=lambda m,d: sg.sawtooth(ph*m*d)
def dron(d): 
    x=saw(2,d)+.6*saw(3,1/d)+.45*saw(4,d*d); lo=lp(x,260,2); hi=lp(x,900,2); w=.5+.5*np.sin(2*np.pi*t/(8*Q)-1.2); return lo*(1-.5*w)+hi*.35*w
dr=np.stack([dron(1.003),dron(.997)],1); side=1-.55*np.exp(-((t%(2*Q))/.16))
sub=np.sin(ph*1)*.5+np.sin(ph*2)*.5
mix+=(dr/np.abs(dr).max()*db(-13)+sub[:,None]*db(-14))*(env*side)[:,None]
L=int(1.6*SR); tl=np.arange(L)/SR
for c in range(2):
    ir=lp(r.standard_normal(L)*np.exp(-tl*4.2),4200); ir/=np.sqrt((ir**2).sum()); mix[:,c]+=sg.fftconvolve(wet[:,c],ir)[:N]*.8
mix=np.tanh(mix/np.percentile(np.abs(mix),99.7)*.9); mix/=np.abs(mix).max()
with wave.open('base31.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*.95*32767).astype('<i2').tobytes())
