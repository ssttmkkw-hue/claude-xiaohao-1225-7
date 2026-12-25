"""Struck and engraved objects. Original designs modelled as height-maps -> albedo + normal map. usage: sculpt.py <ttf dir> <out dir> [name..]"""
import sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter as gf
T,O=sys.argv[1:3]; only=sys.argv[3:]
R=np.random.default_rng(4)
def font(sz,n='goudy-bookletter-1911-latin-400-normal'): return ImageFont.truetype(f'{T}/{n}.ttf',sz)
class M:
    """a mask canvas, S px square, coordinates in 0..1000"""
    def __init__(s,S=1024): s.S=S; s.im=Image.new('L',(S,S),0); s.d=ImageDraw.Draw(s.im); s.k=S/1000
    def p(s,*a): return [v*s.k for v in a]
    def disc(s,x,y,r,f=255): s.d.ellipse(s.p(x-r,y-r,x+r,y+r),fill=f); return s
    def ring(s,x,y,r,w): s.d.ellipse(s.p(x-r,y-r,x+r,y+r),outline=255,width=int(w*s.k)); return s
    def leaf(s,x,y,l,w,a,f=255):
        t=np.linspace(0,np.pi,14); up=[(l*(1-np.cos(q))/2,w*np.sin(q)**1.3/2) for q in t]; pts=up+[(u,-v) for u,v in up[::-1]]; c,n=np.cos(a),np.sin(a)
        s.d.polygon([((x+u*c-v*n)*s.k,(y+u*n+v*c)*s.k) for u,v in pts],fill=f); return s
    def text(s,x,y,t,sz,bold=0):
        s.d.text((x*s.k,y*s.k),t,font=font(int(sz*s.k)),fill=255,anchor='mm',stroke_width=int(bold*s.k)); return s
    def arc(s,t,r,a0,sz,cx=500,cy=500,inside=False,space=1.0,bold=0):
        f=font(int(sz*s.k)); ws=[f.getlength(c)/s.k*space+sz*.06 for c in t]; tot=sum(ws); sg=-1 if inside else 1; a=a0-sg*tot/2/r
        for c,w in zip(t,ws):
            q=a+sg*w/2/r; g=Image.new('L',(int(sz*2.4*s.k),)*2,0); ImageDraw.Draw(g).text((g.width/2,g.height/2),c,font=f,fill=255,anchor='mm',stroke_width=int(bold*s.k)); rot=-(np.degrees(q)+90) if not inside else -(np.degrees(q)-90)
            g=g.rotate(rot,Image.BICUBIC); x,y=cx+r*np.cos(q),cy+r*np.sin(q); s.im.paste(255,(int(x*s.k-g.width/2),int(y*s.k-g.height/2)),g); a+=sg*w/r
        return s
    def a(s): return np.asarray(s.im).astype('float32')/255
def relief(m,soft=3,puff=10): a=m.a() if isinstance(m,M) else m; k=a.shape[0]/1024; return .45*gf(a,soft*k)+.55*gf(a,puff*k)*a**.5
def wreath(m,r=330,gap=.42,n=13,l=92,w=34,cx=500,cy=515,berries=True):
    for sd in (-1,1):
        for i in range(n):
            q=np.pi/2+sd*(gap*.35+ (np.pi-gap*1.35)*i/(n-1)); x,y=cx+r*np.cos(q),cy+r*np.sin(q); dr=q+sd*np.pi/2
            for o in (-1,1): m.leaf(x,y,l,w,dr+o*.55*sd)
            if berries and i%2: m.disc(x+26*np.cos(q),y+26*np.sin(q),9)
    m.leaf(cx-60,cy+r+6,120,16,.25); m.leaf(cx+60,cy+r+6,120,16,np.pi-.25); return m
