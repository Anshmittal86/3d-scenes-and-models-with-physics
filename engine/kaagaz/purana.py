"""Weather a clean print: yellowed paper, faded sun-bleached ink, misprint, stains, fold and crease lines, torn white edges, rain streaks.
purana(name, age 0..1, seed, fold=(rows,cols), torn=0..1) -> front RGBA, back RGBA (float 0..1, linear light)"""
import json, os, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); LIST=json.load(open(HERE+'/chhap/list.json')); f4=np.float32
lin=lambda a: np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(f4)
def fbm(h,w,r,s0,n=5,ax=1.):
    o=np.zeros((h,w),f4); amp=1.; t=0
    for i in range(n):
        s=s0/2**i; g=r.random((int(h/s)+3,int(w*ax/s)+3)).astype(f4); g=cv2.resize(g,(int(g.shape[1]*s/ax)+1,int(g.shape[0]*s)+1),interpolation=cv2.INTER_CUBIC)[:h,:w]; o+=g*amp; t+=amp; amp*=.55
    return o/t
def load(n): a=cv2.imread(f'{HERE}/chhap/{n}.png',-1).astype(f4)/255; return a[...,[2,1,0,3]] if a.shape[2]==4 else np.dstack([a[...,::-1],np.ones(a.shape[:2],f4)])
def purana(n,age=.4,seed=1,fold=None,torn=0.,scale=1.):
    r=np.random.default_rng(seed); d=LIST[n]; a=load(n); a=cv2.resize(a,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA) if scale!=1 else a; h,w=a.shape[:2]; c=a[...,:3].copy(); k=w/900
    news=d['gsm']<50; stock=np.array([.90,.87,.79] if news else [.965,.955,.925],f4)
    # ink: slight misregister between plates, dots missing on cheap stock, bleached by sun (reds and yellows go first)
    s=(1.1 if not d.get('paint') else 0)*k*(.4+age); M=lambda x,y:np.float32([[1,0,x],[0,1,y]])
    for ch,(x,y) in enumerate(r.normal(0,s,(3,2))): c[...,ch]=cv2.warpAffine(c[...,ch],M(x,y),(w,h),borderMode=cv2.BORDER_REPLICATE)
    g=fbm(h,w,r,14*k,4); fib=fbm(h,w,r,3*k,2); ink=1-c.min(-1); c=c+(stock-c)*np.clip((g-.60)*5*age+(fib-.62)*1.6*age,0,.8)[...,None]*.8
    fade=age*(.18+.5*fbm(h,w,r,500*k,3)); L=c.mean(-1,keepdims=True); bl=np.array([.95,.45,.22],f4) if 0 else np.array([.80,.62,.45],f4); c=c*(1-fade[...,None]*bl*.9)+stock*fade[...,None]*bl*.9; c=c*(1-.25*age)+L*.25*age
    # paper: yellow toward the edges, water marks with a dark rim, dust
    yy,xx=np.mgrid[0:h,0:w].astype(f4); e=np.minimum.reduce([xx,yy,w-xx,h-yy])/(90*k); y=np.clip(1-e,0,1)*.5+fbm(h,w,r,260*k,4)-.15; c*=1-np.clip(y*age*(1.25 if news else .9),0,1)[...,None]*np.array([.10,.20,.42],f4)
    for _ in range(int(3*age+r.random())): q=fbm(h,w,r,220*k,4)+.45*np.exp(-(((xx-r.random()*w)/(200*k))**2+((yy-r.random()*h)/(200*k))**2)); t=q-.82; c*=1-(np.clip(1-np.abs(t)/.012,0,1)*.28+np.clip(t*20,0,1)*.10)[...,None]*age*np.array([.6,.85,1.2],f4)
    st=fbm(h,w,r,46*k,4,.02) if h>w else 0; c*=1-np.clip((st-.6)*.8,0,.2)[...,None]*age*np.array([.5,.6,.7],f4) if h>w else 1
    c*=(1-.05*(fib-.5)-.05*(g-.5)*age)[...,None]
    # folds: the ink cracks white along them
    H=np.zeros((h,w),f4)
    if fold:
        for i in range(1,fold[0]): p=h*i/fold[0]+2*k*np.sin(xx[0]/w*9); q=np.exp(-((yy-p[None])/(2.0*k))**2); H=np.maximum(H,q)
        for i in range(1,fold[1]): p=w*i/fold[1]; q=np.exp(-((xx-p)/(2.0*k))**2); H=np.maximum(H,q)
        cr=np.clip(H*(1.4*g+.1),0,1)[...,None]; c=c*(1-cr*.75)+stock*.96*cr*.75; c*=1-cv2.GaussianBlur(H,(0,0),5*k)[...,None]*.10
    for _ in range(int(age*9)):                                     # small random creases
        p=r.random(2)*[w,h]; t=r.random()*3.14; l=r.uniform(50,260)*k; q=(p+l*np.array([np.cos(t),np.sin(t)])); m=np.zeros((h,w),np.uint8); cv2.line(m,tuple(map(int,p)),tuple(map(int,q)),255,max(1,int(k)),cv2.LINE_AA); m=cv2.GaussianBlur(m,(0,0),.7*k)/255.; c=c*(1-m[...,None]*.5)+stock*m[...,None]*.5
    al=a[...,3].copy()
    if torn>0:                                                       # bites out of the edge, with a white fibrous lip where the print layer tore away
        q=e*90*k-(np.clip(fbm(h,w,r,170*k,6)-.5,0,1)*520*torn+3*torn*(fib-.3))*k*1.; al*=np.clip(q/1.2+.5,0,1); lip=np.clip(1-(q-1)/((3+16*g)*k*torn+.5),0,1)*(g>.40); lip=cv2.GaussianBlur(lip.astype(f4),(0,0),.8)[...,None]; c=c*(1-lip)+stock*.99*lip
    b=np.ones_like(c)*stock*.97; sh=cv2.GaussianBlur(c[:,::-1],(0,0),2.2*k); b*=1-(1-sh/stock).clip(0,1)*(.30 if news else .24); b*=.93-.16*np.clip((cv2.GaussianBlur(g,(0,0),6*k)-.5)*4,0,1)[...,None]*np.array([.5,.8,1.1],f4); b*=1-np.clip(y[:,::-1]*age,0,1)[...,None]*np.array([.10,.2,.42],f4); b*=(1-.07*(g-.5))[...,None]
    if d.get('back'): b=purana(d['back'],age,seed+50,fold,0,scale)[0][:,:,:3]; b=np.clip(b,0,None); return np.dstack([lin(np.clip(c,0,1)),al]),np.dstack([b,al[:,::-1]])
    return np.dstack([lin(np.clip(c,0,1)),al]),np.dstack([lin(np.clip(b,0,1)),al[:,::-1]])
if __name__=='__main__':
    srgb=lambda a:(np.where(a<.0031308,a*12.92,1.055*np.clip(a,1e-9,1)**(1/2.4)-.055)*255).clip(0,255).astype(np.uint8); o=[]
    for n,g,s,f,t in (('film',.35,3,(4,2),.1),('mela',.6,4,(2,2),.5),('dangal',.8,5,(2,2),.8),('naukri',.5,6,None,.2),('akhbar',.6,7,(2,2),.15),('tota',.5,8,(2,2),0),('akhbar2',.6,7,(2,2),0)):
        a,b=purana(n,g,s,f,t); a=cv2.resize(a,(int(a.shape[1]*900/a.shape[0]),900),interpolation=cv2.INTER_AREA); al=a[...,3:]; o.append(srgb(a[...,:3]*al+.12*(1-al)))
    cv2.imwrite('/tmp/a.jpg',np.hstack(o)[...,::-1],[1,92])
