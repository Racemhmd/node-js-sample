import json,numpy as np,soundfile as sf
from scipy import signal
from dsp import *
import instruments as I, sfx_gen as X
D=json.load(open('../total.json'))/30; N=ns(D); m2=I.m2f
v,_=sf.read('../voice.wav'); v=signal.resample_poly(v,2,1); V=np.zeros(N); V[:min(N,len(v))]=v[:N]
V=hp(V,75); V=peq(V,230,1.5,1); V=peq(V,3400,2.5,.9); 
# compression douce
e=np.sqrt(signal.sosfiltfilt(signal.butter(1,12,fs=SR,output='sos'),V**2).clip(1e-9)); g=np.minimum(1,(e/.09)**-.4); V=V*g
V=norm_to(V,-15.5,"integrated")
if isinstance(V,tuple): V=V[0]
V=st(V); V=V+convolve_st(V,make_ir(.35,7))*.02



M=np.zeros((2,N)); r=rng(51)
def cut(a,b,f=.03):
    w=np.ones(N); i,j=ns(a),min(N,ns(b)); w[i:j]=0; w=signal.fftconvolve(w,np.hanning(ns(f))/np.hanning(ns(f)).sum(),'same'); M[:]*=w
B=60/108
def kick(): t=tt(.22); return np.sin(TAU*np.cumsum(48+110*np.exp(-t*42))/SR)*np.exp(-t*16)
def clap(): t=tt(.16); e=np.exp(-t*38)+.7*np.exp(-np.abs(t-.012)*300)+.6*np.exp(-np.abs(t-.024)*300); return bp(r.standard_normal(len(t)),900,5200)*e

VO={v['id']:(v['t0'],v['t1']) for v in json.load(open('../voice.json'))}; WD=json.load(open('../words.json'))
def wt(i,w,n=0): return [x[2] for x in WD if x[0]==i and x[1]==w][n]
B=60/120
FC=[(41,(57,60,65)),(41,(57,60,65)),(46,(58,62,65)),(48,(58,60,64))]
FM=[[(0,77),(.5,81),(1,84),(1.5,81),(2.25,82),(3,79)],[(0,81),(.75,77),(1.5,72),(2.5,77)],[(0,82),(.5,86),(1,89),(1.75,86),(2.5,82),(3,86)],[(0,84),(1,82),(1.5,79),(2.5,76),(3,79)]]
def fun(a,b,k=0,l=1.,mel=1,dr=1):
    t=a
    while t<b-.05:
        rt,ch=FC[k%4]
        for q,o in ((0,0),(1,7),(2,0),(3,7)): 
            if t+q*B<b: place(M,I.brass(m2(rt+o-(12 if o else 0)),.2,.6*l,r,"tuba"),t+q*B,.28); place(M,I.pluck(m2(rt+o),.9*l,r,.25,.6,.12),t+q*B,.7)
        for q in (.5,1.5,2.5,3.5):
            if t+q*B<b:
                for j,n in enumerate(ch): place(M,pan(I.pluck(m2(n+12),.5*l,r,.12,1.),-.4+.3*j),t+q*B,.5)
        if dr:
            for q in range(4):
                if t+q*B<b: place(M,kick() if q%2==0 else clap(),t+q*B,.45 if q%2==0 else .22)
            for q in range(8):
                if t+q*B/2<b: place(M,pan(hp(r.standard_normal(ns(.04)),7000)*np.exp(-tt(.04)*100),.4),t+q*B/2,.1)
        if mel:
            for q,n in FM[k%4]:
                if t+q*B<b: place(M,pan(I.pluck(m2(n),.8*l,r,.3,1.),.15),t+q*B,.6); place(M,pan(I.vibes(m2(n),.35*l,r,.4),-.15),t+q*B,.3)
        t+=4*B; k+=1
def stab(t,ch=(41,53,57,60,65),v=.95,d=.32):
    for h in ch: place(M,I.brass(m2(h),d,v,r,"stab"),t,.26)
    place(M,kick(),t,.9); place(M,I.timpani(m2(41),.9,r),t,.6)

