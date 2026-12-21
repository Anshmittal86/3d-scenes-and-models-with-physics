"""Radha's final layers: Nano Banana pictures (radha2/raw after part_prep) + the face cut from the master (radha_face.py)."""
import shutil, glob, os, cv2, numpy as np, json
exec(open('radha_face.py').read().split('# ================= a first head test')[0].replace("R+'/raw'","'/tmp/fr/raw'").replace("R='characters/radha'","R='/tmp/fr'"))
P='characters/radha2/raw/'; O='characters/radha3/raw/'; os.makedirs(O,exist_ok=True); g=2048/1659.
rd=lambda n:cv2.imread(P+n+'.png',-1).astype(np.float32)
def put(n,q): q=q.copy(); q[...,3]=np.clip(q[...,3],0,255); q[q[...,3]<2]=0; cv2.imwrite(O+n+'.png',np.clip(q,0,255).astype(np.uint8))
def pg(L): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array([[x*g,y*g] for x,y in L]).round().astype(int)],255); return blur(m.astype(np.float32)/255,.8)
def ci(x,y,r): m=np.zeros((H,W),np.uint8); cv2.circle(m,(int(x*g),int(y*g)),int(r*g),255,-1,cv2.LINE_AA); return blur(m.astype(np.float32)/255,.8)
def clean(q):                                        # the green light at the edges, and a hair's breadth off the outline
    a=q[...,3]; rim=cv2.dilate((a<250).astype(np.uint8),np.ones((7,7)))>0; q[...,1]=np.where(rim,np.minimum(q[...,1],np.maximum(q[...,0],q[...,2])),q[...,1])
    q[...,3]=np.clip((a-70)*255/150,0,255); return q
skinc=lambda q:(q[...,2]>165)&(q[...,2]-q[...,0]>35)&(q[...,1]>q[...,0]+12)&(q[...,1]>100)&(q[...,1]<225)&(q[...,2]-q[...,1]<95)
gold_=lambda q:cv2.dilate(((~skinc(q))&(yy<1845*g)).astype(np.float32),np.ones((3,3)))
for f in glob.glob('/tmp/fr/raw/*.png'):
    if os.path.basename(f)[:-4] not in('body','bangs','earring_R','earring_L','face_base'): shutil.copy(f,O)
# ---- face: the bare skin goes on under the hair
E=cv2.getStructuringElement; EL=cv2.MORPH_ELLIPSE
out=np.where(yy<690,cv2.dilate(face,E(EL,(9,9))),cv2.dilate(face,E(EL,(15,15)))); up=cv2.dilate(face,E(EL,(111,111))); up[555:]=0
ink=((Lum<105)&(out>0)&(yy>555)).astype(np.float32)*smooth(600,665,yy); jaw=np.where(yy<555,face,np.maximum(face,cv2.morphologyEx(ink,cv2.MORPH_CLOSE,np.ones((3,3)))))
fin=cv2.erode(face,E(EL,(13,13))); fin=np.where(yy<560,fin,face); fb=fill(base,1-fin.astype(np.float32),(2,6,14,30,60)); rgb=np.where((jaw-face>.5)[...,None],I,fb); a=np.maximum(blur(jaw.astype(np.float32),.8),blur(up.astype(np.float32),1)*(yy<556)); put('face_base',np.dstack([rgb,a*255]))
# ---- jewels
ringR=[F(367,1152,41,60),F(368,1212,12,14),F(370,1240,29,25),F(370,1262,20,18)]+[F(x,y,16) for x,y in((302,1400),(336,1411),(370,1414),(404,1411),(435,1400))]+[F(369,1462,18,31),F(369,1432,7,14)]
dome=[(x*.48377+660.6,y*.48377+81.5) for x,y in((303,1378),(302,1352),(310,1312),(334,1276),(370,1256),(406,1276),(431,1312),(441,1352),(441,1378))]; ax=755*.48377+660.6
put('earring_R',np.dstack([I,255*np.maximum(circ(ringR),poly(dome))])); put('earring_L',np.dstack([I,255*np.maximum(circ([(2*ax-a_,b_,c,d_) for a_,b_,c,d_ in ringR]),poly([(2*ax-x,y) for x,y in dome]))]))
bg=clean(rd('bangs')); tri=pg([(812,252),(848,252),(836,214),(824,214)])*(yy<249*g); bg[...,:3]=np.where((tri>.5)[...,None],np.array([26,22,32]),bg[...,:3]); bg[...,3]=np.maximum(bg[...,3],255*tri); bg[...,1]=np.minimum(bg[...,1],bg[...,2]*.93); put('bangs',bg)
inner=cv2.erode((bg[...,3]>200).astype(np.uint8),np.ones((9,9))).astype(np.float32); gold=smooth(38,62,I[...,2]-I[...,0])*smooth(70,105,Lum)*inner*(1-cv2.dilate(chain,np.ones((9,9))))*(1-cv2.dilate(pend,np.ones((9,9))))
gold=np.maximum(gold,.75*cv2.dilate(gold,np.ones((3,3)))); put('headband',np.dstack([I,255*gold]))
for s in 'RL':
    q=clean(rd('ear_'+s)); q[...,1]=np.minimum(q[...,1],q[...,2]*.8+4); q[...,3]=np.clip((blur(q[...,3],.8)-110)*2,0,255); put('ear_'+s,q)
