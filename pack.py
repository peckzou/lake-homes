import numpy as np,struct,json,gzip,base64
from scipy.spatial.transform import Rotation
from scipy.ndimage import distance_transform_edt as dist
from PIL import Image,ImageDraw
f=open('V2/Lake_V2.glb','rb');f.seek(12);l=struct.unpack('<I',f.read(4))[0];f.read(4);d=json.loads(f.read(l));f.read(8);buf=f.read()
def read(a):
 a=d['accessors'][a];v=d['bufferViews'][a['bufferView']]
 n=3 if a['type']=='VEC3' else 1
 return np.frombuffer(buf,{5126:'f',5123:'H',5125:'I'}[a['componentType']],n*a['count'],v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
def trans(i):
 n=d['nodes'][i];M=np.eye(4);M[:3,:3]=Rotation.from_quat(n.get('rotation',[0,0,0,1])).as_matrix()*n.get('scale',[1,1,1]);M[:3,3]=n.get('translation',[0,0,0])
 for j,p in enumerate(d['nodes']):
  if i in p.get('children',[]):return trans(j)@M
 return M
N=1280;R=16
im=Image.new('L',(N,N));obs=im.copy();dr=ImageDraw.Draw(im);ob=ImageDraw.Draw(obs)
def uv(x,z):return ((x+60)*R,(z+38)*R)
def circle(x,z,r):ob.ellipse([uv(x-r,z-r),uv(x+r,z+r)],fill=1)
def rect(x,z,w,h):ob.rectangle([uv(x-w,z-h),uv(x+w,z+h)],fill=1)
for args in [(0,0,2.37,2.57),(-23,4.5,2.57,2.36),(-45,3.46,2.05,1.96),(-4.28,2.02,1.62,1.43),(2.14,4.55,.84,1.24),(2.56,7.07,1,.48),(-23.46,1.74,1.24,.52),(-14.5,13.14,.39,.44)]:rect(*args)
for args in [(-2.09,8.95,.69),(-21.38,7.99,1.36),(-19.1,7.98,.74),(-18.73,-1.11,.73),(-19.86,-1.38,.72),(-23.67,-12,.28),(-21.33,-12,.28),(1.47,6.66,.45),(-1.95,2.98,.45)]:circle(*args)
raw=bytearray();meta=[]
for k,m in enumerate(d['meshes']):
 if k in [60,86,87] or m['name'].startswith('Meadow'):continue
 V=[];F=[];cnt=0;nodes=[]
 for i,n in enumerate(d['nodes']):
  if n.get('mesh')!=k:continue
  M=trans(i);nodes.append(M.T.flatten().round(6).tolist());x,y,z=M[:3,3]
  if k in (14,15,16,65,17,18,27):circle(x,z,(.64 if k in (14,15,16,65) else .77)*M[1,1])
 for p in m['primitives']:
  A=p['attributes'];v=read(A['POSITION']);n=read(A['NORMAL']);idx=read(p['indices']).astype('I').flatten()
  col=d['materials'][p['material']]['pbrMetallicRoughness']['baseColorFactor'][:3]
  if k in (0,2,4,6,61,63,70,8,10,12,68) or k in range(39,55) and 'Clover heart' in m['name']:
   a=(v@M[:3,:3].T+M[:3,3])[idx].reshape(-1,3,3)
   for tri in a[a[:,:,1].min(axis=1)>-.045]:
    dr.polygon([uv(x,z) for x,y,z in tri],fill=2 if k in (8,10,12,68) else 3 if k==63 else 1)
  V.append(np.hstack([(v*512).round().astype('<i2').view('u1'),(n*127).round().astype('i1').view('u1'),np.tile(np.round(np.power(col,1/2.2)*255).astype('u1'),(len(v),1))]))
  F.append(idx+cnt);cnt+=len(v)
 raw.extend(np.vstack(V).tobytes());ids=np.concatenate(F);raw.extend(ids.tobytes());meta.append([k,cnt,len(ids),nodes])
g=np.array(im);stairs=(slice(38*R+int(6.65*R),38*R+int(9.27*R)),slice(int(15.84*R),int(17.15*R)))
high=dist(g!=3);land=g>0
walk=land&(dist(land)>2)&(np.array(obs)==0)&((high>3)|(g==3))
walk[stairs]=1;g[stairs]=4
depth=np.minimum(255,dist(~land)*5).astype('u1');raw.extend(np.where(walk,g,0).astype('u1').tobytes());raw.extend(depth.tobytes())
for pos in [(0,10),(0,14),(-2.45,11.25),(-11,4.5),(-22.5,-6)]:
 x,y=map(int,uv(*pos));print(pos,g[y,x],walk[y,x],depth[y,x])
open('data','w').write(base64.b64encode(gzip.compress(raw,6)).decode());json.dump(meta,open('mesh.json','w'));print(len(raw))
