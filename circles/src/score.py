# "Circles" score. 120 BPM: one beat = 24000 samples @48k = exactly 12 frames @24fps.
# Harmony walks the diatonic circle of fifths (Am Dm G C F Bdim E) and E7 resolves into the Am of frame 0,
# so the soundtrack loops as well as the picture.
import numpy as np, sys
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR=48000; BEAT=SR//2; BAR=4*BEAT; N=16*BAR; T8=BEAT//2; T16=BEAT//4
rng=np.random.default_rng(1841)
mix={k:np.zeros((N+4*SR,2)) for k in ('low','keys','pad','perc','air','fx')}
def hz(m): return 440*2**((m-69)/12)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x,axis=0)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x,axis=0)
def put(bus,at,x,g=1.,pan=0.):
    at=int(at)
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    b=mix[bus]; e=min(len(b),at+len(x)); b[at:e]+=g*x[:e-at]
def tt(n): return np.arange(n)/SR
def fr(f): return int(f*SR/24)

# chord per bar: (bass midi, voicing)
A,D,G,C,F,B,E=(33,[57,60,64,69,72,76]),(38,[57,62,65,69,74,77]),(31,[55,59,62,67,71,74]),(36,[55,60,64,67,72,76]),(29,[53,57,60,65,69,72]),(35,[53,57,59,62,69,74]),(28,[52,56,59,62,68,71])
CH=[A,A,D,D,G,G,C,C,F,F,B,B,E,E,E,E]

def felt(m,d=1.6,v=1.):   # soft struck string: slightly inharmonic partials, hammer noise
    n=int(d*SR); t=tt(n); f=hz(m); x=np.zeros(n)
    for k in range(1,9):
        fk=f*k*np.sqrt(1+.0004*k*k)
        if fk<9000: x+=np.sin(2*np.pi*fk*t+rng.uniform(0,6))*np.exp(-t*(1.5+.9*k*(f/220)**.4))*v**(k*.35)/k**1.35
    h=lp(rng.standard_normal(n),1800)*np.exp(-t*160)*.35
    return (x+h)*np.minimum(t/.003,1)*np.minimum((d-t)/.05,1)*.3
def kick(v=1.):
    n=int(.55*SR); t=tt(n); ph=2*np.pi*np.cumsum(43+95*np.exp(-t*34))/SR
    return (np.sin(ph)*np.exp(-t*6.5)+.25*lp(rng.standard_normal(n),3500)*np.exp(-t*220))*v
def tick(f=5200,d=.03): n=int(d*4*SR); t=tt(n); return bp(rng.standard_normal(n),f*.8,f*1.25)*np.exp(-t/d*2.2)
def boom(d=4.):
    n=int(d*SR); t=tt(n); ph=2*np.pi*np.cumsum(31+38*np.exp(-t*5))/SR
    return np.tanh(1.6*np.sin(ph)*np.exp(-t*1.25))+.5*lp(rng.standard_normal(n),240)*np.exp(-t*2.4)
def bow(m,d,a=.5,r=.8,det=.004):   # string-like pad: detuned band-limited saws, stereo spread
    n=int((d+r)*SR); t=tt(n); out=np.zeros((n,2))
    for j in range(5):
        f=hz(m)*(1+det*(j-2)/2)*(1+.0016*np.sin(2*np.pi*(4.6+.3*j)*t+j)); ph=2*np.pi*np.cumsum(f)/SR; x=np.zeros(n)
        for k in range(1,14):
            if hz(m)*k<7000: x+=np.sin(k*ph+j*k)/k
        p=(j-2)/2.5; out+=np.stack([x*(1-p),x*(1+p)],1)
    env=np.minimum(t/a,1)**1.5*np.clip((d+r-t)/r,0,1)**1.5
    return out*env[:,None]*.05