def snr(t,v=.5): x=tt(.16); place(M,(bp(r.standard_normal(len(x)),1200,7000)*np.exp(-x*26)+.5*np.sin(TAU*190*x)*np.exp(-x*30))*v,t,.42)
def roll(a,b):
    t=a
    while t<b: snr(t,.18+.5*(t-a)/(b-a)); t+=.055
def slide(t,d,a,b): x=tt(d); place(M,fades(sum(np.sin(TAU*k*np.cumsum(m2(a)*(m2(b)/m2(a))**(x/d))/SR)/k for k in(1,2,3))*.3,.02,.05),t,.3)
# ===== SCORE: rewrite from here for each video =====
P_=wt('hook','plane'); roll(.0,.9); stab(.95,(41,53,57,60,65,69),.9,.3)
fun(1.0,4.0,0); cut(3.96,4.06)
fun(4.12,wt('why','trees')-.02,0,mel=0,l=.85); cut(wt('why','trees')+.35,wt('why','trees')+.42); stab(wt('why','trees')+.48,(36,48,51,55),.8,.3); fun(wt('why','building'),7.0,2,mel=0,l=.8); fun(7.02,9.8,0,l=.9)
fun(9.84,wt('mule','hated')-.05,1,mel=0,l=.85); cut(wt('mule','hated')-.04,wt('mule','hated')); stab(wt('mule','hated')+.03,(37,49,52,55,58),.95,.3); stab(wt('mule','hated')+.45,(36,48,51,54,57),.8,.22)
for i,n in enumerate((60,59,58,57)): place(M,I.brass(m2(n-12),.28 if i<3 else .7,.7,r,"tuba"),12.3+i*.26,.4)
for i in range(5): place(M,I.pluck(m2([53,56,59,62,65][i]),.8,r,.3,.7),13.7+i*.2,.6)
for h in (77,81,84,89): place(M,I.vibes(m2(h),.7,r,.9),wt('idea','idea')+.02+(h-77)*.012,.4)
fun(wt('idea','leftover'),17.35,2,l=.85); fun(17.42,18.05,0,mel=0,dr=0,l=.7); slide(18.08,.34,84,60); stab(18.44,(41,53,57,60,65),1.,.25); fun(18.9,20.15,1,mel=1,l=.85)
roll(20.2,20.75); 
for i,n in enumerate((65,69,72)): place(M,I.brass(m2(n),.22,.8,r,"stab"),20.8+i*.2,.35)
fun(21.45,wt('gero','geronimo')-.05,0,mel=0,dr=0,l=.7); 
for n in (53,60,65,69,72,77): place(M,I.brass(m2(n),.9,.85,r,"stab"),wt('gero','geronimo'),.22)
place(M,I.timpani(m2(41),1.,r),wt('gero','geronimo'),.6)
A=[wt('test','dropped'),wt('test','again'),wt('test','again',1),wt('test','again',2)]
for i,x in enumerate(A): slide(x-.02,.26,86-2*i,58); stab(x+.26,tuple(h+i for h in (41,53,57,60)),.85,.14)
fun(25.99,28.45,0,mel=0,dr=0,l=.75)
# grande marche des castors
MA=[(0,65,.4),(.5,65,.2),(.75,65,.2),(1,69,.45),(1.5,72,.45),(2,77,.9),(3,76,.4),(3.5,72,.4),(4,74,.9),(5,70,.4),(5.5,74,.4),(6,77,.9),(7,81,.9),(8,84,1.6)]
t=28.62
for q_,n,l in MA:
    for h in (0,-12): place(M,I.brass(m2(n+h),l*B,.8,r,"tuba" if l>.5 else "stab"),t+q_*B,.27)
for i in range(18):
    place(M,kick(),t+i*B/2*1,.5 if i%2==0 else .0); snr(t+i*B/2,.5 if i%2 else .25); snr(t+i*B/2+B/4,.2)
