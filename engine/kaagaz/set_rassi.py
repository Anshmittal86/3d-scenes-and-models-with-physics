"""Set 5: akhbaar ki dukaan. Papers clipped on a string between bamboo poles, low sun behind them."""
from drishya import *
W,H,SPP=(int(v) for v in sys.argv[1:4]); s=reset(); rng=np.random.default_rng(33); gr=lambda x,y:.02*noise2(x,y,3,3,.2)
b=M('baans'); p=b.n('NewGeometry').outputs['Position']; g=b.noise(b.map(p,(60,60,3)),1.,7,.6); c=b.mix(g,(.22,.13,.05),(.44,.30,.13)); bm=b.out(b.bsdf(c,.5,.4,b.bump(g,.003,.6)))
for x in (-1.62,1.62):
    z=np.linspace(-.1,2.45,120); r=.030+.0045*np.exp(-((z%.31-.155)/.012)**2); lathe('baans',list(zip(r,z)),bm,(x,0,0),20)
    for q in range(5): t=np.linspace(0,TAU,24); wood('gaanth',[tubes(np.stack([x+.036*np.cos(t),.036*np.sin(t),0*t+2.0+.012*q],-1)[None],np.full((1,24),.0055),5)],plain('rs',(.42,.30,.16),.9))
# a bench with folded stacks
wd=bark('lakdi',light=(.26,.17,.10),moss=0,dusth=.01)
block('bench',(0,.42,.50),(2.7,.44,.04),wd,.006)
for x in (-1.2,1.2): block('bench',(x,.42,.24),(.06,.40,.5),wd,.006)
for i,(x,n) in enumerate(((-1.0,9),(-.62,14),(-.2,6),(.3,12),(.75,8),(1.1,11))):
    for k in range(n): block('gaddi',(x+rng.normal(0,.006),.40+rng.normal(0,.005),.525+.0095*k),(.28,.36,.009),plain(f'g{k%4}',((.62,.59,.50),(.56,.53,.45),(.66,.63,.55),(.60,.55,.46))[k%4],.95),0,rng.normal(0,.03),k)
    top_=M(f'mukh{i}'); ic,_=picture(top_,HERE+'/chhap/akhbar.png',top_.n('TexCoord').outputs['UV']); tm=top_.out(top_.bsdf(top_.mix(.25,ic,(.5,.45,.36)),.95,.1)); zt=.525+.0095*(n-1)+.0056; me=quad('mukh',(x-.138,.222,zt),(.276,0,0),(0,.356,0),tm); uv=me.data.uv_layers[0].data; [setattr(uv[j],'uv',q) for j,q in enumerate(((0,.5),(1,.5),(1,1),(0,1)))]
land(gr,-40,40,-4,90,200,220,dirt(a=(.24,.16,.10),b=(.40,.29,.18),green=.35,gcol=(.12,.13,.04)),power=2)
G=grassmat(dryness=.45); field(rng,9000,lambda r,n:r.uniform(-9,9,n),lambda r,n:1.2+16*r.random(n)**1.5,gr,G,size=(.4,1.),h=.26)
grove(rng,[(x,rng.uniform(13,30),rng.uniform(2.6,4.5)) for x in rng.uniform(-16,16,15)],leafmat('door',old=0),wd,gr,per=900,L=.3)
camera((-.35,-3.05,1.28),(.0,0,1.36),lens=29,focus=3.1,f=2.2); stage('set_rassi',16,62,W,H,SPP,centre=(0,0,1.5),sun=7.5,sun_col=(1,.60,.30),sky=.20,exposure=.45,cloud=.55,dust=1.8,ccol=(2.8,1.9,1.2),cdark=(1.,.75,.65),nocast=('ghaas','grove'))
