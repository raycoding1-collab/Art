"""look_sheet.py out.jpg [shots]: first, middle and last picture of every shot, as finished"""
import sys,cv2,numpy as np,film as m
from multiprocessing import Pool
def one(i):
    a,b=m.span(i); N=b-a; R=[]
    for k in (2 if i else 150,N//2,N-3):
        x=next(m.frames(i,k,1),None); y=np.zeros((240,480,3),np.uint8) if x is None else cv2.resize(m.out(m.look(x,**m.SHOTS[i][6]),a+k),(480,240),interpolation=cv2.INTER_AREA)[...,::-1].copy(); cv2.putText(y,f'{i} {m.SHOTS[i][0]} +{k}',(6,16),0,.45,(0,255,255),1,cv2.LINE_AA); R.append(y)
    return np.hstack(R)
if __name__=='__main__':
    I=list(map(int,sys.argv[2:])) or range(len(m.SHOTS))
    with Pool(4) as p: R=p.map(one,I,chunksize=1)
    if len(R)%2: R.append(R[0]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[j:j+2]) for j in range(0,len(R),2)]),[1,88])
