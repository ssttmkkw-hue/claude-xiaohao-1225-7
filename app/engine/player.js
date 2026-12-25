/* The player: conducts scenes, words, sound and controls. */
(LL=>{
const {el,on,clamp,ramp,lerp,store,mmss,esc}=LL; const $=s=>document.querySelector(s);
class Player{
  constructor(work){
    this.work=work; this.key=work.id+'.'; const P=this.prefs=Object.assign({rate:1,follow:'word',words:true,size:1,leading:1.62,calm:null,learn:false,vol:{}},store.get(this.key+'prefs',{}));
    this.mixer=new LL.Mixer(P.vol); this.clock=new LL.Clock(this.mixer); this.clock.setRate(P.rate); this.clock.onblocked=()=>this.sync();
    this.scenes=work.timing.scenes; let o=0; this.scenes.forEach((s,i)=>{s.i=i;s.off=o;o+=s.dur;s.M=new LL.Moments(s)}); this.total=o; this.idx=0; this.mode='story'; this.tim=0; this.ptr=[0,0];this.pt=[0,0]; this.fired=0; this.compiled=new Map();
    this.seen=new Set(store.get(this.key+'seen',[])); this.over=$('#over').getContext('2d'); this.letters=new LL.Lettering($('#letters'));
    const small=Math.min(screen.width,screen.height)<700; this.dprMax=small?2:1.75; this.q=1; this.easel=new LL.Easel($('#paint'),{max:small?1400:1920,force2d:/[?&]canvas2d/.test(location.search)});
    this.calm=P.calm==null?LL.reducedOS.matches:P.calm; on(LL.reducedOS,'change',()=>{if(this.prefs.calm==null)this.setCalm(LL.reducedOS.matches,true)});
    this.applyPrefs(); this.resize(); on(window,'resize',()=>this.resize()); new ResizeObserver(()=>this.resize()).observe($('#stage'));
    this.ui=new LL.Interface(this); this.letters.onblock=n=>{if(this.prefs.learn)this.ui.gloss(n)}; if(document.fonts)Promise.all([...document.fonts].map(f=>f.load().catch(()=>{}))).then(()=>LL.fx.forget()); this.frame=this.frame.bind(this); requestAnimationFrame(this.frame);
    on(document,'visibilitychange',()=>{ if(document.hidden){ this.save(); if(this.clock.playing) this.hiddenTimer=setInterval(()=>this.step(performance.now(),true),400) } else{ clearInterval(this.hiddenTimer);
      /* back from a call or a locked screen: the system may have stopped the sound */
      if(this.clock.playing){this.mixer.unlock();const a=this.mixer.voice;if(a.paused&&!a.ended)this.clock.go()} } }); on(window,'pagehide',()=>this.save());
  }
  applyPrefs(){const r=document.documentElement.style;r.setProperty('--size',this.prefs.size);r.setProperty('--leading',this.prefs.leading);document.body.classList.toggle('nowords',!this.prefs.words);document.body.classList.toggle('learn',!!this.prefs.learn);document.body.classList.toggle('calm',!!this.calm)}
  pref(k,v){this.prefs[k]=v;store.set(this.key+'prefs',this.prefs);this.applyPrefs();if(k==='rate')this.clock.setRate(v)}
  setCalm(v,auto){this.calm=v;if(!auto)this.pref('calm',v);else this.applyPrefs()}
  resize(){const r=$('#stage').getBoundingClientRect(); if(!r.width)return; this.cw=r.width;this.ch=r.height; const d=Math.min(devicePixelRatio||1,this.dprMax,2048/Math.max(r.width,1))*this.q; this.d=d; this.W=Math.round(r.width*d);this.H=Math.round(r.height*d); this.portrait=r.height>r.width*1.05; const c=this.over.canvas;c.width=this.W;c.height=this.H;
    const f=!this.portrait?1:clamp(1-292/this.ch,.5,.66); document.documentElement.style.setProperty('--art',f*100+'%'); this.vp={x:0,y:0,w:this.W,h:Math.round(this.H*f)}; document.body.classList.toggle('portrait',this.portrait)}
  /* ── scenes ── */
  get scene(){return this.scenes[this.idx]}
  comp(i){ const s=this.scenes[i]; if(!s)return null; let c=this.compiled.get(i); if(!c){c=this.work.scenes[s.id](s.M,this);c.text=LL.Lettering.compile(s.M,c.text||[]);c.cues=(c.cues||[]).map((q,k)=>Object.assign({key:s.id+k},q,{path:this.work.base+'audio/'+q.path}));c.sfx=(c.sfx||[]).map(q=>Object.assign({},q,{path:this.work.base+'audio/'+q.path})).sort((a,b)=>a.at-b.at);this.compiled.set(i,c)} return c}
  art(n){return this.work.base+'art/'+n}
  preload(i){ const c=this.comp(i); if(!c)return Promise.resolve(); const im=(c.pictures||[]).flatMap(n=>this.pic(n)); const p=im.map(x=>this.easel.load(x)); if(this.mixer.ctx){[...c.cues,...c.sfx].forEach(q=>this.mixer.load(q.path));(c.bedList||[]).forEach(b=>this.mixer.load(this.work.base+'audio/'+b))} return Promise.all(p) }
  /* a picture that has not been painted yet is stood in for by one that has: [name, camera, extra] */
  real(q){const w=this.work,s=w.have&&!w.have[q.img]&&w.standin&&w.standin[q.img];if(!s)return q;const z=q.cam?q.cam[2]:1;return Object.assign({},q,{img:s[0],cam:[this.portrait&&s[1][3]||s[1][0],s[1][1],s[1][2]*(1+(z-1)*.35)],patch:null,breathe:null,lamp:null,sway:0},s[2])}
  pic(n){const w=this.work;if(w.have&&!w.have[n]){const s=w.standin&&w.standin[n];if(!s)return[];n=s[0]}const m=this.work.maps[n];const a=[this.art(n+'.webp')];if(m)a.push(this.art(n+'.map.webp'));return a}
  voiceURL(i){return this.work.base+'audio/voice-'+this.scenes[i].id+'.mp3'}
  async go(i,t=0,play=this.clock.playing){
    i=clamp(i,0,this.scenes.length-1); this.idx=i; this.letters.clear(); this.last=null; this.fired=t; this.finished=false; this.after=0; this.clock.playing=play; const s=this.scene; this.seen.add(s.id);store.set(this.key+'seen',[...this.seen]); this.comp(i);
    const voice=this.clock.open(this.voiceURL(i),s.dur,clamp(t,0,s.dur-.05)); this.preload(i); this.sync(); this.ui.sceneChanged(); this.save();
    await voice; if(this.idx!==i)return; clearTimeout(this.ahead); this.ahead=setTimeout(()=>{this.preload(i+1);if(this.scenes[i+1])LL.blob(this.voiceURL(i+1)).catch(()=>{});this.trim()},1500);
  }
  trim(){const keep=new Set();for(const j of[this.idx,this.idx+1]){const c=this.compiled.get(j);if(c){[...c.cues,...c.sfx].forEach(q=>keep.add(q.path));(c.bedList||[]).forEach(b=>keep.add(this.work.base+'audio/'+b))}}this.mixer.drop(keep)}
  play(){this.mixer.unlock(); if(this.finished){this.go(0,0,true);return} this.closeObject(); this.clock.go(); this.preload(this.idx); this.sync()}
  pause(){this.clock.stop();this.save();this.sync()}
  toggle(){this.clock.playing?this.pause():this.play()}
  seek(t){t=clamp(t,0,this.scene.dur-.02);this.clock.seek(t);this.fired=t;this.letters.clear();this.finished=false;this.save();this.sync()}
  seekGlobal(g){g=clamp(g,0,this.total-.1);const i=this.scenes.findLastIndex(s=>s.off<=g);const t=g-this.scenes[i].off;i===this.idx?this.seek(t):this.go(i,t)}
  get global(){return this.scene.off+this.clock.t}
  sentence(d){ const its=this.scene.items.filter(i=>i.kind!=='hold'),t=this.clock.t; let k=-1;its.forEach((x,i)=>{if(t>=x.t0-.12)k=i});
    if(d<0){ if(k>=0&&t-its[k].t0>1.6)return this.seek(its[k].t0-.1); if(k>0)return this.seek(its[k-1].t0-.1); if(this.idx>0){const p=this.scenes[this.idx-1],l=p.items.filter(i=>i.kind!=='hold').pop();return this.go(this.idx-1,l?l.t0-.1:0)} return this.seek(0)}
    if(d===0)return this.seek(k>=0?its[k].t0-.1:0); if(k+1<its.length)return this.seek(its[k+1].t0-.1); if(this.idx<this.scenes.length-1)this.go(this.idx+1) }
  goSentence(id,play){const i=this.scenes.findIndex(s=>s.M.by[id]);if(i<0)return;const t=Math.max(0,this.scenes[i].M.s(id)-.1);if(play)this.mixer.unlock();i===this.idx?this.seek(t):this.go(i,t,play||this.clock.playing);if(play&&!this.clock.playing)this.play()}
  save(){if(this.started&&!this.finished)store.set(this.key+'pos',{s:this.scene.id,t:+this.clock.t.toFixed(2),m:this.mode,at:Date.now()})}
  sync(){document.body.classList.toggle('playing',this.clock.playing);if(this.clock.playing)document.body.classList.remove('back');this.ui&&this.ui.sync()}
  /* ── the frame ── */
  frame(now){ requestAnimationFrame(this.frame); if(document.hidden)return; this.step(now) }
  step(now,hidden){
    const dt=Math.min(.1,(now-(this.prev||now))/1000);this.prev=now; const t=this.clock.tick(now),s=this.scene,c=this.comp(this.idx),M=s.M; if(!this.calm)this.tim+=dt;
    if(this.clock.playing){
      for(const q of c.sfx)if(q.at>this.fired&&q.at<=t&&t-q.at<.6)this.mixer.hit(q.path,q); if(t>this.fired)this.fired=t;
      if(t>=s.dur-.04&&!this.finished){ if(this.idx<this.scenes.length-1){if(this.stopAfter){this.stopAfter=false;this.go(this.idx+1,0,false)}else this.go(this.idx+1,0,true)} else {this.finished=true;this.clock.stop();this.after=now;store.set(this.key+'pos',null);this.ui.ended();this.sync()} }
    }
    const obj=this.object, playing=this.clock.playing||this.finished; const beds={};
    if(this.started){const b=(obj&&obj.beds)?obj.beds:c.beds?c.beds(t):{};for(const k in b)beds[this.work.base+'audio/'+k]=b[k]}
    this.mixer.setBeds(beds,playing||!!obj); this.mixer.setCues(this.mode==='read'&&!this.clock.playing?[]:c.cues,t,this.clock.playing,this.clock.rate); this.mixer.setDuck(this.clock.playing&&M.speaking(t));
    if(now-(this.saved||0)>4000&&this.clock.playing){this.saved=now;this.save()}
    if(hidden)return;
    if(this.mode==='story'||this.mode==='audio'||obj){
      for(let i=0;i<2;i++)this.ptr[i]+=(this.pt[i]-this.ptr[i])*Math.min(1,dt*3);
      const e=this.env(t); this.views={}; this.over.setTransform(1,0,0,1,0,0);this.over.clearRect(0,0,this.W,this.H); let bg=[.07,.055,.045];
      const run=obj?{planes:o=>obj.draw(o,dt),over:o=>obj.over&&obj.over(o,dt),bg:obj.bg}:this.mode==='audio'?this.work.quiet(this,e):c; const g=typeof run.bg==='function'?run.bg(t):run.bg; if(g)bg=g;
      this.easel.begin(this.W,this.H,bg); this.bgcol=bg; let missing=false; const list=run.planes(e)||[]; for(let q of list){ if(!q)continue; if(q.sprite){this.easel.sprite(q);continue} q=this.real(q); const im=q.img; q.img=this.art(im+'.webp'); if(this.work.maps[im])q.map=this.art(im+'.map.webp'); if(q.patch&&q.patch.img)q.patch.img=this.art(q.patch.img+'.webp'); q.px=q.px||[this.vp.x,this.vp.y,this.vp.w,this.vp.h]; if(this.calm){q.par=[0,0];q.sway=0;q.breathe=null}
        const ent=this.easel.tex.get(q.img); if(ent&&ent.ok)this.views[im]={U:q.uv||LL.Easel.view(ent.w,ent.h,q.px[2],q.px[3],q.cam||[.5,.5,1]),px:q.px}; if(!this.easel.plane(q,this.tim))missing=true }
      $('#wait').classList.toggle('on',missing&&this.started&&(this.missFor=(this.missFor||0)+dt)>.7); if(!missing)this.missFor=0;
      if(run.over){this.over.save();run.over(e);this.over.restore()}
      /* chapters part and meet in the dark, never with a jolt */
      if(!obj&&this.mode==='story'&&this.clock.playing){const i=this.idx,d=this.scene.dur;LL.fx.wash(e,'#0b0908',Math.max(i>0?1-ramp(t,0,.95):0,i<this.scenes.length-1?ramp(t,d-.8,d-.04):0))}
      if(!obj&&this.mode==='story'&&this.started)this.letters.draw(c.text,t,this.prefs.follow);
      this.ui.hotspots(obj||this.mode!=='story'?[]:(c.hot||[]).filter(h=>t>=h.at&&t<(h.to||1e9)));
      this.easel.evict(this.dprMax>1.8?14:26); this.pace(dt);
    }
    this.ui.tick(t);
  }
  /* if the device struggles, paint slightly smaller rather than slower */
  pace(dt){ if(dt>0){this.avg=lerp(this.avg||.016,dt,.03); this.n=(this.n||0)+1; if(this.n>140&&this.avg>.034&&this.q>.55){this.q*=.82;this.n=0;this.resize()} } }
  env(t){ const v=this.vp,p=this; const par=(k=1)=>[this.ptr[0]*.011*k+Math.sin(this.tim*.21)*.0035*k,this.ptr[1]*.006*k+Math.cos(this.tim*.17)*.002*k];
    return{t,tim:this.tim,W:this.W,H:this.H,vp:v,d:this.d,portrait:this.portrait,calm:this.calm,ctx:this.over,easel:this.easel,ptr:this.ptr,par,player:p,finished:this.finished,after:this.finished?(performance.now()-this.after)/1000:0,
      px:(x,y,w,h)=>[v.x+x*v.w,v.y+y*v.h,w*v.w,h*v.h], uv2px:(im,u,w)=>{const q=this.views[im];return q?[q.px[0]+((u-q.U[0])/q.U[2]+.5)*q.px[2],q.px[1]+((w-q.U[1])/q.U[3]+.5)*q.px[3]]:null} } }
  /* ── object theatre ── */
  openObject(id){ const o=this.work.objects[id]; if(!o)return; this.mixer.unlock(); this.resume=this.clock.playing; this.pause(); this.object=Object.assign(Object.create(o),{st:{},born:performance.now()}); if(this.object.start)this.object.start(this); (o.pictures||[]).forEach(n=>this.pic(n).forEach(x=>this.easel.load(x))); document.body.classList.add('object'); this.ui.objectOpened(id,o) }
  closeObject(){ if(!this.object)return; this.object=null; document.body.classList.remove('object'); this.ui.objectClosed(); if(this.resume){this.resume=false;this.play()} }
  setMode(m){ if(m===this.mode)return; if(this.object){this.resume=false;this.closeObject()} this.mode=m; document.body.dataset.mode=m; this.letters.clear(); this.resize(); this.ui.modeChanged(m); this.sync() }
  /* the page was reloaded under the reader (a new version, or a phone short of memory): back to the same moment, waiting for one tap */
  back(at){ const i=this.scenes.findIndex(s=>s.id===at.s); if(this.started||i<0)return; this.started=true; document.body.classList.add('started'); this.go(i,at.t,false); if(at.m&&at.m!==this.mode)this.setMode(at.m); if(this.mode==='story'||this.mode==='audio'){document.querySelector('#back h2').textContent=this.scene.title;document.body.classList.add('back')} }
  begin(at){ this.ui.wake(); this.mixer.unlock(); this.started=true; document.body.classList.add('started'); if(at){const i=this.scenes.findIndex(s=>s.id===at.s);this.go(Math.max(0,i),at.t,true)}else this.go(0,0,true) }
}
LL.Player=Player;
/* ── shot helper used by scene scripts: cross-dissolves, ink reveals and cuts between paintings ── */
LL.shots=(e,list)=>{ const t=e.t,out=[]; let k=-1; list.forEach((s,i)=>{if(t>=s.at)k=i}); if(k<0)k=0;
  const mk=(s,a)=>{ const loc=t-s.at; const kc=e.portrait&&s.pcam?s.pcam:s.cam||[[0,[.5,.5,1.04]],[14,[.5,.5,1.12]]]; const cam=e.calm?kc[kc.length-1][1].slice():LL.keys(loc,kc); const q=Object.assign({cam,par:e.par(s.depth==null?1:s.depth),focus:.55,a},s.fx?s.fx(loc,t,e):{},{img:s.img}); if(s.px)q.px=s.px(e); for(const n of['sway','glow','breathe','dof','vig','grade','lamp','amb','fade','focus','patch','tint'])if(s[n]!=null&&q[n]==null)q[n]=typeof s[n]==='function'?s[n](loc,t,e):s[n]; if(e.portrait&&!s.px&&q.fade==null)q.fade=.16; return q };
  const s=list[k],x=s.x==null?1.4:s.x,p=x?ramp(t,s.at,s.at+x):1;
  if(k>0&&p<1){ out.push(mk(list[k-1],1)) } const q=mk(s,1); if(k>0||s.first){ if(s.trans==='ink'){q.ink=p} else q.a=(q.a==null?1:q.a)*p } out.push(q); return out };
})(LL);
