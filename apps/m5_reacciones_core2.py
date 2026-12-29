# Reacciones V0.6
B=None
C=len
F=ValueError
J=str
L=True
W=enumerate
ab=False
ag=range
ah=sorted
ak=int
at=max
au=min
aP=sum
bu=Exception
bJ=dict
K='name'
N='atoms'
S='H'
Y='C'
Z='O'
ae='mol'
af='right'
ai=' '
aj='left'
aF='bonds'
aN='mol_n'
aO='role'
bt='Reactivo'
bF='auto'
bG='family'
bH='ref'
bI='src'
co='.json'
cq='Manual'
cr='Valencias completas'
cs='extent'
ct='limit'
dB='Alqueno'
dC='NIST'
dD='Volver'
dE='catalyst'
dF='functional'
dG='method'
dH='note'
dI='solvent'
eR='%.4g'
eS='Guardada'
eT='NASA7'
eU='Ver 3D'
eV='components'
eW='conditions'
eX='conversion'
eY='reaction'
eZ='thermo'
fa='unused'
fb='Abrir Mol 3D'
fc='Adicion'
fd='Alcohol'
fe='B  VOLVER'
ff='Balance incorrecto'
fg='Biblioteca SD'
fh='Buscando: '
fi='Cantidad mol'
fj='Carbonilo'
fk='Catalizador: '
fl='Comparar metodos'
fm='Condiciones'
fo='Disolvente: '
fp='Esterificacion'
fq='Grupo funcional'
fr='Guardar SD'
ft='Hidrolisis'
fu='MOLECULAS'
fv='MolecularFormula'
fw='No definido'
fx='PRODUCTOS'
fy='PubChem'
fz='REACTIVOS'
fA='Reduccion'
fB='Regla local'
fC='Sin cambios'
fD='T: %.4g K'
fE='Validez estructural'
fF='Viabilidad'
fG='abrir.json'
fH='pH: %.4g'
fI='thermo5_'
import M5,os,json,time,math,gc;aH='/sd/M5Chem';cx=40;bK={S:1,Y:4,'N':3,Z:2,'F':1,'Cl':1,'Br':1,'I':1,'S':2,'P':3,'B':3,'Si':4};cv={S:0xf0f0f0,Y:0x8795a3,'N':0x5577ff,Z:0xff4747,'S':0xffd047,'Cl':0x52d678,'F':0x84d450};BG=0x172333
def et():
 import core_payload
 if not core_payload.mount_sd():raise F('Monta SD en Builder')
 try:os.mkdir(aH)
 except OSError:pass
def bg(n,a,b):return{K:J(n)[:32],N:a,aF:b}
def ap(m):
 if not isinstance(m,bJ):raise F('Modelo invalido')
 a=m[N];b=m[aF]
 if not 1<=C(a)<=cx or C(b)>100:raise F('Limite: 40 atomos/100 enlaces')
 v=[[]for _ in a];c=set()
 for s,x,y,z in a:
  if s not in bK or not all(-1000<=q<=1000 for q in(x,y,z)):raise F('Atomo no admitido')
 for i,j,o in b:
  if type(i)!=ak or type(j)!=ak or not 0<=i<C(a)or not 0<=j<C(a)or i==j or o not in(1,2,3,4):raise F('Enlace invalido')
  p=(au(i,j),at(i,j))
  if p in c:raise F('Enlace duplicado')
  c.add(p);v[i].append((j,o));v[j].append((i,o))
 return v
def aC(m):
 v=ap(m);b=0
 for i,a in W(m[N]):
  x=aP(1.5 if o==4 else o for j,o in v[i]);c=bK[a[0]]
  if x>c+.001:return 'Valencia excedida '+a[0]+J(i+1)
  if abs(x-c)>.001:b+=1
 return cr if not b else 'Valencia incompleta: '+J(b)
def be(m):
 d={}
 for a in m[N]:d[a[0]]=d.get(a[0],0)+1
 return d
def ao(m):
 d=be(m);a=ah(d)
 if Y in d:a=[Y]+([S]if S in d else[])+[x for x in a if x not in(Y,S)]
 return ''.join(k+(J(d[k])if d[k]>1 else '')for k in a)
def ce(X):
 with open(aH+'/'+X)as f:s=f.read(24001)
 if C(s)>24000:raise F('Archivo grande')
 return json.loads(s)
def bs(X,c):
 b=aH+'/'+X+'.tmp';a=aH+'/'+X
 with open(b,'w')as f:json.dump(c,f)
 if X==fG or X.startswith(fI):
  try:os.remove(a)
  except OSError:pass
 os.rename(b,a)
 if hasattr(os,'sync'):os.sync()
def bV(a):
 b=os.listdir(aH);i=1
 while a+J(i)+co in b:i+=1
 return a+J(i)+co
def bE(m):
 ap(m);X=bV('m');bs(X,m);return X
def eI():
 E=[]
 for f in ah(os.listdir(aH)):
  if f.startswith('m')and f.endswith(co)and f[1:-5].isdigit():
   try:
    m=ce(f);ap(m);E.append(m)
   except bu:pass
 return E
def eP():
 D=[]
 for c in 'Agua:O:|Dioxido de carbono:OCO:012122|Acido carbonico:OCOO:011122131|Hidrogeno:HH:011|Eteno:CC:012|Etano:CC:011|Etanol:CCO:011121|Acido acetico:CCOO:011122131|Acetato de etilo:CCOOCC:011122131341451|Metanol:CO:011|Acetato de metilo:CCOOC:011122131341|Oxigeno:OO:012|Metano:C:|Metanal:CO:012|Acido formico:COO:012021|Etanal:CCO:011122|Propeno:CCC:012121|Propano:CCC:011121|Propan-2-ol:CCCO:011121131|Propanona:CCCO:011121132|Propan-1-ol:CCCO:011121231|Propanal:CCCO:011121232|Acido propanoico:CCCOO:011121232241|Formiato de metilo:COOC:012021231|Formiato de etilo:COOCC:012021231341'.split('|'):
  n,a,b=c.split(':');D.append((n,a,[tuple(ak(x)for x in b[i:i+3])for i in ag(0,C(b),3)]))
 return D
