"""Scene 4: khandhar mandir. A banyan that swallowed a brick shrine; roots pour down the walls; misty morning."""
import sys; from kit import *
W,H,SPP=(int(v) for v in sys.argv[1:4]); s=reset(); rng=np.random.default_rng(57)
gr=lambda x,y: .7*np.exp(-(x*x+(y)**2)/22.)+.13*noise2(x,y,3,3,.05)+.03*noise2(x,y,4,3,.3)
G0=.62; ZT=5.3
hw=lambda z: np.interp(z,[0,.35,.36,.6,.61,2.9,2.91,3.1,3.11,ZT,ZT+.3],[2.45,2.45,2.3,2.3,2.1,2.1,2.28,2.28,2.02,1.35,.9])   # half width of the shrine by height
sq=lambda th: 1/((np.abs(np.cos(th))**9+np.abs(np.sin(th))**9)**(1/9))
surf=lambda th,z: hw(np.maximum(z-G0,0)*1.)*sq(th)+.03
brk=stone('eent',((.23,.095,.045),(.36,.16,.075),(.46,.25,.13)),.012,.55,2.4)
C,S,A=[],[],[]; h=.085
for k in range(int(ZT/h)):
    z=k*h; w=float(hw(z)); n=int(2*w/.27)
    for side in range(4):
        a=side*np.pi/2; u=(np.arange(n)+.5+(.5 if k%2 else 0))/n*2*w-w; u=u[np.abs(u)<w-.04]; m=rng.random(len(u))>(.035+.10*(z>3.6)+.05*(z<.5)); pz=z*np.ones(len(u))
        if side==3: m&=~((np.abs(u)<.52)&(z>.36)&(z<.36+1.65+np.sqrt(np.clip(.27-u*u,0,1))))      # arched door faces the camera
        u=u[m]; d=w-.10+rng.normal(0,.012,len(u))-.05*(rng.random(len(u))<.08); C.append(np.stack([np.cos(a)*d-np.sin(a)*u,np.sin(a)*d+np.cos(a)*u,G0+z+h/2+0*u],-1)); S.append(np.stack([0*u+.22,0*u+2*w/n*.955,0*u+h*.86],-1)); A.append(0*u+a+rng.normal(0,.014,len(u)))
