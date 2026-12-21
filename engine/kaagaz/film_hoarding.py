"""Hoarding: a 20 x 10 ft vinyl laced to its frame; it drums in the wind, the corner lacing breaks and a torn strip flogs."""
import sys; from kaagaz import *
X0,X1,Z0,Z1=-3.05,3.05,3.0,6.05
def duniya():
    w=World([(0,2.2),(1.2,3.5),(2.2,7.0),(3.0,5.5),(4.2,10.5),(5.4,8.0),(6.6,9.0),(7.6,4.0),(9,4.0)],(.72,-.62),wall=.03,seed=12,trav=.40,turb=.42,mu=.2,drag=.35); w.L=[]
    I=w.sheet('flex',(X0+.05,0,Z1-.05),size=(X1-X0-.10,Z1-Z0-.10),cell=.115,age=.35,seed=5,off=.02,split=(.80,.020,0),splitforce=lambda v:16+75*(1-v)**1.3,tag='tear',wr=.0025,gloss=.14,trans=.22,yield_=60.)
    A,B=I; ny,na,nb=A.shape[0]-1,A.shape[1]-1,B.shape[1]-1; Xs=np.concatenate(w.X)
    def lace(i,q,S): n=w.node(q); w.tie(i,n,float(np.linalg.norm(Xs[i]-q)),S,3e-5); w.L.append((int(i),n,len(w.DI)-1))
    for i in range(0,na,3): lace(A[0,i],(Xs[A[0,i]][0],.06,Z1+.02),0); lace(A[-1,i],(Xs[A[-1,i]][0],.06,Z0-.02),0)
    for i in range(1,nb+1,2): lace(B[0,i],(Xs[B[0,i]][0],.06,Z1+.02),0); lace(B[-1,i],(Xs[B[-1,i]][0],.06,Z0-.02),55. if i<nb-1 else 34.)
    for j in range(0,ny+1,3): lace(A[j,0],(X0-.02,.06,Xs[A[j,0]][2]),0); lace(B[j,-1],(X1+.02,.06,Xs[B[j,-1]][2]),0 if j<ny*.38 else 50.)
    return w
def dori(F,w):
    off=np.cumsum([0]+[len(d) for d in w.DI]); tx=F.solid((.42,.36,.22))
    def e(f):
        o=[]
        for a,b,k in w.L:
            X=w.H[f]; L=np.linalg.norm(X[a]-X[b])
            if L<w.arr['dL'][off[k]]*1.6+.05: o.append(F.tube(np.linspace(X[a],X[b],3),.011,tx))
        return o
    return e
if __name__=='__main__':
    w=duniya(); w.run(8.,sub=40,sweeps=8); F=Film('set_hoarding',w,half=3.9); F.extra=dori(F,w)
    for i in map(int,sys.argv[1:]): cv2.imwrite(f'/tmp/d{i}.png',F.frame(i))
