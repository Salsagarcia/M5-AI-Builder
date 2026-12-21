# Moleculas 3D V0.2 - compact signed release; source: sources/m5_moleculas_core2.py
import M5,time,math,gc,json
BG=0x101b2c
bT=0xffffff
bl=0x9badc3
dc=0x168447
cm=0xffc65b
cM=0x5ed0ed
PI=math.pi
cN=30
au=190
CX=160
CY=110
aZ=120
av=180
am={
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
dd=(0xa6a6b0,0x525460,9,.9,0,0)
bz=('C','H','O','N','S','P','F','Cl','Br','I','B','Si')
def el(s):return am.get(s,dd)
def cp(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def aQ(a,k):return tuple(x*k for x in a)
def cl(a,b):return sum(x*y for x,y in zip(a,b))
def bG(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):return math.sqrt(cl(a,a))
def aJ(a):
 d=norm(a)
 if d<1e-8:raise ValueError('Vectores coincidentes')
 return aQ(a,1/d)
def cD(v,a,b):return min(b,max(a,v))
def angle(a,b,c):
 return math.acos(cD(cl(aJ(sub(a,b)),aJ(sub(c,b))),-1,1))*180/PI
def torsion(a,b,c,d):
 aE=aJ(sub(c,b))
 u=sub(a,b);v=sub(d,c)
 u=aJ(sub(u,aQ(aE,cl(u,aE))))
 v=aJ(sub(v,aQ(aE,cl(v,aE))))
 return math.atan2(cl(bG(u,v),aE),cl(u,v))*180/PI
def T(bS,aO=None):
 if aO is None:aO=(0,0,1)if abs(bS[2])<.9 else(0,1,0)
 v=sub(aO,aQ(bS,cl(aO,bS)))
 if norm(v)<1e-7:return T(bS)
 return aJ(v)
def pos(a):return a[1:4]
def atom(s,p):return(s,p[0],p[1],p[2])
def model(cc,ba,ab,aM=None,aW='Modelo ideal',aC=None,dD=None):
 return{'name':cc,'atoms':ba,'bonds':ab,'cid':aM,'source':aW,'props':aC or{},'key':dD}
def clone(m):
 n=dict(m);n['atoms']=m['atoms'][:];n['bonds']=m['bonds'][:];return n
def J(m,i):
 return[(b if a==i else a,o)for a,b,o in m['bonds']if i==a or i==b]
def bo(o):return 1.5 if o==4 else o
def valence(m,i):return sum(bo(o)for j,o in J(m,i))
def bQ(m,i,o,cI=0):
 s=m['atoms'][i][0];v=el(s)[5]
 return v>0 and valence(m,i)-bo(cI)+bo(o)<=v+.001
def al(s,t,o):
 cx='-'.join(sorted((s,t)))
 d={'C-C':(1.54,1.34,1.20),'C-H':(1.09,),
 'C-N':(1.47,1.28,1.16),'C-O':(1.43,1.23),
 'H-O':(.96,),'H-N':(1.01,),'H-S':(1.34,),
 'C-F':(1.35,),'C-Cl':(1.77,),'Br-C':(1.94,),
 'C-I':(2.14,),'C-S':(1.82,1.60),'N-N':(1.45,1.25,1.10)}
 dB=d.get(cx,())
 if 1<=o<=len(dB):return dB[o-1]
 return(el(s)[3]+el(t)[3])*(1 if o==1 else .9 if o==2 else .82)
def ac(m,i,o):
 s=m['atoms'][i][0]
 bD=[v for j,v in J(m,i)]+[o]
 if 3 in bD:return 180.
 if 2 in bD or 4 in bD:return 120.
 if s=='O':return 104.5 if any(m['atoms'][j][0]=='H' for j,v in J(m,i))else 109.5
 if s=='N':return 107.
 return 109.47
def bM(m,i,d,S=None,cV=None,ah=None):
 p=pos(m['atoms'][i]);ns=J(m,i)
 if not ns:return(1.,0.,0.)
 j=ns[0][0]if ah is None else ah
 bS=aJ(sub(pos(m['atoms'][j]),p))
 aO=None
 for k,o in J(m,j):
  if k!=i:
   aO=sub(pos(m['atoms'][k]),pos(m['atoms'][j]));break
 e1=T(bS,aO);e2=bG(bS,e1)
 S=(109.47 if S is None else S)*PI/180
 ct=math.cos(S);st=math.sin(S)
 cC=[aJ(sub(pos(m['atoms'][k]),p))for k,o in ns]
 def dn(a):
  return cp(aQ(bS,ct),aQ(cp(aQ(e1,math.cos(a)),aQ(e2,math.sin(a))),st))
 if cV is not None:return dn(cV*PI/180)
 dh=None;cL=-1e9
 for q in range(24):
  v=dn(q*PI/12)
  bL=cp(p,aQ(v,d))
  sc=-sum((cl(v,w)-ct)**2 for w in cC)*5
  for k,a in enumerate(m['atoms']):
   if k!=i:
    cR=norm(sub(bL,pos(a)))
    if cR<.8:sc-=10*(.8-cR)
    else:sc+=min(cR,3.)*.03
  if sc>cL:dh=v;cL=sc
 return dh
def attach(m,i,s,o=1,d=None,S=None,cV=None,ah=None):
 if len(m['atoms'])>=aZ or len(m['bonds'])>=av:raise ValueError('Limite molecular')
 if not bQ(m,i,o)or el(s)[5]<o:raise ValueError('Valencia neutra excedida')
 if d is None:d=al(m['atoms'][i][0],s,o)
 if S is None:S=ac(m,i,o)
 v=bM(m,i,d,S,cV,ah)
 k=len(m['atoms'])
 m['atoms'].append(atom(s,cp(pos(m['atoms'][i]),aQ(v,d))))
 m['bonds'].append((i,k,o));return k
def aN(m,X=None):
 if X is None:X=list(range(len(m['atoms'])))
 for i in X:
  s=m['atoms'][i][0]
  if s=='H' or s not in am:continue
  v=el(s)[5]-valence(m,i)
  if v>=0 and abs(v-round(v))<.01:
   for _ in range(int(round(v))):attach(m,i,'H')
def bU(m,a,b):
 bR={b};cZ=[b]
 while cZ:
  i=cZ.pop()
  for j,o in J(m,i):
   if(i==b and j==a):continue
   if j==a:raise ValueError('Enlace en anillo: no ajustable')
   if j not in bR:bR.add(j);cZ.append(j)
 return bR
def move_bond(m,a,b,cT):
 bZ=bU(m,a,b)
 dk=aQ(aJ(sub(pos(m['atoms'][b]),pos(m['atoms'][a]))),cT-norm(sub(pos(m['atoms'][b]),pos(m['atoms'][a]))))
 for j in bZ:m['atoms'][j]=atom(m['atoms'][j][0],cp(pos(m['atoms'][j]),dk))
def change_angle(m,a,b,c,cq):
 bZ=bU(m,b,c)
 p=pos(m['atoms'][b]);u=aJ(sub(pos(m['atoms'][a]),p));v=aJ(sub(pos(m['atoms'][c]),p))
 aE=bG(u,v)
 aE=aJ(aE)if norm(aE)>1e-7 else T(u)
 da=(cq-angle(pos(m['atoms'][a]),p,pos(m['atoms'][c])))*PI/180
 co=math.cos(da);si=math.sin(da)
 for i in bZ:
  w=sub(pos(m['atoms'][i]),p)
  z=cp(cp(aQ(w,co),aQ(bG(aE,w),si)),aQ(aE,cl(aE,w)*(1-co)))
  m['atoms'][i]=atom(m['atoms'][i][0],cp(p,z))
def formula_mass(m):
 aA={};cb=0.;bK=False
 for a in m['atoms']:
  s=a[0];aA[s]=aA.get(s,0)+1;cb+=el(s)[4]
  if s not in am:bK=True
 ce=(['C']+(['H']if 'H' in aA else[])+[s for s in sorted(aA)if s not in('C','H')])if 'C' in aA else sorted(aA)
 cu=''.join(s+(str(aA[s])if aA[s]>1 else '')for s in ce)
 return cu,None if bK else cb
af=(
('Metano','methane',297,'Alcano'),
('Etano','ethane',6324,'Alcano'),
('Propano','propane',6334,'Alcano'),
('Eteno','ethylene',6325,'Alqueno'),
('Etino','acetylene',6326,'Alquino'),
('Metanol','methanol',887,'Alcohol'),
('Etanol','ethanol',702,'Alcohol'),
('2-Propanol','isopropanol',3776,'Alcohol'),
('Dimetil eter','dimethyl ether',8254,'Eter'),
('Metanal','formaldehyde',712,'Aldehido'),
('Etanal','acetaldehyde',177,'Aldehido'),
('Acetona','acetone',180,'Cetona'),
('Acido acetico','acetic acid',176,'Acido carboxilico'),
('Acetato de etilo','ethyl acetate',8857,'Ester'),
('Benceno','benzene',241,'Aromatico'),
('Tolueno','toluene',1140,'Aromatico'),
('Fenol','phenol',996,'Fenol'),
('Anilina','aniline',6115,'Amina aromatica'),
('Ciclohexano','cyclohexane',8078,'Cicloalcano'))
cn={
0:(1,5),1:(0,2,3,6),2:(1,7,11),3:(1,4,6),4:(3,),
5:(6,8,9),6:(5,7,10,12,13,8),7:(6,11),8:(5,6),
9:(5,10),10:(6,12,9),11:(7,10),12:(10,13,6),13:(12,6),
14:(15,16,17,18),15:(14,16,17),16:(14,15,17),17:(14,16),18:(14,)}
def preset(k):
 cc,dC,aM,bW=af[k]
 m=model(cc,[atom('C',(0.,0.,0.))],[],aM,'Modelo ideal',{'family':bW},k)
 if k==1:attach(m,0,'C')
 elif k==2:attach(m,0,'C');attach(m,1,'C')
 elif k==3:attach(m,0,'C',2)
 elif k==4:attach(m,0,'C',3)
 elif k==5:attach(m,0,'O')
 elif k==6:attach(m,0,'C');attach(m,1,'O')
 elif k==7:attach(m,0,'C');attach(m,0,'C');attach(m,0,'O')
 elif k==8:attach(m,0,'O');attach(m,1,'C')
 elif k==9:attach(m,0,'O',2)
 elif k==10:attach(m,0,'O',2);attach(m,0,'C')
 elif k==11:attach(m,0,'O',2);attach(m,0,'C');attach(m,0,'C')
 elif k==12:attach(m,0,'O',2);attach(m,0,'O');attach(m,0,'C')
 elif k==13:attach(m,0,'O',2);attach(m,0,'O');attach(m,0,'C');attach(m,2,'C');attach(m,4,'C')
 elif k>=14:
  aL=k!=18
  aS=1.397 if aL else math.sqrt(1.54**2-.5**2)
  m['atoms']=[atom('C',(aS*math.cos(j*PI/3),aS*math.sin(j*PI/3),0. if aL else .25*(-1)**j))for j in range(6)]
  m['bonds']=[(j,(j+1)%6,4 if aL else 1)for j in range(6)]
  if k in(15,16,17):attach(m,0,('C','O','N')[k-15],S=120)
 aN(m)
 return m
dE='https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/'
def cS(s):
 return ''.join(chr(c)if 48<=c<=57 or 65<=c<=90 or 97<=c<=122 or c in(45,46,95,126)else '%%%02X'%c for c in s.encode('utf-8'))
class HttpError(Exception):
 pass
def get(cg,bs=12000,dJ=False):
 import requests
 gc.collect();ad=None
 try:
  ad=requests.get(dE+cg,timeout=12,headers={'Accept-Encoding':'identity'})
  ay=ad.status_code
  if ay!=200:raise HttpError(ay)
  dR=ad.raw;an=bytearray()
  if dR is None:raise ValueError('Respuesta sin flujo')
  while True:
   cU=dR.read(min(512,bs+1-len(an)))
   if not cU:break
   if dJ:
    dA=bytes(an[-12:]);di=dA+bytes(cU)
    cF=di.find(b'\nM  END')
    dl=len(an)-len(dA)+cF+7
   an.extend(cU)
   if len(an)>bs:raise ValueError('Respuesta demasiado grande')
   if dJ and cF>=0:return bytes(an[:dl]).decode('utf-8')
  if dJ:return bytes(an).decode('utf-8')
  return json.loads(bytes(an).decode('utf-8'))
 finally:
  if ad is not None:ad.close()
  gc.collect()
df='Title,MolecularFormula,MolecularWeight,IUPACName,XLogP,TPSA,HBondDonorCount,HBondAcceptorCount,RotatableBondCount,Charge'
def N(dt,dv=False):
 dL='Title,MolecularFormula,MolecularWeight' if dv else df
 an=get(dt+'/property/'+dL+'/JSON',14000)
 aV=an['PropertyTable']['Properties']
 return aV[:10]
def parse_sdf(cB):
 K=cB.splitlines()
 if len(K)<5 or 'V2000' not in K[3]:raise ValueError('SDF V2000 requerido')
 n=int(K[3][:3]);b=int(K[3][3:6])
 if not 1<=n<=aZ or not 0<=b<=av:raise ValueError('Maximo 120 atomos / 180 enlaces')
 if len(K)<4+n+b+1:raise ValueError('SDF incompleto')
 ba=[];ab=[];bR=set()
 for aH in K[4:4+n]:
  x=float(aH[:10]);y=float(aH[10:20]);z=float(aH[20:30]);s=aH[31:34].strip()
  if not s or len(s)>2 or not s.isalpha()or not all(-1000<=v<=1000 for v in(x,y,z)):raise ValueError('Atomo invalido')
  ba.append((s,x,y,z))
 for aH in K[4+n:4+n+b]:
  a=int(aH[:3])-1;c=int(aH[3:6])-1;o=int(aH[6:9])
  if not 0<=a<n or not 0<=c<n or a==c or o not in(1,2,3,4):raise ValueError('Enlace no admitido')
  cx=(min(a,c),max(a,c))
  if cx in bR:raise ValueError('Enlace repetido')
  bR.add(cx);ab.append((a,c,o))
 if not any(l.startswith('M  END')for l in K[4+n+b:]):raise ValueError('SDF sin final')
 return ba,ab
def bO(aM):
 for k,p in enumerate(af):
  if p[2]==aM:return k
 return None
def fetch_model(aM,aC=None):
 aM=int(aM)
 if aM<1:raise ValueError('CID invalido')
 cg='cid/'+str(aM)
 if aC is None:
  aV=N(cg)
  if not aV:raise ValueError('Sin propiedades')
  aC=aV[0]
 try:
  bJ=get(cg+'/SDF?record_type=3d',18000,True);aW='PubChem 3D'
 except HttpError as e:
  if e.args[0]!=404:raise
  bJ=get(cg+'/SDF?record_type=2d',18000,True);aW='PubChem 2D (plano)'
 ba,ab=parse_sdf(bJ)
 return model(aC.get('Title')or 'CID '+str(aM),ba,ab,aM,aW,aC,bO(aM))
def nearby(aM):
 an=get('fastsimilarity_2d/cid/'+str(int(aM))+'/cids/JSON?Threshold=85&MaxRecords=12&MaxSeconds=8',6000)
 dP=[int(n)for n in an['IdentifierList']['CID']if int(n)!=aM][:10]
 return N('cid/'+','.join(str(n)for n in dP),True)if dP else[]
def search(q):
 q=q.strip()
 if not q:raise ValueError('Nombre vacio')
 if q.isdigit():return N('cid/'+q)
 for cc,en,aM,bW in af:
  if q.lower()==cc.lower():return N('cid/'+str(aM))
 return N('name/'+cS(q))
def ds(a,b):
 w,x,y,z=a;v,i,j,k=b
 return(w*v-x*i-y*j-z*k,w*i+x*v+y*k-z*j,
   w*j-x*k+y*v+z*i,w*k+x*j-y*i+z*v)
def cJ(q):
 f=1/math.sqrt(sum(v*v for v in q))
 return tuple(v*f for v in q)
def ap():
 a=(-PI/2-.3)/2
 return ds((math.cos(a),math.sin(a),0,0),
    (math.cos(.25),0,0,math.sin(.25)))
def bc(x,y,aS):
 u=(x-CX)/aS;v=(CY-y)/aS;d=u*u+v*v
 w=math.sqrt(1-d)if d<=.5 else .5/math.sqrt(d)
 f=1/math.sqrt(d+w*w)
 return u*f,v*f,w*f
def bv(q,a,b):
 x,y,z=a;i,j,k=b
 dq=(1+x*i+y*j+z*k,y*k-z*j,z*i-x*k,x*j-y*i)
 if dq[0]<.000001:return q
 return cJ(ds(cJ(dq),q))
def aI(q):
 w,x,y,z=q
 return(1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),
   2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),
   2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y))
