# Moleculas 3D V0.5 - interactive educational molecular editor, Core2.
import M5,time,math,gc,json
BG=0x101b2c
WHITE=0xffffff
MUTED=0x9badc3
GREEN=0x168447
GOLD=0xffc65b
CYAN=0x5ed0ed
PI=math.pi
atan2=math.atan2
acos=math.acos
sqrt=math.sqrt
cosine=math.cos
sine=math.sin
TOP=30
BOTTOM=190
CX=160
CY=110
MAX_ATOMS=120
MAX_BONDS=180
# symbol: (color, shadow, display radius, covalent radius, mass, neutral valence)
ELEMENTS={
'H':(0xf2f5f8,0x899aa9,5,.31,1.008,1),
'C':(0x788898,0x344454,9,.76,12.011,4),
'N':(0x557fff,0x264795,9,.71,14.007,3),
'O':(0xff565a,0xb32c38,9,.66,15.999,2),
'F':(0x8cdd64,0x458637,8,.57,18.998,1),
'Cl':(0x51c56b,0x257a42,11,1.02,35.45,1),
'Br':(0xc87846,0x85482a,12,1.20,79.904,1),
'I':(0xaf78dd,0x6a438d,12,1.39,126.904,1),
'S':(0xf7d34f,0xa38b20,11,1.05,32.06,2),
'P':(0xff9a4f,0xa85c2c,11,1.07,30.974,3),
'B':(0xf7b7a3,0xa37365,8,.84,10.81,3),
'Si':(0xdfbc8f,0x927c59,11,1.11,28.085,4)}
OTHER=(0xa6a6b0,0x525460,9,.9,0,0)
ELEM=('C','H','O','N','S','P','F','Cl','Br','I','B','Si')
def el(s):return ELEMENTS.get(s,OTHER)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):return sqrt(dot(a,a))
def unit(a):
  d=norm(a)
  if d<1e-8:raise ValueError('Vectores iguales')
  return mul(a,1/d)
def clamp(v,a,b):return min(b,max(a,v))
def angle(a,b,c):
  return acos(clamp(dot(unit(sub(a,b)),unit(sub(c,b))),-1,1))*180/PI
def torsion(a,b,c,d):
  axis=unit(sub(c,b))
  u=sub(a,b);v=sub(d,c)
  u=unit(sub(u,mul(axis,dot(u,axis))))
  v=unit(sub(v,mul(axis,dot(v,axis))))
  return atan2(dot(cross(u,v),axis),dot(u,v))*180/PI
def perpendicular(ref,guide=None):
  if guide is None:guide=(0,0,1) if abs(ref[2])<.9 else (0,1,0)
  v=sub(guide,mul(ref,dot(guide,ref)))
  if norm(v)<1e-7:return perpendicular(ref)
  return unit(v)
def pos(a):return a[1:4]
def atom(s,p):return (s,p[0],p[1],p[2])
def model(name,atoms,bonds,cid=None,source='Modelo ideal',props=None,key=None):
  return {'name':name,'atoms':atoms,'bonds':bonds,'cid':cid,'source':source,'props':props or {},'key':key}
def clone(m):
  n=dict(m);n['atoms']=m['atoms'][:];n['bonds']=m['bonds'][:];return n
def neighbors(m,i):
  return [(b if a==i else a,o) for a,b,o in m['bonds'] if i==a or i==b]
def bo(o):return 1.5 if o==4 else o
def valence(m,i):return sum(bo(o) for j,o in neighbors(m,i))
def room(m,i,o,old=0):
  v=el(m['atoms'][i][0])[5]
  return v>0 and valence(m,i)-bo(old)+bo(o)<=v+.001
def length_for(s,t,o):
  pair='-'.join(sorted((s,t)))
  d={'C-C':(1.54,1.34,1.20),'C-H':(1.09,),
  'C-N':(1.47,1.28,1.16),'C-O':(1.43,1.23),
  'H-O':(.96,),'H-N':(1.01,),'H-S':(1.34,),
  'C-F':(1.35,),'C-Cl':(1.77,),'Br-C':(1.94,),
  'C-I':(2.14,),'C-S':(1.82,1.60),'N-N':(1.45,1.25,1.10)}
  vals=d.get(pair,())
  if 1<=o<=len(vals):return vals[o-1]
  return (el(s)[3]+el(t)[3])*(1 if o==1 else .9 if o==2 else .82)
def ideal_angle(m,i,o):
  s=m['atoms'][i][0]
  orders=[v for j,v in neighbors(m,i)]+[o]
  if 3 in orders:return 180.
  if 2 in orders or 4 in orders:return 120.
  if s=='O':return 104.5 if any(m['atoms'][j][0]=='H' for j,v in neighbors(m,i)) else 109.5
  if s=='N':return 107.
  return 109.47
def direction(m,i,d,theta=None,phi=None,reference=None):
  p=pos(m['atoms'][i]);ns=neighbors(m,i)
  if not ns:return (1.,0.,0.)
  j=ns[0][0] if reference is None else reference
  ref=unit(sub(pos(m['atoms'][j]),p))
  guide=None
  for k,o in neighbors(m,j):
    if k!=i:
      guide=sub(pos(m['atoms'][k]),pos(m['atoms'][j]));break
  e1=perpendicular(ref,guide);e2=cross(ref,e1)
  theta=(109.47 if theta is None else theta)*PI/180
  ct=cosine(theta);st=sine(theta)
  vectors=[unit(sub(pos(m['atoms'][k]),p)) for k,o in ns]
  def make(a):
    return add(mul(ref,ct),mul(add(mul(e1,cosine(a)),mul(e2,sine(a))),st))
  if phi is not None:return make(phi*PI/180)
  best=None;score=-1e9
  for q in range(24):
    v=make(q*PI/12)
    candidate=add(p,mul(v,d))
    # Spread directions and avoid overlap with other atoms.
    sc=-sum((dot(v,w)-ct)**2 for w in vectors)*5
    for k,a in enumerate(m['atoms']):
      if k!=i:
        dist=norm(sub(candidate,pos(a)))
        if dist<.8:sc-=10*(.8-dist)
        else:sc+=min(dist,3.)*.03
    if sc>score:best=v;score=sc
  return best
def attach(m,i,s,o=1,d=None,theta=None,phi=None,reference=None):
  if len(m['atoms'])>=MAX_ATOMS or len(m['bonds'])>=MAX_BONDS:raise ValueError('Limite molecular')
  if not room(m,i,o) or el(s)[5]<o:raise ValueError('Valencia')
  if d is None:d=length_for(m['atoms'][i][0],s,o)
  if theta is None:theta=ideal_angle(m,i,o)
  v=direction(m,i,d,theta,phi,reference)
  k=len(m['atoms'])
  m['atoms'].append(atom(s,add(pos(m['atoms'][i]),mul(v,d))))
  m['bonds'].append((i,k,o));return k
def complete_h(m,indices=None):
  if indices is None:indices=list(range(len(m['atoms'])))
  for i in indices:
    s=m['atoms'][i][0]
    if s=='H' or s not in ELEMENTS:continue
    v=el(s)[5]-valence(m,i)
    if v>=0 and abs(v-round(v))<.01:
      for _ in range(int(round(v))):attach(m,i,'H')
def branch(m,a,b):
  # All atoms on b side of bond a-b. A ring cannot be moved as a branch.
  seen={b};todo=[b]
  while todo:
    i=todo.pop()
    for j,o in neighbors(m,i):
      if (i==b and j==a):continue
      if j==a:raise ValueError('Enlace en anillo')
      if j not in seen:seen.add(j);todo.append(j)
  return seen
