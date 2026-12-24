"""Chapter 1. One line through eight photographs.
Each trunk is traced in the real picture (cheapest path along the ridge between a few waypoints); the pictures are then
rotated, scaled and joined where trunk meets trunk. Nothing is painted: the only blending is at the joins."""
import cv2,numpy as np,json,heapq,sys,os
from numba import njit
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
# name, scale (world px per source px), ridge sign (+1 bright, -1 dark), waypoints (fractions), crop box to ignore instrument text
CH=[('bolt_purple',2.45,1,[(.572,.0),(.52,.27),(.555,.45),(.56,.62),(.58,.83)]),
    ('powell1',1.12,-1,[(.722,.215),(.72,.262),(.665,.29),(.712,.335),(.69,.40),(.66,.44),(.633,.465),(.67,.50),(.66,.57),(.64,.63),(.665,.70),(.655,.775),(.70,.80),(.68,.838),(.735,.88)]),
    ('delta2',.80,1,[(.075,.412),(.14,.372),(.25,.378),(.40,.42),(.50,.475),(.565,.55),(.578,.66),(.57,.78),(.563,.90)]),
    ('lena',.86,-1,[(.725,.955),(.655,.86),(.565,.77),(.545,.70),(.52,.62),(.465,.50),(.43,.34),(.385,.13)]),
    ('dendr',1.58,1,[(.845,.345),(.72,.317),(.652,.29),(.612,.235),(.50,.25),(.38,.275),(.25,.282),(.19,.32),(.14,.39),(.045,.418)]),
    ('spid_blue',1.42,-1,[(.64,.52),(.52,.61),(.40,.70),(.24,.70),(.13,.735),(.04,.775)]),
    ('cells_red',1.36,1,[(.925,.27),(.885,.33),(.845,.42),(.772,.525),(.715,.64),(.61,.735),(.545,.79),(.505,.86),(.52,.955)]),
    ('treeP',.63,-1,[(.565,.055),(.555,.15),(.50,.28),(.475,.40),(.56,.47),(.70,.55),(.765,.61),(.735,.71),(.60,.83),(.565,.88),(.62,.955)]),
    ('tendril',.80,-1,[(.20,.80),(.30,.70),(.42,.585),(.55,.46),(.70,.365),(.84,.315),(.90,.29),(.86,.268),(.79,.275),(.77,.30)])]
@njit(cache=True)
def dijk(c,sy,sx,ty,tx):
    h,w=c.shape; D=np.full((h,w),1e18); pr=np.full((h,w),-1,np.int64); D[sy,sx]=0.; q=[(0.,sy*w+sx)]
    while q:
        d,i=heapq.heappop(q); y,x=i//w,i%w
        if d>D[y,x]: continue
        if y==ty and x==tx: break
        for a in range(-1,2):
            for b in range(-1,2):
                v,u=y+a,x+b
                if (a or b) and 0<=v<h and 0<=u<w:
                    e=d+(c[y,x]+c[v,u])*.5*(1.41421 if a and b else 1.)
                    if e<D[v,u]: D[v,u]=e; pr[v,u]=i; heapq.heappush(q,(e,v*w+u))
    o=[ty*w+tx]
    while o[-1]!=sy*w+sx: o.append(pr[o[-1]//w,o[-1]%w])
    return np.array(o[::-1])
def trace(n,sg,wp,im):
    h,w=im.shape[:2]; k=1000/max(h,w); s=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA).astype(np.float32)
    g=s.mean(2) if n!='cells_red' else s[...,2]-.5*s[...,0]; r=sg*(cv2.GaussianBlur(g,(0,0),1.6)-cv2.GaussianBlur(g,(0,0),14)); r/=r.std(); c=.08+1/(1+np.exp(2.2*(r-.7))); c=c.astype(np.float64); H,W=c.shape; o=[]
    for a,b in zip(wp,wp[1:]):
        p=dijk(c,min(int(a[1]*H),H-1),min(int(a[0]*W),W-1),min(int(b[1]*H),H-1),min(int(b[0]*W),W-1)); o+=[(i%W/k,i//W/k) for i in p[:-1]]
    o.append((wp[-1][0]*w,wp[-1][1]*h)); o=np.array(o,float); q=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(o,axis=0).T))]); t=np.arange(0,q[-1],6); return np.stack([np.interp(t,q,o[:,0]),np.interp(t,q,o[:,1])],1)
