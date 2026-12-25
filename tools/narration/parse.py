"""Parse script.txt -> scenes/paragraphs/sentences, and prove the words equal the 1906 text."""
import re,os,sys
R=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(R))
def directions(line):
    d={}
    for blk in re.findall(r'\{([^}]*)\}',line):
        for tok in blk.split():
            if tok=='|': d['new']=True
            else:
                k,v=tok.split('='); d[k]=float(v)
    return d, re.sub(r'\s*\{[^}]*\}\s*',' ',line).strip()
def spans(txt):
    out=[];voice='narrator'
    for tok in re.split(r'(<[a-z]*>|</>)',txt):
        if tok=='</>': voice='narrator'
        elif re.fullmatch(r'<[a-z]+>',tok): voice=tok[1:-1]
        elif tok.strip(): out.append((voice,tok))
    return out
def load():
    scenes=[];pn=0;para=None
    for raw in open(os.path.join(R,'script.txt')):
        l=raw.rstrip('\n')
        if l.startswith('#'): continue
        if l.startswith('=='):
            i,n,t=[x.strip() for x in l[2:].split('|')]; scenes.append(dict(id=i,num=n,title=t,items=[])); para=None; continue
        if not l.strip(): para=None; continue
        m=re.match(r'\[hold (\w+) ([\d.]+)\]',l)
        if m: scenes[-1]['items'].append(dict(kind='hold',id=m[1],dur=float(m[2]))); continue
        m=re.match(r'\[say (.*)\]$',l)
        if m:
            parts=re.findall(r'([^{]+)\{([^}]*)\}',m[1])
            for k,(t,dd) in enumerate(parts):
                scenes[-1]['items'].append(dict(kind='say',id=f'say{k+1}',spans=[('narrator',t.strip())],text=t.strip(),new=True,s=.84,p=float(dd.split('=')[1])))
            continue
        if para is None: pn+=1; para=[f'p{pn}',0]
        d,t=directions(l); para[1]+=1
        sp=spans(t); plain=''.join(x for _,x in sp)
        scenes[-1]['items'].append(dict(kind='sent',id=f'{para[0]}s{para[1]}',para=para[0],spans=sp,text=plain,new=d.get('new',False),s=d.get('s',.92),p=d.get('p',.4)))
    return scenes
def check():
    norm=lambda s:re.sub(r'\s+',' ',s).strip()
    src=norm(open(os.path.join(ROOT,'source/the-four-million-1906.txt')).read())
    mine=norm(' '.join(i['text'] for s in load() for i in s['items'] if i['kind']=='sent'))
    if src!=mine:
        import difflib
        a,b=src.split(' '),mine.split(' ')
        for op in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
            if op[0]!='equal': print(op[0],a[max(0,op[1]-3):op[2]+2],'=>',b[max(0,op[3]-3):op[4]+2])
        return False
    # paragraphs too
    sp=[norm(p) for p in re.split(r'\n\s*\n',open(os.path.join(ROOT,'source/the-four-million-1906.txt')).read()) if p.strip()]
    mp={}
    for s in load():
        for i in s['items']:
            if i['kind']=='sent': mp.setdefault(i['para'],[]).append(i['text'])
    print('words',len(src.split(' ')),'paragraphs source/script',len(sp),len(mp))
    for a,b in zip(sp,mp.values()):
        if a!=norm(' '.join(b)): print('PARA DIFF',a[:80],'||',b[0][:60]); break
    return True
if __name__=='__main__': print('IDENTICAL TO SOURCE' if check() else 'MISMATCH')
