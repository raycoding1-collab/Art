"""VARIATIONS - timeline. 24 fps, 4480 frames. One pulse runs through the whole film: a sixteenth note is always 4 frames."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import lib
B0,S0,W0,C0,V0,R0,END=320,1216,1984,2752,3424,3904,4480
# =============================================================== 1. BRANCH: one line through nine photographs
_st=json.load(open(P+'build/strip.json')); _pt=[a for a in np.load(P+'build/strip.npz').values()]; STM={n:np.array(m) for n,m,_ in _st['M']}
PT=np.concatenate(_pt); _o=np.maximum.accumulate(PT[:,1]+np.arange(len(PT))*1e-4); _g=np.arange(0,PT[:,1].max()+1600,8.)
from scipy.ndimage import gaussian_filter1d as gf
XC=gf(np.interp(_g,_o,PT[:,0]),330/8,mode='nearest')
JY=[0]+[j[1] for j in _st['J']]            # joins
_cy=[float((STM['tendril']@[.835*3400,.283*5100,1])[1]),float((STM['tendril']@[.835*3400,.283*5100,1])[0])]
def _key(f,ks): return float(np.interp(f,[k[0] for k in ks],[k[1] for k in ks]))
_F=np.arange(150,S0+40)
_z=gf(np.array([_key(f,[(0,1),(430,1),(560,.86),(640,.70),(700,.74),(760,.98),(900,1.02),(960,.92),(1040,1.0),(1090,1.28),(1150,1.55),(1216,2.5),(1260,3.2)]) for f in _F]),11)      # camera height
_v=np.array([_key(f,[(0,0),(196,0),(300,.62),(400,1),(560,1.10),(690,1.05),(980,1.12),(1060,1.0),(1130,.72),(1206,.02),(1216,0)]) for f in _F])*(1+.30*np.exp(-((_F-B0)%64)/9.)*(_F>=B0)*(_F<1130)); _v=_v/_z
_Y0=1290.; _y=np.concatenate([[0],np.cumsum(_v)[:-1]]); _y=_Y0+_y/_y[-1]*(_cy[0]-_Y0)
_r=np.array([-139.3*ease((f-1010)/185.) for f in _F])
_vl=np.load(P+'build/valid.npy'); _x=np.interp(_y,_g,XC)
for _i in range(len(_F)):                # stay inside the photographs
    _h=560/_z[_i]; _a=slice(int(max(_y[_i]-930/_z[_i],0)/8),int((_y[_i]+1040/_z[_i])/8)); _l,_q=_vl[_a,0].max()+_h,_vl[_a,1].min()-_h; _x[_i]=np.clip(_x[_i],_l,_q) if _l<=_q else (_l+_q)/2
_x=gf(_x,13,mode='nearest')
def cam1(f): i=f-_F[0]; z,y,r,x=(float(np.interp(i,np.arange(len(_F)),a)) for a in (_z,_y,_r,_x)); w=ease((f-1090)/100.); x=x*(1-w)+_cy[1]*w; return mat(x,y,z,np.deg2rad(r))
_strip=None
def strip():
    global _strip
    if _strip is None: _strip=cv2.imread(P+'build/strip.png'); 
    return _strip
def beam(f,M,sp=2.3):
    """the current: a soft light running down the real trunk once every beat"""
    A=np.zeros((H//2,W//2),np.float32); q=(M[:,:2]@PT.T).T+M[:,2]; z=np.hypot(M[0,0],M[1,0]); i0=np.abs(q-[CX,-120]).sum(1).argmin() if f<1000 else 0
    y=PT[:,1]; yc=float(np.interp(f-_F[0],np.arange(len(_F)),_y)); hit=False
    for b in range(-1,5):
        k=(f-B0)%64+64*b; s=yc-1500/z+k*30/z*1.0; j=np.searchsorted(_o,s); a=max(j-46,0)
        if j<3 or j>=len(q) or not(-200<q[j,1]<H+300): continue
        p=(q[a:j]/2*8).astype(np.int32); n=len(p); hit=True
        for t in range(0,n-1,2): cv2.line(A,tuple(map(int,p[t])),tuple(map(int,p[min(t+2,n-1)])),float((t/n)**2),max(1,int(3*z)),cv2.LINE_AA,3)
    if not hit: return None
    A=cv2.GaussianBlur(A,(0,0),3)*1.1+cv2.GaussianBlur(A,(0,0),13)*1.5; return cv2.resize(A,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
def branch(f):
    M=cam1(f); M2=cam1(f+.5); z=np.hypot(M[0,0],M[1,0]); i=int(np.clip(f-_F[0],0,len(_F)-1))
    if _y[i]>_pt[-1][0,1]+1250:                                                   # close-up: straight from the photograph
        T=STM['tendril']; ap=lambda C: np.hstack([C[:,:2]@T[:,:2],(C[:,:2]@T[:,2]+C[:,2])[:,None]]); o=pic('tendril',ap(M),ap(M2),60.)
    else:
        c=np.array([[0,0],[W,0],[0,H],[W,H]],float); q=(np.linalg.inv(M[:,:2])@(c-M[:,2]).T).T; d=np.abs((M2[:,:2]@q.T).T+M2[:,2]-c).max(); k=int(min(max(np.ceil(d/3.5),1),7)); fl=cv2.INTER_LINEAR if z<=1 else cv2.INTER_CUBIC; S=strip()
        a,b=int(max(q[:,1].min()-40,0)),int(min(q[:,1].max()+40,S.shape[0])); S=S[a:b]; o=0
        for t in (np.arange(k)+.5)/k-.5: T=M+(M2-M)*t; T=T.copy(); T[:,2]+=T[:,1]*a; o=o+cv2.warpAffine(S,T,(W,H),flags=fl).astype(np.float32)
        o=o/(255*k)
    if f>=B0-64 and f<1110:
        b=beam(f,M)
        if b is not None: o=o*(1+1.0*b)+b*np.float32([.72,.88,1.])*.42*(1-smooth(1060,1110,f))
    return o*VG
def prologue(f):
    """two strikes. The first fades to a dim afterglow under the words, the second starts the journey"""
    def strike(k): return 0. if k<0 else min((k+1)/3,1)*(.20+.88*np.exp(-k/7.)+.32*np.exp(-((k-9)/3.)**2))
    L=strike(f) if f<192 else max(strike(f-192),ease((f-200)/70.)*.98); L*=1-.30*ease((f-60)/110.) if f<192 else 1
    if 20<f<192: L+=sum(.17*(1-np.exp(-(f-a+1)/1.5))*np.exp(-(f-a)/15.) for a in (24,78,120,154,172) if f>=a)      # distant sheet lightning, one for each chord
    q=0. if f<=130 else 1. if f>=190 else ease((f-130)/60.); o=(branch(f)*q if q>0 else 0)+(pic('bolt_purple',_pm(f),None,40.)*VG*(1-q) if q<1 else 0)
    k=f if f<192 else f-192; r=yy-(CY-980)-2150*min((k+1)/4.,1); return o*L*(1-smooth(-260,60,r))[...,None]*(1-(1-np.float32([1.05,.74,.92]))*(1-min(L,1)))
def _pm(f): M=cam1(150); T=STM['bolt_purple']; C=M; return np.hstack([C[:,:2]@T[:,:2],(C[:,:2]@T[:,2]+C[:,2])[:,None]])
# =============================================================== 2. SPIRAL: arms laid over arms; the camera falls along them
ARM=json.load(open(P+'build/arms.json')); from spiral import SP
SEG=[(0,'storm42',1.40,2.05),(96,'gal18',.86,1.40),(192,'twin',1.02,1.55),(288,'m51red',.80,.95),(336,'m51core',.95,1.42),(432,'xtal_spiral',2.25,2.85),(480,'hur1',.77,1.0),(528,'gal22',.95,1.45),
     (576,'gal1',.98,1.40),(624,'typh43',1.0,1.35),(672,'gal108',1.95,2.55),(720,'karman',2.1,1.05)]
R0P=400.; FLIP=576
def spz(i,k):
    a,n,s0,s1=SEG[i]; b=SEG[i+1][0] if i+1<len(SEG) else 768; t=(k-a)/(b-a); return s0*(s1/s0)**t*(1+.05*np.exp(-max(k-a,0)/4.))
def spm(i,k):
    n=SEG[i][1]; m,p,ph=ARM[n][:3]; x,y=SP[n][:2]; h,w=img(n)[0].shape[:2]; s=spz(i,k); r=(p*np.log(R0P/s)+ph)/m+spt(k); return mat(x*w,y*h,s,r)
def spt(k): d=(k if k<FLIP else 2*FLIP-k); return np.deg2rad(.30*d+20)
def arms_mask(i,k,T):
    n=SEG[i][1]; m,p,_=ARM[n][:3]; a=SEG[i][0]; q=(k-a+1)/T
    if q>=1: return None
    u=np.cos(m*(TH-spt(k))+p*(LR-np.log(R0P)))+.55*(1-smooth(0,900,RHO))-.30; c=1.35-2.95*ease(q); return smooth(c-.16,c+.16,u)[...,None]
def spiral(k):
    i=max(j for j,s in enumerate(SEG) if s[0]<=k); n=SEG[i][1]
    if n=='karman': return street(k)
    o=pic(n,spm(i,k),spm(i,k+.5)); T=20 if k<430 else 14
    if i==0:
        if k<22: q=(k+1)/22.; m=arms_mask(0,k,22); o=o*m+branch(S0+k-1 if k else S0-1)*(1-m) if m is not None else o
        return o*VG
    if SEG[i][0]==FLIP:                       # the other hand: the turn passes through the bright centre
        k0=k-FLIP
        if k0<12: r=1500*ease((k0+1)/12.)**1.3; m=(1-smooth(r-160,r+40,RHO))[...,None]; o=o*m+pic(SEG[i-1][1],spm(i-1,k),spm(i-1,k+.5))*(1-m)
        return o*VG
    m=arms_mask(i,k,T)
    if m is not None: o=o*m+pic(SEG[i-1][1],spm(i-1,k),spm(i-1,k+.5))*(1-m)
    return o*VG
def ksm(k):                                   # one vortex; pulling back shows a whole street of them, a wave made of spirals
    t=ease((k-720)/120.); s=np.exp(np.log(3.0)*(1-t)+np.log(.90)*t); w,h=3467,3400; ax=.176+(.235-.176)*t; ay=.575+(.52-.575)*t; return mat(ax*w,ay*h,s,np.deg2rad(-20*(1-t)),CX,CY)
def street(k):
    o=pic('karman',ksm(k),ksm(k+.5),90.); a=k-720
    if a<16: r=1400*ease((a+1)/16.); m=(1-smooth(r-200,r+30,RHO))[...,None]; j=len(SEG)-2; o=o*m+pic(SEG[j][1],spm(j,k),spm(j,k+.5))*(1-m)
    return o*VG
# =============================================================== 3. WAVE: every crest rides on the same crest
WAV=json.load(open(P+'build/wave.json'))
#      start name  anchor(x,y)  wavelength on screen, half turn
WS=[(0,'karman',None,0,0),(48,'namib',(.42,.70),160,0),(144,'duck',(.46,.60),150,0),(240,'mdune15',(.30,.30),80,0),(336,'ring_g',(.47,.52),80,0),(408,'bahama',(.50,.50),320,0),(480,'icefeather',(.24,.70),160,0),(552,'lee54',(.60,.52),330,0),(624,'shock_o',(.50,.45),232,0),(696,'closedcell',(.50,.50),137,.5)]
CP=160/48.                                    # one crest per bar
def wang(k): return 90+8*np.sin(2*np.pi*(k-144-48)/384.)
def wfit(i):
    """nudge the anchor until the screen stays inside the photograph for the whole shot"""
    a,n,an,lam,hf=WS[i]; w,h=WAV[n]['wh']; b=WS[i+1][0]+30 if i+1<len(WS) else 830; C=np.array([[-130,-60],[W+130,-60],[-130,H+60],[W+130,H+60]],float); best=None; Ms=[]
    for k in np.linspace(a,b,7): ax,ay,s,r,e,q,_=wgeo(i,k); Ms.append((np.linalg.inv(mat(0,0,s,r,0,0)[:,:2]),C-[CX+e[0]*q,CY+e[1]*q],s))
    D=[(I@c.T).T for I,c,_ in Ms]; lo=np.min([d.min(0) for d in D],0); hi=np.max([d.max(0) for d in D],0); o=[]
    for v,L,l,u in ((an[0]*w,w,lo[0],hi[0]),(an[1]*h,h,lo[1],hi[1])): o.append((np.clip(v,-l,L-u) if -l<=L-u else (L-l-u)/2)/L)
    WS[i]=(a,n,(float(o[0]),float(o[1])),lam,hf)
def wgeo(i,k):
    a,n,an,lam,hf=WS[i]; w=WAV[n]; W0_,H0_=w['wh']; ax,ay=an[0]*W0_,an[1]*H0_; s=lam/w['lam']; A=wang(k); b=WS[i+1][0] if i+1<len(WS) else 768; km=(a+b)/2; Am=wang(km); r=(Am-w['ang']+90)%180-90+180*hf+(A-Am);  sg=1 if abs(((w['ang']+r-A)+180)%360-180)<1 else -1
    e=np.array([np.cos(np.deg2rad(A)),np.sin(np.deg2rad(A))]); ps=2*np.pi*(w['u']*(ax-w['cx'])+w['v']*(ay-w['cy']))+w['ph']; q0=(CP*km+sg*ps*lam/2/np.pi+lam/2)%lam-lam/2; q=q0+CP*(k-km); return ax,ay,s,np.deg2rad(r),e,q,lam
for _i in range(1,len(WS)):
    for _ in range(3): wfit(_i)
def wmat(i,k): ax,ay,s,r,e,q,lam=wgeo(i,k); return mat(ax,ay,s,r,CX+e[0]*q,CY+e[1]*q)
def wave(k):
    i=max(j for j,s in enumerate(WS) if s[0]<=k); n=WS[i][1]
    if n=='karman': return street(768+k)
    o=pic(n,wmat(i,k),wmat(i,k+.5),220.); T=30; q=(k-WS[i][0]+1)/T
    if q<1:
        e=wgeo(i,k)[4]; lam=max(wgeo(i,k)[6],WS[i-1][3] or 160,160); d=(xx-CX)*e[0]+(yy-CY)*e[1]-CP*k; u=np.cos(2*np.pi*d/lam); g=smooth(-1200,1200,d+CP*k)*.9-.45; c=1.7-3.4*ease(q); y_=o.mean(2); y_=cv2.GaussianBlur(y_,(0,0),5)-cv2.GaussianBlur(y_,(0,0),60); y_=np.clip(y_/(y_.std()+.01),-1.6,1.6); m=smooth(c-.18,c+.18,u-g+.42*y_*(1-q))[...,None]          # the edge follows the real crests
        p=street(768+k)/np.maximum(VG,.01) if WS[i-1][1]=='karman' else pic(WS[i-1][1],wmat(i-1,k),wmat(i-1,k+.5),220.); o=o*m+p*(1-m)
    return o*VG
# =============================================================== 4. CELL: one cell at a time
#     start name  centre  scale0 scale1 rotation(deg)
CS=[(0,'closedcell',None,0,0,0),(48,'opencell2',(.60,.52),2.0,1.75,0),(120,'city_grid',(.55,.45),1.15,1.0,0),(192,'mud',(.42,.50),1.16,1.24,0),(264,'spid_poly',(.40,.50),1.45,1.28,0),(336,'mcrack',(.50,.468),1.24,1.12,0),(408,'spheres',(.47,.469),2.12,2.04,0),(468,'pivot2',(.625,.445),2.35,2.05,0),(528,'webb_y',(.4865,.375),1.02,.512,0)]
def cmat(i,k):
    a,n,c,s0,s1,r=CS[i]
    if n=='closedcell': return wmat(len(WS)-1,768+k)
    b=CS[i+1][0]+30 if i+1<len(CS) else 672; t=(k-a)/(b-a); t=min(t*1.06,1) if n=='webb_y' else t; s=s0*(s1/s0)**(ease(t) if n=='webb_y' else t); h,w=img(n)[0].shape[:2]; cy=CY-164*(n=='webb_y')*ease(t); return mat(c[0]*w,c[1]*h,s,np.deg2rad(r+.02*(k-a)*(n!='webb_y')),CX,cy)
_lab={}
def cells(n):
    if n not in _lab: z=np.load(P+f'build/lab_{n}.npz'); _lab[n]=(z['lab'],z['cen'],float(z['k']))
    return _lab[n]
def cell(k):
    i=max(j for j,s in enumerate(CS) if s[0]<=k); n=CS[i][1]; soft=130.; o=pic(n,cmat(i,k),cmat(i,k+.5),soft)
    T=40; q=k-CS[i][0]
    if i>0 and q<T:
        pn=CS[i-1][1]; M=cmat(i-1,k); L,cen,kk=cells(pn); Q=M.copy(); Q[:,:2]/=kk; lb=cv2.warpAffine(L,Q,(W,H),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_REFLECT_101)
        M0=cmat(i-1,CS[i][0]); c=(M0[:,:2]@(cen/kk).T).T+M0[:,2]; rg=np.random.default_rng(i); org=[(540,1500),(200,300),(900,1100),(540,900),(100,1500),(980,300),(540,900),(540,900)][i-1]; d=np.hypot(c[:,0]-org[0],c[:,1]-org[1]); d=d/1500*22+rg.uniform(0,9,len(c)); t0=np.floor(np.clip(d,0,32)/4)*4      # cells turn on the sixteenths
        g=np.clip((q+1-t0)/4.,0,1); m=g[lb].astype(np.float32); m=cv2.blur(m,(3,3)); pop=np.where(g>0,np.exp(-np.maximum(q-t0-1,0)/5.),0)[lb].astype(np.float32)
        old=pic(pn,M,cmat(i-1,k+.5),soft); o=old*(1-m[...,None])+o*(1+.22*pop[...,None])*m[...,None]
    if n=='webb_y' and q>=34: o=mirror(o,k,cmat(i,k))
    return o*VG
# --- the eighteen mirrors of the Webb telescope, each reflecting another cell
_v2=lambda *a: [(2*x+300,2*y+300) for x,y in a]
_HX={(0,1):_v2((413,695),(518,685),(562,776),(508,883),(404,888),(364,797)),(0,2):_v2((404,888),(508,883),(548,977),(490,1077),(385,1077),(349,988)),(2,-2):_v2((716,228),(830,198),(888,295),(836,420),(727,443),(671,352)),(2,-1):_v2((727,443),(836,420),(893,517),(839,637),(724,654),(677,558)),(2,0):_v2((724,654),(839,637),(890,740),(828,860),(714,866),(670,768)),(-2,0):_v2((125,357),(212,344),(264,428),(222,531),(124,541),(77,457))}
def _hv(c,r): return [(1.5*c+np.cos(np.deg2rad(a)),np.sqrt(3)*(r+c/2)+np.sin(np.deg2rad(a))) for a in (240,300,0,60,120,180)]
_HM,_=cv2.findHomography(np.array(sum([_hv(*k) for k in _HX],[])),np.array(sum(_HX.values(),[]),float))
MIR=[(0,-2),(1,-2),(2,-2),(2,-1),(2,0),(1,1),(0,2),(-1,2),(-2,2),(-2,1),(-2,0),(-1,-1),(0,-1),(1,-1),(1,0),(0,1),(-1,1),(-1,0)]
MPIC=[('tissue',.80,.28,.62),('hexxtal',.685,.69,.62),('mpoly',.5,.5,.9),('cells_bw',.5,.5,.8),('opencell',.55,.75,.8),('zinniaX',.5,.5,.4),('cells_grn',.45,.80,.6),('crab',.55,.45,.4),('tree99',.36,.40,.28),('storm42',.545,.44,.5),('lena',.45,.45,.25),('galgrn',.5,.5,.35),('mdune15',.2,.25,.5),('gal18',.495,.497,.42),('river_teal',.6,.6,.3),('spid_blue',.15,.55,.45),('city_orange',.52,.52,.45),('gotland',.75,.6,.3)]
def mirror(o,k,M):
    t=k-528-34; src=warp('webb_y',M); gold=np.clip(((src[...,2]+src[...,1])/2-src[...,0]*1.0-.10)/.10,0,1)*np.clip((src[...,2]-.33)/.12,0,1); gold=cv2.GaussianBlur(gold,(0,0),1.); sh=np.clip(src[...,2]/.86,.35,1.12)[...,None]
    for j,(c,r) in enumerate(MIR):
        a=np.clip((t-j*4+1)/5.,0,1)
        if a<=0: break
        v=cv2.perspectiveTransform(np.array([_hv(c,r)]),_HM)[0]; v=(M[:,:2]@v.T).T+M[:,2]; x0,y0=np.floor(v.min(0)).astype(int)-2; x1,y1=np.ceil(v.max(0)).astype(int)+2; x0,y0,x1,y1=max(x0,0),max(y0,0),min(x1,W),min(y1,H)
        if x1<=x0 or y1<=y0: continue
        n,px,py,s=MPIC[j]; h,w=img(n)[0].shape[:2]; cx,cy=v.mean(0); z=np.hypot(M[0,0],M[1,0])/.62; q=warp(n,mat(px*w,py*h,s*z*(1+.10*(1-a)),0.,cx,cy),(x0,y0,x1,y1)); m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillConvexPoly(m,np.round((v-[x0,y0])*16).astype(np.int32),255,cv2.LINE_AA,4); m=(m/255.*gold[y0:y1,x0:x1]*a)[...,None].astype(np.float32)
        o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-m)+q*sh[y0:y1,x0:x1]*(1+.35*np.exp(-max(t-j*4-4,0)/6.)*(a>=1))*m
    return o
# =============================================================== 5. CONVERGENCE
#  start, name, centre, scale, rot deg, turn deg/frame
def _s(n,x,y,s,r=0,w=0): return (n,x,y,s,r,w)
VA=[_s('crab',.525,.50,.78,0,.10),_s('city_orange',.525,.53,1.62,0,.10),_s('galgrn',.503,.505,1.1,0,.10),_s('cells_red',.468,.29,1.75,0,.10),
    _s('snowvalley',.60,.45,1.05),_s('spid_blue',.20,.55,1.35),_s('lena',.42,.42,.86),_s('tissue',.50,.55,.86)]
VB=[_s('sun1',.60,.50,2.85),_s('gotland',.74,.62,.95),_s('jupv',.50,.50,2.02),_s('veil81',.50,.50,1.0),_s('boil',.50,.45,1.68,90),_s('river_teal',.62,.42,.9),_s('sun2',.45,.50,2.02),_s('icespiral',.48,.45,1.0),_s('typh43',.505,.455,1.02),_s('gal40',.415,.445,1.75),_s('treeP',.52,.40,.72),_s('marsflow',.55,.35,1.1)]
VC=['mdune21','trace','horseshoe','web','delta1','snr','namib','arcs','mcrack','hexxtal','betsi','cells_grn','shock_c','ring_g','xtal_spiral','storm42','typh43','galred','m51core','karman','eddyblue','grs','powell1','dendr','river_br','tendril','cells_red','crab_p','city_grid','spid_poly','pivot2','opencell2']
VCP={'mdune21':(.35,.5,1.15),'trace':(.62,.45,3.0),'horseshoe':(.5,.5,1.5),'web':(.45,.4,1.0),'delta1':(.45,.4,.9),'snr':(.5,.45,.9),'namib':(.4,.72,1.1),'arcs':(.47,.5,.8),'mcrack':(.5,.5,1.05),'hexxtal':(.68,.69,1.4),'betsi':(.55,.4,.7),'cells_grn':(.4,.57,1.12),'shock_c':(.5,.35,.75),'ring_g':(.5,.5,1.95),'xtal_spiral':(.61,.52,2.1),'storm42':(.545,.445,1.5),'typh43':(.505,.455,1.02),'galred':(.503,.505,1.05),'m51core':(.507,.36,.95),'karman':(.12,.78,1.6),'eddyblue':(.475,.5,2.2),'grs':(.49,.53,1.7),'powell1':(.65,.62,1.0),'dendr':(.3,.4,1.5),'river_br':(.5,.4,.8),'tendril':(.78,.34,.9),'cells_red':(.77,.53,1.3),'crab_p':(.5,.5,.72),'city_grid':(.55,.5,.85),'spid_poly':(.5,.5,1.2),'pivot2':(.58,.45,1.4),'opencell2':(.6,.5,.9)}
# order found by search: the light must not reverse more than four times a second in the fastest part
VC=['karman','hexxtal','storm42','typh43','shock_c','grs','web','cells_red','arcs','cells_grn','river_br','pivot2','namib','opencell2','delta1','m51core','trace','tendril','spid_poly','horseshoe','city_grid','mdune21','dendr','betsi','mcrack','powell1','xtal_spiral','crab_p','ring_g','eddyblue','snr','galred']
CV=[(i*24,24)+v for i,v in enumerate(VA)]+[(192+i*12,12)+v for i,v in enumerate(VB)]+[(336+i*6,6,n,*VCP[n],0,0) for i,n in enumerate(VC[:12])]+[(408+i*3,3,n,*VCP[n],0,0) for i,n in enumerate(VC[12:])]
def conv(k):
    i=max(j for j,s in enumerate(CV) if s[0]<=k); a,d,n,x,y,s,r,w=CV[i]; q=k-a; e=a+d if i+1<len(CV) else 480
    if n in ('sun1','sun2','boil'): f0={'sun1':14,'sun2':24,'boil':6}[n]; n=f'{n}:{(9,10,13,16,19,22,23,27,30,33,34,37,40,43)[min(q,13)] if n=="sun1" else f0+q*(1 if n=="boil" else 2)+1}'
    h,W_=img(n)[0].shape[:2]; z=lambda t: s*(1+.09*np.exp(-t/3.)+.0022*t); fm=lambda t: mat(x*W_,y*h,z(t),np.deg2rad(r+w*t)); o=pic(n,fm(q),fm(q+.5) if d>3 else None,170.)
    if a>=468-1: o=o
    if k>=471: o=o*(1-ease((k-470)/9.))        # everything stops
    return o*VG
# =============================================================== 6. RETURN
def ret(k):
    if k<170:
        s=.80+.0007*k; o=pic('arcs',mat(.47*3813,.47*3367,s,np.deg2rad(.02*k)),None,200.)*ease((k+1)/40.)
        if k>=112:
            c=pic('city_coast',cityM(k),None,200.); t=(k-111)/58.; L=cv2.GaussianBlur(c.max(2),(0,0),2.5); m=smooth(1.25-1.5*ease(t),1.6-1.5*ease(t)+.05,L+.0)[...,None]; m=np.maximum(m,ease((t-.35)/.65)); o=o*(1-m)*(1-.4*ease(t))+c*m       # the brightest points change first: galaxies become towns
        return o*VG
    if k<232:
        c=pic('city_coast',cityM(k),None,200.); 
        if k>=192: t=ease((k-191)/40.); c=c*(1-t)+nile(k)*t
        return c*VG
    return nile(k)*VG
def cityM(k): return mat(.36*5100,.46*3400,.98-.0010*(k-112),0)
_NK=[(192,.742,.930,1.9),(260,.728,.860,1.9),(330,.655,.70,1.75),(400,.56,.575,1.45),(450,.44,.455,1.15),(500,.47,.490,.80),(576,.485,.505,.62)]
_nf=np.arange(170,620); _nx,_ny=(gf(np.array([_key(f,[(a[0],a[j]) for a in _NK]) for f in _nf]),16) for j in (1,2)); _nz=np.exp(gf(np.array([_key(f,[(a[0],np.log(a[3])) for a in _NK]) for f in _nf]),16))
def nile(k):
    fm=lambda t: mat(*[np.interp(t,_nf,_nx)*5100,np.interp(t,_nf,_ny)*3400],np.interp(t,_nf,_nz),0.); o=pic('nile_ob',fm(k),fm(k+.5),260.); return o*(1-ease((k-540)/34.))
# =============================================================== words
_ft=lambda y: float(np.interp(y,_y,_F)); LAB=[]
for _i,_n in enumerate(['lightning, Florida','a river, Utah','a river, Louisiana','a river, Siberia','valleys, Arctic Canada','channels, Mars','brain cells','a tree','a plant, at sunrise']):
    _a=JY[_i]; _b=JY[_i+1]; _u,_w=max(_ft(_a+.10*(_b-_a)),232),_ft(_a+.90*(_b-_a)); LAB.append((int(_u),int(min(_w,1176)),_n))
LAB+=[(S0+a,S0+b,t) for a,b,t in [(24,84,'a storm, Pacific Ocean'),(118,180,'a galaxy'),(214,276,'a storm, near Iceland'),(306,424,'a galaxy'),(448,476,'a crystal'),(496,524,'a hurricane'),(544,570,'a galaxy'),(592,620,'a galaxy'),(640,668,'a cyclone'),(688,716,'a galaxy'),(738,800,'clouds, Pacific Ocean')]]
LAB+=[(W0+a,W0+b,t) for a,b,t in [(80,136,'desert, Namibia'),(176,232,'water'),(272,328,'sand, Mars'),(364,402,'Saturn\u2019s rings'),(436,474,'sea floor, Bahamas'),(508,546,'ice, Antarctica'),(580,618,'clouds, behind an island'),(652,690,'shock waves, two jets'),(724,790,'clouds')]]
LAB+=[(C0+a,C0+b,t) for a,b,t in [(76,116,'clouds, off Peru'),(148,188,'a city, Arizona'),(220,260,'mud, Florida'),(292,332,'frozen ground, Mars'),(364,404,'ground, Mars'),(432,464,'heart cells'),(492,526,'farm fields, Libya'),(594,664,'a telescope\u2019s mirror')]]
LAB+=[(R0+a,R0+b,t) for a,b,t in [(48,112,'galaxies'),(150,206,'a city, Azerbaijan'),(262,372,'the Nile, at night')]]
def words(im,f):
    T=text
    im=T(im,['Nature is','an endless combination'],f,26,104,sz=84,step=8); im=T(im,['and repetition'],f,112,138,sz=84,step=8); im=T(im,['of a very few laws.'],f,146,188,sz=84,step=6)
    for a,w in ((B0+4,'branch'),(S0+16,'spiral'),(W0+52,'wave'),(C0+52,'cell')): im=T(im,[w],f,a,a+66,sz=118,y=1330,step=0,fade=8)
    im=T(im,['She delights in'],f,V0+4,V0+40,sz=84); im=T(im,['startling us'],f,V0+48,V0+88,sz=84); im=T(im,['with resemblances'],f,V0+96,V0+186,sz=84); im=T(im,['in the most'],f,V0+198,V0+234,sz=84); im=T(im,['unexpected quarters.'],f,V0+242,V0+330,sz=84)
    im=T(im,['She hums the old','well-known air'],f,R0+40,R0+150,sz=84,step=8); im=T(im,['through innumerable','variations.'],f,R0+432,R0+540,sz=84,step=10,y=1500); im=T(im,['Emerson, History, 1841'],f,R0+474,R0+540,sz=46,y=1738,st='400-italic',step=0,fade=14)
    for a,b,t in LAB: im=T(im,[t],f,a,b,sz=52,y=1650 if a>=R0 else 1540,st='500-italic',step=0,fade=8)
    return im
def picture(f):
    if f<B0: return prologue(f)
    if f<S0: return branch(f)
    if f<W0: return spiral(f-S0)
    if f<C0: return wave(f-W0)
    if f<V0: return cell(f-C0)
    if f<R0: return conv(f-V0)
    return ret(f-R0)
def final(f): return (np.clip(words(post(picture(f),f),f),0,1)*255+.5).astype(np.uint8)
