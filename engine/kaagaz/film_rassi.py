"""String: newspapers and magazines clipped to a rope, low sun shining through them."""
import sys; from kaagaz import *; from film_sadak import jod
def duniya():
    w=World([(0,.4),(1.0,.7),(2.0,1.9),(3.0,.9),(4.0,.8),(4.9,2.9),(5.8,1.4),(8,.7)],(.80,.62),seed=14,trav=.5,drag=.35); n=67; xs=np.linspace(-1.59,1.59,n); zs=2.02-.075*(1-(xs/1.59)**2); P=np.stack([xs,0*xs,zs],-1); L=np.linalg.norm(np.diff(P,axis=0),axis=1); R=[w.node(p,.0035) for p in P]; w.rope=R
    for i in range(n-1): w.tie(R[i],R[i+1],float(L[i]),0,1e-6)
    w.pin(R[0]); w.pin(R[-1]); w.clip=[]
    def tango(design,c,wd,ht,clips,**k):
        z=np.interp(c,xs,zs)-.006; I=w.sheet(design,(c-wd/2,0,z),size=(wd,ht),cell=k.pop('cell',.024),**k)[0]
        for u in clips:
            i=I[0,int(round(u*(I.shape[1]-1)))]; j=int(np.argmin(np.abs(xs-(c-wd/2+u*wd)))); w.tie(i,R[j],.004,0,1e-7); w.clip.append((int(i),R[j]))
    tango('akhbar',-1.14,.36,.54,(.08,.92),age=.35,seed=51,fold=(2,1),curl=.4); tango('pamphlet',-.74,.20,.28,(.5,),age=.2,seed=52,curl=1.,cell=.018)
    tango('akhbar',-.22,.70,.52,(.04,.50,.96),gsm=45,tex=('d',jod(.4,53),9),curl=.2); tango('jadu',.40,.30,.40,(.12,.88),age=.3,seed=55,curl=.6,cell=.02); tango('akhbar2',.86,.36,.54,(.5,),age=.45,seed=54,fold=(2,2),curl=.8); tango('kamra',1.29,.25,.176,(.1,.9),age=.3,seed=56,curl=.6,cell=.018)
    return w
def rassi(F,w):
    a,b=F.solid((.34,.24,.12)),F.solid((.52,.33,.14))
    def e(f):
        X=w.H[f].astype(float); o=[F.tube(X[w.rope],.0042,a)]
        for i,j in w.clip: d=(X[i]-X[j]); p=X[j]+[0,0,.012]; q=X[j]+[0,0,-.052]; q[:2]+=d[:2]; o+=[F.tube(np.linspace(p+[0,s*.0065,0],q+[0,s*.0035,0],4),.0045,b,5) for s in (-1,1)]
        return o
    return e
if __name__=='__main__':
    w=duniya(); w.run(7.,sweeps=9); F=Film('set_rassi',w,half=2.0); F.extra=rassi(F,w)
    for i in map(int,sys.argv[1:]): cv2.imwrite(f'/tmp/d{i}.png',F.frame(i))
