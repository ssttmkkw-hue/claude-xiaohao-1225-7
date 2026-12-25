"""Lays in the cropped head over the master portrait: background carried across, a small skull, close curls. The painter then works over it."""
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
base,hairmask,out,maskout=sys.argv[1:5]
im=Image.open(base).convert('RGB'); W,H=im.size; a=np.asarray(im).astype(float)
hm=np.asarray(Image.open(hairmask).convert('L').resize((W,H)))>40
# background: left green-grey falls to near black on the right
x=np.linspace(0,1,W)[None,:,None]; y=np.linspace(0,1,H)[:,None,None]
L=np.median(a[40:200,150:230],axis=(0,1)); R=np.median(a[100:400,990:1100],axis=(0,1)); k=np.clip((x-.2)/(.62-.2),0,1); bg=L*(1-k)+R*k
rng=np.random.default_rng(4); n=np.asarray(Image.fromarray((rng.random((H//6,W//6))*255).astype('u1')).resize((W,H),3)).astype(float)/255-.5
bg=np.broadcast_to(bg,a.shape)+n[...,None]*8
S=4; sk=Image.new('L',(W,H),0); d=ImageDraw.Draw(sk)
pts=[(326,300),(318,235),(328,175),(362,122),(420,86),(500,62),(590,54),(680,62),(760,92),(818,142),(848,205),(852,275),(838,345),(815,410),(800,470),(790,515),(772,520),(768,470),(778,420),(782,360),(745,325),(735,330),(715,300),(700,270),(640,225),(560,195),(480,178),(420,185),(380,205),(350,245),(338,300)]
d.polygon(pts,fill=255); ear=Image.new('L',(W,H),0); ImageDraw.Draw(ear).ellipse((722,318,812,462),fill=255); ear=ear.filter(ImageFilter.GaussianBlur(4)); keep=np.asarray(ear).astype(float)[...,None]/255
sk=sk.filter(ImageFilter.GaussianBlur(5)); s=np.asarray(sk).astype(float)[...,None]/255
curls=Image.new('RGB',(W,H),(38,22,14)); c=ImageDraw.Draw(curls)
for i in range(1500):
    px,py=rng.uniform(300,870),rng.uniform(40,540); r=rng.uniform(9,19); t=rng.uniform(0,360); lit=max(0,1-((px-430)/330)**2*.8-((py-120)/330)**2); v=rng.random()
    col=tuple(int(q) for q in np.array([46,27,17])+np.array([96,58,30])*lit*v**1.6)
    for q in range(3): c.arc([px-r+q*2,py-r*.85+q*2,px+r-q*2,py+r*.85-q*2],t,t+rng.uniform(150,290),fill=col,width=int(rng.integers(2,4)))
curls=np.asarray(curls.filter(ImageFilter.GaussianBlur(1.6))).astype(float)
hair=np.asarray(Image.open(hairmask).convert('L').resize((W,H)).filter(ImageFilter.GaussianBlur(6))).astype(float)[...,None]/255
face=a.copy(); r=face*(1-hair)+bg*hair; s=s*(1-keep); r=a*keep+r*(1-keep); r=r*(1-s)+curls*s
Image.fromarray(r.clip(0,255).astype('u1')).save(out)
m=Image.fromarray((np.maximum(hm,np.asarray(sk)>30)*(np.asarray(ear)<90)*255).astype('u1')).filter(ImageFilter.MaxFilter(9)); m.save(maskout)
