#!/usr/bin/env python3
"""watch.py — sets a painted watch into the book. Needs only: pip install pillow numpy
  python3 tools/art/watch.py codex            takes art-requests/candidates/codex-watch-{shut,face,inside}.png
  python3 tools/art/watch.py cloud            the same for cloud-watch-*.png
Each picture is 1200x1500, transparent, the case a circle centred at (600,900) with radius 480. The dial is painted blank:
the numerals are set here from the book's own type, and the hands are drawn by the player."""
import sys,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); IN=ROOT+'/art-requests/candidates/'; OUT=ROOT+'/app/works/magi/art/obj/'
W,H,CX,CY,R=1200,1500,600,900,480
DIAL=.80            # radius of the dial, as a part of the case; the hands in work.js are measured to it
def font(px): return ImageFont.truetype(ROOT+'/app/fonts/sorts-mill-goudy-latin-400-normal.woff2',px)
def load(who,n):
    p=IN+f'{who}-watch-{n}.png'
    if not os.path.exists(p): raise SystemExit('missing '+p)
    im=Image.open(p)
    if im.mode!='RGBA' or im.getextrema()[3][0]>8: raise SystemExit(f'{p}: needs a transparent background')
    if abs(im.width/im.height-W/H)>.01 or im.width<900: raise SystemExit(f'{p}: {im.size}, wanted {W}x{H}')
    im=im.resize((W,H),Image.LANCZOS); a=np.asarray(im)[...,3]>128; row=a[CY]; xs=np.nonzero(row)[0]
    if len(xs)<2 or abs(xs[0]-(CX-R))>14 or abs(xs[-1]-(CX+R))>14: raise SystemExit(f'{p}: the case must span x {CX-R}..{CX+R} at y {CY}, found {xs[:1]}..{xs[-1:]}')
    return im
def numerals(im):
    """twelve plain roman numerals and a single ring of minutes, sunk a little into the gold"""
    k=3; g=Image.new('L',(W*k,H*k),0); d=ImageDraw.Draw(g); r=R*DIAL; f=font(int(r*.215*k))
    for i,t in enumerate(['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI']):
        a=i*np.pi/6-np.pi/2; c=Image.new('L',(420*k//2,)*2,0); ImageDraw.Draw(c).text((c.width/2,c.height/2),t,font=f,fill=255,anchor='mm'); c=c.rotate(-np.degrees(a)-90,Image.BICUBIC)
        g.paste(255,(int((CX+r*.755*np.cos(a))*k-c.width/2),int((CY+r*.755*np.sin(a))*k-c.height/2)),c)
    for i in range(60):
        a=i*np.pi/30; r0=r*(.925 if i%5 else .905); d.line([v*k for v in (CX+r0*np.cos(a),CY+r0*np.sin(a),CX+r*.955*np.cos(a),CY+r*.955*np.sin(a))],fill=255,width=int(k*(1.6 if i%5 else 4)))
    m=np.asarray(g.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6))).astype('float32')[...,None]/255; low=np.roll(m,(1,1),(0,1))
    x=np.asarray(im).astype('float32')/255; c=x[...,:3]; c=c*(1-.9*m)+np.array([.16,.10,.06])*.9*m; c=np.clip(c+.16*np.clip(low-m,0,1),0,1)
    return Image.fromarray((np.dstack([c,x[...,3]])*255).round().astype('uint8'),'RGBA')
if __name__=='__main__':
    who=sys.argv[1]; shut,face,ins=(load(who,n) for n in ('shut','face','inside')); face=numerals(face)
    a=np.asarray(shut).copy(); yy,xx=np.mgrid[0:H,0:W]; rr=np.hypot(xx-CX,yy-CY)
    lid=a.copy(); lid[...,3]=(lid[...,3]*np.clip((R+1-rr)*.8,0,1)).astype('uint8')
    box=(CX-R-20,CY-R-20,CX+R+20,CY+R+20)                      # lid and inside are square, so that the player can swing them
    Image.fromarray(lid).crop(box).resize((760,760),Image.LANCZOS).save(OUT+'watch-lid.webp',quality=90,method=6)
    b=np.asarray(ins).copy(); b[...,3]=(b[...,3]*np.clip((R+1-rr)*.8,0,1)).astype('uint8'); Image.fromarray(b).crop(box).resize((760,760),Image.LANCZOS).save(OUT+'watch-inner.webp',quality=90,method=6)
    face.resize((960,1200),Image.LANCZOS).save(OUT+'watch-body.webp',quality=90,method=6)
    print('set in place:',who,[os.path.getsize(OUT+f'watch-{n}.webp')//1024 for n in ('lid','inner','body')],'kB')
