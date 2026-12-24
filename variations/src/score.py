"""VARIATIONS - score. One air (D A B A / F G E D, answered by A D C A / Bb G A) and what can be done with it.
A sixteenth note is 4 film frames = 8000 samples everywhere, so picture and music share one grid.
  branch  a canon: each voice sprouts from the one before          4/4
  spiral  the air falls through all twelve keys and arrives home    3/4   (then turns the other way)
  wave    one note of the air per bar, over swells                  6/8
  cell    three, four and five tiled against each other            12/8
  return  the air itself, hummed"""
import numpy as np,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000; FR=2000; T4=4*FR; N=4480*FR; TAIL=5*SR; rng=np.random.default_rng(1841)
B0,S0,W0,C0,V0,R0=320,1216,1984,2752,3424,3904
mix={k:np.zeros((N+TAIL,2)) for k in ('low','keys','pad','perc','air','fx','hum')}
hz=lambda m:440*2**((m-69)/12)
lp=lambda x,f,o=2:sosfilt(butter(o,f,'low',fs=SR,output='sos'),x,axis=0)
hp=lambda x,f,o=2:sosfilt(butter(o,f,'high',fs=SR,output='sos'),x,axis=0)
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x,axis=0)
tt=lambda n:np.arange(n)/SR
def put(bus,f,x,g=1.,pan=0.):
    a=int(round(f*FR)); b=mix[bus]
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    if a<0: x=x[-a:]; a=0
    e=min(len(b),a+len(x)); b[a:e]+=g*x[:max(e-a,0)]
_m={}
def memo(fn):
    def w(*a,**k):
        q=(fn.__name__,a,tuple(k.items()))
        if q not in _m: _m[q]=fn(*a,**k)
        return _m[q]
    return w
@memo
def felt(m,d=1.6,v=1.,br=1.):
    n=int(d*SR); t=tt(n); f=hz(m); x=np.zeros(n)
    for k in range(1,10):
        fk=f*k*np.sqrt(1+.0004*k*k)
        if fk<9500: x+=np.sin(2*np.pi*fk*t+rng.uniform(0,6))*np.exp(-t*(1.3+.9*k*(f/220)**.4))*(v*br)**(k*.35)/k**1.35
    return (x+lp(rng.standard_normal(n),1800)*np.exp(-t*160)*.35)*np.minimum(t/.003,1)*np.minimum((d-t)/.05,1)*.3
@memo
def pluck(m,d=.5,v=1.):          # short, woody: for the cells
    n=int(d*SR); t=tt(n); f=hz(m); x=sum(np.sin(2*np.pi*f*r*t)*np.exp(-t*q)*a for r,q,a in ((1,9,1.),(2.0,16,.35),(3.93,30,.28),(6.8,55,.12)) if f*r<9000); return (x+bp(rng.standard_normal(n),1500,5000)*np.exp(-t*240)*.25)*np.minimum(t/.0015,1)*np.minimum((d-t)/.03,1)*.34*v
@memo
def bow(m,d,a=.5,r=.8,det=.004,br=1.):
    n=int((d+r)*SR); t=tt(n); o=np.zeros((n,2))
    for j in range(5):
        f=hz(m)*(1+det*(j-2)/2)*(1+.0016*np.sin(2*np.pi*(4.6+.3*j)*t+j)); ph=2*np.pi*np.cumsum(f)/SR; x=sum(np.sin(k*ph+j*k)/k**(1.15/br) for k in range(1,14) if hz(m)*k<7000); p=(j-2)/2.5; o+=np.stack([x*(1-p),x*(1+p)],1)
    return o*(np.minimum(t/a,1)**1.5*np.clip((d+r-t)/r,0,1)**1.5)[:,None]*.05
