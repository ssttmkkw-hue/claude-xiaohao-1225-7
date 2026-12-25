"""Original chamber score, rendered offline from CC0 samples (VSCO 2 Community Edition).
usage: score.py <vsco dir> <out dir> [cue ...]"""
import sys,os,re,glob,numpy as np,soundfile as sf
from scipy.signal import resample_poly,fftconvolve,butter,sosfilt
V,OUT=sys.argv[1:3]; only=sys.argv[3:]; SR=44100; rng=np.random.default_rng(7)
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def midi(s):
    m=re.match(r'([A-G])([#b]?)(-?\d)$',s); return N[m[1]]+{'#':1,'b':-1,'':0}[m[2]]+12*(int(m[3])+1)
class Inst:
    def __init__(s,files,rx,octave=0,gain=1,att=.004,rel=.25,pan=0,loop=False,mapper=None):
        s.z=[];s.g=gain;s.att=att;s.rel=rel;s.pan=pan;s.loop=loop;s.cache={}
        for f in files:
            m=re.search(rx,os.path.basename(f))
            if m: s.z.append(((mapper or (lambda q:midi(q)+12*octave))(m[1]),f))
        assert s.z,rx
    def note(s,m,dur,vel):
        c=min(z for z,_ in s.z); k=min(s.z,key=lambda z:(abs(z[0]-m),rng.random()))
        if k[1] not in s.cache:
            a,sr=sf.read(k[1],dtype='float32',always_2d=True)
            if a.shape[1]==1: a=np.repeat(a,2,1)
            e=np.abs(a).max(1); th=e.max()*.02; i=max(0,int(np.argmax(e>th))-60); a=a[i:i+int(14*sr)]; s.cache[k[1]]=(a/np.abs(a).max(),sr)
        a,sr=s.cache[k[1]]; r=2**((m-k[0])/12)*sr/SR; n=int(min(len(a)/r-2,(dur+s.rel*3)*SR)); 
        x=np.arange(max(n,1))*r; i=x.astype(int); fr=(x-i)[:,None]; y=a[i]*(1-fr)+a[i+1]*fr
        if s.loop and n<(dur+s.rel)*SR:          # extend a sustained string note by overlapping its steady middle
            need=int((dur+s.rel)*SR); mid=y[int(len(y)*.3):int(len(y)*.8)]; xf=int(.35*SR); y=y[:int(len(y)*.8)]
            while len(y)<need and len(mid)>2*xf:
                w=np.linspace(0,1,xf)[:,None]; y=np.concatenate([y[:-xf],y[-xf:]*np.sqrt(1-w)+mid[:xf]*np.sqrt(w),mid[xf:]])
            y=y[:need]
        t=np.arange(len(y))/SR; env=np.minimum(1,t/s.att)*np.where(t<dur,1,np.exp(-(t-dur)/s.rel*3)); y=y*env[:,None]*vel*s.g
        p=(s.pan+1)*np.pi/4; return y*np.array([np.cos(p),np.sin(p)])*1.41
g=lambda p:sorted(glob.glob(V+'/'+p))
pianomap=lambda q:21+2*int(q)
I=dict(
 piano=Inst(g('Keys/Upright Piano/Player_dyn1_rr1_*.wav'),r'_(\d{3})\.wav',gain=.55,rel=.5,pan=-.12,mapper=pianomap),
 harp=Inst(g('Strings/Harp/*.wav'),r'_([A-G]#?\d)_',gain=.42,rel=1.4,pan=.3),
 vln=Inst(g('Strings/Violin Section/susVib/*_v1.wav'),r'_([A-G]#?\d)_',octave=1,gain=.30,att=.22,rel=.7,pan=-.35,loop=True),
 vla=Inst(g('Strings/Viola Section/susvib/*_v1_1.wav'),r'_([A-G]#?\d)_',octave=1,gain=.28,att=.25,rel=.7,pan=.1,loop=True),
 vc=Inst(g('Strings/Cello Section/susvib/*_v1_1.wav'),r'_([A-G]#?\d)_',octave=1,gain=.34,att=.2,rel=.7,pan=.35,loop=True),
 solo=Inst(g('Strings/Solo Violin/Arco Vib/*_p.wav'),r'_([A-G]#?\d)_',gain=.34,att=.12,rel=.5,pan=-.1,loop=True),
 pizz=Inst(g('Strings/Violin Section/Pizz/*_v1_*.wav'),r'_([A-G]#?\d)_',octave=1,gain=.42,rel=.4,pan=-.25),
 pizc=Inst(g('Strings/Cello Section/pizzT/*_v1_*.wav'),r'_([A-G]#?\d)_',octave=1,gain=.5,rel=.4,pan=.3),
 glock=Inst(g('Percussion/Glock/*.wav'),r'_([A-G]#?\d)\.',octave=1,gain=.16,rel=2.0,pan=.2),
 sleigh=Inst(g('Percussion/Sleighbells_Hit_*.wav'),r'_v(1)_',gain=.10,rel=.5,pan=.4,mapper=lambda q:60),
)
def hall(sec=2.1):
    n=int(sec*SR); t=np.arange(n)/SR; out=[]
    for ch in range(2):
        x=rng.standard_normal(n); lo=sosfilt(butter(2,1800,output='sos',fs=SR),x); y=(x*.25*np.exp(-t*7)+lo*np.exp(-t*3.1)); y=sosfilt(butter(2,160,'high',output='sos',fs=SR),y); y=np.concatenate([np.zeros(int(.022*SR)),y]); out.append(y/np.sqrt((y**2).sum()))
    return out
