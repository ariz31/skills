// Deterministic contract fixture, not a production viewer or real WebGL proof.
globalThis.createWalkthroughController = function(env) {
  const {camera,orbit,SPEC}=env;
  if(!SPEC || !Array.isArray(SPEC.walkableZones) || !SPEC.walkableZones.length) throw Error('SPEC required');
  let walking=false,orthographic=false,ignoreW=false,moveX=0,moveY=0,velX=0,velZ=0,
    yaw=0,pitch=0,eyeHeight=1.66,joystick=null,lookId=null,lookLast=null,landing=null,peg=null,orbitZoomVel=0;
  const keys=new Set(), clamp=(v,l,h)=>Math.max(l,Math.min(h,v));
  const wrap=v=>((v+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;
  const clearJoy=()=>{if(joystick)env.release(joystick.id);joystick=null;moveX=moveY=velX=velZ=0;};
  const clearLook=()=>{if(lookId!==null)env.release(lookId);lookId=null;lookLast=null;};
  const clearPeg=()=>{if(peg!==null)env.release(peg);peg=null;landing=null;};
  const clear=()=>{clearJoy();clearLook();clearPeg();keys.clear();ignoreW=false;orbitZoomVel=0;};
  const flush=()=>{orbitZoomVel=0;const prev=orbit.enableDamping;orbit.enableDamping=false;orbit.update();orbit.enableDamping=prev;};
  function mode(value){clear();flush();walking=value;if(value){orthographic=false;orbit.enabled=false;}else{camera.rotation.setFromQuaternion(camera.quaternion,'XYZ');orbit.enabled=true;}}
  const inside=(x,y)=>{const r=env.rect();return x>=r.left&&y>=r.top&&x<r.left+r.width&&y<r.top+r.height;};
  const hit=(x,y)=>inside(x,y)?env.hits(x,y).find(p=>p.walkable&&p.normalY>=0.65&&p.y>=SPEC.walkMinY&&p.y<=SPEC.walkMaxY&&env.ground(p.x,p.z)!==null)||null:null;
  function handle(e){
    switch(e.type){
      case 'toggle':mode(!walking);return;
      case 'preset':case 'reset':case 'ortho':case 'measure':
        mode(false);orthographic=e.type==='ortho';return;
      case 'blur':clear();return;
      case 'visibilitychange':if(e.hidden)clear();return;
      case 'wheel':{
        if(walking||!orbit.enabled||!Number.isFinite(e.deltaY)||![0,1,2].includes(e.deltaMode))return;
        orbitZoomVel=clamp(orbitZoomVel+clamp(e.deltaY*[1,16,120][e.deltaMode],-60,60)*0.0014,-0.35,0.35);return;
      }
      case 'key':{
        if(e.editable)return;const k=e.key.toLowerCase();
        if(!e.down){keys.delete(k);if(k==='w')ignoreW=false;velX=velZ=0;return;}
        if(k==='escape'){mode(false);return;}
        if(k==='w'&&!walking&&!e.repeat){mode(true);ignoreW=true;return;}
        if(walking&&!(k==='w'&&ignoreW))keys.add(k);return;
      }
      case 'pointerdown':{
        if(!walking||!inside(e.x,e.y))return;const r=env.rect(),rad=Math.min(240,0.38*Math.min(r.width,r.height));
        if(!joystick&&Math.hypot(e.x-r.left,e.y-r.top-r.height)<=rad){
          joystick={id:e.id,x:clamp(e.x,r.left+56,r.left+r.width-56),y:clamp(e.y,r.top+56,r.top+r.height-56)};env.capture(e.id);
        }else if(lookId===null){lookId=e.id;lookLast=[e.x,e.y];env.capture(e.id);}return;
      }
      case 'pointermove':{
        if(e.kind==='mouse'&&e.buttons===0){if(joystick?.id===e.id)clearJoy();if(lookId===e.id)clearLook();return;}
        if(joystick?.id===e.id){moveX=clamp((e.x-joystick.x)/56,-1,1);moveY=clamp((joystick.y-e.y)/56,-1,1);}
        if(lookId===e.id){yaw=wrap(yaw+(e.x-lookLast[0])*0.003);pitch=clamp(pitch+(e.y-lookLast[1])*0.003,-1.28,1.28);lookLast=[e.x,e.y];}return;
      }
      case 'pointerup':case 'pointercancel':case 'lostpointercapture':case 'touchend':case 'touchcancel':
        if(joystick?.id===e.id)clearJoy();if(lookId===e.id)clearLook();if(peg===e.id)clearPeg();return;
      case 'pegstart':peg=e.id;env.capture(e.id);return;
      case 'pegmove':if(peg===e.id)landing=hit(e.x,e.y);return;
      case 'pegend':if(peg===e.id){const p=hit(e.x,e.y);clearPeg();if(p){mode(true);camera.position.set(p.x,p.y+eyeHeight,p.z);}}return;
    }
  }
  function tick(dt){
    if(!Number.isFinite(dt)||dt<0)return;dt=Math.min(dt,0.1);
    if(walking){
      let x=moveX+Number(keys.has('d')||keys.has('arrowright'))-Number(keys.has('a')||keys.has('arrowleft'));
      let y=moveY+Number(keys.has('w')||keys.has('arrowup'))-Number(keys.has('s')||keys.has('arrowdown'));
      const n=Math.max(1,Math.hypot(x,y));x/=n;y/=n;
      velX=(x*Math.cos(yaw)-y*Math.sin(yaw))*2;velZ=(-y*Math.cos(yaw)-x*Math.sin(yaw))*2;
      const xx=camera.position.x+velX*dt,zz=camera.position.z+velZ*dt,g=env.ground(xx,zz,camera.position.y-eyeHeight);
      if(g!==null)camera.position.set(xx,g+eyeHeight,zz);else velX=velZ=0;
    }else if(orbit.enabled&&orbitZoomVel){
      const step=orbitZoomVel*Math.min(1,dt*14);orbitZoomVel-=step;if(Math.abs(orbitZoomVel)<1e-10)orbitZoomVel=0;
      const dx=camera.position.x-orbit.target.x,dy=camera.position.y-orbit.target.y,dz=camera.position.z-orbit.target.z,dist=Math.hypot(dx,dy,dz);
      const next=clamp(dist*Math.exp(step),orbit.minDistance,orbit.maxDistance);
      camera.position.set(orbit.target.x+dx*next/dist,orbit.target.y+dy*next/dist,orbit.target.z+dz*next/dist);
    }else if(!orbit.enabled){orbitZoomVel=0;}
  }
  function snapshot(){return {walking,orthographic,moveX,moveY,velX,velZ,yaw,pitch,joystick,lookId,landing,position:{x:camera.position.x,y:camera.position.y,z:camera.position.z},eyeHeight,orbitZoomVel};}
  return {handle,tick,snapshot};
};

function chooseWalkthroughPerformance({meshCount, near, far, span}) {
  const large = meshCount >= 500;
  return {
    tier: large ? 'large' : 'compact',
    logarithmicDepthBuffer: far / near > 10000 || span > 100,
    dprCap: large ? 1.5 : 2,
    textureSize: large ? 256 : 512,
  };
}
