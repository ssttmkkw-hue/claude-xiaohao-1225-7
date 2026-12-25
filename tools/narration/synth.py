"""Synthesise the narration locally with Kokoro-82M (Apache-2.0) and derive word timings from the model's own durations.
usage: synth.py <kokoro.onnx> <voices.bin> <cache dir> [scene ...]"""
import sys,os,json,re,hashlib,numpy as np,onnx,onnxruntime as ort,soundfile as sf
from scipy.signal import resample_poly
from parse import load,ROOT
from g2p import g2p,words
MODEL,VOICES,CACHE=sys.argv[1:4]; only=sys.argv[4:]
os.makedirs(CACHE,exist_ok=True); SR=24000
patched=CACHE+'/kokoro-dur.onnx'
if not os.path.exists(patched):
    m=onnx.load(MODEL); m.graph.output.append(onnx.helper.make_tensor_value_info('/encoder/Clip_output_0',onnx.TensorProto.FLOAT,None)); onnx.save(m,patched)
so=ort.SessionOptions(); so.intra_op_num_threads=2
S=ort.InferenceSession(patched,so,providers=['CPUExecutionProvider'])
import kokoro_onnx
VOC=json.load(open(os.path.join(os.path.dirname(kokoro_onnx.__file__),'config.json')))['vocab']
V=np.load(VOICES)
mix=lambda **k:sum(V[n]*w for n,w in k.items())
# The cast. One storyteller carries the book; Della, Jim and Madame have voices of their own for what they say themselves.
# A third number lifts the whole voice, pitch and resonance together: Della is the storyteller's near relation, the same two voices in other
# proportions and a touch higher: full and warm, but not the same person.
CAST={'narrator':(mix(af_heart=.8,af_bella=.2),1.0),'jim':(mix(am_michael=.75,am_fenrir=.25),1.0),'madame':(mix(af_kore=.45,bf_emma=.55),.93),'della':(mix(af_heart=.4,af_bella=.6),1.0,1.03),'prayer':(mix(af_heart=.3,af_bella=.4,af_nicole=.3),.92,1.03)}
# How a line is said where the printed punctuation is quieter than the feeling. The page always shows O. Henry's own; the words never change.
SAID={'della':[('darling,"','darling!"'),('that way.','that way!'),("let's be happy.","let's be happy!"),('to find it.','to find it!'),('dandy, Jim?','dandy--Jim?'),('Give me your watch.','Give me your watch!')],
 'jim':[('cut off your','cut off--your'),('You say your','You say--your')]}
def said(text,voice):
    t=text
    for a,b in SAID.get(voice,[]): t=t.replace(a,b)
    assert len(words(t))==len(words(text)); return t
def say(ph,voice,speed):
    vec,sm,*up=CAST[voice]; up=up[0] if up else 1
    key=hashlib.sha1(f'{ph}|{voice}|{speed}|v3{f"|{up}|{vec.sum():.4f}" if up!=1 else ""}'.encode()).hexdigest()[:16]; f=f'{CACHE}/{key}.npz'
    if os.path.exists(f): z=np.load(f); return z['a'],z['d']
    ids=[VOC[c] for c in ph]; 
    a,d=S.run(['audio','/encoder/Clip_output_0'],{'tokens':np.array([[0,*ids,0]],dtype=np.int64),'style':vec[min(len(ids),509)].astype(np.float32),'speed':np.array([speed*sm/up],dtype=np.float32)})
    a=a.ravel();d=d.ravel()
    if up!=1: a,d=resample_poly(a,100,round(100*up)).astype(np.float32),d/up
    np.savez(f,a=a,d=d); return a,d
def clean(ph,own):
    o=[(c,w) for c,w in zip(ph,own) if c in VOC]; return ''.join(c for c,_ in o),[w for _,w in o]
