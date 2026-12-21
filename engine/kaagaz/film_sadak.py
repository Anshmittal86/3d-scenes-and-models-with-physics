"""Road: an open newspaper whose pages turn, loose sheets that slide, lift and tumble, one tied round a lamp post, a crumpled ball."""
import sys; from kaagaz import *
def jod(age,seed):
    """Two newspaper pages side by side = one broadsheet, printed on both faces."""
    a,ab=purana('akhbar2',age,seed,(2,1)); b,bb=purana('akhbar',age,seed+1,(2,1)); h=min(a.shape[0],b.shape[0]); f=np.hstack([a[:h],b[:h]]); w=f.shape[1]; x=np.abs(np.arange(w)-w/2)/w; f[...,:3]*=(1-.30*np.exp(-(x/.004)**2))[None,:,None]; bk=np.hstack([bb[:h],ab[:h]]); return f.astype(f4),bk.astype(f4)
def duniya():
    w=World([(0,.6),(.8,1.2),(1.7,3.6),(2.5,2.2),(3.3,2.0),(4.3,5.2),(5.2,3.2),(6.2,4.4),(7.2,1.5),(9,1.)],(1,.12),ground=0,poles=[(1.02,.42,.055,0,4),(1.02,.42,.10,0,.10)],seed=8,trav=.45,mu=.55)
    lay=lambda x,y,a:((x,y,.004),(np.cos(a),np.sin(a),0),(np.sin(a),-np.cos(a),0))
    # the open newspaper: three broadsheets, held together along the fold, the bottom one damp and stuck
    p,r,d=lay(-.62,.30,.10); I=[]
    for k in range(3):
        q=w.sheet('akhbar',(p[0]+.004*k,p[1]-.003*k,.003+.0022*k),r,d,size=(.76,.56),cell=.027,gsm=48,tex=('d',jod(.55,30+3*k),k),off=.002+.0018*k,curl=lambda u,v,dd,k=k:(.0 if dd==0 else np.where(np.abs(u-.5)<.05,-1.5,.9+.4*k)),yield_=14.,tag=f'ank{k}')[0]; I.append(q)
    m=I[0].shape[1]//2
    for k in (1,2): w.join(I[k][:,m],I[k-1][:,m],0); w.stack(I[k],I[k-1])
    for j in range(I[0].shape[0]): w.pin(I[0][j,m]); 
    for j in range(0,I[0].shape[0],2):
        for i in range(m+2,2*m+1,2): w.pin(I[0][j,i])
    # a single page that skates along, catches air and tumbles
    q=w.sheet('akhbar2',(-1.25,-.35,.005),*lay(0,0,-.5)[1:],age=.6,seed=41,fold=(2,2),cell=.027,off=.002,curl=lambda u,v,d:2.6*np.where(d==1,(u-.3),.2),yield_=12.)
    w.sheet('pamphlet',(-.95,.62,.004),*lay(0,0,.7)[1:],age=.3,seed=42,cell=.018,off=.002,curl=3.2); w.sheet('pamphlet',(.35,-.75,.004),*lay(0,0,2.3)[1:],age=.4,seed=43,cell=.018,off=.002,curl=lambda u,v,d:2.5)
    w.sheet('tuition',(.55,.10,.004),*lay(0,0,.3)[1:],age=.7,seed=44,fold=(2,2),cell=.021,off=.002,curl=1.6)
    # tied round the lamp post: the middle holds, both ends stream
    k=w.sheet('naukri',(1.02-.0585,.42+.1485,1.02),(0.,-1.,0),(0,0,-1.),age=.6,seed=47,fold=(2,1),cell=.021,off=.002,torn=.15,tag='bandha')[0]; m2=k.shape[1]//2
    for j in range(3,k.shape[0]-2,4): w.pin(k[j,m2])
    # blown in from the left: crosses the street and comes down again
    c=w.sheet('mela',(-2.35,.20,.62),(.2,.97,.1),(.25,-.05,-.97),size=(.38,.57),age=.5,seed=45,cell=.022,gsm=70,off=.003,tag='ud'); fr=[i for i in c[0].ravel()]
    def chhodo(s,a):
        a['im'][fr]=1/a['m'][fr]; a['v'].reshape(-1,3)[fr]=[4.2,.10,1.3]
    for i in fr: w.pin(i)
    w.at(1.75,chhodo)
    return w
nrm_=lambda v: v/np.linalg.norm(v,axis=-1,keepdims=True)
class Gola:
    """The crumpled ball: rigid, pushed by the wind, rolls without slipping, hops on the rough road."""
    def __init__(s,w,n,x=(-1.75,-.62,.047),r=.047):
        s.r=r; g=np.random.default_rng(3); t,q=np.meshgrid(np.linspace(0,np.pi,42),np.linspace(0,TAU,84)); N=np.stack([np.sin(t)*np.cos(q),np.sin(t)*np.sin(q),np.cos(t)],-1).reshape(-1,3); h=np.zeros(len(N))
        K=nrm_(g.normal(size=(46,3))); e=np.sort(N@K.T,1); h=e[:,-1]-e[:,-2]; h=np.clip(h/.16,0,1)**.6; K2=nrm_(g.normal(size=(130,3))); e=np.sort(N@K2.T,1); h=.72*h+.28*np.clip((e[:,-1]-e[:,-2])/.07,0,1)      # facets pushed in, ridges left standing
        s.V=N*(r*(1.14-.34*h))[:,None]; i=np.arange(84*42).reshape(84,42); a,b,c,d=(v.ravel() for v in (i[:-1,:-1],i[1:,:-1],i[:-1,1:],i[1:,1:])); s.F=np.concatenate([np.stack([a,b,c],-1),np.stack([c,b,d],-1)]).astype(np.int32); s.UV=np.stack([np.abs((q.ravel()/TAU*2)%2-1)*.42+.06,t.ravel()/np.pi*.22+.62],-1).astype(f4)
        p=np.array(x,float); v=np.zeros(3); R=np.eye(3); s.S=[]; W=np.zeros(3); o=np.zeros(3)
        for f in range(n):
            for k in range(8):
                dt=1/FPS/8; C.wind_at(ctypes.byref(w.w),pp(p.copy()),1,D(f/FPS),pp(o)); rel=o*1.5-v; m=.0045; v=v+dt*(.5*1.2*.75*np.pi*r*r*np.linalg.norm(rel)*rel/m+np.array([0,0,-9.81])); p=p+v*dt
                if p[2]<r: p[2]=r; v[2]=abs(v[2])*.35 if v[2]<-.25 else 0; v[:2]*=1-2.4*dt; (np.hypot(*v[:2])>.6 and g.random()<.06) and v.__setitem__(2,g.uniform(.15,.55)); W=np.array([-v[1],v[0],0])/r
                a=np.linalg.norm(W)*dt
                if a>0: R=cv2.Rodrigues(W/np.linalg.norm(W)*a)[0]@R
            s.S.append((p.copy(),R.copy()))
        s.tx=texture(('p','akhbar',.7,60,None,0.))
    def __call__(s,f): p,R=s.S[min(f,len(s.S)-1)]; V=s.V@R.T+p; return [(cont(V),cont(normals(V,s.F)),s.UV,s.F,s.tx,.1,.02)]
if __name__=='__main__':
    w=duniya(); w.run(8.); g=Gola(w,240); F=Film('set_sadak',w,half=2.4); F.extra=g
    for i in map(int,sys.argv[1:]): cv2.imwrite(f'/tmp/d{i}.png',F.frame(i))
