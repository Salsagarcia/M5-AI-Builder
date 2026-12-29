# Reacciones V0.5 (source)
G='name'
L='atoms'
M='H'
N='Modelo global; no mecanismo.'
V='mol'
W='C'
X='right'
Z=' '
ab='O'
ae='left'
aw='mol_n'
ax='role'
aJ='T'
aK='bonds'
bg='Oxidacion'
bi='Reactivo'
bj='auto'
bu='family'
bv='ref'
bw='src'
bZ='.json'
ca='Adicion'
cb='Esterificacion'
cc='Hidrolisis'
cd='Valencias completas'
ce='dh'
cf='ds'
cg='extent'
ci='limit'
dj='Alqueno'
dk='C C C O'
dl='Manual'
dm='NIST'
dn='Reduccion'
do='Volver'
dp='catalyst'
dq='functional'
dr='note'
dt='solvent'
eA='Ecuacion global'
eB='Eliminacion'
eC='Equilibrio'
eD='Guardada'
eE='Inorganica'
eF='NASA7'
eG='Ver 3D'
eH='components'
eI='conditions'
eJ='conversion'
eK='reaction'
eL='thermo'
eM='unused'
eN='Abrir Mol 3D'
eO='Accept-Encoding'
eP='Alcohol'
eQ='B  VOLVER'
eR='Balance incorrecto'
eS='Biblioteca SD'
eT='Cantidad mol'
eU='Carbonilo'
eV='Catalizador: '
eW='Combustion'
eX='Condiciones'
eY='Depende del medio'
eZ='Disolvente: '
fa='Equilibrio acuoso; especiacion no modelada'
fb='Grupo funcional'
fc='Guardar SD'
fd='MOLECULAS'
fe='MolecularFormula'
ff='No definido'
fg='PRODUCTOS'
fh='PubChem'
fi='REACTIVOS'
fj='Regla local'
fk='Respuesta grande'
fl='Sin cambios'
fm='T: %.4g K'
fn='Validez estructural'
fo='Viabilidad'
fp='abrir.json'
fq='dH0: %.4g kJ/mol'
fr='dS0: %.4g J/(mol K)'
ft='identity'
fu='pH: %.4g'
fv='thermo5_'
import M5,os,json,time,math,gc;ar='/sd/M5Chem';ck=40;bx={M:1,W:4,'N':3,ab:2,'F':1,'Cl':1,'Br':1,'I':1,'S':2,'P':3,'B':3,'Si':4};cj={M:0xf0f0f0,W:0x8795a3,'N':0x5577ff,ab:0xff4747,'S':0xffd047,'Cl':0x52d678,'F':0x84d450};BG=0x172333
def ed():
 import core_payload
 if not core_payload.mount_sd():raise ValueError('Monta SD en Builder')
 try:os.mkdir(ar)
 except OSError:pass
def aR(n,a,b):return{G:str(n)[:32],L:a,aK:b}
def ah(m):
 if not isinstance(m,dict):raise ValueError('Modelo invalido')
 a=m[L];b=m[aK]
 if not 1<=len(a)<=ck or len(b)>100:raise ValueError('Limite: 40 atomos/100 enlaces')
 v=[[]for _ in a];c=set()
 for s,x,y,z in a:
  if s not in bx or not all(-1000<=q<=1000 for q in(x,y,z)):raise ValueError('Atomo no admitido')
 for i,j,o in b:
  if type(i)!=int or type(j)!=int or not 0<=i<len(a)or not 0<=j<len(a)or i==j or o not in(1,2,3,4):raise ValueError('Enlace invalido')
  p=(min(i,j),max(i,j))
  if p in c:raise ValueError('Enlace duplicado')
  c.add(p);v[i].append((j,o));v[j].append((i,o))
 return v
def ao(m):
 v=ah(m);S=0
 for i,a in enumerate(m[L]):
  x=sum(1.5 if o==4 else o for j,o in v[i]);b=bx[a[0]]
  if x>b+.001:return 'Valencia excedida '+a[0]+str(i+1)
  if abs(x-b)>.001:S+=1
 return cd if not S else 'Valencia incompleta: '+str(S)
def aO(m):
 d={}
 for a in m[L]:d[a[0]]=d.get(a[0],0)+1
 return d
def af(m):
 d=aO(m);a=sorted(d)
 if W in d:a=[W]+([M]if M in d else[])+[x for x in a if x not in(W,M)]
 return ''.join(k+(str(d[k])if d[k]>1 else '')for k in a)
def bQ(U):
 with open(ar+'/'+U)as f:s=f.read(24001)
 if len(s)>24000:raise ValueError('Archivo grande')
 return json.loads(s)
def bf(U,c):
 b=ar+'/'+U+'.tmp';a=ar+'/'+U
 with open(b,'w')as f:json.dump(c,f)
 if U==fp or U.startswith(fv):
  try:os.remove(a)
  except OSError:pass
 os.rename(b,a)
 if hasattr(os,'sync'):os.sync()
def bI(a):
 b=os.listdir(ar);i=1
 while a+str(i)+bZ in b:i+=1
 return a+str(i)+bZ
def bt(m):
 ah(m);U=bI('m');bf(U,m);return U
def es():
 C=[]
 for f in sorted(os.listdir(ar)):
  if f.startswith('m')and f.endswith(bZ)and f[1:-5].isdigit():
   try:
    m=bQ(f);ah(m);C.append(m)
   except Exception:pass
 return C
