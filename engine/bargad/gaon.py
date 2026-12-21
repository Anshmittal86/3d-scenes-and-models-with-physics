"""Scene 2: gaon ka chabutra. One pale fluted trunk on a round stone platform, red-brown root tufts, sacred thread."""
import sys; from kit import *
W,H,SPP=(int(v) for v in sys.argv[1:4]); s=reset(); rng=np.random.default_rng(23)
gr=lambda x,y: .10*noise2(x,y,3,3,.03)+.03*noise2(x,y,4,3,.3)
PH=.78; on=lambda x,y: 0*x+PH-.04
def surf(th,z):
    z_=z; z=np.maximum(z-PH,0); lob=.5+.5*np.sin(th*6+.9*np.sin(th*2+2)+z*.2); return (.50+.42*np.exp(-z/.38)+.05*z)*(1+(.42*np.exp(-z/.8)+.10)*(lob**1.5-.5))*np.sqrt(np.clip(1-(np.maximum(z_-3.75,0)/.75)**2,.0004,1))
B=bark(light=(.46,.385,.30),dark=(.15,.105,.075),moss=.15,dust=(.40,.27,.17),dusth=1.6); J=rootmat(old=(.40,.25,.15),new=(.56,.20,.07)); tw=bark('tw',light=(.30,.25,.19),moss=0,dusth=.01); Lf=leafmat()
zc=4.0; limbs=[dict(p=(np.cos(a)*.3,np.sin(a)*.3,zc-.5+q),az=a,e0=e,e1=f,L=l,r=r,we=.2) for a,q,e,f,l,r in ((-2.9,.1,.75,.12,9,.30),(-2.1,.5,.85,.2,8,.24),(-1.1,.2,.7,.15,8,.25),(-.25,.0,.62,.1,9.5,.31),(.7,.4,.8,.2,9,.26),(1.7,.3,.7,.15,9,.27),(2.5,.6,.9,.2,8.5,.25),(.2,1.,1.3,.5,7,.28),(3.4,.9,1.25,.45,7,.26))]
top=lambda x,y: 5.2+5.6*np.sqrt(np.clip(1-(x*x+y*y)/12.5**2,0,1))+.8*noise2(x,y,7,2,.13); T,spr=crown(rng,limbs,up=.55,dens=1.25,top=top)
ms=[shell(surf,(0,0),PH-.3,zc+.49),tubes(*T[0][:2],20,.03,rng,lobes=.05),tubes(*T[1][:2],10,.03,rng)]+[tubes(*(lambda q:(q[0]+[0,0,0],q[1]))(cords(rng,lambda t,z:surf(t,z+PH)-.01,(0,0),rng.random(26)*TAU,rng.uniform(.5,3.2,26),rng.uniform(.03,.10,26),lambda x,y:0*x+PH*1.,run=(.25,1.1),wander=.25)),10,.04,rng,lobes=.08)]
# tufts: thick shaggy mop round the fork and along the limbs
mop=[]; a=rng.random(430)*TAU; tp=np.stack([np.cos(a)*.56,np.sin(a)*.56,rng.uniform(zc-1.0,zc+.5,430)],-1); tp[:,:2]*=(1+.25*(tp[:,2:]-zc+1)); mop.append(strands(rng,tp,rng.uniform(.5,2.1,430),rng.uniform(.004,.013,430),.3,sway=.035)); mop.append(curtains(rng,T[:2],150,on,m=(5,24),frac=(.15,.48),keep=lambda x,y,z:np.hypot(x,y)<8)); big=strands(rng,tp[:16]+[0,0,.3],rng.uniform(1.4,2.6,16),rng.uniform(.014,.028,16),.35,sway=.04)
wood('tana',ms,B); wood('tehni',[tubes(*T[2][:2],6),tubes(*T[3][:2],4)],tw); wood('jata',[tubes(np.concatenate([q[0] for q in mop]),np.concatenate([q[1] for q in mop]),5,.05,rng),tubes(*big,7,.05,rng)],J)
scatter('patte',[sprig(f's{i}',rng,Lf,tw,L=.19) for i in range(4)],*spr,rng=rng); print(len(spr[0]))
# sacred thread
t=np.linspace(0,1,900); tp=[]
for j in range(5): a=t*TAU*rng.integers(9,15)+rng.random()*6; z=PH+rng.uniform(.75,1.0)+t*rng.uniform(.3,.75)+.035*np.sin(a*1.0+j); r=surf(a,z)+.016; tp.append(np.stack([r*np.cos(a),r*np.sin(a),z],-1))
tp=np.array(tp); wood('laal',[tubes(tp[:3],np.full((3,900),.0055),5)],plain('laal',(.62,.02,.02),.8)); wood('peela',[tubes(tp[3:],np.full((2,900),.005),5)],plain('peela',(.85,.42,.03),.8))
# platform
R0=3.3; C,S,A=[],[],[]
for row,(z,h) in enumerate(((.13,.27),(.40,.25))):
    n=34; a=(np.arange(n)+.5*row+rng.uniform(-.12,.12,n))*TAU/n; C.append(np.stack([np.cos(a)*(R0-.16),np.sin(a)*(R0-.16),np.full(n,z)],-1)); S.append(np.stack([np.full(n,.36)+rng.uniform(-.03,.04,n),TAU*R0/n*rng.uniform(.90,.97,n),np.full(n,h*.94)],-1)); A.append(a)
