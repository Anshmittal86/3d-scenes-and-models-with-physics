"""Sheets of paper, vinyl and cloth in wind, for any scene split by drishya.py. Metres, z up; a wall is the plane y = 0 with the viewer at y < 0.
W = World(gust=[(t, m/s)...], direction=(dx, dy), wall=0 or None, ground=0 or None, poles=[(x, y, r, z0, z1)])
s = W.sheet('mela', top_left, right, down, glue=lambda u, v: J, pins=[(u, v)], ...)      then  W.run(seconds)  and  Film(scene, W).frame(i)"""
import ctypes, os, subprocess, json, numpy as np, cv2
from purana import purana, LIST
HERE=os.path.dirname(os.path.abspath(__file__)); f4=np.float32; D=ctypes.c_double; P=ctypes.c_void_p; TAU=2*np.pi
SO=os.path.join(os.getcwd(),'libkaagaz.so')
if not os.path.exists(SO) or os.path.getmtime(SO)<os.path.getmtime(HERE+'/kaagaz.c'): subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-shared','-fPIC','-w',HERE+'/kaagaz.c','-o',SO,'-lm'])
C=ctypes.CDLL(SO); F_=ctypes.c_float; FPS=30
class St(ctypes.Structure): _fields_=[(k,ctypes.c_int) for k in 'n nd nb nt nm ncy nst ng'.split()]+[(k,P) for k in 'x v im m di dL dc dS da bi bk bh b0 by ti ta tp G anc gh dmg gl eg modes gust'.split()]+[(k,D) for k in 'gt0 gdt wall ground'.split()]+[(k,P) for k in 'off cyl st'.split()]+[(k,D) for k in 'mu c dirx diry rho trav'.split()]+[('fpin',P),('nsp',ctypes.c_int),('sp',P),('spd',P),('cps',P)]
pp=lambda a: a.ctypes.data_as(P)
# bending stiffness (N m) grows with the cube of thickness: newsprint 45 g/m2, poster 80 to 110, vinyl flex 340
def stiff(gsm): return 4.0e-5*(gsm/45.)**2.6 if gsm<200 else 2.2e-3
def crm(n,r):
    """Catmull-Rom matrix: n+1 nodes -> n*r+1 smooth points."""
    M=np.zeros((n*r+1,n+1))
    for k in range(n*r+1):
        x=k/r; i=min(int(x),n-1); t=x-i; w=[-.5*t+t*t-.5*t**3,1-2.5*t*t+1.5*t**3,.5*t+2*t*t-1.5*t**3,-.5*t*t+.5*t**3]
        for q,j in zip(w,(i-1,i,i+1,i+2)):
            if j<0: M[k,0]+=2*q; M[k,1]-=q
            elif j>n: M[k,n]+=2*q; M[k,n-1]-=q
            else: M[k,j]+=q
    return M
