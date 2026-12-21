"""Cut Radha's face into rig layers straight from the master picture (2048 x 2731 canvas)."""
import cv2, numpy as np, os, json
R='characters/radha'; os.makedirs(R+'/raw',exist_ok=True)
src=cv2.imread('/mnt/user-data/uploads/70764abc-image.png')[40:1530,801:1919,:3]; W,H=2048,2731
I=cv2.resize(src,(W,H),interpolation=cv2.INTER_CUBIC); b=cv2.GaussianBlur(I,(0,0),1.6); I=cv2.addWeighted(I,1.25,b,-.25,0).astype(np.float32)
S=4
Z=lambda:np.zeros((H,W),np.float32)
def shape(fn,x0=780,y0=180,w=500,h=640):            # draw at 4x in a window -> soft mask on the canvas
    c=np.zeros((h*S,w*S),np.uint8); fn(c,lambda x,y:(int(round((x-x0)*S)),int(round((y-y0)*S)))); m=Z(); m[y0:y0+h,x0:x0+w]=cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA)/255.; return m
def spline(P,n=24):
    P=np.array(P,float); Q=[]
    for i in range(len(P)-1):
        p0,p1,p2,p3=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for t in np.linspace(0,1,n,endpoint=False): Q.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    return np.array(Q+[P[-1]])
poly=lambda P,**k:shape(lambda c,q:cv2.fillPoly(c,[np.array([q(*p) for p in P])],255,cv2.LINE_AA),**k)
circ=lambda L:shape(lambda c,q:[cv2.ellipse(c,q(x,y),(int(rx*S),int(ry*S)),0,0,360,255,-1,cv2.LINE_AA) for x,y,rx,ry in L])
def stroke(P,w):                                     # w(u) = width along the line 0..1
    Q=spline(P); return shape(lambda c,q:[cv2.circle(c,q(*p),max(1,int(w(i/(len(Q)-1))*S/2)),255,-1,cv2.LINE_AA) for i,p in enumerate(Q)] and None)
blur=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def fill(img,hole,sig=(3,8,20,50)):                  # smooth colour from the pixels around a hole
    out=img.copy(); todo=hole>0.02; w=(~todo).astype(np.float32)
    for s in sig:
        n=blur(img*w[...,None],s); d=blur(w,s); ok=todo&(d>0.06); out[ok]=n[ok]/d[ok][:,None]; todo=todo&~ok
    return out
smooth=lambda a,b_,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b_-a),0,1))
def spread(a,solid=.92):                             # the colour of soft edge pixels comes from the solid inside
    return fill(I,(a<solid).astype(np.float32),(1.5,3,6,12))
def save(n,rgb,a):
    a=np.clip(a,0,1); cv2.imwrite(f'{R}/raw/{n}.png',np.dstack([np.clip(rgb,0,255)*(a[...,None]>.002),a*255]).astype(np.uint8))
