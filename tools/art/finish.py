"""Finishing room: approved canvases -> the pictures the app shows.
usage: finish.py <paintings dir> <models dir> <app art dir> <maps.js> [names…]
For each entry of approved.json: trims the canvas edge, enlarges (Real-ESRGAN general x4v3 blended with Lanczos so the brushwork survives),
writes <name>.webp, <name>.map.webp (R depth · G sway · B lamplight), patches (small expression pictures laid over a base canvas), thumbs, and maps.js."""
import sys,os,json,numpy as np,torch,onnxruntime as ort
from PIL import Image,ImageDraw,ImageFilter
P,M,OUT,MAPS=sys.argv[1:5]; only=set(sys.argv[5:]); HERE=os.path.dirname(os.path.abspath(__file__)); A=json.load(open(HERE+'/approved.json')); os.makedirs(OUT+'/thumb',exist_ok=True)
class Net(torch.nn.Module):
    def __init__(s):
        super().__init__(); C=torch.nn.Conv2d; b=[C(3,64,3,1,1),torch.nn.PReLU(64)]
        for _ in range(32): b+=[C(64,64,3,1,1),torch.nn.PReLU(64)]
        b+=[C(64,48,3,1,1)]; s.body=torch.nn.ModuleList(b)
    def forward(s,x):
        o=x
        for l in s.body:o=l(o)
        return torch.nn.functional.pixel_shuffle(o,4)+torch.nn.functional.interpolate(x,scale_factor=4,mode='nearest')
net=Net(); net.load_state_dict(torch.load(M+'/esr.pth',weights_only=True,map_location='cpu')['params']); net.eval(); dep=ort.InferenceSession(M+'/depth.onnx')
def enlarge(im,w,k=.55):
    h=round(im.height*w/im.width); L=im.resize((w,h),Image.LANCZOS)
    if w<=im.width*1.05: return L
    a=torch.tensor(np.asarray(im)).permute(2,0,1)[None].float()/255; out=torch.zeros(1,3,im.height*4,im.width*4); T=384
    with torch.inference_mode():
        for y in range(0,im.height,T):
            for x in range(0,im.width,T):
                y0,x0=max(0,y-12),max(0,x-12); y1,x1=min(im.height,y+T+12),min(im.width,x+T+12); r=net(a[:,:,y0:y1,x0:x1]); ye,xe=min(im.height,y+T),min(im.width,x+T)
                out[:,:,y*4:ye*4,x*4:xe*4]=r[:,:,(y-y0)*4:(ye-y0)*4,(x-x0)*4:(xe-x0)*4]
    e=Image.fromarray((out[0].permute(1,2,0).clamp(0,1).numpy()*255).astype('u1')).resize((w,h),Image.LANCZOS); return Image.blend(L,e,k)
def depth(im):
    x=np.asarray(im.resize((518,518),Image.BICUBIC)).astype('f4')/255; x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4'); d=dep.run(None,{'l_x_':x})[0][0]; lo,hi=np.percentile(d,[1,99]); return ((d-lo)/(hi-lo+1e-6)).clip(0,1)
def smudge(im,boxes):
    """scumble over imitation lettering: the painter cannot spell"""
    for b in boxes:
        W,H=im.size; q=[int(b[0]*W),int(b[1]*H),int(b[2]*W),int(b[3]*H)]; c=im.crop(q); s=c.filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(b[4] if len(b)>4 else 6)); n=np.asarray(c).astype(float)-np.asarray(c.filter(ImageFilter.GaussianBlur(1.2))).astype(float); s=Image.fromarray((np.asarray(s)+n*.4).clip(0,255).astype('u1'))
        m=Image.new('L',c.size,0); ImageDraw.Draw(m).rectangle((5,5,c.width-6,c.height-6),fill=255); im.paste(s,q[:2],m.filter(ImageFilter.GaussianBlur(4)))
    return im
