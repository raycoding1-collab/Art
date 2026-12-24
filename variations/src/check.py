"""checks on the finished frames: flashes (WCAG 2.3.1), cuts against the sound, jumps"""
import numpy as np,glob,cv2,sys,os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; F=np.concatenate([np.load(p) for p in sorted(glob.glob(P+'qc/t*.npy'))]); n=len(F)
B=np.array([cv2.resize(f,(54,96),interpolation=cv2.INTER_AREA) for f in F]).astype(np.float32)/255; L=np.where(B<=.04045,B/12.92,((B+.055)/1.055)**2.4); Y=L@np.float32([.0722,.7152,.2126])
def tr(Y):
    ext=Y[0].copy(); d=np.zeros(Y[0].shape,int); T=np.zeros(Y.shape,bool)
    for i in range(1,len(Y)):
        y=Y[i]
        for s in (1,-1): go=(s*(y-ext)>=.10)&(np.minimum(y,ext)<.80)&(d!=s); T[i]|=go; d[go]=s; ext[go]=y[go]
        ext=np.where(d==1,np.maximum(ext,y),np.where(d==-1,np.minimum(ext,y),ext))
    return T
def red(L):          # saturated red share R/(R+G+B)>=.8 and swing (R-G-B)*320 > 20
    s=L.sum(3)+1e-6; v=np.maximum((L[...,2]-L[...,1]-L[...,0])*320,0); return v*(L[...,2]/s>=.8)
def win(T): c=np.cumsum(np.concatenate([np.zeros((1,)+T.shape[1:],int),T]),0); return np.array([c[min(i+24,len(T))]-c[i] for i in range(len(T))])
for nm,T in (('general',tr(Y)),('red',tr(np.minimum(red(L)/200,1)))):
    b=(win(T)>6).mean((1,2)); print(nm,'flash: worst share of screen with more than 3 flashes in a second %.1f%% at %d'%(b.max()*100,b.argmax()),'| over 5%:',[(a*48,round(float(b[a*48:a*48+48].max())*100)) for a in range(n//48+1) if len(b[a*48:a*48+48]) and b[a*48:a*48+48].max()>.05])
m=Y.mean((1,2)); print('frames',n,'mean light: lowest %.3f highest %.3f; biggest jump %.2f at %d'%(m.min(),m.max(),np.abs(np.diff(m)).max(),np.abs(np.diff(m)).argmax()+1))
c=(B.max(3)>=.985).mean((1,2)); print('over 12% burnt out:',[(a*24,round(float(c[a*24:a*24+24].max())*100)) for a in range(n//24) if c[a*24:a*24+24].max()>.12])
k=(B.max(3)<.03).mean((1,2)); print('over 30% black:',[(a*24,round(float(k[a*24:a*24+24].max())*100)) for a in range(n//24) if k[a*24:a*24+24].max()>.30])
d=np.abs(np.diff(B,axis=0)).mean((1,2,3))*255; med=np.array([np.median(d[max(0,i-4):i+5]) for i in range(len(d))]); cut=[i+1 for i in range(len(d)) if d[i]>7 and d[i]>4*med[i]+2]; print('hard cuts seen',len(cut),cut)
