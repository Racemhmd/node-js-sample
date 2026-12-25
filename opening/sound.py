# Original sound of the opening (synthesised here). usage: python3 sound.py opening.wav
import numpy as np, sys, wave
from scipy.signal import butter, sosfilt
R=48000; N=int(R*3.5); r=np.random.default_rng(7); L=np.zeros((N,2)); t0=lambda s:int(s*R)
def f(x,k,c,o=2): return sosfilt(butter(o,c,k,fs=R,output='sos'),x)
def put(x,s,g=1,p=0):
    i=t0(s); x=x[:N-i]; L[i:i+len(x),0]+=x*g*np.sqrt((1-p)/2)*1.414; L[i:i+len(x),1]+=x*g*np.sqrt((1+p)/2)*1.414
T=lambda d:np.arange(int(R*d))/R
# rise under the eye
t=T(.42); k=t/.42; put(np.sin(2*np.pi*np.cumsum(90+500*k**3)/R)*k**2*.5,0,.5); put(f(r.normal(size=len(t)),'bandpass',[900,6000])*k**3,0,.5)
def tone(fr,d,a): t=T(d); return np.sin(2*np.pi*fr*t)*np.exp(-t/a)
put(sum(tone(m,.5,.12)*g for m,g in((1568,.5),(2349,.4),(3136,.25))),.12,.22,.2)       # sparkle of the pupil
def slash(s,p):
    t=T(.34); e=np.minimum(t/.05,1)*np.exp(-np.maximum(t-.05,0)/.07); n=r.normal(size=len(t))
    put(f(n,'bandpass',[1200,9000])*e,s-.06,.75,p); put(f(n[::-1],'bandpass',[300,1400])*e,s-.06,.6,-p)
    put(sum(tone(m,.6,a)*g for m,a,g in((2210,.16,.4),(3570,.13,.35),(5230,.1,.3),(7100,.07,.2))),s,.3,p)
slash(.42,.3)
# impact + drum + power chord
t=T(1.0); put(np.sin(2*np.pi*np.cumsum(46+120*np.exp(-t/.035))/R)*np.exp(-t/.24),.5,1.15); put(f(r.normal(size=len(t)),'lowpass',1800)*np.exp(-t/.05),.5,.9)
t=T(.95); c=sum(sum(np.sin(2*np.pi*m*(1+d)*h*t)/h for h in range(1,9)) for m in(110,164.8,220,329.6) for d in(-.003,.003))
e=np.minimum(t/.006,1)*np.exp(-t/.42)*np.clip((.95-t)/.08,0,1); put(f(np.tanh(c*.5),'lowpass',4200)*e,.5,.3)
for s,m in((.72,880),(.86,1174.7),(1.0,1318.5)): put(tone(m,.5,.13)+.4*tone(m*2,.5,.08),s,.16,(s-.86)*2)
# electricity under the eye, second hit (SHORTS), ribbon, breaking glass
for q in r.uniform(.16,.42,16): t=T(.02); put(f(r.normal(size=len(t)),'bandpass',[2500,11000])*np.exp(-t/.004),q,.5,r.uniform(-.8,.8))
t=T(.5); put(np.sin(2*np.pi*np.cumsum(58+150*np.exp(-t/.025))/R)*np.exp(-t/.13),.64,.9); put(f(r.normal(size=len(t)),'bandpass',[300,5000])*np.exp(-t/.03),.64,.55)
t=T(.2); put(f(r.normal(size=len(t)),'bandpass',[1500,7000])*np.sin(np.pi*t/.2)**2,.72,.35,.5)
for q in range(22): t=T(.3); put(np.sin(2*np.pi*r.uniform(2600,8200)*t)*np.exp(-t/r.uniform(.02,.08)),2.5+r.exponential(.07),.075,r.uniform(-.9,.9))
slash(2.5,-.3); t=T(.6); put(np.sin(2*np.pi*np.cumsum(40+90*np.exp(-t/.03))/R)*np.exp(-t/.14),2.52,.6)
# like, subscribe, bell: whoosh in, three mouse clicks, a rising pop on each, then the bell, over a low pad
t=T(.24); put(f(r.normal(size=len(t)),'bandpass',[500,4500])*np.sin(np.pi*t/.24)**2,.8,.4,-.2)
for c,m,p in((1.26,520,-.5),(1.58,660,0),(1.92,830,.5)):
    for q,g in((c-.01,.9),(c+.05,.45)): t=T(.03); put(f(r.normal(size=len(t)),'bandpass',[1800,8000])*np.exp(-t/.003),q,g,p)
    t=T(.14); put(np.sin(2*np.pi*np.cumsum(m*(.6+.9*(t/.14)**.5))/R)*np.exp(-t/.05),c,.42,p)
for s,m,g in((1.93,1760,.34),(2.05,2349,.32)): put(sum(tone(m*h,.9,a)*k for h,a,k in((1,.3,1),(2.01,.16,.4),(3.02,.08,.25))),s,g,.35)
t=T(1.4); put(sum(np.sin(2*np.pi*m*t) for m in(110,164.8,220))*np.sin(np.pi*t/1.4)**1.5,1.05,.14)
L=np.stack([f(L[:,i],'highpass',30) for i in(0,1)],1); L=np.tanh(L*.9); L*=.54/abs(L).max()
L[-2400:]*=np.linspace(1,0,2400)[:,None]
w=wave.open(sys.argv[1],'wb'); w.setparams((2,2,R,0,'NONE','')); w.writeframes((L*32767).astype('<i2').tobytes()); w.close()
