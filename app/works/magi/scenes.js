/* The direction of the story. This is an audiobook first: the voice carries it, one or two paintings hold each scene,
   and the camera only breathes. Each scene returns planes(e) pictures and objects · over(e) drawing on top · text · beds/cues/sfx · hot.
   Moments are named by sentence or word (T.s, T.e, T.w); nothing here knows a raw timestamp. */
(LL=>{
const W=LL.works.magi,S=W.scenes,P=W.props,fx=LL.fx,{lerp,clamp,ramp,pulse,easeIn,hash,shots}=LL; const TAU=Math.PI*2, lin=x=>clamp(x);
const amber=[1.02,1,.14,1.03],cold=[.66,.90,-.14,1.04],grey=[.72,.94,-.10,1.03];
/* where a face stands on its wide canvas, and the camera that leaves room beside it for words: D Della, J Jim; [wide, upright] */
const D=(z,y=.46)=>[[.571-.13/z,y,z],[.571,y,z]],J=(z,y=.42)=>[[.281+.15/z,y,z],[.290,y,z]];
/* pictures whose figure stands to one side: where an upright screen should look */
const FIG={'della-count':.62,'della-window':.65,'della-glass':.68,'della-long':.60,'della-tear':.68,'della-shop':.60,'della-curls':.62,'della-wait':.62,'della-gift':.62,cascade:.60,'jim-door':.36,combs:.68,vestibule:.62,welcome:.685,'della-out':.62,'della-search':.62,'della-keep':.62,'jim-couch':.60,'della-ask':.61};
/* one picture, held: from one framing to another, very slowly; the longer it stays, the nearer it comes */
const hold=(at,img,A,B,len,o={})=>{const w=Array.isArray(A[0]);return Object.assign({at,img,x:2,vig:.35,cam:[[0,w?A[0]:A],[len,w?B[0]:B]],pcam:o.up?[[0,o.up[0]],[len,o.up[1]]]:w?[[0,A[1]],[len,B[1]]]:FIG[img]?[[0,[FIG[img],A[1],1]],[len,[FIG[img],B[1],1+clamp(len*.0065,.06,.18)]]]:null},o)};
const breath=[.55,.9,.3,.004];
const della=(at,z0,z1,len,o={})=>hold(at,'della-short',D(z0),D(z1),len,Object.assign({grade:amber,breathe:breath,x:1.3},o));
const long=(at,z0,z1,len,o={})=>hold(at,'della-bright',D(z0),D(z1),len,Object.assign({grade:grey,breathe:breath,x:1.6},o));
const jim=(at,z0,z1,len,o={})=>hold(at,'jim-face',J(z0),J(z1),len,Object.assign({grade:[1.06,.94,.02,1.03],breathe:[.28,.9,.3,.003],x:1.3},o));
const has=n=>!W.have||!!W.have[n];
const mood=(n,k=1)=>W.rects[n]?{img:n,rect:W.rects[n],k}:null; /* no such expression yet: the resting face */
const lamplit=[1.20,.96,.02,1.02]; /* Jim by the lamp */
const cloth=(e,a=1,o={})=>Object.assign({img:'velvet',a,cam:[.5,.5,1.1],vig:.75,lamp:[.4,.28,.75,.75],amb:[.2,.21,.3],grade:[.9,.85,0,1.04],par:e.par(.5),fade:e.portrait?.16:0},o);
const coinSfx=(at,i,g=.6,pan=0)=>({at,path:`coin${1+i%5}.mp3`,gain:g,pan});
const speech=(id,who,x={})=>Object.assign({ids:[].concat(id),speaker:who},x,{cls:('speech '+(x.side||'')).trim()});

/* ═══ Title: the window at the end of the street ═══ */
S.book=(T,pl)=>{
  return{pictures:['outside'],bedList:['wind.mp3'],
   planes(e){const t=e.t;return shots(e,[hold(0,'outside',[.5,.5,1.03],[.5,.48,1.14],16,{px:e=>[0,0,e.W,e.portrait?e.H:e.vp.h],up:[[.47,.5,1.02],[.46,.49,1.10]],focus:.4,glow:.4,vig:.4,grade:[1,.92,0,1.03]})])},
   over(e){const t=e.t,V=e.vp,g=e.ctx;fx.snow({...e,vp:{...V,h:e.portrait?e.H:V.h}},{amt:.7,wind:.1,a:1})},
   text:[{ids:['say1'],cls:'huge c m up plain onart mid',lead:.5,tail:3,overlap:true,html:()=>`<span class="s" data-s="say1"><span class="w" data-i="0">The</span> <span class="w" data-i="1">Gift</span>${pl.portrait?'<br>':' '}<i><span class="w" data-i="2">of</span> <span class="w" data-i="3">the</span></i> <span class="w" data-i="4">Magi</span></span><br><small id="byl" style="font:italic .34em/2 Goudy,serif"></small>`,update:(el,t)=>{const n=el.querySelector('small'),k=t>T.s('say2')-.1;if(n._k!==k){n._k=k;n.style.transition='opacity .8s';n.style.opacity=k?1:0;n.textContent='by O. Henry'}}}],
  beds:t=>({'wind.mp3':.35}),cues:[{path:'opening.mp3',at:1.4,len:30,gain:.95,carry:true}],sfx:[{at:.12,path:'book-open.mp3',gain:.8}]}};

/* ═══ I. Coins on wood, then Della counting ═══ */
S.coins=(T,pl)=>{
  const a0=T.s('p1s1'),cts=T.w('p1s1','eighty-seven'),pn=T.w('p1s3','pennies.')-.5,cnt=T.s('p1s5')-.5,couch=T.s('p2s1')-1.1;
  const fall=P.purse.map((k,i)=>i<7?a0-.9+i*.36:i<20?cts-.3+(i-7)*.115:pn+(i-20)*.030);
  const heap=i=>{const q=hash(i*3+1)*TAU,r=Math.sqrt(hash(i*5+2))*(i<7?.55:1);return[Math.cos(q)*r*58+(i<7?-8:4),Math.sin(q)*r*33+18]};
  return{pictures:['table-top','della-count'],bedList:['room.mp3','clock.mp3'],
   planes(e){const t=e.t;const q=[];
     if(t<cnt+2.2){const u=Math.min(e.vp.w*(e.portrait?1.22:1),e.vp.h*(e.portrait?1.12:1.42))/268,lt=P.lamp(e,.26,0),cx=e.vp.x+e.vp.w*.5,cy=e.vp.y+e.vp.h*(e.portrait?.52:.545);
       q.push({img:'table-top',cam:[.5,.5,1.12+.04*ramp(t,0,cnt,lin)],lamp:[.30,.22,.85,.75],amb:[.20,.22,.30],grade:[.85,.9,-.05,1.05],vig:.75,fade:e.portrait?.16:0});
       P.purse.forEach((k,i)=>{if(t<fall[i])return;const d=t-fall[i],lf=d<.22?1.8*(1-d/.22)**2:0,[x,y]=heap(i);q.push(...P.coin(k,cx+x*u,cy+y*u,u,{rot:hash(i*9)*6+(d<.4?(1-d/.4)*2:0),lift:lf,light:lt}))})}
     if(t>cnt)q.push(...shots(e,[hold(cnt,'della-count',[.5,.5,1.03],[.5,.47,1.14],T.dur-cnt,{first:true,x:2.2,grade:[.88,.82,-.10,1.03],breathe:[.5,.75,.25,.004]})])); return q},
   text:[{ids:['p1s1'],cls:'big t c plain up',tail:.7},{ids:['p1s2'],cls:'big t c plain up',tail:1.0},{ids:['p1s3'],cls:'big t c plain up',tail:.4},{ids:['p1s4'],cls:'c',tail:.4},{ids:['p1s5'],cls:'',lead:.1,tail:2.0},{ids:['p1s6'],cls:'',lead:.2},{ids:['p1s7'],cls:''},
     {ids:['p2s1'],cls:''},{ids:['p2s2'],cls:'',lead:.3},{ids:['p2s3'],cls:'',tail:1.8}],
   beds:t=>({'room.mp3':.5,'clock.mp3':.30*ramp(t,T.s('p1s6'),T.s('p1s6')+3)}),
   sfx:[...fall.slice(0,20).map((f,i)=>coinSfx(f+.2,i<7?4-(i%2):i,i<7?.55:.32,hash(i)*.8-.4)),...[0,.35,.7,1.05,1.4].map((d,i)=>coinSfx(pn+.2+d,i+2,.28,hash(i+40)-.5)),{at:pn+.1,path:'coins-slide.mp3',gain:.55},{at:fall[19]+.3,path:'coin-settle.mp3',gain:.55},{at:couch+.4,path:'cloth2.mp3',gain:.6}],
   hot:[{obj:'coins',label:'Pick up the coins',xy:[pl.portrait?.5:.84,.09],at:T.e('p1s2'),to:cnt-.4}]}};

/* ═══ II. The furnished flat ═══ */
S.flat=(T,pl)=>{const v=T.s('p4s1')-1.2,card=T.s('p4s2')-.3,hg=T.s('p4s5')-.6;
  return{pictures:['flat','vestibule','table-top','welcome'],bedList:['room.mp3','clock.mp3'],
   planes(e){const t=e.t;return shots(e,[hold(0,'flat',[.44,.42,1.28],[.46,.50,1.05],v,{up:[[.32,.45,1.04],[.62,.5,1.02]],sway:.8,glow:.3,focus:.35,grade:[1.22,1.02,0,1.02]}),hold(v,'vestibule',[.5,.5,1.03],[.52,.49,1.12],card-v,{x:2.2}),Object.assign(hold(card,'table-top',[.5,.5,1.06],[.5,.5,1.14],hg-card,{x:1.8}),{vig:.8,lamp:[.42,.30,.80,.75],amb:[.30,.30,.34],grade:[1,.8,-.02,1.03]}),hold(hg,'welcome',[.5,.46,1.03],[.52,.45,1.12],T.dur-hg,{x:2.4,up:[[.685,.46,1],[.675,.45,1.05]],glow:.35,grade:[1.10,1,0,1.02],breathe:[.5,.6,.3,.004]})])},
   over(e){if(e.t<v+1)fx.dust(e,{n:16,a:.18});const a=pulse(e.t,card+.3,hg+.9,1.5,1.2);if(a>0)P.calling(e,a,e.t,T)},
   text:[{ids:['p3s1'],cls:'c',tail:.2},{from:'p3s2',to:'p3s3',cls:'c',tail:1.2},{ids:['p4s1'],cls:'c',tail:.3},{ids:['p4s2'],cls:'c',tail:.4},{ids:['p4s3'],cls:'c',tail:.3},{ids:['p4s4'],cls:'c',tail:.6},{from:'p4s5',to:'p4s6',cls:has('welcome')?'':'r',tail:1.6}],
   beds:t=>({'room.mp3':.9*(1-.5*ramp(t,v,v+1)),'clock.mp3':.62*(1-ramp(t,v,v+1.5))+.45*ramp(t,hg,hg+1.5)}),cues:[{path:'home.mp3',at:T.s('p3s2')-.4,len:31,gain:.62},{path:'home.mp3',at:hg,len:18,gain:.6}],sfx:[{at:hg+.1,path:'door-close.mp3',gain:.35,pan:-.4}],
   hot:[{obj:'room',label:'Look about the room',xy:[pl.portrait?.5:.84,.09],at:3,to:v}]}};

/* ═══ III. Della at the window; then the one warm thought ═══ */
S.window=(T,pl)=>{const y=T.s('p5s2')+.9,near=T.s('p5s5')-.5,her=T.s('p5s9')-.3,fine=T.s('p5s11')-.5,wrm=t=>ramp(t,her,her+3.5);
  return{pictures:['della-window','della-bright','jim-face'],bedList:['wind.mp3','room.mp3'],
   planes(e){const t=e.t;return shots(e,[hold(0,'della-window',[.5,.47,1.03],[.52,.45,1.12],near,{grade:[.88,.97,-.06,1.03],breathe:[.62,.6,.25,.004]}),hold(near,'della-window',[.58,.38,1.42],[.60,.35,1.56],her-near,{x:3,up:[[.63,.36,1.42],[.63,.33,1.58]],grade:[.84,.95,-.07,1.03],breathe:[.62,.6,.25,.004]}),long(her,1.02,1.08,fine-her,{x:2.6,grade:[.98,1,.08,1.02]}),jim(fine,1.02,1.12,T.dur-fine,{x:2.2,grade:[1.16,.98,.02,1.02]})])},
   over(e){const t=e.t,V=e.vp,g=e.ctx;fx.snow(e,{amt:.35,wind:.2,a:.45*(1-wrm(t))})},
   text:[{ids:['p5s1'],cls:'',tail:.3},{ids:['p5s2'],cls:'',tail:1.6},{from:'p5s3',to:'p5s4',cls:'',tail:.4},{from:'p5s5',to:'p5s7',cls:'',tail:.5},{ids:['p5s8'],cls:'',tail:.1},{ids:['p5s9'],cls:'',lead:.15,tail:.5},{ids:['p5s10'],cls:'',tail:.1},{ids:['p5s11'],cls:'r',tail:1.7}],
   beds:t=>({'wind.mp3':lerp(.35,1,ramp(t,y,y+2))*(1-.45*wrm(t)),'room.mp3':.4}),cues:[{path:'herjim.mp3',at:T.s('p5s9')+.25,len:14,gain:.8}],sfx:[{at:.4,path:'cloth.mp3',gain:.5}],
   hot:[]}};

/* ═══ IV. The pier-glass ═══ */
S.glass=(T,pl)=>{const she=T.s('p6s4')-.6,wh=T.s('p7s1')-.15,dn=T.s('p7s3')-.35,hair=T.w('p7s3','fall')-.35;
  return{pictures:['flat','della-window','della-glass','della-long'],bedList:['room.mp3','wind.mp3'],
   planes(e){const t=e.t;return shots(e,[hold(0,'flat',[.49,.44,1.35],[.50,.38,1.75],she,{up:[[.5,.45,1.06],[.5,.38,1.34]],sway:.6,grade:[1.16,1,-.03,1.02]}),hold(she,'della-window',[.5,.46,1.06],[.52,.45,1.12],wh-she,{x:1.8,grade:[.90,.97,-.05,1.03],breathe:[.62,.6,.25,.004]}),hold(wh,'della-glass',[.5,.46,1.12],[.5,.46,1.03],hair-wh,{x:1.6,breathe:[.5,.75,.25,.003]}),hold(hair,'della-long',[.5,.40,1.18],[.5,.46,1.10],T.dur-hair,{x:2.4,grade:[1,1,.04,1.03],sway:.8})])},
   text:[{from:'p6s1',to:'p6s2',cls:'c',tail:.3},{ids:['p6s3'],cls:'c',tail:.4},{ids:['p6s4'],cls:'',tail:1.0},{ids:['p7s1'],cls:'',lead:.1,tail:.2},{ids:['p7s2'],cls:'',tail:.5},{ids:['p7s3'],cls:'',tail:2.8}],
   beds:t=>({'room.mp3':.7,'wind.mp3':.3}),cues:[{path:'glass.mp3',at:hair-11.05,len:19,gain:.85}],sfx:[{at:wh,path:'cloth2.mp3',gain:.5},{at:hair+.1,path:'hair.mp3',gain:.9}],
   hot:[]}};

/* ═══ V. Two possessions ═══ */
S.possessions=(T,pl)=>{const w=T.s('p8s2')-.7,op=T.w('p8s2','gold')-.2,h=T.s('p8s3')-.8,sol=T.s('p8s5')-.5;const tm=e=>(14*60+20)*60+e.t;
  return{pictures:['velvet','della-long'],bedList:['watch.mp3','room.mp3'],
   planes(e){const t=e.t;const q=[],V=e.vp;
     if(t<h+2.4){const R=Math.min(V.w*(e.portrait?.25:.17),V.h*(e.portrait?.19:.28)),k=ramp(t,op,op+1.4);q.push(cloth(e,1),...P.watch(e,V.x+V.w*.5+R*P.slide*k,V.y+V.h*(e.portrait?.5:.48),R,{open:k,time:tm(e),light:P.lamp(e,.25,.10),a:ramp(t,.4,2.2)*(1-ramp(t,h,h+1))}))}
     if(t>h&&t<sol+1.85)q.push(...shots(e,[hold(h,'della-long',[.5,.46,1.02],[.5,.44,1.16],sol+2-h,{first:true,sway:1.2,glow:.25,grade:[1.03,1.02,.08,1.03]})]));
     /* and Jim's again, for King Solomon: out of the pocket, open, and shut */
     if(t>sol){const R=Math.min(V.w*(e.portrait?.25:.17),V.h*(e.portrait?.19:.24)),a=ramp(t,sol,sol+1.8),out=T.w('p8s5','pulled'),k=pulse(t,out,T.e('p8s5')+.4,1.2,1.2);q.push(cloth(e,a),...P.watch(e,V.x+V.w*.5+R*P.slide*k,V.y+V.h*(e.portrait?.5:.43),R,{open:k,time:tm(e),light:P.lamp(e,.62,.10),a:ramp(t,sol+.4,sol+1.8)}))} return q},
   over(e){const t=e.t,V=e.vp,g=e.ctx;P.drawHands(e)},
   text:[{ids:['p8s1'],cls:'c',tail:.6},{ids:['p8s2'],cls:'c',tail:.7,lead:.3},{ids:['p8s3'],cls:'',tail:.6},{ids:['p8s4'],cls:'',tail:.5},{ids:['p8s5'],cls:'c',tail:1.6}],
   beds:t=>({'watch.mp3':pulse(t,w-.5,h+1,1,1.4)*.9+.6*ramp(t,sol,sol+2),'room.mp3':.4}),cues:[{path:'possessions.mp3',at:T.s('p8s4')-18.9,len:34,gain:.7}],sfx:[{at:op,path:'case-open.mp3',gain:.8,pan:-.2}],
   hot:[{obj:'watch',label:'Open the watch',xy:[pl.portrait?.5:.84,.09],at:op+1.4,to:h-.4}]}};

/* ═══ VI. The cascade, and one tear (painted, so it stays with the face) ═══ */
S.cascade=(T,pl)=>{const up=T.s('p9s3')-.4,tr=T.s('p9s4')-.5,sp=T.w('p9s4','splashed');
  return{pictures:['cascade','della-tear'],bedList:['room.mp3'],
   planes(e){const t=e.t;return shots(e,[hold(0,'cascade',[.52,.30,1.22],[.5,.5,1.02],up,{up:[[.60,.32,1.18],[.60,.5,1.0]],sway:1.4,glow:.3,grade:[1.05,1.02,.10,1.03]}),hold(up,'della-tear',[.5,.46,1.03],[.52,.42,1.16],T.dur-up,{x:1.8,breathe:[.5,.75,.25,.003]})])},
   text:[{ids:['p9s1'],cls:'',tail:.6},{ids:['p9s2'],cls:'',tail:.7},{ids:['p9s3'],cls:'',tail:.4},{ids:['p9s4'],cls:'',tail:2.0}],
   beds:t=>({'room.mp3':.6}),cues:[{path:'cascade.mp3',at:.1,len:tr-.6,gain:.95,fade:1.0}],sfx:[{at:up,path:'cloth.mp3',gain:.7},{at:up+.9,path:'cloth.mp3',gain:.5,rate:1.15},{at:sp,path:'tear-drop.mp3',gain:.8},{at:sp+1.25,path:'tear-drop.mp3',gain:.55,rate:1.08}]}};

/* ═══ VII. Christmas Eve: a walk with no words ═══ */
S.eve=(T,pl)=>{const j=T.w('p10s1','jacket;')-.7,hat=T.w('p10s1','hat.')-.8,st=T.s('p10s2')+1.6,out=T.w('p10s2','street.')-1.2,Z=T.dur;
  return{pictures:['della-out','street'],bedList:['street.mp3','wind.mp3'],
   planes(e){const t=e.t;return shots(e,[hold(0,'della-out',[.5,.46,1.03],[.52,.45,1.12],out,{grade:[.98,1,0,1.03],breathe:breath}),hold(out,'street',[.24,.52,1.16],[.78,.52,1.10],Z-out,{x:2.8,up:[[.26,.52,1.02],[.74,.52,1.02]],focus:.45,glow:.45,grade:[1.02,.98,0,1.03]})])},
   over(e){const t=e.t,V=e.vp,g=e.ctx;const k=ramp(t,out,out+2.8);fx.snow(e,{amt:.8,wind:.25,a:k});fx.wash(e,'#0b0908',ramp(t,Z-1.3,Z-.1))},
   text:[{ids:['p10s1'],cls:'',tail:.05,lead:.2},{ids:['p10s2'],cls:'',tail:1.4}],
   beds:t=>({'street.mp3':.12+.88*ramp(t,st+1.5,out+1.5)*(1-.6*ramp(t,Z-2.5,Z)),'wind.mp3':.35*ramp(t,out-1,out+1)}),cues:[{path:'carol.mp3',at:T.e('p10s2')-2.4,len:28,gain:.92,duck:false,fade:2.5}],
   sfx:[{at:j,path:'cloth.mp3',gain:.9,pan:-.4},{at:hat,path:'cloth.mp3',gain:.8,pan:.4,rate:1.1},{at:st-.1,path:'door-open.mp3',gain:.5},{at:st+.7,path:'stairs-down.mp3',gain:.8}],
   hot:[]}};

/* ═══ VIII. Madame Sofronie ═══ */
S.sofronie=(T,pl)=>{const up=T.s('p11s2')-.3,mad=T.s('p11s3')-.5,down=T.s('p14s1')-.25,lift=T.s('p14s2')-.9,quick=T.s('p15s1')-.35,H=T.s('shears'),sn=[H+1.0,H+2.05,H+3.3],floor=H+7.4,after=H+8.2;
  return{pictures:['street','sofronie','della-shop','della-short'],bedList:['room.mp3','street.mp3'],
   planes(e){const t=e.t;const list=[hold(0,'street',[.70,.50,1.5],[.74,.50,1.62],mad,{up:[[.7,.5,1.2],[.74,.5,1.26]],grade:[.55,.75,-.05,1.02],glow:.3,vig:.6}),hold(mad,'sofronie',[.5,.42,1.02],[.5,.36,1.16],down-mad,{x:1.6,grade:[.66,1,-.14,1.05],breathe:[.5,.8,.35,.003]}),
        hold(down,'della-shop',[.5,.46,1.02],[.5,.46,1.06],lift-down,{x:1.2,sway:1.2,grade:[.92,.97,-.04,1.04]}),hold(lift,'sofronie',[.5,.36,1.16],[.5,.36,1.22],6,{x:1.2,grade:[.60,1,-.18,1.06]}),hold(quick,'della-shop',[.52,.42,1.16],[.54,.40,1.28],after-quick,{x:.8,grade:[1,.92,-.10,1.04]})];
     const q=t<after+3.4?shots(e,list):[];if(t>H-.1&&t<after+3.4){const d=ramp(t,H-.1,H+1.4);q.forEach(p=>{const g=p.grade||[1,1,0,1];p.grade=[g[0]*(1-.55*d),g[1]*(1-.42*d),g[2],g[3]]})}
     if(t>after)q.push(...shots(e,[della(after,1.05,1.14,T.dur-after,{first:true,x:3.2,grade:[.64,.92,-.14,1.04]})])); return q},
   over(e){const t=e.t,V=e.vp,g=e.ctx;const k=1-ramp(t,mad-.8,mad+.2);if(k>0){const w=Math.min(V.w*(e.portrait?.84:.44),V.h*.86),h=w*.40,x=V.x+V.w*(e.portrait?.5:.285),y=V.y+V.h*(e.portrait?.30:.36);g.save();g.globalAlpha=k*ramp(t,-.2,.5);g.translate(x,y-h*.7);g.rotate(e.calm?0:Math.sin(e.tim*.9)*.012);g.strokeStyle='#2a1f16';g.lineWidth=h*.02;for(const s of[-1,1]){g.beginPath();g.moveTo(s*w*.36,-h*.9);g.lineTo(s*w*.36,h*.12);g.stroke()}
       const c=fx.memo('sign'+(w|0),w,h,(c,cw,ch)=>{const l=c.createLinearGradient(0,0,cw*.3,ch);l.addColorStop(0,'#5a4a37');l.addColorStop(.45,'#3c2f24');l.addColorStop(1,'#1f1812');c.fillStyle=l;c.fillRect(0,0,cw,ch);for(let i=0;i<260;i++){c.strokeStyle=`rgba(${i%2?'10,6,3':'120,95,66'},${.10*hash(i)})`;c.lineWidth=1;const yy=hash(i+3)*ch;c.beginPath();c.moveTo(0,yy);c.bezierCurveTo(cw*.3,yy+hash(i)*5,cw*.6,yy-4,cw,yy+3);c.stroke()}c.strokeStyle='rgba(196,158,92,.65)';c.lineWidth=ch*.012;c.strokeRect(ch*.07,ch*.07,cw-ch*.14,ch*.86);
         c.textAlign='center';c.fillStyle='#dcb877';c.shadowColor='rgba(0,0,0,.7)';c.shadowOffsetX=ch*.012;c.shadowOffsetY=ch*.014;c.font=`${ch*.30}px Federo`;c.fillText('Mme. Sofronie.',cw/2,ch*.46);c.font=`${ch*.135}px Federo`;c.fillText('Hair Goods of All Kinds.',cw/2,ch*.72);c.shadowColor='transparent';c.globalCompositeOperation='multiply';for(let i=0;i<60;i++){c.fillStyle=`rgba(60,45,30,${.25*hash(i+90)})`;c.beginPath();c.arc(hash(i)*cw,hash(i+30)*ch,ch*.03*hash(i+60),0,TAU);c.fill()}});g.shadowColor='rgba(0,0,0,.6)';g.shadowBlur=h*.12;g.shadowOffsetY=h*.06;g.drawImage(c,-w/2,h*.1,w,h);g.restore()}},
   text:[{ids:['p11s1'],cls:'c',tail:.2},{ids:['p11s2'],cls:'c',tail:.1},{ids:['p11s3'],cls:'r',tail:.3},speech('p12s1','della',{side:''}),speech('p13s1','madame',{side:'r'}),speech('p13s2','madame',{side:'r',tail:.35}),{ids:['p14s1'],cls:'',lead:.1,tail:1.0},{ids:['p14s2'],cls:'r',tail:.3},{ids:['p15s1'],cls:'',tail:.5}],
   beds:t=>({'street.mp3':.35*(1-ramp(t,up,mad)),'room.mp3':.5*(1-ramp(t,H,H+1))+.22*ramp(t,after,after+3)}),cues:[{path:'shears.mp3',at:H,len:14.2,gain:.85}],
   sfx:[{at:up+.05,path:'stairs-down.mp3',gain:.4,rate:1.35},{at:mad-.1,path:'shop-bell.mp3',gain:.45},{at:down+.1,path:'hair.mp3',gain:.9},...sn.map((s,i)=>({at:s,path:`snip${i+1}.mp3`,gain:1,pan:(i-1)*.2})),{at:floor+.75,path:'lock-fall.mp3',gain:.8}]}};

/* ═══ IX. The search; then the chain and the watch ═══ */
S.wings=(T,pl)=>{const stop=T.w('p16s2','Forget')-.05,ran=T.s('p16s3')-.15,fnd=T.s('p17s1')-1.6,vel=T.s('p17s2')-.6,like=T.s('p17s7')-.7,paid=T.s('p17s9')-.6,W1=T.s('p17s10')-.7,sly=T.s('p17s11')-.4,peep=T.w('p17s11','sly')-.6;
  return{pictures:['street','della-search','velvet','jim-face'],bedList:['street.mp3','room.mp3','watch.mp3'],
   planes(e){const t=e.t;const q=[],V=e.vp;
     if(t<vel+2){const f=ramp(t,stop,stop+1.2);q.push(...shots(e,[hold(0,'street',[.80,.52,1.24],[.60,.52,1.16],ran,{up:[[.78,.52,1.04],[.6,.52,1.02]],focus:.45,glow:.5,grade:[lerp(1.10,.92,f),lerp(1.04,.86,f),lerp(.16,-.04,f),1.02]}),hold(ran,'della-search',[.5,.47,1.03],[.52,.46,1.12],vel-ran,{x:1.4,glow:.4,breathe:breath})]))}
     if(t>vel){const a=ramp(t,vel,vel+1.8),L=[(.30+.30*Math.sin((t-vel)*.12))*e.W,V.h*.05],s=ramp(t,sly,sly+1.4),w=ramp(t,W1,W1+1.4);q.push(cloth(e,a));
       const line=u=>[V.x+V.w*(e.portrait?lerp(.14,.86,u):lerp(.20,.80,u)),V.y+V.h*(.42+.09*Math.sin(u*Math.PI*2.1+.5)+.03*Math.sin(u*9))];if(t<like+2)q.push(...P.fob(line,V.h*(e.portrait?.030:.034),{a,light:L,ends:true}));
       /* quietness and value: the man himself; then the way home */
       if(t>like&&t<W1+1.5)q.push(...shots(e,[jim(like,1.02,1.12,paid-like,{first:true,x:1.8,grade:[1.16,.98,.02,1.02]}),hold(paid,'street',[.30,.52,1.20],[.42,.52,1.12],W1+1.5-paid,{x:1.6,up:[[.24,.52,1.06],[.36,.52,1.04]],focus:.45,glow:.5,grade:[.98,.94,-.02,1.02]})]));
       if(w>0)q.push(cloth(e,w));
       if(w>0){const R=Math.min(V.w*(e.portrait?.25:.15),V.h*(e.portrait?.18:.22)),pe=pulse(t,peep,T.w('p17s11','account')+.6,.6,.6),o=lerp(1,pe*.86,s),x=V.x+V.w*.5+R*P.slide*o*(e.portrait?1:.5),y=V.y+V.h*.56,ch=u=>[x-R*(e.portrait?1.45:2.1)*u*u*(1.5-.5*u),y-R*1.594-V.h*.034-R*(e.portrait?.50:.42)*Math.sin(u*2.5)];if(s<1)q.push(...P.fob(ch,V.h*.024,{a:w*(1-s),light:P.lamp(e,.35,0)}));if(s>0)q.push(...P.strap(x,y,R,{a:w*s,light:P.lamp(e,.3,0)}));q.push(...P.watch(e,x,y,R,{open:o,time:(17*60+48)*60+t,light:P.lamp(e,.3,0),a:w}))}} return q},
   over(e){const t=e.t,V=e.vp,g=e.ctx;P.drawHands(e);if(t<vel+1)fx.snow(e,{amt:.5,wind:.15,a:1-ramp(t,vel,vel+1)});const h=pulse(t,paid,W1+1,1.2,1);if(h>0)fx.snow(e,{amt:.6,wind:.3,a:h})},
   text:[{ids:['p16s1'],cls:'c',lead:0,tail:.02},{ids:['p16s2'],cls:pl.portrait?'c':'',lead:.02,tail:.1},{ids:['p16s3'],cls:pl.portrait?'c':'',tail:1.2},{ids:['p17s1'],cls:'c',tail:.5},{from:'p17s2',to:'p17s3',cls:'c',tail:.2},{ids:['p17s4'],cls:'c',tail:.1},{from:'p17s5',to:'p17s6',cls:'c',tail:.2},{ids:['p17s7'],cls:'r',lead:.15},{ids:['p17s8'],cls:'r',tail:.4,lead:.2},{ids:['p17s9'],cls:'c',tail:.1},{ids:['p17s10'],cls:'c',tail:.1},{ids:['p17s11'],cls:'c',tail:1.2}],
   beds:t=>({'street.mp3':.55*pulse(t,ran,vel,.4,1.5)+.35*pulse(t,paid,W1+.6,1,1),'room.mp3':.25*ramp(t,vel,vel+2),'watch.mp3':.75*ramp(t,W1,W1+1)*lerp(1,.35+.65*pulse(t,peep,T.w('p17s11','account')+.6,.4,.4),ramp(t,sly,sly+.5))}),
   cues:[{path:'wings.mp3',at:0,len:stop+.02,gain:.95,fade:.10},{path:'chain.mp3',at:fnd+1.1,len:38.6,gain:.72}],
   sfx:[{at:stop,path:'string.mp3',gain:.5},{at:ran+.5,path:'shop-bell.mp3',gain:.5,pan:-.4},{at:ran+3.1,path:'shop-bell.mp3',gain:.4,pan:.4,rate:1.12},{at:T.s('p17s6')-.2,path:'chain1.mp3',gain:.55},{at:W1+.2,path:'chain2.mp3',gain:.5},{at:peep,path:'case-open.mp3',gain:.45}],
   hot:[{obj:'chain',label:'Take up the chain',xy:[pl.portrait?.5:.84,.09],at:T.s('p17s4')+3,to:like}]}};

/* ═══ X. Seven o'clock: the same room by lamplight, waiting ═══ */
S.seven=(T,pl)=>{const ir=T.s('p18s2')-.5,cu=T.s('p19s1')+1.0,st=T.s('p21s1')-1.4,ck=T.s('p22s1')-.5,wt=T.s('p22s2')-.6,ch=T.w('p22s2','chain')-1.2,wh=T.w('p22s3','white')-.8;
  return{pictures:['flat-night','della-short','della-curls','stove','della-wait'],bedList:['room.mp3','clock.mp3','stove.mp3','night.mp3'],
   planes(e){const t=e.t;return shots(e,[hold(0,'flat-night',[.48,.5,1.04],[.44,.52,1.12],ir,{up:[[.35,.5,1],[.42,.5,1.03]],glow:.6,sway:.5,grade:[1.22,1,.04,1.02]}),della(ir,1.02,1.12,cu-ir,{x:2}),hold(cu,'della-curls',[.5,.46,1.03],[.52,.44,1.14],st-cu,{x:1.6,grade:amber,breathe:[.5,.75,.25,.003]}),hold(st,'stove',[.5,.5,1.04],[.48,.48,1.18],ch-st,{glow:.5,grade:amber}),hold(ch,'della-wait',[.5,.46,1.03],[.53,.42,1.20],T.dur-ch,{x:1.4,breathe:[.5,.75,.25,.003],fx:()=>({grade:[lerp(1,.84,ramp(t,wh+.5,wh+2)),.98,lerp(.1,0,ramp(t,wh+.5,wh+2)),1.04]})})])},
   over(e){const t=e.t,V=e.vp,g=e.ctx;if(t<ir+1)fx.dust(e,{n:14,a:.16});if(t>st&&t<ch+1)fx.steam(e,V.x+V.w*.38,V.y+V.h*.38,V.h*.42,.4*pulse(t,st,ch+.8,1.4,1))},
   text:[{ids:['p18s1'],cls:'c',tail:.1},{ids:['p18s2'],cls:'',tail:.1},{ids:['p18s3'],cls:'',tail:.3},{ids:['p19s1'],cls:'',tail:.2},{ids:['p19s2'],cls:'',tail:.6},speech('p20s1','della',{side:'',tail:.2}),speech('p20s2','della',{side:'',tail:.5}),{ids:['p21s1'],cls:'c',tail:.5},{ids:['p22s1'],cls:'c',tail:.3},{ids:['p22s2'],cls:'',tail:.5},{ids:['p22s3'],cls:'',tail:.7},{ids:['p22s4'],cls:'',tail:2.2,mount:n=>{let on=false;n.querySelectorAll('.w').forEach(w=>{if(/Please/.test(w.textContent)){on=true;w.before(document.createElement('br'))}if(on)w.style.cssText='font-style:italic'})}}],
   beds:t=>({'room.mp3':.55,'clock.mp3':.45*ramp(t,0,2)+.4*ramp(t,ck,ck+1),'stove.mp3':.7*ramp(t,st,st+1)*(1-.5*ramp(t,wt,wt+1)),'night.mp3':.35}),cues:[{path:'prayer.mp3',at:T.w('p22s4','whispered')+.35,len:10,gain:.8}],
   sfx:[{at:ir+.6,path:'gas.mp3',gain:.7},{at:ir+3,path:'chain3.mp3',gain:.3,rate:.8},{at:ch+.4,path:'chain1.mp3',gain:.6,pan:.3},{at:ch+2.2,path:'chain2.mp3',gain:.45,pan:.3},{at:T.w('p22s3','step')-.4,path:'stairs.mp3',gain:.85,pan:.15}]}};

/* ═══ XI. Jim ═══ */
S.jim=(T,pl)=>{const cl=T.w('p23s1','closed')-.1,ey=T.s('p24s2')-.5,go=T.s('p25s1')-.5,J1=T.s('p27s1')-.6,D2=T.s('p28s1')-.3,J2=T.s('p29s1')-.6,J3=T.s('p30s1')-.3,D3=T.s('p31s1')-.3,N=T.s('p31s5')-.6,num=T.w('p31s5','numbered')-1.4,say=T.s('p26s6')-.4;const ask=(at,a,b,n)=>has('della-ask')?hold(at,'della-ask',[.5,.46,1.03],[.52,.45,1.12],n,{x:1.4,grade:amber,breathe:breath}):plead(at,a,b,n),plead=(at,a,b,n)=>della(at,a,b,n,{fx:()=>({patch:mood('short-plead')})});
  return{pictures:['jim-door','jim-face','della-ask','della-short','short-plead','short-dim','flat-night'],bedList:['room.mp3','clock.mp3','night.mp3'],
   planes(e){const t=e.t;return shots(e,[hold(0,'jim-door',[.5,.47,1.02],[.5,.42,1.14],ey,{grade:[.95,.96,.02,1.04],breathe:[.5,.6,.3,.003]}),jim(ey,1.04,1.22,go-ey),...(has('della-ask')?[plead(go,1.04,1.18,say-go),ask(say,1.18,1.24,J1-say)]:[plead(go,1.04,1.22,J1-go)]),jim(J1,1.06,1.20,D2-J1),ask(D2,1.12,1.20,J2-D2),hold(J2,'flat-night',[.40,.50,1.35],[.58,.50,1.35],J3-J2,{x:1.2,glow:.5,vig:.35,grade:[1.22,1,.03,1.02]}),jim(J3,1.16,1.22,D3-J3),plead(D3,1.08,1.16,N-D3),
        della(N,1.04,1.18,T.dur-N,{x:1.8,fx:()=>({patch:mood('short-dim')}),grade:[1.04,1.02,.18,1.02]})])},
   text:[{ids:['p23s1'],cls:'r',tail:.2},{ids:['p23s2'],cls:'r',tail:.2},{ids:['p23s3'],cls:'r',tail:.1},{ids:['p23s4'],cls:'r',tail:.8},{ids:['p24s1'],cls:'r',tail:.1},{ids:['p24s2'],cls:'r',tail:.1},
      {ids:['p24s3'],cls:'r',tail:.1},
      {ids:['p24s4'],cls:'r',tail:1.6},{ids:['p25s1'],cls:'',tail:.1},speech('p26s1','della',{side:'',tail:.1}),speech(['p26s2','p26s3'],'della',{side:'',tail:.1}),speech(['p26s4','p26s5'],'della',{side:'',tail:.1}),speech(['p26s6','p26s7'],'della',{side:'',tail:.5}),speech('p27s1','jim',{side:'r',tail:.2}),speech(['p28s1','p28s2','p28s3'],'della',{side:'',tail:.4}),{ids:['p29s1'],cls:'c',tail:.4},speech('p30s1','jim',{side:'r',tail:.2}),speech(['p31s1','p31s2'],'della',{side:'',tail:.2}),speech(['p31s3','p31s4'],'della',{side:'',tail:.2}),{ids:['p31s5'],cls:'',tail:.6},speech('p31s6','della',{side:'',tail:1.4})],
   beds:t=>({'room.mp3':.6,'clock.mp3':.55-.35*ramp(t,go,go+1),'night.mp3':.35}),cues:[{path:'numbered.mp3',at:num,len:12.2,gain:.8}],sfx:[{at:.02,path:'door-open.mp3',gain:.8},{at:cl+.1,path:'door-close.mp3',gain:.85},{at:go+.4,path:'cloth2.mp3',gain:.8}],hot:[]}};

/* ═══ XII. Ten seconds; then the combs ═══ */
S.combs=(T,pl)=>{const look=T.w('p32s3','regard')-.3,H=T.s('tenseconds'),back=T.s('p32s4')-.9,mg=T.s('p32s6')-.6,pk=T.s('p33s1')-.6,thr=T.w('p33s1','threw')+.30,un=T.s('p34s3')+.6,tear=T.s('p35s1')-.4,cry=T.w('p35s2','change')-.6,co=T.s('p36s1')-.9,mem=T.w('p36s2','beautiful')-.6,gone=T.s('p36s4')-.6,hug=T.s('p37s1')-1.0;
  return{pictures:['embrace','stove','magi','jim-face','della-short','short-dim','combs','della-long','della-keep'],bedList:['room.mp3','clock.mp3','stove.mp3'],
   planes(e){const t=e.t;return shots(e,[hold(0,'embrace',[.5,.47,1.03],[.5,.45,1.12],look,{glow:.4,grade:amber,breathe:[.5,.6,.35,.005]}),hold(look,'stove',[.5,.5,1.04],[.46,.48,1.20],back-look,{glow:.5,grade:amber}),hold(back,'embrace',[.5,.46,1.08],[.5,.45,1.14],mg-back,{glow:.4,grade:amber,breathe:[.5,.6,.35,.005]}),hold(mg,'magi',[.5,.52,1.03],[.5,.45,1.12],pk-mg,{x:2.2,grade:[.86,.92,0,1.02],vig:.5}),
        jim(pk,1.06,1.20,tear-pk,{x:1.8,grade:lamplit}),della(tear,1.04,1.20,co-tear,{fx:()=>({patch:mood('short-dim',ramp(t,cry,cry+1.6))})}),hold(co,'combs',[.5,.5,1.04],[.56,.5,1.22],mem-co,{x:2.2,up:[[.68,.5,1],[.68,.5,1.16]],glow:.35,grade:[1.06,1.04,.12,1.03]}),
        /* the beautiful vanished hair, remembered; and the combs again, with nothing to hold */
        hold(mem,'della-long',[.5,.44,1.06],[.5,.43,1.16],gone-mem,{x:2.4,sway:1.2,glow:.55,vig:.6,grade:[.92,.72,.12,.98]}),hold(gone,'combs',[.58,.5,1.30],[.5,.5,1.06],hug-gone,{x:2.2,up:[[.68,.5,1.30],[.68,.5,1.04]],glow:.35,grade:[.96,.98,.08,1.03]}),
        has('della-keep')?hold(hug,'della-keep',[.5,.46,1.03],[.52,.44,1.14],T.dur-hug,{x:2.2,breathe:breath,grade:amber}):della(hug,1.04,1.22,T.dur-hug,{x:2.2,fx:()=>({patch:mood('short-dim')}),grade:[1.05,1.02,.18,1.02]})])},
   over(e){const t=e.t,V=e.vp,g=e.ctx;const p=pulse(t,look,back+.8,1.6,1.2);if(p>.02)fx.steam(e,V.x+V.w*.38,V.y+V.h*.36,V.h*.42,.45*p)},
   text:[{from:'p32s1',to:'p32s2',cls:'c',tail:.3},{ids:['p32s3'],cls:'c',tail:.6},{ids:['p32s4'],cls:'c',lead:.2,tail:.2},{ids:['p32s5'],cls:'c',tail:.1},{from:'p32s6',to:'p32s7',cls:'c',tail:.6},{ids:['p33s1'],cls:'r',tail:.5},speech(['p34s1','p34s2'],'jim',{side:'r',tail:.2}),speech('p34s3','jim',{side:'r',tail:.3}),{ids:['p35s1'],cls:'',tail:1.4},{ids:['p35s2'],cls:'',tail:.6},{ids:['p36s1'],cls:'',tail:.3},{ids:['p36s2'],cls:'',tail:.3},{ids:['p36s3'],cls:'',tail:.2},{ids:['p36s4'],cls:'',tail:1.2},{ids:['p37s1'],cls:'',tail:1.2}],
   beds:t=>({'room.mp3':.55,'clock.mp3':.35+.35*pulse(t,look,back,1,1),'stove.mp3':.85*pulse(t,look,back+1,1.2,1.2)}),cues:[{path:'tenseconds.mp3',at:H-.6,len:11.6,gain:.85,duck:false},{path:'combs.mp3',at:co-.2,len:17,gain:.72},{path:'herjim.mp3',at:hug+.6,len:14,gain:.55}],
   sfx:[{at:.3,path:'cloth.mp3',gain:.6},{at:T.w('p32s2','enfolded')-.1,path:'cloth2.mp3',gain:.8},{at:thr,path:'package.mp3',gain:1},{at:tear+.1,path:'string.mp3',gain:.9},{at:tear+.6,path:'tear.mp3',gain:.9},{at:tear+2.0,path:'paper.mp3',gain:.8},{at:co+1.2,path:'glint.mp3',gain:.35},{at:T.w('p36s2','jewelled')-.1,path:'glint.mp3',gain:.4,rate:1.1}],
   hot:(W.have&&!W.have.combs)?[]:[{obj:'combs',label:'Hold a lamp to the combs',xy:[pl.portrait?.40:.84,.09],at:co+2,to:mem}]}};

/* ═══ XIII. Give me your watch ═══ */
S.watch=(T,pl)=>{const pm=T.s('p39s2')-.5,dy=T.s('p40s1')-.5,gv=T.s('p40s4')-.5,ch=T.s('p41s1')-.6,sd=T.s('p42s3')-.5,so=T.w('p42s3','sold')+.12,tg=T.e('p42s3')+1.7,C=T.s('chops')-.3,rm=C+9.5,Z=T.dur;
  return{pictures:['della-gift','velvet','jim-couch','together','stove'],bedList:['room.mp3','watch.mp3','stove.mp3','night.mp3'],
   planes(e){const t=e.t;const V=e.vp,q=shots(e,[hold(0,'della-gift',[.5,.46,1.02],[.5,.45,1.10],pm,{grade:amber,breathe:[.5,.7,.25,.003]}),Object.assign(hold(pm,'velvet',[.5,.5,1.08],[.5,.5,1.12],dy-pm),{vig:.8,lamp:[.42,.28,.75,.75],amb:[.22,.21,.26],grade:amber}),hold(dy,'della-gift',[.5,.45,1.06],[.52,.43,1.18],ch-dy,{x:1.4,grade:amber,breathe:[.5,.7,.25,.003]}),hold(ch,'jim-couch',[.5,.47,1.03],[.52,.45,1.13],sd-ch,{x:1.8,glow:.35,grade:[1.16,1,.02,1.02],breathe:breath}),Object.assign(hold(sd,'velvet',[.5,.5,1.08],[.5,.5,1.12],8),{vig:.85,lamp:[.42,.3,.65,.7],amb:[.18,.18,.24],grade:[.8,.7,.05,1.02]}),hold(tg,'jim-couch',[.53,.44,1.16],[.52,.45,1.10],C-tg,{x:2.6,up:[[.60,.42,1.16],[.60,.44,1.08]],glow:.35,grade:[1.16,1,.02,1.02],breathe:breath}),
      /* the chops are on: a passage without words, as on the walk to Madame Sofronie */
      hold(C,'stove',[.48,.48,1.16],[.5,.5,1.04],rm-C,{x:2.4,glow:.55,grade:amber}),hold(rm,'together',[.5,.46,1.18],[.5,.5,1.02],Z-rm,{x:3.2,up:[[.5,.45,1.22],[.5,.5,1]],glow:.5,grade:[1.02,1,.10,1.02],breathe:[.5,.6,.3,.004]})]);
     const c=pulse(t,pm+.4,dy+.8,1,1);if(c>0)q.push(...P.fob(u=>[V.x+V.w*(e.portrait?lerp(.2,.8,u):lerp(.30,.70,u)),V.y+V.h*(.44+.07*Math.sin(u*TAU*1.05))],V.h*.028,{a:c,light:[lerp(.1,.9,ramp(t,pm,dy,lin))*e.W,V.h*.08],gloss:.75,lc:[.66,.62,.55],ends:true}));
     if(t>sd&&t<tg){const R=Math.min(V.h*.24,V.w*.24);q.push(...P.watch(e,V.x+V.w*.5+R*P.slide,V.y+V.h*.46,R,{open:1,time:(19*60+22)*60+Math.min(t,so),light:P.lamp(e,.35,0),a:ramp(t,sd,sd+1)*(1-ramp(t,so,so+2))}))} return q},
   over(e){const t=e.t,V=e.vp,g=e.ctx;P.drawHands(e);if(t>C&&t<rm+2)fx.steam(e,V.x+V.w*.38,V.y+V.h*.38,V.h*.42,.5*pulse(t,C,rm+1.6,1.8,1.6));fx.wash(e,'#0b0908',ramp(t,Z-1.6,Z-.1))},
   text:[{ids:['p38s1'],cls:'',lead:.05,tail:.2},{ids:['p39s1'],cls:'',tail:.2},{ids:['p39s2'],cls:'c',tail:.2},{ids:['p39s3'],cls:'c',tail:.5},speech(['p40s1','p40s2','p40s3'],'della',{side:'',tail:.0}),speech(['p40s4','p40s5'],'della',{side:'',tail:.9}),{ids:['p41s1'],cls:'',tail:.7},speech(['p42s1','p42s2'],'jim',{side:'',tail:.2}),{ids:['p42s3'],cls:'c big',tail:1.5},speech('p42s4','jim',{side:'c',tail:1.6})],
   beds:t=>({'room.mp3':.5*(1-ramp(t,so,so+.3))+.4*ramp(t,tg+1,tg+3),'stove.mp3':(.5*(1-ramp(t,so,so+.3))+.6*ramp(t,tg+1,tg+3)+.3*ramp(t,C,C+1.5)*(1-ramp(t,rm,rm+4)))*(1-ramp(t,Z-3,Z-.2)),'watch.mp3':t<so?.55*ramp(t,ch+1,ch+4)+.4*ramp(t,sd,sd+.5):0,'night.mp3':.25}),cues:[{path:'homecoming.mp3',at:C+.5,len:21,gain:.95,duck:false,fade:2.5}],
   sfx:[{at:.05,path:'cloth.mp3',gain:.7,rate:1.2},{at:pm+.2,path:'chain2.mp3',gain:.7},{at:T.w('p39s3','flash')-.1,path:'glint.mp3',gain:.45},{at:gv+.2,path:'chain3.mp3',gain:.5},{at:ch+.45,path:'cloth2.mp3',gain:1}]}};

/* ═══ XIV. The magi; then the window again ═══ */
S.magi=(T,pl)=>{const kid=T.s('p43s4')-.5,lst=T.s('p43s5')-.8,end=T.s('p43s8')-1.6;
  return{pictures:['magi','embrace','outside'],bedList:['wind.mp3','night.mp3'],
   planes(e){const t=e.t;const q=shots(e,[hold(0,'magi',[.5,.54,1.12],[.5,.48,1.03],kid,{grade:[1.02,1,0,1.03]}),hold(kid,'embrace',[.5,.47,1.10],[.5,.46,1.24],lst-kid,{x:2.6,up:[[.5,.5,1.06],[.5,.48,1.22]],glow:.45,vig:.45,grade:[1.10,1,.10,1.02],breathe:[.5,.6,.3,.004]}),hold(lst,'magi',[.5,.50,1.05],[.5,.44,1.14],end-lst,{x:2.6,grade:[1,.95,0,1.03]})]);if(t>end)q.push({img:'outside',a:ramp(t,end,end+3.2),px:[0,0,e.W,e.portrait?e.H:e.vp.h],cam:[.5,.48,1.26-.16*ramp(t,end,T.dur+2,lin)-.06*(e.after?clamp(e.after/40):0)],par:e.par(1),focus:.4,glow:.5,vig:.35,grade:[1,.98,0,1.03]}); return q},
   over(e){const t=e.t,V=e.vp,g=e.ctx;if(t>end)fx.snow({...e,vp:{...V,h:e.portrait?e.H:V.h}},{amt:.7,wind:.12,a:ramp(t,end,end+3)})},
   text:[{ids:['p43s1'],cls:'c',tail:.1},{ids:['p43s2'],cls:'c',tail:.2},{ids:['p43s3'],cls:'c',tail:.3},{ids:['p43s4'],cls:'c',tail:.4},{ids:['p43s5'],cls:'c big plain',tail:.3},{ids:['p43s6'],cls:'c big plain',tail:.2},{ids:['p43s7'],cls:'c big plain',tail:.3},{ids:['p43s8'],cls:'c up plain huge onart',lead:.2,tail:5.4}],
   beds:t=>({'wind.mp3':.35*(1-ramp(t,kid,kid+2)*(1-ramp(t,lst,lst+2)))+.35*ramp(t,end,end+2),'night.mp3':.35*ramp(t,end,end+2)}),cues:[{path:'magi.mp3',at:0,len:120,gain:.88}],sfx:[]}};
})(LL);