# ---- hair
sh=clean(rd('x_sidehair')); sh[...,1]=np.minimum(sh[...,1],sh[...,2]*.93); sh[...,3]*=smooth(505*g,545*g,yy); m_=xx<1024
for s,k in (('R',m_),('L',~m_)): q=sh.copy(); q[~k]=0; put('side_hair_'+s,q)
rh=clean(rd('rear_hair')); rh[...,1]=np.minimum(rh[...,1],rh[...,2]*.93); s_=1-.24*smooth(480*g,950*g,yy); rh[...,:3]*=rh[...,3:]/255; rh=cv2.remap(rh,(1024+(xx-1024)/s_).astype(np.float32),yy,cv2.INTER_CUBIC); rh[...,:3]*=255/np.maximum(rh[...,3:],1); put('rear_hair',rh)
# ---- dupatta: the edge over the head is its own layer, so it is taken out of the cloth behind
vt=clean(rd('veil_top')); vfade=smooth(898*g,862*g,yy) if 0 else 1-smooth(862*g,898*g,yy); cv2_=vt[...,3]*vfade; vt2=vt.copy(); vt2[...,3]=cv2_; put('veil_top',vt2); vb=clean(rd('veil_back')); cov=cv2.dilate((vt[...,3]>60).astype(np.uint8),np.ones((9,9)))*(1-smooth(850*g,875*g,yy)); sol=(vb[...,3]>200).astype(np.uint8); rim=sol-cv2.erode(sol,np.ones((11,11)))
cloth=fill(vb[...,:3],np.maximum(cov,1-sol).astype(np.float32),(6,20,50,90)); k=blur((cov*(1-rim)).astype(np.float32),1)[...,None]; vb[...,:3]=vb[...,:3]*(1-k)+cloth*k; put('veil_back',vb)
# ---- body: no bare shoulder ends (the sleeves are there), a neck that goes on behind the chin
b_=clean(rd('body')); stub=np.maximum(pg([(440,735),(562,742),(566,880),(560,1015),(430,1015)]),pg([(1184,755),(1183,806),(1137,812),(1123,870),(1100,985),(1098,1012),(1240,1012),(1240,755)]))
stub=np.maximum(stub,cv2.dilate((skinc(b_)&(xx>1085*g)&(yy>758*g)&(yy<1012*g)).astype(np.float32),np.ones((7,7)))*pg([(1185,755),(1185,815),(1150,885),(1088,1012),(1240,1012),(1240,755)])); keep=1-stub; b_[...,3]*=keep
sh_=b_[int(668*g):int(676*g),int(780*g):int(880*g),:3].mean((0,1)); nk=pg([(752,560),(911,560),(911,655),(880,668),(830,676),(782,668),(752,655)]); ln=np.maximum(pg([(748,560),(752.5,560),(752.5,650),(748,650)]),pg([(911,560),(915.5,560),(915.5,650),(911,650)]))
for c_,m__ in ((sh_,nk),(np.array([24,28,44]),ln)): b_[...,:3]=b_[...,:3]*(1-m__[...,None])+c_*m__[...,None]; b_[...,3]=np.maximum(b_[...,3],255*m__)
put('body',b_)
# ---- arms: both pieces end in a round cap at the elbow, the hand goes up under the bangles
EX,EY,ER=457,1385,71; n=np.array([340-520,1840-850],float); n/=np.hypot(*n); side=((xx/g-EX)*n[0]+(yy/g-EY)*n[1]); cap=ci(EX,EY,ER)
ua=clean(rd('arm_R_upper')); ua[...,3]*=np.maximum(smooth(.6,-.6,side) if 0 else (side<0).astype(np.float32),cap); put('arm_R_upper',ua)
fa0=clean(rd('arm_R_fore')); fa=fa0.copy(); fa[...,3]*=np.maximum((side>0).astype(np.float32),cap)*(1-smooth(1834*g,1841*g,yy)*(1-(gold_(fa)))); fa[...,3]*=np.maximum((side>6).astype(np.float32),ci(EX,EY,ER-9)); put('arm_R_fore',fa)
# the raised forearm: drawn IN FRONT of the upper arm, one skin with it. Its end is a real elbow (a little pointed on the outside);
# the outline runs only round the outside of the bend, inside there is just a short fold that fades out
BEND=np.deg2rad(128); dx_,dy_=xx/g-EX,yy/g-EY; rr=np.hypot(dx_,dy_)+1e-3; c_,s__=np.cos(BEND),np.sin(BEND); wx,wy=(c_*dx_-s__*dy_)/rr,(s__*dx_+c_*dy_)/rr   # where each point looks once the arm is bent
upd=-n; inw=wx*upd[0]+wy*upd[1]; tip=np.array([.35,.94]); rad=ER*(1+.13*np.exp(-((1-(wx*tip[0]+wy*tip[1]))/.16)))
ext=smooth(.16,-.12,inw) if 0 else 1-smooth(-.12,.16,inw)
capf=blur(((rr<rad)).astype(np.float32),.8); softc=blur((rr<ER*.9).astype(np.float32),9); half=(side<0)
fr=fa0.copy(); fr[...,3]*=(side>=0)*(1-smooth(1834*g,1841*g,yy)*(1-(gold_(fa0))))
tone=np.array([142,184,238],np.float32); shade_=np.array([112,146,212],np.float32)
src_=fa0.copy(); bad=(src_[...,3]<250)|(src_[...,:3].max(-1)<150); body_=np.where((bad|half)[...,None],tone,src_[...,:3]); near=blur(np.clip(1-np.abs(side)/16,0,1).astype(np.float32),4); col=blur(body_.astype(np.float32),7)*near[...,None]+body_*(1-near[...,None])
under=blur((smooth(.74,.80,rr/rad)*ext*half).astype(np.float32),1.2)*.95; col=col*(1-under[...,None])+shade_*under[...,None]
a_=np.where(half,np.where(ext>.5,capf,softc*(1-ext)+capf*ext)*255,fr[...,3]); line_=np.clip(blur((np.abs(rr-rad+2.2)<2.3).astype(np.float32),.6)*1.15,0,1)*ext*half
# the inner outline of the forearm fades out before it reaches the elbow
left=(dx_*(-n[1])+dy_*n[0])>0; left=left if left[int((EY+60)*g),int((EX-50)*g)] else ~left
fade=np.where(left,smooth(18,120,side),1.)*(~half); rgbf=np.where(half[...,None],col,fr[...,:3]*fade[...,None]+col*(1-fade[...,None])); rgbf=rgbf*(1-line_[...,None])+np.array([24,26,50])*line_[...,None]
edge=np.where(left&~half,1-(1-smooth(18,120,side))*(1-blur((cv2.erode((fr[...,3]>200).astype(np.uint8),np.ones((15,15)))).astype(np.float32),5)),1); put('arm_R_fore_front',np.dstack([rgbf,a_*edge]))
# the relaxed hand is cut from the master
sk=skinc(I)&(yy>1832*g)&(xx>270*g)&(xx<460*g); n_,lab=cv2.connectedComponents(cv2.morphologyEx(sk.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))),connectivity=4); hm=(lab==lab[int(1950*g),int(352*g)]).astype(np.uint8)
hm=cv2.morphologyEx(hm,cv2.MORPH_CLOSE,E(EL,(13,13))); rim=cv2.dilate(hm,E(EL,(11,11))); hm=np.maximum(hm,rim*((Lum<112)|skinc(I)).astype(np.uint8)); hm=cv2.morphologyEx(hm,cv2.MORPH_OPEN,np.ones((3,3))); hc=I.copy(); wrist=pg([(301,1770),(384,1770),(386,1850),(297,1850)])*(yy<1838*g)
hc=np.where((wrist>.5)[...,None],np.array([138,180,232],np.float32),hc); put('hand_R_relaxed',np.dstack([hc,255*blur(np.maximum(hm.astype(np.float32)*(yy>1830*g),wrist),.7)]))
for h in('hand_R_open','hand_R_point'): q=clean(rd(h)); q[...,3]*=(yy>1806*g); q[...,1]=np.minimum(q[...,1],q[...,2]*.86); put(h,q)
# the left arm is the right one, mirrored
def over(a,b): al=b[...,3:]/255; A=a[...,3:]/255; o=al+A*(1-al); return np.dstack([(b[...,:3]*al+a[...,:3]*A*(1-al))/np.maximum(o,1e-4),o*255])
rd3=lambda n:cv2.imread(O+n+'.png',-1).astype(np.float32); al=over(over(rd3('hand_R_relaxed'),rd3('arm_R_fore')),rd3('arm_R_upper')); put('arm_L',cv2.warpAffine(al,np.float32([[-1,0,2*1024.2],[0,1,0]]),(W,H)))
L=lambda x,y:[round(x*g,1),round(y*g,1)]
json.dump({"name":"Radha","landmarks":{"headCenter":[1024,540],"headRadius":[215,285],"neckPivot":[1024,790],"shoulderR":L(528,835),"shoulderL":L(1131,835),"elbowR":L(EX,EY),"wristR":L(341,1832),"hipPivot":[1024,2250],"waist":1650},
 "order":[["arm_L","body"],["hand_R_relaxed","arm_R_fore"],["hand_R_open","arm_R_fore"],["hand_R_point","arm_R_fore"]],
 "parts":{"veil_back":{"alpha":1,"flow":[700,2731,26],"mesh":[24,40]},"veil_top":{"follow":"veil_back","flow":[700,2731,26],"depth":.55,"mesh":[24,40]},"rear_hair":{"flow":[900,1930,13],"mesh":[18,30]},"side_hair_R":{"flow":[760,1620,11],"mesh":[8,34]},"side_hair_L":{"flow":[760,1420,11],"mesh":[8,30]},"mouth_cavity":{"lips":[mx,my,hw,U,D],"mesh":[22,40]},"bangs":{"depth":.62},"headband":{"depth":.62},"maang_tikka":{"depth":.72},"bindi":{"depth":.7},"nose":{"depth":.95}},
 "physics":{"hairBack":{"f":.9,"z":.26,"gain":.7,"grav":.85,"max":.10},"side":{"f":1.1,"z":.2,"gain":1.2,"grav":.85,"max":.13},"veil":{"f":.6,"z":.3,"gain":.5,"grav":.95,"max":.12},"earring":{"f":2.0,"z":.1,"gain":2.2,"grav":.95,"max":.4}}},open('characters/radha3/rig.config.json','w'))