for i in range(9): place(M,I.pluck(m2([41,48,41,48,46,41,48,41,41][i]),1.,r,.4,.5,.12),t+i*B,.85)
fun(33.1,35.9,0,l=.85)
# retraite
for i,(b_,ch) in enumerate(((41,(57,60,65,69)),(46,(58,62,65,70)))): place(M,I.pad([m2(n) for n in ch],2.2,.5,r,att=.2),35.96+i*1.85,.6); place(M,I.pluck(m2(b_),.8,r,.9,.5),35.96+i*1.85,.8); place(M,I.pluck(m2(b_+7),.7,r,.7,.5),36.9+i*1.85,.7)
for q_,n in ((36.0,81),(36.45,84),(36.9,82),(37.35,81),(37.82,86),(38.1,84),(38.4,82),(38.7,81)): place(M,I.vibes(m2(n),.6,r,.8),q_,.42)
roll(39.15,39.72)
# ===== end of SCORE =====
M+=convolve_st(M,make_ir(.6,3))*.10
S=np.zeros((2,N)); q=rng(9)
def fx(x,t,db=0,p=0.):
    x=np.asarray(x,float); x=x/(abs(x).max()+1e-9); place(S,pan(x,p) if x.ndim==1 else x,t,dbg(db-6))
def boom(big=1.):
    t=tt(3.2); a=np.sin(TAU*np.cumsum(30+70*np.exp(-t*7))/SR)*np.exp(-t*2.1); n=lp(q.standard_normal(len(t)),900)*np.exp(-t*2.6)*.55; c=lp(q.standard_normal(len(t)),7000)*np.exp(-t*28)*.9; return fades(np.tanh((a+n+c)*2.2*big),.001,.4)
def splat(k=1.):
    t=tt(.4); return lp(q.standard_normal(len(t)),1500*k)*np.exp(-t*20)+.8*np.sin(TAU*np.cumsum(190*np.exp(-t*16)+55)/SR)*np.exp(-t*15)
def pop(f=500): t=tt(.14); return np.sin(TAU*np.cumsum(f*(1+2.*t/.14))/SR)*np.exp(-t*28)
def thud(f=70): t=tt(.5); return np.sin(TAU*np.cumsum(f*(.6+np.exp(-t*20)))/SR)*np.exp(-t*10)+.5*lp(q.standard_normal(len(t)),500)*np.exp(-t*24)
def whis(d,a,b): t=tt(d); return fades(np.sin(TAU*np.cumsum(a*(b/a)**(t/d))/SR)*(.4+.6*t/d),.05,.02)
def gull(): t=tt(.42); f=1050+500*np.sin(np.pi*np.minimum(1,t/.3))-250*t/.42; return fades(sum(np.sin(TAU*k*np.cumsum(f)/SR)/k for k in (1,2,3,4))*(.6+.4*np.sin(TAU*28*t)),.03,.12)
def sizz(d): return fades(hp(q.standard_normal(ns(d)),3500)*(.6+.4*smooth_noise(ns(d),q,18)),.05,.05)
def metal():
    t=tt(1.4); return sum(np.sin(TAU*f*t)*np.exp(-t*d)*a for f,d,a in ((213,7,1),(377,9,.8),(611,11,.7),(1040,13,.5),(1733,16,.4),(2710,20,.3)))+hp(q.standard_normal(len(t)),900)*np.exp(-t*16)*.9
def wh(d=.4): return X.whoosh(d,q)



def ding(n=84): return I.glock(m2(n),.9,q,1.)
def poof(): return X.whoosh(.35,q,peak=.08,f_lo=300,f_hi=1600)
def coin(): return X.clink(q,q.uniform(3200,4800),.22)
def register(): # caisse : cla-ching
    y=np.zeros(ns(1.1)); a=X.clink(q,1900,.12); y[:len(a)]+=a
    for f in (2637,3520,5274): t=tt(1.); y[ns(.1):ns(.1)+len(t)]+=np.sin(TAU*f*t)*np.exp(-t*6)*.6
    d=X.rattle(.25,q); d=d.mean(0) if d.ndim>1 else d; y[ns(.1):ns(.1)+len(d)]+=.25*d/abs(d).max(); return y