Lum=I@np.array([.114,.587,.299],np.float32)
AX=1023.8; mir=lambda P:[(2*AX-x,y) for x,y in P][::-1]
box=lambda x0,y0,x1,y1:poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
dark=lambda lo=78,hi=140:1-smooth(lo,hi,Lum)
# ---- feature regions
eyeP=[(873,523),(874,516),(884,510),(898,503),(912,499),(925,498),(940,501),(952,508),(960,517),(968,529),(967,539),(958,548),(945,552),(925,554.5),(906,552.5),(892,547),(881,539),(875,531)]
regions={'R':dict(eye=eyeP,ix=924,hl=(912.5,513.5),m=lambda P:P),'L':dict(eye=mir(eyeP),ix=1123.6,hl=(1112.2,515),m=mir)}
feat=Z()
for s,q in regions.items():
    m=q['m']; eye=poly(spline(q['eye']+[q['eye'][0]],8)); sgn=1 if s=='R' else -1; fx=lambda x:x if s=='R' else 2*AX-x
    iris=circ([(q['ix'],522,29,30)])
    # irises: whole discs, the highlight taken out
    c=fill(I,circ([(q['hl'][0],q['hl'][1],10,10)]),(2,5,10)); save('iris_'+s,c,iris)
    save('highlight_'+s,np.full_like(I,252),circ([(q['hl'][0],q['hl'][1],6.6,6.8)]))
    star=lambda c_,q_,x=q['hl'][0]+3,y=q['hl'][1]+2:[cv2.fillPoly(c_,[np.array([q_(X+np.cos(k*np.pi/4)*(r if k%2==0 else r*.3),Y+np.sin(k*np.pi/4)*(r if k%2==0 else r*.3)) for k in range(8)])],255,cv2.LINE_AA) for X,Y,r in((x,y,15),(x+19,y+18,7),(x-4,y+24,5))] and None
    save('eye_star_'+s,np.full_like(I,(225,248,255)),shape(star))
    # white of the eye: plain, with the lid's shadow
    top=poly(spline([(x,y+10) for x,y in q['eye']]+[(q['eye'][0][0],q['eye'][0][1]+10)],8)); wh=np.full_like(I,(240,240,242)); sh=np.array([196,188,192],np.float32); k=blur(1-top,1.2)[...,None]; save('eye_white_'+s,wh*(1-k)+sh*k,eye)
    # lashes: everything dark around the eye that is not eye
    lid=m([(836,440),(1000,440),(1000,560),(976,536),(966,524),(955,511),(945,503.5),(925,499.5),(907,501),(897,504),(885,510),(875,516),(873,523),(874,530),(879,538),(868,541),(836,520)])
    up=dark(70,132)*poly(lid)*box(*( (838,478,984,545) if s=='R' else (2*AX-984,478,2*AX-838,545)))
    low=dark(78,145)*poly(m([(866,541),(879,538),(890,546),(905,552),(925,554),(952,551),(962,552),(962,566),(860,566)]))
    save('lash_upper_'+s,spread(up,.9),up); save('lash_lower_'+s,spread(low,.8),low)
    br=dark(70,150)*poly(m([(846,480),(846,466),(880,440),(940,436),(992,452),(992,473),(980,474),(960,469),(900,461),(862,474)])); save('brow_'+s,spread(br,.9),br)
    ink=np.full_like(I,(24,20,30)); cr=np.array([22,34,92],np.float32)
    def lidart(P,lash,crease,n):
        a=stroke(m(P),lambda u:2.2+6.2*np.sin(np.pi*min(1,max(0,(u if s=='R' else 1-u)*.82+.12))))
        for A,B in lash: a=np.maximum(a,stroke([m([A])[0],m([((A[0]+B[0])/2,(A[1]+B[1])/2+1.5)])[0],m([B])[0]],lambda u:3.6*(1-u)+.8))
        c=stroke(m(crease),lambda u:.8+2.4*np.sin(np.pi*u))*.8; al=np.maximum(a,c); save(n+s,ink*(a[...,None]>=c[...,None])+cr*(a[...,None]<c[...,None]),al)
    lidart([(850,525),(872,540),(900,548),(925,550),(950,545),(972,533)],[((856,530),(843,535)),((868,539),(856,547)),((882,545),(872,555))],[(872,512),(900,519),(930,520),(966,512)],'eye_closed_')
    lidart([(853,540),(872,523),(898,512),(925,509),(950,515),(973,533)],[((858,535),(845,531)),((870,524),(858,517))],[(876,497),(900,489),(930,488),(964,500)],'eye_smile_')
    feat=np.maximum.reduce([feat,blur(np.maximum.reduce([eye,up,low,br]),1.5)*1.6,poly(m([(862,470),(866,545),(900,560),(960,560),(978,540),(976,505),(950,482),(920,474)]))*0+cv2.dilate(np.maximum.reduce([eye,up,low,br]),np.ones((9,9)))])
