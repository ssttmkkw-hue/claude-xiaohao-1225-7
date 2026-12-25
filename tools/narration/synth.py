"""Synthesise the narration locally with Kokoro-82M (Apache-2.0) and derive word timings from the model's own durations.
usage: synth.py <kokoro.onnx> <voices.bin> <cache dir> [scene ...]"""
import sys,os,json,re,hashlib,numpy as np,onnx,onnxruntime as ort,soundfile as sf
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
# The cast. One storyteller carries the book; Jim and Madame borrow other voices for their own lines only.
CAST={'narrator':(mix(af_heart=.8,af_bella=.2),1.0),'jim':(mix(am_michael=.75,am_fenrir=.25),1.0),'madame':(mix(af_kore=.45,bf_emma=.55),.93),'prayer':(mix(af_heart=.62,af_nicole=.38),.9)}
def say(ph,voice,speed):
    key=hashlib.sha1(f'{ph}|{voice}|{speed}|v3'.encode()).hexdigest()[:16]; f=f'{CACHE}/{key}.npz'
    if os.path.exists(f): z=np.load(f); return z['a'],z['d']
    ids=[VOC[c] for c in ph]; vec,sm=CAST[voice]
    a,d=S.run(['audio','/encoder/Clip_output_0'],{'tokens':np.array([[0,*ids,0]],dtype=np.int64),'style':vec[min(len(ids),509)].astype(np.float32),'speed':np.array([speed*sm],dtype=np.float32)})
    a=a.ravel();d=d.ravel(); np.savez(f,a=a,d=d); return a,d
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
                ph,own,oov=g2p(tx); assert not oov,oov; ph,own=clean(ph,own); a,d=say(ph,v,it['s'])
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
            p,o,oov=g2p(g['text']); assert not oov,(g['id'],oov); p,o=clean(p,o); b.append(len(ph)); ph+=p; own+=[(n,x) for x in o]
            if n<len(grp)-1: ph+=' '; own.append((n,-1))
        assert len(ph)<505,(it['id'],len(ph))
        a,d=say(ph,v,it['s']); a=level(a); ts=np.concatenate([[0],np.cumsum(d)])*600/SR; aa,off=trim(a,ts)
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
