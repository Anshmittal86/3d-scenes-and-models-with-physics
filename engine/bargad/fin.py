"""Lens and film finish: bloom, contrast, colour, vignette, a little grain."""
import cv2, numpy as np, sys
S={'khet':dict(g=(1.0,.97,.90),con=1.16,sat=1.22,bl=.40,lift=1.10),'gaon':dict(g=(1.03,1.0,.95),con=1.14,sat=1.16,bl=.16,lift=1.04),'van':dict(g=(1.03,1.0,.92),con=1.28,sat=1.20,bl=.30,lift=.97),'mandir':dict(g=(1.03,1.0,.93),con=1.20,sat=1.18,bl=.30,lift=1.05),'talaab':dict(g=(.80,.93,1.12),con=1.14,sat=.96,bl=.42,lift=.92)}
for n in sys.argv[1:]:
    p=S[n]; a=cv2.imread(f'hd/{n}.png',-1)[...,:3].astype(np.float32)/65535; h,w=a.shape[:2]
    a0=a
    s=cv2.resize(np.clip(a-.62,0,1),(w//4,h//4),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(s,(0,0),9)*.6+cv2.GaussianBlur(s,(0,0),38)*.8; a=1-(1-a)*(1-np.clip(cv2.resize(b,(w,h))*p['bl'],0,1))
    L=a.mean(-1,keepdims=True); a=L+(a-L)*p['sat']; a=a*np.array(p['g'][::-1],np.float32)*p['lift']; a=np.clip(a,0,1); m=.42; a=np.where(a<m,m*(a/m)**p['con'],1-(1-m)*((1-a)/(1-m))**p['con'])
    if n=='talaab':                                   # the camera burns the small flames white: give them back their orange, and a glow
        f=np.zeros((h,w),np.float32); L0=a0.min(-1)
        for x0,y0 in ((92,848),(351,856),(550,830),(658,848),(950,856),(854,915),(1106,886),(1265,858)): f[y0-12:y0+54,x0-18:x0+18]=np.clip((L0[y0-12:y0+54,x0-18:x0+18]-.45)/.35,0,1)
        g=cv2.GaussianBlur(f,(0,0),7)*1.1+cv2.GaussianBlur(f,(0,0),26)*2.2; core=cv2.GaussianBlur(cv2.erode(f,np.ones((3,3))),(0,0),.8)[...,None]; f=cv2.GaussianBlur(f,(0,0),.8)[...,None]; a=a*(1-f)+f*(np.array([.10,.52,1.],np.float32)*(1-core)+core*np.array([.55,.88,1.],np.float32)); a=1-(1-a)*(1-np.clip(g,0,.8)[...,None]*np.array([.03,.36,1.],np.float32))
    y,x=np.mgrid[0:h,0:w].astype(np.float32); r=np.hypot((x-w/2)/w,(y-h/2)/h*.8); a*=(1-.55*np.clip(r-.32,0,1)**1.3*1.6)[...,None]; d=a-cv2.GaussianBlur(a,(0,0),1.1); a=a+.35*d+np.random.default_rng(1).normal(0,.006,(h,w,1)); cv2.imwrite(f'hd/Bargad_{n}.png',(np.clip(a,0,1)*255).astype(np.uint8))
