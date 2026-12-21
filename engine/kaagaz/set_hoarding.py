"""Set 4: 20 x 10 foot hoarding. Steel angle lattice on two posts, catwalk, lamps, seen from the road below."""
from drishya import *
W,H,SPP=(int(v) for v in sys.argv[1:4]); s=reset(); rng=np.random.default_rng(21); gr=lambda x,y: 0*x
m=M('loha'); p=m.n('NewGeometry').outputs['Position']; a=m.noise(p,6,8,.7); c=m.mix(m.ramp(a,(.44,0.),(.6,1.)),(.20,.21,.22),(.20,.085,.04)); lo=m.out(m.bsdf(c,.6,.4,Metallic=.25)); X0,X1,Z0,Z1=-3.05,3.05,3.0,6.05
for x in np.linspace(X0,X1,9): rod('khadi',(x,.07,Z0-.03),(x,.07,Z1+.03),.024,lo,4); rod('peeche',(x,.62,Z0),(x,.62,Z1),.020,lo,4)
for z in np.linspace(Z0,Z1,6): rod('aadi',(X0-.03,.05,z),(X1+.03,.05,z),.024,lo,4); rod('peeche',(X0,.62,z),(X1,.62,z),.018,lo,4)
for i,x in enumerate(np.linspace(X0,X1,9)):
    for k,z in enumerate(np.linspace(Z0,Z1,6)): rod('jod',(x,.07,z),(x,.62,z),.014,lo,4); (k<5) and rod('tircha',(x,.07,z),(x,.62,z+.61),.012,lo,4)
for x in (-1.75,1.75): cyl('khamba',x,.36,.13,-.1,Z1-.2,lo,24)
rod('jaali',(X0,-.45,Z0-.22),(X1,-.45,Z0-.22),.02,lo,4); rod('jaali',(X0,.05,Z0-.22),(X1,.05,Z0-.22),.02,lo,4)
for x in np.linspace(X0,X1,26): rod('jaali',(x,-.45,Z0-.22),(x,.05,Z0-.22),.010,lo,4)
for x in (-2.2,0,2.2): rod('batti',(x,.0,Z1),(x,-.75,Z1+.28),.014,lo,6); block('batti',(x,-.80,Z1+.24),(.26,.14,.09),plain('kaala',(.03,.03,.03),.4),.01)
quad('zameen',(-60,-20,0),(120,0,0),(0,120,0),dirt(a=(.20,.14,.09),b=(.36,.27,.17),green=.5))
grove(rng,[(x,rng.uniform(9,22),rng.uniform(2.6,4.6)) for x in rng.uniform(-18,18,15)],leafmat('door',old=0),lo,gr,per=1100,L=.27)
for x,y,h in ((-9.5,14,9.5),(-7.8,17,11),(11,16,10)): palm(rng,x,y,h,leafmat('khajoor'),bark('tw'),gr)
for x in (-6.5,6.8): cyl('bijli',x,7.5,.10,0,8.2,bark('lk',light=(.2,.17,.14),moss=0,dusth=.01),12); rod('aad',(x-.8,7.5,7.7),(x+.8,7.5,7.7),.05,lo,4)
for k in range(3): xs=np.linspace(-22,22,60); wood('taar',[tubes(np.stack([xs,0*xs+7.5,7.75+.04*k-.55*np.cos(xs/22*np.pi*3)*0-.5*(1-((xs-.15)/6.65%2-1)**2)+.0*xs],-1)[None],np.full((1,60),.012),4)],plain('tr',(.02,.02,.02)))
camera((-2.4,-9.6,1.65),(.05,0,4.25),lens=33); stage('set_hoarding',37,226,W,H,SPP,centre=(0,0,4.5),sun=5.5,sky=.17,exposure=.35,cloud=.75,ccol=(3.6,3.4,3.1),cdark=(1.9,1.9,2.0),nocast=('grove','taar'))