def save(name,h,col,alpha,strength=9,wear=.5,patina=.55,tone=None,size=512,q=90,pit=.014,still=None):
    S=h.shape[0]; k=S/1024
    sc=np.zeros((S,S),'float32'); im=Image.new('L',(S,S),0); d=ImageDraw.Draw(im)
    for _ in range(int(70*wear)): x,y,a=R.random()*S,R.random()*S,R.random()*6.28; L=R.random()*S*.22; d.line((x,y,x+L*np.cos(a),y+L*np.sin(a)),fill=int(R.integers(40,170)),width=1)
    sc=np.asarray(im).astype('float32')/255
    pits=gf(R.random((S,S)).astype('float32')-.5,1.6*k)*1.6; low=gf(R.random((S,S)).astype('float32')-.5,30*k)*22
    pw=pit*wear if still is None else pit*wear*(1-still); H=h*(1-wear*.35*np.clip(low+.4,0,1))-sc*.02*wear*(1 if still is None else 1-still)+pits*pw+.10*gf(low,8*k)*pw*8
    gy,gx=np.gradient(H*strength*20*k); nz=np.ones_like(H); L=np.sqrt(gx*gx+gy*gy+1); n=np.stack([-gx/L,gy/L,nz/L],-1)   # y up
    ao=np.clip((gf(h,9*k)-h)*2.4+ (gf(h,3*k)-h)*2.0,0,1); c=np.ones((S,S,3),'float32')*np.array(col,'float32')/255
    c*=(1-patina*ao[...,None]*np.array([.75,.85,.95])); c*=(1+.22*np.clip(low,-1,1))[...,None]; c*=(1+.10*np.clip(h-.35,0,1))[...,None]
    if tone is not None: c=tone(c,h)
    A=np.clip(alpha,0,1); rgba=np.dstack([np.clip(c,0,1),A]); f=lambda a,m:Image.fromarray((a*255).round().astype('uint8'),m)
    asp=(size,int(size*h.shape[0]/h.shape[1])) if h.shape[0]!=h.shape[1] else (size,size)
    f(rgba,'RGBA').resize(asp,Image.LANCZOS).save(f'{O}/{name}.webp',quality=q,method=6); f(np.clip(n*.5+.5,0,1),'RGB').resize(asp,Image.LANCZOS).save(f'{O}/{name}.n.webp',quality=84,method=6); print(name)
def disc_alpha(r=492,S=1024): Y,X=np.mgrid[0:S,0:S]; d=np.hypot(X-S/2+.5,Y-S/2+.5); return np.clip((r*S/1000-d)*.6,0,1)
def coin(name,design,col,size,wear=.6,patina=.6,beads=88,reed=False):
    if only and name not in only: return
    m=M(); design(m); h=relief(m,2.4,9)*.75
    rim=M().ring(500,500,492,34); h+=relief(rim,4,8)*.95; b=M()
    for i in range(beads): q=i/beads*2*np.pi; b.disc(500+446*np.cos(q),500+446*np.sin(q),9)
    h+=relief(b,2,5)*.6; save(name,h,col,disc_alpha(),wear=wear,patina=patina,size=size)