v,f,q=boxes(np.concatenate(C),np.concatenate(S),np.concatenate(A),rng,.004); mesh('eentein',v,f,brk,attrs={'lr':q},smooth=False); mor=stone('gaara',((.10,.07,.045),(.17,.12,.08),(.25,.19,.13)),.02,.6)
zz=np.linspace(0,ZT+.1,60); V=[]; 
for z in zz: w=float(hw(z))-.135; V+=[(-w,-w,z+G0),(w,-w,z+G0),(w,w,z+G0),(-w,w,z+G0)]
F=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for i in range(59) for j in range(4) if not(j==0 and .40<zz[i]<2.15)]+[(236,237,238,239)]; mesh('bheetar',V,F,mor,smooth=False)
v=[]; f=[]; sm=.62   # wall beside the door, and the dark room
for x0,x1 in ((-1.97,-.5),(.5,1.97)): o=len(v); v+=[(x0,-1.965,G0+.3),(x1,-1.965,G0+.3),(x1,-1.965,G0+2.3),(x0,-1.965,G0+2.3),(x0 if x0>0 else x1,-1.2,G0+.3),(x0 if x0>0 else x1,-1.2,G0+2.3)]; i=0 if x0>0 else 1; f+=[(o,o+1,o+2,o+3),(o+i,o+4,o+5,o+(3 if i==0 else 2))]
mesh('chaukhat',v,f,mor,smooth=False)
# stone lamp niche glow
dy=plain('lau',None,emit=(1,.42,.10),es=90); cl=plain('diya',(.40,.15,.07),.8)
for x,y in ((-.16,-1.45),(.15,-1.6)): lathe('diya',[(0,0),(.045,0),(.085,.04),(.07,.04),(.02,.015)],cl,(x,y,G0+.38),24); lathe('lau',[(0,.12),(.008,.10),(.015,.07),(.010,.05),(0,.042)],dy,(x,y,G0+.38),10)
v,f,q=boxes(np.array([[0,-2.5,G0+.13],[0,-2.95,G0-.05],[0,-3.4,G0-.22],[0,-1.9,G0+.33]]),np.array([[1.7,.5,.24],[2.1,.5,.24],[2.5,.5,.24],[1.2,.9,.1]]),np.array([0,.02,-.03,0])); bevel(mesh('seedhi',v,f,stone('pathar',((.13,.11,.09),(.22,.19,.15),(.31,.28,.23)),.02,.75),attrs={'lr':q},smooth=False),.035,3)
B=bark(light=(.30,.215,.145),dark=(.065,.042,.028),moss=.5,dust=(.25,.16,.09),dusth=.9); J=rootmat(); tw=bark('tw',light=(.27,.21,.16),moss=.3,dusth=.01); Lf=leafmat()
zc=G0+ZT+1.3; D=(-np.pi/2,.36,G0+3.6)
tk=lambda th,z: (.95+(1.5*sq(th)-.95)*np.exp(-(np.maximum(z-G0-ZT,0)/1.0)**1.6))*(1+(.16*np.sin(th*5+1)+.07*np.sin(th*8))*np.clip((z-G0-ZT)/.6,0,1))
drip=lambda th: .12+.55*(.5+.5*np.sin(th*7+1.2*np.sin(th*3)))**2
cr=lambda th,z: np.sqrt(np.clip(1-(np.maximum(z-zc+.1,0)/.75)**2,.0004,1))*np.where(z>G0+ZT,tk(th,z)+0*z,np.maximum(surf(th,z)+.16-(G0+ZT-z)*drip(th),.5))
limbs=[dict(p=(np.cos(a)*.5,np.sin(a)*.5,zc-.3+q),az=a,e0=e,e1=f_,L=l,r=r,we=.30,wa=.5) for a,q,e,f_,l,r in ((-.15,-.3,.22,-.05,11,.36),(-.75,.1,.42,.05,10,.33),(-1.75,.5,.6,.1,8,.28),(-2.55,.0,.38,.0,10.5,.35),(3.1,-.4,.16,-.08,11.5,.37),(2.3,.2,.5,.1,10,.32),(1.5,.3,.6,.15,9,.3),(.65,.1,.5,.1,10.5,.33),(-2.0,.9,1.2,.5,7.5,.36),(.2,.9,1.15,.45,8,.36),(1.9,1.,1.2,.5,7,.33))]
top=lambda x,y: 8.2+6.6*np.sqrt(np.clip(1-(x*x+y*y)/14.5**2,0,1))+1.0*noise2(x,y,7,2,.11); T,spr=crown(rng,limbs,up=.5,dens=1.25,top=top,droop=.05,zmin=3.)
ms=[shell(cr,(0,0),G0+ZT-1.5,zc+.6,k=360,n=170),tubes(*T[0][:2],22,.03,rng,lobes=.06),tubes(*T[1][:2],10,.03,rng)]
def pour(n,rr,wd,top_,run): 
    th=rng.uniform(0,TAU,n); r=rr*rng.uniform(.35,1,n); return tubes(*cords(rng,lambda t,z:np.where(z>G0+ZT+.05,tk(t,z),np.minimum(surf(t,z),9)),(0,0),th,top_(n),r,gr,run=run,wander=wd,part=D,n=70,f0=.9),12,.04,rng,lobes=.08)
