"""Chapter 2. Logarithmic-spiral fit: the two-dimensional Fourier transform in (angle, log radius) that astronomers use to measure
galaxy arms. Gives the pitch, the handedness and the phase of the arms, so different spirals can be laid exactly over one another."""
import cv2,numpy as np,json,sys,os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
# name: centre x,y (fractions), inner and outer radius of the arms (fraction of the shorter side)
SP={'gal1':(.488,.492,.05,.30),'gal108':(.51,.495,.09,.48),'gal18':(.495,.497,.05,.30),'gal22':(.50,.505,.05,.32),'m51core':(.507,.349,.09,.62),'m51red':(.507,.349,.10,.62),
'galgrn':(.503,.505,.07,.36),'twin':(.752,.462,.05,.27),'storm42':(.545,.445,.05,.30),'typh43':(.505,.455,.06,.42),'typh48':(.735,.457,.06,.36),'xtal_spiral':(.612,.525,.08,.45),
'gal40':(.415,.445,.08,.40),'eddyblue':(.475,.505,.08,.28),'galbar':(.505,.43,.12,.55),'hur1':(.52,.535,.10,.44),'galred':(.503,.505,.07,.36)}
def fit(n,show=False):
    im=cv2.imread(P+f'img/{n}.png'); h,w=im.shape[:2]; x,y,r0,r1=SP[n]; s=min(h,w); R,T=256,512
    rho=np.linspace(np.log(r0*s),np.log(r1*s),R)[:,None]; th=np.linspace(-np.pi,np.pi,T,endpoint=False)[None]
    k=max(1,int(r1*s/700)); g=cv2.resize(im,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA).astype(np.float32).mean(2); X=(x*w+np.exp(rho)*np.cos(th))/k; Y=(y*h+np.exp(rho)*np.sin(th))/k
    p=cv2.remap(g,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); p=cv2.GaussianBlur(p,(0,0),2.5); p-=p.mean(1,keepdims=True); p/=p.std(1,keepdims=True)+3; wd=np.hanning(R)[:,None]; o=[]
    for m in (1,2,3,4):
        F=(p*wd*np.exp(-1j*m*th)).mean(1); q=np.arange(-28,28.1,.25); A=(F[None]*np.exp(-1j*q[:,None]*rho.T)).mean(1); i=np.abs(A).argmax(); o.append((float(np.abs(A[i])),m,float(q[i]),float(np.angle(A[i]))))
    return o
if __name__=='__main__':
    out={}
    for n in SP:
        if not os.path.exists(P+f'img/{n}.png'): print('missing',n); continue
        o=fit(n); out[n]=o; b=max(o[:2]); m,p=b[1],b[2]; print(f"{n:12s}",' '.join(f'm{a[1]}:{a[0]:.3f} p{a[2]:+.1f}' for a in o),'| hand','S'if p*m>0 else 'Z','pitch %.0f deg'%np.rad2deg(np.arctan2(m,abs(p))))
    json.dump(out,open(P+'build/spiral.json','w'))
def arms(n,m,sign,lo=2.5,hi=20):
    im=cv2.imread(P+f'img/{n}.png'); h,w=im.shape[:2]; x,y,r0,r1=SP[n]; s=min(h,w); R,T=256,512
    rho=np.linspace(np.log(r0*s),np.log(r1*s),R)[:,None]; th=np.linspace(-np.pi,np.pi,T,endpoint=False)[None]; k=max(1,int(r1*s/700)); g=cv2.resize(im,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA).astype(np.float32).mean(2)
    p=cv2.remap(g,((x*w+np.exp(rho)*np.cos(th))/k).astype(np.float32),((y*h+np.exp(rho)*np.sin(th))/k).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); p=cv2.GaussianBlur(p,(0,0),2.5); p-=p.mean(1,keepdims=True); p/=p.std(1,keepdims=True)+3
    F=(p*np.hanning(R)[:,None]*np.exp(-1j*m*th)).mean(1); q=sign*np.arange(lo,hi,.1); A=(F[None]*np.exp(-1j*q[:,None]*rho.T)).mean(1); i=np.abs(A).argmax(); return m,float(q[i]),float(np.angle(A[i])),float(np.abs(A[i]))
