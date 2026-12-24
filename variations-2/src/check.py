"""checks on the finished frames: flashes (after WCAG 2.3.1), hard cuts, burnt-out and black areas"""
import numpy as np,cv2,glob,os,sys
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; F=np.concatenate([np.load(p) for p in sorted(glob.glob(P+(sys.argv[1] if len(sys.argv)>1 else 'qc/p*.npy')))]); B=np.array([cv2.resize(f,(54,96),interpolation=cv2.INTER_AREA) for f in F]).astype(np.float32)/255; L=np.where(B<=.04045,B/12.92,((B+.055)/1.055)**2.4); Y=L@np.float32([.0722,.7152,.2126]); s=L.sum(3)+1e-6; R=np.minimum(np.maximum((L[...,2]-L[...,1]-L[...,0])*320,0)*(L[...,2]/s>=.8)/200,1)
def net(Y):
    """share of a window (a third of the width by a third of the height, and larger) that goes up minus the share that goes down within 3 frames; a flash = net +25% followed by net -25% or the reverse"""
    n=len(Y); ext=Y[0].copy(); d=np.zeros(Y[0].shape,int); U=np.zeros(Y.shape,np.float32)
    for i in range(1,n):
        y=Y[i]
        for q in (1,-1): go=(q*(y-ext)>=.10)&(np.minimum(y,ext)<.80)&(d!=q); U[i][go]=q; d[go]=q; ext[go]=y[go]
        ext=np.where(d==1,np.maximum(ext,y),np.where(d==-1,np.minimum(ext,y),ext))
    A=U.copy(); A[1:]+=U[:-1]; A[2:]+=U[:-2]; A=np.clip(A,-1,1); w=0; best=(0,0,(0,0)); bad=[]
    for k in ((18,32),(27,48),(54,96)):
        W=np.array([cv2.boxFilter(a,-1,k,borderType=cv2.BORDER_REPLICATE)[k[1]//2:96-k[1]//2+1:4,k[0]//2:54-k[0]//2+1:4] for a in A]); n0,h,w=W.shape; last=np.zeros((h,w)); E=np.zeros(W.shape,int)
        for i in range(n0):
            for q in (1,-1): go=(q*W[i]>=.25)&(last!=q); E[i][go]=1; last[go]=q
        c=np.cumsum(np.concatenate([np.zeros((1,h,w),int),E]),0); T=np.array([(c[min(i+24,n0)]-c[i]).max() for i in range(n0)]); best=max(best,(int(T.max()),int(T.argmax()),k)); bad+=[(i*24,int(T[i*24:i*24+24].max()),k[0]) for i in range(n0//24) if T[i*24:i*24+24].max()>6]
    return best,bad
for nm,X in (('general',Y),('red',R)): b,bad=net(X); print(nm,'| most opposing changes in one second:',b,'(limit 6) | over:',bad)
m=Y.mean((1,2)); print('frames',len(F),'| mean light %.3f to %.3f'%(m.min(),m.max()))
c=(B.max(3)>=.985).mean((1,2)); k=(B.max(3)<.03).mean((1,2)); n=len(F)
print('over 12% burnt out (second, %):',[(a//24,round(float(c[a:a+24].max())*100)) for a in range(0,n,24) if c[a:a+24].max()>.12]); print('over 50% black (second, %):',[(a//24,round(float(k[a:a+24].max())*100)) for a in range(0,n,24) if k[a:a+24].max()>.50])
