"""Chapter 3. Dominant wave of a picture region: peak of the windowed 2-D Fourier transform -> wavelength, direction, phase."""
import cv2,numpy as np,json,os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
WV={'mdune4':(.1,.15,.8,.7),'mdune8':(.05,.1,.95,.9),'mdune15':(0,0,.42,.55),'mdune15b':(.45,.62,1,1),'mdune19':(.45,.2,1,.75),'namib':(.1,.55,.75,.85),'dune28':(.1,.45,.6,.95),'gwave':(.02,.18,.42,.62),
'shock_v':(.28,.45,.62,.95),'shock_c':(.4,.1,.9,.35),'shock_o':(.02,.62,.34,.98),'ring_g':(.3,.2,.9,.8),'ring_dk':(.3,.1,.9,.7),'ring_r':(.05,.05,.5,.95),'bahama':(.25,.15,.8,.85),'icefeather':(.05,.55,.5,.98),
'marsflow':(.25,.1,.7,.45),'xtal_spiral':(.02,.2,.4,.85),'trace':(.55,.2,.85,.45),'closedcell':(.1,.1,.9,.9),'rings_wide':(.2,.2,.8,.8),'rings_arc':(.2,.2,.8,.8),'intwave':(.3,.05,.6,.4),'karman':(.0,.3,.4,1),'duck':(.55,.05,1,.45),'lee54':(.46,.38,.95,.78)}
def fitw(n,lo=6,hi=90):
    im=cv2.imread(P+f'img/{n.rstrip("b") if n.endswith("15b") else n}.png'); h,w=im.shape[:2]; a,b,c,d=WV[n]; x0,y0,x1,y1=int(a*w),int(b*h),int(c*w),int(d*h); g=im[y0:y1,x0:x1].astype(np.float32).mean(2); k=max(1,max(g.shape)/900); g=cv2.resize(g,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA); g=g-cv2.GaussianBlur(g,(0,0),min(g.shape)/7); H,W=g.shape
    N=2048; F=np.fft.fftshift(np.abs(np.fft.rfft2(g*np.hanning(H)[:,None]*np.hanning(W)[None],(N,N))),0); fy=np.fft.fftshift(np.fft.fftfreq(N))[:,None]; fx=np.fft.rfftfreq(N)[None]; r=np.hypot(fx,fy); F=F*r**.5*(r>3/min(H,W))*(r<.25); i=np.unravel_index(F.argmax(),F.shape); u,v=fx[0,i[1]],fy[i[0],0]
    yy,xx=np.mgrid[0:H,0:W]; z=(g*np.hanning(H)[:,None]*np.hanning(W)[None]*np.exp(-2j*np.pi*(u*xx+v*yy))).sum(); lam=1/np.hypot(u,v)*k; ang=np.degrees(np.arctan2(v,u)); q=F.max()/np.sqrt((F**2).mean())
    return dict(lam=float(lam),ang=float(ang),ph=float(np.angle(z)),cx=x0,cy=y0,k=float(k),u=float(u/k),v=float(v/k),q=float(q),wh=(w,h))
def given(n,ang,lam):      # direction read by eye (a wake that spreads like a chevron), phase measured
    im=cv2.imread(P+f'img/{n}.png').astype(np.float32).mean(2); h,w=im.shape; a,b,c,d=WV[n]; x0,y0,x1,y1=int(a*w),int(b*h),int(c*w),int(d*h); g=im[y0:y1,x0:x1]; g=g-cv2.GaussianBlur(g,(0,0),lam*.8); u,v=np.cos(np.deg2rad(ang))/lam,np.sin(np.deg2rad(ang))/lam; yy,xx=np.mgrid[0:g.shape[0],0:g.shape[1]]; z=(g*np.exp(-2j*np.pi*(u*xx+v*yy))).sum()
    return dict(lam=float(lam),ang=float(ang),ph=float(np.angle(z)),cx=x0,cy=y0,k=1.,u=float(u),v=float(v),q=0.,wh=(w,h))
if __name__=='__main__':
    o={n:fitw(n) for n in WV}; o['lee54']=given('lee54',6,560); json.dump(o,open(P+'build/wave.json','w'))
    for n,d in o.items(): print(f"{n:12s} lam {d['lam']:.0f}px of {d['wh']}  ang {d['ang']:.0f}  q {d['q']:.0f}  waves across short side {min(d['wh'])/d['lam']:.1f}")
