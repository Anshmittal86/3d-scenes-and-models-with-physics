"""Wall: fully glued / bottom loose / corner peeling until it flies / taped / ripping."""
import sys; from kaagaz import *
def duniya():
    w=World([(0,.7),(1.0,1.1),(1.9,3.2),(2.6,1.6),(3.4,2.4),(4.3,5.2),(5.2,3.0),(6.1,6.4),(6.9,3.2),(7.8,1.2),(9,.9)],(1,.10),wall=0,ground=0,seed=4)
    # fully glued: only wrinkles and one dry corner stir
    w.sheet('film',(-1.36,0,1.90),glue=lambda u,v:np.where(u+(1-v)<.16,0,400.),age=.28,fold=(4,2),torn=.12,seed=3,wr=.0011,tilt=.012,curl=1.)
    # half glued: paste only on the top third
    w.sheet('dangal',(-.80,0,1.86),glue=lambda u,v:np.where(v<.36,400.,0.),age=.55,fold=(4,2),torn=.35,seed=5,tilt=-.02,curl=lambda u,v,d:(2.2 if d==0 else .6)*np.clip(v-.5,0,1),off=.002)
    # weak paste: the gust lifts the windward corner and peels it across the sheet
    w.sheet('mela',(-.25,0,1.88),glue=lambda u,v:np.where(u+v<.14,0,.62+1.5*u*u+1.2*(v<.10)*(u>.45)),age=.45,fold=(2,2),torn=.22,seed=4,tilt=.015,curl=2.0,off=.003)
    # four bits of tape
    w.sheet('tota',(.34,0,1.74),pins=[(0,0),(1,0),(0,1),(1,1)],pinforce=.16,age=.3,seed=8,tilt=.03,off=.004,curl=.8)
    # old poster that rips along a ragged line
    w.sheet('jadu',(.66,0,1.84),glue=lambda u,v:np.where(u<.50,400.,np.where((v<.16),400.,0.)),split=(.56,.05,0),splitforce=lambda v:.004+.05*(1-v)**2,tag='tear',age=.5,seed=6,torn=.2,off=.002,curl=1.4)
    w.sheet('kamra',(1.12,0,1.30),glue=lambda u,v:np.where(u>.30,400.,0.),age=.4,seed=9,tilt=-.04,off=.003,curl=2.4)
    return w
if __name__=='__main__':
    w=duniya(); w.run(8.); F=Film('set_deewar',w,half=2.7)
    for i in map(int,sys.argv[1:]): cv2.imwrite(f'/tmp/d{i}.png',F.frame(i))