class World:
    def __init__(s,gust,direction=(1,0),wall=None,ground=None,poles=(),seed=1,trav=.55,turb=.34,mu=.45,air=1.2,drag=.25):
        s.r=np.random.default_rng(seed); s.X=[];s.M=[];s.IM=[];s.DI=[];s.DL=[];s.DC=[];s.DS=[];s.BI=[];s.BK=[];s.BH=[];s.B0=[];s.BY=[];s.TI=[];s.TA=[];s.TP=[];s.GG=[];s.GH=[];s.EG=[];s.OF=[];s.ST=[];s.SP=[];s.SPD=[];s.n=0; s.pieces=[]; s.pinned=[]; s.moves=[]; s.events=[]
        g=np.array(gust,float); s.gdt=.05; s.gt=np.interp(np.arange(0,60,s.gdt),g[:,0],g[:,1]); d=np.array(direction,float); s.dir=d/np.linalg.norm(d); s.wall=wall; s.grd=ground; s.poles=np.array(poles,float).reshape(-1,5); s.trav=trav; s.mu=mu; s.air=air; s.drag=drag
        m=[]                                                                # eddies from 2.5 m down to 15 cm, carried along by the wind
        for l in np.geomspace(.15,2.5,14): k=TAU/l; a=s.r.uniform(-.7,.7); e=s.r.uniform(-.7,.7); kv=k*np.array([np.cos(a)*s.dir[0]-np.sin(a)*s.dir[1],np.cos(a)*s.dir[1]+np.sin(a)*s.dir[0],np.sin(e)]); A=turb*(l/2.5)**.33*.62; m.append([*kv,k*np.cos(a)*s.r.uniform(1.6,3.6),s.r.random()*TAU,*(s.r.normal(0,1,3)*[1,1,.8]*A*.6),s.r.random()*6])
        s.modes=np.array(m)
    # cs, csh: stretch and shear compliance (paper 2e-7, 2e-6; cloth gives more on the bias); por: share of the wind an open weave lets through
    def grid(s,tex,P0,e1,e2,w,h,nx,ny,gsm,u0=0,u1=1,v0=0,v1=1,glue=None,off=.0012,curl=0.,warp=None,yield_=22.,tag=None,wr=.0006,shape=None,B=None,trans=None,gloss=.03,strength=0.,r=3,cs=2e-7,csh=2e-6,por=0.):
        P0,e1,e2=(np.array(a,float) for a in (P0,e1,e2)); I,J=np.meshgrid(np.arange(nx+1),np.arange(ny+1)); U=u0+(u1-u0)*I/nx; Vv=v0+(v1-v0)*J/ny
        if warp: U,Vv=warp(U,Vv)
        Rs=np.stack([U*w,Vv*h],-1); X=P0+Rs[...,:1]*e1+Rs[...,1:]*e2; 
        if shape is not None: X=shape(U,Vv,X)
        N=(nx+1)*(ny+1); idx=s.n+np.arange(N).reshape(ny+1,nx+1); s.n+=N; s.X.append(X.reshape(-1,3)); rho=gsm/1000.; m=np.zeros((ny+1,nx+1)); hx,hy=(u1-u0)*w/nx,(v1-v0)*h/ny; B=B or stiff(gsm)
        a=hx*hy*np.ones((ny,nx)); 
        for di in (0,1):
            for dj in (0,1): m[dj:ny+dj,di:nx+di]+=a*rho/4
        s.M.append(m.ravel()); s.IM.append(1/m.ravel())
        def link(A,Bb,c): l=np.linalg.norm(Rs[A[0],A[1]]-Rs[Bb[0],Bb[1]],axis=-1); s.DI.append(np.stack([idx[A],idx[Bb]],-1)); s.DL.append(l); s.DC.append(np.full(len(l),c)); s.DS.append(np.full(len(l),strength))
        jj,ii=J.ravel(),I.ravel(); q=ii<nx; link((jj[q],ii[q]),(jj[q],ii[q]+1),cs); q=jj<ny; link((jj[q],ii[q]),(jj[q]+1,ii[q]),cs); q=(ii<nx)&(jj<ny); link((jj[q],ii[q]),(jj[q]+1,ii[q]+1),csh); link((jj[q],ii[q]+1),(jj[q]+1,ii[q]),csh)
        def bend(dj,di,hh,k):
            q=(ii-di>=0)&(ii+di<=nx)&(jj-dj>=0)&(jj+dj<=ny); t=np.stack([idx[jj[q]-dj,ii[q]-di],idx[jj[q],ii[q]],idx[jj[q]+dj,ii[q]+di]],-1); c=curl(U[jj[q],ii[q]],Vv[jj[q],ii[q]],di) if callable(curl) else np.full(len(t),curl*(1 if di else .6)); s.BI.append(t); s.BK.append(np.full(len(t),k)); s.BH.append(np.full(len(t),hh)); s.B0.append(c*np.ones(len(t))); s.BY.append(np.full(len(t),yield_))
        bend(0,1,hx,B*hy/hx**3); bend(1,0,hy,B*hx/hy**3)
        a=idx[:-1,:-1].ravel(); b=idx[1:,:-1].ravel(); c=idx[:-1,1:].ravel(); d=idx[1:,1:].ravel(); t=np.concatenate([np.stack([a,b,c],-1),np.stack([c,b,d],-1)]); s.TI.append(t); s.TA.append(np.full(len(t),hx*hy/2*(1-por))); s.TP.append(np.tile([s.r.random()*TAU,TAU/max(.22,.55*max(w,h))],(len(t),1)))
        g=np.zeros((ny+1,nx+1)) if glue is None else np.asarray(glue(U,Vv))*np.ones_like(U); s.GG.append(g.ravel()); s.GH.append(np.full(N,(hx+hy)/2)); G=(g>0).astype(float); e=np.zeros((ny+1,nx+1,3))
        Gp=np.pad(G,1,mode='edge'); e+=((Gp[1:-1,:-2]-Gp[1:-1,2:])[...,None]*e1+(Gp[:-2,1:-1]-Gp[2:,1:-1])[...,None]*e2); l=np.linalg.norm(e,axis=-1,keepdims=True); s.EG.append(np.where(l>0,e/np.maximum(l,1e-9),0).reshape(-1,3)); s.OF.append(off+(.009*(g<=0).ravel() if glue is not None else 0.)*np.ones(N))                     # a loose flap lies over the pasted part, never through it
        nw=cv2.GaussianBlur(s.r.normal(size=(ny*r+1,nx*r+1)).astype(f4),(0,0),1.6); nw=nw/nw.std()*wr; NX,NY=nx*r+1,ny*r+1; k=np.arange(NX*NY).reshape(NY,NX); a,b,c,d=(q.ravel() for q in (k[:-1,:-1],k[1:,:-1],k[:-1,1:],k[1:,1:])); A,Bm=crm(ny,r),crm(nx,r); UV=np.stack([A@U@Bm.T,A@Vv@Bm.T],-1).reshape(-1,2)
        s.pieces.append(dict(tex=tex,idx=idx,A=A,B=Bm,F=np.concatenate([np.stack([a,b,c],-1),np.stack([c,b,d],-1)]).astype(np.int32),UV=UV.astype(f4),nw=nw,trans=trans if trans is not None else (.34 if gsm<60 else .20 if gsm<100 else .13),gloss=gloss,tag=tag,over=.02 if glue is not None else 0.,e=(e1,e2)))
        return idx
    def sheet(s,design,P0,right=(1,0,0),down=(0,0,-1),size=None,cell=.022,age=.4,seed=None,fold=None,torn=0.,pins=(),pinforce=0.,split=None,splitforce=.5,strips=None,tag=None,tilt=0.,tex=None,**k):
        """One printed sheet. split = (u at top, wobble, start v): a tear line from the bottom edge upward that rips when pulled."""
        d=LIST[design]; w,h=size or (d['w']/1000,d['h']/1000); k.setdefault('gsm',d['gsm']); seed=seed or len(s.pieces)+3; T=tex or ('p',design,age,seed,fold,torn); r_,d_=np.array(right,float),np.array(down,float)
        if tilt: c,q=np.cos(tilt),np.sin(tilt); r_,d_=r_*c+d_*q,d_*c-r_*q
        nx,ny=max(6,int(round(w/cell))),max(6,int(round(h/cell))); tag=tag or design
        if strips:
            n,vs=strips; mm=2; nx=n*mm; ny=max(6,int(round(h*vs/cell))); I=[s.grid(T,P0,r_,d_,w,h,nx,ny,v1=vs,tag=tag,**k)]; ns=max(3,int(round(h*(1-vs)/cell)))
            for i in range(n): q=s.grid(T,P0,r_,d_,w,h,mm,ns,u0=i/n,u1=(i+1)/n,v0=vs,tag=tag,**{**k,'glue':None,'curl':s.r.uniform(-1,3)}); s.join(I[0][-1,i*mm:(i+1)*mm+1],q[0],0); s.hinge(I[0][-2,i*mm:(i+1)*mm+1],q[0],q[1],stiff(k['gsm'])*.5*(w/nx)/cell**3,cell); I.append(q)
        elif split:
            us,wob,_=split; c=max(2,int(round(nx*us))); rr=np.random.default_rng(seed); z=np.cumsum(rr.normal(0,1,ny+1)); z=(z-np.linspace(z[0],z[-1],ny+1)); z=z/np.abs(z).max()*wob; zz=lambda V:np.interp(V,np.linspace(0,1,ny+1),z)
            I=[s.grid(T,P0,r_,d_,w,h,c,ny,u1=us,warp=lambda U,V:(U+zz(V)*(U/us)**2,V),tag=tag,**k),s.grid(T,P0,r_,d_,w,h,nx-c,ny,u0=us,warp=lambda U,V:(U+zz(V)*((1-U)/(1-us))**2,V),tag=tag,**k)]; s.join(I[0][:,-1],I[1][:,0],splitforce if not callable(splitforce) else splitforce(np.linspace(0,1,ny+1))); s.zip=sum(len(d) for d in s.DI)-ny-1,ny+1; s.tearline=(us,z)
        else: I=[s.grid(T,P0,r_,d_,w,h,nx,ny,tag=tag,**k)]
        for u,v in pins: s.pin(I[0][int(round(v*(I[0].shape[0]-1))),int(round(u*(I[0].shape[1]-1)))],pinforce)
        return I
    def join(s,a,b,S): a,b=np.ravel(a),np.ravel(b); s.DI.append(np.stack([a,b],-1)); s.DL.append(np.zeros(len(a))); s.DC.append(np.full(len(a),1e-7)); s.DS.append(np.ones(len(a))*S)
    def tie(s,a,b,L,S=0.,comp=1e-5): s.DI.append(np.array([[a,b]])); s.DL.append(np.array([L])); s.DC.append(np.array([comp])); s.DS.append(np.array([float(S)]))
    def hinge(s,a,b,c,k,h): s.BI.append(np.stack([a,b,c],-1)); n=len(a); s.BK.append(np.full(n,k)); s.BH.append(np.full(n,h)); s.B0.append(np.zeros(n)); s.BY.append(np.full(n,30.))
    def pin(s,i,force=0.): s.pinned.append((int(i),force))
    def node(s,p,m=0.,off=.0): s.X.append(np.array([p],float)); s.M.append(np.array([m])); s.IM.append(np.array([1/m if m>0 else 0.])); s.GG.append(np.zeros(1)); s.GH.append(np.ones(1)); s.EG.append(np.zeros((1,3))); s.OF.append(np.array([off])); s.n+=1; return s.n-1
    def apart(s,A,B,d):
        """Keep cloth points A[i] and B[i] at least d apart (two layers of one garment, a fold): cheap self-collision where it matters."""
        A,B=np.ravel(A),np.ravel(B); s.SP.append(np.stack([A,B],-1)); s.SPD.append(np.full(len(A),float(d)))
    def stack(s,A,B): s.ST.append(np.stack([np.ravel(A),np.ravel(B)],-1))
    def at(s,t,fn): s.events.append((t,fn))
    def run(s,sec,warm=.8,sub=36,sweeps=5,log=True):
        c=lambda a,w=None: np.ascontiguousarray(np.concatenate(a),float); a=s.arr=dict(x=c(s.X),im=c(s.IM),m=c(s.M),dL=c(s.DL),dc=c(s.DC),dS=c(s.DS),bk=c(s.BK),bh=c(s.BH),b0=c(s.B0),by=c(s.BY),ta=c(s.TA),tp=c(s.TP),G=c(s.GG),gh=c(s.GH),eg=c(s.EG),off=c(s.OF)); a['v']=np.zeros_like(a['x']); a['anc']=a['x'].copy(); a['modes']=s.modes; a['gust']=s.gt; a['fpin']=np.zeros_like(a['x']); ic=lambda q:np.ascontiguousarray(np.concatenate(q),np.int32)
        a['di']=ic(s.DI); a['bi']=ic(s.BI); a['ti']=ic(s.TI); a['st']=ic(s.ST) if s.ST else np.zeros((0,2),np.int32); a['sp']=ic(s.SP) if s.SP else np.zeros((0,2),np.int32); a['spd']=c(s.SPD) if s.SPD else np.zeros(0); a['da']=np.ones(len(a['dL']),np.uint8); a['gl']=(a['G']>0).astype(np.uint8); a['dmg']=np.zeros(s.n+len(a['dL'])); a['cyl']=s.poles.copy()
        for i,_ in s.pinned: a['im'][i]=0
        w=St(); w.n=s.n; w.nd=len(a['dL']); w.nb=len(a['bk']); w.nt=len(a['ta']); w.nm=len(s.modes); w.ncy=len(s.poles); w.nst=len(a['st']); w.nsp=len(a['sp']); w.ng=len(s.gt)
        for k in a:
            if hasattr(w,k): setattr(w,k,pp(a[k]))
        w.gt0=0; w.gdt=s.gdt; w.wall=1e9 if s.wall is None else s.wall; w.ground=-1e9 if s.grd is None else s.grd; w.mu=s.mu; w.c=s.drag; w.dirx,w.diry=s.dir; w.rho=s.air; w.trav=s.trav; s.w=w; nf=int(sec*FPS); s.H=np.empty((nf,s.n,3),f4); s.rip=[]; dt=1/FPS/sub; g0=int(a['gl'].sum()); m0=dict(s.pinned); fm={}; ev=sorted(s.events,key=lambda e:e[0])
        C.step.argtypes=[P,D,D,ctypes.c_int,ctypes.c_int]
        hold=a['G'].copy(); hs=a['dS'].copy(); a['G'][:]=hold*1e4; a['dS'][:]=0          # nothing lets go while the sheets settle
        for f in range(-int(warm*FPS),nf):
            if f==0: a['G'][:]=hold; a['dS'][:]=hs; a['dmg'][:]=0
            t=max(f,0)/FPS if f>=0 else 0.
            while ev and f>=0 and t>=ev[0][0]: ev.pop(0)[1](s,a)
            for mv in s.moves: mv(a,f/FPS)
            C.step(ctypes.byref(w),f/FPS if f>=0 else 0.,dt,sub,sweeps)
            for i,S in s.pinned:
                if S>0 and a['im'][i]==0: p=np.linalg.norm(a['fpin'][i]); fm[i]=.7*fm.get(i,0)+.3*p
                if S>0 and a['im'][i]==0 and f>0 and fm[i]>S: a['im'][i]=1/a['m'][i]; log and print(f'  {f/FPS:.1f}s pin gone ({fm[i]:.2f} N)')
            if not np.isfinite(a['x']).all(): raise SystemExit(f'blew up at frame {f}')
            if f>=0: s.H[f]=a['x']; s.rip.append(1-a['da'][s.zip[0]:sum(s.zip)].mean() if hasattr(s,'zip') else 0)
            if log and f%45==0 and f>=0: e=np.linalg.norm(a['x'][a['di'][:,0]]-a['x'][a['di'][:,1]],axis=1); q=(a['dL']>0)&(a['da']>0); print(f'  {f/FPS:4.1f}s wind {np.interp(t,np.arange(len(s.gt))*s.gdt,s.gt):4.1f} glued {int(a["gl"].sum())}/{g0} snapped {int((a["da"]==0).sum())} stretch {np.abs(e[q]/a["dL"][q]-1).max():.3f} vmax {np.abs(a["v"]).max():.1f}',flush=True)
        return s
