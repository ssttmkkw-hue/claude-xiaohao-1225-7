"""One file that needs no server: python3 tools/build_standalone.py  ->  dist/the-gift-of-the-magi.html"""
import re,base64,os,mimetypes,json
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A=R+'/app/'; T={'.webp':'image/webp','.mp3':'audio/mpeg','.woff2':'font/woff2'}
rd=lambda p:open(A+p,encoding='utf-8').read(); b=lambda p:base64.b64encode(open(A+p,'rb').read()).decode()
css=re.sub(r'url\(\.\./(fonts/[^)]+)\)',lambda m:f"url(data:font/woff2;base64,{b(m.group(1))})",rd('engine/engine.css')); h=rd('index.html').replace('<link rel="stylesheet" href="engine/engine.css">','<style>'+css+'</style>')
files=[]
for d in('works/magi/art','works/magi/audio'):
    for r,_,f in os.walk(A+d): files+=[os.path.relpath(os.path.join(r,x),A) for x in sorted(f) if os.path.splitext(x)[1] in T]
data=''.join(f'<script type="application/octet-stream" data-path="{p}" data-type="{T[os.path.splitext(p)[1]]}">{b(p)}</script>\n' for p in files)
first=True
def js(m):
    s=rd(m.group(1)).replace('</script','<\\/script')
    if m.group(1).endswith('core.js'): s+="\n(LL=>{const m=new Map();document.querySelectorAll('script[data-path]').forEach(n=>m.set(n.dataset.path,n));LL.embedded=p=>{const n=m.get(p);return n?[n.dataset.type,n.textContent]:null}})(LL);"
    return '<script>'+s+'</script>'
h=re.sub(r'<link rel="(?:manifest|apple-touch-icon)"[^>]*>','',h)
h=re.sub(r'<script src="([^"]+)"></script>',js,h); i=h.index('<script>'); h=h[:i]+data+h[i:]
os.makedirs(R+'/dist',exist_ok=True); o=R+'/dist/the-gift-of-the-magi.html'; open(o,'w',encoding='utf-8').write(h); print(o,round(os.path.getsize(o)/1e6,1),'MB,',len(files),'files inside')
