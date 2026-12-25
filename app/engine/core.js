/* Living Literature engine — core helpers. Nothing in /engine knows which story it is telling. */
window.LL = { works:{}, embedded:null };
(LL => {
  const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x, lerp=(a,b,k)=>a+(b-a)*k;
  const ease=k=>{k=clamp(k);return k*k*(3-2*k)}, easeOut=k=>1-Math.pow(1-clamp(k),3), easeIn=k=>Math.pow(clamp(k),2.4);
  /* progress of t through [a,b], eased */
  const ramp=(t,a,b,e=ease)=>e((t-a)/Math.max(1e-4,b-a));
  /* rises over [a,a+i], falls over [b-o,b] */
  const pulse=(t,a,b,i=.8,o=.8)=>Math.min(ramp(t,a,a+i),1-ramp(t,b-o,b));
  /* seeded randomness: the same story time always gives the same picture */
  const hash=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
  const noise=(x,s=0)=>{const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return lerp(hash(i+s*57),hash(i+1+s*57),u)};
  /* keyframes: [[t,v],[t,v]…], v number or array */
  const keys=(t,ks)=>{
    if(t<=ks[0][0])return ks[0][1];
    for(let i=1;i<ks.length;i++) if(t<ks[i][0]){const [a,x]=ks[i-1],[b,y]=ks[i],k=ease((t-a)/(b-a));return Array.isArray(x)?x.map((v,n)=>lerp(v,y[n],k)):lerp(x,y,k)}
    return ks[ks.length-1][1];
  };
  /* assets come from files beside the page, or from an embedded table in the single-file edition */
  const blobs=new Map();
  const b64=(s,type)=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new Blob([u],{type})};
  function blob(path,tries=3){
    if(blobs.has(path))return blobs.get(path);
    const p=(async()=>{
      const e=LL.embedded&&LL.embedded(path); if(e)return b64(e[1],e[0]);
      for(let i=0;;i++){
        try{const r=await fetch(path);if(!r.ok)throw Error(r.status+' '+path);return await r.blob()}
        catch(err){if(i>=tries-1)throw err;await new Promise(r=>setTimeout(r,500*2**i))}
      }})();
    blobs.set(path,p); p.catch(()=>blobs.delete(path)); return p;
  }
  const forget=path=>blobs.delete(path);
  const store={
    get(k,d){try{const v=localStorage.getItem('ll.'+k);return v==null?d:JSON.parse(v)}catch{return d}},
    set(k,v){try{localStorage.setItem('ll.'+k,JSON.stringify(v))}catch{}}
  };
  const el=(tag,cls,html,attrs)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(html!=null)e.innerHTML=html;for(const k in attrs||{})e.setAttribute(k,attrs[k]);return e};
  const on=(o,ev,f,opt)=>{o.addEventListener(ev,f,opt);return()=>o.removeEventListener(ev,f,opt)};
  const mmss=s=>{s=Math.max(0,Math.floor(s));return Math.floor(s/60)+':'+String(s%60).padStart(2,'0')};
  const reducedOS=matchMedia('(prefers-reduced-motion: reduce)');
  Object.assign(LL,{clamp,lerp,ease,easeOut,easeIn,ramp,pulse,hash,noise,keys,blob,forget,store,el,on,mmss,reducedOS});
})(LL);
