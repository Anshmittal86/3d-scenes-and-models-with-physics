"""One picture of every print, for choosing: python namoona.py out.jpg"""
import sys; from purana import *
srgb=lambda a: (np.where(a<.0031308,a*12.92,1.055*np.clip(a,1e-9,1)**(1/2.4)-.055)*255).clip(0,255)
O=['film','mela','dangal','jadu','naukri','rakt','chowkidar','tuition','tota','pamphlet','chitthi','akhbar','akhbar2','kamra','flex']; H=620; it=[]
for i,n in enumerate(O): a,_=purana(n,.22+.03*(i%4),i+2,(2,2) if n in('akhbar','akhbar2','film','dangal') else None,.06 if n in('film','mela','dangal','jadu','naukri') else 0); h=int(H*(.62 if n in('kamra','flex') else 1)); a=cv2.resize(a,(int(a.shape[1]*h/a.shape[0]),h),interpolation=cv2.INTER_AREA); it.append(a)
rows=[it[:5],it[5:10],it[10:]]; W=2960; pad=34; C=np.full((len(rows)*(H+pad*2)+pad,W,3),(58,66,60),np.float32); y=pad
for r in rows:
    tw=sum(a.shape[1] for a in r); g=(W-tw)/(len(r)+1); x=g
    for a in r:
        yy=int(y+(H-a.shape[0])/2); xx=int(x); h,w=a.shape[:2]; sh=np.zeros(C.shape[:2],np.float32); sh[yy+10:yy+10+h,xx+8:xx+8+w]=a[...,3]; sh=cv2.GaussianBlur(sh,(0,0),12)[...,None]; C*=1-.55*sh; al=a[...,3:]; C[yy:yy+h,xx:xx+w]=C[yy:yy+h,xx:xx+w]*(1-al)+srgb(a[...,:3])*al; x+=w+g
    y+=H+pad*2
cv2.imwrite(sys.argv[1],C[...,::-1].clip(0,255).astype(np.uint8),[1,92])
