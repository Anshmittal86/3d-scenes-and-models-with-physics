"""Scene 3: jatayon ka jungle. Inside an old banyan: giant level limbs on hundreds of root pillars, a path, sunbeams."""
import sys; from kit import *
W,H,SPP=(int(v) for v in sys.argv[1:4]); s=reset(); rng=np.random.default_rng(41)
path=lambda y: 1.2*np.sin(y*.16+.5)+.035*y+.3
gr=lambda x,y: .14*noise2(x,y,3,3,.05)+.03*noise2(x,y,4,3,.3)-.10*np.exp(-((x-path(y))/1.1)**2)
B=bark(light=(.36,.285,.21),dark=(.085,.058,.04),moss=.6,dust=(.30,.16,.09),dusth=.9); J=rootmat(old=(.34,.24,.16),new=(.42,.19,.09)); tw=bark('tw',light=(.26,.20,.15),moss=.2,dusth=.01)
Lf=leafmat(cols=((.025,.075,.012),(.055,.14,.018),(.13,.21,.02)),trans=.55,tcol=(.42,.58,.03))
L=lambda p,az,l,r,e0=.03,e1=.05,we=.16,wa=.34: dict(p=p,az=az,e0=e0,e1=e1,L=l,r=r,we=we,wa=wa)
limbs=[L((-9,3.0,3.5),-.02,19,.40,.0,-.02,.07,.16),L((-11,9,4.6),-.12,22,.44,.04,.0),L((8.5,5.5,3.9),2.55,20,.42,.08,.1),L((9,13,5.2),3.0,22,.40,.03,.05),L((-8,17,4.5),.25,22,.38),L((4,24,5.),2.2,20,.36),L((6.8,1.0,4.9),1.75,24,.36,.1,.0),L((-5.6,-1.,4.4),1.45,26,.36,.1,.02),L((-4,30,5),-.3,20,.35),L((9,30,5),2.8,22,.35),L((-12,24,5),.1,24,.35),L((3.4,16,4.6),.9,15,.32,.4,.1),L((-3,12,4.2),2.2,15,.34,.4,.1),L((2,36,5),3.3,20,.35),L((-6,38,5),.1,22,.35)]
top=lambda x,y: 9.6+1.2*noise2(x,y,7,2,.09); T,spr=crown(rng,limbs,up=.85,dens=.95,top=top,l1=.30,zmin=4.6)
ms=[tubes(*T[0][:2],26,.025,rng,lobes=.05),tubes(*T[1][:2],10,.03,rng)]
free=lambda x,y,z:(abs(x-path(y))>1.25+.02*y) and not (y<3.5 and abs(x-.2)<3.6)
q,feet=pillars(rng,T[0],80,gr,W=(.09,.34),m=(5,15),t=(.03,.97),gap=1.15,keep=free,k=9); ms+=q
# the old heart of the tree: a wall of fused roots on the right
def heart(cx,cy,R,zt,nc,seed):
    f=lambda th,z:(R*(1+.5*np.exp(-np.maximum(z,0)/.8)))*(1+.22*np.sin(th*5+seed+.3*z)+.10*np.sin(th*9+2*seed))
    return [shell(f,(cx,cy),-.4,zt)]+trunk(rng,f,zt+.3,gr,nc,zt*.8,.17,(.6,3),wander=.3,c=(cx,cy))
ms+=heart(5.6,6.2,.95,4.6,60,1.)+heart(-5.9,10.5,.85,5.,50,2.2)+heart(-2.5,24,.8,5.,40,3.)
for x,y,w,m in ((-5.3,-2.2,.34,13),(5.35,-1.6,.30,12),(4.4,.9,.16,7),(-3.5,4.8,.2,9)): z=under(np.array([x,y,7.]),top); p=np.array([x*.96,y,6.2]); ms.append(tubes(*bundle(rng,p,np.array([x,y,gr(x,y)]),m,w,gr,np.array([1,.2,0])),12,.04,rng,lobes=.06))
for q in limbs:
    for k_,w in ((0,.42),(1,.2)):
        p=np.array(q['p'],float) if k_==0 else T[0][0][limbs.index(q),-1]
        if free(*p): ms.append(tubes(*bundle(rng,p+[0,0,.5*(1-k_)],np.array([p[0],p[1],gr(p[0],p[1])]),16 if k_==0 else 7,w,gr,np.array([np.cos(q['az']),np.sin(q['az']),0])),10,.04,rng))
