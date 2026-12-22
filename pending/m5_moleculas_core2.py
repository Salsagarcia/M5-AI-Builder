# Moleculas V0.4 (sources/)
A='atoms'
P='bonds'
ak='cid'
az='C'
aA='H'
bh='CID'
bi='Volver'
bj='source'
bD='props'
cg='cid/'
dD='name'
eJ='Cancelar'
eK='MolecularFormula'
eL='Title'
eM='VOLVER'
eN='Valencia excedida'
eO='key'
eP='utf-8'
fZ='Alcano'
gd='Alcohol'
ge='Charge'
gf='Modelo editado'
gg='Modelo relajado'
gh='PUBCHEM'
gi='family'
gk='ANGULO GRADOS'
gl='Aldehido'
gm='Aromatico'
gn='Buscando...'
go='Continuar'
gp='Description'
gq='Detenido'
gr='ELEMENTO'
gs='ENERGIA RELATIVA'
gt='IUPACName'
gu='LONGITUD A'
gv='Mi molecula'
gw='Modelo ideal'
gx='Modelo inicial'
gy='Optimiza primero'
gz='PubChem 2D (plano)'
gA='REFERENCIA'
gB='RELACIONADAS'
gC='Sin CID'
gD='Sin datos'
gE='Sin enlaces rotables libres'
import M5,time,math,gc,json;BG=0x101b2c;cP=0xffffff;bE=0x9badc3;eQ=0x168447;bl=0xffc65b;cN=0x5ed0ed;PI=math.pi;eV=math.atan2;eU=math.acos;ay=math.sqrt;aB=math.cos;aM=math.sin;aR=30;bk=190;CX=160;CY=110;dF=120;cO=180
ch={
aA:(0xf2f5f8,0x899aa9,5,.31,1.008,1),
az:(0x788898,0x344454,9,.76,12.011,4),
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
eR=(0xa6a6b0,0x525460,9,.9,0,0);aQ=(az,aA,'O','N','S','P','F','Cl','Br','I','B','Si')
def el(s):return ch.get(s,eR)
def aq(a,b):return tuple(x+y for x,y in zip(a,b))
def D(a,b):return tuple(x-y for x,y in zip(a,b))
def K(a,k):return tuple(x*k for x in a)
def au(a,b):return sum(x*y for x,y in zip(a,b))
def cr(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def ao(a):return ay(au(a,a))
def ag(a):
 d=ao(a)
 if d<1e-8:raise ValueError('Vectores coincidentes')
 return K(a,1/d)
def dK(v,a,b):return min(b,max(a,v))
def cR(a,b,c):
 return eU(dK(au(ag(D(a,b)),ag(D(c,b))),-1,1))*180/PI
def eE(a,b,c,d):
 S=ag(D(c,b));u=D(a,b);v=D(d,c);u=ag(D(u,K(S,au(u,S))));v=ag(D(v,K(S,au(v,S))));return eV(au(cr(u,v),S),au(u,v))*180/PI
def du(b,a=None):
 if a is None:a=(0,0,1)if abs(b[2])<.9 else(0,1,0)
 v=D(a,K(b,au(a,b)))
 if ao(v)<1e-7:return du(b)
 return ag(v)
def C(a):return a[1:4]
def aS(s,p):return(s,p[0],p[1],p[2])
def dl(c,b,X,M=None,cb=gw,a=None,d=None):
 return{dD:c,A:b,P:X,ak:M,bj:cb,bD:a or{},eO:d}
def cZ(m):
 n=dict(m);n[A]=m[A][:];n[P]=m[P][:];return n
def an(m,i):
 return[(b if a==i else a,o)for a,b,o in m[P]if i==a or i==b]
def bo(o):return 1.5 if o==4 else o
def cf(m,i):return sum(bo(o)for j,o in an(m,i))
def bx(m,i,o,a=0):
 v=el(m[A][i][0])[5];return v>0 and cf(m,i)-bo(a)+bo(o)<=v+.001
def dk(s,t,o):
 b='-'.join(sorted((s,t)))
 d={'C-C':(1.54,1.34,1.20),'C-H':(1.09,),
 'C-N':(1.47,1.28,1.16),'C-O':(1.43,1.23),
 'H-O':(.96,),'H-N':(1.01,),'H-S':(1.34,),
 'C-F':(1.35,),'C-Cl':(1.77,),'Br-C':(1.94,),
 'C-I':(2.14,),'C-S':(1.82,1.60),'N-N':(1.45,1.25,1.10)}
 a=d.get(b,())
 if 1<=o<=len(a):return a[o-1]
 return(el(s)[3]+el(t)[3])*(1 if o==1 else .9 if o==2 else .82)
def dj(m,i,o):
 s=m[A][i][0];a=[v for j,v in an(m,i)]+[o]
 if 3 in a:return 180.
 if 2 in a or 4 in a:return 120.
 if s=='O':return 104.5 if any(m[A][j][0]==aA for j,v in an(m,i))else 109.5
 if s=='N':return 107.
 return 109.47
def aG(m,i,d,W=None,l=None,n=None):
 p=C(m[A][i]);f=an(m,i)
 if not f:return(1.,0.,0.)
 j=f[0][0]if n is None else n;c=ag(D(C(m[A][j]),p));h=None
 for k,o in an(m,j):
  if k!=i:
   h=D(C(m[A][k]),C(m[A][j]));break
 s=du(c,h);u=cr(c,s);W=(109.47 if W is None else W)*PI/180;r=aB(W);z=aM(W);y=[ag(D(C(m[A][k]),p))for k,o in f]
 def ek(a):
  return aq(K(c,r),K(aq(K(s,aB(a)),K(u,aM(a))),z))
 if l is not None:return ek(l*PI/180)
 g=None;t=-1e9
 for q in range(24):
  v=ek(q*PI/12);x=aq(p,K(v,d));b=-sum((au(v,w)-r)**2 for w in y)*5
  for k,a in enumerate(m[A]):
   if k!=i:
    e=ao(D(x,C(a)))
    if e<.8:b-=10*(.8-e)
    else:b+=min(e,3.)*.03
  if b>t:g=v;t=b
 return g
def ck(m,i,s,o=1,d=None,W=None,a=None,b=None):
 if len(m[A])>=dF or len(m[P])>=cO:raise ValueError('Limite molecular')
 if not bx(m,i,o)or el(s)[5]<o:raise ValueError(eN)
 if d is None:d=dk(m[A][i][0],s,o)
 if W is None:W=dj(m,i,o)
 v=aG(m,i,d,W,a,b);k=len(m[A]);m[A].append(aS(s,aq(C(m[A][i]),K(v,d))));m[P].append((i,k,o));return k
def dL(m,a=None):
 if a is None:a=list(range(len(m[A])))
 for i in a:
  s=m[A][i][0]
  if s==aA or s not in ch:continue
  v=el(s)[5]-cf(m,i)
  if v>=0 and abs(v-round(v))<.01:
   for _ in range(int(round(v))):ck(m,i,aA)
def cl(m,a,b):
 c={b};d=[b]
 while d:
  i=d.pop()
  for j,o in an(m,i):
   if(i==b and j==a):continue
   if j==a:raise ValueError('Enlace en anillo')
   if j not in c:c.add(j);d.append(j)
 return c
def fy(m,a,b,e):
 c=cl(m,a,b);d=K(ag(D(C(m[A][b]),C(m[A][a]))),e-ao(D(C(m[A][b]),C(m[A][a]))))
 for j in c:m[A][j]=aS(m[A][j][0],aq(C(m[A][j]),d))
def dH(w,S,a,b):
 return aq(aq(K(w,a),K(cr(S,w),b)),K(S,au(S,w)*(1-a)))
def eZ(m,a,b,c,g):
 e=cl(m,b,c);p=C(m[A][b]);u=ag(D(C(m[A][a]),p));v=ag(D(C(m[A][c]),p));S=cr(u,v);S=ag(S)if ao(S)>1e-7 else du(u);d=(g-cR(C(m[A][a]),p,C(m[A][c])))*PI/180;f=aB(d);h=aM(d)
 for i in e:
  w=D(C(m[A][i]),p);z=dH(w,S,f,h);m[A][i]=aS(m[A][i][0],aq(p,z))
def dh(m):
 b={};c=0.;d=False
 for a in m[A]:
  s=a[0];b[s]=b.get(s,0)+1;c+=el(s)[4]
  if s not in ch:d=True
 e=([az]+([aA]if aA in b else[])+[s for s in sorted(b)if s not in(az,aA)])if az in b else sorted(b);f=''.join(s+(str(b[s])if b[s]>1 else '')for s in e);return f,None if d else c
bm=(
('Metano',297,fZ),
('Etano',6324,fZ),
('Propano',6334,fZ),
('Eteno',6325,'Alqueno'),
('Etino',6326,'Alquino'),
('Metanol',887,gd),
('Etanol',702,gd),
('2-Propanol',3776,gd),
('Dimetil eter',8254,'Eter'),
('Metanal',712,gl),
('Etanal',177,gl),
('Acetona',180,'Cetona'),
('Acido acetico',176,'Acido carboxilico'),
('Acetato de etilo',8857,'Ester'),
('Benceno',241,gm),
('Tolueno',1140,gm),
('Fenol',996,'Fenol'),
('Anilina',6115,'Amina aromatica'),
('Ciclohexano',8078,'Cicloalcano'))
eT={
0:(1,5),1:(0,2,3,6),2:(1,7,11),3:(1,4,6),4:(3,),
5:(6,8,9),6:(5,7,10,12,13,8),7:(6,11),8:(5,6),
9:(5,10),10:(6,12,9),11:(7,10),12:(10,13,6),13:(12,6),
14:(15,16,17,18),15:(14,16,17),16:(14,15,17),17:(14,16),18:(14,)}
def dw(k):
 d,M,e=bm[k];m=dl(d,[aS(az,(0.,0.,0.))],[],M,gw,{gi:e},k)
 if k<14:
  f=('','0C1','0C11C1','0C2','0C3','0O1','0C11O1','0C10C10O1','0O11C1','0O2','0O20C1','0O20C10C1','0O20O10C1','0O20O10C12C14C1');a=f[k]
  for i in range(0,len(a),3):ck(m,int(a[i]),a[i+1],int(a[i+2]))
 else:
  b=k!=18;c=1.397 if b else ay(1.54**2-.5**2);m[A]=[aS(az,(c*aB(j*PI/3),c*aM(j*PI/3),0. if b else .25*(-1)**j))for j in range(6)];m[P]=[(j,(j+1)%6,4 if b else 1)for j in range(6)]
  if k in(15,16,17):ck(m,0,(az,'O','N')[k-15],W=120)
 dL(m);return m
dE='https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/'
def fk(s):
 return ''.join(chr(c)if 48<=c<=57 or 65<=c<=90 or 97<=c<=122 or c in(45,46,95,126)else '%%%02X'%c for c in s.encode(eP))
class HttpError(Exception):
 pass
def bK(d,aH=12000,b=False,f=None):
 import requests;gc.collect();a=None
 try:
  headers={'Accept-Encoding':'identity'}
  if f is None:a=requests.get(dE+d,timeout=12,headers=headers)
  else:
   headers['Content-Type']='multipart/form-data; boundary=M5Core2SDF';k='--M5Core2SDF\r\nContent-Disposition: form-data; name="sdf"\r\nContent-Type: text/plain\r\n\r\n'+f.replace('\n','\r\n')+'--M5Core2SDF--\r\n';a=requests.post(dE+d,data=k.encode(),timeout=12,headers=headers)
  e=a.status_code
  if e!=200:raise HttpError(e)
  i=a.raw;data=bytearray()
  if i is None:raise ValueError('Sin flujo')
  while True:
   c=i.read(min(512,aH+1-len(data)))
   if not c:break
   if b:
    h=bytes(data[-12:]);l=h+bytes(c);g=l.find(b'\nM  END');j=len(data)-len(h)+g+7
   data.extend(c)
   if len(data)>aH:raise ValueError('Respuesta grande')
   if b and g>=0:return bytes(data[:j]).decode(eP)
  if b:return bytes(data).decode(eP)
  return json.loads(bytes(data).decode(eP))
 finally:
  if a is not None:a.close()
  gc.collect()
eS='Title,MolecularFormula,MolecularWeight,IUPACName,XLogP,TPSA,HBondDonorCount,HBondAcceptorCount,RotatableBondCount,Charge'
def bc(b,c=False):
 d='Title,MolecularFormula,MolecularWeight' if c else eS;data=bK(b+'/property/'+d+'/JSON',14000);a=data['PropertyTable']['Properties'];return a[:10]
def fH(g):
 J=g.splitlines()
 if len(J)<5 or 'V2000' not in J[3]:raise ValueError('SDF no V2000')
 n=int(J[3][:3]);b=int(J[3][3:6])
 if not 1<=n<=dF or not 0<=b<=cO:raise ValueError('Max. 120 atomos/180 enlaces')
 if len(J)<4+n+b+1:raise ValueError('SDF incompleto')
 d=[];X=[];e=set()
 for Q in J[4:4+n]:
  x=float(Q[:10]);y=float(Q[10:20]);z=float(Q[20:30]);s=Q[31:34].strip()
  if not s or len(s)>2 or not s.isalpha()or not all(-1000<=v<=1000 for v in(x,y,z)):raise ValueError('Atomo invalido')
  d.append((s,x,y,z))
 for Q in J[4+n:4+n+b]:
  a=int(Q[:3])-1;c=int(Q[3:6])-1;o=int(Q[6:9])
  if not 0<=a<n or not 0<=c<n or a==c or o not in(1,2,3,4):raise ValueError('Enlace no admitido')
  f=(min(a,c),max(a,c))
  if f in e:raise ValueError('Enlace repetido')
  e.add(f);X.append((a,c,o))
 if not any(l.startswith('M  END')for l in J[4+n+b:]):raise ValueError('SDF sin final')
 return d,X
def ei(M):
 for k,p in enumerate(bm):
  if p[1]==M:return k
 return None
def fm(M,a=None):
 M=int(M)
 if M<1:raise ValueError('CID invalido')
 b=cg+str(M)
 if a is None:
  c=bc(b)
  if not c:raise ValueError(gD)
  a=c[0]
 try:
  U=bK(b+'/SDF?record_type=3d',18000,True);cb='PubChem 3D'
 except HttpError as e:
  if e.args[0]!=404:raise
  U=bK(b+'/SDF?record_type=2d',18000,True);cb=gz
 d,X=fH(U);return dl(a.get(eL)or 'CID '+str(M),d,X,M,cb,a,ei(M))
def dR(m):
 c=m[A];X=m[P]
 if m[bD].get(ge,0)not in(0,'0',None)or any(el(a[0])[5]==0 or abs(cf(m,i)-el(a[0])[5])>.01 for i,a in enumerate(c)):raise ValueError('Completa H/valencias')
 J=['M5Core2','  M5','','%3d%3d  0  0  0  0            999 V2000'%(len(c),len(X))]
 for a,x,y,z in c:J.append('%10.4f%10.4f%10.4f %-3s 0  0  0  0  0  0  0  0  0  0  0  0'%(x,y,z,a))
 for a,b,o in X:J.append('%3d%3d%3d  0  0  0  0'%(a+1,b+1,o))
 return '\n'.join(J+['M  END','$$$$',''])
def ea(b,c=None,d=None):
 data=bK(b,6000,False,c);a=[int(n)for n in data['IdentifierList'][bh]if int(n)!=d][:10];return bc(cg+','.join(str(n)for n in a),True)if a else[]
def fr(m):
 return ea('fastidentity/sdf/cids/JSON?identity_type=same_connectivity&MaxRecords=10&MaxSeconds=8',dR(m))
def fA(M,a=0,c=None):
 b=('fastsimilarity_2d','fastsubstructure','fastsuperstructure')[a];d='Threshold=85' if a==0 else 'StripHydrogen=true';return ea(b+('/sdf' if M is None else '/cid/'+str(int(M)))+'/cids/JSON?'+d+'&MaxRecords=12&MaxSeconds=8',c,M)
def fO(q):
 q=q.strip()
 if not q:raise ValueError('Nombre vacio')
 if q.isdigit():return bc(cg+q)
 for a,M,b in bm:
  if q.lower()==a.lower():return bc(cg+str(M))
 return bc('name/'+fk(q))
def eu(a,b):
 w,x,y,z=a;v,i,j,k=b
 return(w*v-x*i-y*j-z*k,w*i+x*v+y*k-z*j,
   w*j-x*k+y*v+z*i,w*k+x*j-y*i+z*v)
def ev(q):
 f=1/ay(sum(v*v for v in q));return tuple(v*f for v in q)
def ee():
 a=(-PI/2-.3)/2
 return eu((aB(a),aM(a),0,0),
    (aB(.25),0,0,aM(.25)))
def eG(x,y,a):
 u=(x-CX)/a;v=(CY-y)/a;d=u*u+v*v;w=ay(1-d)if d<=.5 else .5/ay(d);f=1/ay(d+w*w);return u*f,v*f,w*f
def fM(q,a,b):
 x,y,z=a;i,j,k=b;c=(1+x*i+y*j+z*k,y*k-z*j,z*i-x*k,x*j-y*i)
 if c[0]<.000001:return q
 return ev(eu(ev(c),q))
def fN(q):
 w,x,y,z=q
 return(1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),
   2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),
   2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y))
