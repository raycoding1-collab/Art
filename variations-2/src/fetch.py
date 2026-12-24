"""fetch.py [folder] : downloads every picture and piece of film from NASA's image library (images-assets.nasa.gov) into img/ and clip/"""
import json,os,sys,subprocess,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O=sys.argv[1] if len(sys.argv)>1 else P; A='https://images-assets.nasa.gov/'; D=json.load(open(P+'/src/sources.json')); q=lambda s:urllib.parse.quote(s,safe=':/~%')
def get(u): return urllib.request.urlopen(u,timeout=300).read()
def picture(kv):
    k,(i,_)=kv; L=[u.replace('http://','https://') for u in json.loads(get(A+f'image/{q(i)}/collection.json'))]; u=next(x for x in L if '~orig' in x and x.lower().endswith(('.jpg','.jpeg','.png','.tif','.tiff')))
    f=O+f'/img/{k}'+os.path.splitext(u)[1].lower().replace('jpeg','jpg').replace('tiff','tif')
    if not os.path.exists(f): b=get(q(u)); open(f,'wb').write(b)
    return f
def film(kv):
    k,c=kv; d=O+f'/clip/{k}'; os.makedirs(d,exist_ok=True)
    if len(os.listdir(d))<10:
        e=dict(os.environ); e['http_proxy']=e.get('HTTPS_PROXY',e.get('http_proxy','')); ca=['-ca_file',e['SSL_CERT_FILE']] if e.get('SSL_CERT_FILE') else []; m=O+f'/clip/{k}.mkv'
        subprocess.run(['ffmpeg','-v','error','-y']+ca+['-ss',str(c['start']),'-i',A+f'video/{q(c["id"])}/{q(c["id"])}~orig.mp4','-t',str(c['dur']),'-an','-c','copy',m],check=True,env=e)     # copied, not re-encoded
        subprocess.run(['ffmpeg','-v','error','-y','-i',m,'-vf',c['vf']+',scale=out_color_matrix=bt601:out_range=full:flags=accurate_rnd+full_chroma_int+lanczos,format=yuvj444p','-fps_mode','passthrough','-q:v','1','-qmin','1','-start_number','0',d+'/%04d.jpg'],check=True); os.remove(m)
    return d,len(os.listdir(d))
if __name__=='__main__':
    os.makedirs(O+'/img',exist_ok=True)
    with ThreadPoolExecutor(6) as p: print(len(list(p.map(picture,D['pictures'].items()))),'pictures')
    if '--pictures' not in sys.argv:
        for x in D['film'].items(): print(film(x),flush=True)