Y=[
('Agua',ab,[]),('Dioxido de carbono','O C O',[(0,1,2),(1,2,2)]),
('Acido carbonico','O C O O',[(0,1,1),(1,2,2),(1,3,1)]),
('Hidrogeno','H H',[(0,1,1)]),('Eteno','C C',[(0,1,2)]),('Etano','C C',[(0,1,1)]),
('Etanol','C C O',[(0,1,1),(1,2,1)]),('Acido acetico','C C O O',[(0,1,1),(1,2,2),(1,3,1)]),
('Acetato de etilo','C C O O C C',[(0,1,1),(1,2,2),(1,3,1),(3,4,1),(4,5,1)]),
('Metanol','C O',[(0,1,1)]),('Acetato de metilo','C C O O C',[(0,1,1),(1,2,2),(1,3,1),(3,4,1)]),
('Oxigeno','O O',[(0,1,2)]),
('Metano',W,[]),('Metanal','C O',[(0,1,2)]),
('Acido formico','C O O',[(0,1,2),(0,2,1)]),
('Etanal','C C O',[(0,1,1),(1,2,2)]),
('Propeno','C C C',[(0,1,2),(1,2,1)]),
('Propano','C C C',[(0,1,1),(1,2,1)]),
('Propan-2-ol',dk,[(0,1,1),(1,2,1),(1,3,1)]),
('Propanona',dk,[(0,1,1),(1,2,1),(1,3,2)]),
('Propan-1-ol',dk,[(0,1,1),(1,2,1),(2,3,1)]),
('Propanal',dk,[(0,1,1),(1,2,1),(2,3,2)]),
('Acido propanoico','C C C O O',[(0,1,1),(1,2,1),(2,3,2),(2,4,1)]),
('Formiato de metilo','C O O C',[(0,1,2),(0,2,1),(2,3,1)]),
('Formiato de etilo','C O O C C',[(0,1,2),(0,2,1),(2,3,1),(3,4,1)])]
def aE(k):
 n,l,b=Y[k];c=l.split();b=b[:];a=[]
 for i,s in enumerate(c):a.append((s,1.35*i,.35*(i%2),0.))
 if k==1:a=[(ab,-1.16,0,0),(W,0,0,0),(ab,1.16,0,0)]
 if k==3:a=[(M,-.37,0,0),(M,.37,0,0)]
 if k==11:a=[(ab,-.60,0,0),(ab,.60,0,0)]
 d=[(.33,.94,0),(.33,-.47,.81),(.33,-.47,-.81),(-1,0,0)]
 for i,s in enumerate(c):
  if s==M:continue
  e=int(bx[s]-sum(o for x,y,o in b if i in(x,y)))
  for j in range(e):
   _,x,y,z=a[i];f,g,h=d[(j+i)%4];b.append((i,len(a),1));a.append((M,x+f,y+g,z+h))
 if k==0:a=[(ab,0,0,0),(M,.758,.586,0),(M,-.758,.586,0)]
 return aR(n,a,b)
def aH(a,b):
 if aO(a)!=aO(b):return False
 c=ah(a);g=ah(b)
 def cW(m,v,i):
  return(m[L][i][0],tuple(sorted((m[L][j][0],o)for j,o in v[i])))
 q=[cW(a,c,i)for i in range(len(c))];r=[cW(b,g,i)for i in range(len(g))];d=[[j for j,s in enumerate(r)if s==x]for x in q]
 if any(not x for x in d):return False
 h=sorted(range(len(c)),key=lambda i:len(d[i]));f={};e=set();l=[0];n=[dict(v)for v in c];p=[dict(v)for v in g]
 def de(k):
  if k==len(h):return True
  i=h[k]
  for j in d[i]:
   l[0]+=1
   if l[0]>10000:raise ValueError('Limite de identidad')
   if j in e or any(n[i].get(x,0)!=p[j].get(y,0)for x,y in f.items()):continue
   f[i]=j;e.add(j)
   if de(k+1):return True
   e.remove(j);del f[i]
  return False
 return de(0)
aM=[
('Hidratacion eteno',ca,[(4,1),(0,1)],[(6,1)],N),
('Hidrogenacion eteno',ca,[(4,1),(3,1)],[(5,1)],N),
('Esterificacion etilo',cb,[(7,1),(6,1)],[(8,1),(0,1)],'Equilibrio; conversion teorica'),
('Hidrolisis ester etilo',cc,[(8,1),(0,1)],[(7,1),(6,1)],N),
('Esterificacion metilo',cb,[(7,1),(9,1)],[(10,1),(0,1)],eC),
('Hidrolisis ester metilo',cc,[(10,1),(0,1)],[(7,1),(9,1)],N),
('Hidratacion CO2',eE,[(1,1),(0,1)],[(2,1)],fa),
('Deshidratacion carbonico',eE,[(2,1)],[(1,1),(0,1)],fa),
('Formacion de agua',eE,[(3,2),(11,1)],[(0,2)],N),
('Deshidratacion etanol',eB,[(6,1)],[(4,1),(0,1)],N),
('Hidratacion propeno',ca,[(16,1),(0,1)],[(18,1)],N),
('Hidrogenacion propeno',ca,[(16,1),(3,1)],[(17,1)],N),
('Deshidratacion propan-2-ol',eB,[(18,1)],[(16,1),(0,1)],eY),
('Deshidratacion propan-1-ol',eB,[(20,1)],[(16,1),(0,1)],eY),
('Oxidacion metanol',bg,[(9,2),(11,1)],[(13,2),(0,2)],N),
('Oxidacion etanol',bg,[(6,2),(11,1)],[(15,2),(0,2)],N),
('Oxidacion etanal',bg,[(15,2),(11,1)],[(7,2)],eA),
('Oxidacion metanal',bg,[(13,2),(11,1)],[(14,2)],eA),
('Oxidacion propan-2-ol',bg,[(18,2),(11,1)],[(19,2),(0,2)],N),
('Oxidacion propan-1-ol',bg,[(20,2),(11,1)],[(21,2),(0,2)],N),
('Oxidacion propanal',bg,[(21,2),(11,1)],[(22,2)],eA),
('Reduccion etanal',dn,[(15,1),(3,1)],[(6,1)],N),
('Reduccion propanona',dn,[(19,1),(3,1)],[(18,1)],N),
('Reduccion propanal',dn,[(21,1),(3,1)],[(20,1)],N),
('Esterificacion formiato metilo',cb,[(14,1),(9,1)],[(23,1),(0,1)],eC),
('Hidrolisis formiato metilo',cc,[(23,1),(0,1)],[(14,1),(9,1)],N),
('Esterificacion formiato etilo',cb,[(14,1),(6,1)],[(24,1),(0,1)],eC),
('Hidrolisis formiato etilo',cc,[(24,1),(0,1)],[(14,1),(6,1)],N),
('Combustion metano',eW,[(12,1),(11,2)],[(1,1),(0,2)],N),
('Combustion etanol',eW,[(6,1),(11,3)],[(1,2),(0,3)],N)]
def ap(O):
 d={}
 for m,c in O:
  for x,n in aO(m).items():d[x]=d.get(x,0)+n*c
 return d
