#!/usr/bin/env python3
"""intake.py — takes delivered pictures into the app. Needs only: pip install pillow numpy
  python3 tools/art/intake.py            check and install everything in art-requests/incoming
  python3 tools/art/intake.py --check    check only, change nothing
  python3 tools/art/intake.py --crop     centre-crop pictures whose proportions are off (e.g. 3:2 instead of 16:9)
  python3 tools/art/intake.py --list     what is still missing
Optional companion: <name>.depth.png (grey, white = near) gives the picture parallax; without it the picture only drifts."""
import sys,os,json,glob
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); H=ROOT+'/tools/art/'; IN=ROOT+'/art-requests/incoming/'; ART=ROOT+'/app/works/magi/art/'; MAPS=ROOT+'/app/works/magi/data/maps.js'
SHOTS={s['name']:s for s in json.load(open(ROOT+'/art-requests/shots.json',encoding='utf-8'))['shots']}
SWAY={k:v['sway'] for k,v in json.load(open(H+'approved.json')).items() if 'sway' in v}
check,crop='--check' in sys.argv,'--crop' in sys.argv
if '--list' in sys.argv:
    for n,s in sorted(SHOTS.items(),key=lambda x:({'redo':0,'new':1,'better':2}.get(x[1]['status'],3),x[0])):
        if s['status'] in('redo','new','better'): print(s['status'].ljust(6),n.ljust(16),'in app' if os.path.exists(ART+n+'.webp') else 'MISSING')
    sys.exit()
state=json.load(open(H+'finished.json')); bad=0; got=0
def find(n):
    f=[p for p in glob.glob(IN+n+'.*') if p.lower().endswith(('.png','.webp','.jpg','.jpeg')) and '.depth.' not in p]; return f
for p in sorted(glob.glob(IN+'*')):
    b=os.path.basename(p); n=b.split('.')[0]
    if n not in SHOTS: print('FAIL',b,'— no such name in shots.json'); bad+=1
for n,s in SHOTS.items():
    f=find(n)
    if not f: continue
    if len(f)>1: print('FAIL',n,'— more than one file'); bad+=1; continue
    im=Image.open(f[0]); im.load(); W,HH=s['size']; r=W/HH; q=im.width/im.height; why=[]
    if abs(q/r-1)>.02:
        if crop and not s.get('over'):
            if q>r: w=round(im.height*r); im=im.crop(((im.width-w)//2,0,(im.width-w)//2+w,im.height))
            else: h=round(im.width/r); im=im.crop((0,(im.height-h)//2,im.width,(im.height-h)//2+h))
        else: why.append(f'proportions {im.width}x{im.height}, wanted {W}:{HH}'+(' (an expression must keep the whole canvas; do not crop it)' if s.get('over') else ' (or use --crop)'))
    if im.width<W*.7: why.append(f'too small: {im.width} px wide, wanted {W} (at least {round(W*.7)})')
    if s.get('alpha') and (im.mode!='RGBA' or im.getextrema()[3][0]>8): why.append('needs a transparent background')
    if s.get('over') and not why:   # outside the face an expression must be the same painting as its base canvas
        bf=find(s['over']); base=np.asarray(Image.open(bf[0] if len(bf)==1 else ART+s['over']+'.webp').convert('L').resize((480,270)).filter(ImageFilter.GaussianBlur(2))).astype(float); v=np.asarray(im.convert('L').resize((480,270)).filter(ImageFilter.GaussianBlur(2))).astype(float)
        m=np.ones((270,480),bool); a,b,c,d=s['rect']; m[int(b*270):int((b+d)*270)+1,int(a*480):int((a+c)*480)+1]=False; e=np.abs(base-v)[m].mean()
        if e>7: why.append(f'does not line up with {s["over"]} (difference {e:.1f}, allowed 7)')
    if why: print('FAIL',n,'—','; '.join(why)); bad+=1; continue
    got+=1; print('ok  ',n,f'{im.width}x{im.height}')
    if check: continue
    if s.get('over'):
        im=im.convert('RGB'); a,b,c,d=s['rect']; q=(round(a*im.width),round(b*im.height),round((a+c)*im.width),round((b+d)*im.height)); x=im.crop(q); x.resize((760,round(760*x.height/x.width)),Image.LANCZOS).save(ART+n+'.webp',quality=88,method=5)
        state['rects'][n]=[q[0]/im.width,q[1]/im.height,(q[2]-q[0])/im.width,(q[3]-q[1])/im.height]; continue
    big=im.convert('RGBA' if s.get('alpha') else 'RGB'); big=big.resize((W,HH),Image.LANCZOS) if big.width!=W else big; big.save(ART+n+'.webp',quality=86,method=5)
    for k,v in SHOTS.items():   # expressions painted on the old face must not be laid over a new one
        if v.get('over')==n and not find(k) and os.path.exists(ART+k+'.webp'): os.remove(ART+k+'.webp'); state['rects'].pop(k,None); print('     ',k,'removed: it was painted on the old',n)
    if s.get('alpha') or n=='leather': continue
    os.makedirs(ART+'thumb',exist_ok=True); big.resize((480,round(480*big.height/big.width)),Image.LANCZOS).save(ART+'thumb/'+n+'.webp',quality=78)
    mw,mh=512,round(512*big.height/big.width); dp=IN+n+'.depth.png'; d=Image.open(dp).convert('L').resize((mw,mh),Image.BICUBIC) if os.path.exists(dp) else Image.new('L',(mw,mh),128)
    a=np.asarray(big.resize((mw,mh))).astype(float)/255; g=np.clip((a@[.3,.59,.11]-.42)*2.6,0,1)*np.clip((a[...,0]-a[...,2]-.10)*4,0,1); g=Image.fromarray((g*255).astype('u1')).filter(ImageFilter.GaussianBlur(5)); w=Image.new('L',(mw,mh),0)
    for b in SWAY.get(n,[]):
        t=Image.new('L',(mw,mh),0); ImageDraw.Draw(t).rectangle((b[0]*mw,b[1]*mh,b[2]*mw,b[3]*mh),fill=int(255*b[4])); w=Image.fromarray(np.maximum(np.asarray(w),np.asarray(t.filter(ImageFilter.GaussianBlur(9)))))
    Image.merge('RGB',(d,w,g)).save(ART+n+'.map.webp',quality=90,method=5); state['maps'][n]=1
if not check and got:
    json.dump(state,open(H+'finished.json','w')); open(MAPS,'w').write('/* written by tools/art: which pictures have a depth/sway/light map, and where the expression patches sit */\nObject.assign(LL.works.magi,'+json.dumps({'have':{f[:-5]:1 for f in sorted(os.listdir(ART)) if f.endswith('.webp') and not f.endswith('.map.webp')},'maps':{k:1 for k in sorted(state['maps'])},'rects':{k:[round(x,5) for x in v] for k,v in sorted(state['rects'].items())}},separators=(',',':'))+');\n')
print(got,'accepted,',bad,'refused'); sys.exit(1 if bad else 0)
