import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
import cv2,numpy as np,time
def g(a):
    import film
    f,w=a; t=time.time()
    try: o=film.final(f)
    except Exception as e: import traceback; traceback.print_exc(); o=np.zeros((1920,1080,3),np.uint8)
    o=cv2.resize(o,(w,int(w*16/9)),interpolation=cv2.INTER_AREA); cv2.putText(o,str(f),(4,14),0,.45,(0,255,255),1,cv2.LINE_AA); return o,time.time()-t
if __name__=='__main__':
    F=eval(sys.argv[1]); w=int(sys.argv[3]) if len(sys.argv)>3 else 215; c=int(sys.argv[4]) if len(sys.argv)>4 else 9
    with Pool(4) as p: R=p.map(g,[(f,w) for f in F],chunksize=max(1,len(F)//12))
    T=[r[0] for r in R]; T+=[np.zeros_like(T[0])]*((-len(T))%c); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)])); print('mean s/frame %.2f'%np.mean([r[1] for r in R]))
