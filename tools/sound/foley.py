"""All sound effects and room tones, synthesised from first principles (modal resonators, filtered noise). usage: foley.py <out dir>"""
import sys,os,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
O=sys.argv[1]; SR=44100; R=np.random.default_rng(11); os.makedirs(O,exist_ok=True)
T=lambda s:np.arange(int(s*SR))/SR
nz=lambda s:R.standard_normal(int(s*SR))
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def slow(s,f,seed=0):   # smooth random control curve 0..1
    r=np.random.default_rng(seed); n=int(s*f)+3; return np.interp(np.arange(int(s*SR))/SR*f,np.arange(n),r.random(n))
def modal(fr,dec,amp,s,click=.0):
    t=T(s); y=sum(a*np.sin(2*np.pi*f*t+R.random()*6)*np.exp(-t*d) for f,d,a in zip(fr,dec,amp)); 
    if click: y+=click*bp(nz(s),1500,9000)*np.exp(-t*900)
    return y*np.minimum(1,t/.0006)
def room(s=.5,dec=9,bright=3500,seed=3):
    r=np.random.default_rng(seed); n=int(s*SR); t=np.arange(n)/SR; h=np.stack([lp(r.standard_normal(n),bright)*np.exp(-t*dec) for _ in (0,1)],1); return h/np.sqrt((h**2).sum(0))
def wet(x,k=.25,h=None):
    h=room() if h is None else h; x=x if x.ndim==2 else np.stack([x,x],1); L=len(x)+len(h)-1; y=np.zeros((L,2)); y[:len(x)]+=x
    for c in (0,1): y[:,c]+=k*fftconvolve(x[:,c],h[:,c])
    return y
def put(b,x,at,g=1,pan=0):
    i=int(at*SR); x=x if x.ndim==2 else np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.41; n=min(len(x),len(b)-i)
    if n>0 and i>=0: b[i:i+n]+=x[:n]*g
def save(n,x,peak=.7,fade=.02):
    x=x if x.ndim==2 else np.stack([x,x],1); x=x-x.mean(0); x=x/np.abs(x).max()*peak; f=int(fade*SR); x[-f:]*=np.linspace(1,0,f)[:,None]; sf.write(f'{O}/{n}.wav',x.astype('float32'),SR); print(n,round(len(x)/SR,2),end='  ')
HALL=room(1.6,3.2,2600,5); SMALL=room(.35,14,3800,6); STREET=room(1.1,4.5,1800,8)
# coins
def coin(f0,s=.9,h=1): fr=[f0,f0*1.51,f0*2.32,f0*2.93,f0*3.71,f0*4.6]; return modal(fr,[9,11,15,18,24,30],[1,.7,.6,.35,.3,.2],s,.5*h)+modal([170,310],[60,80],[.8,.5],s)*.9*h
for i,f in enumerate([3150,3550,4100,2650,2250]): save(f'coin{i+1}',wet(coin(f),.18,SMALL),.55)
b=np.zeros((int(2.6*SR),2)); t=0; k=0
while t<2.1: put(b,coin(2500+R.normal(0,30),.4,.6),t,.75*(1-t/2.6)+.15,.1); dt=.21*(1-t/2.2)**1.3+.013; t+=dt; k+=1
save('coin-settle',wet(b,.18,SMALL),.5)
b=np.zeros((int(1.5*SR),2)); 
for i in range(26): put(b,coin(R.uniform(2300,4200),.35,.7),R.beta(2,2.2)*1.1,R.uniform(.12,.5),R.uniform(-.5,.5))
put(b,bp(nz(1.2),900,5000)*np.hanning(int(1.2*SR))*.12,0); save('coins-slide',wet(b,.2,SMALL),.55)
# ticks
def tick(f,g=1,d=130): return modal([f,f*1.63,f*2.71,f*4.1],[d,d*1.3,d*1.8,d*2.2],[1,.6,.45,.3],.09,.9)*g
save('tick-watch',wet(tick(3900,1,260),.15,SMALL),.4)
def bed(s): return np.zeros((int(s*SR),2))
W=26.5
def loopnoise(s,seed): r=np.random.default_rng(seed); return r.standard_normal(int(s*SR))
def wind(s,seed,lo=140,hi=650,depth=.8):
    x=loopnoise(s,seed); a=slow(s,.35,seed+1); y=bp(x,lo,hi)*(1-depth+depth*a**1.6); wh=bp(x,520,760,3)*np.clip(slow(s,.22,seed+2)-.55,0,1)*2.2; return y+wh*.5
