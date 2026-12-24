"""crops.py out.png shot:frame:x:y ... : 640x400 pieces at true size"""
import sys,cv2,numpy as np,film as m
from multiprocessing import Pool
def one(a):
    i,k,x,y=map(int,a.split(':')); f=next(m.frames(i,k,1)); o=m.out(m.words(m.look(f,**m.SHOTS[i][6]),m.span(i)[0]+k),m.span(i)[0]+k)[...,::-1][y:y+400,x:x+640].copy(); cv2.putText(o,a,(6,16),0,.45,(0,255,255),1); return o
if __name__=='__main__':
    with Pool(4) as p: R=p.map(one,sys.argv[2:],1)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[j:j+3]) for j in range(0,len(R),3)]))
