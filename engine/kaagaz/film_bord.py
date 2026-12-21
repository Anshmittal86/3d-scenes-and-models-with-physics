"""Notice board: one pin, two pins, four pins, corner pin, tear-off strips, a pin that lets go."""
import sys; from kaagaz import *
Y=-.0775
def duniya():
    w=World([(0,.35),(1.0,.6),(1.8,1.7),(2.6,.8),(3.6,.7),(4.4,2.9),(5.2,1.7),(6.0,.8),(8,.5)],(1,-.12),wall=Y,ground=0,seed=6,trav=.5,drag=.5); P=w.P=[]
    def put(n,x,z,pins,c,**k):
        f=k.pop('force',0.); I=w.sheet(n,(x,Y-k.get('off',.002),z),pins=pins,pinforce=f,cell=k.pop('cell',.016),**k); q=I[0]; [P.append((int(q[int(round(v*(q.shape[0]-1))),int(round(u*(q.shape[1]-1)))]),c)) for u,v in pins]; return I
    R_,B_,G_,W_=(.62,.02,.02),(.03,.10,.50),(.03,.36,.10),(.75,.70,.10)
    put('rakt',-.89,1.90,[(.5,.03)],R_,age=.75,seed=21,off=.0015,curl=1.5,size=(.23,.325))
    put('naukri',-.52,1.945,[(.06,.03),(.94,.03)],R_,age=.45,seed=6,fold=(2,2),curl=lambda u,v,d:(1.8 if d==0 else .4)*np.clip(v-.4,0,1),off=.003)
    put('chowkidar',-.17,1.90,[(.05,.03),(.95,.03),(.05,.97),(.95,.97)],B_,age=.35,seed=7,fold=(3,1),off=.002)
    put('tuition',.10,1.93,[(.5,.035)],G_,age=.25,seed=8,strips=(7,.735),off=.0045,curl=.8)
    put('tota',.375,1.90,[(.05,.035)],R_,age=.5,seed=9,fold=(2,2),off=.003,curl=1.2,tilt=.20)
    put('kamra',.655,1.92,[(.05,.05),(.95,.05)],W_,age=.4,seed=10,off=.003,curl=2.)
    put('chitthi',.70,1.66,[(.5,.03)],B_,age=.6,seed=11,fold=(3,2),off=.003,curl=1.5,tilt=-.06)
    put('pamphlet',-.18,1.50,[(.5,.03)],W_,age=.35,seed=12,off=.004,curl=2.,force=.030)
    put('chowkidar',.13,1.48,[(.5,.03)],G_,age=.85,seed=13,fold=(2,1),off=.002,curl=2.2,size=(.16,.226))
    put('kamra',-.80,1.46,[(.06,.06)],R_,age=.8,seed=14,off=.003,curl=2.5)
    put('akhbar2',-.60,1.40,[(.05,.03),(.95,.03)],G_,age=.6,seed=15,fold=(2,2),off=.003,curl=1.2,size=(.25,.37))
    put('kamra',.42,1.46,[(.5,.05)],R_,age=.5,seed=16,off=.003,curl=1.8)
    put('rakt',.62,1.36,[(.06,.04),(.94,.04)],W_,age=.4,seed=17,off=.002,curl=1.4,size=(.2,.283))
    return w
def pins(F,w): return lambda f:[F.ball(w.arr['anc'][3*i:3*i+3].reshape(3) if w.arr['anc'].ndim==1 else w.arr['anc'][i],.0062,F.solid(c)) for i,c in w.P]
if __name__=='__main__':
    w=duniya(); w.run(7.); w.arr['anc']=w.arr['anc'].reshape(-1,3)+[0,-.004,0]; F=Film('set_bord',w,half=1.35); F.extra=pins(F,w)
    for i in map(int,sys.argv[1:]): cv2.imwrite(f'/tmp/d{i}.png',F.frame(i))
