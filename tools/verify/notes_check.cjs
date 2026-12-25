// every margin note and glossary entry must point at words that really occur in the text
global.LL={works:{}};const fs=require('fs'),D=__dirname+'/../../app/works/magi/data/';for(const f of['timing','notes'])eval(fs.readFileSync(D+f+'.js','utf8'));
const W=LL.works.magi,S={};W.timing.scenes.forEach(s=>s.items.forEach(i=>i.w&&(S[i.id]=i.w.map(x=>x[2]).join(' '))));let bad=0;
for(const k in W.margins){if(!S[k]){bad++;console.log('missing',k)}else if(process.argv[2])console.log(W.margins[k][0].head,'→',S[k].slice(0,60))}
const n=s=>s.toLowerCase().replace(/’/g,"'").split(' ').map(w=>w.replace(/[^a-z0-9$.'-]/g,'').replace(/\.+$/,''));
for(const id in W.glossary){const g=W.glossary[id],k=g.match.split(' ');let hit=0;for(const s in S){if(g.in&&g.in!==s)continue;const p=n(S[s]);for(let i=0;i<p.length;i++)if(k.every((x,j)=>p[i+j]===x))hit++}if(!hit){bad++;console.log('no match',id)}}
console.log(bad?'FAILED':`notes ok: ${Object.keys(W.margins).length} margins, ${Object.keys(W.glossary).length} glossary entries`);
