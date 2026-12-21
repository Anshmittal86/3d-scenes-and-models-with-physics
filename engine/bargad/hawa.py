"""Wind and water for a split scene (see parat.py). Every motion comes from a physical model, nothing is keyframed:
 branches = damped springs pushed by gusts, each carried by its parent;  roots = hanging chains (tension = weight below);
 leaves = flutter in the local wind;  pond = wave equation + wind waves;  pads, lotus and lamps float on that water.
   python hawa.py prep | sim | draw FROM TO STEP | still N"""
import sys, os, ctypes, numpy as np, cv2
cv2.setNumThreads(1)
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.abspath(os.environ.get('PARAT','parat_talaab')); FPS=30; SEC=14; NF=FPS*SEC; W,H=1920,1080; SS=2
SO=os.path.join(os.getcwd(),'raster.so')
if not os.path.exists(SO) or os.path.getmtime(SO)<os.path.getmtime(HERE+'/raster.c'):
    import subprocess; subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-shared','-fPIC',HERE+'/raster.c','-o',SO,'-lm'])
C=ctypes.CDLL(SO); f4=np.float32
p_=lambda a: None if a is None else a.ctypes.data_as(ctypes.c_void_p); F_=ctypes.c_float
geo=np.load(D+'/geo.npz'); G={k:geo[k] for k in geo.files}; TAU=2*np.pi
# ---- camera: rest (where the pictures were taken) and a slow push in ----
M=G['cam']; R0=M[:3,:3].T; P0=M[:3,3]; FX=float(G['lens'][0]/G['lens'][1])*W
def cam(k,f=None,ss=1):
    p=P0.copy()
    if f is not None: u=f/(NF-1); u=u*u*(3-2*u); p=p-R0.T@np.array([-.22*u,0,1.15*u])*np.array([1,1,0])
    if f is not None: p=P0+(-R0[2])*np.array([1,1,.0])*1.15*u+R0[0]*(.28*u)
    a=np.concatenate([R0.ravel(),p,[FX*ss,W/2*ss,H/2*ss]]).astype(f4); C.set_cam(k,p_(a)); return p
_T={}
def tex(n):
    if n not in _T:
        import OpenEXR
        ch=OpenEXR.File(f'{D}/{n}.exr').channels(); a=[v.pixels for k,v in ch.items() if 'Combined' in k]; a=a[0]; a=a if a.ndim==3 else np.dstack(a); _T[n]=np.ascontiguousarray(a[...,:4].astype(f4)); 
        if _T[n].shape[0]!=H: _T[n]=cv2.resize(_T[n],(W,H))
        if n=='kamal':                                                    # lamps burnt white by their own flame: back to warm leaf-cup colour
            q=_T[n]; l=q[...,:3].max(-1); k=np.clip((l-1.5)/.8,0,1)[...,None]; q[...,:3]=q[...,:3]*(1-k)+k*np.array([.42,.15,.035],f4)*q[...,3:]
    C.set_tex(p_(_T[n]),W,H); return _T[n]
# ---- what is in the scene ----
base=lambda n:n.split('.')[0]
INST=[]   # (layer, instancer, child, kind, nt, np)
for k in G:
    if k.startswith('inst|'):
        _,a,c=k.split('|'); b=base(a)
        if b=='jugnu': continue
        ly={'ghaas':'ghaas','sarkanda':'ghaas','kamalpatte':'kamal','kamal':'kamal','grove':'door'}.get(b,b); kd,nt,np1={'ghaas':(1,0,10),'sarkanda':(1,0,10),'kamalpatte':(2,0,31),'kamal':(2,0,21),'grove':(0,20,21)}.get(b,(0,20,21)); INST.append((ly,a,c,kd,nt,np1))
MESH=[]
for k in G:
    if k.startswith('mesh|') and k.endswith('|V'):
        n=k.split('|')[1]; b=base(n); ly={'tana':'lakdi','tehni':'lakdi','zameen':'plate','dona':'kamal','grovewood':'door','palmwood':'door','palm':'door','jata0':'jata0','jata1':'jata1'}.get(b)
        if ly: MESH.append((ly,n))
LAYERS=['plate','door','ghaas','lakdi','jata0','jata1']+[f'patte{i}' for i in range(5)]+['kamal']
cont=lambda a,t: np.ascontiguousarray(a,t)
IM={k:cont(G[k],f4) for k in G if k.startswith('inst|')}; MV={}; MF={}
for k in G:
    if k.startswith('mesh|'): (MV if k.endswith('V') else MF)[k.split('|')[1]]=cont(G[k],f4 if k.endswith('V') else np.int32)
def inst(kd,nt,n1,c,M_,D7,t,seed,pc,pv,clip,tol=.06): C.draw_inst(kd,nt,n1,len(MV[c]),p_(MV[c]),len(MF[c]),p_(MF[c]),len(M_),p_(M_),p_(D7),F_(t),seed,p_(pc),p_(pv),clip,F_(tol))
def mesh(n,Vn,col,vis,clip,em=0.,tol=.04): C.draw_mesh(len(Vn),p_(MV[n]),p_(Vn),len(MF[n]),p_(MF[n]),p_(col),p_(vis),clip,F_(em),F_(tol))
nparts=lambda nt,n1,c:(len(MV[c])-nt)//n1+(nt>0)

