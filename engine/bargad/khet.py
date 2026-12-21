"""Scene 1: akela bargad, khet, shaam. A wide umbrella crown over a fluted trunk, pillars and root curtains."""
import sys; from kit import *
W,H,SPP=(int(v) for v in sys.argv[1:4]); s=reset(); rng=np.random.default_rng(11)
gr=lambda x,y: .25*noise2(x,y,3,3,.02)+.05*noise2(x,y,4,3,.15)
def surf(th,z):
    z=np.maximum(z,0); lob=.5+.5*np.sin(th*5+1.1*np.sin(th*2+.7)+z*.25); return (.78+.75*np.exp(-z/.7)+.09*z)*(1+(.5*np.exp(-z/1.8)+.22)*(lob**1.4-.5))
B=bark(); J=rootmat(); tw=bark('tw',light=(.34,.28,.22),moss=0,dusth=.01); Lf=leafmat()
zc=3.1; limbs=[]
for i in range(9):
    a=i*TAU/9+rng.uniform(-.22,.22); limbs.append(dict(p=(np.cos(a)*.55,np.sin(a)*.55,zc-.5+rng.uniform(-.3,.5)),az=a,e0=rng.uniform(.55,1.0),e1=rng.uniform(-.12,.12),L=rng.uniform(10.5,14.5),r=rng.uniform(.34,.5),we=.2))
for i in range(5): a=rng.random()*TAU; limbs.append(dict(p=(np.cos(a)*.3,np.sin(a)*.3,zc-.2),az=a,e0=1.25,e1=.45,L=rng.uniform(6.5,9),r=.36,we=.2))
top=lambda x,y: 4.4+6.0*np.sqrt(np.clip(1-(x*x+y*y)/17.5**2,0,1))+1.1*noise2(x,y,7,2,.11)
T,spr=crown(rng,limbs,up=.6,dens=1.3,top=top)
ms=[shell(surf,(0,0),-.4,zc+.5),tubes(*T[0][:2],20,.03,rng,lobes=.05),tubes(*T[1][:2],10,.03,rng)]
th=rng.random(90)*TAU; ms.append(tubes(*cords(rng,surf,(0,0),th,rng.uniform(1.6,zc+.8,90),rng.uniform(.035,.17,90)*rng.random(90)**.4,gr,run=(.8,5),wander=.45),12,.04,rng,lobes=.08))
q,feet=pillars(rng,T[0],20,gr,lim=9); ms+=q; st=curtains(rng,T[:2],260,gr); ms2=[tubes(*st,5,.05,rng)]
wood('tana',ms,B); wood('tehni',[tubes(*T[2][:2],6),tubes(*T[3][:2],4)],tw); wood('jata',ms2,J); print('sprigs',len(spr[0]),'strands',len(ms2[0][0])//110)
scatter('patte',[sprig(f's{i}',rng,Lf,tw) for i in range(4)],*spr,rng=rng)
land(gr,-160,160,-30,260,300,300,dirt(a=(.20,.12,.06),b=(.40,.27,.13),green=.6,gcol=(.16,.15,.04)),power=2)
G=grassmat(dryness=.45); tf=[tuft(f't{i}',rng,G,30,.42) for i in range(3)]; n=60000; y=-26+90*rng.random(n)**1.7; x=rng.uniform(-1,1,n)*(8+(y+26)*.85); k=(np.hypot(x,y)>2.2+rng.random(n)*2.5); x,y=x[k],y[k]; a=rng.random(len(x))*TAU
scatter('ghaas',tf,np.stack([x,y,gr(x,y)],-1),np.stack([np.cos(a),np.sin(a),0*a],-1),rng.uniform(.6,1.5,len(x)),roll=0*a)
grove(rng,[(x,rng.uniform(95,170),rng.uniform(3.5,7)) for x in rng.uniform(-150,160,60)],leafmat('door',old=0),tw,gr,per=700,L=.4)
for x,y in ((-62,105),(-57,112),(58,100),(64,96),(90,120)): palm(rng,x,y,rng.uniform(9,13),Lf,tw,gr)
CL=len(sys.argv)>4
world(math.radians(6.5),math.radians(66),.27,sun=7.,sun_col=(1,.50,.22),sun_size=1.,dust=2.2,cloud=.75,tint=(1.,.80,.66),ccol=(2.6,1.25,.62),cdark=(.62,.36,.40)); CL or haze(.0035,(1,.82,.62),.7,box=((-200,200),(-40,300),(-2,18)))
camera((-4.5,-27,1.5),(.6,0,5.5),lens=28) if not CL else camera((-2.5,-7,1.6),(0,0,2.6),lens=26); render('khet_c.png' if CL else 'khet.png',W,H,SPP,.3)
