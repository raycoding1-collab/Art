"""Placing real photographs and real film on the screen, and the film grade.
Nothing here cuts a picture into shapes: a picture is placed, moved, exposed and graded, and that is all."""
import cv2,numpy as np,os,json
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
W,H=1080,1920; cv2.setNumThreads(1)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); RHO=np.hypot(xx-540,yy-940)
LIN=np.where(np.arange(256)/255<=.04045,np.arange(256)/255/12.92,((np.arange(256)/255+.055)/1.055)**2.4).astype(np.float32)
def srgb(x): x=np.maximum(x,0); return np.where(x<=.0031308,x*12.92,1.055*np.power(x,1/2.4,dtype=np.float32)-.055).astype(np.float32)
def ease(t): t=min(max(t,0.),1.); return t*t*(3-2*t)
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---------- pictures
_c={}
def path(n):
    if ':' in n: k,i=n.split(':'); return P+f'clip/{k}/{int(i):04d}.jpg'
    for e in ('.jpg','.png','.tif'):
        if os.path.exists(P+'img/'+n+e): return P+'img/'+n+e
    raise FileNotFoundError(n)
def full(n):
    if n not in _c:
        while len(_c)>3: _c.pop(next(iter(_c)))
        _c[n]=cv2.imread(path(n),1)
    return _c[n]
_s={}
def size(n):
    k=n.split(':')[0]
    if k not in _s: _s[k]=full(n).shape[:2]
    return _s[k]
_l={}; MAXS={}
def level(n,s):
    """the picture reduced, in linear light, to the nearest size at or above scale s (quarter-octave steps), so that shrinking never shimmers"""
    k=min(int(np.floor(-4*np.log2(min(s,1.))+1e-6)),40); q=(n,k)
    if q not in _l:
        while len(_l)>(6 if ':' in n else 7): _l.pop(next(iter(_l)))
        im=full(n); r=2.**(-k/4)
        if k: h,w=im.shape[:2]; nw,nh=int(round(w*r)),int(round(h*r)); im=cv2.resize(LIN[im],(nw,nh),interpolation=cv2.INTER_AREA)
        _l[q]=(im,im.shape[1]/full(n).shape[1],im.shape[0]/full(n).shape[0])
    return _l[q]
def mat(sx,sy,s,rot=0.,px=540.,py=960.):
    """similarity: source pixel (sx,sy) lands on screen (px,py); rot in radians, clockwise on screen. Never a mirror."""
    c,k=s*np.cos(rot),s*np.sin(rot); return np.array([[c,-k,px-(c*sx-k*sy)],[k,c,py-(k*sx+c*sy)]])
def mul(A,B): return A[:,:2]@B[:,:2],A[:,:2]@B[:,2]+A[:,2]
def comp(A,B): L,t=mul(A,B); return np.hstack([L,t[:,None]])
def inv(A): I=np.linalg.inv(A[:,:2]); return np.hstack([I,(-I@A[:,2])[:,None]])
def warp(n,M):
    """linear light out"""
    s=float(np.hypot(M[0,0],M[1,0])); MAXS[n.split(':')[0]]=max(MAXS.get(n.split(':')[0],0),s); im,fx,fy=level(n,s)
    T=M.copy(); T[:,2]+=T[:,:2]@np.array([.5/fx-.5,.5/fy-.5]) if fx!=1 else 0; T[:,0]/=fx; T[:,1]/=fy
    if im.dtype==np.uint8:        # full size: only the part on screen is made linear
        c=inv(M); q=(c[:,:2]@np.array([[0,W,0,W],[0,0,H,H]],float)+c[:,2:]); x0,y0=np.floor(q.min(1)).astype(int)-4; x1,y1=np.ceil(q.max(1)).astype(int)+5; h,w=im.shape[:2]; x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,w),min(y1,h); im=LIN[im[y0:y1,x0:x1]]; T=T.copy(); T[:,2]+=T[:,:2]@np.array([x0,y0],float)
    return np.maximum(cv2.warpAffine(im,T,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT),0)
C4=np.array([[0,W,0,W],[0,0,H,H]],float)
def inside(n,M):
    """how many screen pixels are left between the edge of the screen and the edge of the picture (negative: the picture runs out)"""
    h,w=size(n); s=np.hypot(M[0,0],M[1,0]); I=inv(M); q=I[:,:2]@C4+I[:,2:]; return float(min(q[0].min(),q[1].min(),w-q[0].max(),h-q[1].max())*s)
def pic(n,M,M2=None):
    """one photograph; if M2 (its place half a frame later) is given, the move is blurred like a 180-degree shutter"""
    if M2 is None: return warp(n,M)
    I=inv(M); q=I[:,:2]@C4+I[:,2:]; d=np.abs(M2[:,:2]@q+M2[:,2:]-C4).max(); k=int(min(max(np.ceil(d/1.6),1),16))
    if k==1: return warp(n,M+(M2-M)*.5)
    return sum(warp(n,M+(M2-M)*t) for t in (np.arange(k)+.5)/k)/k
# ---------- grade: picture first (levels), then the film (halation, shoulder, grain)
def tone(x,b=0.,w=1.,g=1.,sat=1.,gain=1.,tint=None):
    """x in linear light -> display values; b, w = black and white point, g = gamma, all in display values"""
    o=srgb(x*gain); o=np.clip((o-b)/(w-b),0,1.6)
    if g!=1: o=o**g
    if sat!=1: L=o@np.float32([.0722,.7152,.2126]); o=L[...,None]+(o-L[...,None])*sat
    if tint is not None: o=o*np.float32(tint)
    return np.maximum(o,0).astype(np.float32)
VG=(1-.42*smooth(840,1560,RHO))[...,None].astype(np.float32)
def post(im,f,bloom=.22,grain=.022):
    im=np.clip(im,0,1.6); hi=np.maximum(im-.66,0); q=cv2.resize(hi,(W//4,H//4),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(q,(0,0),6)*.6+cv2.GaussianBlur(q,(0,0),24)*.7; b*=np.float32([.76,.9,1.16]); im=im+cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)*bloom*2
    im=np.where(im>.8,.8+.2*np.tanh((im-.8)/.2),im); im=np.clip(im,0,1)
    r=np.random.default_rng(f); g=r.standard_normal((H,W),dtype=np.float32); g=g*.45+cv2.GaussianBlur(g,(0,0),.9)*1.5; l=im.mean(2); im=im+(g*grain*(.30+1.3*np.sqrt(l)*(1-l)))[...,None]
    return np.clip(im,0,1).astype(np.float32)
def u8(im,f):
    return np.clip(im*255+np.random.default_rng(f+99991).random((H,W,1),dtype=np.float32),0,255).astype(np.uint8)
