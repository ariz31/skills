#!/usr/bin/env node
// Trusted-artifact controller checks; VM is NOT a security boundary.
const { readFileSync } = require('node:fs');
const { createHash } = require('node:crypto');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const usage = 'Usage: node verify_walkthrough_template.js <trusted-viewer.html>';
const args = process.argv.slice(2);
if (args.length === 1 && ['--help', '-h'].includes(args[0])) {
  console.log(usage + '\nRun deterministic controller and performance cases against a trusted local HTML file.\n' +
    'Exit 0: all controller checks passed; 1: missing/invalid evidence or failed checks; 2: invalid invocation.\n' +
    'Mock checks do not certify real browser rendering, event wiring, or hardware input.');
  process.exit(0);
}
if (args.length !== 1 || args[0].startsWith('-')) {
  console.error(usage);
  process.exit(2);
}
const path = args[0];
let bytes;
try {
  bytes = readFileSync(path);
} catch (error) {
  console.error('Cannot read trusted viewer: ' + (error.code || error.message));
  process.exit(1);
}
const html = bytes.toString('utf8');
const scripts = [...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script\s*>/gi)]
  .filter(m => /\bid\s*=\s*["']walkthrough-controller["']/i.test(m[1]));
const ids = ['floating-overlay','floating-title','btn-walkthrough','btn-sidebar',
  'pane-3d','canvas-3d-wrap','walk-joystick','walk-joy-knob','cam-presets-bar','sidebar'];
if (scripts.length !== 1 || /\bsrc\s*=|\btype\s*=\s*["']module/i.test(scripts[0]?.[1] || '')
    || ids.some(id => !new RegExp('\\bid\\s*=\\s*["\\x27]'+id+'["\\x27]').test(html))) {
  console.error('Missing/ambiguous inline controller or required DOM IDs');
  process.exit(1);
}
let code;
try {
  code = new vm.Script(scripts[0][2], {filename:'walkthrough-controller.js'});
} catch (error) {
  console.error('Invalid controller syntax: ' + error.message);
  process.exit(1);
}
const vector = (x=0,y=0,z=0) => ({x,y,z,set(a,b,c){this.x=a;this.y=b;this.z=c;return this;},
  copy(v){return this.set(v.x,v.y,v.z);},clone(){return vector(this.x,this.y,this.z);}});
const tests = [];
function setup(configure = () => {}) {
  const captured = new Set(), calls = [];
  const orbit = {enabled:true,enableDamping:true,maxPolarAngle:Math.PI-0.01,minDistance:0.35,maxDistance:50,zoomSpeed:0.45,enableZoom:true,
    target:vector(0,1.66,-3),update(){calls.push(['orbit',this.enableDamping]);}};
  const camera = {position:vector(0,1.66,0),quaternion:{x:0,y:0,z:0,w:1},fov:60,zoom:1,isPerspectiveCamera:true,updateProjectionMatrix(){calls.push(['projection']);},
    rotation:{order:'XYZ',x:0,y:0,z:0,setFromQuaternion(q,order){
      calls.push(['euler',order,q===camera.quaternion]);this.order=order;return this;}}};
  const env = {rect:()=>({left:0,top:0,width:800,height:600}),
    ground:(x,z)=>Math.abs(x)<=20&&Math.abs(z)<=20?0:null,
    hits:()=>[{x:2,y:0,z:3,normalY:1,walkable:true}],
    walkMinY:-0.2,walkMaxY:0.2,walkBounds:{minX:-20,maxX:20,minZ:-20,maxZ:20},
    SPEC:{walkableZones:[{id:'floor',minX:-20,maxX:20,minZ:-20,maxZ:20,y:0}],walkMinY:-0.2,walkMaxY:0.2,walkBounds:{minX:-20,maxX:20,minZ:-20,maxZ:20}},
    capture:id=>captured.add(id),release:id=>captured.delete(id),camera,orbit};
  configure(env);
  const ctx = vm.createContext({env,console});
  code.runInContext(ctx,{timeout:1000});
  vm.runInContext('globalThis.controller = createWalkthroughController(env)',ctx,{timeout:1000});
  const run = expr=>vm.runInContext(expr,ctx,{timeout:1000});
  const snap = ()=>JSON.parse(run('JSON.stringify(controller.snapshot())'));
  const send = event=>{ctx.event=event;run('controller.handle(event)');};
  const tick = (dt=0.05)=>{ctx.dt=dt;run('controller.tick(dt)');};
  const key=(key,down=true,extra={})=>send({type:'key',key,down,...extra});
  const p=(type,id,x,y,extra={})=>send({type,id,x,y,kind:'touch',buttons:1,...extra});
  const enter=()=>send({type:'toggle'});
  const joy=()=>{p('pointerdown',1,60,540);p('pointermove',1,100,500);tick();};
  return {env,orbit,camera,captured,calls,snap,send,tick,key,p,enter,joy,run};
}
const zero=s=>{for(const n of ['moveX','moveY','velX','velZ','orbitZoomVel'])assert.equal(s[n],0,n);};
const pos=s=>[s.position.x,s.position.y,s.position.z];
const same=(a,b)=>a.forEach((x,i)=>assert.ok(Math.abs(x-b[i])<1e-8));
const finite=s=>{for(const x of [...pos(s),s.yaw,s.pitch,s.eyeHeight,s.moveX,s.moveY,s.velX,s.velZ,s.orbitZoomVel])assert.ok(Number.isFinite(x));};
function test(name,fn){try{fn(setup());tests.push({name,pass:true});}catch(e){tests.push({name,pass:false,error:String(e.message||e)});}}
test('M1 boot finite, orbit active',t=>{finite(t.snap());assert.equal(t.snap().walking,false);assert.equal(t.orbit.enabled,true);zero(t.snap());});
test('M1 W entry/repeat no motion',t=>{const p=pos(t.snap());t.key('w');t.key('w',true,{repeat:true});t.tick();assert.equal(t.snap().walking,true);same(pos(t.snap()),p);zero(t.snap());});
test('M1 W release/repress moves',t=>{t.key('w');t.key('w',false);const p=pos(t.snap());t.key('w');t.tick();assert.ok(Math.hypot(...pos(t.snap()).map((v,i)=>v-p[i]))>1e-6);t.key('w',false);zero(t.snap());});
test('M1 editable input ignored',t=>{t.key('w',true,{editable:true});assert.equal(t.snap().walking,false);});
test('M2 entry clears damping',t=>{t.enter();assert.equal(t.orbit.enabled,false);assert.ok(t.calls.some(x=>x[0]==='orbit'&&x[1]===false));assert.equal(t.orbit.enableDamping,true);});
test('M3 dynamic joystick capture',t=>{t.enter();t.joy();const s=t.snap();assert.equal(s.joystick.id,1);assert.ok(t.captured.has(1));assert.ok(Math.hypot(s.moveX,s.moveY)>0);assert.ok(s.joystick.x>=56&&s.joystick.y<=544);});
for(const type of ['pointerup','pointercancel','lostpointercapture','touchend','touchcancel']){
  test('M2 cleanup '+type,t=>{t.enter();t.joy();t.p(type,1,100,500);zero(t.snap());assert.equal(t.snap().joystick,null);assert.equal(t.captured.has(1),false);const p=pos(t.snap());t.tick();same(pos(t.snap()),p);});
}
test('M2 blur cleanup',t=>{t.enter();t.joy();t.send({type:'blur'});zero(t.snap());assert.equal(t.captured.size,0);});
test('M2 hidden cleanup',t=>{t.enter();t.joy();t.send({type:'visibilitychange',hidden:true});zero(t.snap());assert.equal(t.captured.size,0);});
test('M2 mouse buttons zero cleanup',t=>{t.enter();t.p('pointerdown',1,60,540,{kind:'mouse'});t.p('pointermove',1,100,500,{kind:'mouse'});t.p('pointermove',1,100,500,{kind:'mouse',buttons:0});zero(t.snap());assert.equal(t.snap().joystick,null);});
test('M3 independent multi-touch look and joystick',t=>{t.enter();t.joy();const s=t.snap();t.p('pointerdown',2,400,200);t.p('pointermove',2,500,250);assert.notEqual(t.snap().yaw,s.yaw);assert.equal(t.snap().joystick.id,1);assert.equal(t.snap().lookId,2);t.p('pointerup',2,500,250);assert.equal(t.snap().joystick.id,1);assert.equal(t.snap().lookId,null);});
test('M3 finite wrapped yaw and bounded pitch',t=>{t.enter();t.p('pointerdown',2,400,200);for(let i=0;i<30;i++)t.p('pointermove',2,400+i*5000,200+i*5000);const s=t.snap();finite(s);assert.ok(Math.abs(s.pitch)<=1.28000001);assert.ok(Math.abs(s.yaw)<=2*Math.PI);});
test('M5 valid Pegman floor drop',t=>{t.send({type:'pegstart',id:3,x:700,y:20});t.send({type:'pegmove',id:3,x:400,y:300});assert.ok(t.snap().landing);t.send({type:'pegend',id:3,x:400,y:300});assert.equal(t.snap().walking,true);same(pos(t.snap()),[2,t.snap().eyeHeight,3]);assert.equal(t.snap().landing,null);});
test('M5 rejects roof, steep and basin hits',t=>{t.env.hits=()=>[{x:1,y:4,z:1,normalY:1,walkable:true},{x:1,y:0,z:1,normalY:0.2,walkable:true},{x:1,y:-4,z:1,normalY:1,walkable:true},{x:1,y:0,z:1,normalY:1,walkable:false}];const p=pos(t.snap());t.send({type:'pegstart',id:3,x:700,y:20});t.send({type:'pegmove',id:3,x:400,y:300});assert.equal(t.snap().landing,null);t.send({type:'pegend',id:3,x:400,y:300});same(pos(t.snap()),p);assert.equal(t.snap().walking,false);});
test('M5 off-canvas release rejects cached hit',t=>{const p=pos(t.snap());t.send({type:'pegstart',id:3,x:700,y:20});t.send({type:'pegmove',id:3,x:400,y:300});assert.ok(t.snap().landing);t.send({type:'pegend',id:3,x:900,y:300});same(pos(t.snap()),p);assert.equal(t.snap().landing,null);assert.equal(t.captured.size,0);});
test('M6 clean quaternion handoff and mode exits',t=>{for(const type of ['preset','reset','ortho','measure']){if(!t.snap().walking)t.enter();t.joy();t.send({type});assert.equal(t.snap().walking,false);zero(t.snap());assert.equal(t.captured.size,0);}assert.ok(t.calls.some(x=>x[0]==='euler'&&x[1]==='XYZ'&&x[2]===true));assert.ok(t.calls.some(x=>x[0]==='orbit'&&x[1]===false));});
test('M1.4 wheel anti-spike and walkthrough isolation',t=>{
  const dist=u=>Math.hypot(u.camera.position.x-u.orbit.target.x,u.camera.position.y-u.orbit.target.y,u.camera.position.z-u.orbit.target.z);
  const frames=u=>{for(let i=0;i<15;i++)u.tick(1/60);};
  for(const [deltaY,deltaMode] of [[-400,0],[-6,1],[-1,2],[400,0]]){
    const u=setup(),start=dist(u);
    assert.equal(u.env.SPEC.walkableZones.length,1);
    u.send({type:'wheel',deltaY,deltaMode});
    frames(u);
    const end=dist(u),change=(end-start)/start;
    assert.ok(Number.isFinite(end)&&Math.abs(change)>0.01&&Math.abs(change)<=0.10,
      'unbounded or absent wheel response: '+change);
    assert.equal(Math.sign(change),Math.sign(deltaY));
    assert.ok(end>u.orbit.minDistance&&end<u.orbit.maxDistance);
    assert.ok(Number.isFinite(u.snap().orbitZoomVel)&&Math.abs(u.snap().orbitZoomVel)<=0.35);
    u.enter();
    assert.equal(u.snap().orbitZoomVel,0);
    const p=pos(u.snap()),fov=u.camera.fov,zoom=u.camera.zoom;
    u.send({type:'wheel',deltaY:-400,deltaMode:0});frames(u);
    same(pos(u.snap()),p);assert.equal(u.camera.fov,fov);assert.equal(u.camera.zoom,zoom);
    assert.equal(u.snap().orbitZoomVel,0);
  }
  t.orbit.enabled=false;const start=dist(t);
  t.send({type:'wheel',deltaY:-400,deltaMode:0});frames(t);
  assert.ok(Math.abs(dist(t)-start)<1e-6);assert.equal(t.snap().orbitZoomVel,0);
  const burst=setup();
  for(let i=0;i<50;i++)burst.send({type:'wheel',deltaY:-400,deltaMode:0});
  assert.ok(Number.isFinite(burst.snap().orbitZoomVel)&&Math.abs(burst.snap().orbitZoomVel)<=0.35);
  burst.send({type:'blur'});assert.equal(burst.snap().orbitZoomVel,0);
  const after=dist(burst);frames(burst);assert.ok(Math.abs(dist(burst)-after)<1e-6);
});
test('PERF tier threshold and Early-Z bounds', t => {
  for (const [meshCount, near, far, span, tier, logDepth, dprCap, textureSize] of [
    [499, 0.01, 100, 100, 'compact', false, 2, 512],
    [500, 0.01, 100, 100, 'large', false, 1.5, 256],
    [500, 0.009, 100, 100, 'large', true, 1.5, 256],
    [499, 0.02, 101, 101, 'compact', true, 2, 512],
  ]) {
    const input = JSON.stringify({meshCount, near, far, span});
    const policy = JSON.parse(t.run('JSON.stringify(chooseWalkthroughPerformance(' + input + '))'));
    assert.deepEqual(
      [policy.tier, policy.logarithmicDepthBuffer, policy.dprCap, policy.textureSize],
      [tier, logDepth, dprCap, textureSize]
    );
  }
});
if (/<[a-z][^>]*\sdata-walkthrough-multilevel\s*=\s*["']true["']/i.test(html)) {
  test('M7 connected ascent, descent and gap rejection', () => {
    const t = setup(env => {
      env.SPEC.multilevel = true;
      env.SPEC.walkMinY = env.walkMinY = 0;
      env.SPEC.walkMaxY = env.walkMaxY = 1;
      env.SPEC.walkableZones.push({id:'ramp',minX:-2,maxX:2,minZ:-2.5,maxZ:0,slope:0.5});
      env.ground = (x, z, fromY = 0) => {
        if (Math.abs(x) > 2 || z < -2.5) return null;
        const y = Math.min(1, Math.max(0, -z / 2));
        return Math.abs(y - fromY) <= 0.2 ? y : null;
      };
    });
    t.enter();
    t.key('w'); t.key('w', false); t.key('w');
    for (let i = 0; i < 30; i++) t.tick();
    let snap = t.snap();
    assert.ok(Math.abs(snap.position.y - snap.eyeHeight - 1) < 1e-8);
    assert.ok(snap.position.z <= -2 && snap.position.z >= -2.5);
    assert.equal(snap.velZ, 0);
    t.key('w', false); t.key('s');
    for (let i = 0; i < 30; i++) t.tick();
    snap = t.snap();
    assert.ok(Math.abs(snap.position.y - snap.eyeHeight) < 1e-8);
    assert.ok(snap.position.z >= 0);
  });
}
const passed=tests.filter(t=>t.pass).length;
console.log(JSON.stringify({artifact:path,sha256:createHash('sha256').update(bytes).digest('hex'),
  mode:'NODE_CONTROLLER_MOCK',passed,total:tests.length,verdict:passed===tests.length?'PASS':'FAIL',
  visual_runtime_verified:false,tests},null,2));
process.exitCode=passed===tests.length?0:1;
