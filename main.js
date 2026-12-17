import {homes,makeRoom} from './rooms.js'
import * as T from 'three'
import meta from './mesh.json'
const $=x=>document.getElementById(x),V=T.Vector3,pi=Math.PI,{sin,cos,hypot,atan2,abs}=Math,clamp=T.MathUtils.clamp
async function start(){
const canvas=$('lake'),renderer=new T.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance'})
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false
const scene=new T.Scene(),cam=new T.PerspectiveCamera(43,1,.08,125)
scene.background=new T.Color(0xa4e5f4);scene.fog=new T.FogExp2(0xc3ebdd,.018)
let pixel=1.5
function resize(){renderer.setPixelRatio(Math.min(devicePixelRatio,pixel));renderer.setSize(innerWidth,innerHeight);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix()}
resize();window.onresize=resize
scene.add(new T.HemisphereLight(0xfff9e7,0xc3ddc7,1.71))
const sun=new T.DirectionalLight(0xfff2cd,2.03);sun.castShadow=true;scene.add(sun,sun.target)
sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-21,right:21,top:21,bottom:-21,near:1,far:84});sun.shadow.camera.updateProjectionMatrix();sun.shadow.normalBias=.035;sun.shadow.bias=-.00021
const data=Uint8Array.from(atob("PAYLOAD"),x=>x.charCodeAt(0)),buf=await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
let off=0
const scenery=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide}),fade=[],trunks=[]
for(let [id,n,l,nodes] of meta){
 const geo=new T.BufferGeometry(),pos=new Float32Array(n*3),norm=new Float32Array(n*3),col=new Float32Array(n*3)
 const a=new Int16Array(buf,off,n*6),b=new Int8Array(buf,off,n*12),c=new Uint8Array(buf,off,n*12)
 for(let i=0;i<n;i++)for(let j=0;j<3;j++){
  pos[3*i+j]=a[6*i+j]/512;norm[3*i+j]=b[12*i+6+j]/127;col[3*i+j]=(c[12*i+9+j]/255)**2.2
 }
 off+=n*12
 for(let [k,x] of [['position',pos],['normal',norm],['color',col]])geo.setAttribute(k,new T.BufferAttribute(x,3))
 geo.setIndex(new T.BufferAttribute(new Uint32Array(buf,off,l),1));off+=l*4
 geo.computeBoundingSphere()
 for(let m of nodes){
  const obj=new T.Mesh(geo,scenery);obj.applyMatrix4(new T.Matrix4().fromArray(m));obj.updateMatrixWorld();obj.castShadow=obj.receiveShadow=true;scene.add(obj)
  if([14,15,16,65].includes(id)&&obj.position.z>-30){
   fade.push([obj,obj.position.clone().add(new V(0,3.18*obj.scale.y,0)),2.04*obj.scale.y]);trunks.push(obj)
  }
  if([19,20,21,22,23,24,25,67,36].includes(id))fade.push([obj,...(id===36?[new V(-21.38,2.22,7.99),1.7]:id===67?[new V(-45,3,3.46),2.55]:id>=23?[new V(-23,1.9,4.5),2.52]:[new V(0,1.9,0),2.52])])
 }
}
const size=1280**2,walk=new Uint8Array(buf,off,size),depth=new Uint8Array(buf,off+size,size)
const idx=(x,z)=>Math.floor((z+38)*16)*1280+Math.floor((x+60)*16)
let room=null,view=null,action=null
const ground=(x,z)=>room?room.floor(x,z):walk[idx(x,z)]||0
function height(x,z){
 if(room)return .047
 let g=ground(x,z)
 if(g===2){let f=x<-38?(z-11.18)/7.74:x<-16?(z+9.81)/6.11:x<-6?(x+15.81)/7.63:(z-11.17)/7.65;return .095+.119*sin(f*pi)}
 if(g===3)return 1.42
 if(g===4)return clamp((9.22-z)*.604,.01,1.42)
 return .049
}
const tex=new T.DataTexture(depth,1280,1280,T.RedFormat);tex.magFilter=T.LinearFilter;tex.needsUpdate=true
const waterMat=new T.MeshStandardMaterial({color:0xffffff,roughness:.48})
let time={value:0}
waterMat.onBeforeCompile=s=>{
 s.uniforms.clockT=time;s.uniforms.shore={value:tex}
 s.vertexShader='varying vec3 wpos;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n wpos=(modelMatrix*vec4(position,1.)).xyz;')
 s.fragmentShader='varying vec3 wpos; uniform float clockT; uniform sampler2D shore;\n'+s.fragmentShader.replace('#include <color_fragment>',`
 vec2 p=wpos.xz;float d=texture2D(shore,(p+vec2(60.,38.))/80.).r;
 float t=clockT;float w=sin(p.y*5.+sin(p.x*1.4+t)+t*.85)+sin(p.x*2.-t+p.y*9.)*.27;
 float v=sin(p.y*15.+sin(p.x*3.+t*1.5)+t*1.6)+sin(p.y*5.-t*.96+p.x*.8)+sin(p.x*3.-t+p.y);
 vec3 tint=mix(vec3(.09,.53,.36),vec3(.016,.212,.21),smoothstep(.0,.97,d));
 tint+=.019*w+.014*sin(p.x*.94+p.y*.43+t*.32);
 tint+=smoothstep(2.65,2.99,v)*.37;
 tint+=.16*(1.-smoothstep(.0,.021,abs(d-.063-.014*w)));
 diffuseColor.rgb=tint;`)
}
let lake=new T.Mesh(new T.PlaneGeometry(300,300),waterMat);lake.rotation.x=-pi/2;lake.position.y=-.46;lake.receiveShadow=true;scene.add(lake)
const group=(par,x=0,y=0,z=0)=>{let o=new T.Group();par.add(o);o.position.set(x,y,z);return o}
let mats={}
function part(p,g,c,x,y,z){let o=new T.Mesh(g,mats[c]??=new T.MeshStandardMaterial({color:c,roughness:.78}));p.add(o);o.position.set(x,y,z);return o}
const orbGeo=new T.SphereGeometry(1,20,14)
function ball(p,c,x,y,z,a,b,d){let o=part(p,orbGeo,c,x,y,z);o.scale.set(a,b,d);return o}
function cyl(p,c,x,y,z,r,h,r2=r){return part(p,new T.CylinderGeometry(r,r2,h,24),c,x,y,z)}
const kid=group(scene),body=group(kid,0,.46),head=group(body,0,.73),skin=0xffbe8b,hair=0x583029,shirt=0xf7a231,teal=0x24665f,white=0xfff3cc,boots=0x8a4225,arms=[],legs=[]
cyl(body,shirt,0,.23,0,.172,.42,.245)
ball(body,teal,0,.017,0,.215,.121,.183)
ball(body,0xd85636,0,.446,0,.234,.087,.218)
ball(body,0x96522f,0,.233,-.191,.208,.214,.132)
ball(body,0xc77732,0,.302,-.235,.216,.119,.11)
ball(body,0xffdc6a,0,.25,-.344,.038,.038,.02)
ball(head,hair,0,.05,-.06,.427,.423,.407)
ball(head,skin,0,-.023,.065,.385,.357,.354)
for(let i of [-1,1]){
 ball(head,skin,i*.379,-.05,.043,.076,.092,.064)
 ball(head,0x352020,i*.139,-.044,.395,.032,.057,.021)
 ball(head,white,i*.145,-.019,.413,.009,.014,.007)
 ball(head,0xff8c78,i*.215,-.117,.343,.065,.029,.021)
 ball(head,hair,i*.337,.085,.201,.075,.174,.079).rotation.z=.32*i
 ball(head,hair,i*.286,-.189,-.181,.121,.138,.132)
 let arm=group(body,.234*i,.355);arms.push(arm)
 ball(arm,shirt,0,-.098,0,.104,.151,.109);ball(arm,skin,0,-.258,0,.078,.093,.08)
 let leg=group(kid,.117*i,.451);legs.push(leg)
 cyl(leg,teal,0,-.106,0,.098,.211);cyl(leg,white,0,-.254,0,.078,.112)
 ball(leg,boots,0,-.353,.037,.104,.1,.147)
}
for(let i=-2;i<=2;i++)ball(head,hair,i*.128,.239,.304-.023*i*i,.107,.161,.096).rotation.z=-.39
ball(head,0x963d29,0,-.148,.398,.034,.013,.014)
ball(head,0xf6b338,0,.294,0,.536,.069,.548);ball(head,0xffc955,0,.35,0,.414,.231,.413)
cyl(head,teal,0,.371,0,.416,.08,.426)
ball(head,0x579437,.089,.621,0,.166,.053,.081).rotation.z=.51
ball(head,0x8ec535,-.08,.613,0,.144,.058,.081).rotation.z=-.49
const shadow=new T.Mesh(new T.CircleGeometry(.395,32),new T.MeshBasicMaterial({color:0x234126,transparent:true,opacity:.33,depthWrite:false}))
scene.add(shadow);shadow.rotation.x=-pi/2
const boat=group(scene),oars=[]
function hull(){
 let a=[],f=[],N=36
 for(let [x,z,h] of [[.39,1.04,-.13],[.626,1.41,.221],[.676,1.451,.281],[.676,1.451,.343],[.56,1.32,.343],[.485,1.2,.095]]){
 for(let i=0;i<N;i++){let t=i*pi*2/N,k=a.length/3;a.push(x*sin(t),h+.115*cos(t)**4,z*cos(t));if(k>=N){let j=i===N-1?k-N+1:k+1;f.push(k-N,j-N,k,j-N,j,k)}}}
 let geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(a,3));geo.setIndex(f);geo.computeVertexNormals()
 for(let i=0;i<5;i++)geo.addGroup(i*N*6,N*6,i===2||i===3?1:0)
 boat.add(new T.Mesh(geo,[0x8d4525,0xefab5b].map(color=>new T.MeshStandardMaterial({color,side:T.DoubleSide}))))
 ball(boat,0xa86137,0,.092,0,.524,.074,1.26)
 for(let z of [-.73,-.11,.75])part(boat,new T.BoxGeometry(z===-.11?1.16:.939,.076,.26),0xd88d4a,0,.293,z)
 for(let i of [-1,1]){
  const a=group(boat,i*.627,.378,.028);oars.push(a)
  cyl(a,0xdaa05e,i*.262,0,0,.034,1.77).rotation.z=pi/2
  ball(a,0xffbf66,i*1.144,0,0,.291,.042,.126)
  ball(boat,0xffd57c,i*.629,.36,0,.086,.089,.084)
 }
}
hull()
const rings=Array.from({length:22},()=>{let r=new T.Mesh(new T.RingGeometry(.94,1,40),new T.MeshBasicMaterial({transparent:true,color:0xc6fff2,depthWrite:false}));r.rotation.x=-pi/2;r.visible=false;scene.add(r);return r})
let seq=0
function splash(x,z){let r=rings[seq++%rings.length];r.position.set(x,-.442,z);r.visible=true;r.userData.age=0}
let walking=true,avatar=new V(-.26,0,10.26),ship=new V(-2.62,-.46,12.61),vel=new V(),facing=.31,heading=-1.54,yaw=0,pitch=.52,zoom=12,target=avatar.clone(),keys={},jx=0,jz=0,phase=0,stroke=0,tm=0,moving=0,near=null,job='',ticker=0,lastWake=0,limit=0
let toastID
function toast(s){$('hint').textContent=s;$('hint').hidden=false;clearTimeout(toastID);toastID=setTimeout(()=>$('hint').hidden=true,2050)}
const wet=(x,z)=>x>-56&&x<17.7&&z>-27&&z<35.6&&depth[idx(x,z)]>=74
function sail(x,z,a){
 if(!wet(x,z))return false
 for(let i of [-1,1])if(depth[idx(x+.924*i*sin(a),z+.924*i*cos(a))]<36)return false
 return true
}
function findShore(){
 let p=walking?avatar:ship
 for(let r=.74;r<=2.92;r+=.105)for(let j=0;j<56;j++){
 let a=j*pi/28,x=p.x+sin(a)*r,z=p.z+cos(a)*r
 if(walking?sail(x,z,a+pi/2):ground(x,z)&&height(x,z)<.65)return {x,z,a:a+pi/2}
 }
 return null
}
const boatIcon=$('act').firstElementChild.innerHTML,doorIcon='<path d="M4 21h16M6 21V4h12v17M10 12h.5M14 4v17"/>',starIcon='<path d="m12 2 2.8 7.2L22 12l-7.2 2.8L12 22l-2.8-7.2L2 12l7.2-2.8Z"/>'
function icon(i){let el=$('act').firstElementChild;if(el.innerHTML!==i)el.innerHTML=i}
function goRoom(h){
 clear();moving=0
 if(h){
  view={yaw,pitch,zoom};room=h.space??=makeRoom(h,{group,ball,cyl,part,toast})
  room.scene.add(kid,shadow);avatar.set(0,.047,2.975);facing=pi;yaw=0;zoom=10.7;pitch=.698
  toast(h.name+' · 靠近金色标记互动')
 }else if(room){
  let h=room.home;room=null;scene.add(kid,shadow)
  avatar.set(h.x,height(h.x,h.z),h.z);facing=h===homes[1]?pi/2:0
  ;({yaw,pitch,zoom}=view);toast('回到'+h.short+'门前')
 }
 limit=0;renderer.shadowMap.needsUpdate=true;target.copy(avatar);label()
}
function travel(h){
 if(room)goRoom(null)
 clear();walking=true;vel.set(0,0,0);moving=0
 avatar.set(h.x,height(h.x,h.z),h.z);facing=h===homes[1]?-pi/2:pi
 yaw=h===homes[1]?pi/2:0;pitch=.495;zoom=10;target.copy(avatar);limit=0
 $('guide').close();label();toast('已到'+h.name+'门前')
}
for(let h of homes){
 let b=document.createElement('button');b.textContent=h.short;b.onclick=()=>travel(h);$('trips').append(b)
}
$('exit').onclick=()=>{if(room)goRoom(null)}
function label(){
 $('exit').hidden=!room
 if(room){
  action=room.close(avatar.x,avatar.z)
  job=action?(typeof action.title==='function'?action.title():action.title):''
  $('action').textContent=job;$('act').hidden=!job
  icon(action?.fn?starIcon:doorIcon)
  $('where').textContent=room.home.name;$('mode').textContent='湖心慢游 · 屋内'
  return
 }
 action=walking&&homes.find(h=>hypot(h.x-avatar.x,h.z-avatar.z)<1.56)
 icon(action?doorIcon:boatIcon)
 if(action){
  $('mode').textContent='湖心慢游 · 门前';$('where').textContent=action.name
  job='进屋';$('action').textContent=job;$('act').hidden=false;return
 }

 near=findShore()
 job=walking?(Math.hypot(ship.x-avatar.x,ship.z-avatar.z)<3.41?'上船':near?'唤船':''):near?'下船':''
 $('action').textContent=job;$('act').hidden=!job
 $('mode').textContent='湖心慢游 · '+(walking?'步行':'划船')
 $('where').textContent=!walking?'碧波湖':ground(avatar.x,avatar.z)===2?'木栈桥':avatar.z>18?'南岸草甸':avatar.x<-35?'枫叶岛':avatar.z<-8&&avatar.x<-14?'藤花岛':avatar.x<-27||avatar.z>11.21?'四叶小洲':avatar.x<-15?'午茶岛':'花叶岛'
}
function reset(){
 if(room)goRoom(null);clear();limit=0;
 walking=true;avatar.set(-.26,0,10.26);ship.set(-2.62,-.46,12.61);vel.set(0,0,0);target.copy(avatar);heading=-1.54;facing=.31;yaw=0;pitch=.52;zoom=12;label();toast('已回到花叶岛桥头')
}
function interact(){
 label()
 if(room){
  if(!action)toast('靠近金色标记，或走到门垫处出门')
  else if(action.fn){action.fn();label();renderer.shadowMap.needsUpdate=true}
  else goRoom(null)
  return
 }
 if(action){goRoom(action);return}
 if(!job){toast(walking?'到岸边就能唤船':'靠近草岸或木桥就能下船');return}
 if(job==='唤船'){ship.set(near.x,-.46,near.z);heading=near.a;toast('小船来啦')}
 else if(walking){walking=false;toast('用移动方向控制小船')}
 else{walking=true;avatar.set(near.x,0,near.z);facing=near.a-pi/2}
 vel.set(0,0,0);splash(ship.x,ship.z);label()
}
$('act').onclick=interact;$('home').onclick=reset
$('zoom').onclick=()=>{if(room){zoom=zoom>9?7.4:11.5;pitch=zoom>9?.76:.61;return}zoom=zoom<16?21:11.8;pitch=zoom>16?.84:.52}
function clear(){keys={};jx=jz=0;$('stick').style.transform=''}
$('help').onclick=()=>{
 clear()
 for(let [id,p] of [['gold',ship],['red',room?room.home:walking?avatar:ship]]){
 let s=$(id).style;s.left=(50+(p.x+17.5)*100/92)+'%';s.top=(50+(p.z-7.75)*100/(92*9/16))+'%';s.display=(id==='gold'&&!walking)?'none':'block'
 }
 $('guide').showModal()
}
$('back').onclick=()=>$('guide').close()
onblur=clear
onkeydown=e=>{
 if($('guide').open)return
 if(e.code.startsWith('Arrow')||e.code==='Space')e.preventDefault()
 keys[e.code]=true;if(e.repeat)return
 if(e.code==='KeyE'||e.code==='Space')interact()
 if(e.code==='Escape'&&room)goRoom(null)
 if(e.code==='KeyR')reset()
 if(e.code==='KeyV')$('zoom').click()
 if(e.code==='KeyM')$('help').click()
}
onkeyup=e=>keys[e.code]=false
let drag=null
canvas.onpointerdown=e=>{drag={x:e.clientX,y:e.clientY,id:e.pointerId};canvas.setPointerCapture(e.pointerId)}
canvas.onpointermove=e=>{
 if(!drag||drag.id!==e.pointerId)return
 yaw-=(e.clientX-drag.x)*.007;pitch=clamp(pitch+(e.clientY-drag.y)*.005,.225,1.29);drag.x=e.clientX;drag.y=e.clientY
}
canvas.onlostpointercapture=()=>drag=null
canvas.onwheel=e=>{e.preventDefault();zoom=clamp(zoom+e.deltaY*.011,6,room?14:26)}
const joy=$('joy')
joy.onpointerdown=e=>{joy.setPointerCapture(e.pointerId);stick(e)}
joy.onpointermove=e=>{if(joy.hasPointerCapture(e.pointerId))stick(e)}
function stick(e){let b=joy.getBoundingClientRect(),dx=e.clientX-b.x-b.width/2,dz=e.clientY-b.y-b.height/2,l=Math.max(37,hypot(dx,dz));jx=dx/l;jz=dz/l;$('stick').style.transform='translate('+jx*34+'px,'+jz*34+'px)'}
joy.onlostpointercapture=clear
function turn(a,b,d){return a+clamp(atan2(sin(b-a),cos(b-a)),-d,d)}
function move(dt){
 let x=jx+!!(keys.KeyD||keys.ArrowRight)-!!(keys.KeyA||keys.ArrowLeft),z=jz+!!(keys.KeyS||keys.ArrowDown)-!!(keys.KeyW||keys.ArrowUp)
 let k=Math.max(1,hypot(x,z)),dx=(cos(yaw)*x+sin(yaw)*z)/k,dz=(cos(yaw)*z-sin(yaw)*x)/k,amount=hypot(dx,dz)
 if(amount<.1){amount=0;dx=dz=0}
 let dir=atan2(dx,dz)
 if(walking){
  if(amount)facing=turn(facing,dir,dt*12)
  let step=dt*(keys.ShiftLeft?5.4:3.33)
  let X=avatar.x+step*dx,Z=avatar.z+step*dz,ok=false
  if(ground(X,avatar.z)&&dx){avatar.x=X;ok=true}
  if(ground(avatar.x,Z)&&dz){avatar.z=Z;ok=true}
  moving+=((ok?amount:0)-moving)*Math.min(dt*19,1)
  avatar.y=height(avatar.x,avatar.z)
  phase+=step*moving*3.56
 }else{
  if(amount){
   let a=turn(heading,dir,dt*4.8)
   if(sail(ship.x,ship.z,a))heading=a
   else if(sail(ship.x,ship.z,dir))heading=dir
   else if(cos(dir-heading)<-.6)heading+=pi
  }
  let forward=amount*Math.max(0,cos(dir-heading)),speed=forward*4.56
  const slide=amount&&forward<.35&&wet(ship.x+dx*.08,ship.z+dz*.08)&&!sail(ship.x,ship.z,dir)
  vel.lerp(slide?new V(dx*1.72,0,dz*1.72):new V(sin(heading)*speed,0,cos(heading)*speed),1-Math.exp(-dt*(amount?4.1:2.7)))
  let X=ship.x+dt*vel.x,Z=ship.z+dt*vel.z
  if(sail(X,ship.z,heading))ship.x=X;else vel.x=0
  if(sail(ship.x,Z,heading))ship.z=Z;else vel.z=0
  moving+=(amount-moving)*Math.min(1,dt*7);stroke+=dt*(1.1+moving*4.78)
  if(vel.length()>1&&tm-lastWake>.194){
   for(let s of [-1,1])splash(ship.x-.78*sin(heading)+s*.52*cos(heading),ship.z-.78*cos(heading)-s*.52*sin(heading))
   lastWake=tm
  }
 }
}
function animate(){
 let w=walking?0:moving
 boat.position.copy(ship);boat.position.y+=.027*sin(tm*2.3);boat.rotation.set(.017*sin(tm*1.7)+w*.024*cos(stroke),heading,.022*sin(tm*2.2),'YXZ')
 for(let i=0;i<2;i++){
 let s=i*2-1
 legs[i].rotation.x=walking?s*.62*sin(phase)*moving:-1.37
 arms[i].rotation.x=walking?-s*.68*sin(phase)*moving:-1.23-.41*w*sin(stroke)
 arms[i].rotation.z=walking?s*.14:s*.32
 oars[i].rotation.set(0,s*(.16+w*.66*sin(stroke)),s*(-.29-.263*w*cos(stroke)),'YXZ')
 }
 kid.position.copy(walking?avatar:boat.position);kid.rotation.y=walking?facing:heading
 if(!walking)kid.position.y-=.064
 body.position.y=.46+(walking?.064*abs(sin(phase))*moving:.017*w*sin(stroke))
 body.rotation.x=walking?.079*moving:.17*w*sin(stroke)
 head.rotation.z=.039*sin(tm*1.8)
 shadow.visible=walking;shadow.position.copy(avatar);shadow.position.y+=.035
 for(let r of rings)if(r.visible){let t=r.userData.age;r.scale.setScalar(.07+.64*t);r.material.opacity=.49*(1-t);if(t>=1)r.visible=false}
}
const screen=new V(),ray=new V(),diff=new V()
function camera(dt){
 if(room){
  target.lerp(avatar,1-Math.exp(-dt*10))
  let k=cam.aspect<.9?.69:.32
  screen.copy(target).multiplyScalar(k);screen.y=.85
  let p=clamp(pitch,.45,1.24),d=zoom*Math.max(1,Math.min(1.32,.76/cam.aspect))
  cam.position.copy(screen).addScaledVector(ray.set(sin(yaw)*cos(p),sin(p),cos(yaw)*cos(p)),d)
  cam.lookAt(screen);room.update(tm,yaw,cam);return
 }

 let point=walking?avatar:ship
 target.lerp(point,1-Math.exp(-dt*10));screen.copy(target);screen.y+=walking?.8:.68
 let d=zoom*Math.max(1,Math.min(1.45,.91/cam.aspect))
 ray.set(sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch))
 cam.position.copy(screen).addScaledVector(ray,d);cam.lookAt(screen)
 for(let [o,p,r] of fade){
  diff.copy(p).sub(screen);let dot=diff.dot(ray);o.visible=!(dot>.15&&dot<d+1&&diff.lengthSq()-dot*dot<r*r)
 }
 if(!limit||hypot(sun.target.position.x-point.x,sun.target.position.z-point.z)>6){
  sun.target.position.set(point.x,0,point.z);sun.position.copy(sun.target.position).add(new V(-13,24,11));renderer.shadowMap.needsUpdate=true;limit=1
 }
}
let prev=performance.now(),lag=0
function run(now){
 let dt=Math.min(.11,(now-prev)/1000);prev=now
 if(!$('guide').open){
 tm+=dt;time.value=tm
 for(let t=dt;t>0;t-=.016)move(Math.min(.016,t))
 for(let r of rings)r.userData.age+=dt
 animate();camera(dt)
 if(tm>=ticker){label();ticker=tm+.13}
 if(dt>.045&&pixel>.82&&++lag>=13){pixel-=.24;resize();lag=0}
 renderer.render(room?.scene||scene,cam)
 }
 requestAnimationFrame(run)
}
avatar.y=height(avatar.x,avatar.z);target.copy(avatar);label();run(prev);$('load').style.display='none'
}
start().catch(e=>{$('load').textContent='加载失败，请使用支持 WebGL 2 的新版浏览器';console.error(e)})
