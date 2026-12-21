"""Set 2: naukri board. Faded green felt in a wooden frame on a limewashed brick wall, tin roof edge above."""
from drishya import *
W,H,SPP=(int(v) for v in sys.argv[1:4]); s=reset(); rng=np.random.default_rng(9)
# bricks under old limewash
C,S=[],[]
for j in range(38):
    n=34; x=-3.6+.215*(np.arange(n)+.5*(j%2)); C.append(np.stack([x,0*x+.02+rng.normal(0,.0016,n),0*x+.075*j+.04],-1)); S.append(np.tile([.203,.1,.064],(n,1)))
C,S=np.concatenate(C),np.concatenate(S); v,f,q=boxes(C,S,0*C[:,0],rng,.0012); m=M('eent'); p=m.n('NewGeometry').outputs['Position']; r=m.attr('lr'); n1=m.noise(p,3.1,8,.66); n2=m.noise(p,60,6,.7); z=m.n('SeparateXYZ',{0:p}).outputs[2]
br=m.ramp(m.math('ADD',m.math('MULTIPLY',r,.7),m.math('MULTIPLY',n2,.3)),(.1,(.20,.065,.035)),(.6,(.34,.125,.06)),(1.,(.43,.19,.10))); wh=m.mix(m.ramp(m.noise(m.map(p,(6,1,.5)),1.2,7,.6),(.45,0.),(.75,1.)),(.50,.55,.52),(.28,.28,.24)); wh=m.mix(m.ramp(n2,(.3,.3),(.6,0.)),wh,(.22,.22,.19)); a=m.ramp(m.math('ADD',n1,m.math('MULTIPLY',m.math('SUBTRACT',n2,.5),.35)),(.50,0.),(.535,1.)); em=m.out(m.bsdf(m.mix(a,wh,br),.93,.15,m.bump(m.math('ADD',n2,m.math('MULTIPLY',a,-.8)),.004,.8))); bevel(mesh('deewar',v,f,em,attrs={'lr':q},smooth=False),.006,2); quad('deewar',(-4,-.018,-.1),(8,0,0),(0,0,3.2),stone('gaara',((.22,.205,.17),(.34,.33,.28),(.43,.42,.36)),.006,.1,5.))
# board
wd=M('lakdi'); p=wd.n('TexCoord').outputs['Object']; g=wd.noise(wd.map(p,(3,40,40)),1.,8,.65,1.2); g2=wd.noise(wd.map(p,(40,40,3)),1.,8,.65,1.2); w2=wd.noise(p,30,7,.75)
def lakdi(nm,vec):
    w=M(nm); p=w.n('NewGeometry').outputs['Position']; g=w.noise(w.map(p,vec),1.,9,.66,1.1); ch=w.noise(p,21,8,.78); c=w.mix(w.ramp(g,(.3,0.),(.7,1.)),(.10,.055,.028),(.24,.145,.08)); c=w.mix(w.ramp(ch,(.50,0.),(.53,1.)),w.mix(w.ramp(g,(.3,0.),(.8,1.)),(.045,.10,.11),(.075,.155,.16)),c); return w.out(w.bsdf(c,.7,.3,w.bump(w.math('ADD',g,w.math('MULTIPLY',w.ramp(ch,(.50,1.),(.53,0.)),.7)),.004,.7)))
HX,HZ=lakdi('lx',(2.5,30,30)),lakdi('lz',(30,30,2.5)); X0,X1,Z0,Z1=-.92,.92,.98,1.98; yb=-.075
fl=M('felt'); p=fl.n('NewGeometry').outputs['Position']; c=fl.mix(fl.ramp(fl.noise(p,2.2,7,.65),(.3,0.),(.7,1.)),(.035,.085,.055),(.085,.145,.095)); c=fl.mix(fl.ramp(fl.noise(p,160,3,.8),(.35,.5),(.6,0.)),c,(.02,.045,.03)); c=fl.mix(fl.ramp(fl.n('TexVoronoi',{'Vector':p,'Scale':26.}).outputs[0],(.0,.9),(.07,0.)),c,(.012,.02,.014)); fm=fl.out(fl.bsdf(c,1.,.05,fl.bump(fl.noise(p,240,3,.7),.0025,.8))); block('takhta',((X0+X1)/2,-.04,(Z0+Z1)/2),(X1-X0,.07,Z1-Z0),fm,0)
for nm,cc,ss,mt in (('f1',(0,-.052,Z1+.04),(X1-X0+.16,.115,.085),HX),('f2',(0,-.052,Z0-.04),(X1-X0+.16,.115,.085),HX),('f3',(X0-.04,-.052,(Z0+Z1)/2),(.085,.112,Z1-Z0+.0),HZ),('f4',(X1+.04,-.052,(Z0+Z1)/2),(.085,.112,Z1-Z0+.0),HZ),('f5',(0,-.045,Z1+.185),(1.5,.06,.20),HX)): block('chaukhat',cc,ss,mt,.006)
m=M('naam'); ic,ia=picture(m,HERE+'/chhap/bord.png',m.n('TexCoord').outputs['UV']); b=m.bsdf(ic,.6,.3); m.out(m.n('MixShader',{0:m.math('MULTIPLY',ia,m.ramp(m.noise(m.n('NewGeometry').outputs['Position'],45,7,.75),(.34,0.),(.44,1.))),1:m.n('BsdfTransparent').outputs[0],2:b}).outputs[0]); quad('naam',(-.68,-.0765,Z1+.112),(1.36,0,0),(0,0,.136),m.m)
# tin roof edge and a bracket, a stub of old paper under a rusty pin here and there
t=M('teen'); p=t.n('NewGeometry').outputs['Position']; c=t.mix(t.ramp(t.noise(p,5,8,.7),(.45,0.),(.6,1.)),(.30,.31,.31),(.22,.09,.04)); tm=t.out(t.bsdf(c,.5,.5,Metallic=.4)); xs=np.linspace(-2.6,2.6,520); V=np.concatenate([np.stack([xs,0*xs,2.62+.016*np.sin(xs*82)],-1),np.stack([xs,0*xs-.62,2.50+.016*np.sin(xs*82)],-1)]); k=np.arange(519); mesh('teen',V,np.stack([k,k+1,k+521,k+520],-1),tm)
for i in range(9): x,z=rng.uniform(X0+.1,X1-.1),rng.uniform(Z0+.1,Z1-.1); a=rng.random()*3; w=rng.uniform(.007,.016); quad('chindi',(x,-.0763,z),(w*math.cos(a),0,w*math.sin(a)),(-w*.7*math.sin(a),0,w*.7*math.cos(a)),plain('kg',(.62,.58,.48)))
foliage(rng,np.array([-2.2,-1.9,3.2]),np.array([.8,.7,.6]),420,leafmat('patti',old=0),.12)
camera((.22,-2.30,1.52),(0,0,1.600),lens=32); stage('set_bord',44,236,W,H,SPP,sun=6.5,sky=.16,centre=(0,-.08,1.5),exposure=.45)
