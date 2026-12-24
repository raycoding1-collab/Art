"""Finding resemblances. Given what is on the screen when a shot ends, look through another real photograph for the place, turn and size
at which its own lines carry on the lines already there. Turning and scaling only: never a mirror, never an enlargement, no reshaping."""
import cv2,numpy as np,sys
import lib
def feat(g,sg=(2.2,4.)):
    """line strength and direction at two widths; bright and dark lines count alike"""
    o=0
    g=np.log(g+.03); g=g-cv2.GaussianBlur(g,(0,0),14); g=g/np.sqrt(cv2.GaussianBlur(g*g,(0,0),30)+2e-3)
    for s in sg:
        b=cv2.GaussianBlur(g,(0,0),s); xx=cv2.Sobel(b,cv2.CV_32F,2,0,ksize=3)*s*s/4; yy=cv2.Sobel(b,cv2.CV_32F,0,2,ksize=3)*s*s/4; xy=cv2.Sobel(b,cv2.CV_32F,1,1,ksize=3)*s*s/4
        d=np.sqrt((xx-yy)**2+4*xy*xy)+1e-6; c,q=(xx-yy)/d,2*xy/d; m=(xx+yy)/2; l=np.where(m>0,m+d/2,m-d/2); a=np.maximum(np.abs(l)-.12,0); o=o+np.dstack([a,a*c,a*q])
    return o.astype(np.float32),np.sign(m)
def turned(g,rot):
    H2,W2=g.shape; t=np.deg2rad(rot); c,k=abs(np.cos(t)),abs(np.sin(t)); nw,nh=int(W2*c+H2*k)+2,int(W2*k+H2*c)+2
    M=lib.mat(W2/2,H2/2,1.,t,nw/2,nh/2); return cv2.warpAffine(g,M,(nw,nh),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),cv2.warpAffine(np.ones_like(g),M,(nw,nh),flags=cv2.INTER_NEAREST),M
def scan(A,n,trials,k,sg,pol,mask,keep):
    """trials: (rot,s,None or (sx,sy)) at a working size of 1/k of the screen"""
    w,h=lib.W//k,lib.H//k; a=cv2.resize(A,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32); a=a.mean(2) if a.ndim==3 else a; fa,pa=feat(a,sg)
    if pol: fa=fa*(pa[...,None]==-pol)
    if mask is not None: fa=fa*cv2.resize(mask,(w,h))[...,None]
    im=lib.full(n); hh,ww=im.shape[:2]; R=[]; G={}
    for rot,s,near in trials:
        r=s/k
        if s not in G: G={s:cv2.resize(im,(max(int(ww*r),8),max(int(hh*r),8)),interpolation=cv2.INTER_AREA).astype(np.float32).mean(2)/255}
        q,v,M=turned(G[s],rot); x0=y0=0
        if q.shape[1]<w+2 or q.shape[0]<h+2: continue
        if near is not None:
            u=M[:,:2]@(np.array(near)*r)+M[:,2]-np.array([w/2,h/2]); x0,y0=max(int(u[0])-6,0),max(int(u[1])-6,0); q=q[y0:y0+h+13,x0:x0+w+13]; v=v[y0:y0+h+13,x0:x0+w+13]
            if q.shape[0]<h or q.shape[1]<w: continue
        I=cv2.integral(v); ok=(I[h:,w:]-I[:-h,w:]-I[h:,:-w]+I[:-h,:-w])>=w*h*.9995
        if not ok.any(): continue
        fb,pb=feat(q,sg)
        if pol: fb=fb*(pb[...,None]==-pol)
        z=cv2.matchTemplate(fb,fa,cv2.TM_CCORR_NORMED); z[~ok[:z.shape[0],:z.shape[1]]]=-1
        for _ in range(1 if near is not None else 2):
            y,x=np.unravel_index(z.argmax(),z.shape)
            if z[y,x]<=0: break
            p=lib.inv(M); u=p[:,:2]@np.array([x+x0+w/2,y+y0+h/2])+p[:,2]; R.append((float(z[y,x]),rot%360,s,float(u[0]/r),float(u[1]/r))); z[max(y-12,0):y+12,max(x-12,0):x+12]=-1
    R.sort(reverse=True); O=[]
    for q in R:
        if all(min(abs(q[1]-p[1]),360-abs(q[1]-p[1]))>12 or np.hypot(q[3]-p[3],q[4]-p[4])*q[2]>150 or abs(np.log(q[2]/p[2]))>.3 for p in O): O.append(q)
        if len(O)>=keep: break
    return O
def search(A,n,rots=range(0,360,6),smax=.85,smin=0.,pol=0,top=4,sg=(2.2,4.),mask=None):
    """A: what is on the screen (display values). returns the best [(score,rot in degrees,scale,sx,sy)]; source point (sx,sy) sits at the centre of the screen"""
    hh,ww=lib.full(n).shape[:2]; S=[]; s=smax
    while s>=max(smin,min(lib.W/ww,lib.H/hh)*.95,.05): S.append(s); s/=1.13
    C=scan(A,n,[(r,s,None) for s in S for r in rots],20,(sg[0]*.62,sg[1]*.62),pol,mask,top*3); O=[]
    for c in C:
        T=sorted((c[1]+d,min(c[2]*m,smax),(c[3],c[4])) for d in (-4,-2,0,2,4) for m in (.955,1.,1.047)); T.sort(key=lambda t:t[1]); O+=scan(A,n,T,10,sg,pol,mask,1)
    return sorted(O,reverse=True)[:top]
