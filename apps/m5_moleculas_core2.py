# Moleculas V0.3 (sources/)
fD='atoms'
fE='bonds'
fF='Volver'
fG='source'
fH='props'
fI='Valencia excedida'
fJ='MolecularFormula'
fK='Modelo relajado'
fL='Modelo editado'
fM='Sin enlaces rotables libres'
fN='cid'
fO='family'
fP='cid/'
fQ='PubChem 2D (plano)'
fR='VOLVER'
fS='Cancelar'
fT='ENERGIA RELATIVA'
fU='Optimiza primero'
fV='utf-8'
fW='Alcohol'
fX='Modelo inicial'
fY='ANGULO GRADOS'
fZ='Alcano'
gd='Modelo ideal'
ge='name'
gf='C'
gg='Description'
gh='H'
gi='Mi molecula'
gj='LONGITUD A'
gk='REFERENCIA'
gl='Aromatico'
gm='CID'
gn='Continuar'
go='IUPACName'
gp='Aldehido'
gq='Detenido'
gr='ELEMENTO'
gs='PUBCHEM'
gt='Sin CID'
import M5,time,math,gc,json
BG=0x101b2c
cV=0xffffff
bS=0x9badc3
eD=0x168447
cI=0xffc65b
dZ=0x5ed0ed
PI=math.pi
eH=math.atan2
fj=math.acos
bz=math.sqrt
ae=math.cos
cg=math.sin
ea=30
aJ=190
CX=160
CY=110
bA=120
aK=180
aA={
gh:(0xf2f5f8,0x899aa9,5,.31,1.008,1),
gf:(0x788898,0x344454,9,.76,12.011,4),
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
eE=(0xa6a6b0,0x525460,9,.9,0,0)
cl=(gf,gh,'O','N','S','P','F','Cl','Br','I','B','Si')
def el(s):return aA.get(s,eE)
def dz(a,b):return tuple(x+y for x,y in zip(a,b))
def aI(a,b):return tuple(x-y for x,y in zip(a,b))
def bq(a,k):return tuple(x*k for x in a)
def dA(a,b):return sum(x*y for x,y in zip(a,b))
def cw(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def br(a):return bz(dA(a,a))
def aS(a):
 d=br(a)
 if d<1e-8:raise ValueError('Vectores coincidentes')
 return bq(a,1/d)
def dP(v,a,b):return min(b,max(a,v))
def cW(a,b,c):
 return fj(dP(dA(aS(aI(a,b)),aS(aI(c,b))),-1,1))*180/PI
def cG(a,b,c,d):
 au=aS(aI(c,b))
 u=aI(a,b);v=aI(d,c)
 u=aS(aI(u,bq(au,dA(u,au))))
 v=aS(aI(v,bq(au,dA(v,au))))
 return eH(dA(cw(u,v),au),dA(u,v))*180/PI
def X(cU,bn=None):
 if bn is None:bn=(0,0,1)if abs(cU[2])<.9 else(0,1,0)
 v=aI(bn,bq(cU,dA(bn,cU)))
 if br(v)<1e-7:return X(cU)
 return aS(v)
def az(a):return a[1:4]
def cm(s,p):return(s,p[0],p[1],p[2])
def df(dh,bB,ai,bk=None,bw=gd,aZ=None,fh=None):
 return{ge:dh,fD:bB,fE:ai,fN:bk,fG:bw,fH:aZ or{},'key':fh}
def cX(m):
 n=dict(m);n[fD]=m[fD][:];n[fE]=m[fE][:];return n
def H(m,i):
 return[(b if a==i else a,o)for a,b,o in m[fE]if i==a or i==b]
def bo(o):return 1.5 if o==4 else o
def bf(m,i):return sum(bo(o)for j,o in H(m,i))
def cR(m,i,o,dU=0):
 v=el(m[fD][i][0])[5]
 return v>0 and bf(m,i)-bo(dU)+bo(o)<=v+.001
def ay(s,t,o):
 dJ='-'.join(sorted((s,t)))
 d={'C-C':(1.54,1.34,1.20),'C-H':(1.09,),
 'C-N':(1.47,1.28,1.16),'C-O':(1.43,1.23),
 'H-O':(.96,),'H-N':(1.01,),'H-S':(1.34,),
 'C-F':(1.35,),'C-Cl':(1.77,),'Br-C':(1.94,),
 'C-I':(2.14,),'C-S':(1.82,1.60),'N-N':(1.45,1.25,1.10)}
 fe=d.get(dJ,())
 if 1<=o<=len(fe):return fe[o-1]
 return(el(s)[3]+el(t)[3])*(1 if o==1 else .9 if o==2 else .82)
def aj(m,i,o):
 s=m[fD][i][0]
 cq=[v for j,v in H(m,i)]+[o]
 if 3 in cq:return 180.
 if 2 in cq or 4 in cq:return 120.
 if s=='O':return 104.5 if any(m[fD][j][0]==gh for j,v in H(m,i))else 109.5
 if s=='N':return 107.
 return 109.47
def M(m,i,d,W=None,et=None,ar=None):
 p=az(m[fD][i]);ns=H(m,i)
 if not ns:return(1.,0.,0.)
 j=ns[0][0]if ar is None else ar
 cU=aS(aI(az(m[fD][j]),p))
 bn=None
 for k,o in H(m,j):
  if k!=i:
   bn=aI(az(m[fD][k]),az(m[fD][j]));break
 e1=X(cU,bn);e2=cw(cU,e1)
 W=(109.47 if W is None else W)*PI/180
 ct=ae(W);st=cg(W)
 dO=[aS(aI(az(m[fD][k]),p))for k,o in ns]
 def eT(a):
  return dz(bq(cU,ct),bq(dz(bq(e1,ae(a)),bq(e2,cg(a))),st))
 if et is not None:return eT(et*PI/180)
 bV=None;dX=-1e9
 for q in range(24):
  v=eT(q*PI/12)
  cJ=dz(p,bq(v,d))
  sc=-sum((dA(v,w)-ct)**2 for w in dO)*5
  for k,a in enumerate(m[fD]):
   if k!=i:
    ei=br(aI(cJ,az(a)))
    if ei<.8:sc-=10*(.8-ei)
    else:sc+=min(ei,3.)*.03
  if sc>dX:bV=v;dX=sc
 return bV
def bG(m,i,s,o=1,d=None,W=None,et=None,ar=None):
 if len(m[fD])>=bA or len(m[fE])>=aK:raise ValueError('Limite molecular')
 if not cR(m,i,o)or el(s)[5]<o:raise ValueError('Valencia neutra excedida')
 if d is None:d=ay(m[fD][i][0],s,o)
 if W is None:W=aj(m,i,o)
 v=M(m,i,d,W,et,ar)
 k=len(m[fD])
 m[fD].append(cm(s,dz(az(m[fD][i]),bq(v,d))))
 m[fE].append((i,k,o));return k
def bl(m,af=None):
 if af is None:af=list(range(len(m[fD])))
 for i in af:
  s=m[fD][i][0]
  if s==gh or s not in aA:continue
  v=el(s)[5]-bf(m,i)
  if v>=0 and abs(v-round(v))<.01:
   for _ in range(int(round(v))):bG(m,i,gh)
def bH(m,a,b):
 cS={b};eA=[b]
 while eA:
  i=eA.pop()
  for j,o in H(m,i):
   if(i==b and j==a):continue
   if j==a:raise ValueError('Enlace en anillo')
   if j not in cS:cS.add(j);eA.append(j)
 return cS
def cN(m,a,b,ek):
 Y=bH(m,a,b)
 eK=bq(aS(aI(az(m[fD][b]),az(m[fD][a]))),ek-br(aI(az(m[fD][b]),az(m[fD][a]))))
 for j in Y:m[fD][j]=cm(m[fD][j][0],dz(az(m[fD][j]),eK))
def aT(w,au,co,si):
 return dz(dz(bq(w,co),bq(cw(au,w),si)),bq(au,dA(au,w)*(1-co)))
def bK(m,a,b,c,dE):
 Y=bH(m,b,c)
 p=az(m[fD][b]);u=aS(aI(az(m[fD][a]),p));v=aS(aI(az(m[fD][c]),p))
 au=cw(u,v)
 au=aS(au)if br(au)>1e-7 else X(u)
 da=(dE-cW(az(m[fD][a]),p,az(m[fD][c])))*PI/180
 co=ae(da);si=cg(da)
 for i in Y:
  w=aI(az(m[fD][i]),p)
  z=aT(w,au,co,si)
  m[fD][i]=cm(m[fD][i][0],dz(p,z))
def aC(m):
 aV={};dc=0.;cH=False
 for a in m[fD]:
  s=a[0];aV[s]=aV.get(s,0)+1;dc+=el(s)[4]
  if s not in aA:cH=True
 dj=([gf]+([gh]if gh in aV else[])+[s for s in sorted(aV)if s not in(gf,gh)])if gf in aV else sorted(aV)
 dG=''.join(s+(str(aV[s])if aV[s]>1 else '')for s in dj)
 return dG,None if cH else dc
ap=(
('Metano',297,fZ),
('Etano',6324,fZ),
('Propano',6334,fZ),
('Eteno',6325,'Alqueno'),
('Etino',6326,'Alquino'),
('Metanol',887,fW),
('Etanol',702,fW),
('2-Propanol',3776,fW),
('Dimetil eter',8254,'Eter'),
('Metanal',712,gp),
('Etanal',177,gp),
('Acetona',180,'Cetona'),
('Acido acetico',176,'Acido carboxilico'),
('Acetato de etilo',8857,'Ester'),
('Benceno',241,gl),
('Tolueno',1140,gl),
('Fenol',996,'Fenol'),
('Anilina',6115,'Amina aromatica'),
('Ciclohexano',8078,'Cicloalcano'))
dC={
0:(1,5),1:(0,2,3,6),2:(1,7,11),3:(1,4,6),4:(3,),
5:(6,8,9),6:(5,7,10,12,13,8),7:(6,11),8:(5,6),
9:(5,10),10:(6,12,9),11:(7,10),12:(10,13,6),13:(12,6),
14:(15,16,17,18),15:(14,16,17),16:(14,15,17),17:(14,16),18:(14,)}
def cr(k):
 dh,bk,cZ=ap[k]
 m=df(dh,[cm(gf,(0.,0.,0.))],[],bk,gd,{fO:cZ},k)
 if k<14:
  fc=('','0C1','0C11C1','0C2','0C3','0O1','0C11O1','0C10C10O1','0O11C1','0O2','0O20C1','0O20C10C1','0O20O10C1','0O20O10C12C14C1')
  dL=fc[k]
  for i in range(0,len(dL),3):bG(m,int(dL[i]),dL[i+1],int(dL[i+2]))
 else:
  bi=k!=18
  bs=1.397 if bi else bz(1.54**2-.5**2)
  m[fD]=[cm(gf,(bs*ae(j*PI/3),bs*cg(j*PI/3),0. if bi else .25*(-1)**j))for j in range(6)]
  m[fE]=[(j,(j+1)%6,4 if bi else 1)for j in range(6)]
  if k in(15,16,17):bG(m,0,(gf,'O','N')[k-15],W=120)
 bl(m)
 return m
fi='https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/'
def ej(s):
 return ''.join(chr(c)if 48<=c<=57 or 65<=c<=90 or 97<=c<=122 or c in(45,46,95,126)else '%%%02X'%c for c in s.encode(fV))
class HttpError(Exception):
 pass
def eR(dm,aX=12000,fo=False):
 import requests
 gc.collect();an=None
 try:
  an=requests.get(fi+dm,timeout=12,headers={'Accept-Encoding':'identity'})
  aR=an.status_code
  if aR!=200:raise HttpError(aR)
  fy=an.raw;aB=bytearray()
  if fy is None:raise ValueError('Respuesta sin flujo')
  while True:
   es=fy.read(min(512,aX+1-len(aB)))
   if not es:break
   if fo:
    fd=bytes(aB[-12:]);eI=fd+bytes(es)
    dR=eI.find(b'\nM  END')
    eN=len(aB)-len(fd)+dR+7
   aB.extend(es)
   if len(aB)>aX:raise ValueError('Respuesta grande')
   if fo and dR>=0:return bytes(aB[:eN]).decode(fV)
  if fo:return bytes(aB).decode(fV)
  return json.loads(bytes(aB).decode(fV))
 finally:
  if an is not None:an.close()
  gc.collect()
eF='Title,MolecularFormula,MolecularWeight,IUPACName,XLogP,TPSA,HBondDonorCount,HBondAcceptorCount,RotatableBondCount,Charge'
def R(eX,fa=False):
 fq='Title,MolecularFormula,MolecularWeight' if fa else eF
 aB=eR(eX+'/property/'+fq+'/JSON',14000)
 bv=aB['PropertyTable']['Properties']
 return bv[:10]
def cP(dN):
 N=dN.splitlines()
 if len(N)<5 or 'V2000' not in N[3]:raise ValueError('SDF V2000 requerido')
 n=int(N[3][:3]);b=int(N[3][3:6])
 if not 1<=n<=bA or not 0<=b<=aK:raise ValueError('Maximo 120 atomos / 180 enlaces')
 if len(N)<4+n+b+1:raise ValueError('SDF incompleto')
 bB=[];ai=[];cS=set()
 for ak in N[4:4+n]:
  x=float(ak[:10]);y=float(ak[10:20]);z=float(ak[20:30]);s=ak[31:34].strip()
  if not s or len(s)>2 or not s.isalpha()or not all(-1000<=v<=1000 for v in(x,y,z)):raise ValueError('Atomo invalido')
  bB.append((s,x,y,z))
 for ak in N[4+n:4+n+b]:
  a=int(ak[:3])-1;c=int(ak[3:6])-1;o=int(ak[6:9])
  if not 0<=a<n or not 0<=c<n or a==c or o not in(1,2,3,4):raise ValueError('Enlace no admitido')
  dJ=(min(a,c),max(a,c))
  if dJ in cS:raise ValueError('Enlace repetido')
  cS.add(dJ);ai.append((a,c,o))
 if not any(l.startswith('M  END')for l in N[4+n+b:]):raise ValueError('SDF sin final')
 return bB,ai
def cM(bk):
 for k,p in enumerate(ap):
  if p[1]==bk:return k
 return None
def bX(bk,aZ=None):
 bk=int(bk)
 if bk<1:raise ValueError('CID invalido')
 dm=fP+str(bk)
 if aZ is None:
  bv=R(dm)
  if not bv:raise ValueError('Sin propiedades')
  aZ=bv[0]
 try:
  ck=eR(dm+'/SDF?record_type=3d',18000,True);bw='PubChem 3D'
 except HttpError as e:
  if e.args[0]!=404:raise
  ck=eR(dm+'/SDF?record_type=2d',18000,True);bw=fQ
 bB,ai=cP(ck)
 return df(aZ.get('Title')or 'CID '+str(bk),bB,ai,bk,bw,aZ,cM(bk))
def eq(bk):
 aB=eR('fastsimilarity_2d/cid/'+str(int(bk))+'/cids/JSON?Threshold=85&MaxRecords=12&MaxSeconds=8',6000)
 fu=[int(n)for n in aB['IdentifierList'][gm]if int(n)!=bk][:10]
 return R(fP+','.join(str(n)for n in fu),True)if fu else[]
def ew(q):
 q=q.strip()
 if not q:raise ValueError('Nombre vacio')
 if q.isdigit():return R(fP+q)
 for dh,bk,cZ in ap:
  if q.lower()==dh.lower():return R(fP+str(bk))
 return R('name/'+ej(q))
def eW(a,b):
 w,x,y,z=a;v,i,j,k=b
 return(w*v-x*i-y*j-z*k,w*i+x*v+y*k-z*j,
   w*j-x*k+y*v+z*i,w*k+x*j-y*i+z*v)
def dV(q):
 f=1/bz(sum(v*v for v in q))
 return tuple(v*f for v in q)
def aE():
 a=(-PI/2-.3)/2
 return eW((ae(a),cg(a),0,0),
    (ae(.25),0,0,cg(.25)))
def bD(x,y,bs):
 u=(x-CX)/bs;v=(CY-y)/bs;d=u*u+v*v
 w=bz(1-d)if d<=.5 else .5/bz(d)
 f=1/bz(d+w*w)
 return u*f,v*f,w*f
def cf(q,a,b):
 x,y,z=a;i,j,k=b
 dq=(1+x*i+y*j+z*k,y*k-z*j,z*i-x*k,x*j-y*i)
 if dq[0]<.000001:return q
 return dV(eW(dV(dq),q))
def bd(q):
 w,x,y,z=q
 return(1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),
   2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),
   2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y))
