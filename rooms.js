import * as T from 'three'
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
export const homes=[
 {name:'四叶草花房',short:'花房',x:0,z:3,color:0x428e71,wall:0xffeab3,mat:0x429e86,bg:0x224847},
 {name:'湖畔茶室',short:'茶室',x:-20,z:4.5,color:0x627c92,wall:0xffdeb5,mat:0x397c90,bg:0x303f58},
 {name:'枫林小屋',short:'枫屋',x:-45,z:6,color:0xa44930,wall:0xffcd87,mat:0xb84934,bg:0x402534}
]
const {sin,cos,PI}=Math
let audio
function chime(notes){
 try{
 audio??=new AudioContext();audio.resume()
 notes.forEach((f,i)=>{
 let a=audio.createOscillator(),g=audio.createGain(),t=audio.currentTime+i*.225
 a.type='sine';a.frequency.value=f;g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(.08,t+.02);g.gain.exponentialRampToValueAtTime(.0001,t+.73)
 a.connect(g).connect(audio.destination);a.start(t);a.stop(t+.8)
 })
 }catch{}
}
export function makeRoom(h,{group,ball,cyl,part,toast}){
 const scene=new T.Scene(),id=homes.indexOf(h),walls=[],blocks=[],points=[],tics=[]
 scene.background=new T.Color(h.bg)
 const wood=0x88482f,oak=0xc47a42,cream=0xffedbc,dark=0x583025,brass=0xffbc46,red=0xc55536,green=0x42834c
 let palette=[h.color,red,cream,green,0x7194a3,brass]
 let ambient=new T.HemisphereLight(0xfff3d6,0xffd6b4,1.53),sun=new T.DirectionalLight(0xfff4db,1.94)
 sun.position.set(-4,10,5);scene.add(ambient,sun)
 sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-8,right:8,top:8,bottom:-8,near:.1,far:29});sun.shadow.camera.updateProjectionMatrix();sun.shadow.normalBias=.02;sun.shadow.bias=-.0004
 const cache={}
 function box(p,c,x,y,z,w,b,d,r=.032){
  let key=[w,b,d,r].join()
  let g=cache[key]??=(r?new RoundedBoxGeometry(w,b,d,1,r):new T.BoxGeometry(w,b,d))
  return part(p,g,c,x,y,z)
 }
 function hoop(p,c,x,y,z,r,t=.055){return part(p,new T.TorusGeometry(r,t,8,48),c,x,y,z)}
 function light(p,c,x,y,z,i,d){let l=new T.PointLight(c,i,d);l.position.set(x,y,z);p.add(l);return l}
 function block(x,z,w,d){blocks.push([x,z,w/2+.245,d/2+.245])}
 function area(x,z,title,fn,range=1.72){
  let token=group(scene,x,1.66,z)
  for(let s of [1,-1])part(token,new T.ConeGeometry(.108,.18,4),0xffdc66,0,.089*s,0).rotation.z=s===1?0:PI
  hoop(token,cream,0,0,0,.218,.014)
  let a={x,z,title,fn,range,token};points.push(a)
  tics.push((t,yaw)=>{token.position.y=1.77+.075*sin(t*2.8+x);token.rotation.y=yaw})
  return a
 }
 function pot(p,x,y,z,r,flower=false){
  let q=group(p,x,y,z);q.scale.setScalar(r)
  cyl(q,red,0,.45,0,.59,.9,.41);cyl(q,oak,0,.86,0,.66,.2);cyl(q,dark,0,.968,0,.53,.03)
  for(let i=0;i<9;i++){let a=i*2.4
   let leaf=group(q,0,1,0);leaf.rotation.y=a
   ball(leaf,[0x408555,0x739b3a,0x90bb43][i%3],.46,.41+i*.034,0,.78,.176,.318).rotation.z=.57+i*.048
  }
  if(flower)bloom(q,0,2.4,0,1,cream)
  return q
 }
 function bloom(p,x,y,z,s,c){
  let b=group(p,x,y,z);b.scale.setScalar(s);b.rotation.x=-.36
  for(let i=0;i<7;i++)ball(b,c,.37*sin(i*.898),.37*cos(i*.898),0,.225,.267,.136).rotation.z=-i*.898
  ball(b,brass,0,0,.104,.283,.283,.145);return b
 }
 function table(x,z,w,d,y=.82){
  let q=group(scene,x,0,z)
  box(q,wood,0,y-.15,0,w-.12,.183,d-.08);box(q,oak,0,y-.043,0,w,.126,d)
  for(let s of [-1,1])for(let k of [-1,1])cyl(q,wood,s*(w/2-.165),y*.43,k*(d/2-.14),.08,y*.88,.056)
  block(x,z,w,d);return q
 }
 function stool(x,z){
  for(let i of [-1,1])for(let j of [-1,1])cyl(scene,wood,x+.21*i,.21,z+.21*j,.053,.4)
  cyl(scene,wood,x,.417,z,.414,.14);cyl(scene,h.color,x,.543,z,.381,.135);block(x,z,.65,.65)
 }
 function windowPane(p,x,y){
  const q=group(p,x,y,.135)
  let glass=cyl(q,0x9ae4ef,0,0,.01,.94,.09);glass.rotation.x=PI/2
  glass.material=new T.MeshBasicMaterial({color:id===2?0xffbc76:0x9ee5f8})
  ball(q,0xfff2ae,.39,.4,.084,.17,.17,.025)
  ball(q,cream,-.28,.38,.092,.33,.078,.036)
  for(let i=0;i<4;i++)ball(q,[0x70ad7a,0x519585,0x518471,0x9fb649][i],-.59+i*.373,-.228,.103+i*.012,.327,.2+.14*(i%2),.03)
  box(q,0x56c1bf,0,-.51,.161,1.32,.31,.033)
  hoop(q,wood,0,0,.205,.963,.116);hoop(q,brass,0,0,.284,.896,.032)
  box(q,oak,0,0,.24,.077,1.88,.077);box(q,oak,0,0,.24,1.88,.077,.077)
  box(q,oak,0,-1.05,.12,2.43,.144,.52)
  for(let i of [-1,1]){pot(q,i*.85,-.97,.272,.172,true)
   for(let j=0;j<3;j++)ball(q,h.color,i*(1.05+j*.135),.16,.205,.137,.975,.189).rotation.z=i*.13
   box(q,brass,i*1.2,-.17,.344,.45,.09,.108)}
  box(q,wood,0,1.18,.224,3.24,.08,.086)
 }
 function shelf(p,x,z,w){
  for(let i of [-1,1])box(p,wood,x+i*w/2,1.32,z,.137,2.64,.66)
  box(p,dark,x,1.3,z-.238,w,2.53,.104)
  for(let i=0;i<5;i++){
   box(p,oak,x,.18+i*.615,z,w+.214,.119,.68)
   if(i<4)for(let j=0;j<8;j++){
    let a=x-w*.411+j*w*.114,b=.339+((i*11+j*7)%5)*.043
    box(p,palette[(i*5+j)%6],a,.24+i*.615+b/2,z+.074,w*.101,b,.351)
    box(p,brass,a,.32+i*.615,z+.256,w*.088,.03,.018,0)
   }
  }
  pot(p,x,2.71,z,.239,true)
 }
 for(let i=0;i<18;i++){
  let z=-4.25+i*.5
  for(let j=0;j<3;j++){
   let t=(i%3-1)*.78,a=[-5,-1.7+t,1.7+t,5]
   box(scene,[0xcd8a50,0xd59257,0xdb995d,0xc58248][(i*7+j*3)%4],(a[j]+a[j+1])/2,-.102,z,a[j+1]-a[j]-.012,.2,.494,.015)
  }
 }
 box(scene,dark,0,-.356,0,10.26,.406,9.25,.097)
 for(let i=0;i<4;i++){
  let w=i%2?9:10,p=group(scene,0,0,0);p.rotation.y=PI*i/2
  let panel=group(p,0,0,i%2?-5:-4.5);walls.push(panel)
  box(panel,h.wall,0,1.94,0,w,.01+3.86,.16)
  for(let j=0;j<w*2;j++)box(panel,h.color,-w/2+.25+j*.5,.47,.1,.491,.941,.134,.01)
  for(let y of [.13,.965,3.74])box(panel,wood,0,y,.136,w+.12,.157,.225)
  for(let a of [-1,1])box(panel,wood,a*(w/2-.096),1.93,.082,.242,3.98,.264)
  if(i===0)windowPane(panel,0,2.23)
  if(i===1||i===3)windowPane(panel,1.28*(i===1?-1:1),2.23)
  if(i===2){
   box(panel,wood,0,1.32,.23,2.04,2.65,.216)
   for(let k=-3;k<=3;k++)box(panel,h.color,k*.246,1.25,.36,.24,2.46,.12)
   ball(panel,brass,.58,1.16,.5,.096,.096,.083);hoop(panel,cream,0,1.88,.44,.373)
  }
 }
 // Woven mat and doorway
 for(let i=0;i<3;i++)cyl(scene,[h.mat,cream,h.mat][i],0,.008+i*.009,0,2.43-i*.098,.014)
 for(let i=0;i<24;i++){
  let a=i*PI/12
  ball(scene,0xffce76,2.026*sin(a),.037,2.026*cos(a),.055,.009,.127).rotation.y=a
 }
 for(let i=0;i<4;i++)ball(scene,cream,.44*sin(PI/2*i),.047,.44*cos(PI/2*i),.296,.012,.495).rotation.y=i*PI/2
 cyl(scene,brass,0,.064,0,.2,.018)
 box(scene,h.color,0,.03,3.84,2.14,.075,1.13)
 for(let s of [-1,1]){
  box(scene,brass,s*.91,.077,3.85,.055,.017,1.05)
  box(scene,cream,s*.117,.081,3.87,.338,.027,.069).rotation.y=s*.62
  pot(scene,s*1.42,0,3.944,.344,true);block(s*1.42,3.94,.58,.59)
 }
 // Tall furniture
 shelf(scene,-3.11,-3.92,2.15);block(-3.11,-3.92,2.31,.8)
 area(-3.1,-3.52,'翻阅手记',()=>toast(['花匠手记 · 向阳的花盆里藏着三朵小花。','茶师手记 · 壶里的山泉水正适合泡茶。','木匠手记 · 火炉旁的箱子里有个小秘密。'][id]))
 for(let i of [-1,1]){
  let x=i*4.06;pot(scene,x,0,2.99,.499,true);block(x,2.99,.94,.92)
  let l=group(scene,x,0,-1.91)
  cyl(l,wood,0,.096,0,.36,.16);cyl(l,brass,0,1.02,0,.043,1.91)
  cyl(l,0xffcc63,0,2.05,0,.31,.66,.561);ball(l,cream,0,1.768,0,.209,.211,.206)
  light(l,0xffad4f,0,1.61,0,2.1,3.34);block(x,-1.91,.57,.57)
 }
 function couch(x,z){
  let p=group(scene,x,0,z);block(x,z,2.55,1.17)
  box(p,wood,0,.229,0,2.36,.356,1.04)
  box(p,h.color,0,.898,-.446,2.49,1.13,.367,.17)
  for(let i of [-1,1]){
   box(p,h.color,i*1.147,.625,0,.3,.635,1.2,.136)
   box(p,cream,i*.496,.531,.101,.976,.29,.854,.125)
   box(p,i===1?brass:red,i*.702,.976,-.127,.51,.52,.224,.105).rotation.z=-i*.24
  }
 }
 function teapot(p,x,y,z,c){
  ball(p,c,x,y+.238,z,.328,.262,.307)
  cyl(p,brass,x,y+.464,z,.185,.053);ball(p,wood,x,y+.533,z,.072,.067,.068)
  hoop(p,wood,x+.309,y+.275,z,.203,.051)
  cyl(p,c,x-.35,y+.313,z,.056,.396,.117).rotation.z=.97
 }
 function cup(p,x,y,z,c){
  cyl(p,cream,x,y+.125,z,.154,.248,.113);cyl(p,c,x,y+.255,z,.133,.013);hoop(p,cream,x+.159,y+.133,z,.069,.025)
 }
 if(id===0){
  couch(3.07,-3.43)
  let bench=table(0,-2.81,3.09,1.01)
  let buds=[]
  for(let j=-1;j<=1;j++){
   let q=pot(bench,j*.953,.851,0,.34)
   let stalk=group(q,0,1,0);cyl(stalk,green,0,1,0,.052,2.02)
   bloom(stalk,0,2.16,0,1.04,[red,brass,0xff94a6][j+1]);buds.push(stalk)
  }
  let grow=false
  area(0,-2.39,()=>grow?'修剪花枝':'给花浇水',()=>{grow=!grow;chime([523,659,784]);toast(grow?'三朵小花开了':'花枝修剪好了')},1.95)
  tics.push(t=>buds.forEach((b,i)=>{b.scale.y+=((grow?1:.11)-b.scale.y)*.117;b.rotation.z=.092*sin(2*t+i)}))
  let bed=group(scene,-3.66,.02,.52);block(-3.66,.52,1.86,3.46)
  box(bed,wood,0,.303,0,1.943,.482,3.47);box(bed,cream,0,.592,0,1.86,.391,3.39,.19)
  box(bed,h.color,0,.756,.49,1.93,.37,2.44,.16)
  for(let x of [-.449,.449])box(bed,0xffdc88,x,.865,-1.093,.784,.267,.608,.113)
  for(let i=0;i<3;i++)box(bed,cream,0,.947,1.05+.149*i,1.76,.014,.038)
  let desk=table(3.68,.13,1.91,1.11)
  let book=group(desk,0,.903,0);box(book,red,0,0,0,1.226,.105,.692)
  for(let s of [-1,1]){box(book,cream,.297*s,.09,0,.563,.088,.642);for(let i=0;i<4;i++)box(book,wood,.299*s,.142,.109*i-.131,.38,.018,.021)}
  let page=0
  area(3.68,.4,'读花谱',()=>toast(['向日葵 · 把脸朝向日光','白雏菊 · 适合种在窗边','四叶草 · 沿着木桥去湖上找找'][page++%3]))
 }else if(id===1){
  let counter=table(2.77,-3.52,2.89,1.24,1.026)
  for(let i=0;i<4;i++){cyl(counter,palette[i],-.99+i*.64,1.32,0,.212,.56);cyl(counter,brass,-.99+i*.64,1.62,0,.232,.063)}
  let variety=0
  area(2.76,-3.12,'挑选茶叶',()=>{variety=(variety+1)%3;toast('选好了 · '+['桂花乌龙','茉莉绿茶','玫瑰红茶'][variety])})
  let tableTop=table(0,-.49,2.62,1.42,.76)
  box(tableTop,h.color,0,.792,0,1.69,.021,1.28)
  teapot(tableTop,.27,.805,0,h.color)
  for(let s of [-1,1]){cup(tableTop,-.516,.812,s*.34,0xa64413);stool(s*1.99,-.45)}
  let steam=group(tableTop,-.535,1.12,.336),until=0,clock=0
  for(let i=0;i<7;i++){let o=ball(steam,cream,0,0,0,.052,.086,.054);o.material=new T.MeshBasicMaterial({transparent:true,opacity:.34,depthWrite:false})}
  area(0,.119,'泡一壶茶',()=>{until=clock+10;toast(['桂花乌龙','茉莉绿茶','玫瑰红茶'][variety]+' · 茶香飘出来了');chime([587,740,880])},1.89)
  tics.push(t=>{clock=t;steam.visible=t<until;steam.children.forEach((o,i)=>{let f=(t*.64+i/7)%1;o.position.set(.122*sin(f*6+t),.791*f,0);o.material.opacity=.5*(1-f)})})
  for(let i=0;i<2;i++){let x=i===0?-3.86:3.86;let q=table(x,.56,1.44,1.98);pot(q,0,.853,-.45,.234,true);cup(q,0,.85,.471,wood)}
 }else{
  let fire=group(scene,2.999,0,-3.59);block(3,-3.59,2.79,1.47)
  box(fire,0x653a33,0,1.55,-.32,1.764,3.13,.523)
  box(fire,dark,0,.84,0,2.31,1.67,.671)
  for(let i of [-1,1])for(let j=0;j<5;j++)box(fire,j%2?0xb65a3c:red,i*1.04,.194+j*.358,.255,.485,.332,.91)
  box(fire,oak,0,1.926,.21,2.795,.249,1.22);box(fire,0x704436,0,.157,.348,2.71,.308,1.11)
  for(let i of [-1,1])cyl(fire,wood,0,.464,.548,.119,1.52).rotation.z=i*1.38
  let flame=group(fire,0,.464,.501),glow=light(fire,0xff7a23,0,1,1.13,5,4),lit=true
  for(let k=0;k<7;k++)ball(flame,k%2?0xffb32b:0xff5c16,(k-3)*.161,.274,k%2*.147,.167,.398,.166)
  tics.push(t=>{glow.intensity=lit?5+sin(t*8):0;flame.visible=lit;flame.children.forEach((o,k)=>o.scale.y=.359+.141*sin(7*t+k*4))})
  area(3,-2.83,()=>lit?'熄灭壁炉':'点燃壁炉',()=>{lit=!lit;toast(lit?'炉火暖起来了':'炉火熄灭了')})
  couch(-3.28,.23)
  let c=group(scene,3.4,0,.424);block(3.4,.424,1.82,1.064)
  box(c,wood,0,.357,0,1.83,.699,1.11);box(c,dark,0,.705,0,1.59,.042,.892)
  let lid=group(c,0,.74,-.534);box(lid,oak,0,.106,.53,1.84,.286,1.092)
  for(let i of [-1,1]){box(lid,brass,i*.636,.128,.536,.09,.315,1.133);box(c,brass,i*.636,.371,.56,.099,.681,.036)}
  box(lid,brass,0,.016,1.09,.215,.306,.051)
  let prize=group(c,0,.65,.111),open=false
  for(let i=0;i<5;i++){let a=i*1.257;ball(prize,brass,.183*sin(a),.183*cos(a),0,.154,.291,.111).rotation.z=-a}
  area(3.4,.878,()=>open?'合上木箱':'打开木箱',()=>{open=!open;if(open){chime([392,523,659,784,1046]);toast('箱子里藏着一颗金星！')}})
  tics.push(t=>{lid.rotation.x+=((open?-1.67:0)-lid.rotation.x)*.14;prize.visible=lid.rotation.x<-.78;prize.position.y=1.303+.097*sin(t*3);prize.rotation.y=t*1.75})
 }
 scene.traverse(o=>{if(o.isMesh){o.receiveShadow=true;o.castShadow=true}})
 return {scene,home:h,
  floor(x,z){return Math.abs(x)<4.53&&Math.abs(z)<4.078&&!blocks.some(([a,b,w,d])=>Math.abs(x-a)<w&&Math.abs(z-b)<d)},
  close(x,z){if(Math.abs(x)<1.27&&z>2.77)return {title:'出门'};return points.find(a=>Math.hypot(x-a.x,z-a.z)<a.range)},
  update(t,yaw,cam){
   walls.forEach((p,i)=>p.visible=cos(yaw-i*PI/2)>-.12)
   for(let f of tics)f(t,yaw)
  }}
}