al=eP()
def aJ(k):
 n,h,b=al[k];c=list(h);b=b[:];a=[]
 for i,s in W(c):a.append((s,1.35*i,.35*(i%2),0.))
 if k==1:a=[(Z,-1.16,0,0),(Y,0,0,0),(Z,1.16,0,0)]
 if k==3:a=[(S,-.37,0,0),(S,.37,0,0)]
 if k==11:a=[(Z,-.60,0,0),(Z,.60,0,0)]
 d=[(.33,.94,0),(.33,-.47,.81),(.33,-.47,-.81),(-1,0,0)]
 for i,s in W(c):
  if s==S:continue
  l=ak(bK[s]-aP(o for x,y,o in b if i in(x,y)))
  for j in ag(l):
   _,x,y,z=a[i];e,f,g=d[(j+i)%4];b.append((i,C(a),1));a.append((S,x+e,y+f,z+g))
 if k==0:a=[(Z,0,0,0),(S,.758,.586,0),(S,-.758,.586,0)]
 return bg(n,a,b)
def aL(a,b):
 if be(a)!=be(b):return ab
 c=ap(a);g=ap(b)
 def dk(m,v,i):
  return(m[N][i][0],tuple(ah((m[N][j][0],o)for j,o in v[i])))
 q=[dk(a,c,i)for i in ag(C(c))];r=[dk(b,g,i)for i in ag(C(g))];e=[[j for j,s in W(r)if s==x]for x in q]
 if any(not x for x in e):return ab
 h=ah(ag(C(c)),key=lambda i:C(e[i]));f={};d=set();l=[0];n=[bJ(v)for v in c];p=[bJ(v)for v in g]
 def dv(k):
  if k==C(h):return L
  i=h[k]
  for j in e[i]:
   l[0]+=1
   if l[0]>10000:raise F('Limite de identidad')
   if j in d or any(n[i].get(x,0)!=p[j].get(y,0)for x,y in f.items()):continue
   f[i]=j;d.add(j)
   if dv(k+1):return L
   d.remove(j);del f[i]
  return ab
 return dv(0)
def du(s):return[(ord(s[i])-97,ak(s[i+1]))for i in ag(0,C(s),2)]
def eO():
 f=[fc,fp,ft,'Inorganica','Eliminacion','Oxidacion',fA,'Combustion'];d=['Modelo global; no mecanismo.','Equilibrio; conversion teorica','Equilibrio','Equilibrio acuoso; especiacion no modelada','Depende del medio','Ecuacion global'];D=[]
 for a in 'Hidratacion eteno:0:e1a1:g1:0|Hidrogenacion eteno:0:e1d1:f1:0|Esterificacion etilo:1:h1g1:i1a1:1|Hidrolisis ester etilo:2:i1a1:h1g1:0|Esterificacion metilo:1:h1j1:k1a1:2|Hidrolisis ester metilo:2:k1a1:h1j1:0|Hidratacion CO2:3:b1a1:c1:3|Deshidratacion carbonico:3:c1:b1a1:3|Formacion de agua:3:d2l1:a2:0|Deshidratacion etanol:4:g1:e1a1:0|Hidratacion propeno:0:q1a1:s1:0|Hidrogenacion propeno:0:q1d1:r1:0|Deshidratacion propan-2-ol:4:s1:q1a1:4|Deshidratacion propan-1-ol:4:u1:q1a1:4|Oxidacion metanol:5:j2l1:n2a2:0|Oxidacion etanol:5:g2l1:p2a2:0|Oxidacion etanal:5:p2l1:h2:5|Oxidacion metanal:5:n2l1:o2:5|Oxidacion propan-2-ol:5:s2l1:t2a2:0|Oxidacion propan-1-ol:5:u2l1:v2a2:0|Oxidacion propanal:5:v2l1:w2:5|Reduccion etanal:6:p1d1:g1:0|Reduccion propanona:6:t1d1:s1:0|Reduccion propanal:6:v1d1:u1:0|Esterificacion formiato metilo:1:o1j1:x1a1:2|Hidrolisis formiato metilo:2:x1a1:o1j1:0|Esterificacion formiato etilo:1:o1g1:y1a1:2|Hidrolisis formiato etilo:2:y1a1:o1g1:0|Combustion metano:7:m1l2:b1a2:0|Combustion etanol:7:g1l3:b2a3:0'.split('|'):
  n,g,l,r,k=a.split(':');D.append((n,f[ak(g)],du(l),du(r),d[ak(k)]))
 return D
aZ=eO()
def aD(U):
 d={}
 for m,c in U:
  for x,n in be(m).items():d[x]=d.get(x,0)+n*c
 return d
def cg(r):
 M=[(aJ(i),c)for i,c in r[2]];a=[(aJ(i),c)for i,c in r[3]]
 if aD(M)!=aD(a):raise F('Regla no balanceada')
 return M,a
def aV(m):
 for i in ag(C(al)):
  if aL(m,aJ(i)):return i
 return B
def cM(E):
 a={};c={}
 for b in E:
  if b[aO]!=bt:continue
  m=b[ae]
  if aC(m)!=cr:continue
  i=aV(m)
  if i is not B:
   a[i]=a.get(i,0)+b[aN]
   if i not in c:c[i]=m
 return a,c
def dR(E,b=B):
 a,g=cM(E);e=[]
 for r in aZ:
  if b and r[1]!=b:continue
  if all(a.get(i,0)>0 for i,c in r[2]):
   d=au(a[i]/c for i,c in r[2]);l,p=cg(r);l=[(g[i],c)for i,c in r[2]];f=[al[i][0]for i,c in r[2]if abs(a[i]/c-d)<1e-8];e.append({K:r[0],bG:r[1],aj:l,af:p,cs:d,ct:f,dH:r[4],fa:[al[i][0]for i in a if i not in[k for k,c in r[2]]]})
 return e
def es(E,b=B):
 d,_=cM(E);D=[]
 for r in aZ:
  if b and r[1]!=b:continue
  a=[al[i][0]for i,c in r[2]if not d.get(i,0)]
  if a and C(a)<C(r[2]):D.append((r,a))
 return D
dK={S:1.008,Y:12.011,'N':14.007,Z:15.999,'F':18.998,'Cl':35.45,'Br':79.904,'I':126.904,'S':32.06,'P':30.974,'B':10.81,'Si':28.085}
def bB(m):
 return aP(dK[a[0]]for a in m[N])
def aU(U):
 D=[]
 for m,c in U:
  for i,(a,n)in W(D):
   if aL(m,a):
    D[i]=(a,n+c);break
  else:D.append((m,c))
 return D
def bn(M,a):
 l=aU(M);r=aU(a);return C(l)==C(r)and all(any(c==d and aL(m,n)for n,d in r)for m,c in l)