WX=2700; X0=1350.
def build():
    y=300.; x=X0; M=[]; paths=[]; J=[]
    for n,s,sg,wp in CH:
        im=cv2.imread(P+f'img/{n}.png'); p=trace(n,sg,wp,im); d=p[-1]-p[0] if n!='tendril' else p[int(len(p)*.8)]-p[0]
        a=np.arctan2(d[0],d[1]) if n not in ('bolt_purple','treeP') else 0.          # turn so that the trunk runs down the strip
        R=s*np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); t=np.array([x,y])-R@p[0]; w=(R@p.T).T+t; M.append((n,np.hstack([R,t[:,None]]),float(np.rad2deg(a)))); paths.append(w); x,y=w[-1]; J.append((x,y)); print(n,'rot %.0f'%np.rad2deg(a),'len',len(p)*6*s//1,'end',x//1,y//1,flush=True)
    return M,paths,J
def pyr(a,n):
    g=[a]
    for _ in range(n): g.append(cv2.pyrDown(g[-1]))
    return [g[i]-cv2.pyrUp(g[i+1],dstsize=(g[i].shape[1],g[i].shape[0])) for i in range(n)]+[g[n]],g
def blend(A,B,m,n=7):      # Burt-Adelson: fine detail changes over a few pixels, colour over hundreds
    la,_=pyr(A,n); lb,_=pyr(B,n); _,gm=pyr(m,n); o=None
    for a,b,q in list(zip(la,lb,gm))[::-1]:
        L=a*(1-q[...,None])+b*q[...,None]; o=L if o is None else cv2.pyrUp(o,dstsize=(L.shape[1],L.shape[0]))+L
    return o
def warp(n,M,y0,y1):
    im=cv2.imread(P+f'img/{n}.png')
    h,w=im.shape[:2]; mk=np.full((h,w),255,np.uint8)
    if n=='bolt_purple': mk[int(.955*h):]=0
    s=np.hypot(M[0,0],M[1,0])
    if s<.7: im=cv2.GaussianBlur(im,(0,0),.42/s)
    T=M.copy(); T[1,2]-=y0; return cv2.warpAffine(im,T,(WX,y1-y0),flags=cv2.INTER_CUBIC).astype(np.float32),cv2.warpAffine(mk,T,(WX,y1-y0),flags=cv2.INTER_LINEAR)
def compose():
    M,paths,J=build(); HT=int(J[-1][1]+1500); ends=[0]+[int(j[1]) for j in J[:-1]]+[HT]; O=np.zeros((HT,WX,3),np.float32); V=520
    for i,(n,m,_) in enumerate(M):
        y0=max(ends[i]-V,0); y1=min(ends[i+1]+V,HT); I,k=warp(n,m,y0,y1); k=cv2.erode(k,np.ones((9,9)))>200
        if i==0: O[y0:y1]=I*k[...,None]; prevk=k; continue
        z=ends[i]; a=z-V; b=min(z+V,y1); A=O[a:b].copy(); B=I[:b-a].copy(); kb=k[:b-a]; ka=(A.sum(2)>0); B[~kb]=A[~kb]; A[~ka]=B[~ka]
        yy=np.arange(a,b)[:,None]; xx=np.arange(WX)[None]; jx=J[i-1][0]
        # the seam follows the trunk: close to the line the next picture starts a little earlier
        rg=np.random.default_rng(i); nz=sum(rg.uniform(.6,1)*np.cos(xx/l+rg.uniform(0,6.3)) for l in (310.,140.,71.,37.)); q=(yy-z+46*nz*(1-np.exp(-((xx-jx)/160.)**2))); mask=((q>0)|(~ka))&kb; mask=mask.astype(np.float32); C=blend(A,B,mask); C[~(ka|kb)]=0
        O[a:b]=np.clip(C,0,255); O[b:y1]=I[b-y0:]*k[b-y0:,...,None]
    v=(O.sum(2)>0).astype(np.uint8); v=cv2.morphologyEx(v,cv2.MORPH_CLOSE,np.ones((15,15))); v[:,[0,-1]]=v[:,[1,-2]]; d=cv2.distanceTransform(cv2.copyMakeBorder(v,0,0,200,200,cv2.BORDER_REPLICATE),cv2.DIST_L2,5)[:,200:-200]; t=np.clip(d/170,0,1); O=O*(t*t*(3-2*t))[...,None]      # the outer edges fade to black
    vl=np.zeros((HT//8+1,2)); r=d[::8]>60
    for i in range(len(r)): c=int(np.clip(np.interp(i*8,np.concatenate(paths)[:,1],np.concatenate(paths)[:,0]),0,WX-1)); q=np.flatnonzero(~r[i]); a=q[q<c]; b=q[q>c]; vl[i]=(a[-1] if len(a) else -400,b[0] if len(b) else WX+400)
    np.save(P+'build/valid.npy',vl); return np.clip(O,0,255).astype(np.uint8),M,paths,J
if __name__=='__main__':
    O,M,paths,J=compose(); cv2.imwrite(P+'build/strip.png',O,[cv2.IMWRITE_PNG_COMPRESSION,1]); np.savez(P+'build/strip.npz',*paths); json.dump({'M':[(n,m.tolist(),a) for n,m,a in M],'J':J},open(P+'build/strip.json','w'))
    v=O.copy(); [cv2.polylines(v,[p.astype(np.int32).reshape(-1,1,2)],False,(0,255,255),5) for p in paths] if len(sys.argv)>1 else 0
    k=.17; v=cv2.resize(v,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); h=v.shape[0]; c=int(np.ceil(h/3)); v=np.vstack([v,np.zeros((c*3-h,*v.shape[1:]),np.uint8)]); cv2.imwrite(P+'sh/strip.png',np.hstack([np.hstack([v[i*c:(i+1)*c],np.full((c,12,3),255,np.uint8)]) for i in range(3)])); print(O.shape)