def bS(r):
 I=[(aE(i),c)for i,c in r[2]];a=[(aE(i),c)for i,c in r[3]]
 if ap(I)!=ap(a):raise ValueError('Regla no balanceada')
 return I,a
def aQ(m):
 for i in range(len(Y)):
  if aH(m,aE(i)):return i
 return None
def cB(C):
 c={};a={}
 for b in C:
  if b[ax]!=bi:continue
  m=b[V]
  if ao(m)!=cd:continue
  i=aQ(m)
  if i is not None:
   c[i]=c.get(i,0)+b[aw]
   if i not in a:a[i]=m
 return c,a
def dC(C,P=None):
 a,e=cB(C);d=[]
 for r in aM:
  if P and r[1]!=P:continue
  if all(a.get(i,0)>0 for i,c in r[2]):
   b=min(a[i]/c for i,c in r[2]);l,p=bS(r);l=[(e[i],c)for i,c in r[2]];f=[Y[i][0]for i,c in r[2]if abs(a[i]/c-b)<1e-8];d.append({G:r[0],bu:r[1],ae:l,X:p,cg:b,ci:f,dr:r[4],eM:[Y[i][0]for i in a if i not in[k for k,c in r[2]]]})
 return d
def ec(C,P=None):
 a,_=cB(C);B=[]
 for r in aM:
  if P and r[1]!=P:continue
  S=[Y[i][0]for i,c in r[2]if not a.get(i,0)]
  if S and len(S)<len(r[2]):B.append((r,S))
 return B
dv={M:1.008,W:12.011,'N':14.007,ab:15.999,'F':18.998,'Cl':35.45,'Br':79.904,'I':126.904,'S':32.06,'P':30.974,'B':10.81,'Si':28.085}
def bq(m):
 return sum(dv[a[0]]for a in m[L])
def aC(O):
 B=[]
 for m,c in O:
  for i,(a,n)in enumerate(B):
   if aH(m,a):
    B[i]=(a,n+c);break
  else:B.append((m,c))
 return B
def aY(I,a):
 l=aC(I);r=aC(a);return len(l)==len(r)and all(any(c==d and aH(m,n)for n,d in r)for m,c in l)
def az(O):return ' + '.join((str(c)+Z if c!=1 else '')+af(m)for m,c in O)
def ex(T,e,f,a=None,A=None):
 if not 0<T<=5000:raise ValueError('Temperatura invalida')
 c=e-T*f/1000;d=-c*1000/(8.314462618*T*math.log(10));b=None
 if a is not None and A is not None:
  if a<0 or A<=0:raise ValueError('Ea/A invalidos')
  b=math.log10(A)-a*1000/(8.314462618*T*math.log(10))
 return c,d,b
def bC(O):
 a=[];b=[];e=0.
 for m,c in O:
  for _ in range(c):
   d=len(a);g=[q[1]for q in m[L]];f=min(g);h=max(g)
   for s,x,y,z in m[L]:a.append((s,x-f+e,y,z))
   b.extend((i+d,j+d,o)for i,j,o in m[aK]);e+=h-f+2.6
 m=aR('Conjunto',a,b);ah(m);return m
def cX(m):
 v=ah(m);I=set(range(len(v)));B=[]
 while I:
  e=min(I);a={e};c=[e]
  while c:
   for j,o in v[c.pop()]:
    if j not in a:a.add(j);c.append(j)
  I-=a;d=sorted(a);f={i:k for k,i in enumerate(d)};b=aR('Producto '+str(len(B)+1),[m[L][i]for i in d],[(f[i],f[j],o)for i,j,o in m[aK]if i in a and j in a]);k=aQ(b);b[G]=Y[k][0]if k is not None else 'Sin identificar '+af(b);B.append(b)
 return B
def dM(m,i,j,o):
 if i==j:raise ValueError('Atomos iguales')
 b=[(a,c,v)for a,c,v in m[aK]if{a,c}!={i,j}]
 if o:b.append((i,j,o))
 d=aR(m[G],m[L][:],b);e=ao(d)
 if e.startswith('Valencia excedida'):raise ValueError(e)
 return d
dw=('water','carbon%20dioxide','carbonic%20acid','hydrogen','ethene','ethane','ethanol','acetic%20acid','ethyl%20acetate','methanol','methyl%20acetate','oxygen','methane','formaldehyde','formic%20acid','acetaldehyde','propene','propane','isopropanol','acetone','1-propanol','propanal','propionic%20acid','methyl%20formate','ethyl%20formate')
def ek(m):
 import requests;k=None
 for i in range(len(Y)):
  if aH(m,aE(i)):k=i;break
 if k is None:raise ValueError('Usa identificacion en Mol 3D')
 c='https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/'+dw[k]+'/property/Title,MolecularFormula,MolecularWeight/JSON';a=None
 try:
  a=requests.get(c,timeout=12,headers={eO:ft})
  if a.status_code!=200:raise ValueError('PubChem HTTP '+str(a.status_code))
  D=bytearray()
  while True:
   b=a.raw.read(512)
   if not b:break
   D.extend(b)
   if len(D)>6000:raise ValueError(fk)
  C=json.loads(bytes(D).decode())['PropertyTable']['Properties']
  if not C or C[0][fe]!=af(m):raise ValueError('Formula no coincide')
  return C[0]
 finally:
  if a is not None:a.close()
  gc.collect()
def cE(m,b):
 import manager,builder_storage;bt(m);bf(fp,m);gc.collect();n='m5_moleculas_core2'
 if n in manager.listar():a=manager.ejecutar(n)
 elif n in builder_storage.sd_signed():a=builder_storage.ejecutar_sd(n)
 else:raise ValueError('Instala Mol 3D V0.5')
 if a is False:raise ValueError('No abre Mol 3D; en SD')
