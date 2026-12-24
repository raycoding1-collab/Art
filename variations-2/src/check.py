"""check.py: looks at every finished picture. Flashes (after WCAG 2.3.1), lengths, repeated or stuck pictures, black pictures, and how the cuts sit on the music."""
import numpy as np,cv2,glob,film as m
F=[np.load(p) for p in sorted(glob.glob(m.P+'/qc/small/*.npy'))]; n=[len(f) for f in F]; A=np.concatenate(F); print('pictures',len(A),'expected',m.CR,'| shots',len(F)-1)
D=np.array([0]+[np.abs(A[i].astype(int)-A[i-1]).mean() for i in range(1,len(A))]); cut=np.cumsum(n)[:-1]; ex=[m.span(i)[1] for i in range(len(m.SHOTS))]; print('cuts where they should be:',list(cut)==ex)
i=0
for k,f in enumerate(F[:-1]):
    d=D[i+1:i+n[k]]; g=np.array([cv2.GaussianBlur(cv2.cvtColor(x,cv2.COLOR_RGB2GRAY).astype(np.float32),(0,0),2) for x in f]); q=np.abs(np.diff(g,axis=0)).mean((1,2)); md=np.median(q); print(f'{k:2d} {m.SHOTS[k][0]:10s} {n[k]:4d} light {g.mean():5.1f} motion {md:.2f} stuck {int((q<md*.12).sum()) if md>.05 else "-"} jumps {[int(j) for j in np.where(q>md*4+.6)[0]][:6]}'); i+=n[k]
def net(Y,lim):
    N=len(Y); ext=Y[0].copy(); d=np.zeros(Y[0].shape,int); U=np.zeros(Y.shape,np.float32)
    for i in range(1,N):
        y=Y[i]
        for q in (1,-1): go=(q*(y-ext)>=.10)&(np.minimum(y,ext)<.80)&(d!=q); U[i][go]=q; d[go]=q; ext[go]=y[go]
        ext=np.where(d==1,np.maximum(ext,y),np.where(d==-1,np.minimum(ext,y),ext))
    S=U.copy(); S[1:]+=U[:-1]; S[2:]+=U[:-2]; S=np.clip(S,-1,1); best=(0,0); 
    for w in (32,48,96):
        h=w//2; W=np.array([cv2.boxFilter(a,-1,(w,h),borderType=cv2.BORDER_REPLICATE)[h//2:48-h//2+1:3,w//2:96-w//2+1:4] for a in S]); last=np.zeros(W.shape[1:]); E=np.zeros(W.shape,int)
        for i in range(N):
            for q in (1,-1): go=(q*W[i]>=.25)&(last!=q); E[i][go]=1; last[go]=q
        c=np.cumsum(np.concatenate([np.zeros((1,)+E.shape[1:],int),E]),0); T=np.array([(c[min(i+24,N)]-c[i]).max() for i in range(N)]); best=max(best,(int(T.max()),int(T.argmax())))
    return best
B=np.array([cv2.resize(f,(96,48),interpolation=cv2.INTER_AREA) for f in A]).astype(np.float32)/255; L=np.where(B<=.04045,B/12.92,((B+.055)/1.055)**2.4); s=L.sum(3)+1e-6; R=np.minimum(np.maximum((L[...,0]-L[...,1]-L[...,2])*320,0)*(L[...,0]/s>=.8)/200,1)
for nm,X in (('flashes, general',L@np.float32([.2126,.7152,.0722])),('flashes, red',R)): b=net(X,6); print(nm,': at most',b[0],'opposing changes in one second (limit 6), at second',b[1]//24)
