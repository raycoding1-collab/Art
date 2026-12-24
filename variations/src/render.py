"""render.py [part ...] - 28 lossless parts of 160 frames, four at a time; also keeps thumbnails for checking"""
import sys,os,subprocess,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
import numpy as np
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; N=160
def part(i):
    import film,cv2
    t=time.time(); a,b=i*N,min(i*N+N,4480); o=f'{P}out/p{i:02d}.mkv'; T=[]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-c:v','libx264rgb','-qp','0','-preset','ultrafast','-threads','1',o+'.tmp.mkv'],stdin=subprocess.PIPE)
    for f in range(a,b): x=film.final(f); p.stdin.write(x.tobytes()); T.append(cv2.resize(x,(180,320),interpolation=cv2.INTER_AREA))
    p.stdin.close(); assert p.wait()==0; os.replace(o+'.tmp.mkv',o); np.save(f'{P}qc/t{i:02d}.npy',np.stack(T)); print(f'part {i} frames {a}-{b} {time.time()-t:.0f}s {os.path.getsize(o)/1e6:.0f} MB',flush=True)
if __name__=='__main__':
    L=[int(x) for x in sys.argv[1:]] or list(range(28)); t=time.time()
    with Pool(4) as p: list(p.imap_unordered(part,L,chunksize=1))
    print(f'all done in {time.time()-t:.0f}s',flush=True)