def bm(m):
 n=len(m[fD])
 if n<2 or n>40:raise ValueError('De 2 a 40 atomos')
 if any(a[0]not in aA for a in m[fD])or m[fH].get('Charge',0)not in(0,'0',None):raise ValueError('Solo neutros admitidos')
 eG=[H(m,i)for i in range(n)]
 ai=[];bF=[];bx=[];dt=set()
 for a,b,o in m[fE]:
  s=m[fD][a][0];t=m[fD][b][0]
  d=(1.397 if s==t==gf else .92*(el(s)[3]+el(t)[3]))if o==4 else ay(s,t,o)
  ai.append((a,b,d,120.+30*(bo(o)-1)));dt.add((min(a,b),max(a,b)))
  if o in(1,2,4)and s==t==gf:
   aa=[i for i,v in eG[a]if i!=b];bb=[i for i,v in eG[b]if i!=a]
   if aa and bb:
    if o==1 and all(v==1 for i,v in eG[a]+eG[b]):bx.append((aa[0],a,b,bb[0],3,1.))
    elif o in(2,4):bx.append((aa[0],a,b,bb[0],2,-1.))
 for j,ns in enumerate(eG):
  ca=ae(aj(m,j,1)*PI/180)
  for k in range(len(ns)):
   for l in range(k):
    a=ns[k][0];b=ns[l][0]
    if a!=b:
     bF.append((a,j,b,ca));dt.add((min(a,b),max(a,b)))
 ce=[(1.2 if a[0]==gh else el(a[0])[3]+.9)*.78 for a in m[fD]]
 return ai,bF,bx,dt,ce
