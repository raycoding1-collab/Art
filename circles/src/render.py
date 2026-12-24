import sys,subprocess; from film import *
a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-c:v','libx264rgb','-qp','0','-preset','ultrafast','-threads','1',o],stdin=subprocess.PIPE)
for f in range(a,b): p.stdin.write(final(f).tobytes())
p.stdin.close(); p.wait()