def forcefield(m):
 n=len(m['atoms'])
 if n<2 or n>40:raise ValueError('Optimizacion: 2 a 40 atomos')
 if any(a[0]not in am for a in m['atoms'])or m['props'].get('Charge',0)not in(0,'0',None):raise ValueError('Solo elementos y valencias neutras')
 dg=[J(m,i)for i in range(n)]
 ab=[];be=[];aY=[];ci=set()
 for a,b,o in m['bonds']:
  s=m['atoms'][a][0];t=m['atoms'][b][0]
  d=(1.397 if s==t=='C' else .92*(el(s)[3]+el(t)[3]))if o==4 else al(s,t,o)
  ab.append((a,b,d,120.+30*(bo(o)-1)));ci.add((min(a,b),max(a,b)))
  if o in(1,2,4)and s==t=='C':
   aa=[i for i,v in dg[a]if i!=b];bb=[i for i,v in dg[b]if i!=a]
   if aa and bb:
    if o==1 and all(v==1 for i,v in dg[a]+dg[b]):aY.append((aa[0],a,b,bb[0],3,1.))
    elif o in(2,4):aY.append((aa[0],a,b,bb[0],2,-1.))
 for j,ns in enumerate(dg):
  ca=math.cos(ac(m,j,1)*PI/180)
  for k in range(len(ns)):
   for l in range(k):
    a=ns[k][0];b=ns[l][0]
    if a!=b:
     be.append((a,j,b,ca));ci.add((min(a,b),max(a,b)))
 bu=[(1.2 if a[0]=='H' else el(a[0])[3]+.9)*.78 for a in m['atoms']]
 return ab,be,aY,ci,bu