def aN(x,ff,aD=True):
 ai,bF,bx,dt,ce=ff;n=len(ce)
 g=[0.]*len(x)if aD else None;E=0.
 def at(i):return(x[3*i],x[3*i+1],x[3*i+2])
 def bT(i,v):
  for k in range(3):g[3*i+k]+=v[k]
 def du(a,b,V,k,eY=False):
  v=aI(at(a),at(b));d=br(v);dr=d-V
  if eY and dr>=0:return 0.
  if d<1e-8:raise ValueError('Atomos coinciden')
  if aD:
   f=bq(v,k*dr/d);bT(a,f);bT(b,bq(f,-1))
  return .5*k*dr*dr
 for a,b,d,k in ai:E+=du(a,b,d,k)
 for a,j,b,c0 in bF:
  u=aI(at(a),at(j));v=aI(at(b),at(j));r=br(u);s=br(v)
  if min(r,s)<1e-8:raise ValueError('Enlaces degenerados')
  u=bq(u,1/r);v=bq(v,1/s);c=dP(dA(u,v),-1,1);de=c-c0
  E+=17.5*de*de
  if aD:
   ga=bq(aI(v,bq(u,c)),35*de/r);gb=bq(aI(u,bq(v,c)),35*de/s)
   bT(a,ga);bT(b,gb);bT(j,bq(dz(ga,gb),-1))
 def tw(t):
  a,b,c,d,dj,fp=t
  try:return 1.5*(1+fp*ae(dj*cG(at(a),at(b),at(c),at(d))*PI/180))
  except ValueError:return 0.
 for t in bx:
  E+=tw(t)
  if aD:
   for i in t[:4]:
    for k in range(3):
     j=3*i+k;dU=x[j];x[j]=dU+.0005;ep=tw(t);x[j]=dU-.0005;em=tw(t);x[j]=dU
     g[j]+=(ep-em)*1000
 for a in range(n):
  for b in range(a+1,n):
   if(a,b)not in dt:E+=du(a,b,ce[a]+ce[b],18.,True)
 return E,g
