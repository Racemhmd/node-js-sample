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
# dark fantasy, D minor: low strings, war drums, a music-box lullaby for the baby, choir-like pads for the moon
O=wt('hook','opened'); DR=wt('drink','drinking'); HE=wt('nova','hear'); TO=wt('touch','touched'); BB=wt('baby','baby'); SE=wt('voice','second'); MO=wt('moon','opened')
def pads(t,d,ch,v=.5,a=.15): place(M,I.pad([m2(n) for n in ch],d,v,r,att=a),t,.6)
def low(t,n,d=.5,v=.9): place(M,I.brass(m2(n),d,v,r,"tuba"),t,.42)
def drum(t,v=1.): place(M,I.timpani(m2(38),v,r),t,.62); place(M,kick(),t,.6*v)
def war(t0,t1,B=.27,rt=(38,38,41,36),v=1.):
    t=t0;k=0
    while t<t1-.05:
        n=rt[(k//8)%len(rt)]
        if k%8 in (0,3,6): drum(t,.8*v)
        place(M,I.pluck(m2(n+(12 if k%2 else 0)),.95*v,r,.22,.5,.12),t,.75)
        if k%2: place(M,pan(hp(r.standard_normal(ns(.05)),5000)*np.exp(-tt(.05)*80),.3),t,.12)
        if k%8==0:
            for h in (12,19,24): place(M,I.brass(m2(n+h),.42,.75*v,r,"stab"),t,.17)
        t+=B;k+=1
pads(.0,2.6,(38,45,50,53),.5); 
for i in range(5): drum(.05+i*.5,.5+.1*i)
for h in (26,38,45,50,53,57): place(M,I.brass(m2(h),1.,.95,r,"tuba" if h<40 else "stab"),O,.24)
drum(O,1.)
war(3.4,8.0); cut(7.96,8.06)
pads(8.05,2.3,(38,45,53,57),.45); 
for i,n in enumerate((74,72,69,65,62,60,57,53)): place(M,pan(I.vibes(m2(n),.6,r,.6),(-.4,.4)[i%2]),8.2+i*.24,.42)
pads(10.3,2.5,(26,38,41,45),.6)
for i in range(4): drum(10.35+i*.55,.6)
low(DR,26,1.,1.)
war(12.66,14.0,.2,(38,39),1.); cut(13.98,14.08); pads(14.05,1.4,(50,57,62),.35)
pads(15.25,2.3,(38,50,57,60),.42,.2); pads(HE-.05,1.7,(50,57,64,69),.5,.1)
for i,n in enumerate((81,86,88,93)): place(M,I.vibes(m2(n),.6,r,.9),HE+i*.13,.4)
pads(19.3,3.2,(46,53,62,65),.45,.2)
LU=[(0,74),(.42,77),(.84,81),(1.4,79),(1.82,77),(2.24,76),(2.8,77),(3.22,74),(3.64,69)]
for q_,n in LU:
    place(M,I.musicbox(m2(n),.75,r),TO+.1+q_*.72,.5)
pads(22.45,1.5,(41,53,60,69),.5,.1)
pads(23.95,3.5,(46,53,58,65),.5,.2)
for q_,n in LU: place(M,I.musicbox(m2(n),.7,r),24.2+q_*.82,.45)
cut(27.4,27.5); pads(27.5,2.4,(37,38,44),.55,.3); low(SE,25,1.2,.9); drum(SE,.9)
for i in range(4): drum(28.9+i*.42,.5+.12*i)
pads(29.7,2.4,(38,45,50,57,62),.5,.6)
for i in range(9): place(M,I.pluck(m2(50+i),.6,r,.2,.7),30.7+i*.13,.4)
cut(MO-.12,MO-.02)
for h in (26,38,45,50,53,57,62,65): place(M,I.brass(m2(h),.7,.8,r,"tuba" if h<40 else "stab"),MO,.13); place(M,I.brass(m2(h),1.1,1.,r,"tuba" if h<40 else "stab"),33.16,.24)
drum(MO,.6); drum(33.16,1.)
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
def roar(d=1.2,f=62):
    x=tt(d); ff=f*(1+.5*np.sin(np.pi*x/d))*(1+.06*np.sin(TAU*23*x)); y=sum(np.sin(TAU*h*np.cumsum(ff)/SR)/h**.7 for h in range(1,16))+1.6*lp(q.standard_normal(len(x)),900); return np.tanh(reson(y,420,1.1)*.8)*np.sin(np.pi*x/d)**.5
def flame(d=.6): x=tt(d); return bp(q.standard_normal(len(x)),200,2600)*np.sin(np.pi*x/d)**.6*(.7+.3*smooth_noise(len(x),q,24))
def ice(): x=tt(.7); return sum(np.sin(TAU*q.uniform(2200,7000)*x)*np.exp(-x*q.uniform(8,24)) for _ in range(9))+hp(q.standard_normal(len(x)),4000)*np.exp(-x*30)
def rumble(d): x=tt(d); return lp(q.standard_normal(len(x)),140)*np.sin(np.pi*x/d)**.4
def whale(d=1.3,f=240): x=tt(d); ff=f*(1+.45*np.sin(np.pi*x/d*1.3))*(1+.02*np.sin(TAU*6*x)); return sum(np.sin(TAU*h*np.cumsum(ff)/SR)/h**1.5 for h in range(1,6))*np.sin(np.pi*x/d)**.7
def drips(t0,t1,n):
    for i in range(n): fx(pop(q.uniform(500,1100)),t0+(t1-t0)*i/n,-20,q.uniform(-.7,.7))
for i,x in enumerate((.1,.5,.95,1.4,1.8)): fx(flame() if i%2==0 else ice(),x,-11,(-.6,.6)[i%2])
fx(rumble(2.4),.2,-6); fx(crunch(),O-.1,-6); fx(roar(1.0,48),O,-7); fx(boom(.9),O,-5)
for i,x in enumerate((3.4,3.7,4.0,4.25)): fx((flame,ice)[i%2](),x,-10,(-.5,.5)[i%2])
fx(flame(1.0),4.44,-3); fx(ice(),5.5,-3); fx(ice(),5.75,-7,.4); fx(boom(.8),6.47,-3); fx(sizz(1.4),6.5,-11); fx(thud(60),7.1,-3); fx(thud(66),7.4,-3); fx(ice(),7.2,-9,.5); fx(flame(.7),7.0,-7,-.5)
fx(wh(.5),7.9,-7); drips(8.2,10.2,14); fx(rumble(2.),8.3,-8)
for i in range(4): fx(thud(48),10.35+i*.55,-1); fx(poof(),10.45+i*.55,-12)
fx(mono(X.bubbles(1.8,q,12)),10.5,-13); fx(roar(1.0,44),DR+.35,-9)
fx(roar(1.1,66),12.66,-3); fx(boom(.8),12.68,-4)
for i in range(12): fx(knock(150),12.8+i*.09,-13,(-.6,.6)[i%2])
fx(mono(X.breeze(1.6,q)),13.8,-14)
fi,ic=wt('nova','fire'),wt('nova','ice'); fx(flame(.3),fi-.12,-9,-.4); fx(poof(),fi+.18,-8,-.4); fx(ice(),ic-.1,-12,.4); fx(poof(),ic+.2,-8,.4)
fx(whale(1.4,300),HE,-10); fx(ding(93),HE,-13)
fx(rumble(1.5),19.3,-9); fx(ding(86),TO,-7); fx(ding(93),TO+.1,-9); fx(whale(1.6,180),TO+.3,-12)
fx(whale(1.0,260),23.4,-9); fx(drop_() if 'drop_' in globals() else pop(800),23.1,-12)
fx(roar(.6,70),23.9,-9); fx(whale(1.1,420),BB+.75,-10); fx(whale(1.0,380),26.5,-9)
for i in range(5): fx(pop(900+60*i),25.8+i*.3,-17)
fx(boom(1.),SE,-2); fx(whale(2.4,58),SE+.1,-3); fx(rumble(2.6),28.4,-4)
fx(wh(1.2),30.4,-9); fx(crunch(),32.1,-7); fx(crunch(),32.2,-7)
fx(boom(1.1),MO,-7); fx(boom(1.),33.16,-1); fx(roar(1.15,34),33.14,-2)
for i in range(16): fx(ding(84+i%5*3),MO+.12+i*.055,-17,(-.7,.7)[i%2])
fx(thud(50),MO+.95,-1)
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
