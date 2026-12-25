/* The Gift of the Magi — manifest, props and gallery. Story-specific; the engine knows none of this. */
(LL=>{
const W=LL.works.magi=Object.assign(LL.works.magi||{},{id:'magi',title:'The Gift of the Magi',author:'O. Henry',base:'works/magi/',maps:{},scenes:{},objects:{}});
const {lerp,clamp,hash,ramp,ease}=LL,TAU=Math.PI*2; const A=n=>W.base+'art/obj/'+n;
const sp=(n,o)=>Object.assign({sprite:true,img:A(n+'.webp'),nrm:A(n+'.n.webp')},o);
const PLAT=[.50,.505,.52];/* platinum: grey and quiet until a light passes over it */
/* figures on the silhouette sheet: [x, y, w, h, direction] as fractions; filled by data/maps.js */
/* ── props ── sizes in device pixels */
const P=W.props={
  /* real diameters in mm, so the pile looks like money */
  mm:{half:30.6,quarter:24.3,dime:17.9,nickel:21.2,twocent:23,cent:19,cent2:19},
  coin(k,x,y,u,{rot=0,a=1,light,lift=0,squash=1,gloss,lc}={}){ const d=P.mm[k]*u,o=[]; o.push({sprite:true,shadow:true,x:x+d*(.07+lift*.35),y:y+d*(.09+lift*.5),w:d*(1.32+lift*.5),h:d*(1.3+lift*.5)*Math.max(.2,squash),a:a*(.62-.3*clamp(lift))}); o.push(sp(k,{x,y:y-lift*d*.4,w:d,h:d*squash,rot,a,light,gloss:gloss==null?(k.startsWith('cent')||k==='twocent'?.5:.72):gloss,lc})); return o },
  /* $1.87: a half, two quarters, two dimes, a nickel, a two-cent piece — and sixty pennies */
  purse:['half','quarter','quarter','dime','dime','nickel','twocent',...Array.from({length:60},(_,i)=>i%3?'cent':'cent2')],
  /* the watch. open 0…1 swings the cover on its left hinge; hands are drawn on the upper canvas */
  watch(e,x,y,R,{open=1,time=0,a=1,light,crown=true}={}){ const o=[],c=Math.cos(open*Math.PI); const S={a,light,gloss:.72,lc:[.86,.77,.64],amb:.20};
    o.push({sprite:true,shadow:true,x:x+R*.10,y:y+R*.16,w:R*2.75,h:R*2.75,a:a*.75}); if(crown)o.push(sp('watch-crown',Object.assign({x,y:y-R*1.20,w:R*1.05,h:R*1.05},S))); if(open>0||a===1)o.push(sp('watch-body',Object.assign({x,y,w:R*2,h:R*2},S,{gloss:.5,lc:[.80,.75,.66]})));
    if(c>.01)o.push(sp('watch-lid',Object.assign({x:x-R+R*c,y,w:R*2*c,h:R*2},S))); else if(c<-.01)o.push(sp('watch-inner',Object.assign({x:x-R+R*c*.98,y,w:-R*2*c*.98,h:R*1.97},S,{gloss:.42,lc:[.62,.52,.40],amb:.16})));
    P.hands={x,y,R,open,time,a}; return o },
  drawHands(e){ const h=P.hands; if(!h)return; P.hands=null; const{x,y,R,open,time,a}=h; const c=Math.cos(open*Math.PI),edge=x-R+2*R*Math.max(0,c); if(edge>x+R*.98)return; const g=e.ctx; g.save(); g.beginPath();g.rect(edge,y-R*1.1,x+R*1.2-edge,R*2.2);g.clip(); g.globalAlpha=a; g.translate(x,y);
    const hand=(ang,l,w,tail,moon)=>{g.save();g.rotate(ang);const p=new Path2D();p.moveTo(-w*.35,tail);p.lineTo(w*.35,tail);p.lineTo(w*.42,-l*.52);if(moon){p.quadraticCurveTo(w*2.6,-l*.62,w*.35,-l*.78)}p.lineTo(0,-l);if(moon){p.lineTo(-w*.35,-l*.78);p.quadraticCurveTo(-w*2.6,-l*.62,-w*.42,-l*.52)}else p.lineTo(-w*.42,-l*.52);p.closePath();g.shadowColor='rgba(20,10,5,.5)';g.shadowBlur=R*.02;g.shadowOffsetX=R*.012;g.shadowOffsetY=R*.022;g.fillStyle='#1d2740';g.fill(p);g.shadowColor='transparent';g.strokeStyle='rgba(120,150,210,.55)';g.lineWidth=R*.005;g.stroke(p);g.restore()};
    const s=time,m=s/60,hh=m/60; g.save();g.translate(0,R*.41);const tk=Math.floor(s*5)/5;g.rotate(tk/60*TAU);g.strokeStyle='#1d2740';g.lineWidth=R*.011;g.beginPath();g.moveTo(0,R*.05);g.lineTo(0,-R*.165);g.stroke();g.restore(); hand(hh/12*TAU,R*.47,R*.042,R*.06,true);hand(m/60*TAU,R*.70,R*.036,R*.08,false); g.fillStyle='#c79a4b';g.beginPath();g.arc(0,0,R*.032,0,7);g.fill();
    const gl=g.createLinearGradient(-R*.6,-R*.8,R*.3,R*.4);gl.addColorStop(0,'rgba(255,255,255,.26)');gl.addColorStop(.42,'rgba(255,255,255,.05)');gl.addColorStop(.46,'rgba(255,255,255,0)');g.fillStyle=gl;g.beginPath();g.arc(0,0,R*.83,0,7);g.fill(); g.restore() },
  /* a curb chain laid along evenly spaced points: every link passes over the next at the top and under it at the bottom */
  links(pts,size,{a=1,light,shadow=true,gloss=.55,lc=PLAT,amb=.24}={}){ const o=[],N=pts.length,at=i=>{const p=pts[Math.max(0,i-1)],q=pts[Math.min(N-1,i+1)];return Math.atan2(q[1]-p[1],q[0]-p[0])}; if(shadow)for(let i=0;i<N;i+=2)o.push({sprite:true,shadow:true,x:pts[i][0]+size*.16,y:pts[i][1]+size*.30,w:size*1.7,h:size*1.3,a:a*.5}); const put=(i,n)=>o.push(sp(n,{x:pts[i][0],y:pts[i][1],w:size*1.5,h:size*1.5,rot:at(i),a,light,gloss,lc,amb})); for(let i=0;i<N;i++)put(i,'curb');for(let i=N-1;i>=0;i--)put(i,'curb-top'); return o },
  /* resample a smooth path to n equal steps */
  path(f,n){ const q=[];let L=0,pr=f(0);q.push([0,pr]);const acc=[0];for(let i=1;i<=160;i++){const p=f(i/160);L+=Math.hypot(p[0]-pr[0],p[1]-pr[1]);acc.push(L);q.push([i/160,p]);pr=p}const out=[];let j=0;for(let i=0;i<n;i++){const d=L*i/(n-1);while(j<159&&acc[j+1]<d)j++;const k=(d-acc[j])/Math.max(1e-6,acc[j+1]-acc[j]);out.push([lerp(q[j][1][0],q[j+1][1][0],k),lerp(q[j][1][1],q[j+1][1][1],k)])}return{pts:out,len:L} },
  /* the old leather strap, threaded through the bow of the watch whose centre is x,y and radius R */
  strap(x,y,R,opt={}){const n=R*3.5,cy=y-R*1.28-n*.44,a=opt.a==null?1:opt.a;return[{sprite:true,shadow:true,x:x+R*.12,y:cy+R*.1,w:R*1.35,h:n*1.1,a:.5*a},{sprite:true,img:W.base+'art/obj/strap.webp',nrm:W.base+'art/obj/strap.n.webp',x,y:cy,w:n,h:n,rot:Math.PI/2,gloss:.18,lc:[1.05,.92,.78],amb:.4,light:opt.light,a}]},
  /* the finished fob chain: a swivel for the watch, the links, a spring ring */
  fob(f,size,opt={}){ size*=.62; const {len}=P.path(f,2),n=Math.max(7,Math.round(len/(size*.62))),{pts}=P.path(f,n),b=Object.assign({a:1,gloss:.55,lc:PLAT,amb:.24},opt),o=[]; const end=(i,j,n,w)=>{const r=Math.atan2(pts[j][1]-pts[i][1],pts[j][0]-pts[i][0]),x=pts[j][0]+Math.cos(r)*w*.36,y=pts[j][1]+Math.sin(r)*w*.36;return[{sprite:true,shadow:true,x:x+size*.2,y:y+size*.36,w:w*1.05,h:w*.8,a:b.a*.4},sp(n,{x,y,w,h:w,rot:r,a:b.a,light:b.light,gloss:b.gloss,lc:b.lc,amb:b.amb})]}; if(opt.ends!==false)o.push(...end(1,0,'swivel',size*4.6),...end(pts.length-2,pts.length-1,'spring-ring',size*3.5)); return o.concat(P.links(pts,size,opt)) },
  /* the card in the vestibule: the name blurs with the income, and draws in to a modest and unassuming D. */
  calling(e,a,t,T){ const V=e.vp,g=e.ctx,w=Math.min(V.w*(e.portrait?.80:.40),V.h*1.05),h=w*.56,bl=ramp(t,T.w('p4s4','blurred,')-1.2,T.w('p4s4','blurred,')+1.6),dr=ramp(t,T.w('p4s4','contracting'),T.e('p4s4')-.2); g.save(); g.globalAlpha=a; g.translate(V.x+V.w*.5,V.y+V.h*(e.portrait?.50:.42)); g.rotate(-.035); g.scale(1+.03*ramp(t,T.s('p4s2'),T.e('p4s4')),1+.03*ramp(t,T.s('p4s2'),T.e('p4s4')));
    g.save(); g.shadowColor='rgba(0,0,0,.65)'; g.shadowBlur=h*.12; g.shadowOffsetX=h*.03; g.shadowOffsetY=h*.06; const l=g.createLinearGradient(-w/2,-h/2,w/2,h/2); l.addColorStop(0,'#e6d9ba'); l.addColorStop(.5,'#cfbf9c'); l.addColorStop(1,'#9c8a69'); g.fillStyle=l; g.fillRect(-w/2,-h/2,w,h); g.restore();
    g.strokeStyle='rgba(70,48,24,.35)'; g.lineWidth=h*.006; g.strokeRect(-w/2+h*.06,-h/2+h*.06,w-h*.12,h-h*.12); for(let i=0;i<26;i++){g.fillStyle=`rgba(96,66,30,${.07*hash(i+5)})`;g.beginPath();g.arc((hash(i)-.5)*w*.96,(hash(i+40)-.5)*h*.92,h*.05*hash(i+80),0,TAU);g.fill()}
    const ink=k=>`rgba(46,30,18,${k})`,f=h*.128; g.textBaseline='middle'; g.font=`${f}px Goudy,serif`; const A1='Mr. James ',B1='D',C1='illingham',D1=' Young',W1=g.measureText(A1).width,W2=g.measureText(B1).width,W3=g.measureText(C1).width,W4=g.measureText(D1).width,x0=-(W1+W2+W3+W4)/2,y=0; g.fillStyle=ink(.92); g.fillText(A1,x0,y); g.fillText(D1,x0+W1+W2+W3,y);
    const soft=(s,x,k,m)=>{ if(k<=0)return; if(m<.03){g.fillStyle=ink(.92*k);g.fillText(s,x,y);return} const n=14; for(let i=0;i<n;i++){const q=i/n*TAU,r=f*.085*m*(i%2?1:.55);g.fillStyle=ink(.92*k*(1.7/n)*(1-.25*m));g.fillText(s,x+Math.cos(q)*r,y+Math.sin(q)*r)} };
    soft(B1,x0+W1,1,bl*(1-dr)); soft(C1,x0+W1+W2,1-dr*.92,bl); if(dr>0){g.fillStyle=ink(.92*dr);g.fillText('.',x0+W1+W2,y)} g.restore() },
  /* a light that wanders like a lamp being carried, or follows the pointer in the object theatre */
  lamp(e,x=.3,y=.05,sway=.03){return[(x+sway*Math.sin(e.tim*.5)+e.ptr[0]*.06)*e.W,(y+sway*.6*Math.cos(e.tim*.37)+e.ptr[1]*.05)*e.H]}
};
/* ── audiobook edition: one lit window and the snow ── */
W.quiet=(p,e)=>({bg:[.05,.06,.09],planes:()=>[{img:'outside',cam:[.5+.02*Math.sin(e.tim*.03),.45,1.12],par:e.par(.8),focus:.4,glow:.35,grade:[.9,.72,-.1,1.02],px:[0,0,e.W,e.H],vig:.6}],over:e=>{const v=e.vp;e.vp={x:0,y:0,w:e.W,h:e.H};LL.fx.snow(e,{amt:.55,wind:.12,a:.8});LL.fx.gradient(e,[[0,'rgba(10,9,14,0)'],[.45,'rgba(10,9,14,.1)'],[1,'rgba(10,9,14,.88)']]);e.vp=v}});
/* Two grounds are not paintings at all: a dark cloth and a dark table, made by throwing an early painting of the lamplit room (`ground`) far out of focus.
   For the rest, until a picture is delivered, one that exists takes its place, framed to suit the moment: [picture, [x, y, zoom, x on an upright screen], look]. */
W.standin={'table-top':['ground',[.36,.80,3.2],{soft:7,grade:[.42,.55,.04,1.02]}],velvet:['ground',[.47,.30,3.2],{soft:9,grade:[.30,.55,-.12,1.02]}],
 'della-count':['flat',[.40,.62,1.9],{grade:[.74,.88,-.10,1.03]}],'della-window':['flat',[.36,.36,1.5]],'della-bright':['della-window',[.62,.27,1.75,.66],{grade:[1,1.02,.10,1.04]}],
 'della-glass':['della-window',[.62,.34,1.40,.66],{grade:[.86,.94,-.02,1.03]}],'della-long':['della-window',[.62,.28,1.95,.655],{grade:[1.02,1,.14,1.04]}],cascade:['flat',[.50,.36,1.6],{grade:[.98,.98,.12,1.02]}],'della-tear':['della-window',[.62,.32,1.60,.66],{grade:[.78,.88,-.08,1.03]}],'della-shop':['sofronie',[.50,.40,1.25],{grade:[.56,.95,-.18,1.05]}],
 'della-curls':['della-short',[.50,.46,1.05,.57]],'della-wait':['della-short',[.51,.46,1.16,.57]],'della-gift':['della-short',[.50,.46,1.05,.57]],'jim-door':['jim-face',[.36,.42,1.02]],
 vestibule:['outside',[.50,.62,1.75,.50],{grade:[1.25,.84,-.02,1.0]}],'della-ask':['della-short',[.50,.46,1.05,.57]],welcome:['jim-face',[.50,.46,1.04,.29],{grade:[.97,.88,.09,1.02]}],'della-out':['della-bright',[.50,.46,1.08,.57],{grade:[.72,.94,-.10,1.03]}],'della-search':['street',[.62,.52,1.18,.62]],'jim-couch':['together',[.55,.42,1.45,.56]],
 embrace:['flat-night',[.36,.55,1.35]],combs:['della-short',[.47,.46,1.12,.57]],together:['flat-night',[.34,.56,1.2]]};
W.gallery={
 /* looked up when asked, so that only pictures that exist are hung */
 get plates(){return[
  {img:'della-count',scene:'coins',title:'Three times Della counted it',line:'Winter light, a bare table.'},
  {img:'flat',scene:'flat',title:'A furnished flat at $8 per week',line:'The pier-glass hangs between the windows.'},
  {img:'vestibule',scene:'flat',title:'The vestibule below',line:'A letter-box into which no letter would go.'},
  {img:'welcome',scene:'flat',title:'Called “Jim”',line:'And greatly hugged.'},
  {img:'della-window',scene:'window',title:'At the window',line:'A grey backyard, and nothing to buy a present with.'},
  {img:'della-bright',scene:'window',title:'Many a happy hour',line:'Planning for something nice for him.'},
  {img:'della-glass',scene:'glass',title:'Before the pier-glass',line:'Her eyes were shining brilliantly.'},
  {img:'della-long',scene:'possessions',title:'Della’s hair',line:'One of the two possessions.'},
  {img:'cascade',scene:'cascade',title:'A cascade of brown waters',line:'It reached below her knee.'},
  {img:'della-tear',scene:'cascade',title:'Once she faltered',line:'A tear or two on the worn red carpet.'},
  {img:'della-out',scene:'eve',title:'Her old brown jacket, her old brown hat',line:'The brilliant sparkle still in her eyes.'},
  {img:'street',scene:'eve',title:'Christmas Eve',line:'A passage without words.'},
  {img:'sofronie',scene:'sofronie',title:'Madame Sofronie',line:'Large, too white, chilly.'},
  {img:'della-shop',scene:'sofronie',title:'Down rippled the brown cascade',line:'For the last time.'},
  {img:'della-short',scene:'sofronie',title:'Afterwards',line:'The same face without it.'},
  {img:'della-search',scene:'wings',title:'Ransacking the stores',line:'Two hours, on rosy wings.'},
  {img:'della-curls',scene:'seven',title:'Tiny, close-lying curls',line:'Long, carefully, and critically.'},
  {img:'flat-night',scene:'seven',title:'Seven o’clock',line:'The same room, waiting.'},
  {img:'della-wait',scene:'seven',title:'The corner of the table',line:'His step on the stair.'},
  {img:'jim-door',scene:'jim',title:'Jim',line:'He was only twenty-two.'},
  {img:'della-ask',scene:'jim',title:'“Don’t you like me just as well?”',line:'She went for him.'},
  {img:'embrace',scene:'combs',title:'Ten seconds',line:'The narrator is looking the other way.'},
  {img:'combs',scene:'combs',title:'The Combs',line:'Pure tortoise shell, with jewelled rims.'},
  {img:'della-keep',scene:'combs',title:'Hugged to her bosom',line:'Dim eyes, and a smile.'},
  {img:'della-gift',scene:'watch',title:'Upon her open palm',line:'A chain for the watch.'},
  {img:'jim-couch',scene:'watch',title:'Instead of obeying',line:'His hands under the back of his head.'},
  {img:'together',scene:'watch',title:'Put the chops on',line:'What is left when everything has been given.'},
  {img:'magi',scene:'magi',title:'The magi',line:'Wonderfully wise men.'}].filter(q=>!W.have||W.have[q.img])},
 get things(){return[
  {obj:'coins',scene:'coins',title:'One dollar and eighty-seven cents',line:'Pick up the coins and turn them to the light.'},
  {obj:'room',scene:'flat',title:'The flat',line:'Look about the room.'},
  {obj:'watch',scene:'possessions',title:'Jim’s watch',line:'Open the cover, and listen.'},
  {obj:'chain',scene:'wings',title:'The platinum fob chain',line:'Let it run through your fingers.'},
  {obj:'combs',scene:'combs',title:'The combs',line:'Move the lamp behind the tortoise shell.'}].filter(q=>q.obj!=='combs'||!W.have||W.have.combs)},
 passages:[{id:'p1s1',scene:'coins'},{id:'p2s3',scene:'coins'},{id:'p5s2',scene:'window'},{id:'p9s1',scene:'cascade'},{id:'p17s8',scene:'wings'},{id:'p22s4',scene:'seven'},{id:'p31s5',scene:'jim'},{id:'p42s3',scene:'watch'},{id:'p43s5',scene:'magi'},{id:'p43s8',scene:'magi'}]
};
})(LL);