def lr(f,s,seed): return np.stack([f(s,seed),f(s,seed+50)],1)
# a quiet room: air, faint wind at the sash, a mantel clock
rm=lr(lambda s,q:lp(loopnoise(s,q),180)*.8+bp(loopnoise(s,q+9),300,900)*.05,W,20)*.35+lr(wind,W,30)*.12
save('room',rm,.18)
ck=bed(W)
for i in range(int(W)): put(ck,modal([880,1430,2350],[70,90,130],[1,.6,.4],.16,.7) if i%2==0 else modal([740,1260,2080],[70,90,130],[1,.6,.4],.16,.7),i,1 if i%2==0 else .8,-.35)
save('clock',wet(ck,.35,SMALL)[:int(W*SR)],.42)
wt=bed(W)
for i in range(int(W*5)): put(wt,tick(4200 if i%2==0 else 3700,1,300),i/5,1 if i%2==0 else .72,.05)
save('watch',wet(wt,.10,SMALL)[:int(W*SR)],.34)
save('wind',lr(wind,30,40),.45)
# street: hooves, wheels, voices without words, a distant steeple
def hoof(g): t=T(.12); return (modal([520+R.normal(0,40),880,1300],[70,90,120],[1,.6,.3],.12,.5)+modal([140],[45],[1.2],.12))*g
def voices(s,seed):
    r=np.random.default_rng(seed); x=loopnoise(s,seed); y=0
    for i in range(9):
        f=r.uniform(260,900); sy=slow(s,r.uniform(3,5),seed+i*3)**3; ph=slow(s,.5,seed+90+i)>.45; e=lp(sy*ph,7); y=y+bp(x if i%2 else loopnoise(s,seed+200+i),f,f*1.35)*e
    return lp(y,1500)
st=bed(38); st+=np.stack([voices(38,300),voices(38,340)],1)*1.6; st+=lr(wind,38,60)*.16
for start,sg,sp in ((1.5,1,.40),(20,-1,.36)):
    for i in range(34):
        tt=start+i*sp+(i%2)*.10*sp; p=(i/33*2-1)*sg*.9; g=np.exp(-((i-17)/9)**2)*.5+.02; put(st,lp(hoof(1),2600),tt,g*.55,p)
    d=15; w=lp(loopnoise(d,500+int(start)),420)*(.6+.4*slow(d,9,77)); e=np.exp(-((np.arange(len(w))/SR-7)/3.4)**2); put(st,w*e,start,.5,0)
for k,t0 in enumerate((6,13.2,27)): put(st,lp(modal([523*q for q in (1,2.0,2.4,3.0,4.2)],[.9,1.2,1.7,2.2,3],[1,.6,.55,.3,.2],5),1500),t0,.06,-.5)
r=wet(st,.4,STREET)[:38*SR]; save('street',r,.6)
# night hush for the ending: soft wind, far bells
nb=lr(wind,34,70)*.5; mel=[587,523,440,349]
for j,t0 in enumerate((3,17)):
    for i,f in enumerate(mel): put(nb,modal([f*q for q in (.5,1,1.2,1.5,2,2.7)],[.6,.8,1.1,1.4,1.7,2.6],[.5,1,.35,.3,.5,.2],7),t0+i*1.9,.10,-.6+j*.9)
