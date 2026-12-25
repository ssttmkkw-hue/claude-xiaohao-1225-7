"""Block-in underpaintings: original compositions drawn in flat shapes, then worked up by the local painter."""
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
o=sys.argv[1]
def finish(im,name,blur=3,noise=14):
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(blur))).astype('float32'); r=np.random.default_rng(1)
    n=np.asarray(Image.fromarray((r.random((a.shape[0]//10,a.shape[1]//10,3))*255).astype('uint8')).resize((a.shape[1],a.shape[0]),Image.BICUBIC)).astype('float32')-127
    Image.fromarray(np.clip(a+n*noise/127+r.normal(0,noise*.5,a.shape),0,255).astype('uint8')).save(f'{o}/{name}.png')
def glow(im,x,y,r,col,k):
    w,h=im.size; Y,X=np.mgrid[0:h,0:w]; d=np.exp(-((X-x)**2+(Y-y)**2)/(r*r))[...,None]*k; a=np.asarray(im).astype('float32'); return Image.fromarray(np.clip(a+d*np.array(col),0,255).astype('uint8'))
def flat():
    im=Image.new('RGB',(1344,768),(104,108,84)); d=ImageDraw.Draw(im)
    for x in range(0,1344,42): d.line((x,0,x,500),fill=(98,101,78),width=10)
    d.rectangle((0,480,1344,520),fill=(72,56,42)); d.rectangle((0,520,1344,768),fill=(88,64,44))
    for i in range(-10,24): d.line((672+(i*70-450)*.6,520,672+(i*160-1000),768),fill=(70,50,36),width=3)
    d.polygon([(330,560),(1010,560),(1180,740),(170,740)],fill=(128,44,36)); d.polygon([(380,580),(960,580),(1090,718),(262,718)],outline=(168,110,70),width=9)
    d.rectangle((0,120,96,560),fill=(78,56,40)); d.rectangle((14,140,82,330),outline=(56,38,28),width=6); d.ellipse((72,345,88,361),fill=(190,150,80))
    for x in (370,800):
        d.rectangle((x-18,60,x+188,470),fill=(70,52,40)); d.rectangle((x,76,x+170,455),fill=(196,206,212)); d.rectangle((x,260,x+170,272),fill=(80,60,46)); d.rectangle((x+80,76,x+88,455),fill=(84,64,50))
        d.polygon([(x-22,60),(x+50,60),(x+20,300),(x-10,480),(x-28,480)],fill=(222,216,198)); d.polygon([(x+192,60),(x+120,60),(x+150,300),(x+180,480),(x+198,480)],fill=(222,216,198)); d.rectangle((x-30,470,x+200,484),fill=(92,70,54))
    d.rectangle((632,84,722,482),fill=(150,112,56)); d.rectangle((644,98,710,468),fill=(150,160,160)); d.polygon([(644,98),(676,98),(650,468),(644,468)],fill=(196,204,204)); d.polygon([(622,84),(677,54),(732,84)],fill=(158,120,62))
    d.rounded_rectangle((120,440,430,560),18,fill=(108,72,48)); d.rounded_rectangle((110,520,440,612),14,fill=(126,86,58)); d.rounded_rectangle((96,480,140,610),12,fill=(98,64,44)); d.rounded_rectangle((410,480,452,610),12,fill=(98,64,44)); d.rectangle((250,470,330,530),fill=(170,130,96))
    d.ellipse((860,540,1130,600),fill=(120,78,48)); d.rectangle((985,590,1005,690),fill=(80,52,34)); d.rectangle((984,470,1004,548),fill=(170,130,66)); d.ellipse((962,420,1026,482),fill=(250,226,160)); d.rectangle((1100,470,1112,680),fill=(74,48,32)); d.rectangle((1040,580,1112,592),fill=(94,62,42)); d.rectangle((820,470,832,680),fill=(74,48,32)); d.rectangle((832,580,900,592),fill=(94,62,42))
    d.rectangle((1170,400,1344,650),fill=(44,42,42)); d.rectangle((1150,392,1344,412),fill=(62,60,58)); d.rectangle((1260,0,1300,392),fill=(50,48,46)); d.rectangle((1196,450,1300,540),fill=(30,28,28)); d.ellipse((1206,500,1290,534),fill=(200,90,40)); d.rounded_rectangle((1190,330,1250,394),10,fill=(150,140,120)); d.ellipse((1270,372,1340,396),fill=(28,26,26))
    im=glow(im,455,270,190,(60,64,70),.7); im=glow(im,885,270,190,(60,64,70),.7); im=glow(im,994,450,230,(90,60,16),.8); finish(im,'flat')
if __name__=='__main__': flat()