def be(m,l):
 F=M5.Lcd;c=m[L];A=m[aK];e=[sum(a[k]for a in c)/len(c)for k in(1,2,3)];t=max([math.sqrt(sum((a[k+1]-e[k])**2 for k in range(3)))for a in c]+[.6]);h=.4;g=.25;b=None;f=True;n=time.ticks_ms();l.screen(m[G][:31]);l.button('VOLVER',8,204,304,30)
 def dL():
  cy=math.cos(h);sy=math.sin(h);cp=math.cos(g);sp=math.sin(g);p=[]
  for s,x,y,z in c:
   x-=e[0];y-=e[1];z-=e[2];u=x*cy+z*sy;w=z*cy-x*sy;v=y*cp-w*sp;d=w*cp+y*sp;p.append((int(160+u*68/t),int(113-v*68/t),d))
  F.fillRect(0,30,320,165,BG)
  for i,j,o in A:
   x,y,_=p[i];u,v,_=p[j];F.drawLine(x,y,u,v,0xb0becb)
   if o>1:F.drawLine(x+2,y,u+2,v,0x829bad)
  for i in sorted(range(len(p)),key=lambda i:p[i][2]):
   x,y,d=p[i];s=c[i][0];r=4 if s==M else 8;F.fillCircle(x,y,r,cj.get(s,0xc0ad87))
 while M5.Touch.getCount():M5.update();time.sleep_ms(10)
 while True:
  M5.update()
  if M5.Touch.getCount():
   q=M5.Touch.getTouchPointRaw(0);x,y=q[0],q[1]
   if b is None and 204<=y<234:
    while M5.Touch.getCount():M5.update();time.sleep_ms(10)
    l.flash_button('VOLVER',8,204,304,30);return
   if b and y<195:
    h+=(x-b[0])*.012;g+=(y-b[1])*.012;f=True
   b=(x,y)
  else:b=None
  if f and time.ticks_diff(time.ticks_ms(),n)>=30:
   dL();f=False;n=time.ticks_ms()
  time.sleep_ms(5)
du=0xf0f5ff;bl=0x9eb3c8;ay=0x72d9f5;bk=0x7fdda6;aq=0xffcf77
def K(s,x,y,a=du):
 F=M5.Lcd;F.setTextSize(1);F.setTextColor(a,BG);F.drawString(str(s),x,y)
def ez(s,a=40):
 B=[]
 while len(s)>a:
  k=s.rfind(Z,0,a+1)
  if k<1:k=a
  B.append(s[:k]);s=s[k:].lstrip()
 B.append(s);return B
def at(b,Q):
 a=[]
 for s in Q:a.extend(ez(str(s)))
 return[(b,a[i:i+9])for i in range(0,max(1,len(a)),9)]
def ef():
 while M5.Touch.getCount():M5.update();time.sleep_ms(10)
 while True:
  M5.update()
  if M5.BtnA.wasPressed():return-1
  if M5.BtnB.wasPressed():return 0
  if M5.BtnC.wasPressed():return 1
  if M5.Touch.getCount():
   p=M5.Touch.getTouchPointRaw(0);x,y=p[0],p[1]
   while M5.Touch.getCount():M5.update();time.sleep_ms(10)
   if 204<=y<240:return-1 if x<80 else(1 if x>=240 else 0)
  time.sleep_ms(15)
def cQ(a,b):
 i=0;F=M5.Lcd
 while True:
  e,c=b[i];F.fillScreen(BG);K(e[:32],8,8,ay);K('%d/%d'%(i+1,len(b)),272,8,bl);F.drawLine(8,26,312,26,0x40556b)
  if callable(c):c()
  else:
   for j,s in enumerate(c):K(s,8,36+18*j)
  a.button('< A',8,204,65,30,0x315875 if i else 0x30445a);a.button(eQ,85,204,150,30);a.button('C >',247,204,65,30,0x315875 if i+1<len(b)else 0x30445a);d=ef()
  if not d:a.flash_button(eQ,85,204,150,30);return
  n=max(0,min(len(b)-1,i+d))
  if n!=i:
   if d<0:a.flash_button('< A',8,204,65,30)
   else:a.flash_button('C >',247,204,65,30)
   i=n
def dA(r,C,b):
 B=[]
 def cA(m,q,k):
  for a,v in B:
   if aH(a,m):v[k]+=q;return
  v=[0.,0.,0.];v[k]=q;B.append((m,v))
 for x in C:
  if x[ax]==bi:cA(x[V],x[aw],0)
 for k,key in((1,ae),(2,X)):
  for m,c in r[key]:cA(m,c*r[cg]*b,k)
 return[(m,(v[0],v[1],v[2],max(0.,v[0]-v[1]+v[2])))for m,v in B]
def ev(D,f,a=False):
 F=M5.Lcd;
 for i,t in enumerate(('Inicio','Consume','Produce','Final')):K(t,8+i*78,33,bl)
 for i,(m,v)in enumerate(D):
  y=53+i*45;K(m[G][:31],8,y,ay)
  for j,q in enumerate(v):K('%.4g'%(q*(bq(m)if a else 1)),8+j*78,y+18)
  F.drawLine(8,y+34,312,y+34,0x40556b)
 K('Conversion %.1f%%'%(f*100),8,189,aq)
def et(m,x,y):
 F=M5.Lcd;e=m[L];c=[(a[1]+.3*a[3],a[2]+.3*a[3])for a in e];k=min(a[0]for a in c);g=max(a[0]for a in c);l=min(a[1]for a in c);h=max(a[1]for a in c);z=min(88/max(.5,g-k),22/max(.5,h-l));d=[(int(x+(u-(k+g)/2)*z),int(y-(v-(l+h)/2)*z))for u,v in c]
 for i,j,o in m[aK]:
  u,v=d[i];a,b=d[j];F.drawLine(u,v,a,b,0xaabbd0)
  if o>1:F.drawLine(u,v+2,a,b+2,0xaabbd0)
 for i,(u,v)in enumerate(d):
  f=e[i][0];F.fillCircle(u,v,2 if f==M else 4,cj.get(f,aq))
def dI(r):
 F=M5.Lcd;K(fi,9,34,ay);K(fg,190,34,bk);l=r[ae];p=r[X]
 for a,x,c in((l,8,ay),(p,185,bk)):
  for i,(m,n)in enumerate(a[:2]):
   y=52+i*65;K((str(n)+Z if n!=1 else '')+af(m),x,y,c);K(m[G][:18],x,y+14,bl);et(m,x+60,y+44)
  if len(a)>2:K('Mas en ecuacion',x,176,aq)
 F.drawLine(140,106,177,106,aq);F.drawLine(169,99,177,106,aq);F.drawLine(169,113,177,106,aq);K('Balance OK' if ap(l)==ap(p)else eR,8,187,bk)
