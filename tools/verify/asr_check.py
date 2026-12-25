"""Independent check of the narration: a local speech recogniser (Parakeet TDT, offline) listens to every sentence,
and we compare (1) the words it heard with the text, (2) the word onsets it heard with the timings the app uses."""
import sys,json,glob,re,difflib,numpy as np,soundfile as sf,sherpa_onnx
D,W=sys.argv[1:3]; only=sys.argv[3:]
r=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+'/encoder.int8.onnx',decoder=D+'/decoder.int8.onnx',joiner=D+'/joiner.int8.onnx',tokens=D+'/tokens.txt',num_threads=4,model_type='nemo_transducer')
NUM={'$1.87':'one dollar and eighty seven cents','$8':'eight dollar','$30':'thirty dollars','$20':'twenty dollars','87':'eighty seven','7':'seven','mr':'mister','mrs':'missus','mme':'madame','gray':'grey','color':'colour','honor':'honour','jeweled':'jewelled','practiced':'practised','worshiped':'worshipped','10':'ten','em':'them','yer':'your','okay':'ok'}
def norm(s):
    s=s.lower().replace('--',' ').replace('’',"'").replace('-',' '); out=[]
    for w in s.split():
        w=w.strip('.,;:!?"\'“”'); w=NUM.get(w,w); out+=re.sub(r"[^a-z' ]",'',w).replace("'",'').split()
    return out
tot=err=0; off=[]; rep=[]
for f in sorted(glob.glob(W+'/*.json')):
    m=json.load(open(f)); 
    if only and m['id'] not in only: continue
    a,sr=sf.read(f[:-4]+'wav',dtype='float32')
    for it in m['items']:
        if it['kind']=='hold': continue
        i=max(0,it['t0']-.05); x=a[int(i*sr):int((it['t1']+.25)*sr)]
        st=r.create_stream(); st.accept_waveform(sr,x); r.decode_stream(st); res=st.result
        A,B=norm(it['text']),norm(res.text); sm=difflib.SequenceMatcher(None,A,B,autojunk=False)
        bad=[(' '.join(A[o[1]:o[2]]),' '.join(B[o[3]:o[4]])) for o in sm.get_opcodes() if o[0]!='equal']
        tot+=len(A); e=sum(max(o[2]-o[1],o[4]-o[3]) for o in sm.get_opcodes() if o[0]!='equal'); err+=e
        # onsets: recogniser tokens that begin a word
        hw=[];
        for t,ts in zip(res.tokens,res.timestamps):
            if t.startswith((' ','▁')): hw.append([t.strip(' ▁'),ts+i])
            elif hw: hw[-1][0]+=t
        mine=[(re.sub(r'[^a-z]','',it['text'][w[2]:w[3]].lower()),w[0]) for w in it['w']]; th=[(re.sub(r'[^a-z]','',w.lower()),t) for w,t in hw]
        s2=difflib.SequenceMatcher(None,[w for w,_ in mine],[w for w,_ in th],autojunk=False)
        for b in s2.get_matching_blocks():
            for k in range(b.size): off.append(th[b.b+k][1]-mine[b.a+k][1])
        if bad: rep.append((m['id'],it['id'],bad))
for x in rep: print(*x)
o=np.array(off); print(f'words {tot} differing {err} ({100*err/max(1,tot):.2f}%)  onsets compared {len(o)}  median offset {np.median(o)*1000:.0f} ms  |dev from median| p50 {np.percentile(abs(o-np.median(o)),50)*1000:.0f} p95 {np.percentile(abs(o-np.median(o)),95)*1000:.0f} max {abs(o-np.median(o)).max()*1000:.0f} ms')
