process.env.DT_EXPOSE_BATTLE='1';process.env.DT_TIMING_HOOKS='1';
const R='/home/claude/dt-battle-sim/';
const {startEngine}=await import(R+'sim/engine_host.mjs');const {buildMatch,installHook}=await import(R+'sim/scenario.mjs');const fs=await import('node:fs');
const J=f=>JSON.parse(fs.readFileSync(f)).side;const eng=await startEngine();installHook();let B=[];
globalThis.__dtBuffAdd=(w,e,b)=>{if(w.Time.Now<=40)B.push([e.UID,+b.id])};
for(const [ln,lf] of [['Grail',R+'teams-tw-field/light.json'],['noGrail','/tmp/r/light-ng.json']])for(const np of [1,0])for(const left of [1,0]){let p1=0,ta=0,n=40;for(let s=0;s<n;s++){B=[];const L=J(lf);if(!np)L.heroes.find(h=>h.hero==='athena').np={id:'star_crystal_greatsword'};const O=J(R+'teams-global/dark-global.json');
const [r]=await eng.run(buildMatch({tier:'30m',left:left?L:O,right:left?O:L}),[s],{maxFrames:2});const z=r.result.units.find(u=>u.hero===6703).uid;p1+=B.some(b=>b[0]===z&&b[1]===121);ta+=B.some(b=>b[0]===z&&b[1]===160393201)}
console.log(ln,'AthenaNP',np,left?'Light attacks':'Light defends','dragon +1 on Zeus',p1,'Zeus taunted',ta,'of',n)}
process.exit(0)