def dO(b):
 F=M5.Lcd;K('Gibbs estandar relativo',8,35);K('dG0 = %.4g kJ/mol'%b,8,55,ay);a=115 if b>=0 else 89;c=89 if b>0 else(141 if b<0 else a);F.drawLine(25,a,125,a,ay);F.drawLine(195,c,295,c,bk);F.drawLine(125,a,195,c,bl);K('Reactivos',25,a+8);K('Productos',195,c+8);K('Niveles, no mecanismo',8,187,aq)
def ep(r,C,H):
 f=r.get(eJ,1.);D=dA(r,C,f);e=[(r[G],lambda:dI(r))];e+=at('Ecuacion',[az(r[ae]),'=> '+az(r[X]),r[dr],'Reactivo limitante: '+', '.join(r[ci]),'No es rendimiento real'])
 for h in(False,True):
  for i in range(0,len(D),3):
   l=D[i:i+3];e.append(('Balance (g)' if h else 'Balance (mol)',lambda l=l,h=h:ev(l,f,h)))
 g=[sum(v[j]*bq(m)for m,v in D)for j in range(4)];e+=at('Balance de masa',['Inicial: %.5g g'%g[0],'Consumida: %.5g g'%g[1],'Producida: %.5g g'%g[2],'Final total: %.5g g'%g[3],'Sobrante reactivos: %.5g g'%(g[0]-g[1]),'Diferencia balance: %.4g g'%(g[3]-g[0]),'Excluye catalizador/disolvente.']);e+=at(eX,['Temperatura: %.4g K'%H[aJ],'Presion: %.4g bar'%H['P'],fu%H['pH'],eZ+H[dt],eV+H[dp],'Registradas; sin modelo de efecto P/pH.']);d=r.get(eL,{});a,b,s,A=[d.get(k)for k in(ce,cf,'ea','A')];q=a is None and b is None and bool(r.get(bj))
 if q:a,b=cm(r,H[aJ])
 Q=[fm%H[aJ]]
 if q:
  Q+=['Gas ideal; referencia 1 bar.','NIST 298 K; aprox. 250-350 K.','NASA7: polinomios segun temperatura.']
  if a is not None and b is None:Q+=[fq%a,'dS0 ausente: sin dG0 ni K.']
  if b is not None and a is None:Q+=[fr%b,'dH0 ausente: sin dG0 ni K.']
 if a is not None and b is not None:
  t,w,u=ex(H[aJ],a,b,s,A);Q+=[fq%a,fr%b,'dG0: %.4g kJ/mol'%t,'log10 K: %.4g'%w]
  if u is not None:Q+=['log10 k: %.4g'%u]
  Q+=['Datos publicos.' if q else 'Datos usuario; dH/dS constantes.']
 else:Q+=['Faltan datos.','Busca datos o edita.']
 if s is not None:Q+=['Ea: %.4g kJ/mol'%s]
 if A is not None:Q+=['Factor A: %.4g'%A]
 e+=at('Energia y cinetica',Q)
 if a is not None and b is not None:e.append(('Diagrama energia',lambda:dO(t)))
 if r.get(bj):
  o=[]
  for n,c,x,p in r[bj]:
   o.append(n+': '+(p[bw]+Z+p[G]if p else 'sin datos'))
   if p:o.append(' / '.join(p[bv])if isinstance(p[bv],list)else p[bv])
  e+=at('Fuentes energia',o)
 e+=at(fo,[(fb if r.get(dq)else fj)if r[bu]!=dl else fn,'Viabilidad no demostrada.','Sin rendimiento ni selectividad.','Conversion introducida: %.1f%%'%(100*f)]);return e
def cz(m):
 a=m[L];v=ah(m);B=[]
 def nb(i,s,o=1):return[j for j,b in v[i]if b==o and a[j][0]==s]
 for i,(s,*_)in enumerate(a):
  if s==W:
   d=nb(i,ab,2)
   if d:
    if nb(i,W)or nb(i,M):
     for o in nb(i,ab):
      for h in nb(o,M):B.append(('Acido',i,o,h))
      for c in nb(o,W):
       if c!=i:B.append(('Ester',i,o,c))
    if all(a[j][0]in(W,M)for j,b in v[i]if j!=d[0]):
     B.append((eU,i,d[0]))
   for j in nb(i,W,2):
    if j>i:B.append((dj,i,j))
  elif s==ab:
   for c in nb(i,W):
    if all(b==1 for j,b in v[c]):
     for h in nb(i,M):B.append((eP,i,c,h))
 return B
def ey(I,e,c):
 m=bC(I);a=m[L];b=m[aK];d={tuple(sorted(q))for q in e};b=[(i,j,o)for i,j,o in b if tuple(sorted((i,j)))not in d];b+=c;m=aR('Transformacion',a,b)
 if ao(m)!=cd:raise ValueError('Valencia no valida')
 p=aC([(q,1)for q in cX(m)])
 if ap(I)!=ap(p)or aY(I,p):raise ValueError('Sin balance o cambios')
 return p
def cx(C,P=None):
 w=aC([(r[V],r[aw])for r in C if r[ax]==bi and ao(r[V])==cd]);D=[(m,q,cz(m),aQ(m))for m,q in w];B=[]
 def bF(U,d,a,b,g,e):
  if P and P!=d:return
  if len(B)>=8:return
  I=[(a[0],1),(b[0],1)]
  if a is b:return
  if len(a[0][L])+len(b[0][L])>ck:return
  try:p=ey(I,g,e)
  except ValueError:return
  if any(aY(I,r[ae])and aY(p,r[X])for r in B):return
  c=min(a[1],b[1]);f=[z[0][G]for z in(a,b)if abs(z[1]-c)<1e-8];B.append({G:U,bu:d,ae:I,X:p,cg:c,ci:f,dr:'Grupo funcional; geometria inicial. Viabilidad no demostrada.',eM:[],dq:True})
 for a in D:
  n=len(a[0][L])
  for b in D:
   if a is b:continue
   for g in a[2]:
    k=g[0]
    if k=='Acido':
     _,c,o,h=g
     for l in b[2]:
      if l[0]==eP:
       _,e,v,d=l;e+=n;d+=n;bF('Esterificacion funcional',cb,a,b,[(c,o),(e,d)],[(c,e,1),(o,d,1)])
    elif k=='Ester' and b[3]==0:
     _,c,o,v=g;f=b[0][L];u=next(i+n for i,t in enumerate(f)if t[0]==ab);s=next(i+n for i,t in enumerate(f)if t[0]==M);bF('Hidrolisis funcional',cc,a,b,[(c,o),(u,s)],[(c,u,1),(o,s,1)])
    elif k in(dj,eU)and b[3]==3:
     _,i,j=g;bF('Hidrogenacion C=C' if k==dj else 'Reduccion carbonilo',ca if k==dj else dn,a,b,[(i,j),(n,n+1)],[(i,j,1),(i,n,1),(j,n+1,1)])
 return B
