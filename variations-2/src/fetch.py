"""fetch.py [folder]: downloads all film clips and sounds into clips/ and snd/ (about 2.6 GB). Orbit pieces are copied out of NASA's 4K originals without re-encoding."""
import json,os,sys,subprocess,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O=sys.argv[1] if len(sys.argv)>1 else P; D=json.load(open(P+'/src/sources.json')); q=lambda s:urllib.parse.quote(s,safe=':/%')
def load(u,o):
    if os.path.exists(o): return
    r=urllib.request.urlopen(urllib.request.Request(q(u),headers={'User-Agent':'VariationsFilm/2.0'}),timeout=300)
    with open(o+'.part','wb') as f:
        while b:=r.read(1<<20): f.write(b)
    os.replace(o+'.part',o)
def clip(c):
    o=f"{O}/clips/{c['file']}"
    if 'url' in c: load(c['url'],o)
    elif not os.path.exists(o):
        e=dict(os.environ); e['http_proxy']=e.get('HTTPS_PROXY',e.get('http_proxy','')); ca=['-ca_file',e['SSL_CERT_FILE']] if e.get('SSL_CERT_FILE') else []; i=q(c['nasa'])
        subprocess.run(['ffmpeg','-v','error','-y']+ca+['-ss',str(c['start']),'-i',f'https://images-assets.nasa.gov/video/{i}/{i}~orig.mp4','-t',str(c['dur']),'-an','-c','copy',o],check=True,env=e)
    return c['file'],os.path.getsize(o)
if __name__=='__main__':
    for d in ('clips','snd'): os.makedirs(f'{O}/{d}',exist_ok=True)
    with ThreadPoolExecutor(5) as p:
        for r in p.map(clip,D['clips'].values()): print(*r,flush=True)
        for n in p.map(lambda k:(load(D['sounds'][k]['url'],f'{O}/snd/{k}'),k)[1],D['sounds']): print(n,flush=True)
