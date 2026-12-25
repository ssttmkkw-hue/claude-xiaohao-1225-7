/* The quiet interface: transport, panels, reading room, marginalia. */
(LL=>{
const {el,on,clamp,store,mmss,esc}=LL; const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
class Interface{
  constructor(p){ this.p=p;this.w=p.work; this.hots=new Map(); this.build(); this.bind(); this.wake() }
  build(){
    const p=this.p,w=this.w; $('#ticks').innerHTML=p.scenes.slice(1).map(s=>`<i style="left:${s.off/p.total*100}%"></i>`).join('');
    $('#scenelist').innerHTML=p.scenes.map((s,i)=>`<li><button data-i="${i}"><b>${s.num||'·'}</b><span>${esc(s.title)}</span><em>${mmss(s.dur)}</em></button></li>`).join('');
    /* reading room */
    let h='',para=null; for(const s of p.scenes){ if(!s.num)continue; h+=`<section class="chap" id="read-${s.id}"><h2><span>${s.num}</span>${esc(s.title)}</h2>`; let first=true;
      const ps=[];for(const i of s.items){if(i.kind!=='sent')continue;if(!ps.length||ps[ps.length-1].id!==i.para)ps.push({id:i.para,s:[]});ps[ps.length-1].s.push(i)}
      for(const q of ps){h+=`<p class="${first?'first':''}${q.id===para?' cont':''}" data-p="${q.id}">`+q.s.map(i=>`<span class="s" data-s="${i.id}">${LL.Lettering.sentenceHTML(i)}</span>`).join(' ')+this.marginFor(q.s)+'</p>';para=q.id;first=false} h+='</section>'}
    $('#pages').innerHTML=h; this.gloss($('#pages')); this.rs=new Map($$('#pages .s').map(n=>[n.dataset.s,n]));
    /* notes used on stage as well */
    $('#rate').innerHTML=[.7,.8,.9,1,1.2,1.5].map(r=>`<button data-r="${r}">${r}×</button>`).join('');
  }
  marginFor(ss){return ss.map(i=>(this.w.margins[i.id]||[]).map(m=>`<button class="mark" aria-expanded="false" aria-label="Margin note: ${esc(m.head)}">❧</button><aside class="note"><b>${esc(m.head)}</b> ${esc(m.text)}</aside>`).join('')).join('')}
  /* find glossary phrases inside sentences and mark them */
  gloss(root){ const G=this.w.glossary; for(const s of root.querySelectorAll('.s')){const ws=[...s.querySelectorAll('.w')];const plain=ws.map(w=>w.textContent.toLowerCase().replace(/[^a-z0-9$.'’-]/g,'').replace(/’/g,"'").replace(/[.]+$/,''));
      for(const id in G){const g=G[id]; if(g.in&&g.in!==s.dataset.s)continue; const k=g.match.split(' ');for(let i=0;i+k.length<=plain.length;i++)if(k.every((x,j)=>plain[i+j]===x||plain[i+j]==='"'+x)){for(let j=0;j<k.length;j++){ws[i+j].dataset.g=id;ws[i+j].classList.add('g')}break}}}}
  bind(){
    const p=this.p,T=this; const click=(s,f)=>{const n=$(s);n&&on(n,'click',f)};
    /* entering the book fills the screen, and a phone is kept upright. Both must be asked for inside the reader's own tap,
       the lock only after the screen is filled; where either is refused (iPhone, some in-app browsers) the page simply stays as it is */
    const D=document,R=D.documentElement,can=()=>D.fullscreenEnabled||D.webkitFullscreenEnabled,isFull=()=>D.fullscreenElement||D.webkitFullscreenElement,phone=matchMedia('(pointer:coarse)').matches&&Math.min(screen.width,screen.height)<700;
    const fill=async()=>{if(!can()||isFull())return;try{await(R.requestFullscreen?R.requestFullscreen({navigationUI:'hide'}):R.webkitRequestFullscreen())}catch{return}if(phone)try{await screen.orientation.lock('portrait')}catch{}};
    const leave=()=>D.exitFullscreen?D.exitFullscreen():D.webkitExitFullscreen(); const later=()=>{p.resize();setTimeout(()=>p.resize(),350)}; for(const n of['fullscreenchange','webkitfullscreenchange'])on(D,n,later); on(window,'orientationchange',later);
    click('#open',()=>{p.begin();fill()}); click('#resume',()=>{const s=store.get(p.key+'pos');p.begin(s);fill()}); 
    click('#goon',()=>{p.sentence(0);p.play();fill()}); on($('#bar'),'click',()=>document.body.classList.remove('back')); on($('#bar'),'pointerdown',()=>T.wake()); click('#over-again',()=>{p.go(0,0,true);p.mixer.unlock();fill()});
    click('#play',()=>p.toggle()); click('#prev',()=>p.go(p.idx-(p.clock.t<4?1:0))); click('#next',()=>p.go(p.idx+1)); click('#sprev',()=>p.sentence(-1)); click('#snext',()=>p.sentence(1));
    $$('[data-panel]').forEach(b=>on(b,'click',()=>T.panel(b.dataset.panel,b))); $$('.panel .x').forEach(b=>on(b,'click',()=>T.panel(null)));
    $$('[data-mode-go]').forEach(b=>on(b,'click',()=>{T.panel(null);if(!p.started&&b.dataset.modeGo!=='story'){if(b.dataset.modeGo==='audio')p.begin();else{p.started=true;document.body.classList.add('started');p.go(0,0,false)}fill()}p.mixer.unlock();p.setMode(b.dataset.modeGo);if(b.dataset.modeGo==='story'&&!p.started)p.begin()}));
    on($('#scenelist'),'click',e=>{const b=e.target.closest('button');if(!b)return;T.panel(null);if(!p.started){p.started=true;document.body.classList.add('started')}p.mixer.unlock();p.go(+b.dataset.i,0,true)});
    /* seek bar */
    const sk=$('#seek'); on(sk,'input',()=>{T.drag=true;$('#now').textContent=mmss(sk.value/1000*p.total);const g=sk.value/1000*p.total,s=p.scenes.findLast(s=>s.off<=g);$('#where').textContent=(s.num?s.num+' · ':'')+s.title}); on(sk,'change',()=>{T.drag=false;p.seekGlobal(sk.value/1000*p.total);T.sceneChanged()});
    on($('#rate'),'click',e=>{const b=e.target.closest('button');if(b){p.pref('rate',+b.dataset.r);T.sync()}});
    const lrn=$('#opt-learn');lrn.checked=!!p.prefs.learn;on(lrn,'change',()=>p.pref('learn',lrn.checked));
    click('#full',()=>isFull()?leave():fill()); if(!can())$('#full').hidden=true;
    /* words: meanings and saving */
    const word=e=>{const g=e.target.closest('.g'); if(g&&p.prefs.learn){e.stopPropagation();T.define(g.dataset.g,g);return true}};
    on($('#pages'),'click',e=>{ const m=e.target.closest('.mark');if(m){const o=m.getAttribute('aria-expanded')!=='true';m.setAttribute('aria-expanded',o);m.nextElementSibling.classList.toggle('open',o);return} if(word(e))return; if(e.target.closest('.note'))return; const s=e.target.closest('.s');if(s&&!String(getSelection()))p.goSentence(s.dataset.s,p.clock.playing)});
    on($('#pages'),'dblclick',e=>{const s=e.target.closest('.s');if(s)p.goSentence(s.dataset.s,true)});
    on($('#readvoice'),'click',()=>p.toggle()); on($('#para-again'),'click',()=>{const it=p.scene.M.at(p.clock.t)||p.scene.items.find(i=>i.kind==='sent');if(it&&it.para){const f=p.scene.items.find(i=>i.para===it.para);p.goSentence(f.id,true)}});
    on($('#gloss'),'click',e=>{if(e.target.closest('.x'))$('#gloss').classList.remove('on')});
    click('#object .x',()=>p.closeObject()); click('#object-hear',()=>{const o=p.object;if(o&&o.passage){p.resume=false;p.closeObject();p.goSentence(o.passage[0],true)}});
    click('#stay',()=>document.body.classList.remove('epilogue')); click('#again-story',()=>{document.body.classList.remove('epilogue');p.go(0,0,true);p.finished=false}); 
    /* pointer: depth, waking the controls, object handling */
    const st=$('#stage'); const pos=e=>{const r=st.getBoundingClientRect();return[(e.clientX-r.left)*p.d,(e.clientY-r.top)*p.d]};
    on(window,'pointermove',e=>{if(e.pointerType==='mouse'){p.pt=[(e.clientX/innerWidth-.5)*2,(e.clientY/innerHeight-.5)*2]}T.wake();if(p.object&&p.object.move){const[x,y]=pos(e);p.object.move(p.env(p.clock.t),x,y,T.held)}},{passive:true});
    on(st,'pointerdown',e=>{if(p.object){T.held=true;try{st.setPointerCapture(e.pointerId)}catch{};const[x,y]=pos(e);p.object.down&&p.object.down(p.env(p.clock.t),x,y)}}); const up=e=>{if(T.held){T.held=false;if(p.object&&p.object.up){const[x,y]=pos(e);p.object.up(p.env(p.clock.t),x,y)}}};on(st,'pointerup',up);on(st,'pointercancel',up);
    on(st,'click',e=>{if(p.object||e.target.closest('button,.g'))return;const c=p.comp(p.idx);if(c.touch&&p.started&&p.mode==='story'){const[x,y]=pos(e);if(c.touch(p.env(p.clock.t),x,y))return}document.body.classList.contains('awake')&&T.idleAt-performance.now()<3000?T.sleep():T.wake(true)});
    on(document,'keydown',e=>{ const g=e.target; if(e.ctrlKey||e.metaKey||e.altKey)return; const typing=/INPUT|SELECT/.test(g.tagName)&&g.type!=='range'; T.wake(); if(e.key==='Escape'){if($('#gloss.on'))$('#gloss').classList.remove('on');else if(T.open)T.panel(null);else if(p.object)p.closeObject();return} if(typing)return;
      const btn=g.tagName==='BUTTON'||g.type==='checkbox'; if((e.key===' '&&!btn)||e.key==='k'){e.preventDefault();if(!p.started){p.begin();fill()}else p.toggle()} if(g.type==='range')return; if(!p.started)return;
      if(e.key==='ArrowRight'&&!e.shiftKey)p.sentence(1);else if(e.key==='ArrowLeft'&&!e.shiftKey)p.sentence(-1);else if((e.key==='ArrowRight'&&e.shiftKey)||(e.key==='PageDown'&&p.mode!=='read'))p.go(p.idx+1);else if((e.key==='ArrowLeft'&&e.shiftKey)||(e.key==='PageUp'&&p.mode!=='read'))p.go(p.idx-1);else if(e.key==='r')p.sentence(0);else if(e.key==='f')$('#full').click();else if(e.key==='m'){const v=p.mixer.vol,o=T.mutedVol;if(o){for(const k in o)p.mixer.setVolume(k,o[k]);T.mutedVol=null}else{T.mutedVol=Object.assign({},v);for(const k in v)p.mixer.setVolume(k,0)}} });
    if('mediaSession'in navigator){try{navigator.mediaSession.metadata=new MediaMetadata({title:this.w.title,artist:this.w.author,album:'Living Literature'});const m=navigator.mediaSession;m.setActionHandler('play',()=>p.play());m.setActionHandler('pause',()=>p.pause());m.setActionHandler('previoustrack',()=>p.sentence(-1));m.setActionHandler('nexttrack',()=>p.sentence(1))}catch{}}
    const pos0=store.get(p.key+'pos'),fresh=x=>x&&x.s&&x.s!=='book'&&Date.now()-x.at<18e5; if(fresh(pos0))setTimeout(()=>p.back(pos0)); 
    /* where the host can hand a page's state to its next version, use that too */
    const hot=window.claude&&window.claude.hot; if(hot)try{hot.snapshot&&hot.snapshot(()=>p.started&&!p.finished?{s:p.scene.id,t:p.clock.t,m:p.mode,at:Date.now()}:{}); const h=d=>{if(fresh(d))p.back(d)}; hot.ready?hot.ready(h):h(hot.data)}catch{}
    if(pos0&&p.scenes.some(s=>s.id===pos0.s)&&(pos0.s!=='book')){const s=p.scenes.find(s=>s.id===pos0.s);$('#resume').hidden=false;$('#resume em').textContent=s.title}
  }
  wake(){document.body.classList.add('awake');this.idleAt=performance.now()+3400}
  sleep(){if(!this.open&&this.p.clock.playing)document.body.classList.remove('awake')}
  panel(id,btn){ $$('.panel').forEach(n=>n.classList.toggle('on',n.id===id&&!n.classList.contains('on'))); this.open=$('.panel.on')?id:null; $$('[data-panel]').forEach(b=>b.setAttribute('aria-expanded',this.open===b.dataset.panel)); if(id==='scenes'&&this.open){const c=$('#scenelist .cur');c&&c.scrollIntoView({block:'center'})} if(!this.open&&btn)btn.focus() ; if(id==='settings')this.sync()}
  sync(){ const p=this.p,pl=p.clock.playing; for(const s of['#play','#readvoice']){const b=$(s);b.classList.toggle('is-playing',pl);b.setAttribute('aria-label',pl?'Pause':'Play')} $('#readvoice span').textContent=pl?'Pause the voice':'Read to me'; $$('#rate button').forEach(b=>b.classList.toggle('cur',+b.dataset.r===p.prefs.rate)); $$('[data-mode-go]').forEach(b=>b.classList.toggle('cur',b.dataset.modeGo===p.mode)) }
  sceneChanged(){ const p=this.p,s=p.scene; if(p.started)$('#where').textContent=(s.num?s.num+' · ':'')+s.title; $$('#scenelist button').forEach((b,i)=>b.classList.toggle('cur',i===p.idx)); $('#scenelist .cur')?.setAttribute('aria-current','true'); this.lastS=null }
  tick(t){ const p=this.p; if(!this.drag){const g=p.global;const k=Math.round(g*4);if(k!==this.k){this.k=k;$('#seek').value=g/p.total*1000;$('#seek').style.setProperty('--v',g/p.total*100+'%');$('#now').textContent=mmss(g);$('#left').textContent='−'+mmss((p.total-g)/p.clock.rate)}}
    if(performance.now()>this.idleAt)this.sleep();
    if(p.mode==='read'||p.mode==='audio'){ const it=p.scene.M.at(t); if(it&&it.id!==this.lastS){ this.lastS=it.id; if(p.mode==='read'){$$('#pages .s.cur').forEach(n=>n.classList.remove('cur'));const n=this.rs.get(it.id);if(n){n.classList.add('cur');if(p.clock.playing){const r=n.getBoundingClientRect(),h=innerHeight;if(r.top<h*.18||r.bottom>h*.72)n.scrollIntoView({block:'center',behavior:p.calm?'auto':'smooth'})}}} else {const a=$('#aline');a.classList.remove('in');clearTimeout(this.at);this.at=setTimeout(()=>{a.innerHTML=LL.Lettering.sentenceHTML(it);a.classList.add('in')},260)} } }
  }
  modeChanged(m){ const p=this.p; this.lastS=null; if(m==='read'){this.tick(p.clock.t);requestAnimationFrame(()=>{const it=p.scene.M.at(p.clock.t);const n=it&&this.rs.get(it.id);(n||$('#read-'+p.scene.id))?.scrollIntoView({block:n?'center':'start'})})} $('#aline').innerHTML=''; this.sceneChanged() }
  /* hot spots live in picture space and follow the camera */
  hotspots(list){ const p=this.p,live=new Set(); for(const h of list){ const id=h.id||h.obj+h.at; live.add(id); let b=this.hots.get(id); if(!b){b=el('button','hot',`<i></i><span>${esc(h.label)}</span>`,{'aria-label':h.label});on(b,'click',e=>{e.stopPropagation();h.act?h.act(p):p.openObject(h.obj)});$('#hot').append(b);this.hots.set(id,b)}
      let q=null; if(h.uv){const v=p.views[h.img];if(v)q=[v.px[0]+((h.uv[0]-v.U[0])/v.U[2]+.5)*v.px[2],v.px[1]+((h.uv[1]-v.U[1])/v.U[3]+.5)*v.px[3]]} else q=[p.vp.x+h.xy[0]*p.vp.w,p.vp.y+h.xy[1]*p.vp.h]; const ok=q&&q[0]>8&&q[0]<p.W-8&&q[1]>8&&q[1]<p.H-8; b.style.display=ok?'':'none'; if(ok)b.style.transform=`translate(${(q[0]/p.d).toFixed(1)}px,${(q[1]/p.d).toFixed(1)}px)` }
    for(const[id,b]of this.hots)if(!live.has(id)){b.remove();this.hots.delete(id)} }
  objectOpened(id,o){ const d=$('#object'),M=this.p; const pas=(o.passage||[]).map(i=>{for(const s of M.scenes)if(s.M.by[i])return LL.Lettering.sentenceHTML(s.M.by[i])}).join(' '); d.querySelector('h3').textContent=o.title; d.querySelector('blockquote').innerHTML=pas; d.querySelector('.hint').textContent=o.hint||''; d.querySelector('.note').innerHTML=o.note?`<b>Marginal note</b> ${esc(o.note)}`:''; $('#object-hear').hidden=!(o.passage||[]).length; d.querySelector('.x').focus({preventScroll:true}) }
  objectClosed(){}
  define(id,at){ const g=this.w.glossary[id],d=$('#gloss'); d.innerHTML=`<button class="x" aria-label="Close">×</button><h4>${esc(g.word||g.match)}</h4>${g.kind?`<i>${esc(g.kind)}</i>`:''}<p>${esc(g.mean)}</p>${g.here?`<p class="here">${esc(g.here)}</p>`:''}`; d.classList.add('on') }
  ended(){ this.sceneChanged(); clearTimeout(this.ep); this.ep=setTimeout(()=>{if(this.p.finished)document.body.classList.add('epilogue')},16000) }
}
LL.Interface=Interface;
})(LL);