def energy(x,ff,ao=True):
 ab,be,aY,ci,bu=ff;n=len(bu)
 g=[0.]*len(x)if ao else None;E=0.
 def at(i):return(x[3*i],x[3*i+1],x[3*i+2])
 def bn(i,v):
  for k in range(3):g[3*i+k]+=v[k]
 def cj(a,b,R,k,du=False):
  v=sub(at(a),at(b));d=norm(v);dr=d-R
  if du and dr>=0:return 0.
  if d<1e-8:raise ValueError('Atomos coincidentes')
  if ao:
   f=aQ(v,k*dr/d);bn(a,f);bn(b,aQ(f,-1))
  return .5*k*dr*dr
 for a,b,d,k in ab:E+=cj(a,b,d,k)
 for a,j,b,c0 in be:
  u=sub(at(a),at(j));v=sub(at(b),at(j));r=norm(u);s=norm(v)
  if min(r,s)<1e-8:raise ValueError('Enlaces degenerados')
  u=aQ(u,1/r);v=aQ(v,1/s);c=cD(cl(u,v),-1,1);de=c-c0
  E+=17.5*de*de
  if ao:
   ga=aQ(sub(v,aQ(u,c)),35*de/r);gb=aQ(sub(u,aQ(v,c)),35*de/s)
   bn(a,ga);bn(b,gb);bn(j,aQ(cp(ga,gb),-1))
 def tw(t):
  a,b,c,d,ce,dK=t
  try:return 1.5*(1+dK*math.cos(ce*torsion(at(a),at(b),at(c),at(d))*PI/180))
  except ValueError:return 0.
 for t in aY:
  E+=tw(t)
  if ao:
   for i in t[:4]:
    for k in range(3):
     j=3*i+k;cI=x[j];x[j]=cI+.0005;ep=tw(t);x[j]=cI-.0005;em=tw(t);x[j]=cI
     g[j]+=(ep-em)*1000
 for a in range(n):
  for b in range(a+1,n):
   if(a,b)not in ci:E+=cj(a,b,bu[a]+bu[b],18.,True)
 return E,g
