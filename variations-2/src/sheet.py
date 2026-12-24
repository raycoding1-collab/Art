"""sheet.py 'qc/test*.npy' first last step out [columns] [width]: contact sheet from the small copies kept while rendering"""
import sys,numpy as np,cv2,glob,os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; F=np.concatenate([np.load(p,mmap_mode='r') for p in sorted(glob.glob(P+sys.argv[1]))]); a,b,s=map(int,sys.argv[2:5]); c=int(sys.argv[6]) if len(sys.argv)>6 else 16; w=int(sys.argv[7]) if len(sys.argv)>7 else 120; T=[]
for f in range(a,min(b,len(F)),s): im=cv2.resize(np.array(F[f]),(w,w*16//9),interpolation=cv2.INTER_AREA); cv2.putText(im,str(f),(3,11),0,.36,(0,255,255),1,cv2.LINE_AA); T.append(im)
T+=[np.zeros_like(T[0])]*((-len(T))%c); cv2.imwrite(sys.argv[5],np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]),[1,88])