def riser(d,lo=200,hi=7000):
    n=int(d*SR); x=rng.standard_normal((n,2)); o=np.zeros((n,2)); S=24; L=n//S
    for i in range(S):
        c=lo*(hi/lo)**(i/S); s=max(0,i*L-L//2); e=min(n,(i+1)*L+L//2); w=np.hanning(e-s)[:,None]; o[s:e]+=bp(x[s:e],c*.7,c*1.4,1)*w
    return o*(np.linspace(0,1,n)**2.6)[:,None]

# --- real recorded rumble: Saturn V launch, NASA (public domain) ---
try:
    sr,w=wavfile.read('vid/satv_roar.wav'); w=w.astype(float)/32768; w=w-w.mean(0); w/=np.abs(w).max()+1e-9
except Exception as e: w=None; print('no roar',e)

def arp(bar,div,oct=0,v=.6,pat=(0,2,4,1,3,5,4,2)):
    n=BAR//div; vo=CH[bar][1]
    for i in range(n):
        m=vo[pat[i%8]]+oct; ac=1. if i%(BEAT//div)==0 else .62
        put('keys',bar*BAR+i*div,felt(m,1.5,v*ac),v*ac,pan=.55*np.sin(i*2*np.pi/8))

# ACT I  (bars 0-3): one voice, heartbeat
for b in range(4):
    bass,vo=CH[b]
    put('low',b*BAR,bow(bass+12,4*.5,a=.25),.9);
    for m in vo[:3] if b<2 else vo[:4]: put('pad',b*BAR,bow(m,2.0,a=.6),.55)
    arp(b,T8,v=.62 if b<2 else .7)
    put('low',b*BAR,kick(.7)); put('low',b*BAR+T8+T16*0,kick(.38))
    put('low',b*BAR+2*BEAT,kick(.5))
    if b>=2:
        for i in range(8): put('perc',b*BAR+i*T8+T16,tick(6500),.05,pan=.5*(-1)**i)
put('low',0,boom(3.2),.55)
put('fx',4*BAR-int(1.5*SR),riser(1.5),.20)
# ACT II (bars 4-7): full motor, cut-locked ticks
for b in range(4,8):
    bass,vo=CH[b]; half=b==7
    for q in range(4):
        if half and q>=2: break
        put('low',b*BAR+q*BEAT,kick(1.));
        s=lp(np.sin(2*np.pi*hz(bass+(0 if q%2==0 else 12))*tt(BEAT//2))+.4*np.sin(4*np.pi*hz(bass)*tt(BEAT//2)),900)*np.exp(-tt(BEAT//2)*5)
        for o in (1,): put('low',b*BAR+q*BEAT+T8,s,.55)
    n16=8 if half else 16
    for i in range(n16):
        put('perc',b*BAR+i*T16,tick(7800,.02),.10 if i%4 else .05,pan=.6*np.sin(i));
    for q in (1,3):
        if half and q==3: continue
        x=bp(rng.standard_normal((int(.25*SR),2)),900,6500)*np.exp(-tt(int(.25*SR))*22)[:,None]; put('perc',b*BAR+q*BEAT,x,.34)
    if not half: arp(b,T16,oct=0,v=.62);
    else:
        for i in range(8): put('keys',b*BAR+i*T16,felt(vo[(i*2)%6]+(12 if i%2 else 0),1.4,.7),.7,pan=.5*(-1)**i)
    for m in vo[1:5]: put('pad',b*BAR,bow(m,1. if half else 2.0,a=.12,r=.25),.62)
    for i in range(4 if not half else 2): put('keys',b*BAR+i*BEAT,felt(vo[5-(i%3)]+12,2.2,.9),.42,pan=.2)
put('low',4*BAR,boom(3.),.7)
put('fx',4*BAR,(rng.standard_normal((int(1.6*SR),2))*np.exp(-tt(int(1.6*SR))*3.2)[:,None]),.045)
# inhale into silence (bar 7, beats 3-4)
z=riser(1.0,150,9000); put('fx',7*BAR+2*BEAT,z,.34)
# ACT III (bar 8): totality. Almost nothing.
put('low',8*BAR,boom(5.),1.05)
for m,g in ((77,.5),(84,.38),(89,.26)):
    n=int(3.4*SR); t=tt(n); x=np.sin(2*np.pi*hz(m)*t)*(1+.3*np.sin(2*np.pi*3.1*t))*np.minimum(t/.9,1)*np.clip((3.4-t)/1.6,0,1); put('air',8*BAR+BEAT,x,.05*g*2,pan=.4*(m%3-1))
for m in (41,53,60): put('pad',8*BAR+BEAT//2,bow(m,3.0,a=1.4,r=1.2),.45)
for i,m in enumerate((65,69,72)): put('keys',8*BAR+BEAT*(1+i),felt(m,3.,.55),.6,pan=.3*(i-1))
# ACT IV (bars 9-14): the pull-out, each bar adds a layer
for b in range(9,15):
    k=(b-9)/5; bass,vo=CH[b]
    arp(b,T8 if b<11 else T16,v=.5+.18*k)
    put('low',b*BAR,bow(bass+12,2.0,a=.2),.75+.35*k);
    for m in vo[:3+int(3*k)]: put('pad',b*BAR,bow(m,2.0,a=.35,r=.5),.45+.3*k)
    for q in range(4):
        put('low',b*BAR+q*BEAT,kick(.55+.4*k))
        if b>=11: put('perc',b*BAR+q*BEAT+T8,tick(8200,.05),.12)
    if b>=12:
        for i in range(16): put('perc',b*BAR+i*T16,tick(7800,.02),.045+.05*k,pan=.6*np.sin(i))
    if b>=13:
        for q in (1,3): put('perc',b*BAR+q*BEAT,bp(rng.standard_normal((int(.25*SR),2)),900,6500)*np.exp(-tt(int(.25*SR))*22)[:,None],.26)
put('fx',15*BAR-2*SR,riser(2.),.26)
# ACT V (bar 15): arrival; E7 hangs, resolves only when the film starts again
bass,vo=CH[15]; put('low',15*BAR,boom(2.6),.85); put('low',15*BAR,bow(bass+12,1.6,a=.1,r=.5),.8)
for m in vo: put('pad',15*BAR,bow(m,1.5,a=.15,r=.6),.6)
arp(15,T8,v=.55);
for q in (0,2): put('low',15*BAR+q*BEAT,kick(.5))
if w is not None:
    def roar(at,d,g,lpf):
        n=int(d*SR); x=lp(w[int(ROAR*SR):int(ROAR*SR)+n],lpf); t=tt(len(x)); put('fx',at,x*(np.minimum(t/.05,1)*np.exp(-t*1.6))[:,None],g)
    ROAR=0.; roar(4*BAR,2.6,.55,1400); roar(8*BAR,3.4,.5,500); roar(15*BAR,2.2,.35,900)

# reverb: exponentially decaying noise, darker with time
def ir(d,f): n=int(d*SR); t=tt(n); return lp(rng.standard_normal((n,2)),f)*np.exp(-t*6.9/d)[:,None]
def wet(x,h): return np.stack([fftconvolve(x[:,c],h[:,c])[:len(x)] for c in (0,1)],1)/np.sqrt((h**2).sum(0)).mean()
send=mix['keys']*.5+mix['pad']*.35+mix['perc']*.25+mix['air']*1.+mix['fx']*.3
rv=hp(wet(send,ir(3.2,5200)),180)
# side-chain: pads/reverb breathe with the kick
sc=np.ones(N+4*SR)
for b in range(16):
    for q in range(4):
        if (b in range(4,7)) or (b==7 and q<2) or b>=11:
            n=int(.32*SR); s=b*BAR+q*BEAT; sc[s:s+n]=np.minimum(sc[s:s+n],1-.5*np.exp(-tt(n)*9))
o=mix['low']*.85+mix['keys']*.95+(mix['pad']*.8+rv*.55)*sc[:,None]+mix['perc']+mix['air']+mix['fx']
# fold the tail back on the head -> seamless loop
o[:4*SR]+=0; tail=o[N:].copy(); o=o[:N]; o[:len(tail)]+=tail*np.linspace(1,0,len(tail))[:,None]**1.5
# true silence dip just before totality
d0,d1=fr(376),fr(384); o[d0:d1]*=np.linspace(1,0,d1-d0)[:,None]**1.2
o=hp(o,26); o=np.tanh(o*.80/np.percentile(np.abs(o),99.8))*1.0; o*=.80/np.abs(o).max()
wavfile.write('score.wav',SR,(o*32767).astype(np.int16)); print('score',o.shape[0]/SR,'s peak',np.abs(o).max())