def move_bond(m,a,b,length):
  group=branch(m,a,b)
  delta=mul(unit(sub(pos(m['atoms'][b]),pos(m['atoms'][a]))),length-norm(sub(pos(m['atoms'][b]),pos(m['atoms'][a]))))
  for j in group:m['atoms'][j]=atom(m['atoms'][j][0],add(pos(m['atoms'][j]),delta))
def axis_rotate(w,axis,co,si):
  return add(add(mul(w,co),mul(cross(axis,w),si)),mul(axis,dot(axis,w)*(1-co)))
def change_angle(m,a,b,c,degrees):
  # b is angle vertex; rotate the branch on c, not the whole molecule.
  group=branch(m,b,c)
  p=pos(m['atoms'][b]);u=unit(sub(pos(m['atoms'][a]),p));v=unit(sub(pos(m['atoms'][c]),p))
  axis=cross(u,v)
  axis=unit(axis) if norm(axis)>1e-7 else perpendicular(u)
  da=(degrees-angle(pos(m['atoms'][a]),p,pos(m['atoms'][c])))*PI/180
  co=cosine(da);si=sine(da)
  for i in group:
    w=sub(pos(m['atoms'][i]),p)
    z=axis_rotate(w,axis,co,si)
    m['atoms'][i]=atom(m['atoms'][i][0],add(p,z))
def formula_mass(m):
  count={};mass=0.;unknown=False
  for a in m['atoms']:
    s=a[0];count[s]=count.get(s,0)+1;mass+=el(s)[4]
    if s not in ELEMENTS:unknown=True
  order=(['C']+(['H'] if 'H' in count else [])+[s for s in sorted(count) if s not in ('C','H')]) if 'C' in count else sorted(count)
  formula=''.join(s+(str(count[s]) if count[s]>1 else '') for s in order)
  return formula,None if unknown else mass

# Original, idealized educational models; no reaction recipes or computed energetics.
PRESETS=(
('Metano',297,'Alcano'),
('Etano',6324,'Alcano'),
('Propano',6334,'Alcano'),
('Eteno',6325,'Alqueno'),
('Etino',6326,'Alquino'),
('Metanol',887,'Alcohol'),
('Etanol',702,'Alcohol'),
('2-Propanol',3776,'Alcohol'),
('Dimetil eter',8254,'Eter'),
('Metanal',712,'Aldehido'),
('Etanal',177,'Aldehido'),
('Acetona',180,'Cetona'),
('Acido acetico',176,'Acido carboxilico'),
('Acetato de etilo',8857,'Ester'),
('Benceno',241,'Aromatico'),
('Tolueno',1140,'Aromatico'),
('Fenol',996,'Fenol'),
('Anilina',6115,'Amina aromatica'),
('Ciclohexano',8078,'Cicloalcano'))
RELATED={
0:(1,5),1:(0,2,3,6),2:(1,7,11),3:(1,4,6),4:(3,),
5:(6,8,9),6:(5,7,10,12,13,8),7:(6,11),8:(5,6),
9:(5,10),10:(6,12,9),11:(7,10),12:(10,13,6),13:(12,6),
14:(15,16,17,18),15:(14,16,17),16:(14,15,17),17:(14,16),18:(14,)}
def preset(k):
  name,cid,family=PRESETS[k]
  m=model(name,[atom('C',(0.,0.,0.))],[],cid,'Modelo ideal',{'family':family},k)
  if k<14:
    # Each triplet is anchor, element, bond order (library atoms C/O only).
    specs=('', '0C1','0C11C1','0C2','0C3','0O1','0C11O1','0C10C10O1','0O11C1','0O2','0O20C1','0O20C10C1','0O20O10C1','0O20O10C12C14C1')
    spec=specs[k]
    for i in range(0,len(spec),3):attach(m,int(spec[i]),spec[i+1],int(spec[i+2]))
  else:
    aromatic=k!=18
    radius=1.397 if aromatic else sqrt(1.54**2-.5**2)
    m['atoms']=[atom('C',(radius*cosine(j*PI/3),radius*sine(j*PI/3),0. if aromatic else .25*(-1)**j)) for j in range(6)]
    m['bonds']=[(j,(j+1)%6,4 if aromatic else 1) for j in range(6)]
    if k in (15,16,17):attach(m,0,('C','O','N')[k-15],theta=120)
  complete_h(m)
  return m

# Public PubChem endpoints only. Bounded response bodies; never execute remote data.
BASE='https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/'
def encode(s):
  return ''.join(chr(c) if 48<=c<=57 or 65<=c<=90 or 97<=c<=122 or c in (45,46,95,126) else '%%%02X'%c for c in s.encode('utf-8'))
class HttpError(Exception):
  pass
def get(path,limit=12000,sdf=False,query=None):
  import requests
  gc.collect();response=None
  try:
    headers={'Accept-Encoding':'identity'}
    if query is None:response=requests.get(BASE+path,timeout=12,headers=headers)
    else:
      headers['Content-Type']='multipart/form-data; boundary=M5Core2SDF'
      body='--M5Core2SDF\r\nContent-Disposition: form-data; name="sdf"\r\nContent-Type: text/plain\r\n\r\n'+query.replace('\n','\r\n')+'--M5Core2SDF--\r\n'
      response=requests.post(BASE+path,data=body.encode(),timeout=12,headers=headers)

    status=response.status_code
    if status!=200:raise HttpError(status)
    raw=response.raw;data=bytearray()
    if raw is None:raise ValueError('Sin flujo')
    while True:
      part=raw.read(min(512,limit+1-len(data)))
      if not part:break
      if sdf:
        tail=bytes(data[-12:]);chunk=tail+bytes(part)
        found=chunk.find(b'\nM  END')
        end=len(data)-len(tail)+found+7
      data.extend(part)
      if len(data)>limit:raise ValueError('Limite HTTP')
      if sdf and found>=0:return bytes(data[:end]).decode('utf-8')
    if sdf:return bytes(data).decode('utf-8')
    return json.loads(bytes(data).decode('utf-8'))
  finally:
    if response is not None:response.close()
    gc.collect()
PROPS='Title,MolecularFormula,MolecularWeight,IUPACName,XLogP,TPSA,HBondDonorCount,HBondAcceptorCount,RotatableBondCount,Charge'
def properties(query,short=False):
  tags='Title,MolecularFormula,MolecularWeight' if short else PROPS
  data=get(query+'/property/'+tags+'/JSON',14000)
  rows=data['PropertyTable']['Properties']
  return rows[:10]
def parse_sdf(text):
  lines=text.splitlines()
  if len(lines)<5 or 'V2000' not in lines[3]:raise ValueError('SDF no V2000')
  n=int(lines[3][:3]);b=int(lines[3][3:6])
  if not 1<=n<=MAX_ATOMS or not 0<=b<=MAX_BONDS:raise ValueError('120 at./180 enl.')
  if len(lines)<4+n+b+1:raise ValueError('SDF incompleto')
  atoms=[];bonds=[];seen=set()
  for line in lines[4:4+n]:
    x=float(line[:10]);y=float(line[10:20]);z=float(line[20:30]);s=line[31:34].strip()
    if not s or len(s)>2 or not s.isalpha() or not all(-1000<=v<=1000 for v in (x,y,z)):raise ValueError('Atomo invalido')
    atoms.append((s,x,y,z))
  for line in lines[4+n:4+n+b]:
    a=int(line[:3])-1;c=int(line[3:6])-1;o=int(line[6:9])
    if not 0<=a<n or not 0<=c<n or a==c or o not in (1,2,3,4):raise ValueError('Enlace no admitido')
    pair=(min(a,c),max(a,c))
    if pair in seen:raise ValueError('Repetido')
    seen.add(pair);bonds.append((a,c,o))
  if not any(l.startswith('M  END') for l in lines[4+n+b:]):raise ValueError('SDF sin final')
  return atoms,bonds
