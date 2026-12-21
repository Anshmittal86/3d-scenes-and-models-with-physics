"""Set 1: gali ki purani deewar. Ochre plaster over older colours, rough cement foot, painted warning, remains of old posters, pole, weeds."""
from drishya import *; import cv2
W,H,SPP=(int(v) for v in sys.argv[1:4]); s=reset(); rng=np.random.default_rng(5); sys.path.insert(0,HERE)
from purana import purana
os.makedirs('tmp',exist_ok=True)
def rem(n,age,seed,torn,f): a,_=purana(n,age,seed,(4,2),torn); q=a[...,:3]; c=np.where(q<.0031308,q*12.92,1.055*np.clip(q,1e-9,1)**(1/2.4)-.055); cv2.imwrite(f,(np.dstack([c[...,::-1],a[...,3]])*255).clip(0,255).astype(np.uint8)); return f
# ---- plaster ----
m=M('palastar'); g=m.n('NewGeometry'); p=g.outputs['Position']; x,y,z=m.n('SeparateXYZ',{0:p}).outputs
big=m.noise(p,1.1,8,.62); mid=m.noise(p,4.5,8,.68); fin=m.noise(p,38,6,.7); drip=m.noise(m.map(p,(7,1,.55)),1.,7,.62,.3); crack=m.n('TexVoronoi',{'Vector':m.n('VectorMath',{0:p,1:m.n('VectorMath',{0:m.n('TexNoise',{'Vector':p,'Scale':3.,'Detail':6}).outputs[1],3:.28},operation='SCALE').outputs[0]},operation='ADD').outputs[0],'Scale':.75},feature='DISTANCE_TO_EDGE').outputs[0]
c=m.mix(m.ramp(mid,(.35,0.),(.65,1.)),(.40,.235,.085),(.50,.32,.13)); c=m.mix(m.ramp(big,(.40,0.),(.62,.75)),c,(.36,.25,.145))
peel=m.ramp(m.math('ADD',m.math('MULTIPLY',big,.55),m.math('MULTIPLY',mid,.5)),(.555,0.),(.572,1.)); old=m.mix(m.ramp(m.noise(p,2.3,5,.6),(.45,0.),(.55,1.)),(.09,.20,.20),(.33,.29,.23)); c=m.mix(peel,c,old)
c=m.mix(m.math('MULTIPLY',m.ramp(drip,(.50,0.),(.75,1.)),m.ramp(z,(.25,0.),(1.,.85))),c,(.075,.062,.05)); c=m.mix(m.ramp(crack,(.0,.85),(.006,0.)),c,(.05,.04,.03)); c=m.mix(m.ramp(fin,(.3,.35),(.55,0.)),c,(.14,.10,.06))
edge=m.math('ADD',z,m.math('MULTIPLY',m.math('SUBTRACT',mid,.5),.22)); low=m.ramp(m.math('DIVIDE',edge,1.6),(.385,1.),(.40,0.)); chip=m.noise(p,42,9,.72); lc=m.mix(m.ramp(chip,(.42,0.),(.6,1.)),(.13,.11,.088),(.25,.215,.17)); lc=m.mix(m.ramp(z,(.0,.8),(.3,0.)),lc,(.07,.075,.04)); c=m.mix(low,c,lc)
tx=m.n('CombineXYZ',{0:m.math('DIVIDE',m.math('SUBTRACT',x,-1.28),2.6),1:m.math('DIVIDE',m.math('SUBTRACT',z,1.79),.728),2:0.}).outputs[0]; ic,ia=picture(m,HERE+'/chhap/mana.png',tx); c=m.mix(m.math('MULTIPLY',m.math('MULTIPLY',ia,m.ramp(m.noise(p,24,7,.75),(.36,0.),(.50,.9))),m.math('SUBTRACT',1.,m.math('MULTIPLY',peel,.8))),c,ic)
h=m.math('ADD',m.math('MULTIPLY',fin,.18),m.math('ADD',m.math('MULTIPLY',peel,-.35),m.math('MULTIPLY',m.math('MULTIPLY',low,chip),1.6))); wm=m.out(m.bsdf(c,.93,.15,m.bump(h,.012,.8))); quad('deewar',(-6,0,-.1),(12,0,0),(0,0,3.6),wm)
# remains of older posters, glued flat
for k,(n,X,Z,w,h_,t,sd,ag,ti) in enumerate((('rakt',-1.66,1.80,.297,.42,2.2,11,.95,.04),('jadu',1.00,1.86,.381,.508,2.0,12,.95,-.05),('mela',-.27,1.80,.508,.762,2.6,13,1.,.02),('dangal',1.36,1.42,.508,.762,1.7,14,1.,.03),('film',-2.2,1.80,.508,.762,1.5,21,.9,-.02))):
    f=rem(n,ag,sd,t,f'tmp/rem{k}.png'); q=M(f'rem{k}'); uv=q.n('TexCoord').outputs['UV']; col_,al=picture(q,f,uv); b=q.bsdf(col_,.9,.1,q.bump(q.noise(q.n('NewGeometry').outputs['Position'],60,5,.7),.004,.6)); q.out(q.n('MixShader',{0:q.math('GREATER_THAN',al,.5),1:q.n('BsdfTransparent').outputs[0],2:b}).outputs[0]); ct,st_=math.cos(ti),math.sin(ti); quad('purana',(X,-.0007-.0004*k,Z-h_),(w*ct,0,w*st_),(-h_*st_,0,h_*ct),q.m)
