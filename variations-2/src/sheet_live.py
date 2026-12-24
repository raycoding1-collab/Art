"""sheet_live.py module 'frames expression' out [cell width] [columns]: renders single frames for a look"""
import sys,os,importlib,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
import cv2,numpy as np
def g(a):
    m,f,w=a; F=importlib.import_module(m); t=time.time()
    try: o=F.final(f)
    except Exception: import traceback; traceback.print_exc(); o=np.zeros((1920,1080,3),np.uint8)
    o=cv2.resize(o,(w,w*16//9),interpolation=cv2.INTER_AREA); cv2.putText(o,str(f),(4,14),0,.45,(0,0,0),3,cv2.LINE_AA); cv2.putText(o,str(f),(4,14),0,.45,(0,255,255),1,cv2.LINE_AA); return o,time.time()-t
if __name__=='__main__':
    L=list(eval(sys.argv[2])); w=int(sys.argv[4]) if len(sys.argv)>4 else 215; c=int(sys.argv[5]) if len(sys.argv)>5 else 9
    with Pool(4) as p: R=p.map(g,[(sys.argv[1],f,w) for f in L],chunksize=max(1,len(L)//8))
    T=[r[0] for r in R]; T+=[np.zeros_like(T[0])]*((-len(T))%c); cv2.imwrite(sys.argv[3],np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]),[1,88]); print('mean s/frame %.2f'%np.mean([r[1] for r in R]))
