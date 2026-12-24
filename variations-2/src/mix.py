"""The sound: Johan B. Monell's "History" as it is, with real recordings around it: whales and water under the sea, wind above the clouds, nothing but music in space.
Every natural sound starts half a second before its picture."""
import subprocess,numpy as np,film as m
from scipy.signal import stft,istft,butter,sosfiltfilt,fftconvolve
from scipy.ndimage import uniform_filter
SR=48000; N=round(m.CR/m.FPS*SR); rng=np.random.default_rng(5)
def load(f,ch=1): x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{m.P}/snd/{f}','-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(np.float64); return x.reshape(-1,ch) if ch>1 else x
def band(x,lo,hi): return sosfiltfilt(butter(3,[lo,hi],'band',fs=SR,output='sos'),x)
def clean(x):
    """takes the steady hiss of the hydrophone down, leaves the voice"""
    f,t,Z=stft(x,SR,nperseg=4096,noverlap=3072); M=np.abs(Z); n=np.median(M,1,keepdims=True); g=np.clip(1-(1.9*n/(uniform_filter(M,(3,3))+1e-12))**2,.03,1); return istft(Z*uniform_filter(g,(3,3)),SR,nperseg=4096,noverlap=3072)[1][:len(x)]
def room(sec,seed):
    r=np.random.default_rng(seed); n=int(sec*SR); t=np.arange(n)/SR; w=np.stack([band(r.standard_normal(n),60,2600) for _ in range(2)],1)*10**(-3*t/sec)[:,None]; w*=np.clip(t/.05,0,1)[:,None]; return w/np.sqrt((w**2).sum(0))
FAR=room(6.0,3)
def put(M,x,t,g=1.):
    i=int(round(t*SR)); a=max(i,0); b=min(i+len(x),len(M)); M[a:b]+=x[a-i:b-i]*g
def env(n,i,o): t=np.arange(n)/SR; return np.clip(t/i,0,1)**2*np.clip((n/SR-t)/o,0,1)**2
src={f:clean(load(f+'.mp3')) for f in ('moo','whup','momcalf','quiet')}
def call(M,f,a,b,t,db,pan=0.,lo=70,hi=1800,wet=1.0):
    x=band(src[f][int(a*SR):int(b*SR)],lo,hi); x=x*env(len(x),.12,.25); x/=np.sqrt(np.mean(x**2))*3.2; d=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*.55; w=np.stack([fftconvolve(x,FAR[:,c]) for c in (0,1)],1)*wet; d=np.concatenate([d,np.zeros((len(w)-len(d),2))]); put(M,d+w,t,10**(db/20))
def bed(M,x,t0,t1,db,lo,hi,fi=.6,fo=1.2):
    """a steady sound as wide stereo: two different stretches of the same recording, left and right"""
    n=int((t1-t0)*SR); y=band(x,lo,hi); y=np.clip(y,-6*y.std(),6*y.std()); k=int(1.0*SR); q=y.copy(); q[:k]=y[:k]*np.linspace(0,1,k)**.5+y[-k:]*np.linspace(1,0,k)**.5; q=q[:-k]; r=np.tile(q,int(np.ceil(n/len(q)))+2); L=r[:n]; R=r[len(q)//2:len(q)//2+n]; z=np.stack([L,R],1); z=z/np.sqrt(np.mean(z**2)); put(M,z*env(n,fi,fo)[:,None],t0,10**(db/20))
W=np.zeros((N,2)); T=lambda f:f/m.FPS
raw=load('quiet.mp3'); rough=load('momcalf.mp3'); wind=load('wind_light.mp3')
SEA={'ember':-37,'fireworks':-41,'colony':-41,'bell':-41,'whips':-41,'arms':-42,'coral':-42,'lantern':-42,'star':-42,'ripples':-42,'last':-37}
for i,s in enumerate(m.SHOTS):
    a,b=m.span(i)
    if s[0] in SEA: bed(W,rough[int(25*SR):],0 if i==0 else T(a)-.5,T(b)+.4 if s[0]!='last' else T(m.CR)-.2,SEA[s[0]],45,420,3.5 if i==0 else .6,.8 if s[0]!='last' else 9)
    if s[0] in ('sea','sun'): bed(W,wind,T(a)-.6,T(b)+.4,-37,90,1500,.9,1.0)
C=[('moo',.45,1.9,1.4,-23,-.35),('momcalf',5.2,8.0,7.6,-27,.5),('whup',.3,2.0,T(m.F(2))+1.6,-27,.3),('momcalf',13.4,15.6,T(m.F(6))-1.2,-26,-.4),('moo',24.7,26.3,T(m.F(9.5))-.7,-26,.3),('momcalf',19.8,21.0,T(m.F(19))-.6,-27,.2),
   ('moo',.45,1.9,T(m.F(40))+3.0,-23,.35),('momcalf',5.2,8.0,T(m.END)-1.6,-25,-.4),('moo',24.7,26.3,T(m.END)+5.5,-25,.1)]
for c in C: call(W,*c)
mus=load('history.wav',2); k=int(m.MUSIC*SR); MU=np.zeros((N,2)); n=min(len(mus),N-k); MU[k:k+n]=mus[:n]
M=MU*10**(-1/20)+W; e=np.ones(N); f=int(1.5*SR); e[-f:]=np.linspace(1,0,f)**2; M*=e[:,None]
def save(x,o): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',o],input=x.astype(np.float32).tobytes(),check=True)
save(M,m.P+'/out/raw.wav'); save(W,m.P+'/out/nature.wav')