st=curtains(rng,T[:2],520,gr,frac=(.2,.92),r=(.005,.017),keep=lambda x,y,z:free(x,y,z) or z>4,along=.4); C2=pillars(rng,T[1],46,gr,W=(.03,.09),m=(2,7),gap=.7,keep=lambda x,y,z:free(x,y,z) and z<8.5,k=7)[0]
wood('tana',ms,B); wood('patle',C2,B); wood('tehni',[tubes(*T[2][:2],6),tubes(*T[3][:2],4)],tw); wood('jata',[tubes(*st,5,.05,rng)],J)
scatter('patte',[sprig(f's{i}',rng,Lf,tw,L=.2,k=10) for i in range(4)],*spr,rng=rng); print(len(spr[0]),len(feet))
land(gr,-40,40,-9,90,320,420,dirt(a=(.24,.10,.05),b=(.40,.20,.11),green=.25,gcol=(.09,.12,.03)),power=1.6)
G=grassmat(a=(.03,.085,.012),b=(.12,.22,.03),dryness=.12); on=lambda x,y:(np.abs(x-path(y))>1.0+.35*noise2(x,y,12,3,.35))
field(rng,42000,lambda r,n:(lambda Y:r.uniform(-1,1,n)*(7+(Y+8)*.62)),lambda r,n:-7.5+50*r.random(n)**1.5,gr,G,keep=lambda x,y:on(x,y)&(noise2(x,y,9,3,.12)>-.12),size=(.35,1.),h=.17,k=34,w=.004,R=.09)
n=9000; y=-7+45*rng.random(n)**1.5; x=rng.uniform(-1,1,n)*(7+(y+8)*.6); k=(np.abs(x-path(y))>.75)|(rng.random(n)<.10); k&=(noise2(x,y,15,3,.18)>-.25)|(rng.random(n)<.15); litter(rng,np.stack([x[k],y[k]],-1),gr,L=.17)
# low bushes
bs=[sprig(f'b{i}',rng,leafmat('jhaadi',((.04,.12,.015),(.08,.20,.02),(.17,.30,.03)),old=0,trans=.5),tw,k=10,L=.10,length=.3) for i in range(2)]; P,D=[],[]
for x,y,R in ((-3.6,1.2,.55),(-4.6,2.2,.7),(3.3,9.5,.6),(-3.6,15,.7),(5.2,16,.8),(3.1,.6,.42)): v=nrm(rng.normal(size=(300,3))); v[:,2]=np.abs(v[:,2]); P.append(v*R*rng.uniform(.6,1,(300,1))*[1.2,1.2,.9]+[x,y,gr(x,y)]); D.append(v+[0,0,.3])
P=np.concatenate(P); scatter('jhaadi',bs,P,np.concatenate(D),rng.uniform(.7,1.2,len(P)),rng=rng)
grove(rng,[(x,rng.uniform(44,52),rng.uniform(1.8,3)) for x in np.linspace(-40,40,24)],leafmat('neeche',old=0),tw,gr,per=420,L=.32)
grove(rng,[(x,rng.uniform(52,75),rng.uniform(5,8)) for x in rng.uniform(-45,45,22)],leafmat('door',old=0),tw,gr,per=900,L=.36)
world(math.radians(42),math.radians(38),.26,sun=17,sun_col=(1,.74,.42),sun_size=.5,dust=1.5,cloud=0); haze(.0052,(1,.95,.82),.72,box=((-40,40),(-9.5,90),(-1,11)))
camera((-.15,-6.8,1.55),(.55,8,2.75),lens=25); render('van.png',W,H,SPP,.75)
