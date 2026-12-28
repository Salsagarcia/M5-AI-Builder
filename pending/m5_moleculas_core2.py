aa=ValueError;ab=None;ac=True;ad=False;ae=Exception;ah=range;ai=len;aj=int;al=str;am=min;ap=max;ar=enumerate;av=tuple;aw=sorted;aC=float;aD=list;aF=round;aH=bytes;aL=sum
# Moleculas V0.5 (sources/)
A='atoms'
N='bonds'
ak='cid'
az='C'
aA='H'
aE='name'
aS='Volver'
bj='CID'
bk='props'
bl='source'
ck='cid/'
eN='Cancelar'
eO='Charge'
eP='Modelo editado'
eQ='MolecularFormula'
eR='Title'
eS='VOLVER'
eT='Valencia'
eU='key'
eV='utf-8'
gk='Alcano'
gl='Alcohol'
gm='Modelo relajado'
gn='PUBCHEM'
go='family'
gq='ANGULO GRADOS'
gr='Aldehido'
gs='Aromatico'
gt='Atomo invalido'
gu='Buscando...'
gv='Continuar'
gw='Description'
gx='Detenido'
gy='ELEMENTO'
gz='ENERGIA RELATIVA'
gA='IUPACName'
gB='LONGITUD A'
gC='Mi molecula'
gD='Modelo ideal'
gE='Modelo inicial'
gF='Optimiza primero'
gG='PubChem 2D (plano)'
gH='REFERENCIA'
gI='RELACIONADAS'
gJ='Sin CID'
gK='Sin datos'
gL='Sin rotables libres'
import M5,time,math,gc,json;BG=0x101b2c;cV=0xffffff;bI=0x9badc3;eW=0x168447;bp=0xffc65b;cT=0x5ed0ed;PI=math.pi;fb=math.atan2;fa=math.acos;ay=math.sqrt;aB=math.cos;aO=math.sin;aU=30;bm=190;CX=160;CY=110;cU=120;cl=180
bH={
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
eX=(0xa6a6b0,0x525460,9,.9,0,0);aT=(az,aA,'O','N','S','P','F','Cl','Br','I','B','Si')
def el(s):return bH.get(s,eX)
def aq(a,b):return av(x+y for x,y in zip(a,b))
def D(a,b):return av(x-y for x,y in zip(a,b))
def K(a,k):return av(x*k for x in a)
def au(a,b):return aL(x*y for x,y in zip(a,b))
def cx(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def ao(a):return ay(au(a,a))
def ag(a):
 d=ao(a)
 if d<1e-8:raise aa('Vectores iguales')
 return K(a,1/d)
def dP(v,a,b):return am(b,ap(a,v))
def cX(a,b,c):
 return fa(dP(au(ag(D(a,b)),ag(D(c,b))),-1,1))*180/PI
def eI(a,b,c,d):
 S=ag(D(c,b));u=D(a,b);v=D(d,c);u=ag(D(u,K(S,au(u,S))));v=ag(D(v,K(S,au(v,S))));return fb(au(cx(u,v),S),au(u,v))*180/PI
def dD(a,b=ab):
 if b is ab:b=(0,0,1)if abs(a[2])<.9 else(0,1,0)
 v=D(b,K(a,au(b,a)))
 if ao(v)<1e-7:return dD(a)
 return ag(v)
def C(a):return a[1:4]
def aV(s,p):return(s,p[0],p[1],p[2])
def cI(c,b,X,M=ab,bC=gD,a=ab,d=ab):
 return{aE:c,A:b,N:X,ak:M,bl:bC,bk:a or{},eU:d}
def cv(m):
 n=dict(m);n[A]=m[A][:];n[N]=m[N][:];return n
def an(m,i):
 return[(b if a==i else a,o)for a,b,o in m[N]if i==a or i==b]
def bo(o):return 1.5 if o==4 else o
def cj(m,i):return aL(bo(o)for j,o in an(m,i))
def bA(m,i,o,a=0):
 v=el(m[A][i][0])[5];return v>0 and cj(m,i)-bo(a)+bo(o)<=v+.001
def du(s,t,o):
 b='-'.join(aw((s,t)))
 d={'C-C':(1.54,1.34,1.20),'C-H':(1.09,),
 'C-N':(1.47,1.28,1.16),'C-O':(1.43,1.23),
 'H-O':(.96,),'H-N':(1.01,),'H-S':(1.34,),
 'C-F':(1.35,),'C-Cl':(1.77,),'Br-C':(1.94,),
 'C-I':(2.14,),'C-S':(1.82,1.60),'N-N':(1.45,1.25,1.10)}
 a=d.get(b,())
 if 1<=o<=ai(a):return a[o-1]
 return(el(s)[3]+el(t)[3])*(1 if o==1 else .9 if o==2 else .82)
def ds(m,i,o):
 s=m[A][i][0];a=[v for j,v in an(m,i)]+[o]
 if 3 in a:return 180.
 if 2 in a or 4 in a:return 120.
 if s=='O':return 104.5 if any(m[A][j][0]==aA for j,v in an(m,i))else 109.5
 if s=='N':return 107.
 return 109.47
def aI(m,i,d,W=ab,l=ab,n=ab):
 p=C(m[A][i]);f=an(m,i)
 if not f:return(1.,0.,0.)
 j=f[0][0]if n is ab else n;c=ag(D(C(m[A][j]),p));h=ab
 for k,o in an(m,j):
  if k!=i:
   h=D(C(m[A][k]),C(m[A][j]));break
 s=dD(c,h);u=cx(c,s);W=(109.47 if W is ab else W)*PI/180;r=aB(W);z=aO(W);y=[ag(D(C(m[A][k]),p))for k,o in f]
 def es(a):
  return aq(K(c,r),K(aq(K(s,aB(a)),K(u,aO(a))),z))
 if l is not ab:return es(l*PI/180)
 g=ab;t=-1e9
 for q in ah(24):
  v=es(q*PI/12);x=aq(p,K(v,d));b=-aL((au(v,w)-r)**2 for w in y)*5
  for k,a in ar(m[A]):
   if k!=i:
    e=ao(D(x,C(a)))
    if e<.8:b-=10*(.8-e)
    else:b+=am(e,3.)*.03
  if b>t:g=v;t=b
 return g
def cp(m,i,s,o=1,d=ab,W=ab,a=ab,b=ab):
 if ai(m[A])>=cU or ai(m[N])>=cl:raise aa('Limite molecular')
 if not bA(m,i,o)or el(s)[5]<o:raise aa(eT)
 if d is ab:d=du(m[A][i][0],s,o)
 if W is ab:W=ds(m,i,o)
 v=aI(m,i,d,W,a,b);k=ai(m[A]);m[A].append(aV(s,aq(C(m[A][i]),K(v,d))));m[N].append((i,k,o));return k
def dQ(m,a=ab):
 if a is ab:a=aD(ah(ai(m[A])))
 for i in a:
  s=m[A][i][0]
  if s==aA or s not in bH:continue
  v=el(s)[5]-cj(m,i)
  if v>=0 and abs(v-aF(v))<.01:
   for _ in ah(aj(aF(v))):cp(m,i,aA)
def cq(m,a,b):
 c={b};d=[b]
 while d:
  i=d.pop()
  for j,o in an(m,i):
   if(i==b and j==a):continue
   if j==a:raise aa('Enlace en anillo')
   if j not in c:c.add(j);d.append(j)
 return c
def fG(m,a,b,d):
 c=cq(m,a,b);e=K(ag(D(C(m[A][b]),C(m[A][a]))),d-ao(D(C(m[A][b]),C(m[A][a]))))
 for j in c:m[A][j]=aV(m[A][j][0],aq(C(m[A][j]),e))
def dM(w,S,a,b):
 return aq(aq(K(w,a),K(cx(S,w),b)),K(S,au(S,w)*(1-a)))
def fg(m,a,b,c,g):
 e=cq(m,b,c);p=C(m[A][b]);u=ag(D(C(m[A][a]),p));v=ag(D(C(m[A][c]),p));S=cx(u,v);S=ag(S)if ao(S)>1e-7 else dD(u);d=(g-cX(C(m[A][a]),p,C(m[A][c])))*PI/180;f=aB(d);h=aO(d)
 for i in e:
  w=D(C(m[A][i]),p);z=dM(w,S,f,h);m[A][i]=aV(m[A][i][0],aq(p,z))
def do(m):
 b={};c=0.;d=ad
 for a in m[A]:
  s=a[0];b[s]=b.get(s,0)+1;c+=el(s)[4]
  if s not in bH:d=ac
 e=([az]+([aA]if aA in b else[])+[s for s in aw(b)if s not in(az,aA)])if az in b else aw(b);f=''.join(s+(al(b[s])if b[s]>1 else '')for s in e);return f,ab if d else c
bq=(
('Metano',297,gk),
('Etano',6324,gk),
('Propano',6334,gk),
('Eteno',6325,'Alqueno'),
('Etino',6326,'Alquino'),
('Metanol',887,gl),
('Etanol',702,gl),
('2-Propanol',3776,gl),
('Dimetil eter',8254,'Eter'),
('Metanal',712,gr),
('Etanal',177,gr),
('Acetona',180,'Cetona'),
('Acido acetico',176,'Acido carboxilico'),
('Acetato de etilo',8857,'Ester'),
('Benceno',241,gs),
('Tolueno',1140,gs),
('Fenol',996,'Fenol'),
('Anilina',6115,'Amina aromatica'),
('Ciclohexano',8078,'Cicloalcano'))
eZ={
0:(1,5),1:(0,2,3,6),2:(1,7,11),3:(1,4,6),4:(3,),
5:(6,8,9),6:(5,7,10,12,13,8),7:(6,11),8:(5,6),
9:(5,10),10:(6,12,9),11:(7,10),12:(10,13,6),13:(12,6),
14:(15,16,17,18),15:(14,16,17),16:(14,15,17),17:(14,16),18:(14,)}
def dF(k):
 d,M,e=bq[k];m=cI(d,[aV(az,(0.,0.,0.))],[],M,gD,{go:e},k)
 if k<14:
  f=('','0C1','0C11C1','0C2','0C3','0O1','0C11O1','0C10C10O1','0O11C1','0O2','0O20C1','0O20C10C1','0O20O10C1','0O20O10C12C14C1');a=f[k]
  for i in ah(0,ai(a),3):cp(m,aj(a[i]),a[i+1],aj(a[i+2]))
 else:
  b=k!=18;c=1.397 if b else ay(1.54**2-.5**2);m[A]=[aV(az,(c*aB(j*PI/3),c*aO(j*PI/3),0. if b else .25*(-1)**j))for j in ah(6)];m[N]=[(j,(j+1)%6,4 if b else 1)for j in ah(6)]
  if k in(15,16,17):cp(m,0,(az,'O','N')[k-15],W=120)
 dQ(m);return m
dK='https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/'
def fs(s):
 return ''.join(chr(c)if 48<=c<=57 or 65<=c<=90 or 97<=c<=122 or c in(45,46,95,126)else '%%%02X'%c for c in s.encode(eV))
class HttpError(ae):
 pass
def bO(d,aJ=12000,b=ad,f=ab):
 import requests;gc.collect();a=ab
 try:
  headers={'Accept-Encoding':'identity'}
  if f is ab:a=requests.get(dK+d,timeout=12,headers=headers)
  else:
   headers['Content-Type']='multipart/form-data; boundary=M5Core2SDF';k='--M5Core2SDF\r\nContent-Disposition: form-data; name="sdf"\r\nContent-Type: text/plain\r\n\r\n'+f.replace('\n','\r\n')+'--M5Core2SDF--\r\n';a=requests.post(dK+d,data=k.encode(),timeout=12,headers=headers)
  e=a.status_code
  if e!=200:raise HttpError(e)
  g=a.raw;data=bytearray()
  if g is ab:raise aa('Sin flujo')
  while ac:
   c=g.read(am(512,aJ+1-ai(data)))
   if not c:break
   if b:
    h=aH(data[-12:]);l=h+aH(c);i=l.find(b'\nM  END');j=ai(data)-ai(h)+i+7
   data.extend(c)
   if ai(data)>aJ:raise aa('Limite HTTP')
   if b and i>=0:return aH(data[:j]).decode(eV)
  if b:return aH(data).decode(eV)
  return json.loads(aH(data).decode(eV))
 finally:
  if a is not ab:a.close()
  gc.collect()
eY='Title,MolecularFormula,MolecularWeight,IUPACName,XLogP,TPSA,HBondDonorCount,HBondAcceptorCount,RotatableBondCount,Charge'
def be(b,c=ad):
 d='Title,MolecularFormula,MolecularWeight' if c else eY;data=bO(b+'/property/'+d+'/JSON',14000);a=data['PropertyTable']['Properties'];return a[:10]
def fP(g):
 J=g.splitlines()
 if ai(J)<5 or 'V2000' not in J[3]:raise aa('SDF no V2000')
 n=aj(J[3][:3]);b=aj(J[3][3:6])
 if not 1<=n<=cU or not 0<=b<=cl:raise aa('120 at./180 enl.')
 if ai(J)<4+n+b+1:raise aa('SDF incompleto')
 d=[];X=[];e=set()
 for Q in J[4:4+n]:
  x=aC(Q[:10]);y=aC(Q[10:20]);z=aC(Q[20:30]);s=Q[31:34].strip()
  if not s or ai(s)>2 or not s.isalpha()or not all(-1000<=v<=1000 for v in(x,y,z)):raise aa(gt)
  d.append((s,x,y,z))
 for Q in J[4+n:4+n+b]:
  a=aj(Q[:3])-1;c=aj(Q[3:6])-1;o=aj(Q[6:9])
  if not 0<=a<n or not 0<=c<n or a==c or o not in(1,2,3,4):raise aa('Enlace no admitido')
  f=(am(a,c),ap(a,c))
  if f in e:raise aa('Repetido')
  e.add(f);X.append((a,c,o))
 if not any(l.startswith('M  END')for l in J[4+n+b:]):raise aa('SDF sin final')
 return d,X
def eq(M):
 for k,p in ar(bq):
  if p[1]==M:return k
 return ab
def fu(M,a=ab):
 M=aj(M)
 if M<1:raise aa('CID invalido')
 b=ck+al(M)
 if a is ab:
  c=be(b)
  if not c:raise aa(gK)
  a=c[0]
 try:
  U=bO(b+'/SDF?record_type=3d',18000,ac);bC='PubChem 3D'
 except HttpError as e:
  if e.args[0]!=404:raise
  U=bO(b+'/SDF?record_type=2d',18000,ac);bC=gG
 d,X=fP(U);return cI(a.get(eR)or 'CID '+al(M),d,X,M,bC,a,eq(M))
def dW(m):
 c=m[A];X=m[N]
 if m[bk].get(eO,0)not in(0,'0',ab)or any(el(a[0])[5]==0 or abs(cj(m,i)-el(a[0])[5])>.01 for i,a in ar(c)):raise aa('Completa H/valencias')
 J=['M5Core2','  M5','','%3d%3d  0  0  0  0            999 V2000'%(ai(c),ai(X))]
 for a,x,y,z in c:J.append('%10.4f%10.4f%10.4f %-3s 0  0  0  0  0  0  0  0  0  0  0  0'%(x,y,z,a))
 for a,b,o in X:J.append('%3d%3d%3d  0  0  0  0'%(a+1,b+1,o))
 return '\n'.join(J+['M  END','$$$$',''])
def eg(b,c=ab,d=ab):
 data=bO(b,6000,ad,c);a=[aj(n)for n in data['IdentifierList'][bj]if aj(n)!=d][:10];return be(ck+','.join(al(n)for n in a),ac)if a else[]
def fz(m):
 return eg('fastidentity/sdf/cids/JSON?identity_type=same_connectivity&MaxRecords=10&MaxSeconds=8',dW(m))
def fI(M,a=0,c=ab):
 b=('fastsimilarity_2d','fastsubstructure','fastsuperstructure')[a];d='Threshold=85' if a==0 else 'StripHydrogen=true';return eg(b+('/sdf' if M is ab else '/cid/'+al(aj(M)))+'/cids/JSON?'+d+'&MaxRecords=12&MaxSeconds=8',c,M)
def fW(q):
 q=q.strip()
 if not q:raise aa('Nombre vacio')
 if q.isdigit():return be(ck+q)
 for a,M,b in bq:
  if q.lower()==a.lower():return be(ck+al(M))
 return be('name/'+fs(q))
def ey(a,b):
 w,x,y,z=a;v,i,j,k=b
 return(w*v-x*i-y*j-z*k,w*i+x*v+y*k-z*j,
   w*j-x*k+y*v+z*i,w*k+x*j-y*i+z*v)
def ez(q):
 f=1/ay(aL(v*v for v in q));return av(v*f for v in q)
def ek():
 a=(-PI/2-.3)/2
 return ey((aB(a),aO(a),0,0),
    (aB(.25),0,0,aO(.25)))
def eK(x,y,a):
 u=(x-CX)/a;v=(CY-y)/a;d=u*u+v*v;w=ay(1-d)if d<=.5 else .5/ay(d);f=1/ay(d+w*w);return u*f,v*f,w*f
def fU(q,a,b):
 x,y,z=a;i,j,k=b;c=(1+x*i+y*j+z*k,y*k-z*j,z*i-x*k,x*j-y*i)
 if c[0]<.000001:return q
 return ez(ey(ez(c),q))
def fV(q):
 w,x,y,z=q
 return(1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),
   2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),
   2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y))