def extend(im,l,r):
    """carry the plain painted wall further left/right so a portrait can stand to one side of the page"""
    def side(a,w):   # a: strip next to the edge, edge at its left
        H,n=a.shape[:2]; low=np.asarray(Image.fromarray(a.clip(0,255).astype('u1')).filter(ImageFilter.GaussianBlur(18))).astype(float); hi=a-low; idx=np.arange(w); fold=lambda o:np.where((idx+o)%(2*n-2)<n,(idx+o)%(2*n-2),2*n-2-(idx+o)%(2*n-2)); u=(idx/(n-1))%1; k=np.sin(np.pi*u)[None,:,None]**2
        hi=k*np.roll(hi,round(H*.31),0)[:,fold(0)]+(1-k)*np.where(idx[None,:,None]<n/2,hi[:,fold(0)],np.roll(hi[::-1],round(H*.17),0)[:,fold(n//2)]); x=np.linspace(0,1,w)[None,:,None]; edge=low[:,:6].mean(1,keepdims=True); far=np.asarray(Image.fromarray(np.repeat(low.mean(1,keepdims=True),8,1).clip(0,255).astype('u1')).filter(ImageFilter.GaussianBlur(3))).astype(float)[:,:1]
        ramp=np.clip(x*3,0,1); base=edge*(1-ramp)+far*ramp; rng=np.random.default_rng(w); q=np.asarray(Image.fromarray((rng.random((H//90+2,w//90+2))*255).astype('u1')).resize((w,H),Image.BICUBIC)).astype(float)[...,None]/255-.5; return base*(1-.10*x+q*.16)+hi*.85
    a=np.asarray(im).astype(float); W=im.width; out=[a]
    if l: n=round(W*.13); out.insert(0,side(a[:,:n],round(W*l))[:,::-1])
    if r: n=round(W*.13); out.append(side(a[:,::-1][:,:n],round(W*r)))
    return Image.fromarray(np.concatenate(out,1).clip(0,255).astype('u1'))
def prep(n,j):
    if 'over' in j: j={**{k:v for k,v in A[j['over']].items() if k in('trim','extend','flip')},**j}
    im=Image.open(f"{P}/{j.get('src',n+'.1')}.png").convert('RGB')
    im=smudge(im,j.get('smudge',[])); t=j.get('trim',[.014]*4); W,H=im.size; im=im.crop((round(t[0]*W),round(t[1]*H),round((1-t[2])*W),round((1-t[3])*H)))
    if j.get('flip'): im=im.transpose(Image.FLIP_LEFT_RIGHT)
    if j.get('extend'): im=extend(im,*j['extend'])
    return im
def maskbox(j):
    """where a repainted area lands on the trimmed, flipped, widened canvas (with room for a soft edge)"""
    m=Image.open(f"{HERE}/masks/{j['mask']}.png").convert('L').point(lambda v:255*(v>20)); x0,y0,x1,y1=m.getbbox(); W,H=m.size; b=[x0/W,y0/H,x1/W,y1/H]; dx,dy=(b[2]-b[0])*.24,(b[3]-b[1])*.24; b=[b[0]-dx,b[1]-dy,b[2]+dx,b[3]+dy]
    B=A[j['over']]; t=B.get('trim',[.014]*4); f=lambda v,a,c:min(1,max(0,(v-a)/(1-a-c))); b=[f(b[0],t[0],t[2]),f(b[1],t[1],t[3]),f(b[2],t[0],t[2]),f(b[3],t[1],t[3])]
    if B.get('flip'): b[0],b[2]=1-b[2],1-b[0]
    l,r=B.get('extend',[0,0]); return [(b[0]+l)/(1+l+r),b[1],(b[2]+l)/(1+l+r),b[3]]
done=json.load(open(HERE+'/finished.json')) if os.path.exists(HERE+'/finished.json') else {'maps':{},'rects':{}}
for n,j in A.items():
    if only and n not in only: continue
    if not os.path.exists(f"{P}/{j.get('src',n+'.1')}.png"): continue
    if not only and os.path.exists(f'{OUT}/{n}.webp') and os.path.getmtime(f'{OUT}/{n}.webp')>os.path.getmtime(f"{P}/{j.get('src',n+'.1')}.png"): continue
    im=prep(n,j)
    if 'over' in j:   # an expression: only the changed rectangle, placed on its base canvas
        b=j.get('box') or maskbox(j); W,H=im.size; q=(round(b[0]*W),round(b[1]*H),round(b[2]*W),round(b[3]*H)); c=im.crop(q); s=j.get('w',760); enlarge(c,s).save(f'{OUT}/{n}.webp',quality=88,method=5); done['rects'][n]=[q[0]/W,q[1]/H,(q[2]-q[0])/W,(q[3]-q[1])/H]; print('patch',n,done['rects'][n]); json.dump(done,open(HERE+'/finished.json','w')); continue
    w=j.get('w',1920 if im.width>=im.height*1.2 else 1440); big=enlarge(im,w); big.save(f'{OUT}/{n}.webp',quality=j.get('q',84),method=5); big.resize((480,round(480*big.height/big.width)),Image.LANCZOS).save(f'{OUT}/thumb/{n}.webp',quality=78)
    if j.get('map',True):
        mw=512; mh=round(512*im.height/im.width); d=Image.fromarray((depth(im)*255).astype('u1')).resize((mw,mh),Image.BICUBIC).filter(ImageFilter.GaussianBlur(j.get('soft',3)))
        a=np.asarray(im.resize((mw,mh),Image.LANCZOS)).astype(float)/255; lum=a@[.3,.59,.11]; g=np.clip((lum-.42)*2.6,0,1)*np.clip((a[...,0]-a[...,2]-.10)*4,0,1); g=Image.fromarray((g*255).astype('u1')).filter(ImageFilter.GaussianBlur(5))
        s=Image.new('L',(mw,mh),0)
        for b in j.get('sway',[]):
            t=Image.new('L',(mw,mh),0); ImageDraw.Draw(t).rectangle((b[0]*mw,b[1]*mh,b[2]*mw,b[3]*mh),fill=int(255*b[4])); s=Image.fromarray(np.maximum(np.asarray(s),np.asarray(t.filter(ImageFilter.GaussianBlur(9)))))
        Image.merge('RGB',(d,s,g)).save(f'{OUT}/{n}.map.webp',quality=90,method=5); done['maps'][n]=1
    print('done',n,big.size,os.path.getsize(f'{OUT}/{n}.webp')//1024,'KB',flush=True); json.dump(done,open(HERE+'/finished.json','w'))
open(MAPS,'w').write('/* written by tools/art/finish.py: which pictures have a depth/sway/light map, and where the expression patches sit */\nObject.assign(LL.works.magi,'+json.dumps({'have':{f[:-5]:1 for f in sorted(os.listdir(OUT)) if f.endswith('.webp') and not f.endswith('.map.webp')},'maps':{k:1 for k in sorted(done['maps'])},'rects':{k:[round(x,5) for x in v] for k,v in sorted(done['rects'].items())}},separators=(',',':'))+');\n')