aL=('7732185','124389','463790','1333740','74851','74840','64175','64197','141786','67561','79209','7782447','74828','50000','64186','75070','115071','74986','67630','67641','71238','123386','79094','107313','109944');bm=('H2O','CO2','','H2','C2H4','C2H6','C2H5OH','CH3COOH','','CH3OH','','O2','CH4','HCHO,formaldehy','','CH3CHO,ethanal','C3H6,propylene','C3H8','C3H8O,2propanol','','C3H8O,1propanol','','','','');cl='https://raw.githubusercontent.com/Cantera/cantera/v3.1.0/data/nasa_gas.yaml'
def cJ(k):return 'https://webbook.nist.gov/cgi/cbook.cgi?ID=C'+aL[k]+'&Units=SI&Mask=1'
def cr(a,c):
 import requests;r=requests.get(a,timeout=12,headers={eO:ft})
 try:
  if r.status_code!=200:raise ValueError('HTTP '+str(r.status_code))
  n=0
  while True:
   b=r.raw.read(1024)
   if not b:break
   n+=len(b)
   if n>c:raise ValueError(fk)
   yield b
 finally:r.close()
def dW(c):
 E=b''
 for b in c:
  E+=b
  while b'\n' in E:
   a,E=E.split(b'\n',1);yield a.decode()
  if len(E)>4096:raise ValueError('Linea grande')
 if E:yield E.decode()
def cG(e,k):
 d=[];c=[];g={};E='';f=''
 if 'model: NASA7' not in e:return None
 for h in e.split('\n'):
  s=h.strip()
  if s.startswith('composition:'):
   for z in s[s.find('{')+1:s.find('}')].split(','):
    a,b=z.split(':');g[a.strip()]=int(b.strip())
  elif s.startswith('temperature-ranges:'):d=json.loads(s[s.find('['):])
  elif s.startswith('note:'):f=s[5:].strip()[:80]
  elif s.startswith('- [')or E:
   E+=(s[2:]if not E else s)
   if ']' in E:c.append(json.loads(E));E=''
 if g!=aO(aE(k))or len(d)!=len(c)+1 or not c or any(len(p)!=7 for p in c):return None
 return{bw:eF,G:bm[k],'url':cl,'ranges':d,'poly':c,bv:f}
def ee(e,d):
 c={bm[k]:k for k in d if bm[k]};B={};k=None;a=''
 for b in dW(e):
  if b.startswith('- name:'):
   if k is not None:
    p=cG(a,k)
    if p:B[k]=p
   if len(B)==len(c):return B
   k=c.get(b[7:].strip());a=''
  elif k is not None:
   a+=b+'\n'
   if len(a)>4096:raise ValueError('Registro grande')
 if k is not None:
  p=cG(a,k)
  if p:B[k]=p
 return B
def dF(s):
 B='';d=False
 for c in s:
  if c=='<':d=True
  elif c=='>':d=False
  elif not d:B+=c
 for a,b in(('&minus;','-'),('−','-'),('&nbsp;',Z),('&#160;',Z),('&Delta;',''),('&deg;',''),('&plusmn;',Z),('±',Z),('&#176;',''),('&#8722;','-')):
  B=B.replace(a,b)
 return B.strip()
def eg(f):
 E=b''
 for g in f:
  E+=g
  while True:
   a=E.find(b'<tr')
   if a<0:E=E[-8:];break
   c=E.find(b'</tr>',a)
   if c<0:E=E[a:];break
   e=E[a:c].decode();E=E[c+5:];d=[]
   for b in e.replace('<th','<td').replace('</th>','</td>').split('<td')[1:]:
    d.append(dF(b[b.find('>')+1:b.find('</td>')]))
   yield d
  if len(E)>12000:raise ValueError('Tabla grande')
def eh(d,k):
 p={bw:dm,G:aL[k],'url':cJ(k),'h':None,'s':None,bv:[]}
 for c in eg(d):
  if len(c)<3:continue
  a=''.join(x.lower()for x in c[0]if x in 'fFhHsSgGaA');b=c[2].lower().replace(Z,'');key='h' if a=='fhgas' and b=='kj/mol' else('s' if a=='sgas' and b in('j/mol*k','j/mol·k','j/(mol*k)','j/mol/k')else None)
  if key and p[key]is None:
   try:v=float(c[1].split()[0])
   except(ValueError,IndexError):continue
   if abs(v)>100000:continue
   p[key]=v;p[bv].append((c[4]if len(c)>4 else '')[:80])
 return p if p['h']is not None or p['s']is not None else None
def co(k):return fv+aL[k]+bZ
def dB(k):
 try:
  p=bQ(co(k))
  if p.get(bw)in(dm,eF)and p.get('id')==aL[k]:return p
 except Exception:pass
def eq(k,p):
 p['id']=aL[k];p['phase']='gas';bf(co(k),p)
def db(r,h=False,b=None):
 d=set()
 for m,c in r[ae]+r[X]:
  k=aQ(m)
  if k is not None:d.add(k)
 D={k:dB(k)for k in d};S=[k for k in d if not D[k]or(D[k][bw]==dm and(D[k]['h']is None or D[k]['s']is None))];a=[]
 if h and S:
  for k in S:
   if b:b(Y[k][0])
   try:
    p=eh(cr(cJ(k),220000),k)
    if p:D[k]=p
   except Exception:a.append(Y[k][0])
   gc.collect()
  e=[k for k in S if bm[k]and(not D[k]or D[k].get('h')is None or D[k].get('s')is None)]
  if e:
   try:
    if b:b('NASA7 (complemento)')
    g=ee(cr(cl,350000),e)
    for k,p in g.items():D[k]=p
   except Exception:a.append(eF)
  for k in S:
   if D[k]:
    try:eq(k,D[k])
    except Exception:a.append('SD '+Y[k][0])
 r[bj]=[(m[G],c,f,D.get(aQ(m)))for f,O in((-1,r[ae]),(1,r[X]))for m,c in O];return a
