"""Display text -> spoken text -> Kokoro phonemes, remembering which displayed word each phoneme belongs to."""
import re
from misaki import en
G=None
SPOKEN=[(r'^\$1\.87$','one dollar and eighty-seven cents'),(r'^\$30$','thirty dollars'),(r'^\$20,$','twenty dollars,'),(r'^87$','eighty-seven'),(r'^7$','seven'),
 (r'^"?Mr\.$','Mister'),(r'^Mrs\.$','Missus'),(r'^"?Mme\.$','Madame'),(r"^'em$",'em'),(r'^D\.$','D.')]
# pronunciations checked by hand (misaki US phoneme set; ˈ primary ˌ secondary stress; A=eɪ I=aɪ O=oʊ W=aʊ Y=ɔɪ)
LEX={'sofronie':'səfɹˈOni','dillingham':'dˈɪlɪŋˌhæm','della':'dˈɛlə','magi':'mˈAʤˌI','mendicancy':'mˈɛndɪkənsi','thereunto':'ðˌɛɹəntˈu',
 'meretricious':'mˌɛɹətɹˈɪʃəs','em':'əm','yer':'jəɹ','airshaft':'ˈɛɹʃˌæft','sheba':'ʃˈibə','sniffles':'snˈɪfəlz','parsimony':'pˈɑɹsəmˌOni','fob':'fˈɑb',
 'appertaining':'ˌæpəɹtˈAnɪŋ','duplication':'dˌupləkˈAʃən','laboriously':'ləbˈɔɹiəsli','singed':'sˈɪnʤd','dell':'dˈɛl','imputation':'ˌɪmpjutˈAʃən','pier':'pˈɪɹ','glass':'ɡlˈæs','coney':'kˈOni',
 'wisest':'wˈIzəst','grey':'ɡɹˈA','jewelled':'ʤˈuəld','practised':'pɹˈæktəst','worshipped':'wˈɜɹʃəpt','colour':'kˈʌləɹ','honour':'ˈɑnəɹ'}
def spoken(w,nxt,prv):
    if w=='$8': return 'eight dollar' if nxt.startswith('flat') else 'eight dollars'
    for a,b in SPOKEN:
        if re.match(a,w): return b
    return w
def words(text):
    """display tokens: split on whitespace and after em-dashes; returns list of (start,end)"""
    out=[]
    for m in re.finditer(r'\S+',text):
        a=m.start()
        for part in re.split(r'(?<=--)',m.group()):
            if part: out.append((a,a+len(part))); a+=len(part)
    return out
def g2p(text):
    global G
    if G is None: G=en.G2P(trf=False,british=False,fallback=lambda tk:('❓',0),unk='❓')
    ws=words(text); sp='';rng=[]
    for i,(a,b) in enumerate(ws):
        w=text[a:b]; nxt=text[ws[i+1][0]:ws[i+1][1]] if i+1<len(ws) else ''
        s=spoken(w,nxt,'').replace('--',' — ')
        st=len(sp); sp+=s; rng.append((st,len(sp)))
        if i+1<len(ws) and not sp.endswith(' '): sp+=' '
    _,toks=G(sp)
    ph='';own=[];pos=0;oov=[]
    for t in toks:
        k=sp.find(t.text,pos)
        if k<0: k=pos
        pos=k+len(t.text)
        w=max([i for i,(a,b) in enumerate(rng) if a<=k],default=0)
        p=t.phonemes or ''
        key=re.sub(r'[^a-z]','',t.text.lower())
        if key in LEX: p=LEX[key]
        elif '❓' in p or (not p and key): oov.append(t.text); p=''
        ph+=p; own+=[w]*len(p)
        if t.whitespace: ph+=' '; own.append(-1)
    return ph,own,oov
if __name__=='__main__':
    from parse import load
    bad=set()
    for s in load():
        for i in s['items']:
            for v,t in i.get('spans',[]):
                p,o,b=g2p(t); bad|=set(b)
                assert len(p)==len(o)
                if i['id'] in('p1s4','p3s3','p4s2','p11s5','p15s2','p24s4','p31s1','p41s3'): print(i['id'],p)
    print('OOV',bad)