save('night',lp(wet(nb,.6,HALL)[:34*SR].T,3200).T,.4)
# stove: a small kitchen getting on with supper
sv=lr(lambda s,q:bp(loopnoise(s,q),1800,6500)*(.4+.6*slow(s,6,q+1)**2)*.10+lp(loopnoise(s,q+2),260)*.5,20,90)
for i in range(120): put(sv,modal([R.uniform(180,420)],[70],[1],.08),R.random()*19.5,R.uniform(.05,.25),R.uniform(-.2,.4))
for i in range(26): put(sv,bp(nz(.05),1200,7000)*np.exp(-T(.05)*90),R.random()*19.5,R.uniform(.1,.5),R.uniform(-.4,.2))
save('stove',wet(sv,.2,SMALL)[:20*SR],.3)
# doors, stairs, cloth
def knock(f=95,g=1,d=26): return modal([f,f*1.9,f*3.3,f*5.2],[d,d*1.4,d*2,d*3],[1,.6,.35,.2],.35,.35)*g
def creak(s,f0,f1,seed):
    t=T(s); f=np.linspace(f0,f1,len(t))*(1+.12*slow(s,14,seed)); ph=np.cumsum(f)/SR; pul=(np.sin(2*np.pi*ph)>.96)*1.0; y=bp(pul*R.uniform(.6,1,len(t)),500,2600); return y*np.hanning(len(t))**.6*slow(s,8,seed+1)
b=bed(2.4); put(b,modal([1900,2700,3900],[80,100,140],[1,.7,.5],.12,.8),.05,.35); put(b,knock(240,.5,60),.08,.5); put(b,creak(1.2,38,60,5),.22,1.6); put(b,bp(nz(1.3),120,700)*np.hanning(int(1.3*SR)),.3,.12); save('door-open',wet(b,.35),.5)
b=bed(1.4); put(b,creak(.5,55,40,8),0,.7); put(b,knock(88,1),.55,1); put(b,modal([1700,2500,3600],[70,100,140],[1,.7,.5],.15,.8),.6,.35); save('door-close',wet(b,.4),.6)
def step(g,f,seed): return knock(f,g,34)+bp(nz(.35),300,2200)*np.exp(-T(.35)*34)*.12*g
b=bed(8.6); 
for i in range(13): g=.12+.88*(i/12)**1.8; x=step(1,R.uniform(78,96),i); x=lp(x,500+2600*(i/12)**1.5); put(b,x,.2+i*.60+R.normal(0,.02)+(.18 if i>7 else 0),g,.55); 
for i in (4,9): put(b,creak(.35,50,70,20+i),.25+i*.62,.4*(i/9),.5)
save('stairs',wet(b,.55,HALL)[:int(8.6*SR)],.6,.4)
b=bed(3.4)
for i in range(13): put(b,lp(step(1,R.uniform(95,125),i),2400),.02+i*.21+R.normal(0,.012),.9*np.exp(-i*.14),-.2+i*.05)
save('stairs-down',wet(b,.55,HALL)[:int(3.4*SR)],.5,.5)
def cloth(s,seed): return bp(loopnoise(s,seed),700,5200)*slow(s,11,seed+1)**2*np.hanning(int(s*SR))
save('cloth',cloth(.8,120),.3); save('cloth2',cloth(1.4,130),.3)
save('hair',lp(cloth(2.6,140),2800)*np.linspace(1,.4,int(2.6*SR)),.25)
# paper
def paper(s,seed,dens=60):
    y=np.zeros(int(s*SR)); r=np.random.default_rng(seed)
    for _ in range(int(dens*s)): L=r.uniform(.002,.02); i=r.integers(0,max(1,len(y)-int(L*SR)-1)); n=int(L*SR); y[i:i+n]+=r.standard_normal(n)*np.hanning(n)*r.uniform(.2,1)**2
    return bp(y,900,8500)+cloth(s,seed+3)*.4
