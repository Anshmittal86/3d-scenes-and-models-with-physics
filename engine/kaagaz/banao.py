"""Render the reel: python banao.py sim | draw K N | sound | join.   Each shot = (set, seconds, caption)"""
import sys, os, pickle, importlib
from kaagaz import *
SH=[('deewar',8.0),('bord',7.0),('sadak',8.0),('hoarding',7.6),('rassi',7.0)]; OPT=dict(hoarding=dict(sub=40,sweeps=8),rassi=dict(sweeps=9)); HALF=dict(deewar=2.5,bord=1.35,sadak=2.4,hoarding=3.9,rassi=2.0)
def extra(n,F,w,m):
    if n=='bord': w.arr['anc']=w.arr['anc'].reshape(-1,3)+[0,-.004,0]; return m.pins(F,w)
    if n=='sadak': return m.Gola(w,len(w.H))
    if n=='hoarding': return m.dori(F,w)
    if n=='rassi': return m.rassi(F,w)
c=sys.argv[1]; os.makedirs('fr',exist_ok=True)
if c=='draw':
    k,N=int(sys.argv[2]),int(sys.argv[3]); only=sys.argv[4:]; g=0
    for n,sec in SH:
        nf=int(sec*FPS)
        if not only or n in only:
            m=importlib.import_module('film_'+n); w=m.duniya(); w.run(sec,log=False,**OPT.get(n,{})); F=Film('set_'+n,w,half=HALF[n]); F.extra=extra(n,F,w,m)
            for f in range(k,nf,N): cv2.imwrite(f'fr/{n}_{f:04d}.jpg',F.frame(f),[1,96])
            print(n,'done',flush=True)
if c=='sound':
    from scipy.signal import butter,sosfilt; import wave
    S=44100; r=np.random.default_rng(1); out=[]
    for n,sec in SH:
        m=importlib.import_module('film_'+n); w=m.duniya(); w.run(sec,log=False,**OPT.get(n,{})); N=int(sec*S); t=np.arange(N)/S; ft=np.arange(len(w.H))/FPS; T=w.arr['ti'][::7]; V=np.diff(w.H,axis=0,prepend=w.H[:1])*FPS
        # flutter you hear = how fast the sheets bend, frame by frame, spread left to right by where they are
        Vt=V[:,T]; be=np.linalg.norm(Vt[:,:,0]-Vt[:,:,1],axis=-1)+np.linalg.norm(Vt[:,:,1]-Vt[:,:,2],axis=-1); x=w.H[:,T[:,0],0]; pn=np.clip(.5+x/(5. if n!='hoarding' else 9.),.1,.9); big=n=='hoarding'; st=np.zeros((2,N))
        for c_ in range(2):
            e=(be**1.5*(pn if c_ else 1-pn)).mean(1); e=np.interp(t,ft,e); e=e/ (1e-6+np.percentile(e,97)); noise=r.normal(size=N); lo,hi=(90,1400) if big else (900,6800)
            b=sosfilt(butter(2,[lo,hi],'band',fs=S,output='sos'),noise); b/=b.std(); cr=sosfilt(butter(2,38 if not big else 16,'low',fs=S,output='sos'),r.normal(size=N)); cr=np.clip(cr/cr.std(),0,3)**2.2; cl=(r.random(N)<.0016*np.clip(e,0,1.4)*(1 if not big else .25))*r.uniform(.3,1,N); cl=sosfilt(butter(2,[lo*1.5,hi],'band',fs=S,output='sos'),np.convolve(cl,np.exp(-np.arange(900)/(90. if not big else 420.)),'same')*noise); st[c_]=.16*b*np.clip(e,0,1.5)**1.1*(.25+cr*.5)+1.1*cl
        g=np.interp(t,np.arange(len(w.gt))*w.gdt,w.gt); g=(g/g.max())**1.4
        for c_ in range(2): q=sosfilt(butter(2,[70,520],'band',fs=S,output='sos'),r.normal(size=N)); q/=q.std(); st[c_]+=.055*q*(.15+g)
        fd=np.clip(np.minimum(t/.10,(sec-t)/.10),0,1); out.append(st*fd); print(n,np.abs(st).max().round(2),flush=True)
    a=np.concatenate(out,1); a=np.tanh(a/np.percentile(np.abs(a),99.7)*.8)*.8; w=wave.open('awaaz.wav','wb'); w.setparams((2,2,S,0,'NONE','')); w.writeframes((a.T*32767).astype('<i2').tobytes()); w.close()
if c=='join':
    i=0; os.makedirs('seq',exist_ok=True); [os.remove('seq/'+f) for f in os.listdir('seq')]
    for n,sec in SH:
        for f in range(int(sec*FPS)): os.symlink(os.path.abspath(f'fr/{n}_{f:04d}.jpg'),f'seq/{i:05d}.jpg'); i+=1
    T=i/FPS; subprocess.check_call(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i','seq/%05d.jpg','-i',sys.argv[2],'-vf',f'fade=t=in:d=0.4,fade=t=out:st={T-.6}:d=0.6,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','20','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[3]]); print('film',T,'s')
