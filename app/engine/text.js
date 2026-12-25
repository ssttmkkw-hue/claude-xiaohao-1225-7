/* Words on the stage. A "block" is one or more sentences set together in a chosen manner; the words ink in as they are spoken. */
(LL=>{
class Lettering{
  constructor(host){this.host=host;this.live=new Map();this.follow='word'}
  clear(){this.live.forEach(b=>b.el.remove());this.live.clear()}
  /* blocks: [{ids, cls, lead, tail, html?}] built once per scene */
  static compile(M,defs){
    const out=[]; for(const d of defs){const ids=d.ids||expand(M,d.from,d.to||d.from); const a=M.s(ids[0]),b=M.e(ids[ids.length-1]); out.push(Object.assign({},d,{ids,key:ids.join('_')+(d.cls||''),a:a-(d.lead==null?.35:d.lead),b:b+(d.tail==null?1.1:d.tail),items:ids.map(i=>M.i(i))}));const q=out[out.length-1];q.whole=/(^| )c( |$)/.test(q.cls||'');if(q.items.reduce((n,i)=>n+i.w.reduce((m,w)=>m+w[2].length+1,0),0)>(/big/.test(q.cls)?85:135))q.cls=((q.cls||'')+' long').trim()}
    out.sort((x,y)=>x.a-y.a); for(let i=0;i<out.length-1;i++)if(!out[i].overlap&&out[i].b>out[i+1].a-.15)out[i].b=out[i+1].a-.15; return out;
  }
  static sentenceHTML(it,from=0,to=1e9){return it.w.slice(from,to).map((w,i)=>`<span class="w" data-i="${i+from}">${esc(w[2])}</span>`+(w[3]?' ':'')).join('')}
  draw(blocks,t,follow){
    for(const b of blocks){
      const on=t>=b.a&&t<b.b; let L=this.live.get(b.key);
      if(on&&!L){const e=LL.el('div','block '+(b.cls||''),b.html?b.html(b,Lettering):b.items.map(i=>`<span class="s" data-s="${i.id}">${Lettering.sentenceHTML(i)}</span>`).join(' ')); if(b.speaker)e.dataset.speaker=b.speaker; this.host.append(e); if(this.onblock)this.onblock(e); L={el:e,ws:[...e.querySelectorAll('.s')].map(s=>({n:s,w:[...s.querySelectorAll('.w')]})),st:[]}; this.live.set(b.key,L); if(b.mount)b.mount(e,b); e.offsetWidth; e.classList.add('in')}
      if(L&&on){ if(L.out){L.out=false;L.el.classList.remove('out')} b.items.forEach((it,k)=>{const s=L.ws[k];if(!s)return;const seen=t>=(b.whole?b.items[0]:it).t0-(b.lead==null?.35:b.lead);if(s.seen!==seen){s.seen=seen;s.n.classList.toggle('seen',seen)}
          let n=0;if(follow==='off'||t>it.t1)n=1e9;else if(follow==='sentence')n=t>=it.t0-.05?1e9:0;else while(n<it.w.length&&it.w[n][0]<=t+.06)n++; if(s.k!==n){s.k=n;for(const w of s.w){const lit=+w.dataset.i<n;if(w._l!==lit){w._l=lit;w.classList.toggle('lit',lit)}}}}); if(b.update)b.update(L.el,t,b) }
      if(!on&&L&&!L.out){L.out=true;L.el.classList.add('out');L.el.classList.remove('in');const el=L.el;L.kill=setTimeout(()=>{if(L.out){el.remove();if(this.live.get(b.key)===L)this.live.delete(b.key)}},700)}
      if(on&&L&&!L.el.isConnected){this.live.delete(b.key)}
      if(on&&L&&!L.el.classList.contains('in'))L.el.classList.add('in');
    }
  }
}
const esc=s=>s.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
function expand(M,a,b){const s=M.sc.items.filter(i=>i.kind!=='hold').map(i=>i.id),i=s.indexOf(a),j=s.indexOf(b);if(i<0||j<i)throw Error('bad block '+a+'–'+b);return s.slice(i,j+1)}
LL.Lettering=Lettering;LL.esc=esc;
})(LL);
