"""Picture placement, masks, lettering and film grade. Only real photographs go in; everything here moves, masks or grades them."""
import cv2,numpy as np,json,os
from PIL import Image,ImageDraw,ImageFont
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
W,H=1080,1920; CX,CY=540.,900.
cv2.setNumThreads(1)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); RHO=np.hypot(xx-CX,yy-CY)+1e-3; TH=np.arctan2(yy-CY,xx-CX); LR=np.log(RHO)
GAIN={'crab':.72,'nile_ob':.92,'arcs':1.0,'closedcell':.86,'opencell2':.74,'opencell':.8,'mpoly':.72,'ring_g':.88,'eddyblue':2.,'city_grid':1.0,'city_orange':1.3,'gal1':.98,'gal18':.90,'gal22':.86,'galgrn':.95,'karman':.80,'iceswirl':.9,'shock_o':.86,'shock_c':.84,'lena':.92,'mud':.80,'mcrack':.84,'spheres':.90,'city_coast':1.45,'veil81':1.12,'m51core':.74,'m51red':.88,'gal40':.80,'snowvalley':.80,'hexxtal':.72,'sun1':.95,'sun2':.80,'twin':.86,'betsi':.9,'icespiral':.8,'gal108':.92,'pivot2':.86,'dorian':.9,'boil':.95,'trace':.9,'grs':.86,'icefeather':.86,'tree99':.8,'zinniaX':.85,'cells_red':.96,'delta1':.95,'typh43':.90,'hur1':.98,'xtal_spiral':.9,'storm42':.92}
# black and white point, gamma: hazy satellite pictures get their contrast back
LOC={'typh43':(1.4,60),'hur1':(.5,40)}
LEV={'typh43':(.30,1.10,1.65),'hur1':(.18,1.0,1.25),'lee54':(.10,.98,1.25),'xtal_spiral':(.22,.92,1.0),'closedcell':(.06,.98,1.0),'karman':(.04,1.,1.0)}
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def ease(t): t=min(max(t,0.),1.); return t*t*(3-2*t)
_c={}
def img(n):
    if n in _c: _c[n]=_c.pop(n); return _c[n]
    if ':' in n: k,i=n.split(':'); im=cv2.imread(P+f'clip/{k}/{int(i):03d}.png')
    else: im=cv2.imread(P+f'img/{n}.png')
    m=[im]
    while min(m[-1].shape[:2])>300: m.append(cv2.resize(m[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    while len(_c)>11: _c.pop(next(iter(_c)))
    _c[n]=m; return m
def mat(sx,sy,s,rot=0.,px=CX,py=CY):
    """similarity: source pixel (sx,sy) lands on screen (px,py); rot in radians"""
    c,k=s*np.cos(rot),s*np.sin(rot); return np.array([[c,-k,px-(c*sx-k*sy)],[k,c,py-(k*sx+c*sy)]])
def warp(n,M,box=None,interp=None):
    m=img(n); s=float(np.hypot(M[0,0],M[1,0])); l=0
    while s*2**(l+1)<=1.01 and l+1<len(m): l+=1
    T=M.copy(); T[:,:2]*=2.**l; T[:,2]+=T[:,:2]@np.array([.5,.5])*(1-1/2.**l) if l else 0
    x0,y0,x1,y1=box or (0,0,W,H); T[0,2]-=x0; T[1,2]-=y0
    o=cv2.warpAffine(m[l],T,(x1-x0,y1-y0),flags=interp or (cv2.INTER_CUBIC if s*2**l>1.02 else cv2.INTER_LINEAR)).astype(np.float32)/255
    if n in LOC: a,b=LOC[n]; o=np.clip(o+a*(o-cv2.GaussianBlur(o,(0,0),b))*(o.sum(2,keepdims=True)>0),0,1.3)       # the soft cloud bands come forward
    if n in LEV: a,b,c=LEV[n]; ins=o.sum(2,keepdims=True)>0; o=np.clip((o-a)/(b-a),0,1.2)**c*ins
    return o*GAIN.get(n.split(':')[0],1.)
def edge(n,M,soft=150.):
    """fade to black before the photograph runs out"""
    h,w=img(n)[0].shape[:2]; s=np.hypot(M[0,0],M[1,0]); A=np.linalg.inv(M[:,:2]); t=-A@M[:,2]; o=None
    cr=np.array([[0,0],[W,0],[0,H],[W,H]],float)
    for i,L in ((0,w),(1,h)):
        for sg in (1,-1):
            d=lambda x,y: (A[i,0]*x+A[i,1]*y+t[i] if sg>0 else L-(A[i,0]*x+A[i,1]*y+t[i]))*s
            if min(d(*c) for c in cr)<soft: q=smooth(2,soft,d(xx,yy)); o=q if o is None else o*q
    return 1. if o is None else o[...,None]
def pic(n,M,M2=None,soft=150.):
    """one photograph; if M2 (its place half a frame later) is given, the move is blurred like a 180-degree shutter"""
    if M2 is None: o=warp(n,M)
    else:
        c=np.array([[0,0],[W,0],[0,H],[W,H]],float); I=np.linalg.inv(M[:,:2]); q=(I@(c-M[:,2]).T).T; d=np.abs((M2[:,:2]@q.T).T+M2[:,2]-c).max(); k=int(min(max(np.ceil(d/3.5),1),7)); o=sum(warp(n,M+(M2-M)*t) for t in (np.arange(k)+.5)/k-.5)/k if k>1 else warp(n,M)
    return o*edge(n,M,soft)
def vign(a=.55): return (1-a*smooth(820,1500,RHO))[...,None]
VG=vign()
# ---------- lettering
FD=os.path.dirname(os.path.abspath(__file__))+'/fonts/eb-garamond-latin-'; _f={}; _t={}
def font(sz,st):
    if (sz,st) not in _f: _f[(sz,st)]=ImageFont.truetype(FD+st+'.ttf',sz)
    return _f[(sz,st)]
def text(im,lines,f,t0,t1,sz=78,y=1376,st='500-normal',step=6,fade=5,out=8,lead=1.24):
    if f<t0 or f>=t1+out: return im
    A=np.zeros((H,W),np.float32); i=0; g=1-np.clip((f-t1)/out,0,1)
    for li,l in enumerate(lines):
        fo=font(sz,st); xs=[]; x=0.
        for w in l.split(' '): xs.append((w,x)); x+=fo.getlength(w+' ')
        tw=x-fo.getlength(' ')
        for w,x in xs:
            a=np.clip((f-t0-i*step+1)/fade,0,1); i+=1
            if a<=0: continue
            k=(w,sz,st)
            if k not in _t: b=fo.getbbox(w); m=Image.new('L',(b[2]+40,sz*2),0); ImageDraw.Draw(m).text((20,20),w,font=fo,fill=255); _t[k]=np.asarray(m,np.float32)/255
            m=_t[k]; px=int(round(W/2-tw/2+x))-20; py=int(round(y+li*sz*lead))-20+int(round((1-a)*8)); x0,x1=max(px,0),min(px+m.shape[1],W); A[py:py+m.shape[0],x0:x1]=np.maximum(A[py:py+m.shape[0],x0:x1],m[:,x0-px:x1-px]*a)
    y0,y1=int(max(y-240,0)),min(int(y+len(lines)*sz*lead+240),H); a=A[y0:y1]; k=sz/78
    sh=cv2.GaussianBlur(a,(0,0),14*k+2)*.55+cv2.GaussianBlur(a,(0,0),44)*1.9; bg=float((im[y0:y1].mean(2)*(sh>.05)).sum()/max((sh>.05).sum(),1)); sh=(1-np.exp(-(sh*(1+.8*bg)+cv2.GaussianBlur(a,(0,0),80)*3.4*bg)))*.80*g
    lb=cv2.GaussianBlur(im[y0:y1]@np.float32([.0722,.7152,.2126]),(0,0),7); need=np.clip(.40/np.maximum(lb*(1-sh),.05),0,1); near=1-np.exp(-(cv2.GaussianBlur(a,(0,0),13*k+4)*11+cv2.GaussianBlur(a,(0,0),46)*5)); sh=1-(1-sh)*(1-near*g*(1-need))       # deeper only where the picture is bright, so every word reads
    im[y0:y1]=im[y0:y1]*(1-sh[...,None]); a=a[...,None]*g; im[y0:y1]=im[y0:y1]*(1-a)+a*np.float32([.86,.93,.965]); return im
# ---------- grade: warm halation, soft shoulder, gentle S-curve, grain
def post(im,f,bloom=.34,grain=.030,sat=1.05):
    im=np.clip(im,0,1.6); L=im@np.float32([.0722,.7152,.2126]); im=L[...,None]+(im-L[...,None])*sat
    hi=np.maximum(im-.62,0); q=cv2.resize(hi,(W//4,H//4),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(q,(0,0),7)*.6+cv2.GaussianBlur(q,(0,0),26)*.7; b*=np.float32([.72,.9,1.18]); im=im+cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)*bloom*2
    im=np.where(im>.8,.8+.2*np.tanh((im-.8)/.2),im); im=np.clip(im,0,1); im=im-.034*np.sin(2*np.pi*im)
    g=np.random.default_rng(f).standard_normal((H//2,W//2)).astype(np.float32); g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR); l=np.clip(im.mean(2),0,1); im=im+(g*grain*(.35+1.3*np.sqrt(l)*(1-l)))[...,None]
    return np.clip(im,0,1).astype(np.float32)