def dU(m):
 n=len(m[A])
 if n<2 or n>40:raise ValueError('De 2 a 40 atomos')
 if any(a[0]not in ch for a in m[A])or m[bD].get(ge,0)not in(0,'0',None):raise ValueError('Solo neutros admitidos')
 c=[an(m,i)for i in range(n)];X=[];q=[];h=[];f=set()
 for a,b,o in m[P]:
  s=m[A][a][0];t=m[A][b][0];d=(1.397 if s==t==az else .92*(el(s)[3]+el(t)[3]))if o==4 else dk(s,t,o);X.append((a,b,d,120.+30*(bo(o)-1)));f.add((min(a,b),max(a,b)))
  if o in(1,2,4)and s==t==az:
   e=[i for i,v in c[a]if i!=b];g=[i for i,v in c[b]if i!=a]
   if e and g:
    if o==1 and all(v==1 for i,v in c[a]+c[b]):h.append((e[0],a,b,g[0],3,1.))
    elif o in(2,4):h.append((e[0],a,b,g[0],2,-1.))
 for j,p in enumerate(c):
  u=aB(dj(m,j,1)*PI/180)
  for k in range(len(p)):
   for l in range(k):
    a=p[k][0];b=p[l][0]
    if a!=b:
     q.append((a,j,b,u));f.add((min(a,b),max(a,b)))
 r=[(1.2 if a[0]==aA else el(a[0])[3]+.9)*.78 for a in m[A]];return X,q,h,f,r
