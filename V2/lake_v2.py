import bpy as b, math, random as r
from math import *
from mathutils import Vector, Euler
r.seed(22)
u=r.uniform; pick=r.choice
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
mats={}
def mat(c):
 if c not in mats:
  m=b.data.materials.new(c);m.use_nodes=True
  col=tuple((int(c[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
  m.diffuse_color=col
  p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=col
  if c=='238b88':p.inputs['Roughness'].default_value=.26
  mats[c]=m
 return mats[c]
V=[];F=[];C=[];smooth=[]
def finish(name,bev=0):
 mesh=b.data.meshes.new(name);mesh.from_pydata(V,[],F);mesh.update()
 colors=list(dict.fromkeys(C))
 for c in colors:mesh.materials.append(mat(c))
 for f,c,s in zip(mesh.polygons,C,smooth):f.material_index=colors.index(c);f.use_smooth=s
 o=b.data.objects.new(name,mesh);group.objects.link(o)
 if bev:
  mod=o.modifiers.new('Soft edges','BEVEL');mod.width=bev;mod.segments=3
 V.clear();F.clear();C.clear();smooth.clear()
 return o
def shape(p,d,c,rings,n=10,rot=(0,0,0),soft=True,phase=0):
 a=len(V);M=Euler(rot).to_matrix()
 def face(f,s=False):F.append(f);C.append(c);smooth.append(s)
 for j,(z,w) in enumerate(rings):
  for i in range(n):
   t=2*pi*i/n+phase
   V.append(Vector(p)+M@Vector((d[0]*cos(t)*w,d[1]*sin(t)*w,d[2]*z)))
   if j:
    k=a+n*(j-1)+i;l=a+n*(j-1)+(i+1)%n
    face((k,l,l+n,k+n),soft)
 face(tuple(reversed(range(a,a+n))));face(tuple(range(len(V)-n,len(V))))
def ball(x,y,z,a,h,w,c,tilt=0,t=0,n=9):
 shape((x,y,z),(a,h,w),c,[(sin(i*.5),cos(i*.5)) for i in range(-3,4)],n,(0,tilt,t))
def box(x,y,z,a,h,w,c,t=0):
 shape((x,y,z),(a*.707107,h*.707107,w/2),c,[(-1,1),(1,1)],4,(0,0,t),False,pi/4)
def rod(p,q,a,c,end=1,n=10):
 v=Vector(q)-Vector(p)
 shape(p,(a,a,v.length),c,[(0,1),(1,end)],n,v.to_track_quat('Z','Y').to_euler())
wood='83472d';oak='bc7745';gold='ffbb34';cream='fff0ba';red='ba4027';dark='532e24'
greens=['267348','408d39','68ac39','98c937']
def flower(x,y,z,c,size=.09):
 rod((x,y,z),(x,y,z+size*3),size*.14,greens[0],1,5)
 for i in range(5):
  t=i*1.257
  ball(x+size*cos(t),y+size*sin(t),z+size*3,size*.86,size*.65,size*.54,c,0,t,6)
 ball(x,y,z+size*3.4,size*.66,size*.66,size*.55,gold,n=6)
import os
from mathutils import Matrix
base=os.path.dirname(os.path.abspath(__file__))
def section(s):
 global group
 group=b.data.collections.new(s);S.collection.children.link(group)
def face(f,c,s=True):F.append(f);C.append(c);smooth.append(s)
def instance(o,x,y,z=0,h=1,t=0):
 a=o.copy();group.objects.link(a);a.location=(x,y,z);a.scale=(h,h,h);a.rotation_euler.z=t;return a
def patch(x,y,z,w,d,c,t=0):
 ball(x,y,z,w,d,.007,c,0,t,7)
def leaf(x,y,z,L,W,t,s,c,vein=False):
 # curled blade, petiole to tip
 a=len(V);A=Vector((cos(t),sin(t),0));B=Vector((-sin(t),cos(t),0));P=Vector((x,y,z))
 for i,w in enumerate([.05,.78,1,.76,.035]):
  q=i*.25
  mid=P+A*(q*L*cos(s))+Vector((0,0,L*(sin(s)*q+.14*sin(q*pi))))
  for j in [-1,0,1]:
   V.append(mid+B*(W*w*j)-Vector((0,0,abs(j)*W*w*.34)))
  if i:
   for j in [0,1]:
    k=a+3*i+j;face((k-3,k,k+1,k-2),c)
 if vein:rod(V[a+1],V[a+7],W*.05,'e5ea8e',.35,5)
def daisy(x,y,z,R,c,ang=-pi/2,tilt=1.12):
 M=Euler((0,tilt,ang)).to_matrix();P=Vector((x,y,z))
 for i in range(10):
  t=i*pi/5;A=M@Vector((cos(t),sin(t),0));B=M@Vector((-sin(t),cos(t),0));D=M@Vector((0,0,1))
  a=len(V)
  for j,(l,w) in enumerate([(.14,.08),(.61,.215),(.91,.165),(1,.025)]):
   for k in [-1,0,1]:V.append(P+R*(A*l+B*k*w+D*(l*l*.21+.05*abs(k))))
   if j:
    for k in [0,1]:
     q=a+3*j+k;face((q-3,q,q+1,q-2),c)
 ball(*P,R*.33,R*.33,R*.22,'d98026' if c=='ffdc39' else 'ffbf22',tilt,ang,9)
def stem(x,y,z,h,R,c):
 rod((x,y,z),(x,y,z+h),h*.029,'569421',.7,6)
 for j in range(3):leaf(x,y,z+h*(.14+j*.19),h*.52,h*.135,j*2.6,.47,pick(['7cba33','55922b','9bc02a']))
 daisy(x,y,z+h,R,c,u(-2.3,-.85),u(.45,1.24))
def pot(x,y,z,R,c):
 shape((x,y,z),(R,R,R),c,[(0,.58),(.09,.75),(.55,1),(.91,.98),(1.14,.79),(1.2,.94),(1.34,.94),(1.37,.74),(1.12,.69)],24)
 rod((x,y,z+R*1.12),(x,y,z+R*1.23),R*.72,'553a27')
def rock(x,y,R):
 shape((x,y,0),(R,R*u(.62,1.2),R),pick(['938671','988e79','b5aa8d','726754']),[(-.13,.86),(.41,1),(.88,.62),(1,.31)],6,(u(-.3,.3),u(-.3,.3),u(0,6)),False)
def rim(x,y,z,R,a,c,axis='y'):
 for i in range(24):
  def pt(t):
   A=R*cos(t*pi/12);B=R*sin(t*pi/12)
   return (x+A,y,z+B) if axis=='y' else (x,y+A,z+B)
  rod(pt(i),pt(i+1),a,c,1,8)
def post(x,y,h=.4):
 rod((x,y,-.06),(x,y,h),.101,wood,.91)
 rod((x,y,h),(x,y,h+.018),.092,'ecba70')
def ground(cells,scale,name,z=0,depth=1,c='77bf42'):
 # single continuous shoreline, radiused inside and outside corners
 edges={}
 for x,y in cells:
  pts=[(round(x+i*scale/2,4),round(y+j*scale/2,4)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  for p,q in zip(pts,pts[1:]+pts[:1]):
   if (q,p) in edges:del edges[q,p]
   else:edges[p,q]=1
 link=dict(edges.keys());P=[];p=next(iter(link))
 while p in link:P.append(Vector(p));p=link.pop(p)
 assert not link and (Vector(p)-P[0]).length<.0001,name
 border=[]
 for i,p in enumerate(P):
  U=(p-P[i-1]).normalized();W=(P[(i+1)%len(P)]-p).normalized()
  if (U-W).length<.1:continue
  for j in range(6):
   t=j/5;d=(U*(1-t)+W*t).normalized()
   border.append((p+scale*.24*(W*t*t-U*(1-t)**2),Vector((d.y,-d.x))))
 n=len(border)
 for j,(h,w,col) in enumerate([(-depth,-.1,'89552d'),(-.37,-.065,'ba7137'),(-.25,-.07,'e6a850'),(-.24,.006,'754a20'),(-.13,.037,'559333'),(-.045,.018,c),(0,-.065,c)]):
  for p,d in border:
   v=p+d*w;V.append((v.x,v.y,z+h))
  if j:
   for k in range(n):
    a=(j-1)*n+k;b1=(j-1)*n+(k+1)%n;face((a,b1,b1+n,a+n),col)
 face(tuple(reversed(range(n))),'89552d',False);face(tuple(range(len(V)-n,len(V))),c,False)
 finish(name)
def island(x,y,rows,name,z=0):
 cells=[(x+i*1.5,y+j*1.5) for j,k in enumerate(rows) for i in range(-k,k+1)]
 ground(cells,1.5,name,z,1+z)
 for X,Y in cells:
  for j in range(5):
   a=X+u(-.66,.66);d=Y+u(-.66,.66)
   patch(a,d,z+.005,u(.035,.156),u(.025,.093),pick(['9ad044','6ab341','92ce55','66ac36']),u(0,6))
   if j==0:
    for k in range(3):leaf(a,d,z,.13,.029,k*2,.77,'9ddc43')
 finish('Meadow • ground cover')
section('01   |   Shoreline')
island(0,-10.5,[1,2,3,4,5,5,6,6,6,5,5,4,3,2,1],'Orchard island')
island(-22.5,-9,[2,3,4,4,4,4,4,3,2],'Tea island')
island(-22.5,10.5,[1,2,2,2,1],'Sprout island')
island(0,-30,[3,5,6,7,6,5,4,2],'South bank')
def bridge(x,y,X,Y):
 t=atan2(Y-y,X-x);L=hypot(X-x,Y-y);N=round(L/.39)
 for i in range(N):
  d=(i+.5)*L/N;Z=.013+.118*sin(pi*d/L)
  px=x+cos(t)*d;py=y+sin(t)*d
  box(px,py,Z,L/N-.017,u(1.29,1.39),.154,pick(['c88d50','cd9455','c4894c','d6a064']),t)
  for s in [-.49,.49]:
   a=px-sin(t)*s;h=py+cos(t)*s
   rod((a,h,Z+.075),(a,h,Z+.09),.032,dark,1,6)
 finish('Cedar • bridge deck',.028)
 for s in [-.52,.52]:
  for i in range(8):
   def p(j):return (x+(X-x)*j/8-s*sin(t),y+(Y-y)*j/8+s*cos(t),-.115+.118*sin(pi*j/8))
   rod(p(i),p(i+1),.083,wood)
  for d in [-.23,L+.23]:post(x+d*cos(t)-s*sin(t)*1.55,y+d*sin(t)+s*cos(t)*1.55,.24)
 finish('Cedar • stringers')
bridge(-15.81,-4.5,-8.18,-4.5);bridge(0,-11.17,0,-18.82);bridge(-22.5,3.7,-22.5,9.81)
section('02   |   Nursery')
forest=[]
def crown(x,y,z,R,pal,layers=4):
 ball(x,y,z,R*.88,R*.88,R*.76,pal[0])
 for j in range(layers):
  t=j/(layers-1);a=(.67-.5*t*t)*R;N=round(16-9*t)
  for k in range(N):
   ang=2*pi*(k+.4*j)/N
   leaf(x+a*cos(ang),y+a*sin(ang),z+R*(.03+.83*t),R*u(.47,.63),R*(.25-.06*t),ang,-1+.37*t+u(-.13,.13),pick(pal[max(0,j-1):j+1]))
def tree(kind):
 T=['335b34','356937','427c39','54893a','69a13b']
 if kind==1:T=['2f622e','3d7330','478337','699d35','8fb838']
 if kind==2:T=['34752d','4a892e','609b31','7eb334','99ce39']
 if kind==3:T=['a05b1e','d58021','f7a833','ffcc38','ffdf54']
 shape((0,0,0),(1,1,1),'723c25',[(0,.54),(.38,.365),(1.53,.29),(2.6,.18),(3.9,.07)],9,(0,.07,0),False)
 for i in range(5):
  t=i*2.4;rod((.1,0,1.17+.19*i),(1.18*cos(t),1.18*sin(t),2.68+.19*i),.195,'713920',.47,7)
  rod((0,0,.44),(.66*cos(t),.66*sin(t),.012),.19,'713920',.4,7)
 if kind in [0,1]:
  crown(.16,0,3.36,1.84,T,5)
  crown(.2,0,4.18,1.19,T,4)
  for i in range(3):
   t=i*2.094;crown(1.08*cos(t),1.08*sin(t),2.85,.86,T)
  if kind==1:
   for i in range(24):
    a=i*2.4;z=2.65+i*.106;d=1.77-.51*max(z-3.38,0)**1.5
    rod((.13+(d-.75)*cos(a),(d-.75)*sin(a),z-.39),(.13+d*cos(a),d*sin(a),z),.028,"52813b",1,6)
    for jj in [-1,1]:leaf(.13+(d-.21)*cos(a),(d-.21)*sin(a),z-.17,.398,.135,a+jj*.84,-.31,"649936")
    daisy(.13+d*cos(a),d*sin(a),z,.32,'ffdc39',a,1.35-.3*(z-3.2))
 else:
  for i in range(6):
   t=i*2.4;d=1.13 if i<5 else .1;crown(d*cos(t),d*sin(t),2.74+.24*i,1.01,T,3)
 forest.append(finish(['Bay laurel','Golden blossom','Pruned elm','Autumn maple'][kind]))
for k in range(4):tree(k)
shrubs=[]
for pal in [['23583c','39834b','4b9945','6bb143'],['a62737','c3362e','dd5423','f58928'],['457d25','68a52e','8bb934','a7cf36']]:
 crown(0,0,.29,.81,pal);shrubs.append(finish('Shrub'))
for a in forest+shrubs:group.objects.unlink(a)
def plant(x,y,k=0,h=1,z=0):return instance(forest[k],x,y,z,h,u(0,6))
def bush(x,y,k=0,h=1,z=0):return instance(shrubs[k],x,y,z,h,u(0,6))
section('03   |   Woodland')
for y,row in [(1,[-7.4,-4.25,4.3,7.7]),(4,[-6.4,-3.1,0,3.3,6.8]),(6.65,[-4.1,-.85,2.45,5.25]),(9.1,[-1.7,1.6])]:
 for x in row:plant(x,y,1 if y==1 and abs(x)<5 else pick([0,0,0,2]),u(.91,1.23))
plant(6.6,-2.25,2,1.06);plant(-7,-1.9,2,.92)
for x,y,k,h in [(-26.3,-6.8,1,1),(-27.2,-3,0,1),(-26.5,.46,0,.93),(-23.4,1.13,2,.94),(-20.48,1.35,2,.78),(-24.6,14.8,0,.79),(-21,15,2,.89),(-24.66,12,2,.71)]:plant(x,y,k,h)
for i in range(17):
 a=i*.392;bush(6.3*cos(a),5.4+3*sin(a),pick([0,2]),u(.68,1.24))
for x in [-6.2,-4.7,4.7,6.2]:plant(x,-23,pick([0,2]),1)
def cottage(main):
 section('04   |   Clover Cottage' if main else '05   |   Tea Cottage')
 x=0;y=0
 # timber frame
 box(0,0,1.09,3.84,3.84,2.18,'ab6032')
 rod((0,-1.911,1.86),(0,1.92,1.86),1.9,'ae5b30',1,48)
 for i in [-1,1]:
  box(i*1.76,-1.96,1.08,.32,.24,2.16,'713820')
  rod((i*1.88,0,1.26),(i*1.98,0,1.26),.59,'ffde80',1,24)
  rim(i*2,0,1.26,.59,.087,wood,'x')
  for j in range(2):box(i*2.02,0,1.26,.12,1.15 if j else .074,.074 if j else 1.15,wood)
 for i in range(14):
  t=i*pi/14;d=t+pi/14
  rod((1.79*cos(t),-2.014,1.8+1.79*sin(t)),(1.79*cos(d),-2.014,1.8+1.79*sin(d)),.154,'773621')
 finish('Timber frame',.047)
 for r0,c,Y in [(1.29,'5c301d',-2.01),(1.17,'a8b73a' if main else 'ead5a1',-2.11),(1.014,'9d3021' if main else 'd59546',-2.2)]:
  box(0,Y,.985,r0*2,.14,1.95,c);rod((0,Y+.07,1.94),(0,Y-.058,1.94),r0,c,1,42)
 box(0,-2.48,.094,2.41,.67,.19,'b99767')
 if main:
  for w,h,Y,c in [(1.55,.8,-2.29,'842b1b'),(1.44,.69,-2.315,'ce5429'),(1.32,.57,-2.34,'b23d24')]:box(0,Y,.76,w,.056,h,c)
  box(0,-2.35,1.31,.64,.09,.13,'ffbd48')
  for i in range(4):
   t=pi/2*i+.27
   for R,Y,c in [(.376,-2.298,'e6bb3b'),(.309,-2.34,'493322')]:
    rod((.317*cos(t),Y+.06,2.1+.317*sin(t)),(.317*cos(t),Y,2.1+.317*sin(t)),R,c,1,24)
   ball(.27*cos(t),-2.385,2.1+.27*sin(t),.218,.065,.097,'b5c839',-t,0)
  ball(0,-2.415,2.1,.097,.071,.097,gold)
 else:
  for i in range(-3,4):box(i*.26,-2.272,.94,.018,.025,1.64,'b6763b')
  rod((0,-2.29,2.1),(0,-2.33,2.1),.629,'ffdd76',1,32)
  rim(0,-2.36,2.1,.629,.064,wood)
  for i in range(2):box(0,-2.4,2.1,1.23 if i else .075,.067,.075 if i else 1.23,wood)
 ball(-.787,-2.42,1.21,.116,.154,.137,gold)
 ball(-.647,-2.536,1.148,.243,.068,.095,'ffd95c',.53)
 rod((0,-2.08,3.53),(0,-2.52,3.53),.053,wood)
 for Z,R,c in [(3.45,.19,'88882c'),(3.26,.143,'ffdc65'),(3.1,.18,'716423')]:rod((0,-2.49,Z),(0,-2.49,Z+.17),R,c)
 finish('Door • brass and glass',.027)
 # vaulted living roof
 rod((0,-1.878,1.91),(0,1.976,1.91),2.042,'548537',1,48)
 if main:
  for i in range(-5,6):
   t=i*.328;A=Vector((sin(t),0,cos(t)));B=Vector((cos(t),0,-sin(t)))
   for j in range(9):
    y=-2.05+j*.531+(i%2)*.178
    p=Vector((0,y,1.93))+A*(2.24-abs(i)*.027)
    a=len(V)
    col=pick([['c1d948','afd033'],['b9db44','add63a'],['98ca3c','a7cb3a'],['87bb32','85c43f'],['6ba633','6fad32'],['4e902e','63a939']][abs(i)])
    for k,w in enumerate([.11,.67,.94,1,.83,.43,.04]):
     for q in range(-3,4):
      v=q/3
      V.append(p+B*((k-3)*.212*(1 if i>=0 else -1))+Vector((0,.468*w*v,0))+A*(.207*sin(pi*k/6)-.177*v*v*w-.1*k/6))
      if k and q>-3:
       m=len(V)-1;f=(m-8,m-1,m,m-7);face(f if i>=0 else f[::-1],col)
  for j in range(-6,7):
   t=j*.25
   for k in [0,1]:
    a=t-.112*k
    R=2.077-.226*k
    ball(R*sin(a),-2.318-.159*k,1.95+R*cos(a),.369,.15,.421,(['b5d943','add440','a6ca32','94bf33','7abb38','6eb134','5d982d'] if not k else ['c9e754','bbd845','aed439','9fc933','8fc535','7fb532','65a12e'])[abs(j)],a+.19,0,14)
  finish('Roof • overlapping leaves')
  rod((-1.31,.08,2.8),(-1.31,.08,4.66),.309,'839f32')
  for z in [3.95,4.57,4.7]:rod((-1.31,.08,z),(-1.31,.08,z+.108),.401,'b1bd3b')
  rod((-1.31,.08,4.8),(-1.31,.08,4.815),.261,dark)
 else:
  rod((0,-1.947,2.02),(0,2.21,2.02),2.19,'8bd540',1,56)
  # keep facade clear below grass cap
  for j in range(-18,19):
   a=1.56*j/18
   ball(2.067*sin(a),-1.956,2.01+2.067*cos(a),.217,.196,.158,'8bd540',a)
  for i in range(39):
   t=u(-1.38,1.38);daisy(2.19*sin(t),u(-1.96,2),2.02+2.19*cos(t),.119,cream,0,t)
  for x,y,w,d in [(-1.28,.06,.19,.94),(-1.99,.06,.19,.94),(-1.635,-.31,.62,.18),(-1.635,.43,.62,.18)]:
   box(x,y,3.66,w,d,1.71,'ad9f7e');box(x,y,4.44,w+.107,d+.089,.245,'d5c499')
 finish('Chimney and roof trim')
 if not main:
  for o in group.objects:o.matrix_world=Matrix.Translation((-23,-4.5,0))@Matrix.Rotation(pi/2,4,'Z')
cottage(True);cottage(False)
section('06   |   Inlaid paths')
def paving(x,y,w,d,style):
 t=u(-.04,.04)
 if style==0:
  for i in range(4):
   for j in range(3):
    a=x+(j-1)*w/3;h=y+(i-1.5)*d/4
    box(a,h,.023,w/3-.02,d/4-.015,.054,pick(['a24d39','b56143','a95337','bf7048']),t)
 else:
  for i in range(3):
   for j in range(3):
    a=x+(j-1)*w/3;h=y+(i-1)*d/3
    shape((a,h,.022),(w*.184,d*.187,.034),pick(['af806b','b58567','c4957a','ad7660','c6a08a']),[(-1,.93),(.74,1),(1,.87)],8,(0,0,u(-.15,.15)),False,.39)
 for j in range(42):
  a=u(-w*.58,w*.58);h=u(-d*.58,d*.58)
  if abs(a)<w*.41 and abs(h)<d*.41:continue
  patch(x+a,y+h,.059+u(.001,.006),u(.055,.175),u(.041,.124),pick(['6fb43a','ace049','97b839','b9d547','528131']),u(0,6))
  if j%4==0:daisy(x+a,y+h,.081,.078,pick(['ac95ef','ffe677','f7b9db']),0,0)
for j in range(6):paving(0,-3.25-1.419*j,1.93,1.18,j%2)
for j in range(4):paving(-1.98-1.741*j,-4.5,1.52,1.65,(j+1)%2)
for j in range(3):paving(-19.68+1.45*j,-4.5,1.19,1.89,j%2)
finish('Mossy terracotta and cobbles')
section('07   |   Kitchen garden')
for x,y,k,h in [(-2.86,-8,0,.91),(2.34,-8.6,1,.9),(-4.23,-6.94,1,.97),(-6.4,-5.98,0,1.02),(-7.14,-3.13,2,.97),(4.52,-5.21,1,.96),(4.99,-3.72,0,1.19),(3.58,-2.68,0,.87),(-5.66,-1.29,0,.96),(-16.87,-6.34,2,.95),(-16.84,-2.61,2,.96),(-24.9,-8.31,0,.88)]:bush(x,y,k,h)
for x,y in [(-1.45,-9.73),(-1.66,-9.32),(-1.21,-8.9),(-4.01,-5.72),(-3.46,-5.68),(-2.36,-5.69),(-1.47,-3.33),(-5.6,-5.6),(-16.91,-5.58),(-17.7,-2.51),(-20.48,-1.74)]:
 rock(x,y,u(.27,.499))
finish('Sandstone')
for x,y in [(-6.29,-2.99),(-6.29,-2.37),(-6.29,-1.75),(-5.67,-2.99),(-5.05,-2.99),(3.24,-7.48),(3.77,-7.48),(4.3,-7.48),(-16.29,-3.34),(-16.29,-2.72),(-16.29,-2.10),(-16.29,-5.75),(-16.29,-6.37),(-16.29,-6.99)]:
 post(x,y,.69)
for x,y,t in [(-5.66,-2.99,0),(-6.29,-2.37,pi/2),(3.77,-7.48,0),(-16.29,-2.72,pi/2),(-16.29,-6.37,pi/2)]:
 for h in [.23,.51]:box(x,y,h,1.38,.081,.115,oak,t)
finish('Split rail fence',.025)
for X in [-5.08,-3.56]:
 box(X,-2.04,.041,1.37,2.23,.12,'90502b')
 for Y in [-2.67,-1.64]:
  rod((X,Y,.12),(X,Y,1.54),.041,wood)
  for i in range(8):
   t=i*2.4;z=.24+i*.143
   leaf(X,Y,z,.53,.168,t,.24,'458831')
   if i%2==0:
    x=X+.338*cos(t);y=Y+.338*sin(t)
    ball(x,y,z+.137,.197,.187,.194,pick(['d8311e','fb4b21','ec6232']))
    for k in range(5):leaf(x,y,z+.319,.135,.051,k*1.257,-.29,'428038')
finish('Tomato vines')
def gardener(x,y):
 rod((x,y,0),(x,y,1.39),.06,wood)
 shape((x,y,.53),(.25,.212,.58),'429590',[(0,1),(.87,.87),(1,.51)],10)
 rod((x-.54,y,.87),(x+.54,y,.98),.089,'d3963b')
 ball(x,y,1.25,.288,.29,.27,'e6bc81')
 for i in [-1,1]:ball(x+.11*i,y-.269,1.24,.023,.024,.036,dark)
 shape((x,y,1.4),(1,1,1),'eab44d',[(0,.473),(.051,.493),(.11,.263),(.25,.205),(.29,.109)],18)
 rod((x,y,1.5),(x,y,1.56),.276,'b75428',.85)
gardener(-4.21,-3.18)
finish('Straw sentinel')
for x,y,c in [(-1.95,-2.98,'eaa42d'),(-2.6,-1.88,'a45632'),(-2.09,-8.95,'578888'),(1.47,-6.66,'8cac59'),(3.55,-5.11,'d67939')]:
 R=.559 if y==-8.95 else .327
 pot(x,y,0,R,c)
 if R>.5:
  for k in range(7):
   t=k*2.39;h=u(.99,1.85);X=x+.51*cos(t);Y=y+.51*sin(t)
   rod((x,y,.61),(X,Y,h),.018,'588340',.8,6)
   if k==3:ball(X,Y,h,.144,.14,.219,'f88da1')
   else:ball(X,Y,h,.352,.33,.041,'99bb47',u(-.66,.68),t)
 elif x==-1.95:
  for k in range(13):leaf(x,y,.39,u(.55,1.11),.172,k*2.4,u(.37,1.4),pick(['88a63b','47823b','bddc4f']),True)
 else:
  for k in range(6):stem(x+u(-.16,.16),y+u(-.16,.16),R*1.21,u(.47,1.17),.199,pick(['faf4cd','ad7ad9'] if x<0 else ['ffda27','ffe631']))
finish('Potted lotus • lavender • sunflowers')
def cart(x,y):
 for i in [-1,1]:
  X=x+i*.62
  rim(X,y,.479,.433,.072,'5a402b','x')
  for j in range(4):
   a=j*pi/4;rod((X,y-.39*cos(a),.479-.39*sin(a)),(X,y+.39*cos(a),.479+.39*sin(a)),.029,oak)
  rod((X,y+.93,.72),(X,y-1.361,.94),.058,'799735')
  rod((X,y+.7,.49),(X,y+.7,1.21),.068,'889c33')
 for i in range(6):box(x,y+(i-2.5)*.294,.71,1.24,.278,.118,'b4ae51')
 for k in [-1,1]:
  for d in [-1,1]:
   X=x+k*.282;Y=y+d*.431
   pot(X,Y,.77,.242,pick(['bd6d3c','669f89','f8d579']))
   for j in range(5):stem(X+u(-.12,.12),Y+u(-.12,.12),1.069,u(.25,.66),.14,pick([cream,'ff9862','f7676a']))
 finish('Florist’s handcart')
cart(2.14,-4.55)
def bench(x,y):
 for j in range(3):box(x,y+(j-1)*.208,.517,1.7,.195,.128,'b17b42')
 for s in [-1,1]:
  for q in [-1,1]:rod((x+s*.67,y+q*.234,0),(x+s*.67,y+q*.234,.47),.082,wood)
 finish('Garden bench',.029)
bench(2.56,-7.07)
for X,Y in [(-3.24,-7.89),(-5.45,-6.21),(-2.9,-2.66),(3.76,-3.67),(1.68,-3.04),(2.86,-6.13),(-16.9,-6.94),(-17.75,-2.11),(-24.16,-7.83),(-21.8,-.94),(-24.35,11.09),(-20.45,12.38)]:
 for i in range(9):stem(X+u(-.53,.53),Y+u(-.35,.35),0,u(.27,.62),u(.088,.185),pick([cream,'fff8e5','ffae69','ffee85','ff879a']))
for X,Y in [(-1.5,-10.33),(1.43,-10.33),(-7.59,-5.39),(-7.5,-3.59),(-16.73,-3.41),(-16.69,-5.49)]:
 for i in range(12):
  t=i*2.4;d=u(0,.26);daisy(X+d*cos(t),Y+d*sin(t),.31-.7*d,.119,pick(['c695fa','ffce55','fd9ea3','9399ff']),t,.69)
finish('Mixed borders')
section('08   |   Tea terrace')
def cafe(x,y):
 rod((x,y,0),(x,y,3.15),.045,wood)
 shape((x,y,2.31),(1.59,1.59,1),'394e21',[(0,1),(.155,1),(.7,.36),(.819,.08)],10,soft=False)
 for i in range(10):
  a=i*pi/5;rod((x,y,3.155),(x+cos(a)*1.59,y+sin(a)*1.59,2.466),.022,'93a850')
 rod((x,y,.822),(x,y,.943),1.01,oak,1,24)
 for i in [-1,1]:
  for j in range(4):
   X=x+i*1.27;Y=y+.19*(j-1.5);box(X,Y,.491,.765,.177,.073,'e1b773')
  for q in [-1,1]:
   for k in [-1,1]:rod((X+k*.367,Y-.28+q*.34,0),(X-k*.323,Y-.28+q*.34,.49),.049,oak)
   rod((X+.36*i,Y-.28+q*.34,.47),(X+.47*i,Y-.28+q*.34,1.19),.065,oak)
  box(X+.419*i,Y-.28,.923,.109,.72,.425,'f1cc89')
  rod((x+i*.65,y,.948),(x+i*.65,y+0.001,1.14),.089,cream,1.17)
 finish('Parasol and folding chairs')
cafe(-21.38,-7.99)
for x,y in [(-19.1,-7.98),(-18.73,1.11),(-19.86,1.38)]:
 shape((x,y,0),(1,1,1),'fae5b1',[(0,.67),(.95,.573),(1,.528)],16)
 pot(x,y,1,.232,'ba5e33')
 for i in range(6):stem(x+u(-.119,.119),y+u(-.118,.118),1.282,u(.245,.432),.128,pick([cream,'ff799b']))
stem(-17.74,-6.43,0,1.34,.49,'ffdc39')
finish('Tea and flowers')
for X in [-23.67,-21.33]:
 rod((X,12,0),(X,12,2.15),.132,wood)
 for j in range(3):rod((X,12,.4+j*.7),(X,12,.52+j*.7),.172,oak)
for j in range(13):
 t=j*pi/12;x=-22.5+1.17*cos(t);z=2.03+1.19*sin(t)
 ball(x,12,z,.38,.73,.41,pick(['91bd32','a3cb33','73ae22']))
 for k in range(5):leaf(x,11.5,z,.52,.18,k*1.26,-.89,'7fb533')
for i in range(9):patch(-22.51+u(-.62,.62),10.62+i*.369,.021,.86,.476,'bc7242')
finish('Vine pergola')
section('09   |   Clovers')
for X,Y in [(-13.4,-14.27),(11.2,-12.3),(-31.8,-2.01)]:
 for i in [-1,1]:
  for j in [-1,1]:
   x=X+i*.983;y=Y+j*.983
   ground([(x,y),(x+i*1.33,y),(x,y+j*1.33)],1.33,'Clover heart')
   if X==-13.4 and i==1 and j==1:
    bush(x+.4,y,2,.68)
   elif X!=-31.8:
    for t in range(2):
     a=x+t*i*.78;pot(a,y,0,.194,'c9844b')
     for k in range(5):stem(a+u(-.09,.09),y+u(-.12,.12),.25,u(.28,.5),.12,pick([cream,'fcaacc','c69afa']))
    finish('Clover planters')
section('09B   |   Meadow edges')
for X,Y in [(-7.64,-.49),(-5,-.33),(4,-.33),(5.74,-2.46),(6.27,-3.61),(7.46,-1.28),(5.31,-4.1),(-3.48,.53),(-24.61,-1.51),(-25.45,-7.421),(-26.03,-3.43),(-23.63,.82),(-20.81,1.51)]:
 bush(X,Y,pick([0,2]),u(.69,1.12))
 for k in range(5):
  a=u(0,6);d=u(.43,.87)
  stem(X+d*cos(a),Y+d*sin(a),0,u(.36,.87),.136,pick(['fff2ca','ffde5e','fffcec']))
finish('Understory')
for X,Y in [(-6.28,-6.67),(-3.51,-7.67),(2.83,-7.79),(1.53,-9.46),(-2.49,-8.84),(5.9,-4.44),(-18.47,-6.58),(-18.83,-3.16),(-23.1,-7.43),(-17.48,-3.14),(-21.11,-1.42)]:
 for i in range(21):
  a=X+u(-.41,.41);d=Y+u(-.39,.39)
  for k in range(4):leaf(a,d,.015,.177,.056,k*pi/2,.21,pick(['9cce40','62a034','5d9b31','8cc434']))
  if i%4==0:daisy(a,d,.171,.078,pick(['fff5ab','f5bfa2','f3d66a']),0,0)
finish('Clover ground cover')
section('10   |   Rowboat')
shape((-5.75,-12.24,-.61),(1.42,.584,.573),'9c6238',[(0,.6),(.77,1),(.94,1),(.94,.87),(.21,.55)],16,(0,0,.23))
for i in [-1,1]:box(-5.75+i*.51,-12.24+i*.119,-.191,.29,.85,.109,'c38953',.23)
rod((-6.67,-11.69,-.025),(-4.72,-12.91,-.025),.043,'e6b670')
ball(-4.647,-12.949,-.033,.32,.111,.055,'b57c4a',0,-.59)
finish('Oak dinghy')
section('11   |   Autumn terrace')
island(-43.5,-10.5,[2,3,4,5,5,5,5,4,3,2],'Maple shore')
island(-45,-6,[2,3,3,3,3,2],'High meadow',1.42)
for x,y,z in [(-48,-4,1.42),(-48.3,-1.5,1.42),(-45.7,.72,1.42),(-42.37,.53,1.42),(-38.44,-2.52,0),(-37.9,-6.2,0),(-48.01,-7.64,0)]:plant(x,y,3,u(.83,1.12),z)
for i in range(9):box(-43.5,-9.02+.269*i,.079+i*.164,1.61,.311,.168,oak)
for i in range(2):
 for z in [0,.42]:box(-39.2+i*2.7,-5.71,z+.321,.31,4.51,.67,'b37839')
for i in range(15):
 x=-41.38+i*.088
 rod((x,-4.6,1.473),(x,-5.01,-.21),.084,pick(['6fc4c4','acdddb','6fc8c8']))
 ball(x,-5.06,.089,.132,.197,u(.098,.22),'caf5e3')
finish('Cascade and stairs')
# raised cabin with peaked roof
box(-45,-3.46,2.66,3.54,3.29,2.48,'c7873b')
for i in [-1,1]:
 shape((-45+i*1.01,-3.46,4.53),(2.04,3.03,.147),'87532c',[(-1,1),(1,1)],4,(0,i*.716,0),False,pi/4)
 for j in range(7):
  rod((-45,-5.46+j*.651,5.53),(-45+i*2.17,-5.46+j*.651,3.606),.176,'e4b14c')
for i in range(9):box(-45,-3.47,3.94+i*.163,3.54-i*.392,3.25,.18,'d39142')
box(-45,-5.17,2.364,1.57,.2,1.91,'387a54')
rod((-45,-5.33,3.23),(-45,-5.09,3.23),.782,'387a54',1,28)
rod((-45,-5.39,3.09),(-45,-5.31,3.09),.462,'ffdd76',1,24)
rim(-45,-5.419,3.09,.466,.075,wood)
for i in range(2):box(-45,-5.46,3.09,.917 if i else .066,.069,.066 if i else .917,wood)
finish('Maple lodge',.031)
for x,y in [(-46,-6),(-47,-6),(-43,-5.73),(-42.62,-2.88),(-42.7,-4.1)]:bush(x,y,1,.67,1.42)
bridge(-43.5,-11.18,-43.5,-18.92)
island(-43.5,-28.5,[4,5,5,5,4,3,2],'Sunset landing')
section('12   |   Distant banks')
for x,y in [(-11,47.5),(-32,49.1),(10,48.8),(-53,46),(31,46)]:
 ground([(x,y)],20.98,'High bank',2.42,4,'67b544')
 for j in range(8):plant(x-9+j*2.56,y-8.02+u(-.5,2),pick([0,2]),u(.82,1.28),2.42)
 for j in range(32):
  a=x-1.43+j*.093
  rod((a,y-10.582,2.43),(a,y-10.86,-.46),.082,pick(['83c4c3','81c6c9','a6d4cd']))
  ball(a,y-10.84,-.384,.182,u(.23,.51),.147,'c2ede3')
 finish('Waterfall')
section('13   |   Extras')
for i in range(4):paving(0,-19.81-i*1.59,1.84,1.44,1)
finish('South path')
for s in [-1,1]:
 for j in range(5):bush(s*(1.64+j*.91),-20.8-.38*j,2,.85)
for x,y in [(-20.02,-.14),(-19.7,-.5),(-20.43,.12),(-19.1,-.32)]:
 for i in range(12):leaf(x,y,0,.732,.117,i*.524,u(.3,1.49),'548337')
for x,y in [(-17.82,-7.88),(-20.46,-6.42),(-23.87,-7.31),(-18.1,.23),(-23.43,-1.61),(-18.6,-2.55)]:
 for i in range(6):stem(x+u(-.32,.32),y+u(-.38,.38),0,u(.22,.44),.105,pick([cream,'ff9b7b','ffdd5a']))
finish('Tea garden border')
# wheel by the stream
for y in [-1.99,-1.51]:
 rim(-23.47,y,1.19,1.097,.099,'c7843f')
 for j in range(8):
  t=j*pi/4;rod((-23.47,y,1.19),(-23.47+1.09*cos(t),y,1.19+1.09*sin(t)),.055,'d6994f')
for j in range(16):
 t=j*pi/8;rod((-23.47+1.09*cos(t),-2.13,1.19+1.09*sin(t)),(-23.47+1.09*cos(t),-1.373,1.19+1.09*sin(t)),.106,'e9b367',1,6)
finish('Mill wheel')
# crescent chair
for j in range(23):
 t=pi*.4+1.2*pi*j/22
 ball(-14.51+.78*cos(t),-13.14,.9+.78*sin(t),.098+.125*sin(pi*j/22),.48,.18,'ffbd35',-t)
box(-14.4,-13.14,.34,1.03,.93,.23,'48bbb1')
finish('Crescent seat')

section('11   |   Lake')
from mathutils.noise import noise
N=340
for j in range(N+1):
 for i in range(N+1):
  x=(i-N/2)*.249-8;y=(j-N/2)*.249-6
  V.append((x,y,-.48+.026*noise(Vector((x*1.38,y*2.54,1)))+.014*sin(y*8+x*.82)))
  if i*j:
   a=len(V)-1;face((a-N-2,a-N-1,a,a-1),'247666')
finish('Jade lake')
box(-8,-5,-.709,430,430,.34,'247666');finish('Horizon')
def vary(c,c1,c2,scale):
 m=mat(c);nd=m.node_tree.nodes;ln=m.node_tree.links.new
 p=nd.get('Principled BSDF');tex=nd.new('ShaderNodeTexCoord');n=nd.new('ShaderNodeTexNoise');ramp=nd.new('ShaderNodeValToRGB')
 tex.location=(-950,70);n.location=(-740,70);ramp.location=(-470,70)
 ln(tex.outputs['Object'],n.inputs['Vector']);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=3
 for e,col,pos in zip(ramp.color_ramp.elements,[c1,c2],[.22,.78]):e.color=mat(col).diffuse_color;e.position=pos
 ln(n.outputs['Fac'],ramp.inputs['Fac']);ln(ramp.outputs[0],p.inputs['Base Color'])
 return p
water=vary('247666','174945','437754',.136);water.inputs['Roughness'].default_value=.089;water.inputs['IOR'].default_value=1.48
vary('77bf42','46a538','9cdb54',.63)
vary('8bd540','68ab34','b7ed43',1.81)
for c in ['ffdd76','ffdc65','ffde80']:
 p=mat(c).node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(1,.496,.089,1);p.inputs['Emission Strength'].default_value=2
S.world=b.data.worlds.new('Clear afternoon');S.world.use_nodes=True
nd=S.world.node_tree.nodes;ln=S.world.node_tree.links.new;bg=nd['Background'];bg.inputs[0].default_value=(.67,.81,.96,1);bg.inputs[1].default_value=1.05
tex=nd.new('ShaderNodeTexCoord');sep=nd.new('ShaderNodeSeparateXYZ');ramp=nd.new('ShaderNodeValToRGB')
ln(tex.outputs[0],sep.inputs[0]);ln(sep.outputs[2],ramp.inputs[0])
for e,col,pos in zip(ramp.color_ramp.elements,[(.52,.93,1,1),(.037,.319,.83,1)],[.01,.32]):e.color=col;e.position=pos
sky=nd.new('ShaderNodeBackground');ln(ramp.outputs[0],sky.inputs[0]);mix=nd.new('ShaderNodeMixShader');lp=nd.new('ShaderNodeLightPath')
ln(lp.outputs[0],mix.inputs[0]);ln(bg.outputs[0],mix.inputs[1]);ln(sky.outputs[0],mix.inputs[2]);ln(mix.outputs[0],nd['World Output'].inputs[0])
b.ops.object.light_add(type='SUN',rotation=(.51,-.62,-.22))
sun=b.context.object;sun.data.energy=3.06;sun.data.angle=.153;sun.data.color=(1,.866,.69)
def cam(name,loc,focus,lens):
 b.ops.object.camera_add(location=loc);o=b.context.object;o.name=name;o.rotation_euler=(Vector(focus)-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens;o.data.clip_end=500;return o
cams=[cam('Lake',(-13,-48,33),(-8.3,-2.5,.28),39),cam('Clover',(0,-17.85,2.27),(0,-2,1.69),34),cam('Orchard',(-3.1,-31,20),(0,-1.23,.32),44),cam('Tea',(-7.7,-17,9),(-22.23,-3.62,.89),44),cam('Water',(-4,-25,.64),(0,-.4,1.75),36)]
cams.append(cam('Maple',(-28,-49,40),(-19.7,-2.35,0),31))
S.camera=cams[0]
S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=False;S.cycles.max_bounces=3
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
S.view_settings.view_transform='Khronos PBR Neutral'
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active;v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False;v.shading.color_type='MATERIAL'
b.context.preferences.filepaths.save_version=0
if os.getenv('TEST'):
 S.render.resolution_percentage=36;S.cycles.samples=2;S.cycles.max_bounces=2
 for i in os.getenv('TEST'):
  S.camera=cams[int(i)];S.render.filepath='/tmp/D'+i+'.png';b.ops.render.render(write_still=True)
else:
 b.ops.wm.save_as_mainfile(filepath=base+'/Lake_V2.blend',compress=True)
 for c in ['247666','77bf42','8bd540']:
  m=mat(c);p=m.node_tree.nodes.get('Principled BSDF');m.node_tree.links.remove(p.inputs['Base Color'].links[0])
 b.ops.export_scene.gltf(filepath=base+'/Lake_V2.glb',export_apply=True)
