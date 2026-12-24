import cv2,numpy as np,json,os,glob
from PIL import Image,ImageDraw,ImageFont
from regi import REG
S=os.path.dirname(os.path.abspath(__file__))+'/'
W,H=1080,1920; CX,CY,R=540.,860.,420.
cv2.setNumThreads(1)
reg=json.load(open(S+'reg.json'))
BLACK={'retina','jup_south','sdo171','sun304','sunprom','ecl1','ecl_gold','moon','ring','sat_hex','marble','earth_night','galaxy2','cartwheel','sn1987a','flameball','sun','chute'}
GAIN={'tun3':.70,'helix_multi':.86,'helix_gold':.92,'eddy':2.6,'ecl1':1.5,'earth_night':1.7,'galaxy2':1.5,'typhoon':.82,'hur1':.85,'water2':.85,'crater1':.9,'cupola':.92,'helix_ir':1.05,'trails':1.35,'jup_south':1.05,'hatch':.9,'visor1':.9,'tun1':.95}
FEATHER={'zinnia','visor1','visor2','visor3','water1','water2','soyuz','mirror_gold','hatch','tun2','flameball','sn1987a','cartwheel','galaxy2','chute','ring','sun304','sunprom','sdo171'}
BLACK|=FEATHER
_c={}
def src(n):
    """source image + mip chain; returns list of (img,scale) and circle (x,y,r) in full-res pixels"""
    if n in _c: return _c[n]
    if n.startswith('sun:') or n.startswith('chute:'):
        k,i=n.split(':'); im=cv2.imread(S+f'clip/{k}/{int(i):03d}.png'); c=reg[k]
    elif n=='marble':
        im=cv2.imread(S+'img/marble_o.jpg'); im=cv2.resize(im,(5000,5000),interpolation=cv2.INTER_AREA); c=[v*5000/1920 for v in reg['marble']]
    else:
        im=cv2.imread(S+f'img/{n}.png'); c=reg[n]; cr=REG[n][4] if n in REG else None
        if cr:
            h,w=im.shape[:2]; x0,y0,x1,y1=int(cr[0]*w),int(cr[1]*h),int(cr[2]*w),int(cr[3]*h); im=im[y0:y1,x0:x1]; c=(c[0]-x0,c[1]-y0,c[2])
        if n=='retina':   # remove the instrument's scan-line overlay (not part of the eye)
            h,w=im.shape[:2]; m=np.zeros((h,w),np.uint8); y=int(.5665*h); cv2.line(m,(int(.03*w),y),(int(.955*w),y),255,9); cv2.circle(m,(int(.045*w),y),12,255,-1); cv2.rectangle(m,(int(.90*w),y-22),(int(.955*w),y+22),255,-1); im=cv2.inpaint(im,m,7,cv2.INPAINT_TELEA)
    if n.split(':')[0] in FEATHER:
        h,w=im.shape[:2]; q=(.42 if n.startswith('chute') else .17)*c[2]
        def rp(L): t=np.arange(L,dtype=np.float32); t=np.clip(np.minimum(t,L-1-t)/q,0,1); return t*t*(3-2*t)
        im=(im*(rp(h)[:,None]*rp(w)[None])[...,None]).astype(np.uint8)
    mips=[im]
    while min(mips[-1].shape[:2])>400: mips.append(cv2.resize(mips[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    if len(_c)>14: _c.pop(next(iter(_c)))
    _c[n]=(mips,tuple(c)); return _c[n]
def layer(n,z=1.,rot=0.,dx=0.,dy=0.,off=(0.,0.),box=None,fast=False):
    """picture n with its circle at screen centre, radius R*z. off = extra centre offset in circle radii."""
    mips,(x,y,r)=src(n); s=R*z/r; l=0
    while s*(2**(l+1))<=1.01 and l+1<len(mips): l+=1
    k=2.**l; sm=s*k; x=(x+off[0]*r)/k; y=(y+off[1]*r)/k; a=np.deg2rad(rot); c,si=np.cos(a)*sm,np.sin(a)*sm
    M=np.float32([[c,-si,CX+dx-(c*x-si*y)],[si,c,CY+dy-(si*x+c*y)]])
    b=cv2.BORDER_CONSTANT
    x0,y0,x1,y1=box or (0,0,W,H); M[0,2]-=x0; M[1,2]-=y0
    o=cv2.warpAffine(mips[l],M,(x1-x0,y1-y0),flags=cv2.INTER_CUBIC if sm>1 and not fast else cv2.INTER_LINEAR,borderMode=b).astype(np.float32)/255
    g=GAIN.get(n.split(':')[0],1.)
    return o*g if g!=1 else o
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); RHO=np.hypot(xx-CX,yy-CY)/R; TH=np.arctan2(yy-CY,xx-CX)
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def ease(t): return 1-(1-min(max(t,0),1))**3
def disc(rad,f=.03): return (1-smooth(rad-f,rad+f,RHO))[...,None]
def vign(a=1.,lo=1.08,hi=2.35,floor=.10): return (1-a*(1-floor)*smooth(lo,hi,RHO))[...,None]
EDGED={'tun1','tun3','fans6','engine_yel','fan_blue','drill2','crater2','cupola','trails','water1','helix_gold','helix_ir','helix_hst'}
PORT={'hur1':(.98,1.44),'typhoon':(.98,1.38),'jup_south':(.905,.94),'zinnia':(1.05,1.19),'visor1':(1.12,1.42),'visor3':(1.0,1.06),'water2':(1.04,1.24),'soyuz':(.99,1.04),'mirror_gold':(1.03,1.15),'hatch':(1.10,1.36),'tun2':(1.0,1.08),'chute':(1.06,1.34),'flameball':(1.05,1.30)}
def port(n,z=1.):
    p=PORT.get(n.split(':')[0]); return 1. if p is None else (1-smooth(p[0]*z,p[1]*z,RHO))[...,None]
def edges(n,z=1.,soft=.50):
    """fade to black before the photograph runs out (top/bottom/left/right), in circle radii"""
    mips,(x,y,r)=src(n); h,w=mips[0].shape[:2]; u,v=(xx-CX)/R/z,(yy-CY)/R/z; m=np.ones((H,W),np.float32)
    for d,q,lim in ((y/r,-v,CY/R/z),((h-y)/r,v,(H-CY)/R/z),(x/r,-u,CX/R/z),((w-x)/r,u,(W-CX)/R/z)):
        if d<lim+.02: m*=1-smooth(d-soft,d-.02,q)
    return m[...,None]
def shot(n,z=1.,rot=0.,blur=0.,spin=0.,vg=1.,**k):
    """blur: per-frame zoom rate (log) ; spin: degrees/frame -> 180-degree shutter motion blur"""
    m=int(np.ceil(max(abs(blur)*260,abs(spin)*3)))if (blur or spin) else 1; m=min(max(m,1),7)
    a=sum(layer(n,z*np.exp(blur*t),rot+spin*t,**k) for t in (np.linspace(-.25,.25,m) if m>1 else [0]))/m
    return a*vign(vg)*port(n,z)*(edges(n,z) if n.split(':')[0] in EDGED else 1.)
F=S+'fonts/eb-garamond-latin-'
_f={}
def font(sz,st='400-normal'):
    if (sz,st) not in _f:_f[(sz,st)]=ImageFont.truetype(F+st+'.ttf',sz)
    return _f[(sz,st)]
_t={}
def words(line,sz,st,track=0):
    f=font(sz,st); o=[];x=0
    for w in line.split(' '): o.append((w,x)); x+=f.getlength(w+' ')
    return o,x-f.getlength(' ')
def text(img,lines,f,t0,t1,sz=66,y=1376,st='500-normal',step=3,fade=4,out=6,lead=1.24):
    """word-by-word caption, each word lands on the frame grid"""
    if f<t0 or f>=t1+out: return img
    A=np.zeros((H,W),np.float32); i=0; g=1-np.clip((f-t1)/out,0,1)
    for li,l in enumerate(lines):
        ws,tw=words(l,sz,st)
        for w,x in ws:
            a=np.clip((f-t0-i*step+1)/fade,0,1); i+=1
            if a<=0: continue
            key=(w,sz,st)
            if key not in _t:
                fo=font(sz,st); b=fo.getbbox(w); im=Image.new('L',(b[2]+40,sz*2),0); ImageDraw.Draw(im).text((20,20),w,font=fo,fill=255); _t[key]=np.asarray(im,np.float32)/255
            m=_t[key]; px=int(round(W/2-tw/2+x))-20; py=int(round(y+li*sz*lead))-20+int(round((1-a)*8)); x0,x1=max(px,0),min(px+m.shape[1],W); A[py:py+m.shape[0],x0:x1]=np.maximum(A[py:py+m.shape[0],x0:x1],m[:,x0-px:x1-px]*a)
    y0,y1=int(y-240),min(int(y+len(lines)*sz*lead+240),H); a=A[y0:y1]; sh=cv2.GaussianBlur(a,(0,0),14)*.55+cv2.GaussianBlur(a,(0,0),44)*1.9; bg=float((img[y0:y1].mean(2)*(sh>.05)).sum()/max((sh>.05).sum(),1)); sh=(1-np.exp(-(sh*(1+.8*bg)+cv2.GaussianBlur(a,(0,0),80)*3.4*bg)))*.80*g
    img[y0:y1]=img[y0:y1]*(1-sh[...,None]); a=a[...,None]*g; img[y0:y1]=img[y0:y1]*(1-a)+a*np.float32([.86,.93,.965]); return img
def post(img,f,bloom=.34,grain=.030,sat=1.06):
    img=np.clip(img,0,1.6); L=img@np.float32([.0722,.7152,.2126]);
    img=L[...,None]+(img-L[...,None])*sat
    hi=np.maximum(img-.62,0); q=cv2.resize(hi,(W//4,H//4),interpolation=cv2.INTER_AREA)
    b=cv2.GaussianBlur(q,(0,0),7)*.6+cv2.GaussianBlur(q,(0,0),26)*.7; b*=np.float32([.72,.9,1.18])   # warm halation
    img=img+cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)*bloom*2
    img=np.where(img>.8,.8+.2*np.tanh((img-.8)/.2),img)          # soft shoulder, no hard clipping
    img=np.clip(img,0,1); img=img-.034*np.sin(2*np.pi*img)   # gentle S-curve
    g=np.random.default_rng(f%768).standard_normal((H//2,W//2)).astype(np.float32); g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)
    l=np.clip(img.mean(2),0,1); img=img+(g*grain*(.35+1.3*np.sqrt(l)*(1-l)))[...,None]
    return (np.clip(img,0,1)*255+.5).astype(np.uint8)
