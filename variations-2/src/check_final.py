"""check_final.py film.mp4: decodes the finished file completely; frames, sound level, and the distance between every cut and the swell of the music"""
import sys,subprocess,re,numpy as np,film as m
from scipy.signal import stft
v=sys.argv[1]; p=subprocess.run(['ffmpeg','-v','error','-i',v,'-map','0:v','-vf','scale=96:48,format=gray','-f','rawvideo','-'],capture_output=True); x=np.frombuffer(p.stdout,np.uint8).reshape(-1,48,96).astype(np.float32); print('decoding errors:',p.stderr.decode().strip() or 'none','| pictures',len(x),'of',m.CR)
d=np.abs(np.diff(x,axis=0)).mean((1,2)); c=[m.span(i)[0] for i in range(1,len(m.SHOTS))]; print('cuts found at the right picture:',sum(d[f-1]==d[max(0,f-6):f+5].max() for f in c),'of',len(c))
q=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',v,'-map','0:a','-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr; print('loudness',re.findall(r'I:\s+(-[\d.]+ LUFS)',q)[-1],'| range',re.findall(r'LRA:\s+([\d.]+ LU)',q)[-1],'| peak',re.findall(r'Peak:\s+(-?[\d.]+ dBFS)',q)[-1])
SR=22050; a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',v,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); print('sound %.2f s, picture %.2f s'%(len(a)/SR,len(x)/24)); f,t,Z=stft(a,SR,nperseg=4096,noverlap=4096-256); M=np.abs(Z)[(f>40)&(f<700)]; F=np.maximum(np.diff(np.log(M+1e-4),axis=1),0).mean(0); F=np.convolve(F,np.ones(5)/5,'same'); T=t[1:]; o=[]
for i in range(1,len(m.SHOTS)):
    k=m.SHOTS[i][3]
    if k==int(k): s=m.span(i)[0]/24; w=(T>s-.35)&(T<s+.35); o.append((T[np.argmax(F*w)]-s)*1000)
print('swell after the cut, ms: median %.0f, from %.0f to %.0f (%d cuts)'%(np.median(o),min(o),max(o),len(o)))
