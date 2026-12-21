"""Scene 5: chaandni raat, taalaab. A leaning banyan over still water, root curtains touching their own reflection."""
import sys; from kit import *
W,H,SPP=(int(v) for v in sys.argv[1:4]); s=reset(); rng=np.random.default_rng(73)
shore=lambda x: 3.2+1.0*np.sin(x*.22+1)+.6*np.sin(x*.55)-.035*(x-3)**2*(x>3)*0-2.6*np.exp(-((x-5.5)/4.2)**2)
gr=lambda x,y: np.clip((y-shore(x))*.17,-1.2,1.0)+.10*noise2(x,y,4,3,.12)+.45*np.exp(-((x-6)**2+(y-4.3)**2)/9.)
c0=(6.2,4.2); G0=.85
def surf(th,z):
    z=np.maximum(z-G0+.3,0); lob=.5+.5*np.sin(th*5+.9*np.sin(th*2+2)+z*.2); return (.85+.75*np.exp(-z/.6)+.07*z)*(1+(.45*np.exp(-z/1.2)+.16)*(lob**1.5-.5))
B=bark(light=(.40,.33,.26),dark=(.10,.07,.05),moss=.4,dust=(.2,.14,.09),dusth=.8); J=rootmat(old=(.40,.30,.22),new=(.48,.24,.13)); tw=bark('tw',light=(.26,.21,.16),moss=.2,dusth=.01); Lf=leafmat(cols=((.018,.05,.022),(.032,.08,.034),(.06,.115,.05)),tcol=(.12,.24,.10))
zc=3.6; l=lambda az,q,e0,e1,L,r,we=.2,wa=.35: dict(p=(c0[0]+np.cos(az)*.5,c0[1]+np.sin(az)*.5,zc-.4+q),az=az,e0=e0,e1=e1,L=L,r=r,we=we,wa=wa)
limbs=[l(3.35,-.3,.34,.03,11.5,.44,.13,.22),l(3.75,.3,.55,.04,11,.38,.16),l(-2.0,.1,.5,.1,8.5,.34),l(2.9,.4,.6,.08,9.5,.38),l(-1.0,.0,.45,.08,9,.33),l(-.2,.1,.5,.08,11,.35),l(.8,.3,.6,.15,10,.32),l(1.8,.2,.6,.15,10,.32),l(3.1,.9,1.15,.4,7,.38),l(-.6,.9,1.2,.45,8,.34),l(1.4,1.,1.25,.5,8,.32)]
top=lambda x,y: 4.7+5.0*np.sqrt(np.clip(1-((x-4.2)**2+(y-3.5)**2)/14.**2,0,1))+.9*noise2(x,y,7,2,.12); T,spr=crown(rng,limbs,up=.5,dens=1.25,top=top,zmin=2.3)
ms=[shell(surf,c0,-.2,zc+.45),tubes(*T[0][:2],22,.03,rng,lobes=.06),tubes(*T[1][:2],10,.03,rng)]+trunk(rng,surf,zc+.6,gr,90,1.2,.17,(1,6),c=c0)
q,feet=pillars(rng,T[0],13,gr,W=(.08,.24),m=(5,14),t=(.25,.8),gap=1.5,keep=lambda x,y,z:x<4.5 and y<7); ms+=q
wl=lambda x,y: np.maximum(gr(x,y),0.)
st=curtains(rng,T[:2],330,wl,frac=(.35,1.02),r=(.005,.016),keep=lambda x,y,z:y<9,low=-.05,along=.35); wood('tana',ms,B); wood('tehni',[tubes(*T[2][:2],6),tubes(*T[3][:2],4)],tw); wood('jata',[tubes(*st,5,.05,rng)],J); scatter('patte',[sprig(f's{i}',rng,Lf,tw) for i in range(4)],*spr,rng=rng); print(len(spr[0]))
land(gr,-70,70,-16,120,340,400,dirt(a=(.12,.085,.05),b=(.22,.16,.10),green=.8,gcol=(.05,.085,.025),wet=.4),power=1.4)
m=M('paani'); p=m.n('NewGeometry').outputs['Position']; n=m.math('ADD',m.noise(m.map(p,(1.,2.2,1)),1.4,3,.5),m.math('MULTIPLY',m.noise(m.map(p,(1,2.6,1)),7,3,.5),.18)); WM=m.out(m.n('BsdfPrincipled',{'Base Color':(.006,.014,.016),'Roughness':.035,'IOR':1.33,'Normal':m.bump(n,.035,.35)}).outputs[0]); mesh('paani',[(-90,-30,0),(90,-30,0),(90,60,0),(-90,60,0)],[(0,1,2,3)],WM,smooth=False)
G=grassmat(a=(.02,.05,.022),b=(.06,.11,.05),dryness=.1); field(rng,42000,lambda r,n:r.uniform(-26,26,n),lambda r,n:-2+32*r.random(n)**1.5,gr,G,keep=lambda x,y:(gr(x,y)>.02)&(np.hypot(x-c0[0],y-c0[1])>1.7),size=(.5,1.5),h=.30); field(rng,1700,lambda r,n:r.uniform(-24,24,n),lambda r,n:r.uniform(0,9,n),gr,G,keep=lambda x,y:(np.abs(gr(x,y))<.10)&((noise2(x,y,8,2,.12)>.1)),size=(.8,1.5),h=1.0,k=22,w=.011,name='sarkanda',R=.12)
# lotus: pads lying on the water, and open flowers
def pad(r): a=np.linspace(.14,TAU-.14,30); return np.concatenate([[[0,0,.004]],np.stack([r*np.cos(a),r*np.sin(a),.010+.02*np.sin(a*3)**2],-1)]),np.array([(0,i,i+1) for i in range(1,30)])
pm=leafmat('kamalpatta',((.02,.07,.03),(.04,.11,.04),(.08,.15,.04)),old=0,gloss=.8,trans=.1); ch=[]
for i,r in enumerate((.34,.25,.18)): v,f=pad(r); ch.append(mesh(f'pad{i}',v,f,pm,np.tile([[.2,.5]],(f.size,1)),{'lr':np.full(len(f),i/3)},link=False))
C=np.array([(-4.6,-4.6),(-3.2,-5.6),(1.8,-6.0),(-7.2,-1.8),(3.4,-4.4),(-1.3,-2.4),(6.6,-3.4),(-10,1.5)]); P=np.concatenate([c+rng.normal(0,.85,(k,2))*[1.5,.8] for c,k in zip(C,(30,16,24,24,18,12,20,22))]); kp=[]
for q in P:
    if all(np.hypot(*(q-k))>.44 for k in kp) and gr(*q)<-.12: kp.append(q)
