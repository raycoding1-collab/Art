"""Download every original from NASA's public image library (about 1 GB of traffic). Needs ffmpeg."""
import json,os,subprocess,urllib.request,urllib.parse,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy.io import wavfile
os.chdir(os.path.dirname(os.path.abspath(__file__)))
B='https://images-assets.nasa.gov/'
def get(u,rng=None):
    h={'User-Agent':'generic-client/1.0'}
    if rng: h['Range']=rng
    return urllib.request.urlopen(urllib.request.Request(u,headers=h),timeout=300).read()
def q(u): return urllib.parse.quote(u.replace('http://','https://'),safe=':/~')
def dec(u): return cv2.imdecode(np.frombuffer(get(q(u)),np.uint8),1)
def still(a):
    n,s=a; o=f'img/{n}.png'
    if os.path.exists(o): return
    c=[u for u in json.loads(get(B+'image/'+urllib.parse.quote(s['nasa_id'])+'/collection.json')) if u.lower().endswith(('.jpg','.jpeg','.png'))]
    u=next((x for k in ('~large','~orig','~medium') for x in c if k in x),c[0]); im=dec(u)
    if min(im.shape[:2])<1500:
        u2=next((x for x in c if '~orig' in x),None)
        if u2 and u2!=u:
            j=dec(u2); im=im if j is None else j
    k=min(1,3000/min(im.shape[:2]))
    if k<1: im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    cv2.imwrite(o,im); print(n,im.shape[:2])
for d in ('img','vid','clip/sun','clip/chute'): os.makedirs(d,exist_ok=True)
with ThreadPoolExecutor(4) as p: list(p.map(still,json.load(open('sources.json')).items()))
open('img/marble_o.jpg','wb').write(get(B+'image/PIA18033/PIA18033~orig.jpg'))
V={'sun':('GSFC_20160212_SDO_m12144_Year6','bytes=0-52000000'),'percy':('JPL-20210222-M2020f-0001-Perseverance Rover\u2019s Descent and Touchdown on Mars',None),'satv':('Ultimate Saturn V Launch w Enhanced Sound',None)}
for k,(i,r) in V.items():
    if not os.path.exists(f'vid/{k}.mp4'): open(f'vid/{k}.mp4','wb').write(get(B+'video/'+urllib.parse.quote(i)+'/'+urllib.parse.quote(i+'~large.mp4'),r))
ff=lambda *a: subprocess.run(['ffmpeg','-v','error','-y',*a],check=True)
ff('-ss','20','-i','vid/sun.mp4','-t','3','-vf','fps=24','clip/sun/%03d.png')
ff('-ss','16.2','-i','vid/percy.mp4','-t','2.6','-vf','crop=956:764:0:142,fps=30','clip/chute/%03d.png')
ff('-i','vid/satv.mp4','-vn','-ar','48000','-ac','2','vid/satv_full.wav')
sr,x=wavfile.read('vid/satv_full.wav'); wavfile.write('vid/satv_roar.wav',sr,x[133*sr:137*sr])