US='UNITED STATES OF AMERICA'
def cent(m): wreath(m,r=318); m.text(500,452,'ONE',150,3).text(500,592,'CENT',150,3); m.d.polygon([(v*m.k) for v in (460,120,540,120,540,170,500,215,460,170)],fill=255); [m.leaf(500,250+i*0,1,1,0) for i in (0,)]
def two(m): wreath(m,r=250,n=11,l=78,w=26,cy=520); m.text(500,452,'2',210,4).text(500,600,'CENTS',96,3); m.arc(US,392,-np.pi/2,74,bold=1)
def nickel(m): wreath(m,r=262,n=11,l=78,w=30,cy=505); m.text(500,505,'V',330,10); m.arc(US,392,-np.pi/2,70,bold=1); m.arc('CENTS',384,np.pi/2,74,inside=True,bold=1)
def dime(m): wreath(m,r=340,l=104,w=38,n=14); m.text(500,440,'ONE',165,3).text(500,595,'DIME',165,3)
def eagle(m):
    for sd in (-1,1):
        for row,(n,l,w,r0) in enumerate([(9,250,34,50),(8,180,34,50),(6,120,32,45)]):
            for i in range(n): a=-1.15+i*(1.75/(n-1)); m.leaf(500+sd*(r0),455+i*5,l*(1-.03*i),w,a if sd>0 else np.pi-a,f=255-row*22-(i%2)*46)
        for i in range(4): m.leaf(500+sd*40,640,150,26,(.75+i*.17) if sd>0 else np.pi-(.75+i*.17),f=230-(i%2)*50)
        for i in range(6): m.leaf(500+sd*(90+i*24),690-i*7,46,17,(-.6 if sd>0 else np.pi+.6)+(i%2)*1.2*sd)
    m.d.polygon([v*m.k for v in (430,430,570,430,570,560,500,650,430,560)],fill=255)
    for i in range(5): m.d.rectangle(m.p(444+i*24,480,454+i*24,590-abs(2-i)*-6),fill=120)
    m.disc(500,372,38).leaf(500,372,72,22,np.pi-.15).d.polygon([v*m.k for v in (480,390,520,390,530,440,470,440)],fill=255)
    for i in range(13): a=-np.pi/2+(i-6)*.17; m.disc(500+225*np.cos(a)*1.0,470+225*np.sin(a),8)
def quarter(m): eagle(m); m.arc(US,392,-np.pi/2,72,bold=1); m.arc('QUARTER DOLLAR',388,np.pi/2,72,inside=True,bold=1)
def half(m): eagle(m); m.arc(US,392,-np.pi/2,72,bold=1); m.arc('HALF DOLLAR',388,np.pi/2,78,inside=True,bold=1)
coin('cent',cent,(168,98,58),512,wear=.75,patina=.62); coin('cent2',cent,(126,78,50),320,wear=.95,patina=.6); coin('twocent',two,(142,90,54),512,wear=.7)
coin('nickel',nickel,(172,166,154),512); coin('dime',dime,(190,190,186),512); coin('quarter',quarter,(188,188,184),512); coin('half',half,(194,193,188),640,wear=.55)
# ── the first watch, replaced by the paintings that watch.py sets in place: made only when asked for by name ──
S=1024; Y,X=np.mgrid[0:S,0:S]; cx=(X-S/2+.5)/S*1000; cy=(Y-S/2+.5)/S*1000; rr=np.hypot(cx,cy); th=np.arctan2(cy,cx); GOLD=(206,150,66)
def dome(r): return np.sqrt(np.clip(1-(rr/r)**2,0,1))
if 'watch-lid' in only:
    g=.5+.5*np.sin(th*72+1.5*np.sin(rr*.075)*2.2); g2=0*rr; ann=np.clip((rr-190)*.08,0,1)*np.clip((430-rr)*.08,0,1); h=.55*dome(620)*1.2+ann*.085*g
    m=M(); wreath(m,r=172,n=10,l=70,w=24,cx=500,cy=500,berries=True); m.ring(500,500,205,7).ring(500,500,438,9).ring(500,500,118,4)
    e=M(); 
    for i in range(3):
        for sd in(-1,1): e.leaf(500,500,90,20,-np.pi/2+sd*(.35+i*.55)); e.leaf(500,500,90,20,np.pi/2+sd*(.35+i*.55))
    h=h+relief(m,2,6)*.32-relief(e,1.5,3)*.16+relief(M().ring(500,500,478,30),5,9)*.5; save('watch-lid',h,GOLD,disc_alpha(480),strength=8,wear=.8,patina=.45,size=900)
    h=.5*dome(640)*1.1+relief(M().ring(500,500,478,34),5,9)*.6+relief(M().ring(500,500,430,5),1.5,3)*.2; save('watch-inner',h,(222,170,84),disc_alpha(480),strength=8,wear=.55,patina=.35,size=700)