def beep(): t=tt(.17); return fades(np.sin(TAU*1975*t)+.4*np.sin(TAU*3950*t),.004,.02)
def crunch(): t=tt(.15); return bp(q.standard_normal(len(t)),700,5200)*np.exp(-t*26)*(np.sin(TAU*36*t)>-.2)
def knock(f=230): t=tt(.2); return (np.sin(TAU*np.cumsum(f*(.7+np.exp(-t*60)))/SR)+.6*bp(q.standard_normal(len(t)),400,1800))*np.exp(-t*34)
def cry(): t=tt(.8); f=560*(1-.25*t/.8)*(1+.05*np.sin(TAU*7*t)); return reson(sum(np.sin(TAU*h*np.cumsum(f)/SR)/h for h in range(1,7)),1000,1.3)*np.sin(np.pi*t/.8)**.6
def flut(d): t=tt(d); return lp(q.standard_normal(len(t)),2200)*np.abs(np.sin(TAU*11*t))*np.sin(np.pi*t/d)
def mono(x): return x.mean(0) if x.ndim>1 else x
def boing(d=.45,f0=180): t=tt(d); f=f0*(1+.7*np.sin(TAU*13*t)*np.exp(-t*5)+.9*t); return np.sin(TAU*np.cumsum(f)/SR)*np.exp(-t*5.5)


def drone(d,f=88): x=tt(d); return fades((sum(np.sin(TAU*f*k*x*(1+.004*np.sin(TAU*5*x)))/k for k in range(1,8))+.6*bp(q.standard_normal(len(x)),200,900))*(.8+.2*np.sin(TAU*22*x)),.25,.4)
def wind(d): x=tt(d); return fades(bp(q.standard_normal(len(x)),400,2400)*(.6+.4*smooth_noise(len(x),q,4)),.1,.25)
def eek(f=700,d=.55): x=tt(d); ff=f*(1+.35*np.sin(np.pi*x/d))*(1+.04*np.sin(TAU*13*x)); return reson(sum(np.sin(TAU*h*np.cumsum(ff)/SR)/h for h in range(1,6)),1700,1.2)*np.sin(np.pi*x/d)**.5
def bray():
    a=[]; 
    for f,d in((520,.28),(230,.34),(500,.26),(210,.36)): x=tt(d); a.append(fades(reson(np.sign(np.sin(TAU*np.cumsum(f*(1-.15*x/d)*(1+.03*np.sin(TAU*24*x)))/SR)),1100,1.1)+.2*bp(q.standard_normal(len(x)),600,3000),.02,.05))
    return np.concatenate(a)
def chew(): x=tt(.07); return bp(q.standard_normal(len(x)),900,4500)*np.exp(-x*50)
def splash(d=.9): x=tt(d); return (lp(q.standard_normal(len(x)),3500)*np.exp(-x*5)+.5*hp(q.standard_normal(len(x)),2500)*np.exp(-x*7))*np.minimum(1,x/.03)
# ===== EFFECTS: rewrite from here for each video =====
fx(drone(4.2),0,-15,.2); fx(wind(4.1),0,-15); fx(eek(760),.02,-10); fx(eek(900,.4),2.55,-18,.5); fx(pop(460),wt('hook','seventy'),-6)
for i in range(16): 
    x=4.2+i*.083
    if x<wt('why','trees'): fx(chew(),x,-9,-.5)