ms+=[pour(26,.10,.3,lambda n:rng.uniform(zc-.5,zc+.35,n),(.5,2)),pour(13,.23,.34,lambda n:rng.uniform(zc-.6,zc+.4,n),(1.5,5)),pour(40,.115,.42,lambda n:rng.uniform(zc-1.0,zc+.3,n),(.8,4)),pour(80,.042,.5,lambda n:rng.uniform(2.6,zc-.8,n),(.3,2))]
q,_=pillars(rng,T[0],7,gr,W=(.06,.16),m=(3,9),t=(.45,.85),keep=lambda x,y,z:np.hypot(x,y)>4.4 and y>-3.2); ms+=q
st=curtains(rng,T[:2],170,gr,frac=(.15,.55),keep=lambda x,y,z:np.hypot(x,y)>3.2)
wood('tana',ms,B); wood('tehni',[tubes(*T[2][:2],6),tubes(*T[3][:2],4)],tw); wood('jata',[tubes(*st,5,.05,rng)],J); scatter('patte',[sprig(f's{i}',rng,Lf,tw) for i in range(4)],*spr,rng=rng); print(len(spr[0]))
land(gr,-60,60,-13,110,320,340,dirt(a=(.15,.095,.05),b=(.27,.18,.10),green=.7,gcol=(.055,.085,.02)),power=1.8)
G=grassmat(a=(.03,.075,.012),b=(.11,.19,.03),dryness=.12); pth=lambda x,y:np.abs(x-.5*np.sin(y*.3))>.8+.4*noise2(x,y,5,2,.3)
field(rng,40000,lambda r,n:(lambda Y:r.uniform(-1,1,n)*(8+(Y+12)*.7)),lambda r,n:-12+48*r.random(n)**1.6,gr,G,keep=lambda x,y:((np.abs(x)>2.6)|(np.abs(y)>2.6))&(pth(x,y)|(y>-2)),size=(.4,1.3),h=.26)
bs=[sprig(f'b{i}',rng,leafmat('bel',((.022,.07,.012),(.045,.12,.018),(.09,.18,.025)),old=0),tw,k=8,L=.13,length=.32) for i in range(3)]; P,Dn=[],[]
for x,y,R,m in ((-3.1,-2.6,.95,700),(-4.2,-2.2,.8,450),(-2.4,-3.3,.6,320),(3.3,-2.4,.7,420),(4.3,-1.5,1.,600),(-6.5,0,1.2,600),(7.2,1.5,1.3,600),(2.7,-3.0,.42,200)): v=nrm(rng.normal(size=(m,3))); v[:,2]=np.abs(v[:,2]); P.append(v*R*rng.uniform(.6,1,(m,1))+[x,y,gr(x,y)-.05]); Dn.append(v+[0,0,.2])
th=rng.uniform(0,TAU,420); z=G0+ZT*rng.random(420)**.7; keep=(noise2(th*2,z,31,2,.35)>.18); r=surf(th,z)+.04; P.append(np.stack([r*np.cos(th),r*np.sin(th),z],-1)[keep]); Dn.append(np.stack([np.cos(th),np.sin(th),-.5+0*th],-1)[keep])   # creepers on the wall
P=np.concatenate(P); scatter('bel',bs,P,np.concatenate(Dn),rng.uniform(.7,1.2,len(P)),rng=rng)
n=3500; a=rng.random(n)*TAU; r=11*rng.random(n)**.6; P=np.stack([r*np.cos(a),r*np.sin(a)],-1); litter(rng,P[(np.abs(P)>2.6).any(1)],gr)
m=90; a=rng.uniform(-2.9,.2,m); r=rng.uniform(2.8,5.5,m); v,f,q=boxes(np.stack([r*np.cos(a),r*np.sin(a),gr(r*np.cos(a),r*np.sin(a))+.02],-1),np.stack([0*a+.12,0*a+.24,0*a+.075],-1),rng.random(m)*6,rng,.006); mesh('tooti',v,f,brk,attrs={'lr':q},smooth=False)
grove(rng,[(x,rng.uniform(24,32),rng.uniform(1.6,2.6)) for x in np.linspace(-34,36,24)],leafmat('neeche',old=0),tw,gr,per=420,L=.30)
grove(rng,[(x,rng.uniform(26,70),rng.uniform(4,8)) for x in rng.uniform(-50,50,30)],leafmat('door',old=0),tw,gr,per=1100,L=.34)
for x,y,h in ((-19,30,11),(-16,36,13),(21,38,12)): palm(rng,x,y,h,Lf,tw,gr)
world(math.radians(20),math.radians(150),.17,sun=11,sun_col=(1,.72,.42),sun_size=.7,dust=2.,cloud=.3,tint=(1,.95,.86),ccol=(2.2,1.9,1.5),cdark=(1.2,1.1,1.)); haze(.0048,(1,.93,.80),.68,box=((-60,60),(-13.5,110),(-1,14)))
camera((2.3,-12.4,1.45),(.15,0,4.5),lens=26); render('mandir.png',W,H,SPP,.95)
