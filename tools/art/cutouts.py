"""cutouts.py <silhouette sheet.png> <app art dir> <maps.js> — cuts the paper figures apart into one transparent sheet and records where each stands"""
import sys,json,re,numpy as np
from PIL import Image,ImageFilter
src,out,maps=sys.argv[1:4]; im=np.asarray(Image.open(src).convert('L')).astype(float); H,W=im.shape
m=Image.fromarray(((im<95)*255).astype('u1')); op=m.filter(ImageFilter.MinFilter(11)).filter(ImageFilter.MaxFilter(17)); keep=np.minimum(np.asarray(m),np.asarray(op))
for x0,y0,x1,y1 in((572,440,640,640),(600,300,760,640),(740,300,826,640),(820,468,884,640),(1100,380,1108,384)): keep=keep.copy(); keep[y0:y1,x0:x1]=0   # neighbours' skirts and strings
boxes=[(18,8,600,616,-1),(826,16,1240,616,-1),(1230,258,1424,612,1)]
pad=14; cells=[]
from collections import deque
def biggest(a):
    h,w=a.shape; s=np.zeros_like(a,int); best=(0,0); n=0
    for y in range(0,h,3):
        for x in range(0,w,3):
            if a[y,x] and not s[y,x]:
                n+=1; q=deque([(y,x)]); s[y,x]=n; c=0
                while q:
                    i,j=q.popleft(); c+=1
                    for u,v in((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
                        if 0<=u<h and 0<=v<w and a[u,v] and not s[u,v]: s[u,v]=n; q.append((u,v))
                best=max(best,(c,n))
    return s==best[1]
for x0,y0,x1,y1,d in boxes:
    a=biggest(keep[y0:y1,x0:x1]>0); ys,xs=np.where(a); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; cells.append((a,d))
SW=sum(a.shape[1]+pad*2 for a,_ in cells); SH=max(a.shape[0] for a,_ in cells)+pad*2; al=np.zeros((SH,SW)); x=0; rows=[]
for a,d in cells:
    h,w=a.shape; al[SH-pad-h:SH-pad,x+pad:x+pad+w]=a*255; rows.append([round((x+pad/2)/SW,5),round((SH-pad*1.5-h)/SH,5),round((w+pad)/SW,5),round((h+pad*1.5)/SH,5),d]); x+=w+pad*2
al=Image.fromarray(al.astype('u1')).filter(ImageFilter.GaussianBlur(1.1)); rgb=Image.new('RGB',al.size,(13,11,16)); rgb.putalpha(al); rgb.save(out+'/crowd.webp',quality=90,method=6)
json.dump({'crowd':rows,'crowdAspect':round(SW/SH,4)},open(__file__.replace('cutouts.py','crowd.json'),'w')); print(al.size,rows)
