# SFX originales sintetizados (sin muestras de terceros)
import numpy as np, wave, sys
SR=48000; DUR=31.6
out=np.zeros(int(SR*DUR))
rng=np.random.default_rng(7)
def env(n,a=0.005,r=None):
    e=np.ones(n);ka=int(a*SR);e[:ka]=np.linspace(0,1,ka)
    e*=np.exp(-np.linspace(0,6,n)) if r is None else 1
    return e
def lp(x,k):  # simple moving average lowpass
    return np.convolve(x,np.ones(k)/k,mode='same')
def add(t,sig,g):
    i=int(t*SR);out[i:i+len(sig)]+=sig[:len(out)-i]*g
def thud(): n=int(.16*SR);return lp(rng.standard_normal(n),40)*env(n)*4
def swish(): n=int(.28*SR);x=rng.standard_normal(n);x=x-lp(x,6);w=np.sin(np.linspace(0,np.pi,n));return x*w*.5
def pop(): n=int(.09*SR);tt=np.arange(n)/SR;f=900-5000*tt;return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n)
def click(): n=int(.035*SR);tt=np.arange(n)/SR;return np.sin(2*np.pi*2200*tt)*env(n)
def scratch(): n=int(.14*SR);x=rng.standard_normal(n);x=lp(x,3)-lp(x,12);return x*np.hanning(n)*1.5
def stamp(): n=int(.2*SR);tt=np.arange(n)/SR;return (np.sin(2*np.pi*110*tt)+.4*lp(rng.standard_normal(n),20))*env(n)
for t in (1.52,1.84,2.28): add(t-.02,thud(),.5)
add(5.95,pop(),.35)
for t in (7.75,10.3,15.5,23.45,26.0): add(t,swish(),.3)
for t in (17.28,17.85,18.44,19.68,22.76): add(t,click(),.25)
for i in range(4): add(24.0+i*.3,scratch(),.3)
add(9.6,scratch(),.35)
add(27.12,stamp(),.45); add(28.24,pop(),.3)
out=np.clip(out,-1,1)
with wave.open(sys.argv[1],'w') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767*.8).astype('<i2').tobytes())