kp=np.array(kp); a=rng.random(len(kp))*TAU; scatter('kamalpatte',ch,np.column_stack([kp,np.full(len(kp),.006)]),np.stack([np.cos(a),np.sin(a),0*a],-1),rng.uniform(.75,1.25,len(kp)),0*a,rng)
m=M('pankhudi'); y=m.n('SeparateXYZ',{0:m.n('TexCoord').outputs['UV']}).outputs[1]; c=m.mix(m.ramp(y,(.15,0.),(1.,1.)),(.90,.78,.74),(.80,.16,.30)); PM=m.out(m.n('MixShader',{0:.45,1:m.bsdf(c,.5,.3),2:m.n('BsdfTranslucent',{'Color':c}).outputs[0]}).outputs[0])
V,F,U=[],[],[]; o=0
for ring,(k,el,L,w) in enumerate(((9,.35,.17,.085),(8,.75,.165,.08),(7,1.1,.14,.07),(5,1.35,.10,.05))):
    for i in range(k): v,f,u=leafgeo(L,w,.9,-.75); v=rotv(v,(i+.5*ring)*TAU/k,el); v[:,2]+=.02; V.append(v); F.append(f+o); U.append(u); o+=len(v)
fl=mesh('kamal',np.concatenate(V),np.concatenate(F),PM,np.concatenate(U),link=False); q=kp[rng.permutation(len(kp))[:15]]+rng.normal(0,.2,(15,2)); q=np.concatenate([q,[(-3.5,-5.1),(-2.75,-5.5),(2.1,-5.6)]]); a=rng.random(len(q))*TAU; scatter('kamal',fl,np.column_stack([q,np.full(len(q),.03)]),np.stack([np.cos(a),np.sin(a),0*a],-1),rng.uniform(.9,1.4,len(q)),0*a,rng)
# floating diyas
gl=plain('lau',None,emit=(1,.40,.09),es=1400); cl=plain('dona',(.16,.20,.05),.7)
for x,y in ((-1.2,-3.9),(-.2,-1.2),(-2.9,-.4),(.8,-3.0),(-5.6,-.6),(2.6,-1.7),(-8.2,.2),(-4.2,1.2)): lathe('dona',[(0,.0),(.06,.0),(.10,.045),(.085,.045),(.03,.015)],cl,(x,y,.005),20); lathe('lau',[(0,.135),(.007,.115),(.015,.085),(.011,.06),(0,.05)],gl,(x,y,.0),12)
jg=plain('jugnu',None,emit=(.65,1,.16),es=45); P=np.stack([rng.uniform(-11,11,46),rng.uniform(-1,9,46),rng.uniform(.5,3.4,46)],-1); import itertools
ic=mesh('jg',np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)])*.014,[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)],jg,link=False); scatter('jugnu',ic,P,np.tile([1.,0,0],(46,1)),rng.uniform(.5,1.1,46),0*P[:,0],rng)
grove(rng,[(x,rng.uniform(34,62),rng.uniform(4,7.5)) for x in rng.uniform(-56,52,34)],leafmat('door',old=0),tw,gr,per=800,L=.36)
for x,y,h in ((-24,34,12),(-20.5,38,14),(-30,40,11),(27,36,12)): palm(rng,x,y,h,Lf,tw,gr)
# sky: deep blue, stars, moon
el,az=math.radians(19),math.radians(110); wd=bpy.data.worlds.new('w'); s.world=wd; wd.use_nodes=True; t=wd.node_tree; t.nodes.clear(); k=M.__new__(M); k.t=t; o=k.n('OutputWorld'); d=k.n('TexCoord').outputs['Generated']; x,y,z=k.n('SeparateXYZ',{0:d}).outputs; c=k.ramp(z,(0.,(.085,.135,.22)),(.16,(.035,.072,.15)),(.6,(.008,.020,.058)))
vo=k.n('TexVoronoi',{'Vector':d,'Scale':95.}); sz=k.n('SeparateXYZ',{0:vo.outputs['Color']}).outputs[0]; stf=k.math('MULTIPLY',k.ramp(vo.outputs[0],(.0,1.),(.055,0.)),k.ramp(sz,(.72,0.),(1.,1.))); c=k.mix(k.math('MULTIPLY',stf,k.ramp(z,(.04,0.),(.22,1.))),c,(2.6,2.8,3.2)); md=(math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)); dt=k.n('VectorMath',{0:d,1:md},operation='DOT_PRODUCT').outputs['Value']
cv=k.n('CombineXYZ',{0:k.math('DIVIDE',x,k.math('ADD',k.math('MAXIMUM',z,0.),.14)),1:k.math('DIVIDE',y,k.math('ADD',k.math('MAXIMUM',z,0.),.14)),2:0.}).outputs[0]; cf=k.ramp(k.noise(cv,1.1,9,.58,.3),(.50,0.),(.74,1.)); gw=k.math('POWER',k.math('MAXIMUM',dt,0.),60.); c=k.mix(k.math('MULTIPLY',cf,.75),c,k.mix(gw,(.065,.095,.16),(.34,.40,.52)))
c=k.mix(1.,c,k.mix(k.math('POWER',k.math('MAXIMUM',dt,0.),420.),(0.,0.,0.),(.20,.24,.32)),'ADD'); cr=math.cos(math.radians(1.25)); mn=k.noise(d,16,4,.6); c=k.mix(k.math('MULTIPLY',k.math('SUBTRACT',dt,cr),60000.,clamp=True),c,k.mix(k.ramp(mn,(.4,0.),(.62,1.)),(3.4,3.25,2.9),(1.7,1.75,1.75))) 
bg=k.n('Background',{0:c,1:1.25}); t.links.new(bg.outputs[0],o.inputs[0]); L=bpy.data.lights.new('moon','SUN'); L.energy=4.2; L.color=(.50,.70,1); L.angle=math.radians(1.2); ob=bpy.data.objects.new('moon',L); s.collection.objects.link(ob); ob.rotation_euler=Vector(md).to_track_quat('Z','Y').to_euler()
f=bpy.data.lights.new('fill','SUN'); f.energy=1.0; f.color=(.5,.68,1); f.angle=1.; fo=bpy.data.objects.new('fill',f); s.collection.objects.link(fo); fo.rotation_euler=Vector((-.7,-.8,.75)).to_track_quat('Z','Y').to_euler()
haze(.0020,(.75,.86,1),.6,box=((-70,70),(-11.6,110),(-.4,9)))
camera((-1.6,-12.6,1.7),(.3,2,3.35),lens=23); render('talaab.png',W,H,SPP,1.15)
