# GLB -> paquete chico para el juego: posición 16 bits, normal 8 bits
import json,struct,numpy as np
T={5126:'<f4',5123:'<u2',5125:'<u4'};Kk={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def abre(r):
    global j,bi
    b=open(r,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);bi=b[28+n:]
def lee(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);k=Kk[a['type']];x=np.frombuffer(bi,T[a['componentType']],a['count']*k,o).reshape(-1,k)
    return x/65535. if a.get('normalized') else x
out=bytearray();ind={}
def pon(x):
    while len(out)%4:out.append(0)
    o=len(out);out.extend(x.tobytes());return o
# los autos que ahora son modelos adaptados (torino.py y ajenos.py) reemplazan a los de autos.py
OTROS={'patona','centella','zaino','sombra','remate','dona','rapido'}
for r in('autos.glb','torino.glb','ajenos.glb','ajenos2.glb','patona.glb'):
  abre(r)
  for nd in j['nodes']:
      if 'mesh' not in nd or r=='autos.glb' and nd['name'].split('_')[0] in OTROS:continue
      p=j['meshes'][nd['mesh']]['primitives'][0];A=p['attributes'];q=lee(A['POSITION']);m=len(q);e={'n':m}
      e['p']=pon(np.c_[np.round(q/3*32767),np.zeros(m)].astype('<i2'));N=lee(A['NORMAL']);e['o']=pon(np.c_[np.round(N*127),np.zeros(m)].astype('i1'))
      if 'TEXCOORD_0' in A:u=lee(A['TEXCOORD_0']).copy();u[:,1]=1-u[:,1];e['u']=pon(np.round(np.clip(u,0,1)*65535).astype('<u2'))
      if 'COLOR_0' in A:e['c']=pon(np.round(np.sqrt(lee(A['COLOR_0'])[:,:4])*255).astype('u1'))
      i=lee(p['indices']).ravel().astype('<u2');e['i']=pon(i);e['m']=len(i);ind[nd['name'].split('.')[0]]=e
h=json.dumps(ind,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
open('../mod/autos.bin','wb').write(struct.pack('<I',len(h))+h+out);print(len(h)+len(out),len(ind),sorted(ind)[:9])