def known_key(cid):
  for k,p in enumerate(PRESETS):
    if p[1]==cid:return k
  return None
def fetch_model(cid,props=None):
  cid=int(cid)
  if cid<1:raise ValueError('CID invalido')
  path='cid/'+str(cid)
  if props is None:
    rows=properties(path)
    if not rows:raise ValueError('Sin datos')
    props=rows[0]
  try:
    txt=get(path+'/SDF?record_type=3d',18000,True);source='PubChem 3D'
  except HttpError as e:
    if e.args[0]!=404:raise
    txt=get(path+'/SDF?record_type=2d',18000,True);source='PubChem 2D (plano)'
  atoms,bonds=parse_sdf(txt)
  return model(props.get('Title') or 'CID '+str(cid),atoms,bonds,cid,source,props,known_key(cid))
# Export the actual drawn graph, independent of geometry optimization.
# Current editor represents neutral, explicit-H structures without stereo metadata.
def export_sdf(m):
  atoms=m['atoms'];bonds=m['bonds']
  if m['props'].get('Charge',0) not in (0,'0',None) or any(el(a[0])[5]==0 or abs(valence(m,i)-el(a[0])[5])>.01 for i,a in enumerate(atoms)):raise ValueError('Completa H/valencias')
  lines=['M5Core2','  M5','', '%3d%3d  0  0  0  0            999 V2000'%(len(atoms),len(bonds))]
  for a,x,y,z in atoms:lines.append('%10.4f%10.4f%10.4f %-3s 0  0  0  0  0  0  0  0  0  0  0  0'%(x,y,z,a))
  for a,b,o in bonds:lines.append('%3d%3d%3d  0  0  0  0'%(a+1,b+1,o))
  return '\n'.join(lines+['M  END','$$$$',''])
def hits(path,sdf=None,exclude=None):
  data=get(path,6000,False,sdf)
  ids=[int(n) for n in data['IdentifierList']['CID'] if int(n)!=exclude][:10]
  return properties('cid/'+','.join(str(n) for n in ids),True) if ids else []
def identify_model(m):
  return hits('fastidentity/sdf/cids/JSON?identity_type=same_connectivity&MaxRecords=10&MaxSeconds=8',export_sdf(m))
def nearby(cid,kind=0,sdf=None):
  mode=('fastsimilarity_2d','fastsubstructure','fastsuperstructure')[kind]
  opts='Threshold=85' if kind==0 else 'StripHydrogen=true'
  return hits(mode+('/sdf' if cid is None else '/cid/'+str(int(cid)))+'/cids/JSON?'+opts+'&MaxRecords=12&MaxSeconds=8',sdf,cid)
def search(q):
  q=q.strip()
  if not q:raise ValueError('Nombre vacio')
  if q.isdigit():return properties('cid/'+q)
  for name,cid,family in PRESETS:
    if q.lower()==name.lower():return properties('cid/'+str(cid))
  return properties('name/'+encode(q))

def qmul(a,b):
  w,x,y,z=a; v,i,j,k=b
  return (w*v-x*i-y*j-z*k,w*i+x*v+y*k-z*j,
      w*j-x*k+y*v+z*i,w*k+x*j-y*i+z*v)
def qunit(q):
  f=1/sqrt(sum(v*v for v in q))
  return tuple(v*f for v in q)
def initial_view():
  # Match the previous yaw=.5, pitch=.3 projected orientation.
  a=(-PI/2-.3)/2
  return qmul((cosine(a),sine(a),0,0),
        (cosine(.25),0,0,sine(.25)))
def trackball(x,y,radius):
  u=(x-CX)/radius; v=(CY-y)/radius; d=u*u+v*v
  # Spherical centre, smooth hyperbolic continuation near/outside the rim.
  w=sqrt(1-d) if d<=.5 else .5/sqrt(d)
  f=1/sqrt(d+w*w)
  return u*f,v*f,w*f
def rotate_drag(q,a,b):
  x,y,z=a; i,j,k=b
  dq=(1+x*i+y*j+z*k,y*k-z*j,z*i-x*k,x*j-y*i)
  # Both vectors are on the front hemisphere; no pole singularity.
  if dq[0]<.000001:return q
  return qunit(qmul(qunit(dq),q))
def rotation_matrix(q):
  w,x,y,z=q
  return (1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),
      2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),
      2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y))

# Educational force field: harmonic bonds, cosine angles, periodic torsion and soft steric repulsion.
# Constants are relative model units; no partial charges, attraction, or calibrated MMFF.
def forcefield(m):
  n=len(m['atoms'])
  if n<2 or n>40:raise ValueError('De 2 a 40 atomos')
  if any(a[0] not in ELEMENTS for a in m['atoms']) or m['props'].get('Charge',0) not in (0,'0',None):raise ValueError('Solo neutros admitidos')
  adj=[neighbors(m,i) for i in range(n)]
  bonds=[];angles=[];twists=[];skip=set()
  for a,b,o in m['bonds']:
    s=m['atoms'][a][0];t=m['atoms'][b][0]
    d=(1.397 if s==t=='C' else .92*(el(s)[3]+el(t)[3])) if o==4 else length_for(s,t,o)
    bonds.append((a,b,d,120.+30*(bo(o)-1)));skip.add((min(a,b),max(a,b)))
    if o in (1,2,4) and s==t=='C':
      aa=[i for i,v in adj[a] if i!=b];bb=[i for i,v in adj[b] if i!=a]
      if aa and bb:
        if o==1 and all(v==1 for i,v in adj[a]+adj[b]):twists.append((aa[0],a,b,bb[0],3,1.))
        elif o in (2,4):twists.append((aa[0],a,b,bb[0],2,-1.))
  for j,ns in enumerate(adj):
    ca=cosine(ideal_angle(m,j,1)*PI/180)
    for k in range(len(ns)):
      for l in range(k):
        a=ns[k][0];b=ns[l][0]
        if a!=b:
          angles.append((a,j,b,ca));skip.add((min(a,b),max(a,b)))
  radii=[(1.2 if a[0]=='H' else el(a[0])[3]+.9)*.78 for a in m['atoms']]
  return bonds,angles,twists,skip,radii

def energy(x,ff,gradient=True):
  bonds,angles,twists,skip,radii=ff;n=len(radii)
  g=[0.]*len(x) if gradient else None;E=0.
  def at(i):return (x[3*i],x[3*i+1],x[3*i+2])
  def accum(i,v):
    for k in range(3):g[3*i+k]+=v[k]
  def spring(a,b,target,k,repel=False):
    v=sub(at(a),at(b));d=norm(v);dr=d-target
    if repel and dr>=0:return 0.
    if d<1e-8:raise ValueError('Atomos coinciden')
    if gradient:
      f=mul(v,k*dr/d);accum(a,f);accum(b,mul(f,-1))
    return .5*k*dr*dr
  for a,b,d,k in bonds:E+=spring(a,b,d,k)
  for a,j,b,c0 in angles:
    u=sub(at(a),at(j));v=sub(at(b),at(j));r=norm(u);s=norm(v)
    if min(r,s)<1e-8:raise ValueError('Enlaces degenerados')
    u=mul(u,1/r);v=mul(v,1/s);c=clamp(dot(u,v),-1,1);de=c-c0
    E+=17.5*de*de
    if gradient:
      ga=mul(sub(v,mul(u,c)),35*de/r);gb=mul(sub(u,mul(v,c)),35*de/s)
      accum(a,ga);accum(b,gb);accum(j,mul(add(ga,gb),-1))
  def tw(t):
    a,b,c,d,order,sign=t
    try:return 1.5*(1+sign*cosine(order*torsion(at(a),at(b),at(c),at(d))*PI/180))
    except ValueError:return 0.
  for t in twists:
    E+=tw(t)
    if gradient:
      # Central difference limited to the four atoms in this torsion.
      for i in t[:4]:
        for k in range(3):
          j=3*i+k;old=x[j];x[j]=old+.0005;ep=tw(t);x[j]=old-.0005;em=tw(t);x[j]=old
          g[j]+=(ep-em)*1000
  for a in range(n):
    for b in range(a+1,n):
      if (a,b) not in skip:E+=spring(a,b,radii[a]+radii[b],18.,True)
  return E,g

