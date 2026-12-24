import sys,numpy as np,cv2,glob,os      # sheet.py first last step out [cols] [w]
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; a,b,s=map(int,sys.argv[1:4]); c=int(sys.argv[5]) if len(sys.argv)>5 else 16; w=int(sys.argv[6]) if len(sys.argv)>6 else 120; T=[]
for f in range(a,b,s):
    im=cv2.resize(np.array(np.load(f'{P}qc/t{f//160:02d}.npy',mmap_mode='r')[f%160]),(w,w*16//9),interpolation=cv2.INTER_AREA); cv2.putText(im,str(f),(3,11),0,.36,(0,255,255),1,cv2.LINE_AA); T.append(im)
T+=[np.zeros_like(T[0])]*((-len(T))%c); cv2.imwrite(sys.argv[4],np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]))