# ground: footpath slabs, gutter, road dust
gr=lambda x,y: .010*noise2(x,y,3,4,.6); fp=stone('patri',((.17,.145,.115),(.26,.225,.18),(.34,.30,.245)),.012,.25,2.2); n=17; C=np.array([(-6+.72*i+.36,-.42-.82*j,-.045) for j in range(2) for i in range(n)]); v,f,q=boxes(C+rng.normal(0,.006,C.shape),np.tile([.70,.80,.1],(len(C),1)),rng.normal(0,.008,len(C)),rng,.003); bevel(mesh('patri',v,f,fp,attrs={'lr':q},smooth=False),.012,2)
land(lambda x,y:-.03+gr(x,y),-7,7,-7,.05,200,120,dirt(a=(.20,.145,.10),b=(.34,.265,.19),green=.1))
G=grassmat(dryness=.35); tf=[tuft(f't{i}',rng,G,16,.17,.004,R=.02) for i in range(3)]; n=90; X=np.where(rng.random(n)<.7,rng.uniform(-3,3,n),-6+.72*rng.integers(0,17,n)); Y=np.where(rng.random(n)<.75,-.02,-.83)+rng.normal(0,.008,n); k=noise2(X,Y,7,2,.35)>-.05; a=rng.random(k.sum())*TAU; scatter('ghaas',tf,np.stack([X[k],Y[k],0*X[k]],-1),np.stack([np.cos(a),np.sin(a),0*a],-1),rng.uniform(.3,1.1,k.sum()),0*a)
# pole with two coats of flaking paint
m=M('khamba'); p=m.n('NewGeometry').outputs['Position']; a=m.noise(p,9,8,.7); b=m.noise(p,40,5,.7); c=m.mix(m.ramp(a,(.47,0.),(.49,1.)),(.055,.12,.20),(.52,.30,.035)); c=m.mix(m.ramp(m.noise(p,14,8,.75),(.60,0.),(.62,1.)),c,(.12,.05,.025)); km=m.out(m.bsdf(c,.55,.4,m.bump(m.math('ADD',a,b),.004,.6))); cyl('khamba',-1.36,-.62,.055,-.1,3.6,km)
foliage(rng,np.array([2.7,-2.6,4.6]),np.array([1.3,.9,.75]),900,leafmat('patti',old=0),.13)
camera((-.42,-3.35,1.42),(.02,0,1.46),lens=34); stage('set_deewar',41,228,W,H,SPP,sun=6.0,sky=.13,centre=(0,0,1.3),exposure=.30,nocast=('ghaas',))