if 'watch-body' in only:
    h=relief(M().ring(500,500,480,44),6,14)*1.0+relief(M().ring(500,500,428,14),3,5)*.5; sub=M().ring(500,705,92,3)
    d=Image.new('RGB',(S,S),(244,238,222)); q=ImageDraw.Draw(d); k=S/1000; ink=(34,30,34)
    f=font(int(98*k),'sorts-mill-goudy-latin-400-normal')
    for i,t in enumerate(['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI']):
        if t=='VI': continue
        a=i*np.pi/6-np.pi/2; g=Image.new('L',(260,260),0); ImageDraw.Draw(g).text((130,130),t,font=f,fill=255,anchor='mm',stroke_width=1); g=g.resize((200,260),Image.LANCZOS).rotate(-np.degrees(a)-90,Image.BICUBIC,expand=False); d.paste(ink,(int((500+306*np.cos(a))*k-100),int((500+306*np.sin(a))*k-130)),g)
    for r in (400,378): q.ellipse([v*k for v in (500-r,500-r,500+r,500+r)],outline=ink,width=2)
    for i in range(60):
        a=i*np.pi/30; r0=378 if i%5 else 370; q.line([v*k for v in (500+r0*np.cos(a),500+r0*np.sin(a),500+400*np.cos(a),500+400*np.sin(a))],fill=ink,width=3 if i%5 else 7)
        r0=80 if i%5 else 72; q.line([v*k for v in (500+r0*np.cos(a),705+r0*np.sin(a),500+90*np.cos(a),705+90*np.sin(a))],fill=ink,width=2 if i%5 else 4)
    q.ellipse([v*k for v in (408,613,592,797)],outline=ink,width=2); fs=font(int(24*k),'sorts-mill-goudy-latin-400-normal')
    for i,t in enumerate(['60','15','30','45']): a=i*np.pi/2-np.pi/2; q.text(((500+56*np.cos(a))*k,(705+56*np.sin(a))*k),t,font=fs,fill=ink,anchor='mm')
    dial=np.asarray(d.filter(ImageFilter.GaussianBlur(.6))).astype('float32')/255; inn=np.clip((418-rr)*.5,0,1)[...,None]
    crack=Image.new('L',(S,S),0); c=ImageDraw.Draw(crack); p=[(700,320),(668,372),(676,420),(640,470),(628,540)]; c.line([(a*k,b*k) for a,b in p],fill=130,width=1); dial*=1-.35*(np.asarray(crack)/255)[...,None]
    def tone(col,_): shade=(1-.20*np.clip((rr-300)/118,0,1)**2)[...,None]; return col*(1-inn)+dial*shade*inn
    save('watch-body',h*(1-inn[...,0]*.98),GOLD,disc_alpha(496),strength=9,wear=.6,patina=.4,tone=tone,size=1000,q=90,still=np.clip((424-rr)*.5,0,1))
if 'watch-crown' in only:
    m=M(); m.d.rounded_rectangle(m.p(420,560,580,760),24*m.k,fill=255); h=relief(m,6,22)*.9; g=M()
    for i in range(12): g.d.rectangle(g.p(424+i*13,566,430+i*13,752),fill=255)
    m2=M(); m2.d.rectangle(m2.p(456,740,544,900),fill=255); b=M().ring(500,340,215,46); h=np.maximum(h,relief(m2,8,24)*.7)-relief(g,1.5,2)*.14; h=np.maximum(h,relief(b,8,16)*1.0); al=np.clip(np.maximum.reduce([m.a(),m2.a(),b.a()]),0,1); save('watch-crown',h,GOLD,gf(al,1),strength=8,wear=.5,patina=.4,size=360)
# ── platinum chain ──
PT=(188,190,192)
def tube(sd,r,flat=1.0):
    """height of a round wire whose centre line is sd px away; flat<1 files the top off, as on a curb chain"""
    return np.minimum(np.sqrt(np.clip(1-(sd/r)**2,0,1)),flat)