tr=wt('why','trees'); fx(whis(.45,500,140),tr,-14); fx(boom(.6),tr+.48,-5,.4); fx(splat(.6),tr+.5,-8,.4); dm=wt('why','dams'); fx(splash(),dm-.15,-6)
fx(wh(.4),6.82,-6); fx(drone(2.4,120),7.2,-22); fx(ding(91),wt('why','deep')+.35,-9)
for i in range(6): fx(knock(260 if i%2 else 200),9.95+i*.22,-9)
ht=wt('mule','hated'); fx(bray(),ht-.02,-7,.3); fx(thud(60),ht+.12,1); fx(thud(56),ht+.54,1); fx(pop(300),ht,-5); fx(sizz(1.2),12.25,-17); fx(whis(.7,620,230),wt('mule','overheated')+.1,-15)
fx(wh(.4),13.46,-6); fx(ding(96),wt('idea','idea')+.02,-5); fx(X.whoosh(.45,q),wt('idea','parachutes')-.05,-5); fx(pop(260),wt('idea','parachutes')+.2,-3)
for i in range(9): fx(chew(),17.45+i*.06,-15)
fx(thud(55),18.44,3); fx(boing(.5,220),18.46,-4); fx(eek(820,.45),18.55,-10)
fx(wh(.4),20.2,-8); fx(X.applause(1.1,q),20.8,-23); fx(ding(98),wt('gero','geronimo')+.02,-7)
for i,x in enumerate(A): fx(whis(.27,1500-180*i,420),x-.03,-13); fx(thud(62-3*i),x+.25,3); fx(splat(.7),x+.25,-10); fx(eek(780-90*i,.26),x,[-9,-12,-24,-40][i])
fx(boing(.4,170),wt('climb','climbed'),-9); fx(knock(170),wt('climb','box')+.2,-1); fx(knock(140),wt('climb','box')+.32,-3)
fx(wh(.4),28.32,-6); fx(drone(3.2),28.4,-13,-.2); s7=wt('drop','seventy'); fx(pop(430),s7,-4); fx(ding(93),wt('drop','seventy',1),-6)
for i in range(18): fx(wh(.2),29.0+i*.09,-19,-.8+i*.09)
for i in range(14): fx(thud(80+6*(i%4)),wt('drop','landed')+i*.075,-9,-.7+i*.1)
fx(wh(.4),32.86,-6); fx(splash(.8),33.15,-10)
for i in range(12): fx(knock(210+18*i),33.3+i*.085,-12,.3)
fx(ding(91),wt('home','homes'),-8); th=wt('end','three')
fx(pop(420),wt('end','first'),-8); [fx(pop(520+90*i),th-.03+i*.13,-6,(-.5,.5,.2)[i]) for i in range(3)]; [fx(ding(88+[0,4,7,12][i]),th+.25+i*.13,-13) for i in range(4)]; fx(ding(101),38.72,-9); fx(drone(.75),39.05,-16)
# ===== end of EFFECTS =====
# mixage : musique sous la voix
env=np.zeros(N)
for s in json.load(open('../voice.json')): env[ns(max(0,s["t0"]-.06)):ns(s["t1"]+.05)]=1
env=signal.fftconvolve(env,np.hanning(ns(.22))/np.hanning(ns(.22)).sum(),'same').clip(0,1)
nm=lambda x,l:(lambda z:z[0] if isinstance(z,tuple) else z)(norm_to(x,l,"integrated"))
M=nm(M,-24.5)*dbg(1)**(4.5-6.0*env); S=S*dbg(1)**(-7.*env)
w=np.zeros(N); pass; w=signal.fftconvolve(w,np.hanning(ns(.12))/np.hanning(ns(.12)).sum(),"same").clip(0,1); S=S*dbg(1)**(-7*w); V=V*dbg(1)**(2.5*w)
rb=lambda x,a,b:20*np.log10(np.sqrt((bp(x,300,3500)[...,ns(a):ns(b)]**2).mean())+1e-9)
for a,b in list(VO.values()): print(a,"voice-minus-rest dB",round(rb(V,a,b)-rb(M+S,a,b),1))
print("voix",integrated(V),"mus",integrated(M),"sfx",integrated(S))
Y=V+M+S; Y=Y*dbg(-14-integrated(Y))
# limiteur (crêtes mesurées en x4)
Y=lp(Y,16500,4); up=np.abs(signal.resample_poly(Y,4,1,axis=-1)).max(0)[:4*N].reshape(-1,4).max(1); pk=up; from scipy.ndimage import maximum_filter1d,uniform_filter1d
g=np.minimum(1,.84/np.maximum(maximum_filter1d(pk,ns(.008)),1e-6)); g=uniform_filter1d(maximum_filter1d(-g,ns(.03))*-1,ns(.006)) ; Y=Y*g
Y[:,-ns(.12):]*=np.linspace(1,0,ns(.12)); print("final",integrated(Y),true_peak(Y)); sf.write('mix.wav',Y.T,SR,subtype='PCM_24')