def aR(U):return ' + '.join((J(c)+ai if c!=1 else '')+ao(m)for m,c in U)
def dp(T,d,e,a=B,A=B):
 if not 0<T<=5000:raise F('Temperatura invalida')
 c=d-T*e/1000;f=-c*1000/(8.314462618*T*math.log(10));b=B
 if a is not B and A is not B:
  if a<0 or A<=0:raise F('Ea/A invalidos')
  b=math.log10(A)-a*1000/(8.314462618*T*math.log(10))
 return c,f,b
def bP(U):
 a=[];b=[];e=0.
 for m,c in U:
  for _ in ag(c):
   d=C(a);g=[q[1]for q in m[N]];f=au(g);h=at(g)
   for s,x,y,z in m[N]:a.append((s,x-f+e,y,z))
   b.extend((i+d,j+d,o)for i,j,o in m[aF]);e+=h-f+2.6
 m=bg('Conjunto',a,b);ap(m);return m
def dl(m):
 v=ap(m);M=set(ag(C(v)));D=[]
 while M:
  d=au(M);a={d};c=[d]
  while c:
   for j,o in v[c.pop()]:
    if j not in a:a.add(j);c.append(j)
  M-=a;e=ah(a);f={i:k for k,i in W(e)};b=bg('Producto '+J(C(D)+1),[m[N][i]for i in e],[(f[i],f[j],o)for i,j,o in m[aF]if i in a and j in a]);k=aV(b);b[K]=al[k][0]if k is not B else 'Sin identificar '+ao(b);D.append(b)
 return D
def ed(m,i,j,o):
 if i==j:raise F('Atomos iguales')
 b=[(a,c,v)for a,c,v in m[aF]if{a,c}!={i,j}]
 if o:b.append((i,j,o))
 d=bg(m[K],m[N][:],b);e=aC(d)
 if e.startswith('Valencia excedida'):raise F(e)
 return d
dL=('water','carbon%20dioxide','carbonic%20acid','hydrogen','ethene','ethane','ethanol','acetic%20acid','ethyl%20acetate','methanol','methyl%20acetate','oxygen','methane','formaldehyde','formic%20acid','acetaldehyde','propene','propane','isopropanol','acetone','1-propanol','propanal','propionic%20acid','methyl%20formate','ethyl%20formate')
def eA(m):
 k=aV(m)
 if k is B:raise F('Usa identificacion en Mol 3D')
 a='https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/'+dL[k]+'/property/Title,MolecularFormula,MolecularWeight/JSON';H=b''.join(bO(a,6000));p=json.loads(H)['PropertyTable']['Properties'][0]
 if p[fv]!=ao(m):raise F('Formula no coincide')
 return p
def cP(m,b):
 import manager,builder_storage;bE(m);bs(fG,m);gc.collect();n='m5_moleculas_core2'
 if n in manager.listar():a=manager.ejecutar(n)
 elif n in builder_storage.sd_signed():a=builder_storage.ejecutar_sd(n)
 else:raise F('Instala Mol 3D V0.5')
 if a is ab:raise F('No abre Mol 3D; en SD')
def br(m,l):
 I=M5.Lcd;c=m[N];A=m[aF];e=[aP(a[k]for a in c)/C(c)for k in(1,2,3)];t=at([math.sqrt(aP((a[k+1]-e[k])**2 for k in ag(3)))for a in c]+[.6]);h=.4;g=.25;b=B;f=L;n=time.ticks_ms();l.screen(m[K][:31]);l.button('VOLVER',8,204,304,30)
 def ec():
  cy=math.cos(h);sy=math.sin(h);cp=math.cos(g);sp=math.sin(g);p=[]
  for s,x,y,z in c:
   x-=e[0];y-=e[1];z-=e[2];u=x*cy+z*sy;w=z*cy-x*sy;v=y*cp-w*sp;d=w*cp+y*sp;p.append((ak(160+u*68/t),ak(113-v*68/t),d))
  I.fillRect(0,30,320,165,BG)
  for i,j,o in A:
   x,y,_=p[i];u,v,_=p[j];I.drawLine(x,y,u,v,0xb0becb)
   if o>1:I.drawLine(x+2,y,u+2,v,0x829bad)
  for i in ah(ag(C(p)),key=lambda i:p[i][2]):
   x,y,d=p[i];s=c[i][0];r=4 if s==S else 8;I.fillCircle(x,y,r,cv.get(s,0xc0ad87))
 while M5.Touch.getCount():M5.update();time.sleep_ms(10)
 while L:
  M5.update()
  if M5.Touch.getCount():
   q=M5.Touch.getTouchPointRaw(0);x,y=q[0],q[1]
   if b is B and 204<=y<234:
    while M5.Touch.getCount():M5.update();time.sleep_ms(10)
    l.flash_button('VOLVER',8,204,304,30);return
   if b and y<195:
    h+=(x-b[0])*.012;g+=(y-b[1])*.012;f=L
   b=(x,y)
  else:b=B
  if f and time.ticks_diff(time.ticks_ms(),n)>=30:
   ec();f=ab;n=time.ticks_ms()
  time.sleep_ms(5)
dJ=0xf0f5ff;bx=0x9eb3c8;aQ=0x72d9f5;bv=0x7fdda6;aG=0xffcf77
def V(s,x,y,a=dJ):
 I=M5.Lcd;I.setTextSize(1);I.setTextColor(a,BG);I.drawString(J(s),x,y)
def eQ(s,a=40):
 D=[]
 while C(s)>a:
  k=s.rfind(ai,0,a+1)
  if k<1:k=a
  D.append(s[:k]);s=s[k:].lstrip()
 D.append(s);return D
def av(b,Q):
 a=[]
 for s in Q:a.extend(eQ(J(s)))
 return[(b,a[i:i+9])for i in ag(0,at(1,C(a)),9)]
def ev():
 while M5.Touch.getCount():M5.update();time.sleep_ms(10)
 while L:
  M5.update()
  if M5.BtnA.wasPressed():return-1
  if M5.BtnB.wasPressed():return 0
  if M5.BtnC.wasPressed():return 1
  if M5.Touch.getCount():
   p=M5.Touch.getTouchPointRaw(0);x,y=p[0],p[1]
   while M5.Touch.getCount():M5.update();time.sleep_ms(10)
   if 204<=y<240:return-1 if x<80 else(1 if x>=240 else 0)
  time.sleep_ms(15)
