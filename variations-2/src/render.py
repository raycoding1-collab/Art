"""render.py: every shot in its own process -> out/shots/NN.mkv (nearly lossless) and a small copy for the checks"""
import sys,os,subprocess,numpy as np,cv2,film as m
from multiprocessing import Pool
O=m.P+'/out/shots'; Q=m.P+'/qc/small'; os.makedirs(O,exist_ok=True); os.makedirs(Q,exist_ok=True); N=len(m.SHOTS)
def one(i):
    a,b=m.span(i) if i<N else (m.END,m.CR); g=m.SHOTS[i][6] if i<N else {}; z=np.zeros((m.H,m.W,3),np.float32); it=m.frames(i) if i<N else (z for _ in range(b-a))
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{m.W}x{m.H}','-r',str(m.FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p10','-c:v','libx264','-preset','ultrafast','-qp','11','-threads','1',f'{O}/{i:02d}.mkv.part.mkv'],stdin=subprocess.PIPE); S=[]; f=a
    for x in it:
        y=m.out(m.words(m.look(x,**g)*m.fade(f)**2.2 if i<N else x,f),f); p.stdin.write(y.tobytes()); S.append(cv2.resize(y,(384,192),interpolation=cv2.INTER_AREA)); f+=1
    p.stdin.close(); r=p.wait(); ok=(r==0 and f==b)
    if ok: os.replace(f'{O}/{i:02d}.mkv.part.mkv',f'{O}/{i:02d}.mkv'); np.save(f'{Q}/{i:02d}.npy',np.array(S))
    print(i,m.SHOTS[i][0] if i<N else 'credits',f-a,'of',b-a,'ok' if ok else 'SHORT',flush=True); return ok
if __name__=='__main__':
    I=list(map(int,sys.argv[1:])) or sorted(range(N+1),key=lambda i:-(m.span(i)[1]-m.span(i)[0] if i<N else 0))
    with Pool(4) as p: R=p.map(one,I,chunksize=1)
    print('done' if all(R) else 'PROBLEM',flush=True)