def normals(V,F):
    n=np.zeros_like(V); e=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    for k in range(3):
        for c in range(3): n[:,c]+=np.bincount(F[:,k],e[:,c],len(V))
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
_tx={}; cont=lambda a: np.ascontiguousarray(a,f4)
def texture(T,line=None):
    key=repr(((T[0],T[2]) if T[0]=='k' else T,line if line is None else (line[0],float(line[1].sum()))))   # 'k': ('k', (front, back), name) - cloth made elsewhere, keyed by name
    if key in _tx: return _tx[key]
    if T[0]=='p': a,b=purana(*T[1:])
    else: a,b=T[1]
    a,b=a.copy(),b.copy()
    if line is not None:                                                 # white fibres show along the rip, on both lips
        h,w=a.shape[:2]; v=np.linspace(0,1,len(line[1])); x=(line[0]+np.interp(np.arange(h)/h,v,line[1]))*w; n=cv2.GaussianBlur(np.random.default_rng(3).random((h,w)).astype(f4),(0,0),2.5); d=np.abs(np.arange(w)[None]-x[:,None]); l=np.clip(1.4-d/(w*.011*(.2+6*np.abs(n-.5)+.5)),0,1)[...,None]; line_=(a[...,:3],l); a[...,:3]=a[...,:3]*(1-l)+.82*l
    def mip(q): h,w=q.shape[:2]; W,H=2*w*h+64,1; o=np.zeros((W,4),f4); o[:w*h]=q.reshape(-1,4); C.mip_build(pp(o),w,h); return o,w,h
    _tx[key]=(mip(a.astype(f4)),mip(b.astype(f4))); return _tx[key]