def bZ(a,b):
 i=0;I=M5.Lcd
 while L:
  e,c=b[i];I.fillScreen(BG);V(e[:32],8,8,aQ);V('%d/%d'%(i+1,C(b)),272,8,bx);I.drawLine(8,26,312,26,0x40556b)
  if callable(c):c()
  else:
   for j,s in W(c):V(s,8,36+18*j)
  a.button('< A',8,204,65,30,0x315875 if i else 0x30445a);a.button(fe,85,204,150,30);a.button('C >',247,204,65,30,0x315875 if i+1<C(b)else 0x30445a);d=ev()
  if not d:a.flash_button(fe,85,204,150,30);return
  n=at(0,au(C(b)-1,i+d))
  if n!=i:
   if d<0:a.flash_button('< A',8,204,65,30)
   else:a.flash_button('C >',247,204,65,30)
   i=n
def dO(r,E,b):
 D=[]
 def cL(m,q,k):
  for a,v in D:
   if aL(a,m):v[k]+=q;return
  v=[0.,0.,0.];v[k]=q;D.append((m,v))
 for x in E:
  if x[aO]==bt:cL(x[ae],x[aN],0)
 for k,key in((1,aj),(2,af)):
  for m,c in r[key]:cL(m,c*r[cs]*b,k)
 return[(m,(v[0],v[1],v[2],at(0.,v[0]-v[1]+v[2])))for m,v in D]
def eL(H,f,a=ab):
 I=M5.Lcd;
 for i,t in W(('Inicio','Consume','Produce','Final')):V(t,8+i*78,33,bx)
 for i,(m,v)in W(H):
  y=53+i*45;V(m[K][:31],8,y,aQ)
  for j,q in W(v):V(eR%(q*(bB(m)if a else 1)),8+j*78,y+18)
  I.drawLine(8,y+34,312,y+34,0x40556b)
 V('Conversion %.1f%%'%(f*100),8,189,aG)
def eJ(m,x,y):
 I=M5.Lcd;e=m[N];c=[(a[1]+.3*a[3],a[2]+.3*a[3])for a in e];k=au(a[0]for a in c);g=at(a[0]for a in c);l=au(a[1]for a in c);h=at(a[1]for a in c);z=au(88/at(.5,g-k),22/at(.5,h-l));d=[(ak(x+(u-(k+g)/2)*z),ak(y-(v-(l+h)/2)*z))for u,v in c]
 for i,j,o in m[aF]:
  u,v=d[i];a,b=d[j];I.drawLine(u,v,a,b,0xaabbd0)
  if o>1:I.drawLine(u,v+2,a,b+2,0xaabbd0)
 for i,(u,v)in W(d):
  f=e[i][0];I.fillCircle(u,v,2 if f==S else 4,cv.get(f,aG))
def dX(r):
 I=M5.Lcd;V(fz,9,34,aQ);V(fx,190,34,bv);l=r[aj];p=r[af]
 for a,x,c in((l,8,aQ),(p,185,bv)):
  for i,(m,n)in W(a[:2]):
   y=52+i*65;V((J(n)+ai if n!=1 else '')+ao(m),x,y,c);V(m[K][:18],x,y+14,bx);eJ(m,x+60,y+44)
  if C(a)>2:V('Mas en ecuacion',x,176,aG)
 I.drawLine(140,106,177,106,aG);I.drawLine(169,99,177,106,aG);I.drawLine(169,113,177,106,aG);V('Balance OK' if aD(l)==aD(p)else ff,8,187,bv)
def ef(b):
 I=M5.Lcd;V('Gibbs estandar relativo',8,35);V('dG0 = %.4g kJ/mol'%b,8,55,aQ);a=115 if b>=0 else 89;c=89 if b>0 else(141 if b<0 else a);I.drawLine(25,a,125,a,aQ);I.drawLine(195,c,295,c,bv);I.drawLine(125,a,195,c,bx);V('Reactivos',25,a+8);V('Productos',195,c+8);V('Niveles, no mecanismo',8,187,aG)
def eF(r,E,O):
 f=r.get(eX,1.);H=dO(r,E,f);a=[(r[K],lambda:dX(r))];a+=av('Ecuacion',[aR(r[aj]),'=> '+aR(r[af]),r[dH],'Reactivo limitante: '+', '.join(r[ct]),'No es rendimiento real'])
 for l in(ab,L):
  for i in ag(0,C(H),3):
   o=H[i:i+3];a.append(('Balance (g)' if l else 'Balance (mol)',lambda o=o,l=l:eL(o,f,l)))
 b=[aP(v[j]*bB(m)for m,v in H)for j in ag(4)];a+=av('Balance de masa',['Inicial: %.5g g'%b[0],'Consumida: %.5g g'%b[1],'Producida: %.5g g'%b[2],'Final total: %.5g g'%b[3],'Sobrante reactivos: %.5g g'%(b[0]-b[1]),'Diferencia balance: %.4g g'%(b[3]-b[0]),'Excluye catalizador/disolvente.']);a+=av(fm,['Temperatura: %.4g K'%O['T'],'Presion: %.4g bar'%O['P'],fH%O['pH'],fo+O[dI],fk+O[dE],'Registradas; sin modelo de efecto P/pH.']);d=r.get(eZ,{});s,A=d.get('ea'),d.get('A');k=r.get(dG,0);e,g,h=cR(r,O['T'],k);Q=['Metodo: '+bw[k],'Resultado: '+bw[h]]
 if h in(2,3):Q+=['Est. gas 298 K; no dS, dG ni K.','RMG parcial' if h==2 else 'Enlaces SQA']
 else:Q+=[fD%O['T'],'NIST 298 K aprox. 250-350 K; NASA7' if h==1 else 'Datos usuario']
 if e is not B:Q+=['dH0: %.4g kJ/mol'%e]
 if g is not B:Q+=['dS0: %.4g J/(mol K)'%g]
 if e is not B and g is not B:
  t,w,u=dp(O['T'],e,g,s,A);Q+=['dG0: %.4g kJ/mol'%t,'log10 K: %.4g'%w]
  if u is not B:Q+=['log10 k: %.4g'%u]
 elif e is B:Q+=['Sin datos suficientes.']
 if s is not B:Q+=['Ea: %.4g kJ/mol'%s]
 if A is not B:Q+=['A: %.4g'%A]
 a+=av('Energia y cinetica',Q)
 if e is not B and g is not B:a.append(('Diagrama energia',lambda:ef(t)))
 a+=cG(r)
 if r.get(bF):
  q=[]
  for n,c,x,p in r[bF]:
   q.append(n+': '+(p[bI]+ai+p[K]if p else 'sin datos'))
   if p:q.append(' / '.join(p[bH])if isinstance(p[bH],list)else p[bH])
  a+=av('Fuentes energia',q)
 a+=av(fF,[(fq if r.get(dF)else fB)if r[bG]!=cq else fE,'Viabilidad no demostrada.','Sin rendimiento ni selectividad.','Conversion introducida: %.1f%%'%(100*f)]);return a