def prep():
    """Which leaf / root / blade can be seen in its picture, and a colour for those that cannot."""
    from scipy.spatial import cKDTree
    cam(0); cam(1); z=np.empty((H,W),f4); out={}; rng=np.random.default_rng(2)
    for ly in LAYERS:
        tx=tex(ly); z[:]=1e9
        for md in (0,1):
            C.set_target(W,H,0,None,p_(z),None,0,md); vis_,col_,pos_,key=[],[],[],[]
            for l,a,c,kd,nt,n1 in INST:
                if l!=ly: continue
                N=IM[f'inst|{a}|{c}']; q=nparts(nt,n1,c); pc=np.zeros((len(N)*q,3),f4); pv=np.zeros(len(N)*q,np.uint8); inst(kd,nt,n1,c,N,np.zeros((len(N),7),f4),0,0,pc,pv,0,.05 if ly!='door' else .4)
                V=MV[c]; ce=np.array([V[nt+j*n1:nt+(j+1)*n1].mean(0) for j in range((len(V)-nt)//n1)]+([V[:nt].mean(0)] if nt else [])); A=N.reshape(-1,3,4); pos_.append((np.einsum('nij,pj->npi',A[:,:,:3],ce)+A[:,None,:,3]).reshape(-1,3)); vis_.append(pv); col_.append(pc); key.append(f'i|{a}|{c}')
            for l,n in MESH:
                if l!=ly: continue
                V=MV[n]; c=np.zeros((len(V),3),f4); v=np.zeros(len(V),np.uint8); mesh(n,V,c,v,0,0,.05 if ly!='door' else .3); pos_.append(V); vis_.append(v); col_.append(c); key.append(f'm|{n}')
        P=np.concatenate(pos_); v=np.concatenate(vis_)>0; c=np.concatenate(col_); ok=v&np.isfinite(c).all(1); t=cKDTree(P[ok]); bad=np.where(~ok)[0]; d,i=t.query(P[bad],k=5,workers=2); cc=np.median(c[ok][i],axis=1); dark=(.8 if ly.startswith('patte') else .9)
        c[bad]=cc*dark*(rng.uniform(.75,1.15,(len(bad),1)) if ly.startswith('patte') or ly=='ghaas' else 1); o=0
        if ly=='kamal':                                                # a pad must borrow from pads, a petal from petals
            for x in col_:
                g=slice(o,o+len(x)); k=ok[g]; c[g]=np.where(k[:,None],c[g],np.median(c[g][k],0)*.9 if k.any() else .05); o+=len(x)
            o=0
        print(ly,'seen',round(ok.mean(),3))
        for k,x in zip(key,col_): out['c'+k]=c[o:o+len(x)].astype(f4); out['v'+k]=ok[o:o+len(x)].astype(np.uint8); o+=len(x)
    np.savez(D+'/col.npz',**out)

# ---- wind ----
rg=np.random.default_rng(12); WK=[(TAU/l,rg.uniform(-.9,.9),rg.random()*TAU,rg.random()*TAU,l**.33) for l in np.geomspace(1.6,28,14)]; WN=sum(k[4] for k in WK)**.5
def gust(tau): return 1.0+3.6*np.exp(-((tau-4.6)/1.15)**2)+1.6*np.exp(-((tau-6.6)/.8)**2)+2.5*np.exp(-((tau-10.9)/1.2)**2)
def wind(x,y,z,t):
    """Horizontal wind (m/s): gusts travel from left to right over the pond, carrying eddies; slower near the ground."""
    g=gust(t-(x+6)/6.); tu=0*x; tv=0*x
    for k,a,p1,p2,A in WK: ph=k*(x*np.cos(a)+y*np.sin(a)-3.2*t*np.cos(a)); tu=tu+A*np.sin(ph+p1); tv=tv+A*np.sin(ph*1.07+p2)
    pr=np.clip((np.maximum(z,.05)/6)**.2,.45,1.15); tu=tu/WN**2*2.1; tv=tv/WN**2*2.1; return g*(1+.8*tu)*pr, g*(.16+.75*tv)*pr

class Spring:
    """Many damped oscillators at once: x'' = w^2 (target - x) - 2 z w x'."""
    def __init__(s,n,f,z): s.x=np.zeros((n,2)); s.v=np.zeros((n,2)); s.w=(TAU*np.broadcast_to(f,(n,)))[:,None]; s.z=z
    def step(s,tg,dt): a=s.w**2*(tg-s.x)-2*s.z*s.w*s.v; s.v+=a*dt; s.x+=s.v*dt; return s.x
def lerp(Q,b,t):
    """value on branch b at place t; Q[B,n,k]"""
    x=t*(Q.shape[1]-1); i=np.minimum(x.astype(int),Q.shape[1]-2); f=(x-i)[:,None]; return Q[b,i]*(1-f)+Q[b,i+1]*f

def sim():
    from scipy.spatial import cKDTree
    rng=np.random.default_rng(4); SUB=4; dt=1/FPS/SUB; T=[G[f'T{i}P'] for i in range(4)]; Lk=[(G[f'L{i}b'],G[f'L{i}t']) for i in range(4)]
    mk=lambda n,s: np.lib.format.open_memmap(f'{D}/{n}.npy','w+',f4,(NF,)+s)
    Ls=[np.linalg.norm(np.diff(t,axis=1),axis=-1).sum(1) for t in T]; fr=[.42*(9/np.maximum(Ls[0],4))**.7,.85*(3/np.maximum(Ls[1],.8))**.7,1.5*(1.3/np.maximum(Ls[2],.4))**.6,2.4*(.6/np.maximum(Ls[3],.2))**.5]; am=[.0004*Ls[0],.0021*Ls[1],.0040*Ls[2],.0070*Ls[3]]   # tip shift per (m/s)^2
    S=[Spring(len(t),f*rng.uniform(.88,1.12,len(t)),z) for t,f,z in zip(T,fr,(.10,.11,.13,.16))]; mid=[t[:,int(t.shape[1]*.7)] for t in T]; phi=[(np.linspace(0,1,t.shape[1])**1.6)[None,:,None] for t in T]
    o0,o1,o2,o3=[mk(f'dT{i}',T[i].shape) for i in range(4)]
    spP=G['sprP']; ns=len(spP); oS=mk('dS',(ns,7)); Ss=Spring(ns,rng.uniform(1.5,2.6,ns),.14); sb,st_=Lk[3]
    # hanging roots
    X=G['stP']; n=X.shape[1]; RR=G['stR'].mean(1); L=np.linalg.norm(np.diff(X,axis=1),axis=-1).sum(1); h=(L/(n-1))[:,None,None]; sL=G['stL']; own=np.repeat(np.arange(len(sL)),sL[:,3].astype(int)); lv,bb,tt=sL[own,0].astype(int),sL[own,1].astype(int),sL[own,2]
    s_=(np.arange(n-1)+.5)/(n-1); Ten=9.81*L[:,None]*(1-s_)[None]+1.4+60*RR[:,None]**1; Ten=Ten[...,None]; drag=(.34*.5*1.2*1.15*2/(np.pi*650*RR))[:,None,None]; U=np.zeros((len(X),n,2)); V=0*U; oR=mk('dR',X.shape); wet=(X[...,2]<.05)[...,None]; ssub=max(4,int(np.ceil(1/FPS/SUB/(.42*(h[:,0,0]/np.sqrt(Ten[:,0,0])).min())))); print('root steps per frame',ssub*SUB)
    # grass, far trees, palms
    gk=[k for k in IM if base(k.split('|')[1]) in ('ghaas','sarkanda')]; gp=np.concatenate([IM[k].reshape(-1,3,4)[:,:,3] for k in gk]); Sg=Spring(len(gp),rng.uniform(1.0,1.9,len(gp)),.22); oG=mk('dG',(len(gp),2))
    dk=[k for k in IM if base(k.split('|')[1])=='grove']; dp=np.concatenate([IM[k].reshape(-1,3,4)[:,:,3] for k in dk]); Sd=Spring(len(dp),rng.uniform(.9,1.5,len(dp)),.14); cell=np.array([[x,y] for x in np.arange(-64,64,6) for y in np.arange(30,68,6)],float); Sc=Spring(len(cell),rng.uniform(.28,.42,len(cell)),.1); cd,ci=cKDTree(cell).query(dp[:,:2],k=4); cw=1/(cd+.5)**2; cw/=cw.sum(1,keepdims=True); oD=mk('dD',(len(dp),7)); oC=mk('dC',(len(cell),2))
    pm=[n for l,n in MESH if base(n)=='palm']; Sp=Spring(len(pm),.33,.08); Sf=Spring(len(pm)*34,rng.uniform(.7,1.2,len(pm)*34),.12); oP=mk('dP',(len(pm),2)); oF=mk('dF',(len(pm)*34,2)); pc=np.array([MV[n][:,:].mean(0) for n in pm])
    # pond: wave equation on a 5 cm grid + floating things
    gx0,gx1,gy0,gy1=-13.,13.,-9.,6.; nx,ny=521,301; dx=(gx1-gx0)/(nx-1); gxs=np.linspace(gx0,gx1,nx); gys=np.linspace(gy0,gy1,ny); ln=cv2.remap(G['gr'],*[a.astype(f4) for a in np.meshgrid((gxs+30)/60*600,(gys+14)/30*300)],cv2.INTER_LINEAR); wat=(ln<0).astype(f4); h0=np.zeros((ny,nx),f4); h1=h0.copy(); oH=mk('h',(ny,nx)); cwv=.55
    edge=np.minimum.reduce([np.arange(nx)[None]+0*np.arange(ny)[:,None],nx-1-np.arange(nx)[None]+0*np.arange(ny)[:,None],np.arange(ny)[:,None]+0*np.arange(nx)[None]]); damp=(1-.06*np.clip(1-edge/14,0,1)).astype(f4)*wat
    def push(P,a,r=.09):
        for (x,y),q in zip(P,np.broadcast_to(a,(len(P),))):
            i,j=int((x-gx0)/dx),int((y-gy0)/dx)
            if 6<i<nx-7 and 6<j<ny-7: yy,xx=np.mgrid[-5:6,-5:6]*dx; g=np.exp(-(xx**2+yy**2)/r**2); e=(q*(g-g.mean())).astype(f4); h1[j-5:j+6,i-5:i+6]+=e; h0[j-5:j+6,i-5:i+6]+=e   # both time levels: a dent, not a kick
    def look(F,P):
        if not len(P): return np.zeros(0)
        x=np.clip((P[:,0]-gx0)/dx,1,nx-2); y=np.clip((P[:,1]-gy0)/dx,1,ny-2); return cv2.remap(F,x.astype(f4)[:,None],y.astype(f4)[:,None],cv2.INTER_LINEAR)[:,0]
    pk=[k for k in IM if base(k.split('|')[1])=='kamalpatte']; fk=[k for k in IM if base(k.split('|')[1])=='kamal']; pad=np.concatenate([IM[k].reshape(-1,3,4)[:,:,3] for k in pk]); flo=IM[fk[0]].reshape(-1,3,4)[:,:,3]; dn=[n for l,n in MESH if base(n)=='dona']; dia=np.array([(MV[n].max(0)+MV[n].min(0))/2 for n in dn]); dia[:,2]=0
    padr=np.concatenate([np.full(len(IM[k]),{'0':.34,'1':.25,'2':.18}[k[-1]]) for k in pk]); Sk=Spring(len(pad),rng.uniform(.22,.36,len(pad)),.16); Sr=Spring(len(pad),rng.uniform(.2,.3,len(pad)),.15); Sl=Spring(len(flo),rng.uniform(.5,.8,len(flo)),.10); oK=mk('dK',(len(pad),7)); oL=mk('dL',(len(flo),7)); oN=mk('dN',(len(dia),7)); N=dia[:,:2].copy(); Nv=0*N; Nt=np.zeros((len(N),2)); Ntv=0*Nt; Nz=np.zeros(len(N)); Nzv=0*Nz; Na=np.zeros(len(N)); near=cKDTree(pad[:,:2]).query(flo[:,:2])[1]
    # leaves that let go in the gust: drag + lift on a tumbling plate
    nl=26; c=rng.choice(np.where((spP[:,1]<3)&(spP[:,0]<3)&(spP[:,2]>3)&(spP[:,0]>-6))[0],nl,replace=False); lp=spP[c].copy(); lv_=np.zeros((nl,3)); lt=np.sort(rng.uniform(3.6,11.5,nl)); lt[:4]=(1.2,2.2,3.0,3.4); la=rng.random(nl)*TAU; lom=rng.uniform(3.2,5.5,nl); lyaw=rng.random(nl)*TAU; down=np.zeros(nl,bool); oE=mk('dE',(nl,8))
    drops=[(t,x) for t,x in zip(np.sort(rng.uniform(.6,SEC-1,16)),rng.integers(0,1<<30,16))]; tips=np.where((X[:,-1,2]<.07)&(X[:,-1,1]<3.5))[0]; print('roots in water',len(tips)); tp=X[tips,-1,:2].copy(); dr=np.where((X[:,-1,1]<2.2)&(X[:,-1,0]>-7)&(X[:,-1,0]<6))[0]; dr=X[dr,-1,:2]; print('dripping roots',len(dr))
    W2=lambda P,t: (lambda u,v: np.stack([u,v],-1)*(14*np.tanh(np.hypot(u,v)**2/14)/np.maximum(np.hypot(u,v),.01))[:,None])(*wind(P[:,0],P[:,1],P[:,2],t)); W1=lambda P,t: np.stack(wind(P[:,0],P[:,1],P[:,2],t),-1)
    for pre in range(-90,NF):                                        # three seconds of warm-up, so frame 0 is already alive
        for q in range(SUB):
            t=(pre+q/SUB)/FPS; d=[]
            for i in range(4):
                S[i].step(W2(mid[i],t)*am[i][:,None],dt); b2=S[i].x[:,None]*phi[i]; e=np.concatenate([b2,-.45*np.abs(b2[...,:1])-.25*b2[...,1:]],-1)
                if i: b,u=Lk[i-1]; e=e+lerp(d[i-1],b,u)[:,None]
                d.append(e)
            w=W1(spP,t); Ss.step(w*np.hypot(*w.T)[:,None]*.016,dt); top=np.where(lv[:,None]==0,lerp(d[0],np.minimum(bb,len(T[0])-1),tt)[:,:2],lerp(d[1],np.minimum(bb,len(T[1])-1),tt)[:,:2])
            wr=np.stack(wind(X[...,0],X[...,1],X[...,2],t),-1); dts=dt/ssub
            for _ in range(ssub):
                U[:,0]=top; gU=Ten*np.diff(U,axis=1)/h; a=np.zeros_like(U); a[:,1:-1]=np.diff(gU,axis=1)/h; a[:,-1]=-gU[:,-1]/(h[:,0]*.5); rel=wr-V; a+=drag*rel*np.linalg.norm(rel,axis=-1,keepdims=True)*~wet-(.32+7.*wet)*V; V+=a*dts; U+=V*dts
            Sg.step(W1(gp,t)*np.hypot(*W1(gp,t).T)[:,None]**.35*.16,dt); wd=W1(dp,t); Sd.step(wd*np.hypot(*wd.T)[:,None]*.012,dt); Sc.step(W2(np.c_[cell,0*cell[:,0]+6],t)*.011,dt); Sp.step(W2(pc,t)*.016,dt); Sf.step(np.repeat(W1(pc,t),34,0)*.10*(1+.5*np.sin(np.arange(len(Sf.x))*2.4)[:,None]),dt)
            # water
            lap=cv2.Laplacian(h1,cv2.CV_32F,borderType=cv2.BORDER_REPLICATE)/dx**2; h2=(h1*2-h0+(cwv*dt)**2*lap-.35*dt*(h1-h0)); h0,h1=h1*damp,h2*damp; sx=cv2.Sobel(h1,cv2.CV_32F,1,0,scale=1/(8*dx)); sy=cv2.Sobel(h1,cv2.CV_32F,0,1,scale=1/(8*dx))
            if q==0 and len(tips): push(tp+U[tips,-1],-.0018*np.minimum(np.linalg.norm(V[tips,-1],axis=1),1),.07)
            wk=W1(np.c_[pad[:,:2],0*padr+.1],t); Sk.step(wk*.030,dt); Sr.step(wk*.035*np.sign(np.sin(np.arange(len(pad))*3.7))[:,None],dt); wl=W1(np.c_[flo[:,:2],0*flo[:,0]+.3],t); Sl.step(wl*.052,dt)
            wn=W1(np.c_[N,0*N[:,0]+.1],t); fo=(wn*.028-Nv)*.9
            for k in range(len(N)):
                for O,rr in ((pad[:,:2]+Sk.x,padr+.13),(np.delete(N,k,0),.30),(np.array([[-.35,.0],[.6,.2]])*0+99,0)): e=N[k]-O; r=np.hypot(*e.T)+1e-6; pen=np.clip(rr-r,0,.2); fo[k]+=(e/r[:,None]*pen[:,None]).sum(0)*14
            Nv+=fo*dt; N+=Nv*dt; hz=look(h1,N); sl=np.stack([look(sx,N),look(sy,N)],-1); Nzv+=((hz-Nz)*260-Nzv*7)*dt; Nz+=Nzv*dt; Ntv+=((sl*1.6+wn*.010-Nt)*110-Ntv*5.5)*dt; Nt+=Ntv*dt; Na+=(Nv[:,0]*1.2+.05)*dt
            if q==0: push(N,-.004*np.hypot(*Nv.T)-.00030*np.sin(TAU*.8*t+np.arange(len(N))),.10)
            go=(t>lt)&~down; wl3=wind(lp[:,0],lp[:,1],lp[:,2],t); la+=lom*dt*go; air=np.stack([wl3[0]*.8+.75*np.cos(la)*np.cos(lyaw),wl3[1]*.8+.75*np.cos(la)*np.sin(lyaw),-.95-.35*np.abs(np.sin(la))],-1); lv_+=(air-lv_)*5*dt*go[:,None]; lp+=lv_*dt*go[:,None]; gl=np.interp(lp[:,0],gxs,gxs)*0+cv2.remap(G['gr'],((lp[:,0]+30)*10).astype(f4)[:,None],((lp[:,1]+14)*10).astype(f4)[:,None],cv2.INTER_LINEAR)[:,0]
            hit=go&(lp[:,2]<np.maximum(gl,0)+.015); 
            if hit.any(): push(lp[hit&(gl<0),:2],-.012,.11); lv_[hit]=0; down|=hit
            on=down&(gl<0); lp[on,:2]+=(np.stack(wl3,-1)[on]*.03)*dt; lp[on,2]=look(h1,lp[on])+.012
        while drops and t>=drops[0][0]: push(dr[[drops[0][1]%len(dr)]],-.016,.07); drops.pop(0)
        if pre<0: continue
        f=pre; o0[f],o1[f],o2[f],o3[f]=d; b=lerp(d[3],sb,st_); sp=np.hypot(*w.T); oS[f]=np.c_[b,-Ss.x[:,1],Ss.x[:,0],.35*Ss.x[:,0],.07+.085*sp]
        du=np.diff(U,axis=1)/h; oR[f]=np.concatenate([U,np.concatenate([0*h,np.cumsum(.5*(du**2).sum(-1,keepdims=True)*h,1)],1)],-1); oG[f]=Sg.x; sw=(Sc.x[ci]*cw[...,None]).sum(1)*np.clip(dp[:,2:]/7,0,2)**1.5; oD[f]=np.c_[sw,-.2*np.abs(sw[:,0]),-Sd.x[:,1],Sd.x[:,0],0*sw[:,0],.06+.07*np.hypot(*wd.T)]; oC[f]=Sc.x; oP[f]=Sp.x; oF[f]=Sf.x; oH[f]=h1
        pz=pad[:,:2]+Sk.x; oK[f]=np.c_[Sk.x,look(h1,pz),look(sy,pz),-look(sx,pz),Sr.x[:,0],0*padr]; fz=flo[:,:2]+Sk.x[near]; oL[f]=np.c_[Sk.x[near],look(h1,fz),-Sl.x[:,1]+look(sy,fz)*.5,Sl.x[:,0]-look(sx,fz)*.5,0*fz[:,0],0*fz[:,0]]; oN[f]=np.c_[N-dia[:,:2],Nz,Nt[:,1],-Nt[:,0],Na,Nz]
        oE[f]=np.c_[lp,la,lyaw+.6*la*~down,go,on,lt]
        if f%60==0: print(f,'limb',np.abs(d[0]).max().round(3),'tip',np.abs(b).max().round(3),'root',np.abs(U).max().round(3),'h',np.abs(h1).max().round(4),'diya',np.abs(N-dia[:,:2]).max().round(3),flush=True)

# ---- draw ----
def sway_mesh(V,top,q,H0): k=np.clip((V[:,2:]-.5)/H0,0,2)**1.7; o=V.copy(); o[:,:2]+=q*k; return o
class Film:
    def __init__(s):
        s.o={n:np.load(f'{D}/{n}.npy',mmap_mode='r') for n in ('dT0','dT1','dT2','dT3','dS','dR','dG','dD','dC','dP','dF','h','dK','dL','dN','dE')}; s.c=dict(np.load(D+'/col.npz')); from scipy.spatial import cKDTree
        t=cKDTree(G['sprP']); s.sid={k:t.query(IM[k].reshape(-1,3,4)[:,:,3])[1] for k in IM if '|patte' in k}
        s.gof={}; a=0
        for k in IM:
            if base(k.split('|')[1]) in ('ghaas','sarkanda'): s.gof[k]=a; a+=len(IM[k])
        a=0; s.dof={}
        for k in IM:
            if base(k.split('|')[1])=='grove': s.dof[k]=a; a+=len(IM[k])
        a=0; s.kof={}
        for k in IM:
            if base(k.split('|')[1])=='kamalpatte': s.kof[k]=a; a+=len(IM[k])
        s.cell=np.array([[x,y] for x in np.arange(-64,64,6) for y in np.arange(30,68,6)],float); V=MV['grovewood']; d,i=cKDTree(s.cell).query(V[:,:2],k=4); w=1/(d+.5)**2; s.gw=(i,w/w.sum(1,keepdims=True)); s.palm=[n for l,n in MESH if base(n)=='palm']; s.pw=[n for l,n in MESH if base(n)=='palmwood']; s.dona=[n for l,n in MESH if base(n)=='dona']
        wd=np.concatenate([G[f'T{i}P'].reshape(-1,3) for i in range(3)]+[(G[f'T{i}P'][:,1:]*.5+G[f'T{i}P'][:,:-1]*.5).reshape(-1,3) for i in range(3)]); tp=G['stP'][:,0]; d,i=cKDTree(wd).query(tp); s.snap=np.where((d>.10)[:,None],wd[i]-tp,0)[:,None]; print('roots tied back to a branch',int((d>.10).sum()),'furthest',d.max().round(2))
        L=cv2.imread(D+'/lut.png',-1)[...,::-1].astype(f4)/65535; s.L=np.ascontiguousarray(L[::-1].reshape(40,40,40,3))
        r=np.random.default_rng(8); s.waves=[]
        for l in np.geomspace(.16,3.2,34): k=TAU/l; a=r.normal(.12,.75); s.waves.append((k*np.cos(a),k*np.sin(a),.0062*l**.95*r.uniform(.5,1.4)/1.,r.random()*TAU,np.sqrt(9.81*k+7.3e-5*k**3)))
        s.lf=[(k,int(i)) for k,i in (('s0',20+21*3),('s1',20+21*5),('s2',20+21*2))]; s.leafc=np.median(s.c['ci|patte0|s0'],0); q=r; s.fly=dict(p=np.stack([q.uniform(-11,10,60),q.uniform(-2.5,9,60),q.uniform(.35,3.2,60)],-1),a=q.random((60,9))*TAU,f=q.uniform(.1,.35,(60,9)),b=q.uniform(.5,1.1,60))
        s.ss=SS; s.rgb=np.empty((H*SS,W*SS,3),f4); s.z=np.empty((H*SS,W*SS),f4); s.e=np.empty((H*SS,W*SS),f4); s.my=int(H*.60); s.mr=np.empty(((H-s.my)*SS,W*SS,3),f4); s.mzz=np.empty(((H-s.my)*SS,W*SS),f4); s.me=s.mzz.copy(); s.moon=G['moon'].astype(f4)
        yy,xx=np.mgrid[0:H,0:W].astype(f4); rr=np.hypot((xx-W/2)/W,(yy-H/2)/H*.8); s.vig=(1-.55*np.clip(rr-.32,0,1)**1.3*1.6)[...,None]; n=np.random.default_rng(3).random((64,64)).astype(f4); s.fog=cv2.resize(n,(2048,512),interpolation=cv2.INTER_CUBIC); s.fog=cv2.GaussianBlur(s.fog,(0,0),9)
    def verts(s,n,f):
        V=MV[n]; o=s.o
        if n=='tana': a=V.copy(); i=int(G['shellN'][0]); m=11*40*22; a[i:i+m]+=np.repeat(o['dT0'][f].reshape(-1,3),22,0); a[i+m:i+m+110*20*10]+=np.repeat(o['dT1'][f].reshape(-1,3),10,0); return a
        if n=='tehni': return cont(V+np.concatenate([np.repeat(o['dT2'][f].reshape(-1,3),6,0),np.repeat(o['dT3'][f].reshape(-1,3),4,0)]),f4)
        if n in ('jata0','jata1'): return cont(V+np.repeat((o['dR'][f]+s.snap)[G['sti'+n[-1]]].reshape(-1,3),5,0),f4)
        if n=='grovewood': i,w=s.gw; q=(o['dC'][f][i]*w[...,None]).sum(1); a=V.copy(); a[:,:2]+=q*np.clip(V[:,2:]/7,0,2)**1.5; return a
        if n in s.pw: return sway_mesh(V,0,o['dP'][f][s.pw.index(n)],11.)
        if n in s.palm:
            j=s.palm.index(n); a=sway_mesh(V,0,o['dP'][f][j],11.); c=V.reshape(34,-1,3); ct=c[:,:2].mean((0,1)); r=np.linalg.norm(c-ct,axis=-1,keepdims=True); q=o['dF'][f][j*34:j*34+34][:,None]; b=np.concatenate([q*(r/2.2)**2*.5,-.28*np.abs(q[...,:1])*(r/2.2)**2*np.sin(np.arange(34)*1.7)[:,None,None]],-1); return cont(a+b.reshape(-1,3),f4)
        if n in s.dona or base(n)=='lau':
            j=s.dona.index(n.replace('lau','dona')); q=o['dN'][f][j]; c=(MV[s.dona[j]].max(0)+MV[s.dona[j]].min(0))/2; c[2]=0; e=V-c
            if base(n)=='lau':                                        # the flame: buoyant, shivers, leans with the wind
                t=f/FPS; z=np.clip((e[:,2]-.05)/.085,0,1.2); u,v=wind(np.array([c[0]]),np.array([c[1]]),np.array([.15]),t); fl=1+.13*np.sin(TAU*7.3*t+j*2.1)+.09*np.sin(TAU*11.7*t+j*4)+.07*np.sin(TAU*3.1*t+j); e=e.copy(); e[:,2]=.05+(e[:,2]-.05)*1.25*fl*(1-.05*np.hypot(u,v)[0]); e[:,:2]*=1.45; e[:,0]+=z**1.6*(.010*u[0]+.008*np.sin(TAU*5.3*t+j*3-z*2.5)); e[:,1]+=z**1.6*(.010*v[0])
            ca,sa=np.cos(q[5]),np.sin(q[5]); e=np.c_[e[:,0]*ca-e[:,1]*sa,e[:,0]*sa+e[:,1]*ca,e[:,2]] if base(n)=='dona' else e; r=np.array([q[3],q[4],0]); e=e+np.cross(r,e); return cont(e+c+[q[0],q[1],q[2]-.006],f4)
        return V
    def scene(s,f,mir):
        o=s.o; t=f/FPS; Z0=np.zeros
        for ly in LAYERS:
            if ly=='kamal' and 0: continue
            tex(ly)
            for l,n in MESH:
                if l==ly: mesh(n,s.verts(n,f),s.c['cm|'+n],s.c['vm|'+n],0 if base(n)=='dona' else 1)
            for l,a,c,kd,nt,n1 in INST:
                if l!=ly: continue
                k=f'inst|{a}|{c}'; N=len(IM[k]); b=base(a)
                if b.startswith('patte'): d=o['dS'][f][s.sid[k]]
                elif b in ('ghaas','sarkanda'): g=o['dG'][f][s.gof[k]:s.gof[k]+N]; hh=.30 if b=='ghaas' else 1.0; sc=np.linalg.norm(IM[k][:,[2,6,10]],axis=1)*hh; d=np.c_[Z0((N,3)),g*.8,0*sc,1/np.maximum(sc,.1)*(1 if b=='ghaas' else .7)]
                elif b=='grove': d=o['dD'][f][s.dof[k]:s.dof[k]+N]
                elif b=='kamalpatte': d=o['dK'][f][s.kof[k]:s.kof[k]+N]
                else: d=o['dL'][f]
                inst(kd,nt,n1,c,IM[k],cont(d,f4),t,len(a)*31+ord(c[-1]),s.c['c'+k[1:].replace('nst|','i|') if 0 else 'ci|'+a+'|'+c],s.c['vi|'+a+'|'+c],0 if b in('kamalpatte','kamal') else 1)
        # leaves in the air and on the water
        E=o['dE'][f]
        for j in np.where((E[:,5]>0)|(E[:,6]>0))[0]:
            n,i=s.lf[j%3]; v=MV[n][i:i+21]; v=v-v.mean(0); yw=E[j,4]; a=E[j,3]; ry=lambda v,q:np.c_[v[:,0]*np.cos(q)+v[:,2]*np.sin(q),v[:,1],v[:,2]*np.cos(q)-v[:,0]*np.sin(q)]
            if E[j,6]: v=v*[1,1,.25]
            else: v=ry(v,.9*np.sin(a)); v=np.c_[v[:,0],v[:,1]*np.cos(a*.7)-v[:,2]*np.sin(a*.7),v[:,1]*np.sin(a*.7)+v[:,2]*np.cos(a*.7)]
            v=np.c_[v[:,0]*np.cos(yw)-v[:,1]*np.sin(yw),v[:,0]*np.sin(yw)+v[:,1]*np.cos(yw),v[:,2]]+E[j,:3]; F=MF[n]; F=F[((F>=i)&(F<i+21)).all(1)]-i; F=cont(F,np.int32); v=cont(v,f4); c=cont(np.tile(s.leafc*(1.9,2.3,1.5),(21,1))*(1+.5*np.abs(np.cos(a))),f4); C.draw_mesh(21,p_(v),p_(v),len(F),p_(F),p_(c),None,0,F_(0),F_(0))
        for l in s.dona: n=l.replace('dona','lau'); V=s.verts(n,f); C.draw_mesh(len(V),p_(V),p_(V),len(MF[n]),p_(MF[n]),p_(np.zeros((len(V),3),f4)),None,0,F_(1.),F_(0))
    def frame(s,f):
        ss=s.ss; w,h=W*ss,H*ss; cam(0); p=cam(1,f,ss); t=f/FPS
        s.mzz[:]=1e9; s.me[:]=0; C.set_target(w,h,s.my*ss,p_(s.mr),p_(s.mzz),p_(s.me),1,2); s.scene(f,1); tex('plate'); C.fill_sky()
        s.z[:]=1e9; s.e[:]=0; C.set_target(w,h,0,p_(s.rgb),p_(s.z),p_(s.e),0,2); s.scene(f,0)
        tex('plate'); C.fill_sky(); hh=np.ascontiguousarray(s.o['h'][f]); dx=26/520; gx=cv2.Sobel(hh,cv2.CV_32F,1,0,scale=1/(8*dx)); gy=cv2.Sobel(hh,cv2.CV_32F,0,1,scale=1/(8*dx))
        wv=np.array([(a,b,c,(ph-om*t)%TAU) for a,b,c,ph,om in s.waves],f4); X,Y=np.meshgrid(np.linspace(-13,13,64),np.linspace(-9,6,32)); u,v=wind(X,Y,0*X+.3,t-.5); s.wa=.82*getattr(s,'wa',0)+.18*np.hypot(u,v) if hasattr(s,'wa') and 0 else sum(np.hypot(*wind(X,Y,0*X+.3,t-.25*i)) for i in range(1,7))/6; amp=cont(.07+.22*np.clip(s.wa/2.6,0,1.6)**1.5,f4)
        C.water(p_(cont(G['gr'],f4)),601,301,p_(cont(G['grb'],f4)),p_(gx),p_(gy),521,301,p_(np.array([-13,13,-9,6],f4)),len(wv),p_(wv),p_(amp),p_(s.mr),p_(s.mzz),p_(s.me),w,(H-s.my)*ss,s.my*ss,p_(s.moon),F_(26.))
        a=np.empty((H,W,3),f4); e=np.empty((H,W),f4); zz=s.z[::ss,::ss]
        C.down2(p_(s.rgb),w,h,3,p_(a)); C.down2(p_(s.e),w,h,1,p_(e)); return s.finish(a,e,zz,p,t,f)
    def finish(s,a,e,z,p,t,f):
        # mist lying on the pond, drifting with the wind
        yy=(np.arange(H)-H/2)/FX; dist=np.minimum(z,60); m=s.fog; sh=int(t*26); fg=np.roll(m,sh,1)[:H//2+20,:W//2]; fg=cv2.resize(fg[:256,:960]*.6+np.roll(m,int(t*41)+700,1)[200:456,:960]*.4,(W,H)); hz=np.array([R0[1]@[0,0,1]]); band=np.exp(-((np.arange(H)-725)/75.)**2)[:,None]; k=(np.clip((fg-.40)*3.,0,1)*band*np.clip((dist-11)/18,0,1)*.42)[...,None]; a=a*(1-k)+k*np.array([.050,.085,.155],f4)
        a=cont(a,f4); C.lut(p_(a),H*W,p_(s.L),40); a=np.clip(a,0,1)
        # film finish (same numbers as the still)
        q=cv2.resize(np.clip(a-.62,0,1),(W//4,H//4),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(q,(0,0),9)*.6+cv2.GaussianBlur(q,(0,0),38)*.8; a=1-(1-a)*(1-np.clip(cv2.resize(b,(W,H))*.42,0,1)); L=a.mean(-1,keepdims=True); a=L+(a-L)*.96; a=np.clip(a*np.array((.80,.93,1.12),f4)*.92,0,1); g=.42; a=np.where(a<g,g*(a/g)**1.14,1-(1-g)*((1-a)/(1-g))**1.14)
        # flames and their light
        fl=np.clip(e,0,1); rf=np.clip(-e,0,1)
        def paint(a,m,glow):
            core=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))),(0,0),.8)[...,None]; n=cv2.GaussianBlur(m,(0,0),.7)[...,None]; a=a*(1-n)+n*(np.array([1.,.50,.10],f4)*(1-core)+core*np.array([1.,.88,.52],f4)); sm=cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(sm,(0,0),2.)*1.1+cv2.GaussianBlur(sm,(0,0),8)*2.6+cv2.GaussianBlur(sm,(0,0),26)*2.2; return 1-(1-a)*(1-np.clip(cv2.resize(g,(W,H))*glow,0,.85)[...,None]*np.array([1.,.40,.06],f4))
        a=paint(a,fl,1.6+.18*np.sin(TAU*6.1*t)+.15*np.sin(TAU*9.7*t+1)); a=paint(a,rf,.9)
        # fireflies: wander, blink, and shine in the water
        Y=s.fly; q=Y['p']+np.stack([.55*np.sin(TAU*Y['f'][:,i]*t+Y['a'][:,i])+.28*np.sin(TAU*2.3*Y['f'][:,i+3]*t+Y['a'][:,i+3]) for i in range(3)],-1)*[1.2,.8,.5]; q[:,2]=np.maximum(q[:,2],.2); on=np.clip(np.sin(TAU*Y['f'][:,6]*1.3*t+Y['a'][:,6])*1.6-.2,0,1)**1.5*Y['b']; lay=np.zeros((H//2,W//2),f4)
        for sg in (1,-1):
            c=(q*[1,1,sg]-p)@R0.T; d=-c[:,2]; x=W/2+FX*c[:,0]/d; y=H/2-FX*c[:,1]/d
            for i in range(len(q)):
                X,Yy=int(x[i]),int(y[i])
                if not(8<X<W-8 and 8<Yy<H-8) or on[i]<.02: continue
                if sg>0 and d[i]>z[Yy,X]+.02: continue
                if sg<0 and (e[Yy,X]>0 or not(abs(z[Yy,X]-P0[2]/max(1e-3,-(R0[0]@[0,0,0] + (-R0[2]+R0[1]*(-(Yy-H/2)/FX))[2])))<.6)): continue
                cv2.circle(lay,(int(x[i]*8),int(y[i]*8)),int(8*max(.8,15/d[i])),float(on[i])*(1 if sg>0 else .30),-1,cv2.LINE_AA,4)
        la=cv2.GaussianBlur(lay,(0,0),.7)+cv2.GaussianBlur(lay,(0,0),4)*2.2+cv2.GaussianBlur(lay,(0,0),14)*2.; la=cv2.resize(la,(W,H)); a=1-(1-a)*(1-np.clip(la,0,.95)[...,None]*np.array([.78,1.,.35],f4))
        a=a*s.vig; a=a+.30*(a-cv2.GaussianBlur(a,(0,0),1.1))+(np.random.default_rng(f).normal(0,.0045,(H,W,1))).astype(f4); return (np.clip(a[...,::-1],0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    c=sys.argv[1]
    if c=='prep': prep()
    if c=='sim': sim()
    if c in('draw','still'):
        import time; F=Film(); a,b,q=(int(sys.argv[2]),int(sys.argv[2])+1,1) if c=='still' else map(int,sys.argv[2:5]); os.makedirs(D+'/fr',exist_ok=True)
        for f in range(a,b,q): t=time.time(); im=F.frame(f); cv2.imwrite(f'{D}/fr/{f:04d}.jpg' if c=='draw' else f'/tmp/st{f}.png',im,*([[1,97]] if c=='draw' else [])); print(f,round(time.time()-t,2),flush=True)