class Film:
    """Draws a World over a scene folder made by drishya.py (sky.exr, sun.exr, probe.exr, geo.npz, lut.png)."""
    def __init__(s,scene,worlds,ss=2,cam=None,half=2.6,centre=None):
        import OpenEXR; s.D=scene; s.W=worlds if isinstance(worlds,list) else [worlds]; s.ss=ss
        def exr(n): ch=OpenEXR.File(f'{scene}/{n}.exr').channels(); a=[v.pixels for k,v in ch.items()][0]; return np.ascontiguousarray(a[...,:3].astype(f4))
        s.sky,s.sun,s.pr=exr('sky'),exr('sun'),exr('probe'); s.h,s.w=s.sky.shape[:2]; g=np.load(scene+'/geo.npz'); s.g=g; M=g['cam']; s.R=M[:3,:3].T; s.P=M[:3,3]; s.fx=float(g['lens'][0]/g['lens'][1])*s.w; s.meta=g['meta']; L=s.meta[:3]; s.L=(L/np.linalg.norm(L)).astype(f4); s.LC=s.meta[3:6].astype(f4); n=s.meta[6:9]; c=np.array(centre if centre is not None else s.meta[9:12])
        s.V=np.ascontiguousarray(g['V'],f4); s.F=np.ascontiguousarray(g['F'],np.int32); s.cs=np.ascontiguousarray(g['Vc'],f4); s.csF=np.ascontiguousarray(g['Fc'],np.int32)
        def frame(d): r=np.cross([0,0,1.],d); r=np.array([1.,0,0]) if np.linalg.norm(r)<.05 else r/np.linalg.norm(r); u=np.cross(d,r); return np.concatenate([r/half,u/half,d,c]).astype(f4)
        s.sb,s.ab=frame(s.L.astype(float)),frame(np.array(n,float)); s.SN=2048; s.SM,s.SS,s.SA=(np.empty((s.SN,s.SN),f4) for _ in range(3)); s.SS[:]=-1e9; s.light(); C.cast(1,pp(s.cs),len(s.cs),pp(s.csF),len(s.csF))
        s.cam(1); s.dep=np.full((s.h,s.w),1e9,f4); C.set_target(s.w,s.h,None,pp(s.dep)); C.depth_mesh(pp(s.V),len(s.V),pp(s.F),len(s.F)); s.rgb=np.empty((s.h*ss,s.w*ss,3),f4); s.z=np.empty((s.h*ss,s.w*ss),f4)
        l=cv2.imread(scene+'/lut.png',-1)[...,::-1].astype(f4)/65535; s.lut=np.ascontiguousarray(l[::-1].reshape(40,40,40,3)); s.extra=None
    def solid(s,rgb): a=np.ones((8,8,4),f4); a[...,:3]=rgb; return texture(('s',(a,a),tuple(rgb)))
    def ball(s,p,r,tx,n=10,gloss=.5):
        """A small sphere (drawing pin, clip head) as an extra mesh."""
        t,q=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,TAU,2*n)); N=np.stack([np.sin(t)*np.cos(q),np.sin(t)*np.sin(q),np.cos(t)],-1).reshape(-1,3); i=np.arange(2*n*n).reshape(2*n,n); a,b,c,d=(x.ravel() for x in (i[:-1,:-1],i[1:,:-1],i[:-1,1:],i[1:,1:])); return cont(N*r+p),cont(N),np.full((len(N),2),.5,f4),np.concatenate([np.stack([a,b,c],-1),np.stack([c,b,d],-1)]).astype(np.int32),tx,0.,gloss
    def tube(s,P,r,tx,k=7,gloss=.05):
        import grow; V,F,U,_,_=grow.tubes(np.asarray(P,float)[None],np.full((1,len(P)),r),k); F=np.concatenate([F[:,:3],F[:,[0,2,3]]]).astype(np.int32); n=normals(V,F); return cont(V),cont(n),np.full((len(V),2),.5,f4),F,tx,0.,gloss
    def cam(s,k): a=np.concatenate([s.R.ravel(),s.P,[s.fx*k,s.w/2*k,s.h/2*k]]).astype(f4); C.set_cam(pp(a))
    def light(s): C.set_light(pp(s.L),pp(s.LC),s.SN,pp(s.SM),pp(s.SS),pp(s.SA),pp(s.sb),pp(s.ab),pp(s.pr),s.pr.shape[0])
    def geo(s,f):
        o=[]
        for w in s.W:
            X=w.H[min(f,len(w.H)-1)].astype(float)
            for p in w.pieces:
                q=X[p['idx']]; V=np.stack([p['A']@q[...,c]@p['B'].T for c in range(3)],-1); V=V.reshape(-1,3); n=normals(V,p['F']); V=V+n*p['nw'].reshape(-1,1); n=normals(V,p['F']); o.append((p,np.ascontiguousarray(V,f4),np.ascontiguousarray(n,f4),getattr(w,'tearline',None) if p['tag']=='tear' and w.rip[min(f,len(w.rip)-1)]>.04 else None))
        return o
    def linear(s,f):
        ss=s.ss; s.light(); s.SM[:]=-1e9; s.SA[:]=-1e9; G=s.geo(f); E=s.extra(f) if s.extra else []
        for p,V,n,_ in G: C.cast(0,pp(V),len(V),pp(p['F']),len(p['F'])); C.cast(2,pp(V),len(V),pp(p['F']),len(p['F']))
        for V,n,UV,F,tx,tr,gl in E: C.cast(0,pp(V),len(V),pp(F),len(F)); C.cast(2,pp(V),len(V),pp(F),len(F))
        s.cam(ss); s.z[:]=1e9; z=cv2.resize(s.dep,(s.w*ss,s.h*ss),interpolation=cv2.INTER_NEAREST); s.z[:]=z+.004; keep=s.z.copy(); C.set_target(s.w*ss,s.h*ss,pp(s.rgb),pp(s.z))
        for p,V,n,l in G: (a,w,h),(b,w2,h2)=texture(p['tex'],l); C.sheet(pp(V),pp(n),pp(p['UV']),len(V),pp(p['F']),len(p['F']),pp(a),w,h,pp(b),w2,h2,F_(p['trans']),F_(p['gloss']),F_(1.+p['over']))
        for V,n,UV,F,tx,tr,gl in E: (a,w,h),(b,w2,h2)=tx; C.sheet(pp(V),pp(n),pp(UV),len(V),pp(F),len(F),pp(a),w,h,pp(b),w2,h2,F_(tr),F_(gl),F_(1.))
        s.z[s.z==keep]=1e9; C.ground(pp(s.sky),pp(s.sun),pp(s.dep),s.w,s.h,ss); a=cv2.resize(np.minimum(s.rgb,6),(s.w,s.h),interpolation=cv2.INTER_AREA); return a
    def frame(s,f,sat=1.12,con=1.12,bloom=.18,warm=(1.02,1.,.96)):
        a=s.linear(f); x=np.clip((np.log2(np.maximum(a,1e-6)/.18)+12)/19*39,0,38.999); i=x.astype(int); u=x-i; o=0
        for c in range(8): k=[(c>>b)&1 for b in range(3)]; w=np.prod([u[...,b] if k[b] else 1-u[...,b] for b in range(3)],0); o=o+s.lut[i[...,0]+k[0],i[...,1]+k[1],i[...,2]+k[2]]*w[...,None]
        a=o.astype(f4); q=cv2.resize(np.clip(a-.7,0,1),(s.w//4,s.h//4),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(q,(0,0),10*s.h/1080); a=1-(1-a)*(1-np.clip(cv2.resize(b,(s.w,s.h))*bloom,0,1)); L=a.mean(-1,keepdims=True); a=np.clip((L+(a-L)*sat)*np.array(warm,f4),0,1); g=.45; a=np.where(a<g,g*(a/g)**con,1-(1-g)*((1-a)/(1-g))**con)
        y,x=np.mgrid[0:s.h,0:s.w].astype(f4); r=np.hypot((x-s.w/2)/s.w,(y-s.h/2)/s.h*.8); a=a*(1-.8*np.clip(r-.34,0,1)**1.3)[...,None]; a=a+.28*(a-cv2.GaussianBlur(a,(0,0),1.1))+np.random.default_rng(f).normal(0,.005,(s.h,s.w,1)).astype(f4); return (np.clip(a[...,::-1],0,1)*255+.5).astype(np.uint8)