# Local nonlinear conjugate gradient (Polak-Ribiere+, restarted on bad directions).
# callback(x,history,RMS,iterations) can pause/resume or ask to stop.
def relax(x,ff,locked,callback=None,limit=0,budget=0,tol=.02):
  x=x[:];free=[i for i in range(len(x)) if i//3 not in locked]
  if not free:raise ValueError('Todos bloqueados')
  start=time.ticks_ms();E,g=energy(x,ff);hist=[(0,E)];stride=1;step=.008;prev=None;direction=None;it=0;de=0.
  # Small out-of-plane trial for exact planar stationary configurations.
  if max(x[2::3])-min(x[2::3])<1e-6 and len(x)>6:
    trial=x[:]
    for i in free:
      if i%3==2:trial[i]+=.02*sine(i*1.7)
    en,_=energy(trial,ff,False)
    if en<E:x=trial;E,g=energy(x,ff)
  while True:
    for i in locked:
      g[3*i:3*i+3]=[0.,0.,0.]
    sq=sum(g[i]*g[i] for i in free);rms=sqrt(sq/len(free))
    peak=max(abs(g[i]) for i in free)
    if callback and callback(x,hist,rms,it,E,de):result='Detenido';break
    if rms<=tol and peak<=3*tol:result='Convergencia local';break
    if limit and it>=limit:result='Limite pasos';break
    if budget and time.ticks_diff(time.ticks_ms(),start)>=budget:result='Limite tiempo';break
    beta=0.
    if prev is not None and it%len(free):
      beta=max(0.,min(5.,sum(g[i]*(g[i]-prev[i]) for i in free)/max(1e-20,sum(prev[i]*prev[i] for i in free))))
    direction=[-v+beta*d for v,d in zip(g,direction)] if beta else [-v for v in g]
    accepted=False
    for attempt in range(2):
      descent=sum(g[i]*direction[i] for i in free)
      if attempt or descent>=-.05*sq:direction=[-v for v in g];descent=-sq
      alpha=min(step,.06/max(1e-12,max(abs(direction[i]) for i in free)))
      for _ in range(16):
        trial=[v+alpha*d for v,d in zip(x,direction)]
        try:en,_=energy(trial,ff,False)
        except ValueError:en=1e30
        if en<=E+.0001*alpha*descent and en<E:accepted=True;break
        alpha*=.5
      if accepted:break
      step=.004
    if not accepted:result='Sin descenso';break
    prev=g;x=trial;de=E-en;E,g=energy(x,ff);it+=1;step=min(.04,alpha*1.5)
    if it%stride==0:hist.append((it,E))
    if len(hist)>120:hist=hist[::2];stride*=2
  if hist[-1][0]!=it or hist[-1][1]!=E:hist.append((it,E))
  return x,hist,rms,result

def minimize(m,locked,callback=None,limit=0,budget=0,tol=.02):
  return relax([v for a in m['atoms'] for v in pos(a)],forcefield(m),locked,callback,limit,budget,tol)

# Rotor genes rotate a connected branch around an acyclic single bond.
# Skip bonds in rings, terminal hydrogens, amide-like C-N, and locked branches.
def rotors(m,locked):
  out=[]
  for a,b,o in m['bonds']:
    if o!=1 or 'H' in (m['atoms'][a][0],m['atoms'][b][0]):continue
    sa,sb=m['atoms'][a][0],m['atoms'][b][0]
    if {sa,sb}=={'C','N'} and any(v==2 and m['atoms'][i][0]=='O' for i,v in neighbors(m,a if sa=='C' else b)):continue
    # Both sides need at least one substituent off the rotation axis.
    if len(neighbors(m,a))<2 or len(neighbors(m,b))<2:continue
    try:group=branch(m,a,b)
    except ValueError:continue
    group=group-{b}
    if group&locked:
      group=branch(m,b,a)-{a};a,b=b,a
    if group&locked or not group:continue
    out.append((a,b,tuple(sorted(group))))
  return out

def conformer(x,rot,genes):
  x=x[:]
  for (a,b,group),gene in zip(rot,genes):
    if not gene:continue
    p=tuple(x[3*a:3*a+3]);axis=unit(sub(tuple(x[3*b:3*b+3]),p));co=cosine(gene*PI/6);si=sine(gene*PI/6)
    for i in group:
      w=sub(tuple(x[3*i:3*i+3]),p)
      x[3*i:3*i+3]=add(p,axis_rotate(w,axis,co,si))
  return x

def global_search(m,locked,callback=None,popsize=12,generations=8,mutation=.25,tol=.02):
  import random
  if popsize<4 or popsize>24 or not 1<=generations<=100:raise ValueError('AG invalido')
  ff=forcefield(m);base=[v for a in m['atoms'] for v in pos(a)];rot=rotors(m,locked);n=len(rot)
  if not n:raise ValueError('Sin rotables libres')
  best=base[:];bestE,g=energy(base,ff);free=[v for i,v in enumerate(g) if i//3 not in locked];hist=[(0,bestE,bestE)];rms=sqrt(sum(v*v for v in free)/len(free));stopped=False;evals=0
  def rand(k):return int(random.random()*k)
  def genotype():return tuple(rand(12) for _ in rot)
  def notify(x,h,r,i,e,de):
    return callback and callback(best,hist,rms,evals,bestE,0.)
  size=min(popsize,12**min(n,2));pop=[(0,)*n]
  while len(pop)<size:
    gene=genotype()
    if gene not in pop:pop.append(gene)
  for gen in range(1,generations+1):
    ranks=[]
    for gene in pop:
      # Preserve elite genotype and recompute from one reference, with bounded local work.
      try:
        x,h,r,res=relax(conformer(base,rot,gene),ff,locked,notify,limit=50,tol=max(.08,tol))
        e=h[-1][1];evals+=1
      except ValueError:continue
      if e<bestE:bestE=e;best=x;rms=r
      if res=='Detenido':stopped=True;break
      ranks.append((e,gene))
    if ranks or stopped:hist.append((gen,bestE,sum(e for e,g in ranks)/len(ranks) if ranks else None))
    if stopped:break
    if not ranks:raise ValueError('Sin conformaciones')
    if n==1 and size==12:break
    ranks.sort();elite=ranks[:max(1,len(ranks)//3)]
    def parent():
      return min(ranks[rand(len(ranks))],ranks[rand(len(ranks))])[1]
    pop=[g for e,g in elite]
    for _ in range(size*20):
      if len(pop)>=size:break
      a=parent();b=parent()
      g=tuple(((a[i] if rand(2) else b[i])+1+rand(11))%12 if random.random()<mutation else (a[i] if rand(2) else b[i]) for i in range(n))
      if g not in pop:pop.append(g)
    while len(pop)<size:
      g=genotype()
      if g not in pop:pop.append(g)
    if callback and callback(best,hist,rms,evals,bestE,0.):stopped=True;break
  if stopped:return best,hist,rms,'AG detenido'
  # Always refine the lowest-energy geometry found, with the selected tolerance.
  def refine(x,h,r,i,e,de):
    return callback and callback(x,hist,r,evals,e,de)
  x,h,rms,res=relax(best,ff,locked,refine,tol=tol)
  hist.append((hist[-1][0]+1,h[-1][1],None))
  return x,hist,rms,'AG: '+res

# Shared neutral graph library. The handoff file is data, never Python.
CHEM='/sd/M5Chem'
def chem_root():
  import os,core_payload
  if not core_payload.mount_sd():raise ValueError('Monta SD')
  try:os.mkdir(CHEM)
  except OSError:pass
  return os
def chem_load(p):
  with open(CHEM+'/'+p) as f:m=json.loads(f.read(16001))
  aa=m['atoms'];bb=m['bonds'];v=set()
  if not 1<=len(aa)<=MAX_ATOMS or len(bb)>MAX_BONDS:raise ValueError('Error')
  for s,x,y,z in aa:
    if s not in ELEMENTS or not all(-1000<=i<=1000 for i in (x,y,z)):raise ValueError('Atomo invalido')
  for a,b,o in bb:
    q=(min(a,b),max(a,b))
    if type(a)!=int or type(b)!=int or not 0<=a<len(aa) or not 0<=b<len(aa) or a==b or o not in (1,2,3,4) or q in v:raise ValueError('Enlace invalido')
    v.add(q)
  return model(str(m['name'])[:32],[tuple(a) for a in aa],[tuple(b) for b in bb],source='Modelo editado')
def chem_save(m):
  os=chem_root()
  if m['props'].get('Charge',0) not in (0,'0',None):raise ValueError('Solo neutras')
  files=os.listdir(CHEM);i=1
  while 'm%d.json'%i in files:i+=1
  p=CHEM+'/m%d'%i
  with open(p+'.tmp','w') as f:json.dump({'name':m['name'],'atoms':m['atoms'],'bonds':m['bonds']},f)
  os.rename(p+'.tmp',p+'.json')
def chem_files():
  os=chem_root()
  return sorted(f for f in os.listdir(CHEM) if f.startswith('m') and f.endswith('.json') and f[1:-5].isdigit())
def ejecutar():
  import wifi_v15 as ui
  lcd=M5.Lcd
  choose=ui.choose
  button=ui.button
  touch=ui.touch
  flash=ui.flash_button
  keyboard=ui.keyboard
  screen=ui.screen
  fill=lcd.fillScreen
  line=lcd.drawLine
  circle=lcd.fillCircle
  rect=lcd.fillRect
  ticks=time.ticks_ms
  diff=time.ticks_diff
  sleep=time.sleep_ms
  mol=preset(6)
  try:
    os=chem_root();mol=chem_load('abrir.json');os.remove(CHEM+'/abrir.json')
  except Exception:pass
  previous=None;locked=set();opt=None;initial_on=False
  orientation=initial_view();zoom=1.
  hydrogen=True;labels=False
  selected=None;measure_n=0;picks=[];note=''
  origin=(0.,0.,0.);fit=40.
  projected=[]
  canvas=None;canvas_tried=False
  buttons=('Abrir','Editar','Medir','-','+','Menu')
  def txt(s,x,y,col=WHITE,bg=BG,dst=None):
    target=lcd if dst is None else dst
    target.setTextColor(col,bg)
    target.setTextSize(1);target.drawString(str(s),x,y)
  def frame():
    nonlocal origin,fit
    pts=[pos(a) for a in mol['atoms'] if hydrogen or a[0]!='H']
    if not pts:pts=[pos(a) for a in mol['atoms']]
    origin=tuple(sum(p[i] for p in pts)/len(pts) for i in range(3))
    rad=max([norm(sub(p,origin)) for p in pts]+[.4])
    fit=min(50.,62./rad)
  def reset_view():
    nonlocal zoom,orientation,selected,picks,measure_n,note
    zoom=1.;orientation=initial_view();selected=None;picks=[];measure_n=0;note=''
    frame()
  def clip(x,y,xx,yy,top,bottom):
    # Liang-Barsky, viewport interior; protects controls with direct drawing.
    dx=xx-x;dy=yy-y;lo=0.;hi=1.
    for p,q in ((-dx,x-2),(dx,317-x),(-dy,y-top-2),(dy,bottom-3-y)):
      if p==0:
        if q<0:return None
      else:
        r=q/p
        if p<0:lo=max(lo,r)
        else:hi=min(hi,r)
        if lo>hi:return None
    return int(x+lo*dx),int(y+lo*dy),int(x+hi*dx),int(y+hi*dy)
  def paint(target,yoff,draw_labels):
    nonlocal projected
    top=TOP-yoff;bottom=BOTTOM-yoff;cy=CY-yoff
    rect=target.fillRect;line=target.drawLine;circle=target.fillCircle;outline=target.drawCircle
    rect(0,top,320,BOTTOM-TOP,BG)
    r=rotation_matrix(orientation);scale=fit*zoom
    projected=[];layers=[]
    for i,a in enumerate(mol['atoms']):
      if not hydrogen and a[0]=='H':
        projected.append(None);continue
      x,y,z=sub(pos(a),origin)
      u=r[0]*x+r[1]*y+r[2]*z;v=r[3]*x+r[4]*y+r[5]*z;d=r[6]*x+r[7]*y+r[8]*z
      rad=max(3,min(18,int(el(a[0])[2]*sqrt(zoom))))
      p=(int(CX+scale*u),int(cy-scale*v),d,rad)
      projected.append((p[0],p[1]+yoff,d,rad));layers.append((d,1,i))
    for j,(a,b,o) in enumerate(mol['bonds']):
      if projected[a] is not None and projected[b] is not None:
        layers.append(((projected[a][2]+projected[b][2])/2,0,j))
    layers.sort()
    for depth,kind,i in layers:
      if kind==0:
        a,b,o=mol['bonds'][i];x,y,_,ra=projected[a];xx,yy,_,rb=projected[b];y-=yoff;yy-=yoff
        dx=xx-x;dy=yy-y;d=sqrt(dx*dx+dy*dy)
        if d<1:continue
        ux=-dy/d;uy=dx/d
        shifts=(0,) if o==1 else (-2,2) if o in (2,4) else (-4,0,4)
        for k,off in enumerate(shifts):
          u=int(round(ux*off));v=int(round(uy*off))
          # Aromatic bonds: second stroke dashed.
          if o==4 and k==1:
            for f in (0.,.4,.8):
              p=clip(x+u+dx*f,y+v+dy*f,x+u+dx*min(1.,f+.19),y+v+dy*min(1.,f+.19),top,bottom)
              if p:line(p[0],p[1],p[2],p[3],0xc0cddb)
          else:
            p=clip(x+u,y+v,xx+u,yy+v,top,bottom)
            if p:
              line(p[0],p[1],p[2],p[3],0xa3b7c9)
              if o==1:
                q=clip(x+u+1,y+v,xx+u+1,yy+v,top,bottom)
                if q:line(q[0],q[1],q[2],q[3],0x829bad)
      else:
        x,y,d,rad=projected[i];y-=yoff
        if not rad+2<=x<318-rad or not top+rad+2<=y<bottom-rad-2:continue
        s=mol['atoms'][i][0];color,shadow=el(s)[:2]
        circle(x,y,rad,shadow)
        circle(x-1,y-1,max(2,rad-2),color)
        if rad>=7:circle(x-rad//3,y-rad//3,2,0xffffff)
        if i==selected or i in picks or i in locked:outline(x,y,rad+2,GREEN if i in locked else GOLD if i==selected else CYAN)
        if draw_labels:
          text=s+str(i+1) if labels else str(i+1)
          if yoff:
            txt(text,min(x+rad+1,290),y-3,WHITE,BG,target)
          else:txt(text,min(x+rad+1,290),y-3)
  def render(drag=False):
    nonlocal canvas,canvas_tried
    draw_labels=(labels or measure_n>0) and not drag
    if not canvas_tried:
      canvas_tried=True
      try:
        canvas=lcd.newCanvas(320,BOTTOM-TOP,16,True)
        if canvas is None or canvas.width()!=320 or canvas.height()!=BOTTOM-TOP:raise MemoryError()
      except Exception:
        canvas=None;gc.collect()
    if canvas is not None:
      try:paint(canvas,TOP,draw_labels);canvas.push(0,TOP);return
      except Exception:canvas=None;gc.collect()
    start=getattr(lcd,'startWrite',None);end=getattr(lcd,'endWrite',None)
    if start is not None and end is not None:
      try:start()
      except Exception:start=None
    if start is not None and end is not None:
      try:paint(lcd,0,draw_labels)
      finally:end()
    else:paint(lcd,0,draw_labels)
  def status():
    rect(0,BOTTOM,320,14,BG)
    if note:msg=note
    elif measure_n:msg='Medir: %d/%d atomos'%(len(picks),measure_n)
    elif selected is not None:
      a=mol['atoms'][selected];msg='%s%d | enlaces %g | %s'%(a[0],selected+1,valence(mol,selected),'Bloqueado' if selected in locked else 'toca Editar')
    else:msg='Arrastra para girar'
    txt(msg[:48],5,192,GOLD if note or measure_n else MUTED)
  def draw():
    fill(BG)
    txt(mol['name'][:31],5,4,WHITE)
    f=mol['props'].get('MolecularFormula') or formula_mass(mol)[0]
    txt(('%s | %s'%(f,mol['source']))[:48],5,17,MUTED)
    for i,s in enumerate(buttons):button(s,i*53+1,205,51,32)
    render();status()
  def error(e):
    msg=str(e)
    if isinstance(e,HttpError):
      code=e.args[0]
      msg='PubChem HTTP '+str(code)
      if code==404:msg='Sin resultado'
      elif code in (429,503):msg='PubChem ocupado'
    choose('Aviso',[msg[:43],'Volver'])
  def wifi():
    if not ui.wlan().isconnected():raise ValueError('WiFi requerido')
  def confirm():
    if mol['source'] in ('Modelo editado','Modelo relajado','Modelo inicial'):
      return choose('Descartar?',['Cancelar','Continuar'])==1
    return True
  def load_new(m):
    nonlocal mol,previous,opt,initial_on
    mol=m;previous=None;locked.clear();opt=None;initial_on=False;reset_view()
  def online_load(cid,props=None):
    wifi();screen('Descargando...')
    load_new(fetch_model(cid,props))
  def choose_prop(rows,title):
    if not rows:raise ValueError('Sin resultados')
    j=choose(title,[(str(p['CID'])+' '+str(p.get('Title') or p.get('MolecularFormula','')))[:43] for p in rows])
    if j is not None:return rows[j]
    return None
  def choose_preset(items,title):
    j=choose(title,[PRESETS[i][0]+' | '+PRESETS[i][2] for i in items])
    return None if j is None else items[j]
  def open_menu():
    j=choose('ABRIR',['Biblioteca local','PubChem','Nueva','Volver','Compartidas','Guardar SD'])
    if j is None or j==3:return
    if j==0:
      k=choose_preset(list(range(len(PRESETS))),'BIBLIOTECA')
      if k is not None and confirm():load_new(preset(k))
    elif j==1:
      q=keyboard('Nombre/CID',False)
      if not q:return
      wifi();screen('Buscando...')
      p=choose_prop(search(q),'PUBCHEM')
      if p is not None and confirm():online_load(p['CID'],p)
    elif j==4:
      files=chem_files();k=choose('MICROSD',[chem_load(f)['name'] for f in files])
      if k is not None and confirm():load_new(chem_load(files[k]))
    elif j==5:
      m=clone(mol);n=keyboard('Nombre',False);m['name']=n or mol['name'];chem_save(m);choose('Guardada',['Volver'])
    else:
      k=choose('ATOMO',list(ELEM))
      if k is not None and confirm():
        load_new(model('Mi molecula',[atom(ELEM[k],(0.,0.,0.))],[],source='Modelo editado'))
  def info_lines():
    f,mass=formula_mass(mol);p=mol['props']
    lines=['Formula: '+str(p.get('MolecularFormula',f)),
      'Masa: '+str(p.get('MolecularWeight','%.3f'%mass if mass is not None else '?'))+' g/mol',
      'Atomos: %d'%len(mol['atoms']),
      'Enlaces: %d'%len(mol['bonds']),
      'Origen: '+mol['source']]
    if mol['cid'] is not None:lines.append('CID: '+str(mol['cid']))
    if p.get('family'):lines.append('Familia: '+p['family'])
    if p.get('_match'):lines.append('Conectividad: estereo no verificada')
    for key,label in (('XLogP','XLogP calc.'),('TPSA','TPSA A2'),('HBondDonorCount','Donantes H'),('HBondAcceptorCount','Aceptores H'),('RotatableBondCount','Enlaces rotables'),('Charge','Carga formal')):
      if key in p:lines.append(label+': '+str(p[key]))
    if p.get('IUPACName'):
      t='IUPAC: '+p['IUPACName']
      lines.extend(t[i:i+41] for i in range(0,len(t),41))
    if mol['source'].startswith('Modelo'):lines.append('Modelo aproximado')
    if mol['source']=='PubChem 2D (plano)':lines.append('H implicitos')
    return lines
  def identify():
    wifi();screen('Identificando...')
    p=choose_prop(identify_model(mol),'CONECTIVIDAD (no estereo)')
    if p is None:return
    rows=properties('cid/'+str(p['CID']))
    if not rows:raise ValueError('Sin datos')
    p=rows[0]
    if p.get('MolecularFormula')!=formula_mass(mol)[0]:raise ValueError('Formula distinta')
    if choose('ASOCIAR SIN CAMBIAR 3D?',[str(p.get('Title',p['CID']))[:43],'Cancelar'])!=0:return
    p['_match']=True;mol['props']=p;mol['cid']=p['CID'];mol['name']=p.get('Title') or str(p['CID']);mol['key']=known_key(p['CID'])
  def related():
    k=mol['key']
    j=choose('RELACIONADAS',['Ejemplos locales','Similares (2D)','Contienen estructura','Subestructuras','Volver'])
    if j==0:
      if k is None:raise ValueError('Sin ejemplos')
      z=choose_preset(list(RELATED.get(k,())),'EJEMPLOS')
      if z is not None and confirm():load_new(preset(z))
    elif j in (1,2,3):
      wifi();screen('Buscando...')
      p=choose_prop(nearby(mol['cid'],j-1,export_sdf(mol) if mol['cid'] is None else None),'RELACIONADAS')
      if p is not None and confirm():online_load(p['CID'])
  def details():
    while True:
      j=choose('DATOS',['Propiedades','Actualizar datos','Descripcion','Leyenda','Identificar','Referencia 3D','Volver'])
      if j is None or j==6:return
      if j==0:choose(mol['name'][:40],info_lines()+['Volver'])
      elif j==1:
        if mol['cid'] is None:raise ValueError('Sin CID')
        wifi();screen('Consultando...')
        rows=properties('cid/'+str(mol['cid']))
        if rows:
          mol['props'].update(rows[0])
        choose('PUBCHEM',info_lines()+['Volver'])
      elif j==2:
        if mol['cid'] is None:raise ValueError('Sin CID')
        wifi();screen('Descripcion...')
        data=get('cid/'+str(mol['cid'])+'/description/JSON',18000)
        lines=[]
        for p in data['InformationList']['Information']:
          if p.get('Description'):
            t=p['Description'][:700]
            lines.extend(t[i:i+41] for i in range(0,len(t),41))
            break
        choose('PUBCHEM',(lines or ['Sin descripcion'])+['Volver'])
      elif j==3:
        screen('ELEMENTOS')
        for i,s in enumerate(ELEM):
          x=8+(i%3)*104;y=33+(i//3)*37
          circle(x+12,y+10,9,el(s)[0]);txt(s,x+29,y+6)
        button('VOLVER',8,205,304,32)
        while True:
          x,y=touch()
          if 8<=x<312 and 205<=y<237:
            flash('VOLVER',8,205,304,32);break
      elif j==4:identify()
      elif j==5:
        if mol['cid'] is None:identify()
        if mol['cid'] is not None and confirm():online_load(mol['cid'])
  def choose_atom(indices,title):
    if not indices:raise ValueError('Sin atomos')
    j=choose(title,[mol['atoms'][i][0]+str(i+1) for i in indices])
    return None if j is None else indices[j]
  def order_choice():
    j=choose('ENLACE',['Simple','Doble','Triple'])
    return None if j is None else j+1
  def number(title,default,lo,hi):
    j=choose(title,['Usar %.2f'%default,'Otro valor','Cancelar'])
    if j is None or j==2:return None
    if j==0:return default
    v=keyboard(title,False)
    if not v:return None
    v=float(v.replace(',','.'))
    if not lo<=v<=hi:raise ValueError('Fuera de rango')
    return v
  def edited(m,sel=None):
    nonlocal mol,previous,selected,picks,measure_n,note,opt,initial_on
    previous=mol;mol=m;locked.clear();opt=None;initial_on=False
    mol['source']='Modelo editado';mol['name']='Mi molecula'
    mol['cid']=None;mol['props']={};mol['key']=None
    selected=sel;picks=[];measure_n=0;note=''
    frame()
  def edit_menu():
    nonlocal mol,previous,selected,measure_n,picks,note,opt,initial_on
    j=choose('EDITAR',['Anadir atomo','Elemento','Completar H','Borrar terminal','Crear enlace','Orden enlace','Longitud (A)','Angulo (deg)','Deshacer','Volver'])
    if j is None or j==9:return
    if j==8:
      if previous is None:raise ValueError('Nada para deshacer')
      mol=previous;previous=None;locked.clear();opt=None;initial_on=False;selected=None;picks=[];measure_n=0;note='';frame();return
    if j==2:
      m=clone(mol);complete_h(m)
      edited(m,selected);return
    i=selected
    if i is None:i=choose_atom(list(range(len(mol['atoms']))),'REFERENCIA')
    if i is None:return
    m=clone(mol)
    ns=neighbors(mol,i)
    if j==0:
      k=choose('ELEMENTO',list(ELEM))
      if k is None:return
      s=ELEM[k];o=order_choice()
      if o is None:return
      if not room(m,i,o) or el(s)[5]<o:raise ValueError('Valencia: borra un H')
      t=choose('GEOMETRIA',['Ideal','Personalizar'])
      if t is None:return
      d=length_for(m['atoms'][i][0],s,o);theta=ideal_angle(m,i,o);phi=None;ref=None
      if t==1:
        d=number('LONGITUD A',d,.5,4.)
        if d is None:return
        if ns:
          ref=choose_atom([k for k,o in ns],'REFERENCIA')
          if ref is None:return
          theta=number('ANGULO GRADOS',theta,1.,180.)
          if theta is None:return
          q=choose('AZIMUT',['Automatico','0','60','90','120','180','240','300'])
          if q is None:return
          if q:phi=(0,60,90,120,180,240,300)[q-1]
      k=attach(m,i,s,o,d,theta,phi,ref)
      edited(m,k)
    elif j==1:
      k=choose('ELEMENTO',list(ELEM))
      if k is None:return
      s=ELEM[k]
      if valence(m,i)>el(s)[5]:raise ValueError('Valencia')
      m['atoms'][i]=atom(s,pos(m['atoms'][i]));edited(m,i)
    elif j==3:
      if len(ns)>1:raise ValueError('Solo terminales')
      if len(m['atoms'])==1:raise ValueError('Minimo un atomo')
      m['atoms'].pop(i)
      m['bonds']=[(a-(a>i),b-(b>i),o) for a,b,o in m['bonds'] if i!=a and i!=b]
      edited(m,None)
    elif j==4:
      other=choose_atom([k for k in range(len(m['atoms'])) if k!=i and k not in [v for v,o in ns]],'ATOMO 2')
      if other is None:return
      o=order_choice()
      if o is None:return
      if not room(m,i,o) or not room(m,other,o):raise ValueError('Valencia')
      if len(m['bonds'])>=MAX_BONDS:raise ValueError('Limite enlaces')
      m['bonds'].append((i,other,o));edited(m,i)
    elif j in (5,6):
      other=choose_atom([v for v,o in ns],'ENLAZADO')
      if other is None:return
      if j==5:
        o=order_choice()
        if o is None:return
        for idx,(a,b,old) in enumerate(m['bonds']):
          if (a==i and b==other) or (a==other and b==i):
            if not room(m,i,o,old) or not room(m,other,o,old):raise ValueError('Valencia')
            m['bonds'][idx]=(a,b,o);break
      else:
        d=norm(sub(pos(m['atoms'][i]),pos(m['atoms'][other])))
        v=number('LONGITUD A',d,.5,4.)
        if v is None:return
        move_bond(m,i,other,v)
      edited(m,i)
    elif j==7:
      a=choose_atom([v for v,o in ns],'EXTREMO 1')
      if a is None:return
      c=choose_atom([v for v,o in ns if v!=a],'EXTREMO 2')
      if c is None:return
      d=angle(pos(m['atoms'][a]),pos(m['atoms'][i]),pos(m['atoms'][c]))
      v=number('ANGULO GRADOS',d,1.,180.)
      if v is None:return
      change_angle(m,a,i,c,v);edited(m,i)
  def measure_menu():
    nonlocal measure_n,picks,note
    j=choose('MEDIR ATOMOS',['Distancia (2)','Angulo (3)','Diedro (4)','Terminar'])
    if j is None:return
    measure_n=(2,3,4,0)[j];picks=[];note=''
  def tap(x,y):
    nonlocal selected,picks,note
    candidates=[]
    for i,p in enumerate(projected):
      if p is None:continue
      xx,yy,z,r=p
      d=(x-xx)**2+(y-yy)**2
      if d<=(r+5)**2:candidates.append((0 if d<=r*r else 1,-z if d<=r*r else d,d,i))
    if not candidates:
      selected=None;note='';return
    # The visible front atom is preferred for overlapping spheres.
    candidates.sort()
    i=candidates[0][3]
    if measure_n:
      if len(picks)>=measure_n:picks=[]
      if i in picks:return
      picks.append(i);selected=i;note=''
      if len(picks)==measure_n:
        args=[pos(mol['atoms'][k]) for k in picks]
        if measure_n==2:note='Distancia: %.3f A'%norm(sub(*args))
        elif measure_n==3:note='Angulo: %.2f grados'%angle(*args)
        else:note='Diedro: %.2f grados'%torsion(*args)
    else:selected=i;note=''
  def graph():
    if opt is None:raise ValueError('Optimiza primero')
    hist=opt[2];e0=hist[0][1];ef=hist[-1][1];glob=len(hist[0])==3
    fill(BG)
    if glob:txt('AG: Mejor',8,5,CYAN);txt('Media',102,5,GOLD)
    else:txt('ENERGIA RELATIVA',8,5)
    txt('Inicial %.3g | Final %.3g'%(e0,ef),8,22,GOLD)
    lo=min(p[1] for p in hist);hi=max(max(v for v in p[1:] if v is not None) for p in hist);span=max(1e-9,hi-lo)
    line(31,40,31,168,MUTED);line(31,168,309,168,MUTED)
    for k in range(5):
      y=40+k*32;txt('%.2g'%(hi-span*k/4),2,y,MUTED)
      line(31,y,309,y,0x24384a)
    for index in range(1,3 if glob else 2):
      last=None
      for p in hist:
        if index>=len(p) or p[index] is None:continue
        x=31+int(277*p[0]/max(1,hist[-1][0]));y=168-int(128*(p[index]-lo)/span)
        col=GOLD if index==2 else CYAN
        if last:line(last[0],last[1],x,y,col)
        else:circle(x,y,2,col)
        last=(x,y)
    txt(('AG | ' if glob else '%d pasos | '%hist[-1][0])+'RMS %.3g'%opt[3],8,178)
    txt(opt[4],8,191,GOLD)
    button('VOLVER',8,205,304,32)
    while True:
      x,y=touch()
      if 8<=x<312 and 205<=y<237:
        flash('VOLVER',8,205,304,32);return
  def optimize(glob=False):
    nonlocal mol,previous,opt,initial_on,note,measure_n,picks
    if len(mol['atoms'])>40:raise ValueError('Maximo 40 atomos')
    if not mol['bonds']:raise ValueError('Sin enlaces para optimizar')
    if glob:
      n=len(rotors(mol,locked))
      if not n:raise ValueError('Sin rotables libres')
      pop=number('POBLACION',12,4,24)
      if pop is None:return
      gens=number('GENERACIONES',8,1,100)
      if gens is None:return
      mut=number('MUTACION %',25,0,100)
      if mut is None:return
    else:
      mode=choose('MINIMO LOCAL',['Continuo','Rapido 120','Preciso 2000','Cancelar'])
      if mode is None or mode==3:return
    tol=number('TOL. RMS',.02,.001,.1)
    if tol is None:return
    original=clone(mol);symbols=[a[0] for a in mol['atoms']];lg=ticks()
    measure_n=0;picks=[];draw()
    def atoms_at(x):
      return [(s,x[3*i],x[3*i+1],x[3*i+2]) for i,s in enumerate(symbols)]
    def controls():
      button('PAUSA',8,205,304,32)
    controls()
    def progress(x,h,rms,it,e,de):
      nonlocal lg,note
      M5.update();sleep(1)
      if M5.Touch.getCount():
        p=M5.Touch.getTouchPointRaw(0)
        if p[1]>=205:
          while M5.Touch.getCount():M5.update();sleep(10)
          flash('PAUSA',8,205,304,32)
          choice=choose('EN PAUSA',['Continuar','Finalizar'])
          if choice==1:return True
          draw();controls()
      now=ticks()
      if diff(now,lg)>140:
        mol['atoms']=atoms_at(x)
        note=('AG %d | E %.3g'%(it,e)) if glob else ('%d E %.3g dE %.1g RMS %.2g'%(it,e,de,rms))
        render(True);status();lg=now
      return False
    try:
      if glob:x,h,rms,res=global_search(original,locked,progress,int(pop),int(gens),mut/100,tol)
      else:x,h,rms,res=minimize(original,locked,progress,(0,120,2000)[mode],0,tol)
    except Exception:mol=original;note='';raise
    mol['atoms']=atoms_at(x);mol['source']='Modelo relajado'
    previous=original;opt=(original['atoms'],mol['atoms'][:],h,rms,res)
    initial_on=False;note='E %.3g > %.3g'%(h[0][1],h[-1][1])
    graph()
  def optimization_menu():
    nonlocal initial_on,note
    j=choose('ENERGIA RELATIVA',['Local','Global (AG)','Bloquear/liberar','Liberar todos','Grafica','Inicial/final','Volver'])
    if j in (0,1):optimize(j==1)
    elif j==2:
      if selected is None:raise ValueError('Selecciona un atomo')
      if selected in locked:locked.remove(selected)
      else:locked.add(selected)
      note='%d atomos bloqueados'%len(locked)
    elif j==3:locked.clear();note=''
    elif j==4:graph()
    elif j==5:
      if opt is None:raise ValueError('Optimiza primero')
      initial_on=not initial_on;mol['atoms']=opt[0 if initial_on else 1][:]
      mol['source']='Modelo inicial' if initial_on else 'Modelo relajado'
      note='Inicial E %.3g'%opt[2][0][1] if initial_on else 'Final E %.3g'%opt[2][-1][1]
  def menu():
    nonlocal hydrogen,labels
    j=choose('OPCIONES',['Datos','Derivados','H: '+('visibles' if hydrogen else 'ocultos'),'Etiquetas: '+('ON' if labels else 'OFF'),'Reset vista','Salir','Energia'])
    if j==0:details()
    elif j==1:related()
    elif j==2:hydrogen=not hydrogen;reset_view()
    elif j==3:labels=not labels
    elif j==4:reset_view()
    elif j==5 and confirm():return True
    elif j==6:optimization_menu()
    return False

  reset_view();draw()
  while True:
    pressed=False;last=None;start_xy=None;drag=False;dirty=False
    lastdraw=ticks()
    while True:
      M5.update()
      if M5.Touch.getCount():
        p=M5.Touch.getTouchPointRaw(0);x,y=p[0],p[1]
        if not pressed:
          pressed=True
          if 205<=y<237 and 0<=x<318:
            k=x//53
            while M5.Touch.getCount():M5.update();sleep(15)
            flash(buttons[k],k*53+1,205,51,32)
            try:
              if k==0:open_menu()
              elif k==1:edit_menu()
              elif k==2:measure_menu()
              elif k==3:zoom=max(.45,zoom/1.25)
              elif k==4:zoom=min(3.,zoom*1.25)
              elif menu():canvas=None;gc.collect();return True
            except Exception as e:error(e)
            draw();break
          if 0<=x<320 and TOP<=y<BOTTOM:
            start_xy=(x,y);last=trackball(x,y,80)
        elif last is not None:
          if not drag and (x-start_xy[0])**2+(y-start_xy[1])**2>=16:drag=True
          if drag:
            current=trackball(x,y,80)
            if current!=last:
              orientation=rotate_drag(orientation,last,current);last=current;dirty=True
          now=ticks()
          if dirty and diff(now,lastdraw)>=30:
            lastdraw=now;render(True);dirty=False
      elif pressed:
        if last is not None:
          if drag:render()
          else:
            try:tap(*start_xy)
            except Exception as e:error(e);draw()
            render();status()
        pressed=False;last=None;start_xy=None;drag=False;dirty=False
      sleep(5)