def br(x,C,e=True):
 X,z,y,q,m=C;n=len(m);g=[0.]*len(x)if e else None;E=0.
 def at(i):return(x[3*i],x[3*i+1],x[3*i+2])
 def bF(i,v):
  for k in range(3):g[3*i+k]+=v[k]
 def eB(a,b,g,k,h=False):
  v=D(at(a),at(b));d=ao(v);c=d-g
  if h and c>=0:return 0.
  if d<1e-8:raise ValueError('Atomos coinciden')
  if e:
   f=K(v,k*c/d);bF(a,f);bF(b,K(f,-1))
  return .5*k*c*c
 for a,b,d,k in X:E+=eB(a,b,d,k)
 for a,j,b,w in z:
  u=D(at(a),at(j));v=D(at(b),at(j));r=ao(u);s=ao(v)
  if min(r,s)<1e-8:raise ValueError('Enlaces degenerados')
  u=K(u,1/r);v=K(v,1/s);c=dK(au(u,v),-1,1);h=c-w;E+=17.5*h*h
  if e:
   o=K(D(v,K(u,c)),35*h/r);p=K(D(u,K(v,c)),35*h/s);bF(a,o);bF(b,p);bF(j,K(aq(o,p),-1))
 def tw(t):
  a,b,c,d,e,f=t
  try:return 1.5*(1+f*aB(e*eE(at(a),at(b),at(c),at(d))*PI/180))
  except ValueError:return 0.
 for t in y:
  E+=tw(t)
  if e:
   for i in t[:4]:
    for k in range(3):
     j=3*i+k;l=x[j];x[j]=l+.0005;B=tw(t);x[j]=l-.0005;A=tw(t);x[j]=l;g[j]+=(B-A)*1000
 for a in range(n):
  for b in range(a+1,n):
   if(a,b)not in q:E+=eB(a,b,m[a]+m[b],18.,True)
 return E,g