def cover(sd,r): return np.clip((r-sd)/3+.5,0,1)
def oval(cx,cy,a,b,t,S=1024):
    """distance to the outline of an oval, near enough for a wire, and the turned coordinates"""
    y,x=np.mgrid[0:S,0:S].astype('float32')*1000/S; x-=cx; y-=cy; u=x*np.cos(t)+y*np.sin(t); v=-x*np.sin(t)+y*np.cos(t)
    q=np.hypot(u/a,v/b)+1e-6; g=np.hypot(u/a**2,v/b**2)/q+1e-6; return np.abs(q-1)/g,u,v
if not only or 'curb' in only:
    # a curb link lies flat, turned across the chain; `curb-top` is the half that passes over the next link
    sd,u,v=oval(500,500,345,205,-.62); h=tube(sd,92,.80); al=cover(sd,92); h=gf(h,5)*al**.4
    save('curb',h,PT,al,strength=9,wear=.12,patina=.45,size=160); yy=np.mgrid[0:1024,0:1024][0]/1024; save('curb-top',h,PT,al*np.clip((.47-yy)/.05,0,1),strength=9,wear=.12,patina=.45,size=160)
    # the swivel that takes the bow of the watch: eye, turning barrel, long hook with its sprung gate
    sd1,_,_=oval(120,500,78,78,0); sd2,_,_=oval(660,500,268,150,0); y,x=np.mgrid[0:1024,0:1024].astype('float32')*1000/1024; bar=np.maximum(np.abs(x-300)-88,0); sb=np.hypot(bar,y-500); col=np.hypot(np.maximum(np.abs(x-372)-10,0),y-500)
    h=np.maximum.reduce([tube(sd1,34)*.7,tube(sb,50),tube(col,74),tube(sd2,44)*.9]); al=np.maximum.reduce([cover(sd1,34),cover(sb,50),cover(col,74),cover(sd2,44)]); nub=np.hypot(x-610,y-322); h=np.maximum(h,tube(nub,40)); al=np.maximum(al,cover(nub,40)); seam=np.exp(-((x-770)/7)**2)*(y<500); h=h-.35*seam*al; h=gf(h,4)*al**.4
    save('swivel',h,PT,al,strength=9,wear=.15,patina=.5,size=300)
    # the spring ring at the other end: an eye and a plain ring with a small catch
    sd1,_,_=oval(150,500,82,82,0); sd2,_,_=oval(590,500,300,300,0); nub=np.hypot(x-590-300*np.cos(-2.2),y-500-330*np.sin(-2.2)); h=np.maximum.reduce([tube(sd1,34)*.7,tube(sd2,52),tube(nub,36)]); al=np.maximum.reduce([cover(sd1,34),cover(sd2,52),cover(nub,36)]); ang=np.arctan2(y-500,x-590)
    for q in (-2.45,-1.35): h=h-.35*np.exp(-((ang-q)/.018)**2)*cover(sd2,52)
    h=gf(h,4)*al**.4; save('spring-ring',h,PT,al,strength=9,wear=.15,patina=.5,size=300)
# ── the old leather strap ──
if not only or 'strap' in only:
    im=Image.new('L',(1024,1024),0); d=ImageDraw.Draw(im); d.rounded_rectangle((30,400,994,624),60,fill=255); a=np.asarray(im).astype('float32')/255; st=Image.new('L',(1024,1024),0); d=ImageDraw.Draw(st)
    for x in range(80,960,34): d.line((x,428,x+18,428),fill=255,width=7); d.line((x,596,x+18,596),fill=255,width=7)
    for x in (820,880): d.ellipse((x,498,x+28,526),fill=255)
    st=np.asarray(st).astype('float32')/255; cr=gf(R.random((1024,1024)).astype('float32')-.5,(9,2))*5; h=gf(a,26)*a**.5*.8+cr*.12*a; 
    def tone(c,_): c=c*(1-.0*st[...,None]); w=np.clip(gf(R.random((1024,1024)).astype('float32')-.5,26)*14,0,1)[...,None]; c=c*(1+.5*w); return c*(1-st[...,None])+st[...,None]*np.array([.66,.55,.38])*.9
    save('strap',h-st*.05,(92,52,32),gf(a,1),strength=9,wear=.9,patina=.5,tone=tone,size=512)