def minimize(m,G,bq=None,bs=120,bV=12000):
 ff=forcefield(m);x=[v for a in m['atoms']for v in pos(a)]
 bY=[i for i in range(len(x))if i//3 not in G]
 if not bY:raise ValueError('Todos los atomos bloqueados')
 aX=time.ticks_ms();E,g=energy(x,ff);aF=[E];dz=.008;aU='Limite iteraciones';cW=0.
 if max(x[2::3])-min(x[2::3])<1e-6 and len(x)>6:
  bd=x[:]
  for i in bY:
   if i%3==2:bd[i]+=.02*math.sin(i*1.7)
  en,_=energy(bd,ff,False)
  if en<E:x=bd;E,g=energy(x,ff);aF.append(E)
 for it in range(bs+1):
  for i in G:
   for j in range(3):g[i*3+j]=0.
  sq=sum(g[i]*g[i]for i in bY);cW=math.sqrt(sq/len(bY))
  if bq and bq(x,aF,cW):aU='Detenido';break
  if cW<.045:aU='Convergencia local';break
  if it==bs:break
  if time.ticks_diff(time.ticks_ms(),aX)>=bV:aU='Limite tiempo';break
  bE=min(dz,.06/max(1e-8,max(abs(g[i])for i in bY)));bm=False
  for _ in range(9):
   bd=[v-bE*d for v,d in zip(x,g)]
   try:en,_=energy(bd,ff,False)
   except ValueError:en=1e30
   if en<=E-.0001*bE*sq:
    bm=True;break
   bE*=.5
   if time.ticks_diff(time.ticks_ms(),aX)>=bV:break
  if not bm:aU='Sin descenso';break
  x=bd;E,g=energy(x,ff);aF.append(E);dz=min(.025,bE*1.35)
 return x,aF,cW,aU
def ejecutar():
 import wifi_v15 as ui
 bC=M5.Lcd
 H=preset(6)
 F=None;G=set();by=None;C=False
 P=ap();bx=1.
 U=True;ax=False
 A=None;B=0;L=[];M=''
 bk=(0.,0.,0.);dF=40.
 D=[]
 Q=None;W=False
 bF=('Abrir','Editar','Medir','-','+','Menu')
 def bJ(s,x,y,dS=bT,bg=BG,dN=None):
  R=bC if dN is None else dN
  R.setTextColor(dS,bg)
  R.setTextSize(1);R.drawString(str(s),x,y)
 def bX():
  nonlocal bk,dF
  dp=[pos(a)for a in H['atoms']if U or a[0]!='H']
  if not dp:dp=[pos(a)for a in H['atoms']]
  bk=tuple(sum(p[i]for p in dp)/len(dp)for i in range(3))
  bt=max([norm(sub(p,bk))for p in dp]+[.4])
  dF=min(50.,62./bt)
 def Z():
  nonlocal bx,P,A,L,B,M
  bx=1.;P=ap();A=None;L=[];B=0;M=''
  bX()
 def cP(x,y,xx,yy,db,aw):
  dx=xx-x;dy=yy-y;lo=0.;hi=1.
  for p,q in((-dx,x-2),(dx,317-x),(-dy,y-db-2),(dy,aw-3-y)):
   if p==0:
    if q<0:return None
   else:
    r=q/p
    if p<0:lo=max(lo,r)
    else:hi=min(hi,r)
    if lo>hi:return None
  return int(x+lo*dx),int(y+lo*dy),int(x+hi*dx),int(y+hi*dy)
 def cf(R,bw,O):
  nonlocal D
  db=cN-bw;aw=au-bw;cy=CY-bw
  dI=R.fillRect;aH=R.drawLine;bA=R.fillCircle;cw=R.drawCircle
  dI(0,db,320,au-cN,BG)
  r=aI(P);cK=dF*bx
  D=[];bh=[]
  for i,a in enumerate(H['atoms']):
   if not U and a[0]=='H':
    D.append(None);continue
   x,y,z=sub(pos(a),bk)
   u=r[0]*x+r[1]*y+r[2]*z;v=r[3]*x+r[4]*y+r[5]*z;d=r[6]*x+r[7]*y+r[8]*z
   bt=max(3,min(18,int(el(a[0])[2]*math.sqrt(bx))))
   p=(int(CX+cK*u),int(cy-cK*v),d,bt)
   D.append((p[0],p[1]+bw,d,bt));bh.append((d,1,i))
  for j,(a,b,o)in enumerate(H['bonds']):
   if D[a]is not None and D[b]is not None:
    bh.append(((D[a][2]+D[b][2])/2,0,j))
  bh.sort()
  for dM,dG,i in bh:
   if dG==0:
    a,b,o=H['bonds'][i];x,y,_,ra=D[a];xx,yy,_,rb=D[b];y-=bw;yy-=bw
    dx=xx-x;dy=yy-y;d=math.sqrt(dx*dx+dy*dy)
    if d<1:continue
    ux=-dy/d;uy=dx/d
    cY=(0,)if o==1 else(-2,2)if o in(2,4)else(-4,0,4)
    for k,dQ in enumerate(cY):
     u=int(round(ux*dQ));v=int(round(uy*dQ))
     if o==4 and k==1:
      for f in(0.,.4,.8):
       p=cP(x+u+dx*f,y+v+dy*f,x+u+dx*min(1.,f+.19),y+v+dy*min(1.,f+.19),db,aw)
       if p:aH(p[0],p[1],p[2],p[3],0xc0cddb)
     else:
      p=cP(x+u,y+v,xx+u,yy+v,db,aw)
      if p:
       aH(p[0],p[1],p[2],p[3],0xa3b7c9)
       if o==1:
        q=cP(x+u+1,y+v,xx+u+1,yy+v,db,aw)
        if q:aH(q[0],q[1],q[2],q[3],0x829bad)
   else:
    x,y,d,bt=D[i];y-=bw
    if not bt+2<=x<318-bt or not db+bt+2<=y<aw-bt-2:continue
    s=H['atoms'][i][0];dj,cX=el(s)[:2]
    bA(x,y,bt,cX)
    bA(x-1,y-1,max(2,bt-2),dj)
    if bt>=7:bA(x-bt//3,y-bt//3,2,0xffffff)
    if i==A or i in L or i in G:cw(x,y,bt+2,dc if i in G else cm if i==A else cM)
    if O:
     cB=s+str(i+1)if ax else str(i+1)
     if bw:
      bJ(cB,min(x+bt+1,290),y-3,bT,BG,R)
     else:bJ(cB,min(x+bt+1,290),y-3)
 def aT(bB=False):
  nonlocal Q,W
  O=(ax or B>0)and not bB
  if not W:
   W=True
   try:
    Q=bC.newCanvas(320,au-cN,16,True)
    if Q is None or Q.width()!=320 or Q.height()!=au-cN:raise MemoryError()
   except Exception:
    Q=None;gc.collect()
  if Q is not None:
   try:cf(Q,cN,O);Q.push(0,cN);return
   except Exception:Q=None;gc.collect()
  aX=getattr(bC,'startWrite',None);dl=getattr(bC,'endWrite',None)
  if aX is not None and dl is not None:
   try:aX()
   except Exception:aX=None
  if aX is not None and dl is not None:
   try:cf(bC,0,O)
   finally:dl()
  else:cf(bC,0,O)
 def ay():
  bC.fillRect(0,au,320,14,BG)
  if M:cv=M
  elif B:cv='Medir: %d/%d atomos'%(len(L),B)
  elif A is not None:
   a=H['atoms'][A];cv='%s%d | enlaces %g | %s'%(a[0],A+1,valence(H,A),'Bloqueado' if A in G else 'toca Editar')
  else:cv='Arrastra: gira | toque: selecciona'
  bJ(cv[:48],5,192,cm if M or B else bl)
 def cs():
  bC.fillScreen(BG)
  bJ(H['name'][:31],5,4,bT)
  f=H['props'].get('MolecularFormula')or formula_mass(H)[0]
  bJ(('%s | %s'%(f,H['source']))[:48],5,17,bl)
  for i,s in enumerate(bF):ui.button(s,i*53+1,205,51,32)
  aT();ay()
 def cE(e):
  cv=str(e)
  if isinstance(e,HttpError):
   cQ=e.args[0]
   cv='PubChem HTTP '+str(cQ)
   if cQ==404:cv='Sin coincidencia o estructura'
   elif cQ in(429,503):cv='PubChem ocupado; reintentar'
  ui.choose('Aviso',[cv[:43],'Volver'])
 def ck():
  if not ui.wlan().isconnected():raise ValueError('Conecta WiFi en Builder')
 def ag():
  if H['source']in('Modelo editado','Modelo relajado','Modelo inicial'):
   return ui.choose('Descartar modelo editado?',['Cancelar','Continuar'])==1
  return True
 def aq(m):
  nonlocal H,F,by,C
  H=m;F=None;G.clear();by=None;C=False;Z()
 def aB(aM,aC=None):
  ck();ui.screen('Descargando estructura...')
  aq(fetch_model(aM,aC))
 def az(aV,aD):
  if not aV:raise ValueError('Sin resultados')
  j=ui.choose(aD,[(str(p.get('Title')or 'CID '+str(p['CID']))+' '+str(p.get('MolecularFormula','')))[:43]for p in aV])
  if j is not None:return aV[j]
  return None
 def ai(cH,aD):
  j=ui.choose(aD,[af[i][0]+' | '+af[i][3]for i in cH])
  return None if j is None else cH[j]
 def bP():
  j=ui.choose('ABRIR MOLECULA',['Biblioteca sin Internet','Buscar en PubChem','Nueva desde un atomo','Volver'])
  if j is None or j==3:return
  if j==0:
   k=ai(list(range(len(af))),'BIBLIOTECA')
   if k is not None and ag():aq(preset(k))
  elif j==1:
   q=ui.keyboard('Nombre ingles o CID',False)
   if not q:return
   ck();ui.screen('Buscando en PubChem...')
   p=az(search(q),'RESULTADOS PUBCHEM')
   if p is not None and ag():aB(p['CID'],p)
  else:
   k=ui.choose('PRIMER ATOMO',list(bz))
   if k is not None and ag():
    aq(model('Mi molecula',[atom(bz[k],(0.,0.,0.))],[],aW='Modelo editado'))
 def aP():
  f,cb=formula_mass(H);p=H['props']
  K=['Formula: '+str(p.get('MolecularFormula',f)),
   'Masa molar: '+str(p.get('MolecularWeight','%.3f'%cb if cb is not None else '?'))+' g/mol',
   'Atomos dibujados: %d'%len(H['atoms']),
   'Enlaces: %d'%len(H['bonds']),
   'Origen: '+H['source']]
  if H['cid']is not None:K.append('PubChem CID: '+str(H['cid']))
  if p.get('family'):K.append('Familia: '+p['family'])
  for dD,dm in(('XLogP','XLogP calc.'),('TPSA','TPSA A2'),('HBondDonorCount','Donantes H'),('HBondAcceptorCount','Aceptores H'),('RotatableBondCount','Enlaces rotables'),('Charge','Carga formal')):
   if dD in p:K.append(dm+': '+str(p[dD]))
  if p.get('IUPACName'):
   t='IUPAC: '+p['IUPACName']
   K.extend(t[i:i+41]for i in range(0,len(t),41))
  if H['source'].startswith('Modelo'):K.append('Geometria ideal, no optimizada')
  if H['source']=='PubChem 2D (plano)':K.append('H pueden estar implicitos')
  return K
 def cz():
  k=H['key'];aM=H['cid']
  j=ui.choose('MOLECULAS RELACIONADAS',['Ejemplos de familias (local)','Similares PubChem (2D)','Volver'])
  if j==0:
   if k is None:raise ValueError('No hay ejemplos de este modelo')
   z=ai(list(cn.get(k,())),'EJEMPLOS ESTRUCTURALES')
   if z is not None and ag():aq(preset(z))
  elif j==1:
   if aM is None:raise ValueError('Busca primero un compuesto PubChem')
   ck();ui.screen('Buscando similitud 2D...')
   p=az(nearby(aM),'SIMILARES (no reacciones)')
   if p is not None and ag():aB(p['CID'])
 def cr():
  while True:
   j=ui.choose('DATOS MOLECULARES',['Ver propiedades','Actualizar datos PubChem','Ver descripcion PubChem','Leyenda elementos','Volver'])
   if j is None or j==4:return
   if j==0:ui.choose(H['name'][:40],aP()+['Volver'])
   elif j==1:
    if H['cid']is None:raise ValueError('Modelo editado sin CID')
    ck();ui.screen('Consultando PubChem...')
    aV=N('cid/'+str(H['cid']))
    if aV:
     dO=H['props'].get('family')
     H['props']=aV[0]
     if dO:H['props']['family']=dO
    ui.choose('PUBCHEM',aP()+['Volver'])
   elif j==2:
    if H['cid']is None:raise ValueError('Modelo editado sin CID')
    ck();ui.screen('Consultando descripcion...')
    an=get('cid/'+str(H['cid'])+'/description/JSON',18000)
    K=[]
    for p in an['InformationList']['Information']:
     if p.get('Description'):
      t=p['Description'][:700]
      K.extend(t[i:i+41]for i in range(0,len(t),41))
      break
    ui.choose('PUBCHEM (texto original)',(K or['Sin descripcion'])+['Volver'])
   elif j==3:
    ui.screen('COLORES DE LOS ELEMENTOS')
    for i,s in enumerate(bz):
     x=8+(i%3)*104;y=33+(i//3)*37
     bC.fillCircle(x+12,y+10,9,el(s)[0]);bJ(s,x+29,y+6)
    ui.button('VOLVER',8,205,304,32)
    while True:
     x,y=ui.touch()
     if 8<=x<312 and 205<=y<237:
      ui.flash_button('VOLVER',8,205,304,32);break
 def I(X,aD):
  if not X:raise ValueError('Sin atomos disponibles')
  j=ui.choose(aD,[H['atoms'][i][0]+str(i+1)for i in X])
  return None if j is None else X[j]
 def Y():
  j=ui.choose('ORDEN DE ENLACE',['Simple','Doble','Triple'])
  return None if j is None else j+1
 def bj(aD,bH,lo,hi):
  j=ui.choose(aD,['Usar %.2f'%bH,'Introducir valor','Cancelar'])
  if j is None or j==2:return None
  if j==0:return bH
  v=ui.keyboard(aD,False)
  if not v:return None
  v=float(v.replace(',','.'))
  if not lo<=v<=hi:raise ValueError('Valor fuera de rango')
  return v
 def ak(m,dV=None):
  nonlocal H,F,A,L,B,M,by,C
  F=H;H=m;G.clear();by=None;C=False
  H['source']='Modelo editado';H['name']='Mi molecula'
  H['cid']=None;H['props']={};H['key']=None
  A=dV;L=[];B=0;M=''
  bX()
 def bN():
  nonlocal H,F,A,B,L,M,by,C
  j=ui.choose('EDITAR MODELO',['Anadir atomo enlazado','Cambiar elemento','Completar hidrogenos','Borrar atomo terminal','Crear enlace','Cambiar orden enlace','Ajustar longitud (A)','Ajustar angulo (deg)','Deshacer','Volver'])
  if j is None or j==9:return
  if j==8:
   if F is None:raise ValueError('Nada para deshacer')
   H=F;F=None;G.clear();by=None;C=False;A=None;L=[];B=0;M='';bX();return
  if j==2:
   m=clone(H);aN(m)
   ak(m,A);return
  i=A
  if i is None:i=I(list(range(len(H['atoms']))),'ATOMO DE REFERENCIA')
  if i is None:return
  m=clone(H)
  ns=J(H,i)
  if j==0:
   k=ui.choose('NUEVO ELEMENTO',list(bz))
   if k is None:return
   s=bz[k];o=Y()
   if o is None:return
   if not bQ(m,i,o)or el(s)[5]<o:raise ValueError('Valencia excedida: borra un H')
   t=ui.choose('GEOMETRIA',['Ideal aproximada','Personalizar'])
   if t is None:return
   d=al(m['atoms'][i][0],s,o);S=ac(m,i,o);cV=None;bS=None
   if t==1:
    d=bj('LONGITUD A',d,.5,4.)
    if d is None:return
    if ns:
     bS=I([k for k,o in ns],'REFERENCIA ANGULAR')
     if bS is None:return
     S=bj('ANGULO GRADOS',S,1.,180.)
     if S is None:return
     q=ui.choose('AZIMUT LOCAL',['Automatico','0','60','90','120','180','240','300'])
     if q is None:return
     if q:cV=(0,60,90,120,180,240,300)[q-1]
   k=attach(m,i,s,o,d,S,cV,bS)
   ak(m,k)
  elif j==1:
   k=ui.choose('SUSTITUIR ELEMENTO',list(bz))
   if k is None:return
   s=bz[k]
   if valence(m,i)>el(s)[5]:raise ValueError('Valencia excedida')
   m['atoms'][i]=atom(s,pos(m['atoms'][i]));ak(m,i)
  elif j==3:
   if len(ns)>1:raise ValueError('Solo atomos terminales')
   if len(m['atoms'])==1:raise ValueError('Debe quedar un atomo')
   m['atoms'].pop(i)
   m['bonds']=[(a-(a>i),b-(b>i),o)for a,b,o in m['bonds']if i!=a and i!=b]
   ak(m,None)
  elif j==4:
   aj=I([k for k in range(len(m['atoms']))if k!=i and k not in[v for v,o in ns]],'SEGUNDO ATOMO')
   if aj is None:return
   o=Y()
   if o is None:return
   if not bQ(m,i,o)or not bQ(m,aj,o):raise ValueError('Valencia excedida')
   if len(m['bonds'])>=av:raise ValueError('Limite enlaces')
   m['bonds'].append((i,aj,o));ak(m,i)
  elif j in(5,6):
   aj=I([v for v,o in ns],'ATOMO ENLAZADO')
   if aj is None:return
   if j==5:
    o=Y()
    if o is None:return
    for dT,(a,b,cI)in enumerate(m['bonds']):
     if(a==i and b==aj)or(a==aj and b==i):
      if not bQ(m,i,o,cI)or not bQ(m,aj,o,cI):raise ValueError('Valencia excedida')
      m['bonds'][dT]=(a,b,o);break
   else:
    d=norm(sub(pos(m['atoms'][i]),pos(m['atoms'][aj])))
    v=bj('LONGITUD A',d,.5,4.)
    if v is None:return
    move_bond(m,i,aj,v)
   ak(m,i)
  elif j==7:
   a=I([v for v,o in ns],'PRIMER EXTREMO')
   if a is None:return
   c=I([v for v,o in ns if v!=a],'EXTREMO A GIRAR')
   if c is None:return
   d=angle(pos(m['atoms'][a]),pos(m['atoms'][i]),pos(m['atoms'][c]))
   v=bj('ANGULO GRADOS',d,1.,180.)
   if v is None:return
   change_angle(m,a,i,c,v);ak(m,i)
 def bi():
  nonlocal B,L,M
  j=ui.choose('MEDIR: TOCA ATOMOS',['Distancia (2)','Angulo (3)','Diedro (4)','Terminar medicion'])
  if j is None:return
  B=(2,3,4,0)[j];L=[];M=''
 def dW(x,y):
  nonlocal A,L,M
  V=[]
  for i,p in enumerate(D):
   if p is None:continue
   xx,yy,z,r=p
   d=(x-xx)**2+(y-yy)**2
   if d<=(r+5)**2:V.append((0 if d<=r*r else 1,-z if d<=r*r else d,d,i))
  if not V:
   A=None;M='';return
  V.sort()
  i=V[0][3]
  if B:
   if len(L)>=B:L=[]
   if i in L:return
   L.append(i);A=i;M=''
   if len(L)==B:
    cO=[pos(H['atoms'][k])for k in L]
    if B==2:M='Distancia: %.3f A'%norm(sub(*cO))
    elif B==3:M='Angulo: %.2f grados'%angle(*cO)
    else:M='Diedro: %.2f grados'%torsion(*cO)
  else:A=i;M=''
 def cG():
  if by is None:raise ValueError('Optimiza primero')
  aF=by[2];e0=aF[0];ef=aF[-1]
  bC.fillScreen(BG);bJ('ENERGIA RELATIVA',8,5)
  bJ('Inicial %.3g | Final %.3g'%(e0,ef),8,22,cm)
  lo=min(aF);hi=max(aF);dw=max(1e-9,hi-lo)
  bC.drawLine(31,40,31,168,bl);bC.drawLine(31,168,309,168,bl)
  for k in range(5):
   y=40+k*32;bJ('%.2g'%(hi-dw*k/4),2,y,bl)
   bC.drawLine(31,y,309,y,0x24384a)
  aG=None
  for i,e in enumerate(aF):
   x=31+int(277*i/max(1,len(aF)-1));y=168-int(128*(e-lo)/dw)
   if aG:bC.drawLine(aG[0],aG[1],x,y,cM)
   else:bC.fillCircle(x,y,2,cM)
   aG=(x,y)
  bJ('%d pasos | RMS %.3g'%(len(aF)-1,by[3]),8,178)
  bJ(by[4],8,191,cm)
  ui.button('VOLVER',8,205,304,32)
  while True:
   x,y=ui.touch()
   if 8<=x<312 and 205<=y<237:
    ui.flash_button('VOLVER',8,205,304,32);return
 def cd():
  nonlocal H,F,by,C,M,B,L
  if len(H['atoms'])>40:raise ValueError('Optimizacion hasta 40 atomos')
  if not H['bonds']:raise ValueError('Sin enlaces para optimizar')
  if ui.choose('RELAJACION APROXIMADA',['Cancelar','Optimizar geometria'])!=1:return
  aR=clone(H);cA=[a[0]for a in H['atoms']];lg=time.ticks_ms()
  B=0;L=[];cs()
  ui.button('TOCA PARA DETENER',8,205,304,32)
  def bp(x):
   return[(s,x[3*i],x[3*i+1],x[3*i+2])for i,s in enumerate(cA)]
  def ch(x,h,cW):
   nonlocal lg,M
   M5.update()
   if M5.Touch.getCount():
    p=M5.Touch.getTouchPointRaw(0)
    if p[1]>=205:
     while M5.Touch.getCount():M5.update();time.sleep_ms(10)
     ui.flash_button('TOCA PARA DETENER',8,205,304,32);return True
   do=time.ticks_ms()
   if len(h)<=1 or time.ticks_diff(do,lg)>140:
    H['atoms']=bp(x);M='Opt %d | E %.4g'%(len(h)-1,h[-1]);aT(True);ay();lg=do
   return False
  try:x,h,cW,dU=minimize(H,G,ch)
  except Exception:H=aR;M='';raise
  H['atoms']=bp(x);H['source']='Modelo relajado'
  F=aR;by=(aR['atoms'],H['atoms'][:],h,cW,dU)
  C=False;M='E %.3g > %.3g'%(h[0],h[-1])
  cG()
 def ar():
  nonlocal C,M
  j=ui.choose('ENERGIA (MODELO RELATIVO)',['Optimizar geometria','Bloquear/liberar seleccionado','Desbloquear todos','Curva energia','Ver inicial/final','Volver'])
  if j==0:cd()
  elif j==1:
   if A is None:raise ValueError('Selecciona antes un atomo')
   if A in G:G.remove(A)
   else:G.add(A)
   M='%d atomos bloqueados'%len(G)
  elif j==2:G.clear();M=''
  elif j==3:cG()
  elif j==4:
   if by is None:raise ValueError('Optimiza primero')
   C=not C;H['atoms']=by[0 if C else 1][:]
   H['source']='Modelo inicial' if C else 'Modelo relajado'
   M='Inicial E %.3g'%by[2][0]if C else 'Final E %.3g'%by[2][-1]
 def dH():
  nonlocal U,ax
  j=ui.choose('OPCIONES',['Datos moleculares','Relacionadas / derivados','H: '+('visibles' if U else 'ocultos'),'Etiquetas: '+('ON' if ax else 'OFF'),'Restablecer vista','Salir','Optimizacion energetica'])
  if j==0:cr()
  elif j==1:cz()
  elif j==2:U=not U;Z()
  elif j==3:ax=not ax
  elif j==4:Z()
  elif j==5 and ag():return True
  elif j==6:ar()
  return False
 Z();cs()
 while True:
  aK=False;aG=None;ae=None;bB=False;bI=False
  br=time.ticks_ms()
  while True:
   M5.update()
   if M5.Touch.getCount():
    p=M5.Touch.getTouchPointRaw(0);x,y=p[0],p[1]
    if not aK:
     aK=True
     if 205<=y<237 and 0<=x<318:
      k=x//53
      while M5.Touch.getCount():M5.update();time.sleep_ms(15)
      ui.flash_button(bF[k],k*53+1,205,51,32)
      try:
       if k==0:bP()
       elif k==1:bN()
       elif k==2:bi()
       elif k==3:bx=max(.45,bx/1.25)
       elif k==4:bx=min(3.,bx*1.25)
       elif dH():Q=None;gc.collect();return True
      except Exception as e:cE(e)
      cs();break
     if 0<=x<320 and cN<=y<au:
      ae=(x,y);aG=bc(x,y,80)
    elif aG is not None:
     if not bB and(x-ae[0])**2+(y-ae[1])**2>=16:bB=True
     if bB:
      bf=bc(x,y,80)
      if bf!=aG:
       P=bv(P,aG,bf);aG=bf;bI=True
     do=time.ticks_ms()
     if bI and time.ticks_diff(do,br)>=30:
      br=do;aT(True);bI=False
   elif aK:
    if aG is not None:
     if bB:aT()
     else:
      try:dW(*ae)
      except Exception as e:cE(e);cs()
      aT();ay()
    aK=False;aG=None;ae=None;bB=False;bI=False
   time.sleep_ms(5)