save('page',paper(1.0,150,40)*np.hanning(int(1.0*SR))**.5,.4); save('paper',paper(1.6,160,90),.4)
b=np.zeros(int(1.5*SR)); r=np.random.default_rng(9); t0=.05
while t0<1.35: n=int(r.uniform(.003,.010)*SR); i=int(t0*SR); b[i:i+n]+=r.standard_normal(n)*r.uniform(.4,1); t0+=r.exponential(.0075)*(1.8 if .6<t0<.75 else 1)
save('tear',wet(bp(b,1100,9500)+bp(b,300,900)*.4,.2,SMALL),.55)
b=bed(.6); put(b,modal([260,520,790],[26,34,48],[1,.5,.3],.5,.4),.02,1); put(b,bp(nz(.05),2000,8000)*np.exp(-T(.05)*120),.02,.6); save('string',wet(b,.2,SMALL),.45)
b=bed(.9); put(b,knock(110,1,30),.02); put(b,paper(.4,170,80),.02,.9); save('package',wet(b,.3,SMALL),.55)
# shears
def snip(seed,s=.42): t=T(s); r=np.random.default_rng(seed); sl=bp(r.standard_normal(len(t)),2400,9500)*np.exp(-((t-.12)/.06)**2)*(1+.6*np.sin(2*np.pi*(180+500*t)*t)); y=sl*.5; c=modal([2900,4300,6100,7900],[42,55,70,90],[1,.8,.6,.4],.24,.8); i=int(.19*SR); y[i:i+len(c)]+=c[:len(y)-i]*.9; return y+lp(sl,900)*.5
for i in (1,2,3): save(f'snip{i}',wet(snip(i*31),.25,SMALL),.5)
save('lock-fall',lp(cloth(1.1,180),1800)+0,.18)
# small things
def drop(): t=T(.5); f=700+900*np.exp(-t*30); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*24)*np.minimum(1,t/.002)
b=bed(1.6); put(b,lp(knock(140,.6,60),700),.0); put(b,drop(),.01,.25); save('tear-drop',wet(b,.5,HALL)[:int(1.6*SR)],.4)
b=bed(1.8); 
for i in range(5): put(b,modal([2093*q for q in (1,2.02,2.9,4.1)],[5,7,10,14],[1,.5,.4,.2],1.2,.2),.02+i*.10+R.normal(0,.01),.8*np.exp(-i*.5),.3)
save('shop-bell',wet(b,.3),.4)
b=bed(1.2); put(b,lp(nz(.5),600)*np.exp(-T(.5)*14)*np.minimum(1,T(.5)/.02),.1,1); put(b,bp(nz(1.1),700,2600)*np.minimum(1,T(1.1)/.15)*.12,.1,1); save('gas',b,.4,.4)
b=bed(2.2); put(b,knock(62,.7,18),.02); put(b,creak(.7,30,46,14),.06,.8); put(b,paper(1.2,190,30)*np.hanning(int(1.2*SR)),.6,.6); save('book-open',wet(b,.35),.5)
b=bed(1.4); put(b,modal([2637,5274,3951],[5,8,7],[1,.4,.5],1.3),0,.6); put(b,modal([3520,7040],[6,9],[.6,.2],1.2),.09,.5,.3); save('glint',wet(b,.5,HALL)[:int(1.4*SR)],.22,.3)
b=bed(.5); put(b,modal([2400,3900,5600],[60,80,110],[1,.8,.5],.2,.8),.01,1); put(b,modal([900],[70],[1],.2),.012,.5); save('case-open',wet(b,.2,SMALL),.45)
for i in range(3): save(f'chain{i+1}',wet(sum((np.pad(modal([R.uniform(3800,7200),R.uniform(7300,9800)],[60,80],[1,.6],.12,.5),(int(R.random()*.25*SR),int(.3*SR)))[:int(.4*SR)]*R.uniform(.3,1) for _ in range(9)),np.zeros(int(.4*SR))),.2,SMALL),.3)
print()