def hum(notes,g=.5):             # closed-mouth voice: strong fundamental, soft nasal formants, breath, slides between notes. notes=(frame,midi,frames)
    f0=notes[0][0]; n=int((notes[-1][0]+notes[-1][2]-f0)*FR+1.4*SR); t=tt(n); m=np.full(n,float(notes[0][1])); e=np.zeros(n)
    for i,(f,p,d) in enumerate(notes):
        a=int((f-f0)*FR); s=int(.11*SR); m[a:]=p
        if i: q=notes[i-1][1]; w=np.linspace(0,1,s); m[max(a-s//2,0):max(a-s//2,0)+s]=q+(p-q)*(w*w*(3-2*w))
        l=int(d*FR+.35*SR); u=tt(l); env=np.minimum(u/.16,1)**1.3*np.clip((l/SR-u)/.42,0,1)**1.2; e[a:a+l]=np.maximum(e[a:a+l],env[:max(min(l,n-a),0)])
    e=lp(e,14); vib=.22*np.sin(2*np.pi*5.1*t+.6*np.sin(2*np.pi*.7*t))*np.clip((t%4)/1.2,.25,1); f=hz(m+vib+lp(rng.standard_normal(n),3)*3.); ph=2*np.pi*np.cumsum(f)/SR; o=np.zeros((n,2))
    for v,(dt,p) in enumerate(((0,-.0),(.0021,-.55),(-.0019,.55))):
        x=sum(np.sin(k*ph*(1+dt)+v*1.7*k)*w for k,w in ((1,1.),(2,.42),(3,.16),(4,.09),(5,.05),(6,.025))); x=x+.5*bp(x,220,420); y=x*e*(1 if v==0 else .55); o+=np.stack([y*(1-p),y*(1+p)],1)
    b=bp(rng.standard_normal((n,2)),500,2600)*(e**2)[:,None]*.035; put('hum',f0,(o*.16+b),g)
@memo
def kick(v=1.): n=int(.55*SR); t=tt(n); return (np.sin(2*np.pi*np.cumsum(43+95*np.exp(-t*34))/SR)*np.exp(-t*6.5)+.25*lp(rng.standard_normal(n),3500)*np.exp(-t*220))*v
@memo
def tick(f=5200,d=.03): n=int(d*4*SR); return bp(rng.standard_normal(n),f*.8,f*1.25)*np.exp(-tt(n)/d*2.2)
@memo
def clap(): n=int(.25*SR); return bp(rng.standard_normal((n,2)),900,6500)*np.exp(-tt(n)*22)[:,None]
def boom(d=4.): n=int(d*SR); t=tt(n); return np.tanh(1.6*np.sin(2*np.pi*np.cumsum(31+38*np.exp(-t*5))/SR)*np.exp(-t*1.25))+.5*lp(rng.standard_normal(n),240)*np.exp(-t*2.4)
def noise(d,lo,hi,peak=.5,w=2.):  # a breath / a breaking wave
    n=int(d*SR); x=rng.standard_normal((n,2)); o=np.zeros((n,2)); S=20; L=n//S
    for i in range(S):
        u=i/S; c=lo*(hi/lo)**np.sin(np.pi*min(u/peak*.5 if u<peak else .5+.5*(u-peak)/(1-peak),1)); s=max(0,i*L-L//2); e=min(n,(i+1)*L+L//2); o[s:e]+=bp(x[s:e],c*.6,c*1.6,1)*np.hanning(e-s)[:,None]
    u=np.linspace(0,1,n); env=np.where(u<peak,(u/peak)**w,((1-u)/(1-peak))**w); return o*env[:,None]
def riser(d,lo=200,hi=7000):
    n=int(d*SR); x=rng.standard_normal((n,2)); o=np.zeros((n,2)); S=24; L=n//S
    for i in range(S): c=lo*(hi/lo)**(i/S); s=max(0,i*L-L//2); e=min(n,(i+1)*L+L//2); o[s:e]+=bp(x[s:e],c*.7,c*1.4,1)*np.hanning(e-s)[:,None]
    return o*(np.linspace(0,1,n)**2.6)[:,None]
def thunder(f,g):
    put('low',f,boom(4.5),g); n=int(3.6*SR); t=tt(n); x=lp(rng.standard_normal((n,2)),420)*(np.exp(-t*1.1)*(1+.7*lp(rng.standard_normal(n),7)*14))[:,None]; put('fx',f,x,.5*g); put('fx',f,hp(rng.standard_normal((int(.5*SR),2)),1600)*np.exp(-tt(int(.5*SR))*16)[:,None],.16*g)
SEC=lambda f:f/24
A1=[62,69,71,69,65,67,64,62]; A2=[69,74,72,69,70,67,69]                                   # the air
R1=[0,24,32,48,64,88,96,112]; D1=[24,8,16,16,24,8,16,16]; R2=[0,24,32,48,64,88,96]; D2=[24,8,16,16,24,8,32]
CH4=[(0,38,[50,57,62,65]),(32,43,[50,55,59,62]),(64,34,[50,53,58,65]),(80,36,[52,55,60,64]),(96,38,[50,57,62,65]),(128,41,[53,57,60,69]),(160,45,[52,57,60,64]),(192,43,[50,55,58,62]),(224,45,[52,57,61,64])]    # four bars of 64 frames
def air(f,tr=0,ins=felt,bus='keys',g=1.,pan=0.,k=1.,part=3,d=2.2,v=.8):
    for on,M,R,D in ((part&1,A1,R1,0),(part&2,A2,R2,128*k)):
        if on:
            for m,r in zip(M,R): put(bus,f+D+r*k,ins(m+tr,d,v),g,pan)
# ================= prologue: the first strike, then the air, one breath at a time
thunder(0,.95); put('pad',8,bow(38,11.,a=2.,r=2.),.8); put('pad',30,bow(50,10.,a=3.,r=2.),.45); put('pad',96,bow(57,6.5,a=2.,r=1.6),.35)
hum([(24,62,40),(66,69,10),(78,71,24),(104,69,34),(112+8,65,24),(146,67,8),(154,64,16),(172,62,30)],.62)
for f,m in ((24,50),(78,55),(120,53),(154,52),(172,50)): put('keys',f,felt(m,3.5,.5),.5,-.2)
thunder(192,1.1); put('fx',B0-60,riser(SEC(60)),.10)
for i in range(16): put('keys',192+32+i*6 if False else 224+i*6,felt([50,57,62,65][i%4]+12*(i%8>3),1.4,.3+.02*i),.18+.022*i,.5*np.sin(i))
put('pad',192,bow(38,5.2,a=.4,r=.5),.9)
# ================= 1. branch: canon at two beats, then more voices, then half values
for c in range(4):
    f=B0+256*c; last=c==3; L=128 if last else 256
    for t,b,vo in CH4:
        if t>=L: break
        nx=[q[0] for q in CH4 if q[0]>t]+[256]; d=(nx[0]-t)/24
        put('low',f+t,bow(b+(0 if b>=38 else 12),d,a=.06,r=.25,br=.8),.62+.1*c)
        for m in vo: put('pad',f+t,bow(m,d,a=.25,r=.4),.22+.07*c)
    g=.62
    air(f,0,g=g,pan=-.15,part=1 if last else 3)
    if c>=0 and not last: air(f+32,-12 if c==0 else 7-12,g=.42,pan=.45)                      # the second voice sprouts
    if c in(1,2): air(f+16,12,g=.30,pan=-.55,d=1.4); 
    if c==2: air(f+48,19-12,g=.28,pan=.6,d=1.3); air(f+8,24,g=.15,pan=.2,d=1.)
    for i in range(L//8):                                                                    # running water
        t=i*8; vo=[q for q in CH4 if q[0]<=t][-1][2]; j=[0,2,1,3,2,3,1,2][i%8]; put('keys',f+t,felt(vo[j]+(12 if i%4==3 else 0),1.2,.45),.20+.05*c,.6*np.sin(i*.8))
        if c>=1 and not last: put('keys',f+t+4,felt(vo[(j+2)%4]+12,.9,.4),.10+.05*(c-1),-.6*np.sin(i*.8))
    for q in range(L//16):
        put('low',f+q*16,kick(.95 if q%4==0 else .55),.60+.12*min(c,2) if (q%2==0 or c>=1) and not last else .3)
        if c>=1 and not last: put('perc',f+q*16+8,tick(7600,.03),.075); 
        if c==2 and q%4==2: put('perc',f+q*16,clap(),.13)
put('fx',B0,noise(2.5,300,3000,.05,2),.14); put('fx',B0+512-32,riser(32/24),.10)
hum([(B0+768,62,24),(B0+792,69,8),(B0+800,71,16),(B0+816,69,24),(B0+844,65,16),(B0+864,64,30)],.40)
put('fx',S0-56,riser(56/24,200,5000),.15)
# ================= 2. spiral: twelve bars of 48 frames fall a fifth each and come home, then the turn is reversed
root=50; vo=[50,57,62,65]
def near(pc,ref): return min((pc%12+12*o for o in range(3,8)),key=lambda x:abs(x-ref))
def spbar(f,r,mn,i,rev=False,k=1.):
    r%=12; th=3 if mn else 4; b=near(r,40); R=near(r,57); deg=[0,7,9,7,th,2 if mn else 2]; deg=deg[::-1] if rev else deg
    put('low',f,bow(b,1.9,a=.04,r=.3,br=.85),.75*k); put('low',f,kick(.9),.62*k); 
    for q in (16,32): put('perc',f+q,tick(6800,.035),.07*k); put('keys',f+q,felt(R+th-12 if q==16 else R+7-12,1.1,.45),.26*k,-.3)
    for m in (R,R+th,R+7,R+(10 if not mn else 12)-12): put('pad',f,bow(near(m,60),2.0,a=.35,r=.45),.27*k)
    for j,d in enumerate(deg): put('keys',f+j*8,felt(near(R+d,66+3*np.sin(j)) if False else R+d+12,1.8,.72),.50*k,.6*np.sin(2*np.pi*j/6+i))
    if i>=4:
        for j in range(12): put('keys',f+j*4,felt(R+[0,th,7,12][(j if not rev else -j)%4]+12*(j%3==0)+12,.8,.35),.13*k,.8*np.sin(2*np.pi*j/12))
FI=[(2,1),(7,0),(0,0),(5,0),(10,0),(3,0),(8,0),(1,0),(6,1),(11,1),(4,1),(9,0)]              # D G C F Bb Eb Ab Db F# B E A
for i,(r,mn) in enumerate(FI): spbar(S0+48*i,r,mn,i,k=.86+.02*i)
for i,(r,mn) in enumerate([(2,1),(9,1),(4,1),(9,0)]): spbar(S0+576+48*i,r,mn,i+6,True,.98-.10*max(i-1,0))
put('low',S0,boom(3.5),.6); put('fx',S0,noise(2.,300,4000,.04,2),.12); put('low',S0+576,boom(3.),.62); put('fx',S0+576-36,riser(1.5),.16); put('fx',S0+576,noise(2.,300,4000,.04,2),.12)
for a in (96,192,288,336,432,480,528,624,672,720): put('fx',S0+a-10,noise(1.1,500,3800,.42,2.4),.105)                                      # the arms sweep in
# ================= 3. wave: one note of the air for each bar
W=[(62,38,[50,57,62,65]),(69,43,[50,55,59,65]),(71,43,[50,55,59,67]),(69,41,[53,57,60,65]),(65,34,[50,53,58,65]),(67,36,[52,55,60,67]),(64,45,[52,57,60,64]),(62,38,[50,57,62,65]),
   (69,41,[53,57,60,69]),(74,46,[53,58,62,65]),(72,45,[52,57,60,64]),(69,38,[50,57,62,65]),(70,43,[50,55,58,62]),(67,40,[52,55,58,64]),(69,45,[50,57,62,64]),(69,45,[49,57,61,64])]
for i,(m,b,vo) in enumerate(W):
    f=W0+48*i; g=.75+.02*i; put('low',f,bow(b,1.9,a=.35,r=.5,br=.8),.80*g); [put('pad',f,bow(q,1.9,a=.8,r=.8),.40*g) for q in vo]
    put('keys',f,felt(m,3.4,.85),.72*g,0); put('keys',f,felt(m+12,3.,.6),.28*g,.2); put('fx',f-22,noise(2.6,220,2400,.45,2.2),.135*g,)
    L=vo+[q+12 for q in vo]
    for j in range(12): u=np.sin(np.pi*(j+.5)/12); put('keys',f+4*j,felt(L[int(round(u*7))],1.3,.35+.3*u),(.13+.17*u)*g,-.7+1.4*j/11)       # rises and breaks
    if i>=4: put('low',f,kick(.6),.5); put('low',f+24,kick(.35),.4)
    if i>=8: put('perc',f+24,tick(6000,.05),.06); put('perc',f+40,tick(7600,.03),.04)
hum([(W0+48*i,W[i][0],44) for i in range(8,16)],.34)
# ================= 4. cell: three, four and five, tiled. 12-frame beat, three ticks to a beat
CC=[(38,[62,65,69,74]),(34,[58,62,65,70]),(41,[60,65,69,72]),(36,[60,64,67,72])]
for b in range(14):
    f=C0+48*b; bs,vo=CC[(b//2)%4] if b<11 else (45,[61,64,69,73]); lv=min(.45+.06*b,1.)
    for m in vo[:3]: put('pad',f,bow(m-12,2.,a=.2,r=.3),.17+.012*b)
    put('low',f,bow(bs,1.9,a=.02,r=.2,br=.8),.60 if b>=1 else .4)
    for q in range(4): put('low',f+12*q,kick(.8 if q%2==0 else .5),.60*lv+.12); 
    if b>=4:
        for q in (1,3): put('perc',f+12*q,clap(),.10*lv)
K=C0
for t in range(0,(562)//4):                                                                 # the tiles
    b=t//12; vo=CC[(b//2)%4][1] if b<11 else [61,64,69,73]
    if t%3==0: put('keys',K+4*t,pluck(vo[(t//3)%4],.5),.50,-.55)
    if t%4==0 and b>=1: put('keys',K+4*t,pluck(vo[(t//4+1)%4]+12,.45),.36,.55)
    if t%5==0 and b>=2: put('keys',K+4*t,pluck(vo[(t//5+2)%4]-12 if b<4 else vo[(t//5+2)%4]+7 if False else vo[(t//5+2)%4]-12,.7),.50,.1)
    if b>=5: put('perc',K+4*t,tick(8600,.014),.06 if t%3 else .03,.7*np.sin(t))
air(C0+192,12,ins=pluck,g=.40,k=.75,d=.8,v=1.); air(C0+192+48*4,12,ins=pluck,g=.42,k=.75,d=.8,v=1.,pan=.3)
rg=np.random.default_rng(4)
for a in (48,120,192,264,336,408,468,528):                                                  # cells turning
    for j in range(9): put('perc',C0+a+4*j,tick(2600+300*j,.02),.10*np.sin(np.pi*(j+1)/10),rg.uniform(-.8,.8)); 
SC=[50,52,53,55,57,59,60,62,64,65,67,69,71,72,74,76,77,81]                                   # eighteen mirrors, eighteen notes
for j,m in enumerate(SC): put('keys',C0+562+4*j,felt(m+12,2.6,.8),.30+.012*j,-.8+1.6*j/17); put('keys',C0+562+4*j,pluck(m+12,.6),.24,-.8+1.6*j/17)
for m in (57,61,64,69,73): put('pad',C0+562,bow(m,4.2,a=1.6,r=.4),.36)
put('fx',V0-48,riser(2.),.26)
# ================= 5. convergence: every variation at once
G=[(38,[62,65,69,74]),(43,[62,67,71,74]),(34,[62,65,70,74]),(36,[60,64,67,72]),(38,[62,65,69,74]),(41,[60,65,69,77]),(43,[62,67,70,74]),(45,[61,64,69,73]),(46,[62,65,70,74]),(45,[61,64,69,76])]
put('low',V0,boom(3.5),.9); put('fx',V0,noise(2.4,400,6000,.03,2),.20)
for b,(bs,vo) in enumerate(G):
    f=V0+48*b; 
    if b==9: q_=3
    for q in range(4):
        if b==9 and q==3: break
        put('low',f+12*q,kick(1.),.95); put('low',f+12*q+6,lp(np.sin(2*np.pi*hz(bs+(0 if q%2==0 else 12))*tt(SR//4))+.4*np.sin(4*np.pi*hz(bs)*tt(SR//4)),900)*np.exp(-tt(SR//4)*6),.50)
        if q%2: put('perc',f+12*q,clap(),.30)
        for s in range(4): put('perc',f+12*q+3*s,tick(8000,.02),.085 if s%2==0 else .05,.6*np.sin(q*4+s))
    d=2.0 if b<9 else 1.4
    for m in vo+[vo[0]-12]: put('pad',f,bow(m,d,a=.04,r=.15,br=1.15),.50+.02*b)
    for s in range(16 if b<9 else 11): put('keys',f+3*s,felt(vo[[0,2,1,3,2,3,1,2][s%8]]+(12 if s%4==0 else 0),1.,.7),.30,.7*np.sin(s*.8))
for c in range(5): air(V0+96*c,12,g=.52,k=.75,part=1,d=1.4,v=1.,pan=-.2) if c<4 else None; air(V0+96*c+24,0,g=.34,k=.75,part=1,d=1.4,v=1.,pan=.4) if c<4 else None
for c in (0,2): air(V0+192*(c//2),24,g=.15,k=1.5,part=1,d=2.,v=1.)
put('fx',V0+336,riser(134/24,200,7000),.17)
import film
for c in film.CV:
    a,d=c[0],c[1]; 
    if a: put('perc',V0+a,tick(3600 if d>6 else 5200,.03),.20 if d>=12 else .15)
# ================= 6. return: the air itself
put('keys',R0+24,felt(50,5.,.5),.55); put('pad',R0+20,bow(38,3.4,a=1.6,r=1.),.6)
f=R0+56
for t,b,vo in CH4:
    d=([q[0] for q in CH4 if q[0]>t]+[256])[0]-t; put('low',f+t,bow(b,d/24,a=.35,r=.5,br=.7),.50); [put('pad',f+t,bow(m,d/24,a=.5,r=.7,br=.8),.24) for m in vo[1:]]; [put('keys',f+t+2*i,felt(m,3.,.4),.24,.3*(i-1.5)) for i,m in enumerate(vo[:3])]
air(f,0,g=.52,d=3.4,v=.6,pan=-.1); hum([(f+r,m,d) for m,r,d in zip(A1,R1,D1)]+[(f+128+r,m,d) for m,r,d in zip(A2,R2,D2)],.78)
f=R0+56+256; MJ=[62,69,71,69,66,67,64,62]                                                  # the last time in major, and slower
RR=[0,32,44,64,88,112,124,148]; DD=[32,12,20,24,24,12,24,80]
for t,b,vo,d in ((0,38,[50,57,62,66],44),(44,43,[50,55,59,67],44),(88,42,[50,57,62,66],24),(112,43,[50,55,59,64],12),(124,45,[52,55,57,61],24),(148,38,[50,57,62,66],70)):
    put('low',f+t,bow(b,d/24,a=.2,r=1.6 if t==148 else .5,br=.8),.62); [put('pad',f+t,bow(m,d/24,a=.4,r=2.2 if t==148 else .6),.34) for m in vo]; [put('keys',f+t+2*i,felt(m,3.6,.5),.28,.3*(i-1.5)) for i,m in enumerate(vo)]
for m,r in zip(MJ,RR): put('keys',f+r,felt(m,4.,.7),.58); put('keys',f+r,felt(m+12,3.6,.5),.26,.2)
hum([(f+r,m,d) for m,r,d in zip(MJ,RR,DD)],.82)
for i,m in enumerate((74,78,81,86)): put('keys',f+148+16+12*i,felt(m,5.,.4),.24,-.3+.2*i)
put('low',f+148,boom(3.),.30)
# ================= room, breathing, level
def ir(d,f0): n=int(d*SR); return lp(rng.standard_normal((n,2)),f0)*np.exp(-tt(n)*6.9/d)[:,None]
wet=lambda x,h:np.stack([fftconvolve(x[:,c],h[:,c])[:len(x)] for c in (0,1)],1)/np.sqrt((h**2).sum(0)).mean()
rv=hp(wet(mix['keys']*.5+mix['pad']*.35+mix['perc']*.25+mix['fx']*.3+mix['hum']*.9,ir(3.4,5200)),180)
sc=np.ones(N+TAIL)
for f in list(range(B0+256,B0+768,16))+list(range(S0,S0+720,48))+list(range(C0+96,C0+560,12))+list(range(V0,V0+468,12)): n=int(.32*SR); s=f*FR; sc[s:s+n]=np.minimum(sc[s:s+n],1-(.5 if f>=V0 else .3)*np.exp(-tt(n)*9))
o=mix['low']*.52+mix['keys']*.95+(mix['pad']*.8+rv*.55)*sc[:,None]+mix['perc']*1.25+mix['fx']*1.15+mix['hum']
q=hp(lp(o,9000),110); KN=[(0,B0,-23.5),(B0,B0+512,-21.),(B0+512,S0-60,-20.2),(S0,S0+384,-20.8),(S0+384,W0-40,-19.8),(W0,W0+384,-21.2),(W0+384,C0-30,-20.),(C0,C0+336,-21.),(C0+336,C0+562,-19.8),(C0+562,V0,-20.),(V0,V0+336,-17.2),(V0+336,V0+470,-16.4),(R0+50,R0+312,-22.2),(R0+312,4470,-21.6)]
xs,ys=[],[]                                                                                  # chapters are levelled by measurement (110 Hz - 9 kHz)
for u,w_,t in KN: r=20*np.log10(np.sqrt((q[u*FR:w_*FR]**2).mean())+1e-9); m=min(24,(w_-u)/5); xs+=[u+m,w_-m]; ys+=[t-r]*2
o*=(10**(lp(np.interp(np.arange(N+TAIL)/FR,xs,ys),1.5,1)/20))[:,None]
a,b=(V0+470)*FR,(V0+478)*FR; o[a:b]*=np.linspace(1,.10,b-a)[:,None]; o[b:(R0+10)*FR]*=.10; e=(R0+40)*FR; o[(R0+10)*FR:e]*=np.linspace(.10,1,e-(R0+10)*FR)[:,None]
o=o[:N]; k=int(1.2*SR); o[-k:]*=np.linspace(1,0,k)[:,None]**1.2; o=hp(o,26); lo_=lp(o,150); rt=np.interp(np.arange(len(o))/FR,[R0,R0+60],[0,1])[:,None]; o=o+rt*(1.1*lo_+.9*hp(o,1800))      # warmth and air for the quiet ending
o=np.tanh(o*.78/np.percentile(np.abs(o),99.7)); o*=.80/np.abs(o).max()
import subprocess,re
wavfile.write(film.P+'build/pre.wav',SR,(o*32767).astype(np.int16)); I=float(re.findall(r'I:\s+(-[\d.]+) LUFS',subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',film.P+'build/pre.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)[-1]); o*=10**((-14-I)/20); print('was',I,'LUFS; peak now %.2f'%np.abs(o).max())
wavfile.write(film.P+'build/score.wav',SR,(o*32767).astype(np.int16))
for n,a,b in (('prologue',0,B0),('branch',B0,S0),('spiral',S0,W0),('wave',W0,C0),('cell',C0,V0),('converge',V0,R0-10),('return',R0,4480)): print(n,'%.1f dB'%(20*np.log10(np.sqrt((o[a*FR:b*FR]**2).mean())+1e-9)),end=' | ')
print({k:round(float(np.sqrt((v**2).mean())),3) for k,v in mix.items()})
