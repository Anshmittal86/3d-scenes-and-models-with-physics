"""Put a transparent character render into a night scene: moon rim from the right, warm diya light from below left, blurred background up close."""
import cv2, numpy as np, sys
W,H=1920,1080; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
rng=np.random.default_rng(5); FL=[(rng.uniform(0,W),rng.uniform(250,H),rng.uniform(4,20),rng.uniform(0,6.3),rng.uniform(.3,1)) for _ in range(26)]; DIY=[(x,y,p) for x,y,p in((330,800,0),(430,745,1.3),(505,850,2.1),(300,715,3.3),(1395,815,.6),(1300,752,4.1),(1480,740,5),(1640,838,2.7),(1235,722,1.9),(1570,716,3.8))]
warmG=np.clip(1-np.hypot((xx-350)/1150,(yy-1080)/950),0,1)**1.3; coolG=np.clip((xx-500)/1400,0,1)*np.clip(1.1-yy/H*.7,0,1)
vig=1-.34*np.clip(np.hypot((xx-960)/1180,(yy-560)/760)-.55,0,1)
def bgf(f):
    a,b=2*(f//2),2*((f+1)//2); r=lambda i:cv2.imread(f'/tmp/bgrun/bg/{i:04d}.jpg'); A=r(a); return A if a==b else cv2.addWeighted(A,.5,r(b),.5,0)
def glow(im,x,y,r,c,a): 
    R=int(r*3); x0,x1,y0,y1=max(0,int(x-R)),min(W,int(x+R)),max(0,int(y-R)),min(H,int(y+R))
    if x1<=x0 or y1<=y0: return
    d=np.exp(-((xx[y0:y1,x0:x1]-x)**2+(yy[y0:y1,x0:x1]-y)**2)/(r*r))[...,None]*a; im[y0:y1,x0:x1]=255-(255-im[y0:y1,x0:x1])*(1-d*np.array(c)/255)
def comp(q,f,close):
    t=f/30; B=bgf(f).astype(np.float32)
    for x,y,p in DIY:                                   # diyas on the river
        x+=14*np.sin(t*.25+p)+t*3; y+=2*np.sin(t*1.1+p); k=.82+.12*np.sin(t*9+p*5)+.06*np.sin(t*17+p); s=(y-640)/200
        cv2.ellipse(B,(int(x),int(y+5*s)),(int(15*s),int(5*s)),0,0,360,(40,62,110),-1,cv2.LINE_AA); glow(B,x,y-5*s,30*s,(70,150,255),.75*k); glow(B,x,y-5*s,6*s,(170,225,255),1*k)
        for j in range(7): glow(B,x+3*np.sin(t*3+j*1.7+p),y+(14+j*9)*s,6*s,(60,130,245),.34*k*(1-j/8))
    if close: z=1.45; M=np.float32([[z,0,960-1080*z],[0,z,540-560*z]]); B=cv2.GaussianBlur(cv2.warpAffine(B,M,(W,H),borderMode=cv2.BORDER_REFLECT),(0,0),13)
    else: B=cv2.GaussianBlur(B,(0,0),2.2)
    a=q[...,3].astype(np.float32)/255; C=q[...,:3].astype(np.float32)
    lum=C.mean(-1,keepdims=True); C=C*.93+lum*.07; C*=np.array([.95,.83,.86],np.float32)*.97
    C*=1+warmG[...,None]*np.array([-.12,.20,.42]); C*=1+coolG[...,None]*np.array([.16,.04,-.04])
    w=9 if close else 5                                  # moonlight on the right-hand edges, lamplight on the left ones
    sh=lambda dx,dy:cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(W,H)); rimR=np.clip(a-cv2.GaussianBlur(sh(-w,w*.6),(0,0),w*.6),0,1)*a; rimL=np.clip(a-cv2.GaussianBlur(sh(w,-w*.3),(0,0),w*.7),0,1)*a*warmG
    C=255-(255-C)*(1-np.clip(rimR,0,1)[...,None]*np.array([255,226,190])/255*.62); C=255-(255-C)*(1-rimL[...,None]*np.array([70,160,255])/255*.8)
    back=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(480,270)),(0,0),14),(W,H))[...,None]; B=B*(1-.22*back)                    # she stands in front of the light
    im=B*(1-a[...,None])+C*a[...,None]; im=im.copy()
    for x,y,r,p,k in FL:                                 # fireflies near the lens
        X=(x+40*np.sin(t*.35+p)+t*10)%W; Y=y+26*np.sin(t*.5+p*2)-t*6; g=max(0,np.sin(t*.9+p*3))**2*k; glow(im,X,Y,r*(1.5 if close else 1),(90,225,235),.5*g)
    s=cv2.resize(im,(480,270),interpolation=cv2.INTER_AREA); hl=np.clip(s-150,0,255)*1.5; bl=cv2.resize(cv2.GaussianBlur(hl,(0,0),7),(W,H)); im=255-(255-im)*(1-np.clip(bl,0,255)/255*.42)
    im=im*vig[...,None]+np.random.default_rng(f).normal(0,2.0,(H,W,1)); return np.clip(im,0,255).astype(np.uint8)
