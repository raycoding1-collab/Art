"""sheet.py every width columns: contact sheets of the whole film -> qc/sheet_N.jpg"""
import sys,cv2,numpy as np,glob,film as m
e,w,c=map(int,sys.argv[1:4]); h=w//2; R=[]; f0=0
for k,p in enumerate(sorted(glob.glob(m.P+'/qc/small/*.npy'))):
    A=np.load(p,mmap_mode='r')
    for j in range(len(A)):
        if j%e==0 or j==len(A)-1:
            x=cv2.resize(np.asarray(A[j]),(w,h),interpolation=cv2.INTER_AREA)[...,::-1].copy(); cv2.putText(x,f'{k}+{j}' if j else f'{k} {m.SHOTS[k][0] if k<len(m.SHOTS) else "credits"} {(f0)/24:.1f}s',(3,11),0,.36,(0,255,255) if j else (0,128,255),1,cv2.LINE_AA); R.append(x)
    f0+=len(A)
n=c*(1500//h)
for s in range(0,len(R),n):
    B=R[s:s+n]; B+=[np.zeros((h,w,3),np.uint8)]*(-len(B)%c); cv2.imwrite(m.P+f'/qc/sheet_{s//n}.jpg',np.vstack([np.hstack(B[i:i+c]) for i in range(0,len(B),c)]),[1,86])
print(len(R),'pictures on',(len(R)+n-1)//n,'sheets')