def eu(p,T):
 if not p:return None,None
 if p[bw]==dm:return(p.get('h'),p.get('s'))if 250<=T<=350 else(None,None)
 x=p['ranges']
 if not x[0]<=T<=x[-1]:return None,None
 a=p['poly'][0 if len(x)==2 or T<=x[1]else 1];R=8.314462618;h=R*T*(a[0]+a[1]*T/2+a[2]*T**2/3+a[3]*T**3/4+a[4]*T**4/5+a[5]/T)/1000;s=R*(a[0]*math.log(T)+a[1]*T+a[2]*T**2/2+a[3]*T**3/3+a[4]*T**4/4+a[6]+math.log(101325/100000));return h,s
def cm(r,T):
 D=r.get(bj,[]);h=s=0.;e=f=bool(D)
 for n,c,d,p in D:
  a,b=eu(p,T)
  if a is None:e=False
  else:h+=d*c*a
  if b is None:f=False
  else:s+=d*c*b
 return h if e else None,s if f else None
def ejecutar():
 import wifi_v15 as ui;ed();C=[];H={aJ:298.15,'P':1.,'pH':7.,dt:ff,dp:ff}
 def J(t,*Q):cQ(ui,at(t,Q))
 def aT(a,c,b):
  s=ui.keyboard(a,False)
  if s is None or s=='':return None
  x=float(s.replace(',','.'))
  if not c<=x<=b:raise ValueError('Valor fuera de rango')
  return x
 def er():
  j=ui.choose('ORIGEN',[eS,'Modelos locales',do])
  if j==0:
   a=es()
   if not a:raise ValueError('Guarda en Mol 3D V0.5')
  elif j==1:
   k=ui.choose(fd,[t[0]for t in Y]);return None if k is None else aE(k)
  else:return None
  k=ui.choose(fd,[m[G]+Z+af(m)for m in a]);return None if k is None else a[k]
 def aN():
  m=er()
  if m is None:return
  a=[bi,'Catalizador','Disolvente'];j=ui.choose('FUNCION',a)
  if j is None:return
  x=aT(eT,.000001,1000000)
  if x is None:return
  if len(C)>=8:raise ValueError('Maximo 8 componentes')
  C.append({V:m,ax:a[j],aw:x})
 def cT(m):
  ui.screen('Consultando PubChem...');p=ek(m);J('PUBCHEM | REFERENCIA',str(p.get('Title','')),'CID '+str(p.get('CID','')),'Formula '+p[fe],'Masa '+str(p.get('MolecularWeight',''))+' g/mol','No predice reaccion')
 def dU(m,r=None):
  while True:
   a=[eG,eN,fc,fh]
   if r is not None:a.append(fo)
   a.append('Ficha molecular');a.append(do);p=ui.choose(m[G],a)
   if p is None or p==len(a)-1:return
   if p==0:be(m,ui)
   elif p==1:cE(m,ui)
   elif p==2:bt(m);J(eD,af(m))
   elif p==3:cT(m)
   elif p==4 and r is not None:J('VIABILIDAD',(fb if r.get(dq)else fj)if r[bu]!=dl else fn,'Rendimiento real: sin datos','Selectividad: sin datos','Limitante: '+','.join(r[ci]))
   elif p==len(a)-2:J('FICHA',m[G],af(m),'Masa molar %.3f g/mol'%bq(m),ao(m),'Grupos: '+', '.join(sorted(set(g[0]for g in cz(m)))))
 def dH():
  while True:
   k=ui.choose('COMPONENTES',['Anadir componente']+[r[ax][:3]+Z+r[V][G]for r in C])
   if k is None:return
   if k==0:aN();continue
   r=C[k-1];m=r[V];J('COMPONENTE',m[G],af(m),r[ax],'Cantidad %.4g mol'%r[aw],'Masa %.4g g'%(r[aw]*bq(m)));j=ui.choose(r[V][G],[eG,eN,eT,'Quitar',fc,fh,do])
   if j==0:be(r[V],ui)
   elif j==1:cE(r[V],ui)
   elif j==2:
    x=aT('Nueva cantidad mol',.000001,1000000)
    if x is not None:r[aw]=x
   elif j==3:C.pop(k-1)
   elif j==4:bt(r[V]);J(eD,eS)
   elif j==5:cT(r[V])
 def ct():
  a=[aJ,'P','pH',dt,dp]
  while True:
   J('CONDICIONES',fm%H[aJ],'P: %.4g bar'%H['P'],fu%H['pH'],eZ+H[dt],eV+H[dp]);k=ui.choose('EDITAR CONDICIONES',['Cambiar temperatura','Cambiar presion','Cambiar pH','Cambiar disolvente','Cambiar catalizador'])
   if k is None:return
   if k<3:
    x=aT(a[k],(1,.00001,0)[k],(5000,10000,14)[k])
    if x is not None:H[a[k]]=x
   else:
    x=ui.keyboard(a[k],False)
    if x:H[a[k]]=x
 def dN(r):
  d=r.setdefault(eL,{})
  for k in(ce,cf,'ea','A'):d.setdefault(k,None)
  while True:
   J('DATOS DE ENERGIA','dH0 kJ/mol: '+str(d[ce]),'dS0 J/(mol K): '+str(d[cf]),'Ea kJ/mol: '+str(d['ea']),'A: '+str(d['A']),'Datos de usuario.');p=ui.choose('EDITAR ENERGIA',['Introducir dH','Introducir dS','Introducir Ea','Introducir A'])
   if p is None:return
   k=(ce,cf,'ea','A')[p];x=aT(k,1e-20 if p==3 else(0 if p==2 else-1e8),1e12)
   if x is not None:d[k]=x
 def bD(r):
  def aF():cQ(ui,ep(r,C,H))
  if not r.get(bj):db(r)
  aF()
  while True:
   n=ui.choose('ACCIONES DE REACCION',['Resultados','Abrir productos','Abrir reactivos','Cambiar conversion','Editar energia','Etapas 3D','Guardar reaccion','Encadenar producto','Editar condiciones','Buscar termodinamica'])
   if n is None:return
   if n==0:aF()
   elif n in(1,2):
    O=r[X if n==1 else ae];k=ui.choose(fg if n==1 else fi,[m[G]for m,c in O])
    if k is not None:dU(O[k][0],r if n==1 else None)
   elif n==3:
    f=aT('Conversion supuesta % (0-100)',0,100)
    if f is not None:r[eJ]=f/100;aF()
   elif n==4:dN(r);aF()
   elif n==5:
    j=ui.choose('ETAPAS (NO MECANISMO)',['Reactivos iniciales','Productos finales'])
    if j is not None:be(bC(r[ae]if j==0 else r[X]),ui)
   elif n==6:
    bf(bI('r'),{eK:r,eI:H,eH:C});J(eD,'Historial microSD')
   elif n==7:
    j=ui.choose('ENCADENAR',[m[G]for m,c in r[X]])
    if j is not None:
     m,c=r[X][j];q=r[cg]*c*r.get(eJ,1.)
     if q<=0:J('Sin producto','Conversion cero');continue
     if ui.choose('Nueva etapa?',['Cancelar','Usar como reactivo'])==1:
      bt(m);bf(bI('r'),{eK:r,eI:H,eH:C});C[:]=[{V:m,ax:bi,aw:q}];return
   elif n==8:ct();aF()
   elif n==9:
    aA=db(r,True,lambda U:ui.screen('Buscando: '+U[:27]))
    if all(v is not None for v in cm(r,H[aJ])):
     d=r.setdefault(eL,{});d[ce]=None;d[cf]=None
    J('DATOS TERMODINAMICOS','Cache microSD: '+str(sum(1 for n,c,ag,p in r[bj]if p))+' registros','Gas; sin rendimiento','Incidencias: '+(', '.join(aA)or 'ninguna'));aF()
 def bN(d=False,bygroup=False):
  P=None
  if d:
   c=sorted(set(r[1]for r in aM));k=ui.choose('TIPO DE REACCION',c)
   if k is None:return
   P=c[k]
  a=cx(C,P)if bygroup else dC(C,P)
  if not a and not bygroup:a=cx(C,P)
  if not a:
   b=[]if bygroup else ec(C,P)
   if b:
    k=ui.choose('FALTAN REACTIVOS',[x[0][0]for x in b])
    if k is not None:
     r,S=b[k];l,p=bS(r);J('REACTIVOS NECESARIOS',az(l)+' => '+az(p),*['Falta '+x for x in S])
   else:J('Sin regla local','No implica imposibilidad','Usa catalogo o manual')
   return
  k=ui.choose('CANDIDATAS',[r[G]+(' | grupo' if r.get(dq)else ' | regla')for r in a])
  if k is not None:bD(a[k])
 def dY():
  O=[(r[V],1)for r in C if r[ax]==bi]
  if not O:raise ValueError('Anade reactivos')
  d=bC(O);m=d;b=[d]
  while True:
   j=ui.choose('EDICION MANUAL',['Consultar valencias',eG,'Cambiar enlace','Restaurar','Validar productos',do,'Visor pasos manuales'])
   if j is None or j==5:return
   if j==0:J('VALIDACION',ao(m),af(m))
   elif j==1:be(m,ui)
   elif j==2:
    f=[str(i+1)+Z+a[0]for i,a in enumerate(m[L])];i=ui.choose('ATOMO 1',f)
    if i is None:continue
    k=ui.choose('ATOMO 2',f)
    if k is None:continue
    o=ui.choose('ORDEN',['Romper','Simple','Doble','Triple'])
    if o is not None:
     m=dM(m,i,k,o)
     if len(b)<20:b.append(m)
   elif j==3:m=d;b=[d]
   elif j==6:
    k=ui.choose('PASOS MANUALES',['Ver paso '+str(i)for i,v in enumerate(b)])
    if k is not None:be(b[k],ui)
   elif j==4:
    if ao(m)!=cd:J('No validado',ao(m));continue
    h=cX(m);e=aC([(p,1)for p in h]);I=aC(O)
    if ap(I)!=ap(e):raise ValueError(eR)
    if aY(I,e):
     J(fl,'Reactivos iguales','Edita enlaces o predice');continue
    g=min(sum(x[aw]for x in C if x[ax]==bi and aH(x[V],a))/c for a,c in I);bD({G:'Transformacion manual',bu:dl,ae:I,X:e,cg:g,ci:['Modelo manual'],dr:'Valencias OK; viabilidad no demostrada',eM:[]})
 def dT():
  a=sorted(f for f in os.listdir(ar)if f.startswith('r')and f.endswith(bZ)and f[1:-5].isdigit())
  if not a:J('Historial vacio');return
  k=ui.choose('HISTORIAL',a)
  if k is not None:
   v=bQ(a[k]);r=v[eK]
   if r[bu]==dl and aY(r[ae],r[X]):
    J(fl,'Historial sin cambios','Reaccion no validada');return
   H.update(v[eI]);C[:]=v[eH];bD(r)
 def dD():
  a=sorted(set(r[1]for r in aM));k=ui.choose('CATALOGO',a)
  if k is None:return
  b=[r for r in aM if r[1]==a[k]];k=ui.choose('ECUACIONES LOCALES',[r[0]for r in b])
  if k is None:return
  r=b[k];l,p=bS(r);J(r[0],az(l),'=> '+az(p),*[str(c)+Z+m[G]for m,c in l+p],r[4])
 while True:
  j=ui.choose('REACCIONES V0.5',['Componentes (%d)'%len(C),'Prediccion automatica','Elegir tipo reaccion','Manual: cambiar enlaces',eX,'Historial SD','Salir','Catalogo de reacciones','Por grupos funcionales'])
  if j is None or j==6:return True
  try:
   if j==0:dH()
   elif j==1:bN()
   elif j==2:bN(True)
   elif j==3:dY()
   elif j==4:ct()
   elif j==5:dT()
   elif j==7:dD()
   elif j==8:bN(bygroup=True)
  except Exception as e:J('Aviso',str(e))
  gc.collect()