def dA(x,k,G,r=None,aH=0,s=0,af=.02):
 x=x[:];a=[i for i in range(len(x))if i//3 not in G]
 if not a:raise ValueError('Todos bloqueados')
 w=time.ticks_ms();E,g=br(x,k);F=[(0,E)];u=1;o=.008;h=None;c=None;b=0;t=0.
 if max(x[2::3])-min(x[2::3])<1e-6 and len(x)>6:
  e=x[:]
  for i in a:
   if i%3==2:e[i]+=.02*aM(i*1.7)
  f,_=br(e,k,False)
  if f<E:x=e;E,g=br(x,k)
 while True:
  for i in G:
   g[3*i:3*i+3]=[0.,0.,0.]
  q=sum(g[i]*g[i]for i in a);V=ay(q/len(a));z=max(abs(g[i])for i in a)
  if r and r(x,F,V,b,E,t):j=gq;break
  if V<=af and z<=3*af:j='Convergencia local';break
  if aH and b>=aH:j='Limite pasos';break
  if s and time.ticks_diff(time.ticks_ms(),w)>=s:j='Limite tiempo';break
  n=0.
  if h is not None and b%len(a):
   n=max(0.,min(5.,sum(g[i]*(g[i]-h[i])for i in a)/max(1e-20,sum(h[i]*h[i]for i in a))))
  c=[-v+n*d for v,d in zip(g,c)]if n else[-v for v in g];m=False
  for y in range(2):
   p=sum(g[i]*c[i]for i in a)
   if y or p>=-.05*q:c=[-v for v in g];p=-q
   l=min(o,.06/max(1e-12,max(abs(c[i])for i in a)))
   for _ in range(16):
    e=[v+l*d for v,d in zip(x,c)]
    try:f,_=br(e,k,False)
    except ValueError:f=1e30
    if f<=E+.0001*l*p and f<E:m=True;break
    l*=.5
   if m:break
   o=.004
  if not m:j='Sin descenso';break
  h=g;x=e;t=E-f;E,g=br(x,k);b+=1;o=min(.04,l*1.5)
  if b%u==0:F.append((b,E))
  if len(F)>120:F=F[::2];u*=2
 if F[-1][0]!=b or F[-1][1]!=E:F.append((b,E))
 return x,F,V,j
def fx(m,G,b=None,aH=0,c=0,af=.02):
 return dA([v for a in m[A]for v in C(a)],dU(m),G,b,aH,c,af)
def ex(m,G):
 d=[]
 for a,b,o in m[P]:
  if o!=1 or aA in(m[A][a][0],m[A][b][0]):continue
  e,f=m[A][a][0],m[A][b][0]
  if{e,f}=={az,'N'}and any(v==2 and m[A][i][0]=='O' for i,v in an(m,a if e==az else b)):continue
  if len(an(m,a))<2 or len(an(m,b))<2:continue
  try:c=cl(m,a,b)
  except ValueError:continue
  c=c-{b}
  if c&G:
   c=cl(m,b,a)-{a};a,b=b,a
  if c&G or not c:continue
  d.append((a,b,tuple(sorted(c))))
 return d
def fd(x,e,g):
 x=x[:]
 for(a,b,d),c in zip(e,g):
  if not c:continue
  p=tuple(x[3*a:3*a+3]);S=ag(D(tuple(x[3*b:3*b+3]),p));f=aB(c*PI/6);h=aM(c*PI/6)
  for i in d:
   w=D(tuple(x[3*i:3*i+3]),p);x[3*i:3*i+3]=aq(p,dH(w,S,f,h))
 return x
def fq(m,G,f=None,w=12,B=8,H=.25,af=.02):
 import random
 if w<4 or w>24 or not 1<=B<=100:raise ValueError('AG invalido')
 y=dU(m);u=[v for a in m[A]for v in C(a)];s=ex(m,G);n=len(s)
 if not n:raise ValueError(gE)
 l=u[:];d,g=br(u,y);z=[v for i,v in enumerate(g)if i//3 not in G];F=[(0,d,d)];V=ay(sum(v*v for v in z)/len(z));p=False;q=0
 def bu(k):return int(random.random()*k)
 def dX():return tuple(bu(12)for _ in s)
 def fB(x,h,r,i,e,a):
  return f and f(l,F,V,q,d,0.)
 o=min(w,12**min(n,2));Z=[(0,)*n]
 while len(Z)<o:
  j=dX()
  if j not in Z:Z.append(j)
 for E in range(1,B+1):
  c=[]
  for j in Z:
   try:
    x,h,r,t=dA(fd(u,s,j),y,G,fB,aH=50,af=max(.08,af));e=h[-1][1];q+=1
   except ValueError:continue
   if e<d:d=e;l=x;V=r
   if t==gq:p=True;break
   c.append((e,j))
  if c or p:F.append((E,d,sum(e for e,g in c)/len(c)if c else None))
  if p:break
  if not c:raise ValueError('Sin conformaciones')
  if n==1 and o==12:break
  c.sort();D=c[:max(1,len(c)//3)]
  def es():
   return min(c[bu(len(c))],c[bu(len(c))])[1]
  Z=[g for e,g in D]
  for _ in range(o*20):
   if len(Z)>=o:break
   a=es();b=es();g=tuple(((a[i]if bu(2)else b[i])+1+bu(11))%12 if random.random()<H else(a[i]if bu(2)else b[i])for i in range(n))
   if g not in Z:Z.append(g)
  while len(Z)<o:
   g=dX()
   if g not in Z:Z.append(g)
  if f and f(l,F,V,q,d,0.):p=True;break
 if p:return l,F,V,'AG detenido'
 def fJ(x,h,r,i,e,a):
  return f and f(x,F,r,q,e,a)
 x,h,V,t=dA(l,y,G,fJ,af=af);F.append((F[-1][0]+1,h[-1][1],None));return x,F,V,'AG: '+t
def ejecutar():
 import wifi_v15 as ui;E=M5.Lcd;I=ui.choose;cn=ui.button;eF=ui.touch;cv=ui.flash_button;eh=ui.keyboard;X=ui.screen;dT=E.fillScreen;Q=E.drawLine;bq=E.fillCircle;dz=E.fillRect;cM=time.ticks_ms;dO=time.ticks_diff;cJ=time.sleep_ms;B=dw(6);ax=None;G=set();T=None;Y=False;bP=ee();K=1.;bs=True;bt=False;L=None;N=0;O=[];H='';cD=(0.,0.,0.);dg=40.;l=[];w=None;cW=False;dI=('Abrir','Editar','Medir','-','+','Menu')
 def U(s,x,y,d=cP,c=BG,b=None):
  a=E if b is None else b;a.setTextColor(d,c);a.setTextSize(1);a.drawString(str(s),x,y)
 def di():
  nonlocal cD,dg;b=[C(a)for a in B[A]if bs or a[0]!=aA]
  if not b:b=[C(a)for a in B[A]]
  cD=tuple(sum(p[i]for p in b)/len(b)for i in range(3));R=max([ao(D(p,cD))for p in b]+[.4]);dg=min(50.,62./R)
 def cI():
  nonlocal K,bP,L,O,N,H;K=1.;bP=ee();L=None;O=[];N=0;H='';di()
 def cY(x,y,g,h,e,f):
  c=g-x;d=h-y;b=0.;a=1.
  for p,q in((-c,x-2),(c,317-x),(-d,y-e-2),(d,f-3-y)):
   if p==0:
    if q<0:return None
   else:
    r=q/p
    if p<0:b=max(b,r)
    else:a=min(a,r)
    if b>a:return None
  return int(x+b*c),int(y+b*d),int(x+a*c),int(y+a*d)
 def ds(e,c,M):
  nonlocal l;g=aR-c;n=bk-c;S=CY-c;T=e.fillRect;Q=e.drawLine;E=e.fillCircle;V=e.drawCircle;T(0,g,320,bk-aR,BG);r=fN(bP);J=dg*K;l=[];t=[]
  for i,a in enumerate(B[A]):
   if not bs and a[0]==aA:
    l.append(None);continue
   x,y,z=D(C(a),cD);u=r[0]*x+r[1]*y+r[2]*z;v=r[3]*x+r[4]*y+r[5]*z;d=r[6]*x+r[7]*y+r[8]*z;R=max(3,min(18,int(el(a[0])[2]*ay(K))));p=(int(CX+J*u),int(S-J*v),d,R);l.append((p[0],p[1]+c,d,R));t.append((d,1,i))
  for j,(a,b,o)in enumerate(B[P]):
   if l[a]is not None and l[b]is not None:
    t.append(((l[a][2]+l[b][2])/2,0,j))
  t.sort()
  for gj,N,i in t:
   if N==0:
    a,b,o=B[P][i];x,y,_,ra=l[a];F,w,_,rb=l[b];y-=c;w-=c;h=F-x;m=w-y;d=ay(h*h+m*m)
    if d<1:continue
    Z=-m/d;uy=h/d;X=(0,)if o==1 else(-2,2)if o in(2,4)else(-4,0,4)
    for k,I in enumerate(X):
     u=int(round(Z*I));v=int(round(uy*I))
     if o==4 and k==1:
      for f in(0.,.4,.8):
       p=cY(x+u+h*f,y+v+m*f,x+u+h*min(1.,f+.19),y+v+m*min(1.,f+.19),g,n)
       if p:Q(p[0],p[1],p[2],p[3],0xc0cddb)
     else:
      p=cY(x+u,y+v,F+u,w+v,g,n)
      if p:
       Q(p[0],p[1],p[2],p[3],0xa3b7c9)
       if o==1:
        q=cY(x+u+1,y+v,F+u+1,w+v,g,n)
        if q:Q(q[0],q[1],q[2],q[3],0x829bad)
   else:
    x,y,d,R=l[i];y-=c
    if not R+2<=x<318-R or not g+R+2<=y<n-R-2:continue
    s=B[A][i][0];Y,W=el(s)[:2];E(x,y,R,W);E(x-1,y-1,max(2,R-2),Y)
    if R>=7:E(x-R//3,y-R//3,2,0xffffff)
    if i==L or i in O or i in G:V(x,y,R+2,eQ if i in G else bl if i==L else cN)
    if M:
     H=s+str(i+1)if bt else str(i+1)
     if c:
      U(H,min(x+R+1,290),y-3,cP,BG,e)
     else:U(H,min(x+R+1,290),y-3)
 def bV(S=False):
  nonlocal w,cW;b=(bt or N>0)and not S
  if not cW:
   cW=True
   try:
    w=E.newCanvas(320,bk-aR,16,True)
    if w is None or w.width()!=320 or w.height()!=bk-aR:raise MemoryError()
   except Exception:
    w=None;gc.collect()
  if w is not None:
   try:ds(w,aR,b);w.push(0,aR);return
   except Exception:w=None;gc.collect()
  a=getattr(E,'startWrite',None);c=getattr(E,'endWrite',None)
  if a is not None and c is not None:
   try:a()
   except Exception:a=None
  if a is not None and c is not None:
   try:ds(E,0,b)
   finally:c()
  else:ds(E,0,b)
 def bA():
  dz(0,bk,320,14,BG)
  if H:b=H
  elif N:b='Medir: %d/%d atomos'%(len(O),N)
  elif L is not None:
   a=B[A][L];b='%s%d | enlaces %g | %s'%(a[0],L+1,cf(B,L),'Bloqueado' if L in G else 'toca Editar')
  else:b='Arrastra para girar'
  U(b[:48],5,192,bl if H or N else bE)
 def bH():
  dT(BG);U(B[dD][:31],5,4,cP);f=B[bD].get(eK)or dh(B)[0];U(('%s | %s'%(f,B[bj]))[:48],5,17,bE)
  for i,s in enumerate(dI):cn(s,i*53+1,205,51,32)
  bV();bA()
 def dQ(e):
  a=str(e)
  if isinstance(e,HttpError):
   b=e.args[0];a='PubChem HTTP '+str(b)
   if b==404:a='Sin coincidencia'
   elif b in(429,503):a='PubChem ocupado'
  I('Aviso',[a[:43],bi])
 def bC():
  if not ui.wlan().isconnected():raise ValueError('Conecta WiFi')
 def aU():
  if B[bj]in(gf,gg,gx):
   return I('Descartar?',[eJ,go])==1
  return True
 def cC(m):
  nonlocal B,ax,T,Y;B=m;ax=None;G.clear();T=None;Y=False;cI()
 def dm(M,a=None):
  bC();X('Descargando...');cC(fm(M,a))
 def cX(a,b):
  if not a:raise ValueError('Sin resultados')
  j=I(b,[(str(p[bh])+' '+str(p.get(eL)or p.get(eK,'')))[:43]for p in a])
  if j is not None:return a[j]
  return None
 def dJ(a,b):
  j=I(b,[bm[i][0]+' | '+bm[i][2]for i in a]);return None if j is None else a[j]
 def fC():
  j=I('ABRIR',['Biblioteca local','PubChem','Nueva',bi])
  if j is None or j==3:return
  if j==0:
   k=dJ(list(range(len(bm))),'BIBLIOTECA')
   if k is not None and aU():cC(dw(k))
  elif j==1:
   q=eh('Nombre/CID',False)
   if not q:return
   bC();X(gn);p=cX(fO(q),gh)
   if p is not None and aU():dm(p[bh],p)
  else:
   k=I('ATOMO',list(aQ))
   if k is not None and aU():
    cC(dl(gv,[aS(aQ[k],(0.,0.,0.))],[],cb=gf))
 def ed():
  f,a=dh(B);p=B[bD]
  J=['Formula: '+str(p.get(eK,f)),
   'Masa: '+str(p.get('MolecularWeight','%.3f'%a if a is not None else '?'))+' g/mol',
   'Atomos: %d'%len(B[A]),
   'Enlaces: %d'%len(B[P]),
   'Origen: '+B[bj]]
  if B[ak]is not None:J.append('CID: '+str(B[ak]))
  if p.get(gi):J.append('Familia: '+p[gi])
  if p.get('_match'):J.append('Conectividad: estereo no verificada')
  for b,c in(('XLogP','XLogP calc.'),('TPSA','TPSA A2'),('HBondDonorCount','Donantes H'),('HBondAcceptorCount','Aceptores H'),('RotatableBondCount','Enlaces rotables'),(ge,'Carga formal')):
   if b in p:J.append(c+': '+str(p[b]))
  if p.get(gt):
   t='IUPAC: '+p[gt];J.extend(t[i:i+41]for i in range(0,len(t),41))
  if B[bj].startswith('Modelo'):J.append('Modelo aproximado')
  if B[bj]==gz:J.append('H implicitos')
  return J
 def eb():
  bC();X('Identificando...');p=cX(fr(B),'CONECTIVIDAD (no estereo)')
  if p is None:return
  a=bc(cg+str(p[bh]))
  if not a:raise ValueError(gD)
  p=a[0]
  if p.get(eK)!=dh(B)[0]:raise ValueError('Formula distinta')
  if I('ASOCIAR SIN CAMBIAR 3D?',[str(p.get(eL,p[bh]))[:43],eJ])!=0:return
  p['_match']=True;B[bD]=p;B[ak]=p[bh];B[dD]=p.get(eL)or str(p[bh]);B[eO]=ei(p[bh])
 def fK():
  k=B[eO];j=I(gB,['Ejemplos locales','Similares (2D)','Contienen estructura','Subestructuras',bi])
  if j==0:
   if k is None:raise ValueError('Sin ejemplos')
   z=dJ(list(eT.get(k,())),'EJEMPLOS')
   if z is not None and aU():cC(dw(z))
  elif j in(1,2,3):
   bC();X(gn);p=cX(fA(B[ak],j-1,dR(B)if B[ak]is None else None),gB)
   if p is not None and aU():dm(p[bh])
 def fh():
  while True:
   j=I('DATOS',['Propiedades','Actualizar datos','Descripcion','Leyenda','Identificar','Referencia 3D',bi])
   if j is None or j==6:return
   if j==0:I(B[dD][:40],ed()+[bi])
   elif j==1:
    if B[ak]is None:raise ValueError(gC)
    bC();X('Consultando...');a=bc(cg+str(B[ak]))
    if a:
     B[bD].update(a[0])
    I(gh,ed()+[bi])
   elif j==2:
    if B[ak]is None:raise ValueError(gC)
    bC();X('Descripcion...');data=bK(cg+str(B[ak])+'/description/JSON',18000);J=[]
    for p in data['InformationList']['Information']:
     if p.get(gp):
      t=p[gp][:700];J.extend(t[i:i+41]for i in range(0,len(t),41));break
    I(gh,(J or['Sin descripcion'])+[bi])
   elif j==3:
    X('ELEMENTOS')
    for i,s in enumerate(aQ):
     x=8+(i%3)*104;y=33+(i//3)*37;bq(x+12,y+10,9,el(s)[0]);U(s,x+29,y+6)
    cn(eM,8,205,304,32)
    while True:
     x,y=eF()
     if 8<=x<312 and 205<=y<237:
      cv(eM,8,205,304,32);break
   elif j==4:eb()
   elif j==5:
    if B[ak]is None:eb()
    if B[ak]is not None and aU():dm(B[ak])
 def bp(a,b):
  if not a:raise ValueError('Sin atomos')
  j=I(b,[B[A][i][0]+str(i+1)for i in a]);return None if j is None else a[j]
 def do():
  j=I('ENLACE',['Simple','Doble','Triple']);return None if j is None else j+1
 def aI(a,b,d,c):
  j=I(a,['Usar %.2f'%b,'Otro valor',eJ])
  if j is None or j==2:return None
  if j==0:return b
  v=eh(a,False)
  if not v:return None
  v=float(v.replace(',','.'))
  if not d<=v<=c:raise ValueError('Fuera de rango')
  return v
 def aW(m,a=None):
  nonlocal B,ax,L,O,N,H,T,Y;ax=B;B=m;G.clear();T=None;Y=False;B[bj]=gf;B[dD]=gv;B[ak]=None;B[bD]={};B[eO]=None;L=a;O=[];N=0;H='';di()
 def fi():
  nonlocal B,ax,L,N,O,H,T,Y;j=I('EDITAR',['Anadir atomo','Elemento','Completar H','Borrar terminal','Crear enlace','Orden enlace','Longitud (A)','Angulo (deg)','Deshacer',bi])
  if j is None or j==9:return
  if j==8:
   if ax is None:raise ValueError('Nada para deshacer')
   B=ax;ax=None;G.clear();T=None;Y=False;L=None;O=[];N=0;H='';di();return
  if j==2:
   m=cZ(B);dL(m);aW(m,L);return
  i=L
  if i is None:i=bp(list(range(len(B[A]))),gA)
  if i is None:return
  m=cZ(B);f=an(B,i)
  if j==0:
   k=I(gr,list(aQ))
   if k is None:return
   s=aQ[k];o=do()
   if o is None:return
   if not bx(m,i,o)or el(s)[5]<o:raise ValueError('Valencia: borra un H')
   t=I('GEOMETRIA',['Ideal','Personalizar'])
   if t is None:return
   d=dk(m[A][i][0],s,o);W=dj(m,i,o);l=None;g=None
   if t==1:
    d=aI(gu,d,.5,4.)
    if d is None:return
    if f:
     g=bp([k for k,o in f],gA)
     if g is None:return
     W=aI(gk,W,1.,180.)
     if W is None:return
     q=I('AZIMUT',['Automatico','0','60','90','120','180','240','300'])
     if q is None:return
     if q:l=(0,60,90,120,180,240,300)[q-1]
   k=ck(m,i,s,o,d,W,l,g);aW(m,k)
  elif j==1:
   k=I(gr,list(aQ))
   if k is None:return
   s=aQ[k]
   if cf(m,i)>el(s)[5]:raise ValueError(eN)
   m[A][i]=aS(s,C(m[A][i]));aW(m,i)
  elif j==3:
   if len(f)>1:raise ValueError('Solo terminales')
   if len(m[A])==1:raise ValueError('Minimo un atomo')
   m[A].pop(i);m[P]=[(a-(a>i),b-(b>i),o)for a,b,o in m[P]if i!=a and i!=b];aW(m,None)
  elif j==4:
   e=bp([k for k in range(len(m[A]))if k!=i and k not in[v for v,o in f]],'ATOMO 2')
   if e is None:return
   o=do()
   if o is None:return
   if not bx(m,i,o)or not bx(m,e,o):raise ValueError(eN)
   if len(m[P])>=cO:raise ValueError('Limite enlaces')
   m[P].append((i,e,o));aW(m,i)
  elif j in(5,6):
   e=bp([v for v,o in f],'ENLAZADO')
   if e is None:return
   if j==5:
    o=do()
    if o is None:return
    for n,(a,b,h)in enumerate(m[P]):
     if(a==i and b==e)or(a==e and b==i):
      if not bx(m,i,o,h)or not bx(m,e,o,h):raise ValueError(eN)
      m[P][n]=(a,b,o);break
   else:
    d=ao(D(C(m[A][i]),C(m[A][e])));v=aI(gu,d,.5,4.)
    if v is None:return
    fy(m,i,e,v)
   aW(m,i)
  elif j==7:
   a=bp([v for v,o in f],'EXTREMO 1')
   if a is None:return
   c=bp([v for v,o in f if v!=a],'EXTREMO 2')
   if c is None:return
   d=cR(C(m[A][a]),C(m[A][i]),C(m[A][c]));v=aI(gk,d,1.,180.)
   if v is None:return
   eZ(m,a,i,c,v);aW(m,i)
 def fv():
  nonlocal N,O,H;j=I('MEDIR ATOMOS',['Distancia (2)','Angulo (3)','Diedro (4)','Terminar'])
  if j is None:return
  N=(2,3,4,0)[j];O=[];H=''
 def fX(x,y):
  nonlocal L,O,H;a=[]
  for i,p in enumerate(l):
   if p is None:continue
   c,e,z,r=p;d=(x-c)**2+(y-e)**2
   if d<=(r+5)**2:a.append((0 if d<=r*r else 1,-z if d<=r*r else d,d,i))
  if not a:
   L=None;H='';return
  a.sort();i=a[0][3]
  if N:
   if len(O)>=N:O=[]
   if i in O:return
   O.append(i);L=i;H=''
   if len(O)==N:
    b=[C(B[A][k])for k in O]
    if N==2:H='Distancia: %.3f A'%ao(D(*b))
    elif N==3:H='Angulo: %.2f grados'%cR(*b)
    else:H='Diedro: %.2f grados'%eE(*b)
  else:L=i;H=''
 def dZ():
  if T is None:raise ValueError(gy)
  F=T[2];h=F[0][1];i=F[-1][1];b=len(F[0])==3;dT(BG)
  if b:U('AG: Mejor',8,5,cN);U('Media',102,5,bl)
  else:U(gs,8,5)
  U('Inicial %.3g | Final %.3g'%(h,i),8,22,bl);f=min(p[1]for p in F);e=max(max(v for v in p[1:]if v is not None)for p in F);d=max(1e-9,e-f);Q(31,40,31,168,bE);Q(31,168,309,168,bE)
  for k in range(5):
   y=40+k*32;U('%.2g'%(e-d*k/4),2,y,bE);Q(31,y,309,y,0x24384a)
  for a in range(1,3 if b else 2):
   g=None
   for p in F:
    if a>=len(p)or p[a]is None:continue
    x=31+int(277*p[0]/max(1,F[-1][0]));y=168-int(128*(p[a]-f)/d);c=bl if a==2 else cN
    if g:Q(g[0],g[1],x,y,c)
    else:bq(x,y,2,c)
    g=(x,y)
  U(('AG | ' if b else '%d pasos | '%F[-1][0])+'RMS %.3g'%T[3],8,178);U(T[4],8,191,bl);cn(eM,8,205,304,32)
  while True:
   x,y=eF()
   if 8<=x<312 and 205<=y<237:
    cv(eM,8,205,304,32);return
 def fE(aX=False):
  nonlocal B,ax,T,Y,H,N,O
  if len(B[A])>40:raise ValueError('Maximo 40 atomos')
  if not B[P]:raise ValueError('Sin enlaces para optimizar')
  if aX:
   n=len(ex(B,G))
   if not n:raise ValueError(gE)
   Z=aI('POBLACION',12,4,24)
   if Z is None:return
   dY=aI('GENERACIONES',8,1,100)
   if dY is None:return
   eo=aI('MUTACION %',25,0,100)
   if eo is None:return
  else:
   bM=I('MINIMO LOCAL',['Continuo','Rapido 120','Preciso 2000',eJ])
   if bM is None or bM==3:return
  af=aI('TOL. RMS',.02,.001,.1)
  if af is None:return
  bQ=cZ(B);fV=[a[0]for a in B[A]];lg=cM();N=0;O=[];bH()
  def dG(x):
   return[(s,x[3*i],x[3*i+1],x[3*i+2])for i,s in enumerate(fV)]
  def dM():
   cn('PAUSA',8,205,304,32)
  dM()
  def et(x,h,V,b,e,c):
   nonlocal lg,H;M5.update();cJ(1)
   if M5.Touch.getCount():
    p=M5.Touch.getTouchPointRaw(0)
    if p[1]>=205:
     while M5.Touch.getCount():M5.update();cJ(10)
     cv('PAUSA',8,205,304,32);d=I('EN PAUSA',[go,'Finalizar'])
     if d==1:return True
     bH();dM()
   a=cM()
   if dO(a,lg)>140:
    B[A]=dG(x);H=('AG %d | E %.3g'%(b,e))if aX else('%d E %.3g dE %.1g RMS %.2g'%(b,e,c,V));bV(True);bA();lg=a
   return False
  try:
   if aX:x,h,V,bv=fq(bQ,G,et,int(Z),int(dY),eo/100,af)
   else:x,h,V,bv=fx(bQ,G,et,(0,120,2000)[bM],0,af)
  except Exception:B=bQ;H='';raise
  B[A]=dG(x);B[bj]=gg;ax=bQ;T=(bQ[A],B[A][:],h,V,bv);Y=False;H='E %.3g > %.3g'%(h[0][1],h[-1][1]);dZ()
 def fD():
  nonlocal Y,H;j=I(gs,['Local','Global (AG)','Bloquear/liberar','Liberar todos','Grafica','Inicial/final',bi])
  if j in(0,1):fE(j==1)
  elif j==2:
   if L is None:raise ValueError('Selecciona un atomo')
   if L in G:G.remove(L)
   else:G.add(L)
   H='%d atomos bloqueados'%len(G)
  elif j==3:G.clear();H=''
  elif j==4:dZ()
  elif j==5:
   if T is None:raise ValueError(gy)
   Y=not Y;B[A]=T[0 if Y else 1][:];B[bj]=gx if Y else gg;H='Inicial E %.3g'%T[2][0][1]if Y else 'Final E %.3g'%T[2][-1][1]
 def fw():
  nonlocal bs,bt;j=I('OPCIONES',['Datos','Derivados','H: '+('visibles' if bs else 'ocultos'),'Etiquetas: '+('ON' if bt else 'OFF'),'Reset vista','Salir','Energia'])
  if j==0:fh()
  elif j==1:fK()
  elif j==2:bs=not bs;cI()
  elif j==3:bt=not bt
  elif j==4:cI()
  elif j==5 and aU():return True
  elif j==6:fD()
  return False
 cI();bH()
 while True:
  cF=False;g=None;cc=None;S=False;cs=False;ej=cM()
  while True:
   M5.update()
   if M5.Touch.getCount():
    p=M5.Touch.getTouchPointRaw(0);x,y=p[0],p[1]
    if not cF:
     cF=True
     if 205<=y<237 and 0<=x<318:
      k=x//53
      while M5.Touch.getCount():M5.update();cJ(15)
      cv(dI[k],k*53+1,205,51,32)
      try:
       if k==0:fC()
       elif k==1:fi()
       elif k==2:fv()
       elif k==3:K=max(.45,K/1.25)
       elif k==4:K=min(3.,K*1.25)
       elif fw():w=None;gc.collect();return True
      except Exception as e:dQ(e)
      bH();break
     if 0<=x<320 and aR<=y<bk:
      cc=(x,y);g=eG(x,y,80)
    elif g is not None:
     if not S and(x-cc[0])**2+(y-cc[1])**2>=16:S=True
     if S:
      dc=eG(x,y,80)
      if dc!=g:
       bP=fM(bP,g,dc);g=dc;cs=True
     bO=cM()
     if cs and dO(bO,ej)>=30:
      ej=bO;bV(True);cs=False
   elif cF:
    if g is not None:
     if S:bV()
     else:
      try:fX(*cc)
      except Exception as e:dQ(e);bH()
      bV();bA()
    cF=False;g=None;cc=None;S=False;cs=False
   cJ(5)