# ---- tikka, bindi (positions measured on the face crop)
F=lambda x,y,r,r2=None:(x*.48377+660.6,y*.48377+81.5,r*.48377,(r2 or r)*.48377)
pend=circ([F(755,525,79,86),F(755,448,22,30)]+[F(x,y,21) for x,y in((670,560),(687,592),(716,613),(755,618),(794,613),(824,592),(840,558))]+[F(755,667,23,34)])
chain=circ([F(755,y,14) for y in(195,217,243,271,300,333,367,401)])*smooth(55,95,Lum); tik=np.maximum(pend,chain)
save('maang_tikka',I,tik)
bin_=circ([(1024.6,449,10.2,10.2)]); save('bindi',np.full_like(I,(62,36,168)),bin_)
feat=np.maximum.reduce([feat,cv2.dilate(bin_,np.ones((9,9)))])
noseR=box(996,590,1052,652); mouthR=box(955,664,1093,728)
# bare skin: an even, seamless blend from the skin around every hole (hair and ink never bleed in)
hole=np.maximum.reduce([cv2.dilate(feat,np.ones((5,5))),cv2.dilate(pend,np.ones((19,19))),noseR,mouthR]); skinpx=(Lum>122)&(I[...,2]>165)&(I[...,2]>I[...,0]+25)
win=np.s_[290:800,800:1250]; h=hole[win]>.02; J=I[win].copy(); good=skinpx[win]&~h; good=cv2.erode(good.astype(np.uint8),np.ones((3,3)))>0
J[~good]=fill(np.where(good[...,None],J,0),(~good).astype(np.float32),(4,12,30,60,120))[~good]
K=J.copy()
for s_,n_ in ((9,160),(4,120),(1.5,60)):
    for _ in range(n_): K=np.where(h[...,None],blur(K,s_),np.where(good[...,None],I[win],J))