def dZ(m):
 n=ai(m[A])
 if n<2 or n>40:raise aa('De 2 a 40 atomos')
 if any(a[0]not in bH for a in m[A])or m[bk].get(eO,0)not in(0,'0',ab):raise aa('Solo neutros admitidos')
 c=[an(m,i)for i in ah(n)];X=[];q=[];h=[];g=set()
 for a,b,o in m[N]:
  s=m[A][a][0];t=m[A][b][0];d=(1.397 if s==t==az else .92*(el(s)[3]+el(t)[3]))if o==4 else du(s,t,o);X.append((a,b,d,120.+30*(bo(o)-1)));g.add((am(a,b),ap(a,b)))
  if o in(1,2,4)and s==t==az:
   e=[i for i,v in c[a]if i!=b];f=[i for i,v in c[b]if i!=a]
   if e and f:
    if o==1 and all(v==1 for i,v in c[a]+c[b]):h.append((e[0],a,b,f[0],3,1.))
    elif o in(2,4):h.append((e[0],a,b,f[0],2,-1.))
 for j,p in ar(c):
  u=aB(ds(m,j,1)*PI/180)
  for k in ah(ai(p)):
   for l in ah(k):
    a=p[k][0];b=p[l][0]
    if a!=b:
     q.append((a,j,b,u));g.add((am(a,b),ap(a,b)))
 r=[(1.2 if a[0]==aA else el(a[0])[3]+.9)*.78 for a in m[A]];return X,q,h,g,r