def cK(m):
 a=m[N];v=ap(m);D=[]
 def nb(i,s,o=1):return[j for j,b in v[i]if b==o and a[j][0]==s]
 for i,(s,*_)in W(a):
  if s==Y:
   d=nb(i,Z,2)
   if d:
    if nb(i,Y)or nb(i,S):
     for o in nb(i,Z):
      for h in nb(o,S):D.append(('Acido',i,o,h))
      for c in nb(o,Y):
       if c!=i:D.append(('Ester',i,o,c))
    if all(a[j][0]in(Y,S)for j,b in v[i]if j!=d[0]):
     D.append((fj,i,d[0]))
   for j in nb(i,Y,2):
    if j>i:D.append((dB,i,j))
  elif s==Z:
   for c in nb(i,Y):
    if all(b==1 for j,b in v[c]):
     for h in nb(i,S):D.append((fd,i,c,h))
 return D
def eN(M,d,c):
 m=bP(M);a=m[N];b=m[aF];e={tuple(ah(q))for q in d};b=[(i,j,o)for i,j,o in b if tuple(ah((i,j)))not in e];b+=c;m=bg('Transformacion',a,b)
 if aC(m)!=cr:raise F('Valencia no valida')
 p=aU([(q,1)for q in dl(m)])
 if aD(M)!=aD(p)or bn(M,p):raise F('Sin balance o cambios')
 return p
def cJ(E,f=B):
 x=aU([(r[ae],r[aN])for r in E if r[aO]==bt and aC(r[ae])==cr]);H=[(m,q,cK(m),aV(m))for m,q in x];D=[]
 def bS(X,d,a,b,h,g):
  if f and f!=d:return
  if C(D)>=8:return
  M=[(a[0],1),(b[0],1)]
  if a is b:return
  if C(a[0][N])+C(b[0][N])>cx:return
  try:p=eN(M,h,g)
  except F:return
  if any(bn(M,r[aj])and bn(p,r[af])for r in D):return
  c=au(a[1],b[1]);e=[z[0][K]for z in(a,b)if abs(z[1]-c)<1e-8];D.append({K:X,bG:d,aj:M,af:p,cs:c,ct:e,dH:'Grupo funcional; geometria inicial. Viabilidad no demostrada.',fa:[],dF:L})
 for a in H:
  n=C(a[0][N])
  for b in H:
   if a is b:continue
   for g in a[2]:
    k=g[0]
    if k=='Acido':
     _,c,o,h=g
     for s in b[2]:
      if s[0]==fd:
       _,e,w,d=s;e+=n;d+=n;bS('Esterificacion funcional',fp,a,b,[(c,o),(e,d)],[(c,e,1),(o,d,1)])
    elif k=='Ester' and b[3]==0:
     _,c,o,w=g;l=b[0][N];v=next(i+n for i,t in W(l)if t[0]==Z);u=next(i+n for i,t in W(l)if t[0]==S);bS('Hidrolisis funcional',ft,a,b,[(c,o),(v,u)],[(c,v,1),(o,u,1)])
    elif k in(dB,fj)and b[3]==3:
     _,i,j=g;bS('Hidrogenacion C=C' if k==dB else 'Reduccion carbonilo',fc if k==dB else fA,a,b,[(i,j),(n,n+1)],[(i,j,1),(i,n,1),(j,n+1,1)])
 return D
aY=('7732185','124389','463790','1333740','74851','74840','64175','64197','141786','67561','79209','7782447','74828','50000','64186','75070','115071','74986','67630','67641','71238','123386','79094','107313','109944');by=('H2O','CO2','','H2','C2H4','C2H6','C2H5OH','CH3COOH','','CH3OH','','O2','CH4','HCHO,formaldehy','','CH3CHO,ethanal','C3H6,propylene','C3H8','C3H8O,2propanol','','C3H8O,1propanol','','','','');cz='https://raw.githubusercontent.com/Cantera/cantera/v3.1.0/data/nasa_gas.yaml'
def cV(k):return 'https://webbook.nist.gov/cgi/cbook.cgi?ID=C'+aY[k]+'&Units=SI&Mask=1'
def bO(a,c):
 import requests;r=requests.get(a,timeout=12,headers={'Accept-Encoding':'identity'})
 try:
  if r.status_code!=200:raise F('HTTP '+J(r.status_code))
  n=0
  while L:
   b=r.raw.read(1024)
   if not b:break
   n+=C(b)
   if n>c:raise F('Respuesta grande')
   yield b
 finally:r.close()
def eo(c):
 G=b''
 for b in c:
  G+=b
  while b'\n' in G:
   a,G=G.split(b'\n',1);yield a.decode()
  if C(G)>4096:raise F('Linea grande')
 if G:yield G.decode()
def cS(e,k):
 d=[];c=[];f={};G='';g=''
 if 'model: NASA7' not in e:return B
 for h in e.split('\n'):
  s=h.strip()
  if s.startswith('composition:'):
   for z in s[s.find('{')+1:s.find('}')].split(','):
    a,b=z.split(':');f[a.strip()]=ak(b.strip())
  elif s.startswith('temperature-ranges:'):d=json.loads(s[s.find('['):])
  elif s.startswith('note:'):g=s[5:].strip()[:80]
  elif s.startswith('- [')or G:
   G+=(s[2:]if not G else s)
   if ']' in G:c.append(json.loads(G));G=''
 if f!=be(aJ(k))or C(d)!=C(c)+1 or not c or any(C(p)!=7 for p in c):return B
 return{bI:eT,K:by[k],'url':cz,'ranges':d,'poly':c,bH:g}