IR=hall()
def render(name,ev,length,wet=.30,fade=(0,.0),gain=1.0,peak=None):
    if only and name not in only: return
    n=int((length+3)*SR); mix=np.zeros((n,2),dtype=np.float32)
    for ins,t,d,m,v in ev:
        t=max(0,t+rng.normal(0,.007)); v=v*(1+rng.normal(0,.05)); y=I[ins].note(m if not isinstance(m,str) else midi(m),d,v); i=int(t*SR); y=y[:max(0,n-i)]; mix[i:i+len(y)]+=y
    w=np.stack([fftconvolve(mix[:,c],IR[c])[:n] for c in (0,1)],1); y=mix*(1-wet*.4)+w*wet*1.7
    f=int(1.6*SR); e=int(length*SR); y=y[:e+f]; y[-f:]*=np.linspace(1,0,f)[:,None]**1.5
    # level every cue to the same quiet programme loudness, then apply its own gain
    b=y[:len(y)//4410*4410].reshape(-1,4410,2); r=(b**2).mean((1,2)); r=r[r>r.max()*.01].mean(); y=y*(10**(-25/20)/np.sqrt(r))*gain
    pk=np.abs(y).max(); 
    if pk>.7: y*=.7/pk
    sf.write(f'{OUT}/{name}.wav',y,SR); print(name,round(len(y)/SR,1),'peak',round(float(np.abs(y).max()),2),flush=True)
def mel(ins,t0,beat,notes,vel=.7,tr=0,leg=1.0):
    ev=[];t=0
    for p,d in notes:
        if p: ev.append((ins,t0+t*beat,d*beat*leg,midi(p)+tr,vel))
        t+=d
    return ev
def chord(ins,t,d,ps,vel=.5,roll=0): return [(ins,t+i*roll,d-i*roll,midi(p),vel) for i,p in enumerate(ps)]
# ── motifs ───────────────────────────────────────────────────────────────────────────────────────────
HOME=[('A4',2),('C5',1),('Bb4',1),('A4',1),('G4',1),('A4',2),('F4',1),('G4',3),('A4',2),('C5',1),('D5',1),('C5',1),('Bb4',1),('A4',1.5),('G4',.5),('E4',1),('F4',3)]
HOMEB=[('C5',2),('D5',1),('Bb4',2),('G4',1),('Bb4',2),('C5',1),('A4',3),('D5',2),('C5',1),('Bb4',1),('A4',1),('G4',1),('A4',1.5),('G4',.5),('E4',1),('F4',3)]
HCH=[('F2',['C4','F4']),('G2',['Bb3','D4']),('D2',['A3','F4']),('C2',['Bb3','E4']),('F2',['C4','F4']),('Bb1',['D4','F4']),('C2',['Bb3','E4']),('F2',['A3','C4'])]
HCHB=[('F2',['A3','C4']),('G2',['Bb3','D4']),('C2',['Bb3','E4']),('F2',['A3','C4']),('Bb1',['Bb3','F4']),('G2',['Bb3','D4']),('C2',['Bb3','E4']),('F1',['A3','C4'])]
HAIR=[('D5',1.5),('C5',.5),('A4',2),('Bb4',1.5),('A4',.5),('F4',2),('G4',1.5),('A4',.5),('Bb4',1),('G4',1),('A4',4)]
KV1=[('A4',2),('G4',1),('F4',2),('D4',1),('E4',1),('F4',1),('E4',1),('D4',3)]
KV2=[('F4',2),('F4',1),('G4',2),('G4',1),('A4',2),('A4',1),('C5',1),('Bb4',1),('A4',1),('G4',1),('A4',1),('G4',1),('F4',2),('E4',1),('D4',6)]
KO=[('E4',3),('G4',3)]
KC=[('F4',2),('F4',1),('F4',2),('C4',1),('F4',2),('D4',1),('F4',3)]
KC2=[('F4',2),('F4',1),('G4',2),('A4',1),('Bb4',2),('A4',1),('G4',2),('A4',1)]
def waltz(t0,b,ch,ins='piano',v=.34):
    ev=[]
    for i,(ba,up) in enumerate(ch):
        t=t0+i*3*b; ev.append((ins,t,b*2.8,midi(ba),v*1.05))
        for k in (1,2): ev+=[(ins,t+k*b,b*.95,midi(p),v*.62) for p in up]
    return ev
def arps(t0,b,seq,v=.42,ins='harp',step=.5):
    ev=[];t=t0
    for notes,beats in seq:
        n=int(beats/step)
        for i in range(n): ev.append((ins,t+i*step*b,b*2.2,midi(notes[i%len(notes)]),v*(1 if i%4==0 else .72)))
        t+=beats*b
    return ev
def ticks(t0,n,dt,v=.3):
    return [('harp',t0+i*dt,.2,midi('C5' if i%2==0 else 'G4'),v*(1 if i%2==0 else .75)) for i in range(n)]
def cues():
    b=.62  # opening — home theme, first strain, solo piano with a breath of strings
    render('opening',mel('piano',1.2,b,HOME,.62)+waltz(1.2,b,HCH,v=.30)+chord('vla',1.2+12*b,12*b,['C4','F4'],.35)+chord('vln',1.2+18*b,6*b,['A5'],.22),1.2+24*b+2)
    b=.60  # flat — whole home theme, lighter, with pizzicato wit in the bass
    ev=mel('piano',0,b,HOME+HOMEB,.5)+waltz(0,b,HCH+HCHB,v=.27)
    for i,(ba,_) in enumerate(HCH+HCHB): ev.append(('pizc',i*3*b,b,midi(ba)+12,.30))
    ev+=mel('pizz',24*b,b,[(None,0)]+HOMEB,.22,tr=12); render('home',ev,48*b+1.5)
    # her jim — three bell-like chords
    render('herjim',chord('harp',.2,3,['F3','C4','A4','C5'],.5,.09)+chord('harp',3.4,3,['D3','A3','F4','C5'],.45,.09)+chord('harp',6.6,4,['Bb2','F3','D4','A4','C5'],.42,.1)+mel('glock',.6,1.0,[('A5',2.8),('C6',.9),('A5',2.4),('F5',4)],.35)+chord('vla',3.4,7,['A3','D4'],.22),12)
    # glass — suspended strings, then a harp waterfall when the hair comes down (at 11.0 s)
    casc=['A6','G6','F6','D6','C6','A5','G5','F5','D5','C5','A4','G4','F4','D4','C4','A3','G3','F3','D3']
    render('glass',chord('vln',0,9.5,['D5','A5'],.30)+chord('vla',.5,9.5,['F4'],.26)+chord('vc',2,8,['D3'],.24)+chord('vln',5,6,['E5'],.2)+[('harp',11+i*.105,3,midi(p),.5-.008*i) for i,p in enumerate(casc)]+chord('vc',12.6,5,['D2','A2'],.34)+chord('vla',12.8,5,['F3','A3'],.26)+mel('solo',13.0,.8,[('D5',1.5),('C5',.5),('A4',3)],.42),18)
    # possessions — the watch ostinato; hair answers; mock-regal pizzicato for the visiting royalty
    b=.5; ev=ticks(0,120,.25,.26)[:96]+mel('glock',1,b,[('F5',2),('C6',2),('A5',1),('G5',1),('F5',2),('D5',2),('A5',2),('G5',4)],.4)
    ev+=[('pizc',i*2*b,b,midi(p),.34) for i,p in enumerate(['F2','F2','C2','C2','D2','D2','C2','C2','Bb1','Bb1','C2','C2'])]
    ev+=mel('solo',12.6,.62,HAIR[:6],.42)+arps(12.6,.62,[(['D3','A3','D4','F4'],4),(['Bb2','F3','Bb3','D4'],4)],.36)
    royal=[('D5',1),('C#5',.5),('D5',.5),('E5',.5),('F5',.5),('E5',1),('D5',1),('Bb4',.5),('A4',.5),('G4',.5),('A4',.5),('Bb4',1),('A4',2)]
    ev+=mel('pizz',18.2,b,royal,.5)+mel('pizc',18.2,b,[('D3',1),('A2',1)]*4+[('G2',1),('D3',1),('A2',2)],.42)+mel('pizz',24.0,b,royal,.5,tr=0)+mel('glock',24.0,b,royal,.22,tr=12)+mel('pizc',24.0,b,[('D3',1),('A2',1)]*4+[('G2',1),('A2',1),('D2',2)],.44)
    render('possessions',ev,31)
    # cascade — the hair motif, whole
    b=.78; A=[(['D3','A3','D4','F4','A4','F4','D4','A3'],4),(['Bb2','F3','Bb3','D4','F4','D4','Bb3','F3'],4),(['G2','D3','G3','Bb3','D4','Bb3','G3','D3'],4),(['A2','E3','A3','D4','E4','C#4','A3','E3'],4)]
    render('cascade',mel('solo',.4,b,HAIR,.52)+arps(.4,b,A,.4)+chord('vla',.4,4*b,['F3'],.2)+chord('vla',.4+4*b,4*b,['D3'],.2)+chord('vc',.4+8*b,8*b,['G2'],.2),.4+16*b+.6)
    # street — a carol overheard: "We Three Kings" (J. H. Hopkins Jr., 1857, public domain)
    b=.44; q=3*b; ev=[]
    st=6*q; ev+=mel('glock',st,b,KV1+KV1,.42,tr=12)+[('sleigh',i*q,.3,60,.5 if i%2==0 else .28) for i in range(0,42)]
    bass=['D3','D3','A2','D3']*2; ev+=[('pizc',st+i*q,b,midi(p),.42) for i,p in enumerate(bass)]+[('pizz',st+i*q+k*b,b,midi(p),.2) for i in range(8) for k in(1,2) for p in(['F4','A4'] if i%4!=2 else ['E4','A4'])]
    t2=st+8*q; ev+=mel('vln',t2,b,KV2,.46,tr=12)+mel('vla',t2,b,KV2,.3)
    ev+=[('pizc',t2+i*q,b,midi(p),.44) for i,p in enumerate(['F2','C3','F2','Bb2','A2','A2','D3','D3'])]
    t3=t2+8*q; ev+=mel('vln',t3,b,KO,.4,tr=12)+chord('vc',t3,6*b,['C3'],.35)
    t4=t3+2*q; ev+=mel('vln',t4,b,KC+KC,.44,tr=12)+mel('glock',t4,b,KC+KC,.3,tr=12)+chord('vla',t4,12*b,['A4'],.25)+[('pizc',t4+i*q,b,midi(p),.44) for i,p in enumerate(['F2','F2','Bb2','F2','F2','F2','Bb2','F2'])]+chord('vc',t4,24*b,['F3'],.25)
    render('street',ev,t4+8*q+1.5)
    # shears — a drone; the hair motif begins and does not finish
    render('shears',chord('vc',0,11,['D2','A2'],.4)+mel('solo',1.4,.95,[('D5',1.5),('C5',.5),('A4',2),('Bb4',1.6)],.40),12.5,wet=.42)
    # wings — a rose-coloured waltz that keeps changing its mind
    b=.30; T=[('C5',1),('F5',1),('A5',1),('G5',2),('E5',1),('F5',1),('D5',1),('Bb4',1),('C5',3),('C5',1),('E5',1),('G5',1),('Bb5',2),('A5',1),('G5',1),('F5',1),('E5',1),('F5',3)]
    ch=[('F2',['A3','C4']),('C3',['Bb3','E4']),('Bb2',['Bb3','D4']),('F2',['A3','C4']),('C3',['Bb3','E4']),('G2',['Bb3','D4']),('C3',['Bb3','E4']),('F2',['A3','C4'])]
    ev=mel('pizz',.1,b,T,.6)+mel('glock',.1,b,T,.22)+[e for i,(ba,up) in enumerate(ch) for e in [('pizc',.1+i*3*b,b,midi(ba),.5)]+[('pizz',.1+i*3*b+k*b,b,midi(p),.26) for k in(1,2) for p in up]]
    ev+=[('harp',.1+24*b+i*.05,2,midi(p),.4) for i,p in enumerate(['F4','G4','A4','C5','D5','F5','G5','A5','C6'])]; render('wings',ev,24*b+2.2)
    # chain — home theme and watch ostinato discover that they fit together
    b=.72; ev=mel('harp',1,b,HOME+HOMEB,.56)+mel('glock',1,b,HOME,.24,tr=12)+chord('vla',1,24*b,['C4'],.2)+[('vc',1+i*3*b,3*b,midi(ba)+12,.26) for i,(ba,_) in enumerate(HCH+HCHB)]+mel('solo',1+24*b,b,HOMEB,.34)+ticks(1,int(48*b/.36),.36,.11)
    render('chain',ev,1+48*b+1.5)
    # prayer — one held chord
    render('prayer',chord('vln',0,7,['C5','F5'],.26)+chord('vla',.4,7,['A3','C4'],.26)+chord('vc',.8,7,['F2'],.26),8.5,wet=.45)
    # numbered — strings say what she cannot
    b=.80; render('numbered',mel('vln',.2,b,HOME[:10],.42)+mel('vla',.2,b,[('C4',3),('D4',3),('F4',3),('E4',3),('F4',3)],.32)+mel('vc',.2,b,[('F2',3),('G2',3),('D3',3),('C3',3),('F2',3)],.36),.2+13*b)
    # ten seconds — the narrator looks tactfully at the coffee-pot
    b=.42; P=[('F4',1),('A4',1),('C5',.5),('C5',.5),('B4',1),('D5',1),('C5',2),(None,1),('G4',1),('Bb4',1),('D5',.5),('D5',.5),('C#5',1),('E5',1),('F5',1.5),(None,1.5)]
    render('tenseconds',mel('pizz',.3,b,P,.62)+mel('pizc',.3,b,[('F2',1),('C3',1)]*4+[('C3',1),('G2',1)]*3+[('F2',1)],.5),10)
    # combs — the hair motif with nothing to hold it
    b=.86; render('combs',mel('harp',.4,b,HAIR,.5)+mel('glock',.4,b,HAIR,.2,tr=12)+chord('vln',.4,8*b,['A5'],.16)+chord('vla',.4+8*b,8*b,['D4'],.2),.4+16*b+1,wet=.42)
    # homecoming — after the watch is sold, the piano remembers the first page
    b=.74; ev=mel('piano',.3,b,HOME,.56)+waltz(.3,b,HCH,v=.28)+chord('vla',.3+12*b,12*b,['C4'],.24)+chord('vln',.3+12*b,12*b,['A4'],.2); render('homecoming',ev,.3+24*b+1.5)
    # magi — the carol, then the carol's refrain over the home theme, and home
    b=.66; q=3*b; ev=[]; t=.5
    ev+=mel('vla',t,b,KV1+KV1,.42)+mel('vc',t,b,[('D3',6),('A2',3),('D3',3)]*2,.36)+chord('vln',t+12*b,12*b,['A5'],.18); t+=24*b
    ev+=mel('vln',t,b,KV2,.46)+mel('vla',t,b,[('C4',6),('F4',3),('F4',3),('E4',6),('D4',6)],.32)+mel('vc',t,b,[('F2',6),('F3',3),('Bb2',3),('C3',3),('A2',3),('D3',6)],.38)+arps(t,b,[(['F3','A3','C4'],6),(['F3','C4','F4'],3),(['Bb2','F3','D4'],3),(['C3','G3','E4'],3),(['A2','E3','C#4'],3),(['D3','A3','F4'],6)],.3,step=1); t+=24*b
    ev+=mel('vln',t,b,KO,.44)+chord('vc',t,6*b,['C3'],.36)+chord('vla',t,6*b,['Bb3','E4'],.3); t+=6*b
    HR=HOME
    ev+=mel('piano',t,b,HR,.6)+mel('vla',t,b,KC+KC2,.34)+waltz(t,b,HCH,v=.26)+[('vc',t+i*3*b,3*b,midi(ba)+12,.34) for i,(ba,_) in enumerate(HCH)]+mel('glock',t,b,KC,.2,tr=12); t+=24*b
    ev+=mel('piano',t,b*1.08,HOMEB,.56)+waltz(t,b*1.08,HCHB,v=.24)+mel('vln',t,b*1.08,HOMEB,.34,tr=12)+[('vc',t+i*3*b*1.08,3*b,midi(ba)+12,.32) for i,(ba,_) in enumerate(HCHB)]; t+=24*b*1.08
    ev+=chord('harp',t,6,['F2','C3','F3','A3','C4','F4','A4','C5','F5'],.46,.13)+chord('vln',t,5,['A4','C5'],.26)+chord('vc',t,5,['F2','C3'],.28)+mel('glock',t+1.6,.8,[('C6',1),('A5',1),('F5',3)],.24)
    render('magi',ev,t+7)
if __name__=='__main__': os.makedirs(OUT,exist_ok=True); cues()