def bu(x,C,e=ac):
 X,z,y,w,m=C;n=ai(m);g=[0.]*ai(x)if e else ab;E=0.
 def at(i):return(x[3*i],x[3*i+1],x[3*i+2])
 def bJ(i,v):
  for k in ah(3):g[3*i+k]+=v[k]
 def eF(a,b,g,k,h=ad):
  v=D(at(a),at(b));d=ao(v);c=d-g
  if h and c>=0:return 0.
  if d<1e-8:raise aa('Atomos coinciden')
  if e:
   f=K(v,k*c/d);bJ(a,f);bJ(b,K(f,-1))
  return .5*k*c*c
 for a,b,d,k in X:E+=eF(a,b,d,k)
 for a,j,b,q in z:
  u=D(at(a),at(j));v=D(at(b),at(j));r=ao(u);s=ao(v)
  if am(r,s)<1e-8:raise aa('Enlaces degenerados')
  u=K(u,1/r);v=K(v,1/s);c=dP(au(u,v),-1,1);h=c-q;E+=17.5*h*h
  if e:
   o=K(D(v,K(u,c)),35*h/r);p=K(D(u,K(v,c)),35*h/s);bJ(a,o);bJ(b,p);bJ(j,K(aq(o,p),-1))
 def tw(t):
  a,b,c,d,e,f=t
  try:return 1.5*(1+f*aB(e*eI(at(a),at(b),at(c),at(d))*PI/180))
  except aa:return 0.
 for t in y:
  E+=tw(t)
  if e:
   for i in t[:4]:
    for k in ah(3):
     j=3*i+k;l=x[j];x[j]=l+.0005;B=tw(t);x[j]=l-.0005;A=tw(t);x[j]=l;g[j]+=(B-A)*1000
 for a in ah(n):
  for b in ah(a+1,n):
   if(a,b)not in w:E+=eF(a,b,m[a]+m[b],18.,ac)
 return E,g