def eu(e,d):
 c={by[k]:k for k in d if by[k]};D={};k=B;a=''
 for b in eo(e):
  if b.startswith('- name:'):
   if k is not B:
    p=cS(a,k)
    if p:D[k]=p
   if C(D)==C(c):return D
   k=c.get(b[7:].strip());a=''
  elif k is not B:
   a+=b+'\n'
   if C(a)>4096:raise F('Registro grande')
 if k is not B:
  p=cS(a,k)
  if p:D[k]=p
 return D
def dU(s):
 D='';d=ab
 for c in s:
  if c=='<':d=L
  elif c=='>':d=ab
  elif not d:D+=c
 for a,b in(('&minus;','-'),('−','-'),('&nbsp;',ai),('&#160;',ai),('&Delta;',''),('&deg;',''),('&plusmn;',ai),('±',ai),('&#176;',''),('&#8722;','-')):
  D=D.replace(a,b)
 return D.strip()
def ew(f):
 G=b''
 for g in f:
  G+=g
  while L:
   a=G.find(b'<tr')
   if a<0:G=G[-8:];break
   c=G.find(b'</tr>',a)
   if c<0:G=G[a:];break
   e=G[a:c].decode();G=G[c+5:];d=[]
   for b in e.replace('<th','<td').replace('</th>','</td>').split('<td')[1:]:
    d.append(dU(b[b.find('>')+1:b.find('</td>')]))
   yield d
  if C(G)>12000:raise F('Tabla grande')
def ex(d,k):
 p={bI:dC,K:aY[k],'url':cV(k),'h':B,'s':B,bH:[]}
 for c in ew(d):
  if C(c)<3:continue
  a=''.join(x.lower()for x in c[0]if x in 'fFhHsSgGaA');b=c[2].lower().replace(ai,'');key='h' if a=='fhgas' and b=='kj/mol' else('s' if a=='sgas' and b in('j/mol*k','j/mol·k','j/(mol*k)','j/mol/k')else B)
  if key and p[key]is B:
   try:v=float(c[1].split()[0])
   except(F,IndexError):continue
   if abs(v)>100000:continue
   p[key]=v;p[bH].append((c[4]if C(c)>4 else '')[:80])
 return p if p['h']is not B or p['s']is not B else B
def cB(k):return fI+aY[k]+co
def dQ(k):
 try:
  p=ce(cB(k))
  if p.get(bI)in(dC,eT)and p.get('id')==aY[k]:return p
 except bu:pass
def eG(k,p):
 p['id']=aY[k];p['phase']='gas';bs(cB(k),p)
def cj(r,i=ab,d=B):
 e=set()
 for m,c in r[aj]+r[af]:
  k=aV(m)
  if k is not B:e.add(k)
 H={k:dQ(k)for k in e};b=[k for k in e if not H[k]or(H[k][bI]==dC and(H[k]['h']is B or H[k]['s']is B))];a=[]
 if i and b:
  for k in b:
   if d:d(al[k][0])
   try:
    p=ex(bO(cV(k),220000),k)
    if p:H[k]=p
   except bu:a.append(al[k][0])
   gc.collect()
  f=[k for k in b if by[k]and(not H[k]or H[k].get('h')is B or H[k].get('s')is B)]
  if f:
   try:
    if d:d('NASA7 (complemento)')
    h=eu(bO(cz,350000),f)
    for k,p in h.items():H[k]=p
   except bu:a.append(eT)
  for k in b:
   if H[k]:
    try:eG(k,H[k])
    except bu:a.append('SD '+al[k][0])
 r[bF]=[(m[K],c,g,H.get(aV(m)))for g,U in((-1,r[aj]),(1,r[af]))for m,c in U];return a
def eK(p,T):
 if not p:return B,B
 if p[bI]==dC:return(p.get('h'),p.get('s'))if 250<=T<=350 else(B,B)
 x=p['ranges']
 if not x[0]<=T<=x[-1]:return B,B
 a=p['poly'][0 if C(x)==2 or T<=x[1]else 1];R=8.314462618;h=R*T*(a[0]+a[1]*T/2+a[2]*T**2/3+a[3]*T**3/4+a[4]*T**4/5+a[5]/T)/1000;s=R*(a[0]*math.log(T)+a[1]*T+a[2]*T**2/2+a[3]*T**3/3+a[4]*T**4/4+a[6]+math.log(101325/100000));return h,s
def dN(r,T):
 H=r.get(bF,[]);h=s=0.;e=f=bool(H)
 for n,c,d,p in H:
  a,b=eK(p,T)
  if a is B:e=ab
  else:h+=d*c*a
  if b is B:f=ab
  else:s+=d*c*b
 return h if e else B,s if f else B
cw=bJ(zip('CHHHH CCHHH CCCHH CCCCH CCCCC CHHHO CCHHO CCCHO CCCCO CHHHQ CCHHQ CDHHH CCDHH CHHOO CHHOQ DDHH DCDH DCCD QHHZ QCHZ QCCZ QCOZ QHOZ QOOZ XZZ OHH OCH OCC OHQ OCQ OQQ'.split(),
[-74.8936,-42.6768,-20.626,-7.9496,2.092,-42.9,-34.3,-25.1,-20.3,-42.9,-21.5,-42.6768,-19.9158,-67.5,-19.8,26.19184,35.94056,43.26256,-108.5748,-123.4,-132.2,-222.,-211.8,-281.4,-393.5052,-241.8352,-165.2,-98.6,-165.2,-102.2,-46.4]))
cu=bJ(zip('HH1 OO2 NN3 FF1 ClCl1 BrBr1 II1 FH1 ClH1 BrH1 HI1 CC1 CC2 CC3 HO1 HN1 CH1 CN1 CN3 CO1 CO2 CF1 CCl1 BrC1 CI1 SiSi1'.split(),
[436,498,945,159,243,194,152,570,431,366,298,346,614,839,463,388,412,296,937,360,804,484,338,276,238,226]))
def ek(m):
 a=m[N];v=ap(m)
 if C(a)==2 and aL(m,aJ(3))or C(a)==2 and aL(m,aJ(11)):return 0.
 if C(m[aF])!=C(a)-1:return B
 t=[]
 for i,c in W(a):
  s=c[0];o=[a[j][0]for j,b in v[i]if b==2]
  if s==Y:s=Y if not o and all(b==1 for j,b in v[i])else('Q' if o==[Z]else('D' if o==[Y]else('X' if o==[Z,Z]else '?')))
  elif s==Z:s='Z' if o==[Y]else(Z if all(b==1 for j,b in v[i])else '?')
  elif s!=S:return B
  t.append(s)
 h=0.
 for i,s in W(t):
  if s==S:continue
  if s=='Z':
   if C(v[i])!=1 or t[v[i][0][0]]not in('Q','X'):return B
   continue
  k=s+''.join(ah(t[j]for j,b in v[i]))
  if k not in cw:return B
  h+=cw[k]
 return h
