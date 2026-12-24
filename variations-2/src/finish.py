"""finish.py: joins the shots, sets the loudness to -14 LUFS and writes the full-quality film and the smaller copy for the repository"""
import subprocess,re,sys,film as m
O=m.P+'/out'; N=len(m.SHOTS)+1; open(O+'/list.txt','w').write(''.join(f"file 'shots/{i:02d}.mkv'\n" for i in range(N)))
r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',O+'/raw.wav','-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr; I=float(re.findall(r'I:\s+(-[\d.]+) LUFS',r)[-1]); pk=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1]); g=-14-I; assert pk+g<-1,(pk,g); print('loudness',I,'gain %.2f dB'%g,'peak after %.1f dBTP'%(pk+g))
inp=['-f','concat','-safe','0','-i',O+'/list.txt','-i',O+'/raw.wav']; tag=['-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart','-metadata','title=Variations','-metadata','comment=Real footage only. Credits at the end of the film and in the README.']
def run(*a): subprocess.run(['ffmpeg','-v','error','-y',*a],check=True)
if 'full' in sys.argv: run(*inp,'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','19','-maxrate','10M','-bufsize','20M','-tune','film','-profile:v','high',*tag,'-af',f'volume={g:.3f}dB','-c:a','aac','-b:a','320k',O+'/variations-2.mp4')
if 'small' in sys.argv:
    rate=f'{int(93e6*8/(m.CR/m.FPS)/1000-200)}k'
    for p in ('1','2'): run(*inp,'-map','0:v',*(['-map','1:a'] if p=='2' else []),'-c:v','libx264','-preset','slow' if p=='2' else 'medium','-tune','film','-b:v',rate,'-pass',p,'-passlogfile',O+'/x',*tag,*(['-af',f'volume={g:.3f}dB','-c:a','aac','-b:a','192k',m.P+'/variations-2.mp4'] if p=='2' else ['-an','-f','null','-']))