v,f,q=boxes(np.concatenate(C),np.concatenate(S),np.concatenate(A),rng,.012); o=bevel(mesh('patthar',v,f,stone('patthar',((.30,.15,.09),(.42,.27,.19),(.50,.41,.33)),.02,.22),attrs={'lr':q},smooth=False),.028,3)
cem=stone('cement',((.28,.25,.21),(.38,.35,.30),(.46,.42,.36)),.012,.62); lathe('gaara',[(R0-.06,-.1),(R0-.06,.54),(2.0,.54)],cem); lathe('mundair',[(R0+.04,.52),(R0+.07,.56),(R0+.06,.76),(R0+.0,.80),(R0-.55,.80),(R0-.62,.75),(R0-.62,.6)],cem,k=160); dm=dirt(a=(.16,.10,.06),b=(.28,.19,.12),green=.2); lathe('andar',[(R0-.5,PH-.06),(0.0,PH-.02)],dm)
# little shrine: stones with sindoor, diyas, a pot
sd=stone('sindoor',((.20,.012,.004),(.42,.035,.008),(.55,.075,.012)),.012,0,5.,.7); gd=stone('kaala',((.05,.045,.04),(.08,.07,.065),(.12,.11,.10)),.01,.05)
for x,y,h,m in ((-.62,-1.75,.27,sd),(-.98,-1.72,.20,gd),(-.30,-1.85,.15,sd)): lathe('st',[(.0,h),(h*.25,h*.96),(h*.46,h*.80),(h*.58,h*.48),(h*.60,h*.15),(h*.55,-.05)],m,(x,y,PH),24)
cl=stone('mitti_bartan',((.22,.07,.03),(.40,.145,.065),(.50,.22,.11)),.004,.06,3.,.8); bz=plain('peetal',(.80,.50,.16),.28,.5,Metallic=1.)
for x,y,z,k in ((2.35,-2.0,.80,1.),(2.75,-1.35,.80,.8),(-4.6,-1.2,0,1.25),(-5.1,-.7,0,1.1)): lathe('matka',[(0,0),(.10,.0),(.19,.09),(.215,.18),(.18,.28),(.09,.335),(.085,.36),(.12,.385),(.105,.385),(.07,.35)],cl,(x,y,z+gr(x,y)*(z<.1))if 0 else (x,y,z+(gr(x,y) if z<.1 else 0)),40).scale=(1,1,1)
fl=plain('lau',None,emit=(1,.45,.10),es=60)
for x,y in ((-.55,-2.2),(-.95,-2.1),(-.2,-2.25)): lathe('diya',[(0,0),(.035,0),(.065,.03),(.055,.03),(.02,.012)],cl,(x,y,PH),24); lathe('lau',[(.0,.075),(.005,.06),(.009,.042),(.006,.03),(0,.026)],fl,(x+.04,y,PH),10)
# houses
def ghar(x,y,az,w,d,h,wall,roof,door=True,thatch=False):
    P=[]; ca,sa=math.cos(az),math.sin(az); tf=lambda V:np.stack([V[:,0]*ca-V[:,1]*sa+x,V[:,0]*sa+V[:,1]*ca+y,V[:,2]+gr(x,y)],-1)
    v,f,q=boxes(np.array([[0,0,h/2-.1]]),np.array([[w,d,h+.2]]),np.zeros(1)); o=bevel(mesh('deewar',tf(v),f,wall,smooth=False),.05,3)
    v,f,q=boxes(np.array([[0,-.04,.18]]),np.array([[w+.5,d+.9,.42]]),np.zeros(1)); bevel(mesh('chabutri',tf(v),f,MUD2,smooth=False),.06,3); rh=d*.42
    V=np.array([(-w/2,-d/2,h),(-w/2,d/2,h),(-w/2,0,h+rh),(w/2,-d/2,h),(w/2,d/2,h),(w/2,0,h+rh)]); mesh('g',tf(V),[(0,1,2,2),(3,5,4,4)],wall,smooth=False) if 0 else None
    for sx in (-1,1): mesh('gable',tf(np.array([(sx*w/2*.995,-d/2,h-.05),(sx*w/2*.995,d/2,h-.05),(sx*w/2*.995,0,h+rh)])),np.array([(0,1,2)]),wall,smooth=False)
    ov=.55; L=math.hypot(d/2+ov,rh*(1+ov/(d/2))); an=math.atan2(rh,d/2); 
    if thatch:
        n=5200; u=rng.uniform(-w/2-.4,w/2+.4,n); t=rng.random(n)*L; sd_=rng.choice([-1,1],n); P0=np.stack([u,sd_*np.cos(an)*t,h+rh+.12-np.sin(an)*t],-1); D=np.stack([rng.normal(0,.08,n),sd_*np.cos(an)*np.ones(n),-np.sin(an)+rng.normal(0,.05,n)],-1); q=np.linspace(0,1,3)[None,:,None]; Q=tf((P0[:,None]+D[:,None]*q*.6).reshape(-1,3)).reshape(n,3,3); wood('phoos',[tubes(Q,np.full((n,3),.011),3)],roof)
        for sg in (-1,1): mesh('r',tf(np.array([(-w/2-.4,0,h+rh+.1),(w/2+.4,0,h+rh+.1),(w/2+.4,sg*np.cos(an)*L,h+rh+.1-np.sin(an)*L),(-w/2-.4,sg*np.cos(an)*L,h+rh+.1-np.sin(an)*L)])),np.array([(0,1,2,3)]),roof,smooth=False)
    else:
        for sg in (-1,1):
            nu,nt=int((w+.7)/.17),int(L/.26); I,K=np.meshgrid(np.arange(nu),np.arange(nt)); I,K=I.ravel(),K.ravel(); n=len(I); u=-w/2-.35+I*.17+rng.normal(0,.008,n); t0=K*.26; a=np.linspace(0,np.pi,6); l=.31; V=[]
            for e,(r,li) in enumerate(((.078,.03),(.092,.045))): tt=t0+e*l; V.append(np.stack([u[:,None]+r*np.cos(a),sg*(np.cos(an)*tt[:,None])+sg*np.sin(an)*(li+r*np.sin(a)),h+rh+.05-np.sin(an)*tt[:,None]+np.cos(an)*(li+r*np.sin(a))*(1+rng.normal(0,.08,n)[:,None])],-1))
            V=np.concatenate(V,1).reshape(-1,3); b=np.arange(n)[:,None]*12; j=np.arange(5)[None]; F=np.stack([b+j,b+j+1,b+j+7,b+j+6],-1).reshape(-1,4); mesh('khaprail',tf(V),F,roof,attrs={'lr':np.repeat(rng.random(n),5)})
            mesh('r',tf(np.array([(-w/2-.35,0,h+rh+.04),(w/2+.35,0,h+rh+.04),(w/2+.35,sg*np.cos(an)*L,h+rh+.04-np.sin(an)*L),(-w/2-.35,sg*np.cos(an)*L,h+rh+.04-np.sin(an)*L)])),np.array([(0,1,2,3)]),WD,smooth=False)
    for dx,ww,hh,z0 in ((-.2*w,.95,1.85,.36),(.22*w,.6,.6,1.35)): v,f,q=boxes(np.array([[dx,-d/2-.0,z0+hh/2],[dx,-d/2-.03,z0+hh/2]]),np.array([[ww+.16,.07,hh+.16],[ww,.09,hh]]),np.zeros(2)); mesh('chaukhat',tf(v[:8]),f[:6],WD,smooth=False); mesh('dwar',tf(v[8:]),f[:6],plain('andhera',(.012,.008,.006)) if z0>1 else BL,smooth=False)