def dP(m):
 a=0.
 for i,j,o in m[aF]:
  k=''.join(ah((m[N][i][0],m[N][j][0])))+J(o)
  if k not in cu:return B
  a-=cu[k]
 return a
def de(r,a):
 h=0.
 for s,U in((-1,r[aj]),(1,r[af])):
  for m,c in U:
   x=a(m)
   if x is B:return B
   h+=s*c*x
 return h
bw=['Hibrido','Referencia NIST/NASA','Grupos RMG','Enlaces medios',cq]
def cR(r,T,k):
 d=r.get(eZ,{})
 if k==4:return d.get('dh'),d.get('ds'),k
 if k<=1:
  h,s=dN(r,T)
  if k==1 or h is not B:return h,s,1
 if k in(0,2):
  h=de(r,ek)
  if k==2 or h is not B:return h,B,2
 return de(r,dP),B,3
def cG(r):
 Q=['298.15 K; gas, por mol reaccion.','dH kJ/mol | dS J/(mol K)']
 for k in(1,2,3,4):
  h,s,_=cR(r,298.15,k);Q.append(bw[k]);Q.append('dH '+('N/D' if h is B else eR%h)+' | dS '+('N/D' if s is B else eR%s))
  if h is not B and s is not B:Q.append('dG %.4g kJ/mol'%dp(298.15,h,s)[0])
 return av(fl,Q)
