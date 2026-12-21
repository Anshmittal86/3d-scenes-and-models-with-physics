import sys; from kaagaz import *
o=[]
for n in sys.argv[1:]:
    w=World([(0,0)]); F=Film('set_'+n,[]) ; o.append(F.frame(0))
cv2.imwrite('/tmp/a.jpg',np.vstack(o),[1,90])