def level(a,target=-21.0):
    """gate-normalise each breath to a constant loudness"""
    fr=a[:len(a)//480*480].reshape(-1,480); e=(fr**2).mean(1); e=e[e>e.max()*1e-3]; return a*10**((target-10*np.log10(e.mean()+1e-9))/20)
def quiet(a,t,lo,hi):
    """quietest instant near time t, so pauses are opened in silence and never inside a word"""
    i,j=int(max(0,t-lo)*SR),int(min(len(a)/SR,t+hi)*SR); 
    if j-i<600: return t
    e=np.convolve(a[i:j]**2,np.ones(480)/480,'same'); return (i+int(np.argmin(e)))/SR
OPEN=set('AIOWYaiuæɑɔəɛɜɪʊʌᵊɚɐ'); SOFT=OPEN|set('ɹlmnŋwjT')
def unhiss(a,ph,d,v):
    """Some blends add a stray 's' of about a tenth of a second where a phrase opens on a vowel or closes on a voiced sound
    ("hair?" -> "hairs?"). Silence that and only that: hiss that touches the voice, on the pause side of it. A real s is left alone."""
    if v not in('della','madame'): return a
    n,h=240,60; m=(len(a)-n)//h; X=np.lib.stride_tricks.sliding_window_view(a,n)[::h][:m]; F=np.abs(np.fft.rfft(X*np.hanning(n)))**2; e=F.sum(1)+1e-12; r=F[:,40:].sum(1)/e; top=e.max()
    voice=(r<.25)&(e>top*.012); air=(r>=.25)&(e>top*2e-5); sound=(e>top*2e-5)&~voice; hum=(F[:,:10].sum(1)>.985*e)&voice; ts=np.concatenate([[0],np.cumsum(d)])*600/h; g=np.ones(len(a),np.float32); a=a.copy()
    say_=[i for i,c in enumerate(ph) if c.isalpha() and c not in 'ˈˌː']
    def mute(x,y,left):                      # frames x..y; a short fade on the side of the voice
        x,y=x*h+n//2,y*h+n//2; g[x:y]=0; k=min(240,y-x)
        if left: g[max(0,x-480):x]*=np.linspace(1,0,min(x,480))**.5
        else: g[y-k:y]=np.linspace(0,1,k)
    for q in range(len(say_)+1):
        p=say_[q-1] if q else None; nx=say_[q] if q<len(say_) else None
        if p is not None and nx is not None and not any(c in ',.;:!?—…' for c in ph[p+1:nx]): continue
        lo=0 if p is None else int(ts[p+1]); hi=m if nx is None else int(ts[nx+2]); 
        a0=0 if p is None else int(ts[p+2]); b0=m if nx is None else int(ts[nx+1]); mid=lo if p is None else hi if nx is None else (a0+b0)//2
        if p is not None and ph[p] in SOFT:
            w=np.nonzero(voice[lo:mid])[0]
            if len(w):
                x=lo+w[-1]+1; f=np.nonzero(air[x:min(x+24,mid)])[0]      # a short dip may lie between the voice and the hiss
                if len(f):
                    x=y=x+f[0]
                    while y<min(mid,m) and sound[y]: y+=1
                    if air[x:y].sum()>6: mute(x,y,True)
        if nx is not None and ph[nx] in OPEN:
            w=np.nonzero(voice[mid:hi])[0]
            if len(w):
                y=x=mid+w[0]
                while x>mid and sound[x-1]: x-=1
                if air[x:y].sum()<=6: x=y
                z=np.nonzero(hum[y:y+48])[0]                             # "Oh" must not begin with a hum, or it is heard as "No"
                if ph[nx]=='O' and len(z)>8 and not hum[y+z[-1]+1:y+z[-1]+9].any(): y+=z[-1]+1
                if y>x: mute(x,y,False)
    return a*g
def scene(sc):
    out=[];pos=0;items=[];its=sc['items'];k=0
    def put(x):
        nonlocal pos; out.append(x.astype(np.float32)); pos+=len(x)
    while k<len(its):
        it=its[k]
        if it['kind']=='hold':
            items.append(dict(id=it['id'],kind='hold',t0=pos/SR,t1=pos/SR+it['dur'])); put(np.zeros(int(it['dur']*SR))); k+=1; continue
        # breath group: following sentences flagged as continuing in the same single voice
        grp=[it]; k+=1
        while len(it['spans'])==1 and k<len(its) and its[k]['kind']=='sent' and not its[k]['new'] and len(its[k]['spans'])==1 and its[k]['spans'][0][0]==it['spans'][0][0] and its[k]['s']==it['s']: grp.append(its[k]); k+=1
        if len(it['spans'])>1:          # voice change inside a sentence
            rec=dict(id=it['id'],kind='sent',para=it['para'],text=it['text'],t0=pos/SR,w=[]); base=0;nw=0
            for n,(v,tx) in enumerate(it['spans']):
                ph,own,oov=g2p(said(tx,v)); assert not oov,oov; ph,own=clean(ph,own); a,d=say(ph,v,it['s']); a=unhiss(a,ph,d,v)
                a=level(a); ts=np.concatenate([[0],np.cumsum(d)])*600/SR; ws=words(tx); a=trim(a,ts)
                st=pos/SR
                for w,(x,y) in enumerate(ws):
                    q=[i for i,o in enumerate(own) if o==w and ph[i].isalnum() or (o==w and ph[i] in 'ˈˌ')]
                    if q: rec['w'].append([round(st+ts[q[0]+1]-a[1],3),round(st+ts[q[-1]+2]-a[1],3),base+x,base+y])
                put(a[0]); base+=len(tx)
                if n<len(it['spans'])-1: put(np.zeros(int(.16*SR)))
            rec['t1']=pos/SR; items.append(rec); put(np.zeros(int(it['p']*SR))); continue
        v=it['spans'][0][0]; ph='';own=[];b=[]
        for n,g in enumerate(grp):
            p,o,oov=g2p(said(g['text'],v)); assert not oov,(g['id'],oov); p,o=clean(p,o); b.append(len(ph)); ph+=p; own+=[(n,x) for x in o]
            if n<len(grp)-1: ph+=' '; own.append((n,-1))
        assert len(ph)<505,(it['id'],len(ph))
        a,d=say(ph,v,it['s']); a=level(unhiss(a,ph,d,v)); ts=np.concatenate([[0],np.cumsum(d)])*600/SR; aa,off=trim(a,ts)
        cuts=[0.0]
        for n in range(1,len(grp)): cuts.append(quiet(aa,ts[b[n]+1]-off,.28,.10))
        cuts.append(len(aa)/SR)
        for n,g in enumerate(grp):
            shift=pos/SR-cuts[n]; seg=aa[int(cuts[n]*SR):int(cuts[n+1]*SR)]
            rec=dict(id=g['id'],kind=g['kind'],para=g.get('para'),text=g['text'],t0=pos/SR,w=[])
            for w,(x,y) in enumerate(words(g['text'])):
                q=[i for i,o in enumerate(own) if o==(n,w) and (ph[i].isalnum() or ph[i] in 'ˈˌ')]
                if q: rec['w'].append([round(shift+ts[q[0]+1]-off,3),round(shift+ts[q[-1]+2]-off,3),x,y])
            put(seg); rec['t1']=rec['w'][-1][1]; items.append(rec); put(np.zeros(int(g['p']*SR)))
    return np.concatenate(out),items
def trim(a,ts):
    th=np.abs(a).max()*.012; nz=np.nonzero(np.abs(a)>th)[0]; i=max(0,nz[0]-int(.03*SR)); j=min(len(a),nz[-1]+int(.09*SR)); s=a[i:j].copy()
    n=int(.012*SR); s[:n]*=np.linspace(0,1,n); m=int(.05*SR); s[-m:]*=np.linspace(1,0,m)**2; return s,i/SR
if __name__=='__main__':
    os.makedirs(CACHE+'/wav',exist_ok=True); tot=0
    for sc in load():
        if only and sc['id'] not in only: continue
        a,it=scene(sc); a=np.clip(a,-.98,.98); sf.write(f"{CACHE}/wav/{sc['id']}.wav",a,SR); json.dump(dict(id=sc['id'],num=sc['num'],title=sc['title'],dur=len(a)/SR,items=it),open(f"{CACHE}/wav/{sc['id']}.json",'w'),indent=0)
        tot+=len(a)/SR; print(sc['id'],round(len(a)/SR,1),flush=True)
    print('total min',round(tot/60,2))