WD=bark('lakdi',light=(.20,.13,.08),moss=0,dusth=.01); BL=stone('neela',((.03,.10,.16),(.05,.16,.24),(.10,.24,.30)),.006,0); MUD=stone('geru',((.50,.27,.14),(.60,.35,.19),(.66,.42,.25)),.012,.05,1.2); MUD2=stone('lipai',((.36,.22,.13),(.44,.29,.18),(.50,.35,.23)),.012,.05,1.2); CH=stone('chuna',((.55,.48,.38),(.68,.62,.51),(.74,.69,.60)),.010,.08,1.); TL=stone('khaprail',((.25,.09,.045),(.40,.15,.075),(.50,.24,.13)),.006,.18,4.); TH=stone('phoos',((.28,.19,.09),(.42,.31,.15),(.52,.41,.22)),.01,.05,6.)
ghar(8.2,9.5,-.28,6.4,4.2,2.5,MUD,TL); ghar(-9.8,12.5,.32,5.6,4.,2.3,CH,TH,thatch=True); ghar(17.,17,.1,6,4.2,2.6,CH,TL)
land(gr,-70,70,-14,130,300,320,dirt(a=(.33,.20,.11),b=(.50,.34,.205),green=.35,gcol=(.17,.17,.06)),power=2)
G=grassmat(dryness=.3); Z=lambda x,y: noise2(x,y,9,3,.08)
field(rng,26000,lambda r,n:(lambda Y:r.uniform(-1,1,n)*(9+(Y+13)*.75)),lambda r,n:-12.5+60*r.random(n)**1.6,gr,G,keep=lambda x,y:(Z(x,y)>.12)&(np.hypot(x,y)>3.5)&(np.abs(x-8.2)+np.abs(y-9.5)>5)&(np.abs(x+9.8)+np.abs(y-12.5)>5),size=(.35,.9),h=.22)
a=rng.random(1500)*TAU; r=10*rng.random(1500)**.6; P=np.stack([r*np.cos(a),r*np.sin(a)],-1); q=np.hypot(*P.T); litter(rng,P[q>3.5],gr,L=.17); litter(rng,P[(q<2.5)&(q>.9)][:170],on,L=.17); litter(rng,P[(q<3.2)&(q>2.75)][:18],lambda x,y:0*x+.80,L=.17)
grove(rng,[(x,rng.uniform(24,55),rng.uniform(3.2,6)) for x in rng.uniform(-48,50,26)],leafmat('door',old=0),tw,gr,per=1300,L=.30)
for x,y,h in ((-17,24,10),(-14.5,27,12),(15,30,12)): palm(rng,x,y,h,Lf,tw,gr)
world(math.radians(27),math.radians(192),.15,sun=8.5,sun_col=(1,.74,.46),sun_size=.7,dust=1.6,cloud=.45,ccol=(3.4,3.2,2.9),cdark=(1.9,1.8,1.75)); haze(.0022,(1,.93,.80),.6,box=((-70,70),(-14,120),(-1,16)))
camera((-2.6,-12.2,1.62),(.35,0,3.15),lens=27); render('gaon.png',W,H,SPP,.35)
