"""Hand-drawn repaint masks for the master portraits. usage: masks.py <out dir>"""
import sys
from PIL import Image,ImageDraw,ImageFilter
o=sys.argv[1]
def m(name,size,polys,blur=10):
    im=Image.new('L',size,0); d=ImageDraw.Draw(im)
    for p in polys:
        if p[0]=='e': d.ellipse(p[1:],fill=255)
        elif p[0]=='x': d.polygon(p[1],fill=0)
        else: d.polygon(p,fill=255)
    im.filter(ImageFilter.GaussianBlur(blur)).save(f'{o}/{name}.png')
A=(1152,896)   # della-bright
hair=[(300,330),(255,250),(265,110),(330,40),(470,0),(700,0),(880,40),(960,160),(950,330),(900,420),(880,600),(800,590),(772,470),(812,420),(812,330),(740,345),(690,300),(640,240),(560,200),(470,180),(400,185),(345,240),(325,300)]
m('bright-hair',A,[hair],7)
m('bright-face',A,[('e',330,265,655,640)],16)
m('bright-eyes',A,[('e',345,300,455,415),('e',480,310,625,415)],8)