K+=h[...,None]*blur(np.random.default_rng(3).normal(0,1.6,K.shape).astype(np.float32),.8)
soft=blur(h.astype(np.float32),1.2)[...,None]; base=I.copy(); base[win]=np.where(h[...,None],K,I[win])
# ---- face region: skin joined to the forehead, bounded by hair and the jaw line
bl=base@np.array([.114,.587,.299],np.float32); skin=((bl>118)&(base[...,2]>150)).astype(np.uint8); skin[:300]=0; skin[800:]=0; skin[:,:826]=0; skin[:,1222:]=0
skin=cv2.morphologyEx(skin,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); n,lab=cv2.connectedComponents(skin,connectivity=4); face=(lab==lab[600,1024]).astype(np.uint8)
face=cv2.morphologyEx(face,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); cv2.imwrite('/tmp/face_mask.png',face*255)
ys,xs=np.where(face>0); print('face',xs.min(),ys.min(),xs.max(),ys.max())
np.savez('/tmp/f.npz',base=base,face=face,I=I,tik=tik,pend=pend)
d=np.abs(I-base).max(-1)
nose=smooth(7,24,blur(d,.7))*blur(noseR,2); save('nose',I,nose)
mth=smooth(7,24,blur(d,.7))*blur(mouthR,2); save('mouth_closed',I,mth)
# ---- open mouth: the same lips moved apart, the inside painted. The engine closes it along the same curve
mx,my,hw,U,D=1023.5,683,50,9,32
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); prof=np.clip(1-((xx-mx)/hw)**2,0,1); line=np.interp(np.arange(W),[963,975,990,1005,1018,1024,1032,1042,1060,1075,1083],[675,680,682,683,687,687,686,683,682,680,675]).astype(np.float32)[None]
m4=np.dstack([I*mth[...,None],mth]); upy=np.where(yy<line-U*prof,yy+U*prof,line); dny=np.where(yy>line+D*prof,yy-D*prof,line)
up=cv2.remap(m4,xx,upy.astype(np.float32),cv2.INTER_LINEAR); dn=cv2.remap(m4,xx,dny.astype(np.float32),cv2.INTER_LINEAR)
inn=smooth(0,1.5,np.minimum(yy-(line-U*prof),(line+D*prof)-yy))*(prof>0)
t=np.clip((yy-(my-U))/(U+D),0,1)[...,None]; inside=np.array([44,30,92],np.float32)*(1-t)+np.array([92,74,186],np.float32)*t
tg=blur(circ([(mx,my+D+3,27,17)]),1)[...,None]; inside=inside*(1-tg)+np.array([128,118,226],np.float32)*tg
teeth=blur(poly([(mx-30,my-9),(mx+30,my-9),(mx+25,my-1.5),(mx-25,my-1.5)]),.7)[...,None]; inside=inside*(1-teeth)+np.array([232,236,242],np.float32)*teeth
lips=np.where((yy<line-U*prof)[...,None],up,dn); pm=lips*(1-inn[...,None])+np.dstack([inside,np.ones((H,W),np.float32)])*inn[...,None]
save('mouth_cavity',pm[...,:3]/np.maximum(pm[...,3:],1e-3),pm[...,3]); json.dump(dict(lips=[mx,my,hw,U,D]),open('/tmp/lips.json','w'))
# ================= a first head test: everything else stays on one still layer ==================
M=lambda L:[F(1510-x,y,r,r2) for x,y,r,r2 in L]
ringR=[F(367,1152,41,60),F(368,1212,12,14),F(370,1240,29,25),F(370,1262,20,18)]+[F(x,y,16) for x,y in((302,1400),(336,1411),(370,1414),(404,1411),(435,1400))]+[F(369,1462,18,31),F(369,1432,7,14)]
domeP=[(303,1378),(302,1352),(310,1312),(334,1276),(370,1256),(406,1276),(431,1312),(441,1352),(441,1378)]
Q=lambda P:[(x*.48377+660.6,y*.48377+81.5) for x,y in P]
eR=np.maximum(circ(ringR),poly(Q(domeP))); eL=np.maximum(circ([((2*(755*.48377+660.6)-a),b_,c,d_) for a,b_,c,d_ in ringR]),poly(Q([(1510-x,y) for x,y in domeP])))
save('earring_R',I,eR); save('earring_L',I,eL)
fm=face.astype(np.float32); out=cv2.dilate(face,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15))); up=cv2.dilate(face,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(51,51))); up[640:]=0
inkj=((Lum<105)&(out>0)&(yy>560)).astype(np.float32); jaw=np.maximum(fm,cv2.morphologyEx(inkj,cv2.MORPH_CLOSE,np.ones((3,3)))); jaw=np.where(yy<560,fm,jaw)
fb=fill(base,1-fm,(2,6,14,30)); rgb=np.where((jaw-fm>0.5)[...,None],I,fb); a=np.maximum(blur(jaw,.8),blur(up.astype(np.float32),1)*(yy<640)); save('face_base',rgb,a)
hf=np.clip(1-blur(fm,.9),0,1)*box(786,184,1262,640); B=I.copy().clip(0,255).astype(np.uint8)
hm=(cv2.dilate(np.maximum.reduce([eR,eL]),np.ones((7,7)))>.02).astype(np.uint8); hm2=(cv2.dilate(chain,np.ones((7,7)))*(I[...,1]>-1)>.05).astype(np.uint8)
B=cv2.inpaint(B,hm,9,cv2.INPAINT_TELEA); B=cv2.inpaint(B,hm2,5,cv2.INPAINT_TELEA).astype(np.float32)
pm=(cv2.dilate(pend,np.ones((9,9)))>.02)&(face==0); B[pm]=fill(I,np.maximum(pm,face).astype(np.float32),(3,8,20))[pm]
save('bangs',B,hf)
neck=I[806:812,935:1115].mean((0,1)); cov=out>0; nk=cov&(yy>640)&(xx>929)&(xx<1125); hr=cov&(yy>560)&~nk; B[nk]=neck; B[hr]=(34,30,38)
# the cut-out edge: a hair's breadth inside the outline, the green light taken out of it
K4=cv2.imread('characters/radha/master.png',-1); ka=cv2.erode(K4[...,3],np.ones((5,5),np.uint8)).astype(np.float32)/255; ka=blur(ka,.9)
rim=cv2.dilate((ka<.98).astype(np.uint8),np.ones((9,9)))>0; B[...,1]=np.where(rim,np.minimum(B[...,1],np.maximum(B[...,0],B[...,2])),B[...,1])
save('body',B,ka)
json.dump({"name":"Radha","landmarks":{"headCenter":[1024,555],"headRadius":[205,262],"neckPivot":[1024,770]},"parts":{"bangs":{"group":"body","depth":0,"phys":None,"ramp":None},"maang_tikka":{"group":"body"},"earring_R":{"group":"body"},"earring_L":{"group":"body"},"mouth_cavity":{"lips":[mx,my,hw,U,D],"mesh":[22,40]},"bindi":{"depth":.7},"nose":{"depth":.9}},"physics":{"earring":{"f":2.0,"z":.1,"gain":6,"grav":.95,"max":.3}}},open(R+'/rig.config.json','w'))
