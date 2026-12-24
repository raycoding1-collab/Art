"""Finds the real cells in each photograph (watershed), so that a picture can be exchanged cell by cell."""
from lib import *
from scipy import ndimage as nd
from numba import njit
import heapq
@njit(cache=True)
def flood(v,mk):
    h,w=v.shape; L=mk.copy(); q=[(0.,0,0)]; q.pop(); n=0
    for i in range(h*w):
        if L[i//w,i%w]>0: heapq.heappush(q,(v[i//w,i%w],n,i)); n+=1
    while q:
        a,_,i=heapq.heappop(q); y,x=i//w,i%w
        for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)):
            b,c=y+dy,x+dx
            if 0<=b<h and 0<=c<w and L[b,c]==0: L[b,c]=L[y,x]; heapq.heappush(q,(max(a,v[b,c]),n,b*w+c)); n+=1
    return L
Q={'closedcell':(1.,1,9.),'opencell2':(.5,1,7.),'mud':(.5,1,8.),'mcrack':(.4,1,34.),'spid_poly':(.5,-1,11.),'city_grid':(.4,-1,9.),'spheres':(1.,-1,20.),'cells_red':(.6,0,8.),'pivot2':(1.,-1,17.)}
def lab(n):
    k,sg,sig=Q[n]; im=cv2.imread(P+f'img/{n}.png'); im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA).astype(np.float32); g=im.mean(2)*(sg or 1)
    if sg==0: g=im[...,0]*1.2-im[...,2]*.5
    s=cv2.GaussianBlur(g,(0,0),sig); s2=cv2.GaussianBlur(g,(0,0),min(sig*.22,3.5)); mx=(s==nd.maximum_filter(s,size=int(sig*3.2)|1)); mk,c=nd.label(mx); L=flood(-s2.astype(np.float64),mk.astype(np.int64)); cen=np.array(nd.center_of_mass(np.ones_like(L),L,np.arange(1,c+1)))[:,::-1]; L=np.clip(L-1,0,None).astype(np.float32 if c>32000 else np.int16); np.savez_compressed(P+f'build/lab_{n}.npz',lab=L,cen=cen,k=k)
    e=(cv2.dilate(L.astype(np.float32),np.ones((3,3)))!=L.astype(np.float32)); v=np.clip(im,0,255).astype(np.uint8); v[e]=(0,255,255); v=v[:900,:900]; return n,c,cv2.resize(v,(480,480),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p: R=p.map(lab,list(Q),chunksize=1)
    print([(n,c) for n,c,_ in R]); cv2.imwrite(P+'sh/lab.png',np.hstack([r[2] for r in R[-3:]]))
