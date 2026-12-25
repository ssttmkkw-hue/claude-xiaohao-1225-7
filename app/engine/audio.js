/* The mixer. Voice is an <audio> element (pitch-preserving speed control, exact seeking); everything else is Web Audio.
   Beds and music are *reconciled* with story time every frame, so pausing or seeking always lands on the right sound. */
(LL=>{
const SILENT='data:audio/wav;base64,UklGRnQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YVAAAACAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgA==';
class Mixer{
  constructor(vol){ this.vol=Object.assign({voice:1,music:.85,ambience:.85,effects:.9},vol); this.buf=new Map(); this.beds=new Map(); this.cues=new Map(); this.voice=new Audio(); this.voice.preload='auto'; this.voice.preservesPitch=true; this.duck=1; }
  /* browsers only allow sound after a touch; call this from one */
  unlock(){
    if(!this.ctx){ const C=window.AudioContext||window.webkitAudioContext; if(!C)return;
      const c=this.ctx=new C(); this.out=c.createDynamicsCompressor(); this.out.threshold.value=-8;this.out.ratio.value=3;this.out.attack.value=.01;this.out.release.value=.3; this.out.connect(c.destination);
      this.bus={}; for(const k of['voice','music','ambience','effects']){this.bus[k]=c.createGain();this.bus[k].gain.value=this.vol[k];this.bus[k].connect(this.out)}
      this.duckNode=c.createGain(); this.duckNode.connect(this.bus.music); this.ambDuck=c.createGain(); this.ambDuck.connect(this.bus.ambience);
      try{ c.createMediaElementSource(this.voice).connect(this.bus.voice); this.wired=true }catch{} }
    if(this.ctx.state!=='running')this.ctx.resume().catch(()=>{});
    /* iPhones: be heard with the ringer switched off, as an audiobook should; and start the voice element inside the touch itself, because the recording arrives a moment later */
    try{if(navigator.audioSession)navigator.audioSession.type='playback'}catch{}
    if(!this.primed){this.primed=true;const v=this.voice;if(!v.src){v.src=SILENT;const p=v.play();if(p)p.catch(()=>{})}}
  }
  setVolume(k,v){this.vol[k]=v; if(this.bus)this.bus[k].gain.setTargetAtTime(v,this.ctx.currentTime,.05); if(k==='voice'&&!this.wired)this.voice.volume=v}
  async load(path){ if(!this.ctx)return null; if(!this.buf.has(path)){const p=LL.blob(path).then(b=>b.arrayBuffer()).then(a=>new Promise((y,n)=>this.ctx.decodeAudioData(a,y,n))).then(b=>{LL.forget(path);p.ready=b;return b}).catch(e=>{console.warn('sound unavailable',path);this.buf.delete(path);return null});this.buf.set(path,p)} return this.buf.get(path) }
  ready(path){const p=this.buf.get(path);if(!p){this.load(path);return null}return p.ready||null}
  drop(keep){for(const k of[...this.buf.keys()])if(!keep.has(k)&&!this.beds.has(k)&&!this.cues.has(k))this.buf.delete(k)}
  /* ambience: {path: level 0..1}. Long loops overlap themselves so there is never a seam. */
  setBeds(want,playing){
    if(!this.ctx)return; const c=this.ctx,now=c.currentTime;
    for(const k in want)if(want[k]>.002&&!this.beds.has(k)&&this.ready(k)){const g=c.createGain();g.gain.value=0;g.connect(this.ambDuck);this.beds.set(k,{g,next:0,lv:-1,src:[]})}
    for(const[k,b]of this.beds){
      const lv=playing?(want[k]||0):0; if(Math.abs(lv-b.lv)>.004){b.g.gain.setTargetAtTime(lv,now,playing?.35:.18);b.lv=lv}
      const bf=this.ready(k);
      if(lv>0&&bf&&now>b.next-.6){const x=Math.min(2.5,bf.duration/4),st=Math.max(now+.02,b.next),s=c.createBufferSource(),e=c.createGain(),off=b.next?0:LL.hash(k.length+now)*bf.duration*.5,d=bf.duration-off;s.buffer=bf;s.connect(e);e.connect(b.g);e.gain.setValueAtTime(0,st);e.gain.linearRampToValueAtTime(1,st+x);e.gain.setValueAtTime(1,st+d-x);e.gain.linearRampToValueAtTime(0,st+d);s.start(st,off);b.next=st+d-x;b.src.push(s);s.onended=()=>{b.src=b.src.filter(z=>z!==s)}}
      if(lv===0){b.idle=b.idle||now;if(now-b.idle>4){b.src.forEach(s=>{try{s.stop()}catch{}});b.g.disconnect();this.beds.delete(k)}}else b.idle=0;
    }
  }
  /* music cues: [{path, at, len, gain, fade}] in scene seconds */
  setCues(list,t,playing,rate){
    if(!this.ctx)return; const c=this.ctx,live=new Set();
    for(const q of list){
      const id=q.key; const on=playing&&t>=q.at&&t<q.at+q.len; if(!on)continue; live.add(id); let e=this.cues.get(id); const bf=this.ready(q.path); if(!bf)continue;
      if(!e){const off=t-q.at; if(off>bf.duration-.3)continue; const s=c.createBufferSource(),g=c.createGain();s.buffer=bf;s.connect(g);g.connect(q.duck===false?this.bus.music:this.duckNode);const n=c.currentTime;g.gain.setValueAtTime(0,n);g.gain.linearRampToValueAtTime(q.gain==null?1:q.gain,n+(off>.3?.8:.02));s.start(n,Math.max(0,off));e={s,g,start:n-off};this.cues.set(id,e)}
      else if(rate===1&&Math.abs((c.currentTime-e.start)-(t-q.at))>.45){this.stopCue(id,.15)}
    }
    for(const id of[...this.cues.keys()])if(!live.has(id)){const q=list.find(x=>x.key===id);this.stopCue(id,playing?(q&&q.fade)||1.2:.25)}
  }
  stopCue(id,f){const e=this.cues.get(id);if(!e)return;const n=this.ctx.currentTime;e.g.gain.cancelScheduledValues(n);e.g.gain.setTargetAtTime(0,n,f/3);try{e.s.stop(n+f*1.6)}catch{};this.cues.delete(id)}
  setDuck(speaking){if(!this.ctx)return;const d=speaking?.30:1,a=speaking?.55:1;if(d!==this.duck){this.duck=d;const n=this.ctx.currentTime;this.duckNode.gain.setTargetAtTime(d,n,speaking?.22:.7);this.ambDuck.gain.setTargetAtTime(a,n,speaking?.22:.7)}}
  /* a single sound, optionally placed left/right */
  hit(path,{gain=1,pan=0,rate=1,when=0,bus='effects'}={}){
    if(!this.ctx||this.ctx.state!=='running')return; const p=this.buf.get(path); const go=b=>{if(!b)return;const c=this.ctx,s=c.createBufferSource(),g=c.createGain();s.buffer=b;s.playbackRate.value=rate;g.gain.value=gain;s.connect(g);if(c.createStereoPanner){const q=c.createStereoPanner();q.pan.value=LL.clamp(pan,-1,1);g.connect(q);q.connect(this.bus[bus])}else g.connect(this.bus[bus]);s.start(c.currentTime+when)};
    p&&p.ready?go(p.ready):this.load(path).then(go);
  }
  quiet(){this.setBeds({},false);for(const id of[...this.cues.keys()])this.stopCue(id,.25)}
}
LL.Mixer=Mixer;
})(LL);