def dH(x,k,H,r=ab,aJ=0,s=0,af=.02):
 x=x[:];a=[i for i in ah(ai(x))if i//3 not in H]
 if not a:raise aa('Todos bloqueados')
 w=time.ticks_ms();E,g=bu(x,k);G=[(0,E)];u=1;n=.008;h=ab;c=ab;b=0;t=0.
 if ap(x[2::3])-am(x[2::3])<1e-6 and ai(x)>6:
  e=x[:]
  for i in a:
   if i%3==2:e[i]+=.02*aO(i*1.7)
  f,_=bu(e,k,ad)
  if f<E:x=e;E,g=bu(x,k)
 while ac:
  for i in H:
   g[3*i:3*i+3]=[0.,0.,0.]
  q=aL(g[i]*g[i]for i in a);V=ay(q/ai(a));y=ap(abs(g[i])for i in a)
  if r and r(x,G,V,b,E,t):j=gx;break
  if V<=af and y<=3*af:j='Convergencia local';break
  if aJ and b>=aJ:j='Limite pasos';break
  if s and time.ticks_diff(time.ticks_ms(),w)>=s:j='Limite tiempo';break
  o=0.
  if h is not ab and b%ai(a):
   o=ap(0.,am(5.,aL(g[i]*(g[i]-h[i])for i in a)/ap(1e-20,aL(h[i]*h[i]for i in a))))
  c=[-v+o*d for v,d in zip(g,c)]if o else[-v for v in g];m=ad
  for z in ah(2):
   p=aL(g[i]*c[i]for i in a)
   if z or p>=-.05*q:c=[-v for v in g];p=-q
   l=am(n,.06/ap(1e-12,ap(abs(c[i])for i in a)))
   for _ in ah(16):
    e=[v+l*d for v,d in zip(x,c)]
    try:f,_=bu(e,k,ad)
    except aa:f=1e30
    if f<=E+.0001*l*p and f<E:m=ac;break
    l*=.5
   if m:break
   n=.004
  if not m:j='Sin descenso';break
  h=g;x=e;t=E-f;E,g=bu(x,k);b+=1;n=am(.04,l*1.5)
  if b%u==0:G.append((b,E))
  if ai(G)>120:G=G[::2];u*=2
 if G[-1][0]!=b or G[-1][1]!=E:G.append((b,E))
 return x,G,V,j
def fF(m,H,b=ab,aJ=0,c=0,af=.02):
 return dH([v for a in m[A]for v in C(a)],dZ(m),H,b,aJ,c,af)
def eB(m,H):
 d=[]
 for a,b,o in m[N]:
  if o!=1 or aA in(m[A][a][0],m[A][b][0]):continue
  e,f=m[A][a][0],m[A][b][0]
  if{e,f}=={az,'N'}and any(v==2 and m[A][i][0]=='O' for i,v in an(m,a if e==az else b)):continue
  if ai(an(m,a))<2 or ai(an(m,b))<2:continue
  try:c=cq(m,a,b)
  except aa:continue
  c=c-{b}
  if c&H:
   c=cq(m,b,a)-{a};a,b=b,a
  if c&H or not c:continue
  d.append((a,b,av(aw(c))))
 return d
def fm(x,e,g):
 x=x[:]
 for(a,b,d),c in zip(e,g):
  if not c:continue
  p=av(x[3*a:3*a+3]);S=ag(D(av(x[3*b:3*b+3]),p));f=aB(c*PI/6);h=aO(c*PI/6)
  for i in d:
   w=D(av(x[3*i:3*i+3]),p);x[3*i:3*i+3]=aq(p,dM(w,S,f,h))
 return x
def fy(m,H,f=ab,u=12,B=8,D=.25,af=.02):
 import random
 if u<4 or u>24 or not 1<=B<=100:raise aa('AG invalido')
 y=dZ(m);w=[v for a in m[A]for v in C(a)];t=eB(m,H);n=ai(t)
 if not n:raise aa(gL)
 l=w[:];d,g=bu(w,y);z=[v for i,v in ar(g)if i//3 not in H];G=[(0,d,d)];V=ay(aL(v*v for v in z)/ai(z));p=ad;q=0
 def bx(k):return aj(random.random()*k)
 def ec():return av(bx(12)for _ in t)
 def fJ(x,h,r,i,e,a):
  return f and f(l,G,V,q,d,0.)
 o=am(u,12**am(n,2));Z=[(0,)*n]
 while ai(Z)<o:
  j=ec()
  if j not in Z:Z.append(j)
 for F in ah(1,B+1):
  c=[]
  for j in Z:
   try:
    x,h,r,s=dH(fm(w,t,j),y,H,fJ,aJ=50,af=ap(.08,af));e=h[-1][1];q+=1
   except aa:continue
   if e<d:d=e;l=x;V=r
   if s==gx:p=ac;break
   c.append((e,j))
  if c or p:G.append((F,d,aL(e for e,g in c)/ai(c)if c else ab))
  if p:break
  if not c:raise aa('Sin conformaciones')
  if n==1 and o==12:break
  c.sort();E=c[:ap(1,ai(c)//3)]
  def ew():
   return am(c[bx(ai(c))],c[bx(ai(c))])[1]
  Z=[g for e,g in E]
  for _ in ah(o*20):
   if ai(Z)>=o:break
   a=ew();b=ew();g=av(((a[i]if bx(2)else b[i])+1+bx(11))%12 if random.random()<D else(a[i]if bx(2)else b[i])for i in ah(n))
   if g not in Z:Z.append(g)
  while ai(Z)<o:
   g=ec()
   if g not in Z:Z.append(g)
  if f and f(l,G,V,q,d,0.):p=ac;break
 if p:return l,G,V,'AG detenido'
 def fR(x,h,r,i,e,a):
  return f and f(x,G,r,q,e,a)
 x,h,V,s=dH(l,y,H,fR,af=af);G.append((G[-1][0]+1,h[-1][1],ab));return x,G,V,'AG: '+s
bn='/sd/M5Chem'
def dg():
 import os,core_payload
 if not core_payload.mount_sd():raise aa('Monta SD')
 try:os.mkdir(bn)
 except OSError:pass
 return os
def df(p):
 with open(bn+'/'+p)as f:m=json.loads(f.read(16001))
 c=m[A];d=m[N];v=set()
 if not 1<=ai(c)<=cU or ai(d)>cl:raise aa('Error')
 for s,x,y,z in c:
  if s not in bH or not all(-1000<=i<=1000 for i in(x,y,z)):raise aa(gt)
 for a,b,o in d:
  q=(am(a,b),ap(a,b))
  if type(a)!=aj or type(b)!=aj or not 0<=a<ai(c)or not 0<=b<ai(c)or a==b or o not in(1,2,3,4)or q in v:raise aa('Enlace invalido')
  v.add(q)
 return cI(al(m[aE])[:32],[av(a)for a in c],[av(b)for b in d],bC=eP)
def fi(m):
 a=dg()
 if m[bk].get(eO,0)not in(0,'0',ab):raise aa('Solo neutras')
 b=a.listdir(bn);i=1
 while 'm%d.json'%i in b:i+=1
 p=bn+'/m%d'%i
 with open(p+'.tmp','w')as f:json.dump({aE:m[aE],A:m[A],N:m[N]},f)
 a.rename(p+'.tmp',p+'.json')
def fh():
 a=dg();return aw(f for f in a.listdir(bn)if f.startswith('m')and f.endswith('.json')and f[1:-5].isdigit())
def ejecutar():
 import wifi_v15 as ui;E=M5.Lcd;F=ui.choose;cs=ui.button;eJ=ui.touch;cC=ui.flash_button;dt=ui.keyboard;X=ui.screen;dY=E.fillScreen;Q=E.drawLine;bt=E.fillCircle;dG=E.fillRect;cS=time.ticks_ms;dT=time.ticks_diff;cP=time.sleep_ms;B=dF(6)
 try:
  os=dg();B=df('abrir.json');os.remove(bn+'/abrir.json')
 except ae:pass
 ax=ab;H=set();T=ab;Y=ad;bU=ek();K=1.;bv=ac;bw=ad;L=ab;O=0;P=[];I='';cJ=(0.,0.,0.);dn=40.;l=[];w=ab;dd=ad;dN=('Abrir','Editar','Medir','-','+','Menu')
 def U(s,x,y,d=cV,c=BG,b=ab):
  a=E if b is ab else b;a.setTextColor(d,c);a.setTextSize(1);a.drawString(al(s),x,y)
 def dp():
  nonlocal cJ,dn;b=[C(a)for a in B[A]if bv or a[0]!=aA]
  if not b:b=[C(a)for a in B[A]]
  cJ=av(aL(p[i]for p in b)/ai(b)for i in ah(3));R=ap([ao(D(p,cJ))for p in b]+[.4]);dn=am(50.,62./R)
 def cO():
  nonlocal K,bU,L,P,O,I;K=1.;bU=ek();L=ab;P=[];O=0;I='';dp()
 def di(x,y,g,h,e,f):
  c=g-x;d=h-y;b=0.;a=1.
  for p,q in((-c,x-2),(c,317-x),(-d,y-e-2),(d,f-3-y)):
   if p==0:
    if q<0:return ab
   else:
    r=q/p
    if p<0:b=ap(b,r)
    else:a=am(a,r)
    if b>a:return ab
  return aj(x+b*c),aj(y+b*d),aj(x+a*c),aj(y+a*d)
 def dB(e,c,M):
  nonlocal l;g=aU-c;n=bm-c;S=CY-c;T=e.fillRect;Q=e.drawLine;E=e.fillCircle;V=e.drawCircle;T(0,g,320,bm-aU,BG);r=fV(bU);I=dn*K;l=[];t=[]
  for i,a in ar(B[A]):
   if not bv and a[0]==aA:
    l.append(ab);continue
   x,y,z=D(C(a),cJ);u=r[0]*x+r[1]*y+r[2]*z;v=r[3]*x+r[4]*y+r[5]*z;d=r[6]*x+r[7]*y+r[8]*z;R=ap(3,am(18,aj(el(a[0])[2]*ay(K))));p=(aj(CX+I*u),aj(S-I*v),d,R);l.append((p[0],p[1]+c,d,R));t.append((d,1,i))
  for j,(a,b,o)in ar(B[N]):
   if l[a]is not ab and l[b]is not ab:
    t.append(((l[a][2]+l[b][2])/2,0,j))
  t.sort()
  for gp,O,i in t:
   if O==0:
    a,b,o=B[N][i];x,y,_,ra=l[a];F,w,_,rb=l[b];y-=c;w-=c;h=F-x;m=w-y;d=ay(h*h+m*m)
    if d<1:continue
    Z=-m/d;uy=h/d;X=(0,)if o==1 else(-2,2)if o in(2,4)else(-4,0,4)
    for k,J in ar(X):
     u=aj(aF(Z*J));v=aj(aF(uy*J))
     if o==4 and k==1:
      for f in(0.,.4,.8):
       p=di(x+u+h*f,y+v+m*f,x+u+h*am(1.,f+.19),y+v+m*am(1.,f+.19),g,n)
       if p:Q(p[0],p[1],p[2],p[3],0xc0cddb)
     else:
      p=di(x+u,y+v,F+u,w+v,g,n)
      if p:
       Q(p[0],p[1],p[2],p[3],0xa3b7c9)
       if o==1:
        q=di(x+u+1,y+v,F+u+1,w+v,g,n)
        if q:Q(q[0],q[1],q[2],q[3],0x829bad)
   else:
    x,y,d,R=l[i];y-=c
    if not R+2<=x<318-R or not g+R+2<=y<n-R-2:continue
    s=B[A][i][0];Y,W=el(s)[:2];E(x,y,R,W);E(x-1,y-1,ap(2,R-2),Y)
    if R>=7:E(x-R//3,y-R//3,2,0xffffff)
    if i==L or i in P or i in H:V(x,y,R+2,eW if i in H else bp if i==L else cT)
    if M:
     G=s+al(i+1)if bw else al(i+1)
     if c:
      U(G,am(x+R+1,290),y-3,cV,BG,e)
     else:U(G,am(x+R+1,290),y-3)
 def cb(S=ad):
  nonlocal w,dd;b=(bw or O>0)and not S
  if not dd:
   dd=ac
   try:
    w=E.newCanvas(320,bm-aU,16,ac)
    if w is ab or w.width()!=320 or w.height()!=bm-aU:raise MemoryError()
   except ae:
    w=ab;gc.collect()
  if w is not ab:
   try:dB(w,aU,b);w.push(0,aU);return
   except ae:w=ab;gc.collect()
  a=getattr(E,'startWrite',ab);c=getattr(E,'endWrite',ab)
  if a is not ab and c is not ab:
   try:a()
   except ae:a=ab
  if a is not ab and c is not ab:
   try:dB(E,0,b)
   finally:c()
  else:dB(E,0,b)
 def bE():
  dG(0,bm,320,14,BG)
  if I:b=I
  elif O:b='Medir: %d/%d atomos'%(ai(P),O)
  elif L is not ab:
   a=B[A][L];b='%s%d | enlaces %g | %s'%(a[0],L+1,cj(B,L),'Bloqueado' if L in H else 'toca Editar')
  else:b='Arrastra para girar'
  U(b[:48],5,192,bp if I or O else bI)
 def bL():
  dY(BG);U(B[aE][:31],5,4,cV);f=B[bk].get(eQ)or do(B)[0];U(('%s | %s'%(f,B[bl]))[:48],5,17,bI)
  for i,s in ar(dN):cs(s,i*53+1,205,51,32)
  cb();bE()
 def dV(e):
  a=al(e)
  if isinstance(e,HttpError):
   b=e.args[0];a='PubChem HTTP '+al(b)
   if b==404:a='Sin resultado'
   elif b in(429,503):a='PubChem ocupado'
  F('Aviso',[a[:43],aS])
 def bG():
  if not ui.wlan().isconnected():raise aa('WiFi requerido')
 def aG():
  if B[bl]in(eP,gm,gE):
   return F('Descartar?',[eN,gv])==1
  return ac
 def bP(m):
  nonlocal B,ax,T,Y;B=m;ax=ab;H.clear();T=ab;Y=ad;cO()
 def dv(M,a=ab):
  bG();X('Descargando...');bP(fu(M,a))
 def dh(a,b):
  if not a:raise aa('Sin resultados')
  j=F(b,[(al(p[bj])+' '+al(p.get(eR)or p.get(eQ,'')))[:43]for p in a])
  if j is not ab:return a[j]
  return ab
 def dO(a,b):
  j=F(b,[bq[i][0]+' | '+bq[i][2]for i in a]);return ab if j is ab else a[j]
 def fK():
  j=F('ABRIR',['Biblioteca local','PubChem','Nueva',aS,'Compartidas','Guardar SD'])
  if j is ab or j==3:return
  if j==0:
   k=dO(aD(ah(ai(bq))),'BIBLIOTECA')
   if k is not ab and aG():bP(dF(k))
  elif j==1:
   q=dt('Nombre/CID',ad)
   if not q:return
   bG();X(gu);p=dh(fW(q),gn)
   if p is not ab and aG():dv(p[bj],p)
  elif j==4:
   a=fh();k=F('MICROSD',[df(f)[aE]for f in a])
   if k is not ab and aG():bP(df(a[k]))
  elif j==5:
   m=cv(B);n=dt('Nombre',ad);m[aE]=n or B[aE];fi(m);F('Guardada',[aS])
  else:
   k=F('ATOMO',aD(aT))
   if k is not ab and aG():
    bP(cI(gC,[aV(aT[k],(0.,0.,0.))],[],bC=eP))
 def ej():
  f,a=do(B);p=B[bk]
  J=['Formula: '+al(p.get(eQ,f)),
   'Masa: '+al(p.get('MolecularWeight','%.3f'%a if a is not ab else '?'))+' g/mol',
   'Atomos: %d'%ai(B[A]),
   'Enlaces: %d'%ai(B[N]),
   'Origen: '+B[bl]]
  if B[ak]is not ab:J.append('CID: '+al(B[ak]))
  if p.get(go):J.append('Familia: '+p[go])
  if p.get('_match'):J.append('Conectividad: estereo no verificada')
  for b,c in(('XLogP','XLogP calc.'),('TPSA','TPSA A2'),('HBondDonorCount','Donantes H'),('HBondAcceptorCount','Aceptores H'),('RotatableBondCount','Enlaces rotables'),(eO,'Carga formal')):
   if b in p:J.append(c+': '+al(p[b]))
  if p.get(gA):
   t='IUPAC: '+p[gA];J.extend(t[i:i+41]for i in ah(0,ai(t),41))
  if B[bl].startswith('Modelo'):J.append('Modelo aproximado')
  if B[bl]==gG:J.append('H implicitos')
  return J
 def eh():
  bG();X('Identificando...');p=dh(fz(B),'CONECTIVIDAD (no estereo)')
  if p is ab:return
  a=be(ck+al(p[bj]))
  if not a:raise aa(gK)
  p=a[0]
  if p.get(eQ)!=do(B)[0]:raise aa('Formula distinta')
  if F('ASOCIAR SIN CAMBIAR 3D?',[al(p.get(eR,p[bj]))[:43],eN])!=0:return
  p['_match']=ac;B[bk]=p;B[ak]=p[bj];B[aE]=p.get(eR)or al(p[bj]);B[eU]=eq(p[bj])
 def fS():
  k=B[eU];j=F(gI,['Ejemplos locales','Similares (2D)','Contienen estructura','Subestructuras',aS])
  if j==0:
   if k is ab:raise aa('Sin ejemplos')
   z=dO(aD(eZ.get(k,())),'EJEMPLOS')
   if z is not ab and aG():bP(dF(z))
  elif j in(1,2,3):
   bG();X(gu);p=dh(fI(B[ak],j-1,dW(B)if B[ak]is ab else ab),gI)
   if p is not ab and aG():dv(p[bj])
 def fp():
  while ac:
   j=F('DATOS',['Propiedades','Actualizar datos','Descripcion','Leyenda','Identificar','Referencia 3D',aS])
   if j is ab or j==6:return
   if j==0:F(B[aE][:40],ej()+[aS])
   elif j==1:
    if B[ak]is ab:raise aa(gJ)
    bG();X('Consultando...');a=be(ck+al(B[ak]))
    if a:
     B[bk].update(a[0])
    F(gn,ej()+[aS])
   elif j==2:
    if B[ak]is ab:raise aa(gJ)
    bG();X('Descripcion...');data=bO(ck+al(B[ak])+'/description/JSON',18000);J=[]
    for p in data['InformationList']['Information']:
     if p.get(gw):
      t=p[gw][:700];J.extend(t[i:i+41]for i in ah(0,ai(t),41));break
    F(gn,(J or['Sin descripcion'])+[aS])
   elif j==3:
    X('ELEMENTOS')
    for i,s in ar(aT):
     x=8+(i%3)*104;y=33+(i//3)*37;bt(x+12,y+10,9,el(s)[0]);U(s,x+29,y+6)
    cs(eS,8,205,304,32)
    while ac:
     x,y=eJ()
     if 8<=x<312 and 205<=y<237:
      cC(eS,8,205,304,32);break
   elif j==4:eh()
   elif j==5:
    if B[ak]is ab:eh()
    if B[ak]is not ab and aG():dv(B[ak])
 def bs(a,b):
  if not a:raise aa('Sin atomos')
  j=F(b,[B[A][i][0]+al(i+1)for i in a]);return ab if j is ab else a[j]
 def dz():
  j=F('ENLACE',['Simple','Doble','Triple']);return ab if j is ab else j+1
 def aK(a,b,d,c):
  j=F(a,['Usar %.2f'%b,'Otro valor',eN])
  if j is ab or j==2:return ab
  if j==0:return b
  v=dt(a,ad)
  if not v:return ab
  v=aC(v.replace(',','.'))
  if not d<=v<=c:raise aa('Fuera de rango')
  return v
 def aY(m,a=ab):
  nonlocal B,ax,L,P,O,I,T,Y;ax=B;B=m;H.clear();T=ab;Y=ad;B[bl]=eP;B[aE]=gC;B[ak]=ab;B[bk]={};B[eU]=ab;L=a;P=[];O=0;I='';dp()
 def fq():
  nonlocal B,ax,L,O,P,I,T,Y;j=F('EDITAR',['Anadir atomo','Elemento','Completar H','Borrar terminal','Crear enlace','Orden enlace','Longitud (A)','Angulo (deg)','Deshacer',aS])
  if j is ab or j==9:return
  if j==8:
   if ax is ab:raise aa('Nada para deshacer')
   B=ax;ax=ab;H.clear();T=ab;Y=ad;L=ab;P=[];O=0;I='';dp();return
  if j==2:
   m=cv(B);dQ(m);aY(m,L);return
  i=L
  if i is ab:i=bs(aD(ah(ai(B[A]))),gH)
  if i is ab:return
  m=cv(B);f=an(B,i)
  if j==0:
   k=F(gy,aD(aT))
   if k is ab:return
   s=aT[k];o=dz()
   if o is ab:return
   if not bA(m,i,o)or el(s)[5]<o:raise aa('Valencia: borra un H')
   t=F('GEOMETRIA',['Ideal','Personalizar'])
   if t is ab:return
   d=du(m[A][i][0],s,o);W=ds(m,i,o);l=ab;g=ab
   if t==1:
    d=aK(gB,d,.5,4.)
    if d is ab:return
    if f:
     g=bs([k for k,o in f],gH)
     if g is ab:return
     W=aK(gq,W,1.,180.)
     if W is ab:return
     q=F('AZIMUT',['Automatico','0','60','90','120','180','240','300'])
     if q is ab:return
     if q:l=(0,60,90,120,180,240,300)[q-1]
   k=cp(m,i,s,o,d,W,l,g);aY(m,k)
  elif j==1:
   k=F(gy,aD(aT))
   if k is ab:return
   s=aT[k]
   if cj(m,i)>el(s)[5]:raise aa(eT)
   m[A][i]=aV(s,C(m[A][i]));aY(m,i)
  elif j==3:
   if ai(f)>1:raise aa('Solo terminales')
   if ai(m[A])==1:raise aa('Minimo un atomo')
   m[A].pop(i);m[N]=[(a-(a>i),b-(b>i),o)for a,b,o in m[N]if i!=a and i!=b];aY(m,ab)
  elif j==4:
   e=bs([k for k in ah(ai(m[A]))if k!=i and k not in[v for v,o in f]],'ATOMO 2')
   if e is ab:return
   o=dz()
   if o is ab:return
   if not bA(m,i,o)or not bA(m,e,o):raise aa(eT)
   if ai(m[N])>=cl:raise aa('Limite enlaces')
   m[N].append((i,e,o));aY(m,i)
  elif j in(5,6):
   e=bs([v for v,o in f],'ENLAZADO')
   if e is ab:return
   if j==5:
    o=dz()
    if o is ab:return
    for n,(a,b,h)in ar(m[N]):
     if(a==i and b==e)or(a==e and b==i):
      if not bA(m,i,o,h)or not bA(m,e,o,h):raise aa(eT)
      m[N][n]=(a,b,o);break
   else:
    d=ao(D(C(m[A][i]),C(m[A][e])));v=aK(gB,d,.5,4.)
    if v is ab:return
    fG(m,i,e,v)
   aY(m,i)
  elif j==7:
   a=bs([v for v,o in f],'EXTREMO 1')
   if a is ab:return
   c=bs([v for v,o in f if v!=a],'EXTREMO 2')
   if c is ab:return
   d=cX(C(m[A][a]),C(m[A][i]),C(m[A][c]));v=aK(gq,d,1.,180.)
   if v is ab:return
   fg(m,a,i,c,v);aY(m,i)
 def fD():
  nonlocal O,P,I;j=F('MEDIR ATOMOS',['Distancia (2)','Angulo (3)','Diedro (4)','Terminar'])
  if j is ab:return
  O=(2,3,4,0)[j];P=[];I=''
 def gi(x,y):
  nonlocal L,P,I;a=[]
  for i,p in ar(l):
   if p is ab:continue
   c,e,z,r=p;d=(x-c)**2+(y-e)**2
   if d<=(r+5)**2:a.append((0 if d<=r*r else 1,-z if d<=r*r else d,d,i))
  if not a:
   L=ab;I='';return
  a.sort();i=a[0][3]
  if O:
   if ai(P)>=O:P=[]
   if i in P:return
   P.append(i);L=i;I=''
   if ai(P)==O:
    b=[C(B[A][k])for k in P]
    if O==2:I='Distancia: %.3f A'%ao(D(*b))
    elif O==3:I='Angulo: %.2f grados'%cX(*b)
    else:I='Diedro: %.2f grados'%eI(*b)
  else:L=i;I=''
 def ee():
  if T is ab:raise aa(gF)
  G=T[2];h=G[0][1];i=G[-1][1];b=ai(G[0])==3;dY(BG)
  if b:U('AG: Mejor',8,5,cT);U('Media',102,5,bp)
  else:U(gz,8,5)
  U('Inicial %.3g | Final %.3g'%(h,i),8,22,bp);f=am(p[1]for p in G);e=ap(ap(v for v in p[1:]if v is not ab)for p in G);d=ap(1e-9,e-f);Q(31,40,31,168,bI);Q(31,168,309,168,bI)
  for k in ah(5):
   y=40+k*32;U('%.2g'%(e-d*k/4),2,y,bI);Q(31,y,309,y,0x24384a)
  for a in ah(1,3 if b else 2):
   g=ab
   for p in G:
    if a>=ai(p)or p[a]is ab:continue
    x=31+aj(277*p[0]/ap(1,G[-1][0]));y=168-aj(128*(p[a]-f)/d);c=bp if a==2 else cT
    if g:Q(g[0],g[1],x,y,c)
    else:bt(x,y,2,c)
    g=(x,y)
  U(('AG | ' if b else '%d pasos | '%G[-1][0])+'RMS %.3g'%T[3],8,178);U(T[4],8,191,bp);cs(eS,8,205,304,32)
  while ac:
   x,y=eJ()
   if 8<=x<312 and 205<=y<237:
    cC(eS,8,205,304,32);return
 def fM(aZ=ad):
  nonlocal B,ax,T,Y,I,O,P
  if ai(B[A])>40:raise aa('Maximo 40 atomos')
  if not B[N]:raise aa('Sin enlaces para optimizar')
  if aZ:
   n=ai(eB(B,H))
   if not n:raise aa(gL)
   Z=aK('POBLACION',12,4,24)
   if Z is ab:return
   ed=aK('GENERACIONES',8,1,100)
   if ed is ab:return
   et=aK('MUTACION %',25,0,100)
   if et is ab:return
  else:
   bR=F('MINIMO LOCAL',['Continuo','Rapido 120','Preciso 2000',eN])
   if bR is ab or bR==3:return
  af=aK('TOL. RMS',.02,.001,.1)
  if af is ab:return
  bV=cv(B);gg=[a[0]for a in B[A]];lg=cS();O=0;P=[];bL()
  def dL(x):
   return[(s,x[3*i],x[3*i+1],x[3*i+2])for i,s in ar(gg)]
  def dR():
   cs('PAUSA',8,205,304,32)
  dR()
  def ex(x,h,V,b,e,c):
   nonlocal lg,I;M5.update();cP(1)
   if M5.Touch.getCount():
    p=M5.Touch.getTouchPointRaw(0)
    if p[1]>=205:
     while M5.Touch.getCount():M5.update();cP(10)
     cC('PAUSA',8,205,304,32);d=F('EN PAUSA',[gv,'Finalizar'])
     if d==1:return ac
     bL();dR()
   a=cS()
   if dT(a,lg)>140:
    B[A]=dL(x);I=('AG %d | E %.3g'%(b,e))if aZ else('%d E %.3g dE %.1g RMS %.2g'%(b,e,c,V));cb(ac);bE();lg=a
   return ad
  try:
   if aZ:x,h,V,by=fy(bV,H,ex,aj(Z),aj(ed),et/100,af)
   else:x,h,V,by=fF(bV,H,ex,(0,120,2000)[bR],0,af)
  except ae:B=bV;I='';raise
  B[A]=dL(x);B[bl]=gm;ax=bV;T=(bV[A],B[A][:],h,V,by);Y=ad;I='E %.3g > %.3g'%(h[0][1],h[-1][1]);ee()
 def fL():
  nonlocal Y,I;j=F(gz,['Local','Global (AG)','Bloquear/liberar','Liberar todos','Grafica','Inicial/final',aS])
  if j in(0,1):fM(j==1)
  elif j==2:
   if L is ab:raise aa('Selecciona un atomo')
   if L in H:H.remove(L)
   else:H.add(L)
   I='%d atomos bloqueados'%ai(H)
  elif j==3:H.clear();I=''
  elif j==4:ee()
  elif j==5:
   if T is ab:raise aa(gF)
   Y=not Y;B[A]=T[0 if Y else 1][:];B[bl]=gE if Y else gm;I='Inicial E %.3g'%T[2][0][1]if Y else 'Final E %.3g'%T[2][-1][1]
 def fE():
  nonlocal bv,bw;j=F('OPCIONES',['Datos','Derivados','H: '+('visibles' if bv else 'ocultos'),'Etiquetas: '+('ON' if bw else 'OFF'),'Reset vista','Salir','Energia'])
  if j==0:fp()
  elif j==1:fS()
  elif j==2:bv=not bv;cO()
  elif j==3:bw=not bw
  elif j==4:cO()
  elif j==5 and aG():return ac
  elif j==6:fL()
  return ad
 cO();bL()
 while ac:
  cL=ad;g=ab;cg=ab;S=ad;cz=ad;er=cS()
  while ac:
   M5.update()
   if M5.Touch.getCount():
    p=M5.Touch.getTouchPointRaw(0);x,y=p[0],p[1]
    if not cL:
     cL=ac
     if 205<=y<237 and 0<=x<318:
      k=x//53
      while M5.Touch.getCount():M5.update();cP(15)
      cC(dN[k],k*53+1,205,51,32)
      try:
       if k==0:fK()
       elif k==1:fq()
       elif k==2:fD()
       elif k==3:K=ap(.45,K/1.25)
       elif k==4:K=am(3.,K*1.25)
       elif fE():w=ab;gc.collect();return ac
      except ae as e:dV(e)
      bL();break
     if 0<=x<320 and aU<=y<bm:
      cg=(x,y);g=eK(x,y,80)
    elif g is not ab:
     if not S and(x-cg[0])**2+(y-cg[1])**2>=16:S=ac
     if S:
      dk=eK(x,y,80)
      if dk!=g:
       bU=fU(bU,g,dk);g=dk;cz=ac
     bT=cS()
     if cz and dT(bT,er)>=30:
      er=bT;cb(ac);cz=ad
   elif cL:
    if g is not ab:
     if S:cb()
     else:
      try:gi(*cg)
      except ae as e:dV(e);bL()
      cb();bE()
    cL=ad;g=ab;cg=ab;S=ad;cz=ad
   cP(5)
