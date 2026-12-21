import sys,cv2,numpy as np,subprocess
from comp import *
cv2.setNumThreads(1); k,n=int(sys.argv[1]),int(sys.argv[2]); r=range(195*k,195*(k+1))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','16','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',f'out/s{k}.mp4'],stdin=subprocess.PIPE)
for f in r:
    c=f>=186; q=cv2.imread(f'/tmp/yb/{f-186:04d}.png' if c else f'/tmp/ya/{f:04d}.png',-1); im=comp(q,f,c).astype(np.float32)
    g=min(1,(f+1)/14)*min(1,(390-f)/18); p.stdin.write((im*g).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