def ejecutar():
 import wifi_v15 as ui;et();E=[];O={'T':298.15,'P':1.,'pH':7.,dI:fw,dE:fw}
 def P(t,*Q):bZ(ui,av(t,Q))
 def bj(a,c,b):
  s=ui.keyboard(a,ab)
  if s is B or s=='':return B
  x=float(s.replace(',','.'))
  if not c<=x<=b:raise F('Valor fuera de rango')
  return x
 def eH():
  j=ui.choose('ORIGEN',[fg,'Modelos locales',dD])
  if j==0:
   a=eI()
   if not a:raise F('Guarda en Mol 3D V0.5')
  elif j==1:
   k=ui.choose(fu,[t[0]for t in al]);return B if k is B else aJ(k)
  else:return B
  k=ui.choose(fu,[m[K]+ai+ao(m)for m in a]);return B if k is B else a[k]
 def bd():
  m=eH()
  if m is B:return
  a=[bt,'Catalizador','Disolvente'];j=ui.choose('FUNCION',a)
  if j is B:return
  x=bj(fi,.000001,1000000)
  if x is B:return
  if C(E)>=8:raise F('Maximo 8 componentes')
  E.append({ae:m,aO:a[j],aN:x})
 def df(m):
  ui.screen('Consultando PubChem...');p=eA(m);P('PUBCHEM | REFERENCIA',J(p.get('Title','')),'CID '+J(p.get('CID','')),'Formula '+p[fv],'Masa '+J(p.get('MolecularWeight',''))+' g/mol','No predice reaccion')
 def em(m,r=B):
  while L:
   a=[eU,fb,fr,fy]
   if r is not B:a.append(fF)
   a.append('Ficha molecular');a.append(dD);p=ui.choose(m[K],a)
   if p is B or p==C(a)-1:return
   if p==0:br(m,ui)
   elif p==1:cP(m,ui)
   elif p==2:bE(m);P(eS,ao(m))
   elif p==3:df(m)
   elif p==4 and r is not B:P('VIABILIDAD',(fq if r.get(dF)else fB)if r[bG]!=cq else fE,'Rendimiento real: sin datos','Selectividad: sin datos','Limitante: '+','.join(r[ct]))
   elif p==C(a)-2:P('FICHA',m[K],ao(m),'Masa molar %.3f g/mol'%bB(m),aC(m),'Grupos: '+', '.join(ah(set(g[0]for g in cK(m)))))
 def dW():
  while L:
   k=ui.choose('COMPONENTES',['Anadir componente']+[r[aO][:3]+ai+r[ae][K]for r in E])
   if k is B:return
   if k==0:bd();continue
   r=E[k-1];m=r[ae];P('COMPONENTE',m[K],ao(m),r[aO],'Cantidad %.4g mol'%r[aN],'Masa %.4g g'%(r[aN]*bB(m)));j=ui.choose(r[ae][K],[eU,fb,fi,'Quitar',fr,fy,dD])
   if j==0:br(r[ae],ui)
   elif j==1:cP(r[ae],ui)
   elif j==2:
    x=bj('Nueva cantidad mol',.000001,1000000)
    if x is not B:r[aN]=x
   elif j==3:E.pop(k-1)
   elif j==4:bE(r[ae]);P(eS,fg)
   elif j==5:df(r[ae])
 def cE():
  a=['T','P','pH',dI,dE]
  while L:
   P('CONDICIONES',fD%O['T'],'P: %.4g bar'%O['P'],fH%O['pH'],fo+O[dI],fk+O[dE]);k=ui.choose('EDITAR CONDICIONES',['Cambiar temperatura','Cambiar presion','Cambiar pH','Cambiar disolvente','Cambiar catalizador'])
   if k is B:return
   if k<3:
    x=bj(a[k],(1,.00001,0)[k],(5000,10000,14)[k])
    if x is not B:O[a[k]]=x
   else:
    x=ui.keyboard(a[k],ab)
    if x:O[a[k]]=x
 def ee(r):
  d=r.setdefault(eZ,{})
  for k in('dh','ds','ea','A'):d.setdefault(k,B)
  while L:
   P('DATOS DE ENERGIA','dH0 kJ/mol: '+J(d['dh']),'dS0 J/(mol K): '+J(d['ds']),'Ea kJ/mol: '+J(d['ea']),'A: '+J(d['A']),'Datos de usuario.');p=ui.choose('EDITAR ENERGIA',['Introducir dH','Introducir dS','Introducir Ea','Introducir A'])
   if p is B:return
   k=('dh','ds','ea','A')[p];x=bj(k,1e-20 if p==3 else(0 if p==2 else-1e8),1e12)
   if x is not B:d[k]=x
 def bQ(r):
  def aK():bZ(ui,eF(r,E,O))
  if not r.get(bF):cj(r)
  aK()
  while L:
   n=ui.choose('ACCIONES DE REACCION',['Resultados','Abrir productos','Abrir reactivos','Cambiar conversion','Editar energia','Etapas 3D','Guardar reaccion','Encadenar producto','Editar condiciones','Buscar termodinamica','Elegir metodo',fl])
   if n is B:return
   if n==0:aK()
   elif n in(1,2):
    U=r[af if n==1 else aj];k=ui.choose(fx if n==1 else fz,[m[K]for m,c in U])
    if k is not B:em(U[k][0],r if n==1 else B)
   elif n==3:
    f=bj('Conversion supuesta % (0-100)',0,100)
    if f is not B:r[eX]=f/100;aK()
   elif n==4:ee(r);r[dG]=4;aK()
   elif n==5:
    j=ui.choose('ETAPAS (NO MECANISMO)',['Reactivos iniciales','Productos finales'])
    if j is not B:br(bP(r[aj]if j==0 else r[af]),ui)
   elif n==6:
    bs(bV('r'),{eY:r,eW:O,eV:E});P(eS,'Historial microSD')
   elif n==7:
    j=ui.choose('ENCADENAR',[m[K]for m,c in r[af]])
    if j is not B:
     m,c=r[af][j];q=r[cs]*c*r.get(eX,1.)
     if q<=0:P('Sin producto','Conversion cero');continue
     if ui.choose('Nueva etapa?',['Cancelar','Usar como reactivo'])==1:
      bE(m);bs(bV('r'),{eY:r,eW:O,eV:E});E[:]=[{ae:m,aO:bt,aN:q}];return
   elif n==8:cE();aK()
   elif n==9:
    aS=cj(r,L,lambda X:ui.screen(fh+X[:27]));r[dG]=0;P('DATOS TERMODINAMICOS','Cache microSD: '+J(aP(1 for n,c,ar,p in r[bF]if p))+' registros','Gas; sin rendimiento','Incidencias: '+(', '.join(aS)or 'ninguna'));aK()
   elif n==10:
    k=ui.choose('METODO',bw)
    if k is not B:
     r[dG]=k
     if k<=1:cj(r,L,lambda X:ui.screen(fh+X[:27]))
     aK()
   elif n==11:bZ(ui,cG(r))
 def cb(f=ab,bygroup=ab):
  a=B
  if f:
   d=ah(set(r[1]for r in aZ));k=ui.choose('TIPO DE REACCION',d)
   if k is B:return
   a=d[k]
  b=cJ(E,a)if bygroup else dR(E,a)
  if not b and not bygroup:b=cJ(E,a)
  if not b:
   c=[]if bygroup else es(E,a)
   if c:
    k=ui.choose('FALTAN REACTIVOS',[x[0][0]for x in c])
    if k is not B:
     r,e=c[k];l,p=cg(r);P('REACTIVOS NECESARIOS',aR(l)+' => '+aR(p),*['Falta '+x for x in e])
   else:P('Sin regla local','No implica imposibilidad','Usa catalogo o manual')
   return
  k=ui.choose('CANDIDATAS',[r[K]+(' | grupo' if r.get(dF)else ' | regla')for r in b])
  if k is not B:bQ(b[k])
 def eq():
  U=[(r[ae],1)for r in E if r[aO]==bt]
  if not U:raise F('Anade reactivos')
  d=bP(U);m=d;b=[d]
  while L:
   j=ui.choose('EDICION MANUAL',['Consultar valencias',eU,'Cambiar enlace','Restaurar','Validar productos',dD,'Visor pasos manuales'])
   if j is B or j==5:return
   if j==0:P('VALIDACION',aC(m),ao(m))
   elif j==1:br(m,ui)
   elif j==2:
    f=[J(i+1)+ai+a[0]for i,a in W(m[N])];i=ui.choose('ATOMO 1',f)
    if i is B:continue
    k=ui.choose('ATOMO 2',f)
    if k is B:continue
    o=ui.choose('ORDEN',['Romper','Simple','Doble','Triple'])
    if o is not B:
     m=ed(m,i,k,o)
     if C(b)<20:b.append(m)
   elif j==3:m=d;b=[d]
   elif j==6:
    k=ui.choose('PASOS MANUALES',['Ver paso '+J(i)for i,v in W(b)])
    if k is not B:br(b[k],ui)
   elif j==4:
    if aC(m)!=cr:P('No validado',aC(m));continue
    h=dl(m);e=aU([(p,1)for p in h]);M=aU(U)
    if aD(M)!=aD(e):raise F(ff)
    if bn(M,e):
     P(fC,'Reactivos iguales','Edita enlaces o predice');continue
    g=au(aP(x[aN]for x in E if x[aO]==bt and aL(x[ae],a))/c for a,c in M);bQ({K:'Transformacion manual',bG:cq,aj:M,af:e,cs:g,ct:['Modelo manual'],dH:'Valencias OK; viabilidad no demostrada',fa:[]})
 def el():
  a=ah(f for f in os.listdir(aH)if f.startswith('r')and f.endswith(co)and f[1:-5].isdigit())
  if not a:P('Historial vacio');return
  k=ui.choose('HISTORIAL',a)
  if k is not B:
   v=ce(a[k]);r=v[eY]
   if r[bG]==cq and bn(r[aj],r[af]):
    P(fC,'Historial sin cambios','Reaccion no validada');return
   O.update(v[eW]);E[:]=v[eV];bQ(r)
 def dS():
  a=ah(set(r[1]for r in aZ));k=ui.choose('CATALOGO',a)
  if k is B:return
  b=[r for r in aZ if r[1]==a[k]];k=ui.choose('ECUACIONES LOCALES',[r[0]for r in b])
  if k is B:return
  r=b[k];l,p=cg(r);P(r[0],aR(l),'=> '+aR(p),*[J(c)+ai+m[K]for m,c in l+p],r[4])
 while L:
  j=ui.choose('REACCIONES V0.6',['Componentes (%d)'%C(E),'Prediccion automatica','Elegir tipo reaccion','Manual: cambiar enlaces',fm,'Historial SD','Salir','Catalogo de reacciones','Por grupos funcionales'])
  if j is B or j==6:return L
  try:
   if j==0:dW()
   elif j==1:cb()
   elif j==2:cb(L)
   elif j==3:eq()
   elif j==4:cE()
   elif j==5:el()
   elif j==7:dS()
   elif j==8:cb(bygroup=L)
  except bu as e:P('Aviso',J(e))
  gc.collect()
