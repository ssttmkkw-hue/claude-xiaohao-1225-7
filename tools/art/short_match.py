"""Matches the new cropped hair to the colour of the old, and restores the wall around it."""
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
painted,under,master,hairmask,newmask,out=sys.argv[1:]
f=lambda p:np.asarray(Image.open(p).convert('RGB')).astype(float); a,u,m=f(painted),f(under),f(master); H,W=a.shape[:2]
hm=np.asarray(Image.open(hairmask).convert('L').resize((W,H)))>200; nm=np.asarray(Image.open(newmask).convert('L').resize((W,H)))>128
pts=[(300,300),(292,235),(300,170),(335,105),(400,62),(490,34),(590,24),(690,32),(780,64),(836,118),(866,200),(868,275),(852,345),(828,420),(812,500),(780,545),(764,520),(768,470),(778,420),(782,360),(745,325),(735,330),(715,300),(700,270),(640,225),(560,195),(480,178),(420,185),(380,205),(350,245),(338,300)]
sk=Image.new('L',(W,H),0); ImageDraw.Draw(sk).polygon(pts,fill=255); sk=np.asarray(sk.filter(ImageFilter.GaussianBlur(5))).astype(float)/255
L=a.mean(2); hairness=sk*np.clip((L-14)/16,0,1); hairness=np.asarray(Image.fromarray((hairness*255).astype('u1')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))).astype(float)/255; inner=np.asarray(Image.fromarray(((sk>.5)*255).astype('u1')).filter(ImageFilter.MinFilter(41)).filter(ImageFilter.GaussianBlur(10))).astype(float)/255; hairness=np.maximum(hairness,inner)
sel=(sk>.9)&nm; src=m[hm]; mu,sd=a[sel].mean(0),a[sel].std(0); mu2,sd2=src.mean(0)*np.array([.92,.86,.82]),src.std(0)*.95
c=(a-mu)/sd*sd2+mu2; c=.55*c+.45*np.asarray(Image.fromarray(c.clip(0,255).astype('u1')).filter(ImageFilter.GaussianBlur(1.6))).astype(float)
wall=np.asarray(Image.fromarray(u.astype('u1')).filter(ImageFilter.GaussianBlur(5))).astype(float); soft=np.asarray(Image.fromarray((nm*255).astype('u1')).filter(ImageFilter.GaussianBlur(7))).astype(float)/255
h=hairness[...,None]; r=wall*(1-h)+c*h; r=a*(1-soft[...,None])+r*soft[...,None]; Image.fromarray(r.clip(0,255).astype('u1')).save(out)
