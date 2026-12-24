"""Download every original from NASA's public image library, and cut the film clips. Needs ffmpeg."""
import json,os,subprocess,urllib.request,urllib.parse,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); B='https://images-assets.nasa.gov/'
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'generic-client/1.0'}),timeout=300).read()
def q(u): return urllib.parse.quote(u.replace('http://','https://'),safe=':/~')
def still(a):
    n,s=a; o=f'img/{n}.png'
    if os.path.exists(o): return
    c=[u for u in json.loads(get(B+'image/'+urllib.parse.quote(s['nasa_id'])+'/collection.json')) if u.lower().endswith(('.jpg','.jpeg','.png'))]; im=None; big=s.get('size')=='large'
    for k in (('~large','~orig','~medium','') if big else ('~orig','~large','~medium','')):
        u=next((x for x in c if k in x),None)
        if u: im=cv2.imdecode(np.frombuffer(get(q(u)),np.uint8),1)
        if im is not None: break
    k=min(1,(3000 if big else 3400)/min(im.shape[:2]))
    if k<1: im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    cv2.imwrite(o,im[:8000,:8000]); print(n,im.shape[:2],flush=True)
for d in ('img','vid','clip/sun1','clip/sun2','clip/boil','build','out','qc','sh'): os.makedirs(d,exist_ok=True)
with ThreadPoolExecutor(4) as p: list(p.map(still,json.load(open('src/sources.json')).items()))
for k,i,ss,n in (('sun1','GSFC_20141222_SDO_m11721_Lights','36.2',60),('sun2','GSFC_20150630_SDO_m11908_ArchingEruption','38',60),('boil','fbce_sample1080p','1.6',70)):
    if not os.path.exists(f'vid/{k}.mp4'): open(f'vid/{k}.mp4','wb').write(get(B+f'video/{i}/{i}~large.mp4'))
    subprocess.run(['ffmpeg','-v','error','-y','-ss',ss,'-i',f'vid/{k}.mp4','-frames:v',str(n),*([] if k=='boil' else ['-r','24']),f'clip/{k}/%03d.png'],check=True)
