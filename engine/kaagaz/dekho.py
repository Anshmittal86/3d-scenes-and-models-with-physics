import sys,cv2,numpy as np
i=[cv2.imread(f'/tmp/d{k}.png') for k in sys.argv[2:]]; n=int(sys.argv[1]); cv2.imwrite('/tmp/a.jpg',np.vstack([np.hstack(i[j:j+n]) for j in range(0,len(i),n)]),[1,92])
