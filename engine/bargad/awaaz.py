"""Night sounds made from numbers: crickets and leaf rustle that follows the same gusts as the picture. python awaaz.py SECONDS OUTDIR"""
import sys, numpy as np, wave
from scipy.signal import butter, sosfilt
S=44100; T=float(sys.argv[1]); O=sys.argv[2]; n=int(T*S); t=np.arange(n)/S; r=np.random.default_rng(3)
def save(f,a): a=a/np.abs(a).max()*.7; w=wave.open(f'{O}/{f}','wb'); w.setparams((2,2,S,0,'NONE','')); w.writeframes((a.T*32767).astype('<i2').tobytes()); w.close()
out=np.zeros((2,n))
for k in range(9):                                            # each cricket: 3-4 short pulses, then a rest, at its own pitch and place
    f=r.uniform(3900,5000); pan=r.random(); g=r.uniform(.15,1)**2; x=r.random(); rate=r.uniform(1.3,2.3)
    while x<T:
        for i in range(r.integers(3,5)):
            a=int((x+i*.034)*S); m=int(.021*S)
            if a+m<n: u=np.arange(m)/m; s=np.sin(2*np.pi*f*np.arange(m)/S+.3*np.sin(u*9))*np.sin(np.pi*u)**1.5*g*(.8+.2*r.random()); out[0,a:a+m]+=s*np.sqrt(1-pan); out[1,a:a+m]+=s*np.sqrt(pan)
        x+=1/rate*r.uniform(.92,1.1)
d=int(.043*S); out[:,d:]+=.25*out[::-1,:-d]; save('jheengur.wav',out)
gust=lambda q:1.0+3.6*np.exp(-((q-4.6)/1.15)**2)+1.6*np.exp(-((q-6.6)/.8)**2)+2.5*np.exp(-((q-10.9)/1.2)**2)
e=(gust(t-1.0)/5)**1.8; z=[]
for c in range(2): w=sosfilt(butter(2,[1500,7500],'band',fs=S,output='sos'),r.normal(size=n)); lf=np.abs(sosfilt(butter(2,14,'low',fs=S,output='sos'),r.normal(size=n))); z.append(w*e*(.35+lf/lf.mean()))
save('patte.wav',np.array(z))
