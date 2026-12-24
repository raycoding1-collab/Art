"""render_test.py part parts : lossless pieces of the test clip, plus small copies for the checks"""
import sys,os,subprocess; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,cv2,test_joins as F
P=F.P; i,n=int(sys.argv[1]),int(sys.argv[2]); a,b=F.N*i//n,F.N*(i+1)//n; o=f'{P}out/t{i:02d}.mkv'; T=[]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-c:v','libx264rgb','-qp','0','-preset','ultrafast','-threads','1',o],stdin=subprocess.PIPE)
for f in range(a,b): x=F.final(f); p.stdin.write(x.tobytes()); T.append(cv2.resize(x,(180,320),interpolation=cv2.INTER_AREA))
p.stdin.close(); assert p.wait()==0; np.save(f'{P}qc/test{i:02d}.npy',np.stack(T)); print('part',i,a,b,{k:round(v,3) for k,v in F.MAXS.items()} if hasattr(F,'MAXS') else '',flush=True)