def do(x,ff,D,I=None,aX=0,bI=0,cT=.02):
 x=x[:];aO=[i for i in range(len(x))if i//3 not in D]
 if not aO:raise ValueError('Todos bloqueados')
 bC=time.ticks_ms();E,g=aN(x,ff);P=[(0,E)];dv=1;ez=.008;dn=None;M=None;it=0;de=0.
 if max(x[2::3])-min(x[2::3])<1e-6 and len(x)>6:
  bE=x[:]
  for i in aO:
   if i%3==2:bE[i]+=.02*cg(i*1.7)
  en,_=aN(bE,ff,False)
  if en<E:x=bE;E,g=aN(x,ff)
 while True:
  for i in D:
   g[3*i:3*i+3]=[0.,0.,0.]
  sq=sum(g[i]*g[i]for i in aO);cs=bz(sq/len(aO))
  fn=max(abs(g[i])for i in aO)
  if I and I(x,P,cs,it,E,de):bu=gq;break
  if cs<=cT and fn<=3*cT:bu='Convergencia local';break
  if aX and it>=aX:bu='Limite pasos';break
  if bI and time.ticks_diff(time.ticks_ms(),bC)>=bI:bu='Limite tiempo';break
  ed=0.
  if dn is not None and it%len(aO):
   ed=max(0.,min(5.,sum(g[i]*(g[i]-dn[i])for i in aO)/max(1e-20,sum(dn[i]*dn[i]for i in aO))))
  M=[-v+ed*d for v,d in zip(g,M)]if ed else[-v for v in g]
  bh=False
  for dD in range(2):
   bM=sum(g[i]*M[i]for i in aO)
   if dD or bM>=-.05*sq:M=[-v for v in g];bM=-sq
   cu=min(ez,.06/max(1e-12,max(abs(M[i])for i in aO)))
   for _ in range(16):
    bE=[v+cu*d for v,d in zip(x,M)]
    try:en,_=aN(bE,ff,False)
    except ValueError:en=1e30
    if en<=E+.0001*cu*bM and en<E:bh=True;break
    cu*=.5
   if bh:break
   ez=.004
  if not bh:bu='Sin descenso';break
  dn=g;x=bE;de=E-en;E,g=aN(x,ff);it+=1;ez=min(.04,cu*1.5)
  if it%dv==0:P.append((it,E))
  if len(P)>120:P=P[::2];dv*=2
 if P[-1][0]!=it or P[-1][1]!=E:P.append((it,E))
 return x,P,cs,bu
def dd(m,D,I=None,aX=0,bI=0,cT=.02):
 return do([v for a in m[fD]for v in az(a)],bm(m),D,I,aX,bI,cT)
def dp(m,D):
 fx=[]
 for a,b,o in m[fE]:
  if o!=1 or gh in(m[fD][a][0],m[fD][b][0]):continue
  sa,sb=m[fD][a][0],m[fD][b][0]
  if{sa,sb}=={gf,'N'}and any(v==2 and m[fD][i][0]=='O' for i,v in H(m,a if sa==gf else b)):continue
  if len(H(m,a))<2 or len(H(m,b))<2:continue
  try:Y=bH(m,a,b)
  except ValueError:continue
  Y=Y-{b}
  if Y&D:
   Y=bH(m,b,a)-{a};a,b=b,a
  if Y&D or not Y:continue
  fx.append((a,b,tuple(sorted(Y))))
 return fx
def cK(x,eZ,eP):
 x=x[:]
 for(a,b,Y),bN in zip(eZ,eP):
  if not bN:continue
  p=tuple(x[3*a:3*a+3]);au=aS(aI(tuple(x[3*b:3*b+3]),p));co=ae(bN*PI/6);si=cg(bN*PI/6)
  for i in Y:
   w=aI(tuple(x[3*i:3*i+3]),p)
   x[3*i:3*i+3]=dz(p,aT(w,au,co,si))
 return x
def by(m,D,I=None,bR=12,aW=8,dg=.25,cT=.02):
 import random
 if bR<4 or bR>24 or not 1<=aW<=100:raise ValueError('AG invalido')
 ff=bm(m);ec=[v for a in m[fD]for v in az(a)];eZ=dp(m,D);n=len(eZ)
 if not n:raise ValueError(fM)
 bV=ec[:];bj,g=aN(ec,ff);aO=[v for i,v in enumerate(g)if i//3 not in D];P=[(0,bj,bj)];cs=bz(sum(v*v for v in aO)/len(aO));aH=False;cA=0
 def cQ(k):return int(random.random()*k)
 def bY():return tuple(cQ(12)for _ in eZ)
 def er(x,h,r,i,e,de):
  return I and I(bV,P,cs,cA,bj,0.)
 ds=min(bR,12**min(n,2));cD=[(0,)*n]
 while len(cD)<ds:
  bN=bY()
  if bN not in cD:cD.append(bN)
 for fz in range(1,aW+1):
  ab=[]
  for bN in cD:
   try:
    x,h,r,eC=do(cK(ec,eZ,bN),ff,D,er,aX=50,cT=max(.08,cT))
    e=h[-1][1];cA+=1
   except ValueError:continue
   if e<bj:bj=e;bV=x;cs=r
   if eC==gq:aH=True;break
   ab.append((e,bN))
  if ab or aH:P.append((fz,bj,sum(e for e,g in ab)/len(ab)if ab else None))
  if aH:break
  if not ab:raise ValueError('Sin conformaciones')
  if n==1 and ds==12:break
  ab.sort();eM=ab[:max(1,len(ab)//3)]
  def dl():
   return min(ab[cQ(len(ab))],ab[cQ(len(ab))])[1]
  cD=[g for e,g in eM]
  for _ in range(ds*20):
   if len(cD)>=ds:break
   a=dl();b=dl()
   g=tuple(((a[i]if cQ(2)else b[i])+1+cQ(11))%12 if random.random()<dg else(a[i]if cQ(2)else b[i])for i in range(n))
   if g not in cD:cD.append(g)
  while len(cD)<ds:
   g=bY()
   if g not in cD:cD.append(g)
  if I and I(bV,P,cs,cA,bj,0.):aH=True;break
 if aH:return bV,P,cs,'AG detenido'
 def ev(x,h,r,i,e,de):
  return I and I(x,P,r,cA,e,de)
 x,h,cs,eC=do(bV,ff,D,ev,cT=cT)
 P.append((P[-1][0]+1,h[-1][1],None))
 return x,P,cs,'AG: '+eC
def ejecutar():
 import wifi_v15 as ui
 dB=M5.Lcd
 F=ui.choose
 bJ=ui.button
 dY=ui.touch
 cB=ui.flash_button
 bZ=ui.keyboard
 aQ=ui.screen
 eO=dB.fillScreen
 ak=dB.drawLine
 aM=dB.fillCircle
 eu=dB.fillRect
 cF=time.ticks_ms
 eL=time.ticks_diff
 cE=time.sleep_ms
 K=cr(6)
 J=None;D=set();cj=None;C=False
 T=aE();ci=1.
 Z=True;aP=False
 A=None;B=0;O=[];Q=''
 bQ=(0.,0.,0.);fk=40.
 G=[]
 U=None;ad=False
 cv=('Abrir','Editar','Medir','-','+','Menu')
 def ck(s,x,y,fg=cV,bg=BG,fs=None):
  V=dB if fs is None else fs
  V.setTextColor(fg,bg)
  V.setTextSize(1);V.drawString(str(s),x,y)
 def db():
  nonlocal bQ,fk
  eV=[az(a)for a in K[fD]if Z or a[0]!=gh]
  if not eV:eV=[az(a)for a in K[fD]]
  bQ=tuple(sum(p[i]for p in eV)/len(eV)for i in range(3))
  cd=max([br(aI(p,bQ))for p in eV]+[.4])
  fk=min(50.,62./cd)
 def ah():
  nonlocal ci,T,A,O,B,Q
  ci=1.;T=aE();A=None;O=[];B=0;Q=''
  db()
 def eg(x,y,xx,yy,eB,aL):
  dx=xx-x;dy=yy-y;lo=0.;hi=1.
  for p,q in((-dx,x-2),(dx,317-x),(-dy,y-eB-2),(dy,aL-3-y)):
   if p==0:
    if q<0:return None
   else:
    r=q/p
    if p<0:lo=max(lo,r)
    else:hi=min(hi,r)
    if lo>hi:return None
  return int(x+lo*dx),int(y+lo*dy),int(x+hi*dx),int(y+hi*dy)
 def dk(V,ch,S):
  nonlocal G
  eB=ea-ch;aL=aJ-ch;cy=CY-ch
  eu=V.fillRect;ak=V.drawLine;aM=V.fillCircle;dI=V.drawCircle
  eu(0,eB,320,aJ-ea,BG)
  r=bd(T);dW=fk*ci
  G=[];bO=[]
  for i,a in enumerate(K[fD]):
   if not Z and a[0]==gh:
    G.append(None);continue
   x,y,z=aI(az(a),bQ)
   u=r[0]*x+r[1]*y+r[2]*z;v=r[3]*x+r[4]*y+r[5]*z;d=r[6]*x+r[7]*y+r[8]*z
   cd=max(3,min(18,int(el(a[0])[2]*bz(ci))))
   p=(int(CX+dW*u),int(cy-dW*v),d,cd)
   G.append((p[0],p[1]+ch,d,cd));bO.append((d,1,i))
  for j,(a,b,o)in enumerate(K[fE]):
   if G[a]is not None and G[b]is not None:
    bO.append(((G[a][2]+G[b][2])/2,0,j))
  bO.sort()
  for fr,fl,i in bO:
   if fl==0:
    a,b,o=K[fE][i];x,y,_,ra=G[a];xx,yy,_,rb=G[b];y-=ch;yy-=ch
    dx=xx-x;dy=yy-y;d=bz(dx*dx+dy*dy)
    if d<1:continue
    ux=-dy/d;uy=dx/d
    ey=(0,)if o==1 else(-2,2)if o in(2,4)else(-4,0,4)
    for k,fw in enumerate(ey):
     u=int(round(ux*fw));v=int(round(uy*fw))
     if o==4 and k==1:
      for f in(0.,.4,.8):
       p=eg(x+u+dx*f,y+v+dy*f,x+u+dx*min(1.,f+.19),y+v+dy*min(1.,f+.19),eB,aL)
       if p:ak(p[0],p[1],p[2],p[3],0xc0cddb)
     else:
      p=eg(x+u,y+v,xx+u,yy+v,eB,aL)
      if p:
       ak(p[0],p[1],p[2],p[3],0xa3b7c9)
       if o==1:
        q=eg(x+u+1,y+v,xx+u+1,yy+v,eB,aL)
        if q:ak(q[0],q[1],q[2],q[3],0x829bad)
   else:
    x,y,d,cd=G[i];y-=ch
    if not cd+2<=x<318-cd or not eB+cd+2<=y<aL-cd-2:continue
    s=K[fD][i][0];eJ,ex=el(s)[:2]
    aM(x,y,cd,ex)
    aM(x-1,y-1,max(2,cd-2),eJ)
    if cd>=7:aM(x-cd//3,y-cd//3,2,0xffffff)
    if i==A or i in O or i in D:dI(x,y,cd+2,eD if i in D else cI if i==A else dZ)
    if S:
     dN=s+str(i+1)if aP else str(i+1)
     if ch:
      ck(dN,min(x+cd+1,290),y-3,cV,BG,V)
     else:ck(dN,min(x+cd+1,290),y-3)
 def bt(cn=False):
  nonlocal U,ad
  S=(aP or B>0)and not cn
  if not ad:
   ad=True
   try:
    U=dB.newCanvas(320,aJ-ea,16,True)
    if U is None or U.width()!=320 or U.height()!=aJ-ea:raise MemoryError()
   except Exception:
    U=None;gc.collect()
  if U is not None:
   try:dk(U,ea,S);U.push(0,ea);return
   except Exception:U=None;gc.collect()
  bC=getattr(dB,'startWrite',None);eN=getattr(dB,'endWrite',None)
  if bC is not None and eN is not None:
   try:bC()
   except Exception:bC=None
  if bC is not None and eN is not None:
   try:dk(dB,0,S)
   finally:eN()
  else:dk(dB,0,S)
 def aR():
  eu(0,aJ,320,14,BG)
  if Q:dH=Q
  elif B:dH='Medir: %d/%d atomos'%(len(O),B)
  elif A is not None:
   a=K[fD][A];dH='%s%d | enlaces %g | %s'%(a[0],A+1,bf(K,A),'Bloqueado' if A in D else 'toca Editar')
  else:dH='Arrastra: gira | toca: elige'
  ck(dH[:48],5,192,cI if Q or B else bS)
 def cY():
  eO(BG)
  ck(K[ge][:31],5,4,cV)
  f=K[fH].get(fJ)or aC(K)[0]
  ck(('%s | %s'%(f,K[fG]))[:48],5,17,bS)
  for i,s in enumerate(cv):bJ(s,i*53+1,205,51,32)
  bt();aR()
 def dQ(e):
  dH=str(e)
  if isinstance(e,HttpError):
   eh=e.args[0]
   dH='PubChem HTTP '+str(eh)
   if eh==404:dH='Sin coincidencia o estructura'
   elif eh in(429,503):dH='PubChem ocupado; reintentar'
  F('Aviso',[dH[:43],fF])
 def dw():
  if not ui.wlan().isconnected():raise ValueError('Conecta WiFi')
 def aq():
  if K[fG]in(fL,fK,fX):
   return F('Descartar modelo?',[fS,gn])==1
  return True
 def aF(m):
  nonlocal K,J,cj,C
  K=m;J=None;D.clear();cj=None;C=False;ah()
 def aY(bk,aZ=None):
  dw();aQ('Descargando...')
  aF(bX(bk,aZ))
 def aU(bv,ba):
  if not bv:raise ValueError('Sin resultados')
  j=F(ba,[(str(p.get('Title')or 'CID '+str(p[gm]))+' '+str(p.get(fJ,'')))[:43]for p in bv])
  if j is not None:return bv[j]
  return None
 def av(dT,ba):
  j=F(ba,[ap[i][0]+' | '+ap[i][2]for i in dT])
  return None if j is None else dT[j]
 def cO():
  j=F('ABRIR',['Biblioteca local','Buscar en PubChem','Nueva',fF])
  if j is None or j==3:return
  if j==0:
   k=av(list(range(len(ap))),'BIBLIOTECA')
   if k is not None and aq():aF(cr(k))
  elif j==1:
   q=bZ('Nombre/CID',False)
   if not q:return
   dw();aQ('Buscando...')
   p=aU(ew(q),'RESULTADOS PUBCHEM')
   if p is not None and aq():aY(p[gm],p)
  else:
   k=F('ATOMO',list(cl))
   if k is not None and aq():
    aF(df(gi,[cm(cl[k],(0.,0.,0.))],[],bw=fL))
 def bp():
  f,dc=aC(K);p=K[fH]
  N=['Formula: '+str(p.get(fJ,f)),
   'Masa: '+str(p.get('MolecularWeight','%.3f'%dc if dc is not None else '?'))+' g/mol',
   'Atomos: %d'%len(K[fD]),
   'Enlaces: %d'%len(K[fE]),
   'Origen: '+K[fG]]
  if K[fN]is not None:N.append('CID: '+str(K[fN]))
  if p.get(fO):N.append('Familia: '+p[fO])
  for fh,eS in(('XLogP','XLogP calc.'),('TPSA','TPSA A2'),('HBondDonorCount','Donantes H'),('HBondAcceptorCount','Aceptores H'),('RotatableBondCount','Enlaces rotables'),('Charge','Carga formal')):
   if fh in p:N.append(eS+': '+str(p[fh]))
  if p.get(go):
   t='IUPAC: '+p[go]
   N.extend(t[i:i+41]for i in range(0,len(t),41))
  if K[fG].startswith('Modelo'):N.append('Geometria aproximada')
  if K[fG]==fQ:N.append('H implicitos')
  return N
 def dK():
  k=K['key'];bk=K[fN]
  j=F('RELACIONADAS',['Ejemplos locales','Similares (2D)',fF])
  if j==0:
   if k is None:raise ValueError('Sin ejemplos')
   z=av(list(dC.get(k,())),'EJEMPLOS')
   if z is not None and aq():aF(cr(z))
  elif j==1:
   if bk is None:raise ValueError('Busca en PubChem')
   dw();aQ('Buscando similitud 2D...')
   p=aU(eq(bk),'SIMILARES (2D)')
   if p is not None and aq():aY(p[gm])
 def dF():
  while True:
   j=F('DATOS',['Propiedades','Actualizar PubChem','Descripcion PubChem','Leyenda',fF])
   if j is None or j==4:return
   if j==0:F(K[ge][:40],bp()+[fF])
   elif j==1:
    if K[fN]is None:raise ValueError(gt)
    dw();aQ('Consultando PubChem...')
    bv=R(fP+str(K[fN]))
    if bv:
     ft=K[fH].get(fO)
     K[fH]=bv[0]
     if ft:K[fH][fO]=ft
    F(gs,bp()+[fF])
   elif j==2:
    if K[fN]is None:raise ValueError(gt)
    dw();aQ('Descripcion...')
    aB=eR(fP+str(K[fN])+'/description/JSON',18000)
    N=[]
    for p in aB['InformationList']['Information']:
     if p.get(gg):
      t=p[gg][:700]
      N.extend(t[i:i+41]for i in range(0,len(t),41))
      break
    F(gs,(N or['Sin descripcion'])+[fF])
   elif j==3:
    aQ('ELEMENTOS')
    for i,s in enumerate(cl):
     x=8+(i%3)*104;y=33+(i//3)*37
     aM(x+12,y+10,9,el(s)[0]);ck(s,x+29,y+6)
    bJ(fR,8,205,304,32)
    while True:
     x,y=dY()
     if 8<=x<312 and 205<=y<237:
      cB(fR,8,205,304,32);break
 def L(af,ba):
  if not af:raise ValueError('Sin atomos disponibles')
  j=F(ba,[K[fD][i][0]+str(i+1)for i in af])
  return None if j is None else af[j]
 def ag():
  j=F('ENLACE',['Simple','Doble','Triple'])
  return None if j is None else j+1
 def al(ba,cx,lo,hi):
  j=F(ba,['Usar %.2f'%cx,'Introducir valor',fS])
  if j is None or j==2:return None
  if j==0:return cx
  v=bZ(ba,False)
  if not v:return None
  v=float(v.replace(',','.'))
  if not lo<=v<=hi:raise ValueError('Valor fuera de rango')
  return v
 def ax(m,fB=None):
  nonlocal K,J,A,O,B,Q,cj,C
  J=K;K=m;D.clear();cj=None;C=False
  K[fG]=fL;K[ge]=gi
  K[fN]=None;K[fH]={};K['key']=None
  A=fB;O=[];B=0;Q=''
  db()
 def cL():
  nonlocal K,J,A,B,O,Q,cj,C
  j=F('EDITAR',['Anadir atomo','Elemento','Completar H','Borrar terminal','Crear enlace','Orden enlace','Longitud (A)','Angulo (deg)','Deshacer',fF])
  if j is None or j==9:return
  if j==8:
   if J is None:raise ValueError('Nada para deshacer')
   K=J;J=None;D.clear();cj=None;C=False;A=None;O=[];B=0;Q='';db();return
  if j==2:
   m=cX(K);bl(m)
   ax(m,A);return
  i=A
  if i is None:i=L(list(range(len(K[fD]))),gk)
  if i is None:return
  m=cX(K)
  ns=H(K,i)
  if j==0:
   k=F(gr,list(cl))
   if k is None:return
   s=cl[k];o=ag()
   if o is None:return
   if not cR(m,i,o)or el(s)[5]<o:raise ValueError('Valencia: borra un H')
   t=F('GEOMETRIA',['Ideal','Personalizar'])
   if t is None:return
   d=ay(m[fD][i][0],s,o);W=aj(m,i,o);et=None;cU=None
   if t==1:
    d=al(gj,d,.5,4.)
    if d is None:return
    if ns:
     cU=L([k for k,o in ns],gk)
     if cU is None:return
     W=al(fY,W,1.,180.)
     if W is None:return
     q=F('AZIMUT',['Automatico','0','60','90','120','180','240','300'])
     if q is None:return
     if q:et=(0,60,90,120,180,240,300)[q-1]
   k=bG(m,i,s,o,d,W,et,cU)
   ax(m,k)
  elif j==1:
   k=F(gr,list(cl))
   if k is None:return
   s=cl[k]
   if bf(m,i)>el(s)[5]:raise ValueError(fI)
   m[fD][i]=cm(s,az(m[fD][i]));ax(m,i)
  elif j==3:
   if len(ns)>1:raise ValueError('Solo terminales')
   if len(m[fD])==1:raise ValueError('Minimo un atomo')
   m[fD].pop(i)
   m[fE]=[(a-(a>i),b-(b>i),o)for a,b,o in m[fE]if i!=a and i!=b]
   ax(m,None)
  elif j==4:
   aw=L([k for k in range(len(m[fD]))if k!=i and k not in[v for v,o in ns]],'ATOMO 2')
   if aw is None:return
   o=ag()
   if o is None:return
   if not cR(m,i,o)or not cR(m,aw,o):raise ValueError(fI)
   if len(m[fE])>=aK:raise ValueError('Limite enlaces')
   m[fE].append((i,aw,o));ax(m,i)
  elif j in(5,6):
   aw=L([v for v,o in ns],'ENLAZADO')
   if aw is None:return
   if j==5:
    o=ag()
    if o is None:return
    for fA,(a,b,dU)in enumerate(m[fE]):
     if(a==i and b==aw)or(a==aw and b==i):
      if not cR(m,i,o,dU)or not cR(m,aw,o,dU):raise ValueError(fI)
      m[fE][fA]=(a,b,o);break
   else:
    d=br(aI(az(m[fD][i]),az(m[fD][aw])))
    v=al(gj,d,.5,4.)
    if v is None:return
    cN(m,i,aw,v)
   ax(m,i)
  elif j==7:
   a=L([v for v,o in ns],'EXTREMO 1')
   if a is None:return
   c=L([v for v,o in ns if v!=a],'EXTREMO 2')
   if c is None:return
   d=cW(az(m[fD][a]),az(m[fD][i]),az(m[fD][c]))
   v=al(fY,d,1.,180.)
   if v is None:return
   bK(m,a,i,c,v);ax(m,i)
 def bP():
  nonlocal B,O,Q
  j=F('MEDIR ATOMOS',['Distancia (2)','Angulo (3)','Diedro (4)','Terminar'])
  if j is None:return
  B=(2,3,4,0)[j];O=[];Q=''
 def fC(x,y):
  nonlocal A,O,Q
  ac=[]
  for i,p in enumerate(G):
   if p is None:continue
   xx,yy,z,r=p
   d=(x-xx)**2+(y-yy)**2
   if d<=(r+5)**2:ac.append((0 if d<=r*r else 1,-z if d<=r*r else d,d,i))
  if not ac:
   A=None;Q='';return
  ac.sort()
  i=ac[0][3]
  if B:
   if len(O)>=B:O=[]
   if i in O:return
   O.append(i);A=i;Q=''
   if len(O)==B:
    eb=[az(K[fD][k])for k in O]
    if B==2:Q='Distancia: %.3f A'%br(aI(*eb))
    elif B==3:Q='Angulo: %.2f grados'%cW(*eb)
    else:Q='Diedro: %.2f grados'%cG(*eb)
  else:A=i;Q=''
 def dS():
  if cj is None:raise ValueError(fU)
  P=cj[2];e0=P[0][1];ef=P[-1][1];cp=len(P[0])==3
  eO(BG)
  if cp:ck('AG: Mejor',8,5,dZ);ck('Media',102,5,cI)
  else:ck(fT,8,5)
  ck('Inicial %.3g | Final %.3g'%(e0,ef),8,22,cI)
  lo=min(p[1]for p in P);hi=max(max(v for v in p[1:]if v is not None)for p in P);fb=max(1e-9,hi-lo)
  ak(31,40,31,168,bS);ak(31,168,309,168,bS)
  for k in range(5):
   y=40+k*32;ck('%.2g'%(hi-fb*k/4),2,y,bS)
   ak(31,y,309,y,0x24384a)
  for cC in range(1,3 if cp else 2):
   bc=None
   for p in P:
    if cC>=len(p)or p[cC]is None:continue
    x=31+int(277*p[0]/max(1,P[-1][0]));y=168-int(128*(p[cC]-lo)/fb)
    fg=cI if cC==2 else dZ
    if bc:ak(bc[0],bc[1],x,y,fg)
    else:aM(x,y,2,fg)
    bc=(x,y)
  ck(('AG | ' if cp else '%d pasos | '%P[-1][0])+'RMS %.3g'%cj[3],8,178)
  ck(cj[4],8,191,cI)
  bJ(fR,8,205,304,32)
  while True:
   x,y=dY()
   if 8<=x<312 and 205<=y<237:
    cB(fR,8,205,304,32);return
 def di(cp=False):
  nonlocal K,J,cj,C,Q,B,O
  if len(K[fD])>40:raise ValueError('Maximo 40 atomos')
  if not K[fE]:raise ValueError('Sin enlaces para optimizar')
  if cp:
   n=len(dp(K,D))
   if not n:raise ValueError(fM)
   cD=al('POBLACION',12,4,24)
   if cD is None:return
   eQ=al('GENERACIONES',8,1,100)
   if eQ is None:return
   fv=al('MUTACION %',25,0,100)
   if fv is None:return
  else:
   eo=F('MINIMO LOCAL',['Continuo','Rapido 120','Preciso 2000',fS])
   if eo is None or eo==3:return
  cT=al('TOL. RMS',.02,.001,.1)
  if cT is None:return
  am=cX(K);dM=[a[0]for a in K[fD]];lg=cF()
  B=0;O=[];cY()
  def bU(x):
   return[(s,x[3*i],x[3*i+1],x[3*i+2])for i,s in enumerate(dM)]
  def bW():
   bJ('PAUSA',8,205,304,32)
  bW()
  def cc(x,h,cs,it,e,de):
   nonlocal lg,Q
   M5.update();cE(1)
   if M5.Touch.getCount():
    p=M5.Touch.getTouchPointRaw(0)
    if p[1]>=205:
     while M5.Touch.getCount():M5.update();cE(10)
     cB('PAUSA',8,205,304,32)
     ee=F('EN PAUSA',[gn,'Finalizar'])
     if ee==1:return True
     cY();bW()
   eU=cF()
   if eL(eU,lg)>140:
    K[fD]=bU(x)
    Q=('AG %d | E %.3g'%(it,e))if cp else('%d E %.3g dE %.1g RMS %.2g'%(it,e,de,cs))
    bt(True);aR();lg=eU
   return False
  try:
   if cp:x,h,cs,eC=by(am,D,cc,int(cD),int(eQ),fv/100,cT)
   else:x,h,cs,eC=dd(am,D,cc,(0,120,2000)[eo],0,cT)
  except Exception:K=am;Q='';raise
  K[fD]=bU(x);K[fG]=fK
  J=am;cj=(am[fD],K[fD][:],h,cs,eC)
  C=False;Q='E %.3g > %.3g'%(h[0][1],h[-1][1])
  dS()
 def aG():
  nonlocal C,Q
  j=F(fT,['Local','Global (AG)','Bloquear/liberar','Liberar todos','Grafica','Inicial/final',fF])
  if j in(0,1):di(j==1)
  elif j==2:
   if A is None:raise ValueError('Selecciona un atomo')
   if A in D:D.remove(A)
   else:D.add(A)
   Q='%d atomos bloqueados'%len(D)
  elif j==3:D.clear();Q=''
  elif j==4:dS()
  elif j==5:
   if cj is None:raise ValueError(fU)
   C=not C;K[fD]=cj[0 if C else 1][:]
   K[fG]=fX if C else fK
   Q='Inicial E %.3g'%cj[2][0][1]if C else 'Final E %.3g'%cj[2][-1][1]
 def fm():
  nonlocal Z,aP
  j=F('OPCIONES',['Datos','Derivados','H: '+('visibles' if Z else 'ocultos'),'Etiquetas: '+('ON' if aP else 'OFF'),'Reset vista','Salir','Energia'])
  if j==0:dF()
  elif j==1:dK()
  elif j==2:Z=not Z;ah()
  elif j==3:aP=not aP
  elif j==4:ah()
  elif j==5 and aq():return True
  elif j==6:aG()
  return False
 ah();cY()
 while True:
  be=False;bc=None;ao=None;cn=False;cz=False
  cb=cF()
  while True:
   M5.update()
   if M5.Touch.getCount():
    p=M5.Touch.getTouchPointRaw(0);x,y=p[0],p[1]
    if not be:
     be=True
     if 205<=y<237 and 0<=x<318:
      k=x//53
      while M5.Touch.getCount():M5.update();cE(15)
      cB(cv[k],k*53+1,205,51,32)
      try:
       if k==0:cO()
       elif k==1:cL()
       elif k==2:bP()
       elif k==3:ci=max(.45,ci/1.25)
       elif k==4:ci=min(3.,ci*1.25)
       elif fm():U=None;gc.collect();return True
      except Exception as e:dQ(e)
      cY();break
     if 0<=x<320 and ea<=y<aJ:
      ao=(x,y);bc=bD(x,y,80)
    elif bc is not None:
     if not cn and(x-ao[0])**2+(y-ao[1])**2>=16:cn=True
     if cn:
      bL=bD(x,y,80)
      if bL!=bc:
       T=cf(T,bc,bL);bc=bL;cz=True
     eU=cF()
     if cz and eL(eU,cb)>=30:
      cb=eU;bt(True);cz=False
   elif be:
    if bc is not None:
     if cn:bt()
     else:
      try:fC(*ao)
      except Exception as e:dQ(e);cY()
      bt();aR()
    be=False;bc=None;ao=None;cn=False;cz=False
   cE(5)
