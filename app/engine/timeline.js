/* Story time. Each scene has one narration recording; that recording *is* the clock.
   Scenes name moments ("start of sentence p1s3", "the word 'counted'"), never raw seconds,
   so replacing the narration re-times the pictures, music and light by itself. */
(LL=>{
class Moments{
  constructor(sc){this.sc=sc;this.by={};sc.items.forEach(i=>this.by[i.id]=i);this.dur=sc.dur}
  i(id){const x=this.by[id];if(!x)throw Error('no moment '+id+' in '+this.sc.id);return x}
  s(id,o=0){return this.i(id).t0+o} e(id,o=0){return this.i(id).t1+o}
  /* onset of a spoken word (nth occurrence) */
  w(id,word,o=0,n=0){const k=word.toLowerCase().replace(/[^a-z0-9$.']/g,''),m=this.i(id).w.filter(x=>x[2].toLowerCase().replace(/[^a-z0-9$.']/g,'').startsWith(k));if(!m[n])throw Error(`no word ${word} in ${id}`);return m[n][0]+o}
  speaking(t){for(const i of this.sc.items)if(i.kind!=='hold'&&t>i.t0-.25&&t<i.t1+.2)return true;return false}
  at(t){let r=null;for(const i of this.sc.items)if(i.kind!=='hold'&&t>=i.t0-.05)r=i;return r}
}
/* The clock follows the voice recording. If the recording cannot be loaded the story still runs, silently, on wall time. */
class Clock{
  constructor(mixer){this.m=mixer;this.a=mixer.voice;this.t=0;this.rate=1;this.playing=false;this.mute=true;this.dur=0;this.last=0;this.a.addEventListener('stalled',()=>{});}
  async open(url,dur,at){
    const tok=this.tok=(this.tok||0)+1; this.dur=dur;this.t=at;this.mute=true;this.a.pause(); this.waiting=true;
    try{const b=await LL.blob(url);if(tok!==this.tok)return;LL.forget(url);const u=URL.createObjectURL(b),old=this.url;this.url=u;
      await new Promise((y,n)=>{const ok=()=>{off();y()},no=()=>{off();n(Error('voice'))},off=()=>{this.a.removeEventListener('loadedmetadata',ok);this.a.removeEventListener('error',no)};this.a.addEventListener('loadedmetadata',ok);this.a.addEventListener('error',no);this.a.src=u;this.a.load()});
      if(old)URL.revokeObjectURL(old); if(tok!==this.tok)return; this.a.playbackRate=this.rate;this.a.preservesPitch=true;this.a.currentTime=this.t;this.mute=false}
    catch(e){if(tok!==this.tok)return;console.warn('narration unavailable, continuing silently',e.message)}
    this.waiting=false; if(this.playing)this.go();
  }
  go(){this.playing=true;this.last=performance.now();if(!this.mute&&!this.waiting){const p=this.a.play();if(p)p.catch(e=>{if(e.name==='NotAllowedError'){this.playing=false;this.onblocked&&this.onblocked()}})}}
  stop(){this.playing=false;this.a.pause()}
  seek(t){this.t=LL.clamp(t,0,this.dur);if(!this.mute&&!this.waiting)this.a.currentTime=Math.min(this.t,(this.a.duration||this.dur)-.02);this.last=performance.now()}
  setRate(r){this.rate=r;this.a.playbackRate=r}
  tick(now){
    const dt=Math.min(.5,(now-this.last)/1000);this.last=now; if(!this.playing||this.waiting)return this.t;
    if(this.mute)this.t+=dt*this.rate;
    else{const c=this.a.currentTime; if(this.a.ended)this.t=this.dur; else if(this.a.paused||this.a.readyState<3)this.t=c; else{this.t+=dt*this.rate;const d=c-this.t;this.t=Math.abs(d)>.12?c:this.t+d*.12}}
    this.t=Math.min(this.t,this.dur); return this.t;
  }
}
LL.Moments=Moments;LL.Clock=Clock;
})(LL);
