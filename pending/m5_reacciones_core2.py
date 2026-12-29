import M5,os,json,time,math,gc
ROOT='/sd/M5Chem'
LIMIT=40
VAL={'H':1,'C':4,'N':3,'O':2,'F':1,'Cl':1,'Br':1,'I':1,'S':2,'P':3,'B':3,'Si':4}
COL={'H':0xf0f0f0,'C':0x8795a3,'N':0x5577ff,'O':0xff4747,'S':0xffd047,'Cl':0x52d678,'F':0x84d450}
BG=0x172333
def mount():
 import core_payload
 if not core_payload.mount_sd():raise ValueError('Monta microSD desde Builder')
 try:os.mkdir(ROOT)
 except OSError:pass
def model(n,a,b):return {'name':str(n)[:32],'atoms':a,'bonds':b}
def graph(m):
 if not isinstance(m,dict):raise ValueError('Modelo invalido')
 a=m['atoms'];b=m['bonds']
 if not 1<=len(a)<=LIMIT or len(b)>100:raise ValueError('Maximo 40 atomos/100 enlaces')
 v=[[] for _ in a];pairs=set()
 for s,x,y,z in a:
  if s not in VAL or not all(-1000<=q<=1000 for q in (x,y,z)):raise ValueError('Atomo no admitido')
 for i,j,o in b:
  if type(i)!=int or type(j)!=int or not 0<=i<len(a) or not 0<=j<len(a) or i==j or o not in (1,2,3,4):raise ValueError('Enlace invalido')
  p=(min(i,j),max(i,j))
  if p in pairs:raise ValueError('Enlace duplicado')
  pairs.add(p);v[i].append((j,o));v[j].append((i,o))
 return v
def status(m):
 v=graph(m);missing=0
 for i,a in enumerate(m['atoms']):
  x=sum(1.5 if o==4 else o for j,o in v[i]);target=VAL[a[0]]
  if x>target+.001:return 'Valencia excedida '+a[0]+str(i+1)
  if abs(x-target)>.001:missing+=1
 return 'Valencias completas' if not missing else 'Valencia incompleta: '+str(missing)
def counts(m):
 d={}
 for a in m['atoms']:d[a[0]]=d.get(a[0],0)+1
 return d
def formula(m):
 d=counts(m);keys=sorted(d)
 if 'C' in d:keys=['C']+(['H'] if 'H' in d else [])+[x for x in keys if x not in ('C','H')]
 return ''.join(k+(str(d[k]) if d[k]>1 else '') for k in keys)
def read(name):
 with open(ROOT+'/'+name) as f:s=f.read(24001)
 if len(s)>24000:raise ValueError('Archivo demasiado grande')
 return json.loads(s)
def write(name,obj):
 tmp=ROOT+'/'+name+'.tmp';dest=ROOT+'/'+name
 with open(tmp,'w') as f:json.dump(obj,f)
 if name=='abrir.json':
  try:os.remove(dest)
  except OSError:pass
 os.rename(tmp,dest)
 if hasattr(os,'sync'):os.sync()
def fresh(prefix):
 files=os.listdir(ROOT);i=1
 while prefix+str(i)+'.json' in files:i+=1
 return prefix+str(i)+'.json'
def save_mol(m):
 graph(m);name=fresh('m');write(name,m);return name
def shared():
 rows=[]
 for f in sorted(os.listdir(ROOT)):
  if f.startswith('m') and f.endswith('.json') and f[1:-5].isdigit():
   try:
    m=read(f);graph(m);rows.append(m)
   except Exception:pass
 return rows
TEMPLATES=[
('Agua','O',[]),('Dioxido de carbono','O C O',[(0,1,2),(1,2,2)]),
('Acido carbonico','O C O O',[(0,1,1),(1,2,2),(1,3,1)]),
('Hidrogeno','H H',[(0,1,1)]),('Eteno','C C',[(0,1,2)]),('Etano','C C',[(0,1,1)]),
('Etanol','C C O',[(0,1,1),(1,2,1)]),('Acido acetico','C C O O',[(0,1,1),(1,2,2),(1,3,1)]),
('Acetato de etilo','C C O O C C',[(0,1,1),(1,2,2),(1,3,1),(3,4,1),(4,5,1)]),
('Metanol','C O',[(0,1,1)]),('Acetato de metilo','C C O O C',[(0,1,1),(1,2,2),(1,3,1),(3,4,1)]),
('Oxigeno','O O',[(0,1,2)]),
('Metano','C',[]),('Metanal','C O',[(0,1,2)]),
('Acido formico','C O O',[(0,1,2),(0,2,1)]),
('Etanal','C C O',[(0,1,1),(1,2,2)]),
('Propeno','C C C',[(0,1,2),(1,2,1)]),
('Propano','C C C',[(0,1,1),(1,2,1)]),
('Propan-2-ol','C C C O',[(0,1,1),(1,2,1),(1,3,1)]),
('Propanona','C C C O',[(0,1,1),(1,2,1),(1,3,2)]),
('Propan-1-ol','C C C O',[(0,1,1),(1,2,1),(2,3,1)]),
('Propanal','C C C O',[(0,1,1),(1,2,1),(2,3,2)]),
('Acido propanoico','C C C O O',[(0,1,1),(1,2,1),(2,3,2),(2,4,1)]),
('Formiato de metilo','C O O C',[(0,1,2),(0,2,1),(2,3,1)]),
('Formiato de etilo','C O O C C',[(0,1,2),(0,2,1),(2,3,1),(3,4,1)])]
def preset(k):
 n,text,b=TEMPLATES[k];ss=text.split();b=b[:];a=[]
 for i,s in enumerate(ss):a.append((s,1.35*i,.35*(i%2),0.))
 if k==1:a=[('O',-1.16,0,0),('C',0,0,0),('O',1.16,0,0)]
 if k==3:a=[('H',-.37,0,0),('H',.37,0,0)]
 if k==11:a=[('O',-.60,0,0),('O',.60,0,0)]
 dirs=[(.33,.94,0),(.33,-.47,.81),(.33,-.47,-.81),(-1,0,0)]
 for i,s in enumerate(ss):
  if s=='H':continue
  miss=int(VAL[s]-sum(o for x,y,o in b if i in (x,y)))
  for j in range(miss):
   _,x,y,z=a[i];dx,dy,dz=dirs[(j+i)%4]
   b.append((i,len(a),1));a.append(('H',x+dx,y+dy,z+dz))
 if k==0:a=[('O',0,0,0),('H',.758,.586,0),('H',-.758,.586,0)]
 return model(n,a,b)
def same(a,b):
 if counts(a)!=counts(b):return False
 va=graph(a);vb=graph(b)
 def sig(m,v,i):
  return (m['atoms'][i][0],tuple(sorted((m['atoms'][j][0],o) for j,o in v[i])))
 sa=[sig(a,va,i) for i in range(len(va))];sb=[sig(b,vb,i) for i in range(len(vb))]
 opts=[[j for j,s in enumerate(sb) if s==x] for x in sa]
 if any(not x for x in opts):return False
 order=sorted(range(len(va)),key=lambda i:len(opts[i]))
 ma={};used=set();steps=[0];ea=[dict(v) for v in va];eb=[dict(v) for v in vb]
 def visit(k):
  if k==len(order):return True
  i=order[k]
  for j in opts[i]:
   steps[0]+=1
   if steps[0]>10000:raise ValueError('Identidad compleja: limite')
   if j in used or any(ea[i].get(x,0)!=eb[j].get(y,0) for x,y in ma.items()):continue
   ma[i]=j;used.add(j)
   if visit(k+1):return True
   used.remove(j);del ma[i]
  return False
 return visit(0)
RULES=[
('Hidratacion eteno','Adicion',[(4,1),(0,1)],[(6,1)],'Modelo global; no mecanismo ni rendimiento'),
('Hidrogenacion eteno','Adicion',[(4,1),(3,1)],[(5,1)],'Modelo global; depende de las condiciones'),
('Esterificacion etilo','Esterificacion',[(7,1),(6,1)],[(8,1),(0,1)],'Equilibrio; no garantiza conversion completa'),
('Hidrolisis ester etilo','Hidrolisis',[(8,1),(0,1)],[(7,1),(6,1)],'Transformacion inversa idealizada'),
('Esterificacion metilo','Esterificacion',[(7,1),(9,1)],[(10,1),(0,1)],'Equilibrio; rendimiento no estimado'),
('Hidrolisis ester metilo','Hidrolisis',[(10,1),(0,1)],[(7,1),(9,1)],'Transformacion inversa idealizada'),
('Hidratacion CO2','Inorganica',[(1,1),(0,1)],[(2,1)],'Equilibrio acuoso; especiacion no modelada'),
('Deshidratacion carbonico','Inorganica',[(2,1)],[(1,1),(0,1)],'Equilibrio acuoso; especiacion no modelada'),
('Formacion de agua','Inorganica',[(3,2),(11,1)],[(0,2)],'Ecuacion global, no procedimiento experimental'),
('Deshidratacion etanol','Eliminacion',[(6,1)],[(4,1),(0,1)],'Depende del medio; no es espontanea por defecto'),
('Hidratacion propeno','Adicion',[(16,1),(0,1)],[(18,1)],'Producto regioselectivo idealizado'),
('Hidrogenacion propeno','Adicion',[(16,1),(3,1)],[(17,1)],'Ecuacion global; depende de las condiciones'),
('Deshidratacion propan-2-ol','Eliminacion',[(18,1)],[(16,1),(0,1)],'Depende del medio'),
('Deshidratacion propan-1-ol','Eliminacion',[(20,1)],[(16,1),(0,1)],'Depende del medio'),
('Oxidacion metanol','Oxidacion',[(9,2),(11,1)],[(13,2),(0,2)],'Oxidacion parcial idealizada; selectividad abierta'),
('Oxidacion etanol','Oxidacion',[(6,2),(11,1)],[(15,2),(0,2)],'Oxidacion parcial idealizada; selectividad abierta'),
('Oxidacion etanal','Oxidacion',[(15,2),(11,1)],[(7,2)],'Ecuacion global'),
('Oxidacion metanal','Oxidacion',[(13,2),(11,1)],[(14,2)],'Ecuacion global'),
('Oxidacion propan-2-ol','Oxidacion',[(18,2),(11,1)],[(19,2),(0,2)],'Oxidacion parcial idealizada'),
('Oxidacion propan-1-ol','Oxidacion',[(20,2),(11,1)],[(21,2),(0,2)],'Oxidacion parcial idealizada'),
('Oxidacion propanal','Oxidacion',[(21,2),(11,1)],[(22,2)],'Ecuacion global'),
('Reduccion etanal','Reduccion',[(15,1),(3,1)],[(6,1)],'Ecuacion global; condiciones no modeladas'),
('Reduccion propanona','Reduccion',[(19,1),(3,1)],[(18,1)],'Ecuacion global; condiciones no modeladas'),
('Reduccion propanal','Reduccion',[(21,1),(3,1)],[(20,1)],'Ecuacion global; condiciones no modeladas'),
('Esterificacion formiato metilo','Esterificacion',[(14,1),(9,1)],[(23,1),(0,1)],'Equilibrio; rendimiento no estimado'),
('Hidrolisis formiato metilo','Hidrolisis',[(23,1),(0,1)],[(14,1),(9,1)],'Equilibrio; especiacion no modelada'),
('Esterificacion formiato etilo','Esterificacion',[(14,1),(6,1)],[(24,1),(0,1)],'Equilibrio; rendimiento no estimado'),
('Hidrolisis formiato etilo','Hidrolisis',[(24,1),(0,1)],[(14,1),(6,1)],'Equilibrio; especiacion no modelada'),
('Combustion metano','Combustion',[(12,1),(11,2)],[(1,1),(0,2)],'Balance global completo idealizado'),
('Combustion etanol','Combustion',[(6,1),(11,3)],[(1,2),(0,3)],'Balance global completo idealizado')]
def tally(parts):
 d={}
 for m,c in parts:
  for x,n in counts(m).items():d[x]=d.get(x,0)+n*c
 return d
def rule_eq(r):
 left=[(preset(i),c) for i,c in r[2]];right=[(preset(i),c) for i,c in r[3]]
 if tally(left)!=tally(right):raise ValueError('Regla no balanceada')
 return left,right
def identify(m):
 for i in range(len(TEMPLATES)):
  if same(m,preset(i)):return i
 return None
def inventory(rows):
 avail={};models={}
 for row in rows:
  if row['role']!='Reactivo':continue
  m=row['mol']
  if status(m)!='Valencias completas':continue
  i=identify(m)
  if i is not None:
   avail[i]=avail.get(i,0)+row['mol_n']
   if i not in models:models[i]=m
 return avail,models
def candidates(rows,family=None):
 avail,models=inventory(rows)
 results=[]
 for r in RULES:
  if family and r[1]!=family:continue
  if all(avail.get(i,0)>0 for i,c in r[2]):
   extent=min(avail[i]/c for i,c in r[2]);l,p=rule_eq(r)
   l=[(models[i],c) for i,c in r[2]]
   lim=[TEMPLATES[i][0] for i,c in r[2] if abs(avail[i]/c-extent)<1e-8]
   results.append({'name':r[0],'family':r[1],'left':l,'right':p,'extent':extent,'limit':lim,'note':r[4],'unused':[TEMPLATES[i][0] for i in avail if i not in [k for k,c in r[2]]]})
 return results
def missing_rules(rows,family=None):
 avail,_=inventory(rows);out=[]
 for r in RULES:
  if family and r[1]!=family:continue
  missing=[TEMPLATES[i][0] for i,c in r[2] if not avail.get(i,0)]
  if missing and len(missing)<len(r[2]):out.append((r,missing))
 return out
MASS={'H':1.008,'C':12.011,'N':14.007,'O':15.999,'F':18.998,'Cl':35.45,'Br':79.904,'I':126.904,'S':32.06,'P':30.974,'B':10.81,'Si':28.085}
def molar_mass(m):
 return sum(MASS[a[0]] for a in m['atoms'])
def grouped(parts):
 out=[]
 for m,c in parts:
  for i,(old,n) in enumerate(out):
   if same(m,old):
    out[i]=(old,n+c);break
  else:out.append((m,c))
 return out
def same_species(left,right):
 l=grouped(left);r=grouped(right)
 return len(l)==len(r) and all(any(c==d and same(m,n) for n,d in r) for m,c in l)
def residuals(r,rows,fraction):
 out=[]
 for m,n in grouped([(x['mol'],x['mol_n']) for x in rows if x['role']=='Reactivo']):
  used=sum(c*r['extent']*fraction for x,c in r['left'] if same(x,m))
  out.append((m,max(0.,n-used)))
 return out
def equation(parts):return ' + '.join((str(c)+' ' if c!=1 else '')+formula(m) for m,c in parts)
def thermo(T,dh,ds,ea=None,A=None):
 if not 0<T<=5000:raise ValueError('Temperatura invalida')
 dg=dh-T*ds/1000;logk=-dg*1000/(8.314462618*T*math.log(10))
 lograte=None
 if ea is not None and A is not None:
  if ea<0 or A<=0:raise ValueError('Ea/A invalidos')
  lograte=math.log10(A)-ea*1000/(8.314462618*T*math.log(10))
 return dg,logk,lograte
def combine(parts):
 a=[];b=[];xoff=0.
 for m,c in parts:
  for _ in range(c):
   base=len(a);xx=[q[1] for q in m['atoms']];lo=min(xx);hi=max(xx)
   for s,x,y,z in m['atoms']:a.append((s,x-lo+xoff,y,z))
   b.extend((i+base,j+base,o) for i,j,o in m['bonds'])
   xoff+=hi-lo+2.6
 m=model('Conjunto',a,b);graph(m);return m
def split(m):
 v=graph(m);left=set(range(len(v)));out=[]
 while left:
  start=min(left);seen={start};todo=[start]
  while todo:
   for j,o in v[todo.pop()]:
    if j not in seen:seen.add(j);todo.append(j)
  left-=seen;ids=sorted(seen);mp={i:k for k,i in enumerate(ids)}
  part=model('Producto '+str(len(out)+1),[m['atoms'][i] for i in ids],[(mp[i],mp[j],o) for i,j,o in m['bonds'] if i in seen and j in seen])
  k=identify(part)
  part['name']=TEMPLATES[k][0] if k is not None else 'Sin identificar '+formula(part)
  out.append(part)
 return out
def edit_bond(m,i,j,o):
 if i==j:raise ValueError('Atomos iguales')
 b=[(a,c,v) for a,c,v in m['bonds'] if {a,c}!={i,j}]
 if o:b.append((i,j,o))
 new=model(m['name'],m['atoms'][:],b);st=status(new)
 if st.startswith('Valencia excedida'):raise ValueError(st)
 return new
ONLINE_NAMES=('water','carbon%20dioxide','carbonic%20acid','hydrogen','ethene','ethane','ethanol','acetic%20acid','ethyl%20acetate','methanol','methyl%20acetate','oxygen','methane','formaldehyde','formic%20acid','acetaldehyde','propene','propane','isopropanol','acetone','1-propanol','propanal','propionic%20acid','methyl%20formate','ethyl%20formate')
def online_reference(m):
 import requests
 k=None
 for i in range(len(TEMPLATES)):
  if same(m,preset(i)):k=i;break
 if k is None:raise ValueError('Usa identificacion en Mol 3D')
 url='https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/'+ONLINE_NAMES[k]+'/property/Title,MolecularFormula,MolecularWeight/JSON'
 response=None
 try:
  response=requests.get(url,timeout=12,headers={'Accept-Encoding':'identity'})
  if response.status_code!=200:raise ValueError('PubChem HTTP '+str(response.status_code))
  data=bytearray()
  while True:
   b=response.raw.read(512)
   if not b:break
   data.extend(b)
   if len(data)>6000:raise ValueError('Respuesta grande')
  rows=json.loads(bytes(data).decode())['PropertyTable']['Properties']
  if not rows or rows[0]['MolecularFormula']!=formula(m):raise ValueError('Formula no coincide')
  return rows[0]
 finally:
  if response is not None:response.close()
  gc.collect()
def launch_molecule(m,ui):
 import manager,builder_storage
 save_mol(m);write('abrir.json',m);gc.collect()
 n='m5_moleculas_core2'
 if n in manager.listar():ok=manager.ejecutar(n)
 elif n in builder_storage.sd_signed():ok=builder_storage.ejecutar_sd(n)
 else:raise ValueError('Instala Moleculas V0.5; guardada SD')
 if ok is False:raise ValueError('No abre Mol 3D; guardada en SD')
def viewer(m,ui):
 lcd=M5.Lcd;aa=m['atoms'];bb=m['bonds']
 center=[sum(a[k] for a in aa)/len(aa) for k in (1,2,3)]
 rr=max([math.sqrt(sum((a[k+1]-center[k])**2 for k in range(3))) for a in aa]+[.6])
 yaw=.4;pitch=.25;last=None;dirty=True;now=time.ticks_ms()
 ui.screen(m['name'][:31]);ui.button('VOLVER',8,204,304,30)
 def draw():
  cy=math.cos(yaw);sy=math.sin(yaw);cp=math.cos(pitch);sp=math.sin(pitch);p=[]
  for s,x,y,z in aa:
   x-=center[0];y-=center[1];z-=center[2];u=x*cy+z*sy;w=z*cy-x*sy;v=y*cp-w*sp;d=w*cp+y*sp
   p.append((int(160+u*68/rr),int(113-v*68/rr),d))
  lcd.fillRect(0,30,320,165,BG)
  for i,j,o in bb:
   x,y,_=p[i];u,v,_=p[j];lcd.drawLine(x,y,u,v,0xb0becb)
   if o>1:lcd.drawLine(x+2,y,u+2,v,0x829bad)
  for i in sorted(range(len(p)),key=lambda i:p[i][2]):
   x,y,d=p[i];s=aa[i][0];r=4 if s=='H' else 8
   lcd.fillCircle(x,y,r,COL.get(s,0xc0ad87))
 while M5.Touch.getCount():M5.update();time.sleep_ms(10)
 while True:
  M5.update()
  if M5.Touch.getCount():
   pt=M5.Touch.getTouchPointRaw(0);x,y=pt[0],pt[1]
   if last is None and 204<=y<234:
    while M5.Touch.getCount():M5.update();time.sleep_ms(10)
    ui.flash_button('VOLVER',8,204,304,30);return
   if last and y<195:
    yaw+=(x-last[0])*.012;pitch+=(y-last[1])*.012;dirty=True
   last=(x,y)
  else:last=None
  if dirty and time.ticks_diff(time.ticks_ms(),now)>=30:
   draw();dirty=False;now=time.ticks_ms()
  time.sleep_ms(5)
INK=0xf0f5ff
MUTED=0x9eb3c8
CYAN=0x72d9f5
GREEN=0x7fdda6
AMBER=0xffcf77
def txt(s,x,y,col=INK):
 lcd=M5.Lcd;lcd.setTextSize(1);lcd.setTextColor(col,BG);lcd.drawString(str(s),x,y)
def wrap(s,width=40):
 out=[]
 while len(s)>width:
  k=s.rfind(' ',0,width+1)
  if k<1:k=width
  out.append(s[:k]);s=s[k:].lstrip()
 out.append(s)
 return out
def block(title,lines):
 flat=[]
 for s in lines:flat.extend(wrap(str(s)))
 return [(title,flat[i:i+9]) for i in range(0,max(1,len(flat)),9)]
def nav():
 while M5.Touch.getCount():M5.update();time.sleep_ms(10)
 while True:
  M5.update()
  if M5.BtnA.wasPressed():return -1
  if M5.BtnB.wasPressed():return 0
  if M5.BtnC.wasPressed():return 1
  if M5.Touch.getCount():
   p=M5.Touch.getTouchPointRaw(0);x,y=p[0],p[1]
   while M5.Touch.getCount():M5.update();time.sleep_ms(10)
   if 204<=y<240:return -1 if x<80 else (1 if x>=240 else 0)
  time.sleep_ms(15)
def pages(ui,pp):
 i=0;lcd=M5.Lcd
 while True:
  title,body=pp[i];lcd.fillScreen(BG);txt(title[:32],8,8,CYAN)
  txt('%d/%d'%(i+1,len(pp)),272,8,MUTED);lcd.drawLine(8,26,312,26,0x40556b)
  if callable(body):body()
  else:
   for j,s in enumerate(body):txt(s,8,36+18*j)
  ui.button('< A',8,204,65,30,0x315875 if i else 0x30445a)
  ui.button('B  VOLVER',85,204,150,30)
  ui.button('C >',247,204,65,30,0x315875 if i+1<len(pp) else 0x30445a)
  move=nav()
  if not move:ui.flash_button('B  VOLVER',85,204,150,30);return
  n=max(0,min(len(pp)-1,i+move))
  if n!=i:
   if move<0:ui.flash_button('< A',8,204,65,30)
   else:ui.flash_button('C >',247,204,65,30)
   i=n
def balance_rows(r,rows,fraction):
 out=[]
 def insert(m,q,k):
  for a,v in out:
   if same(a,m):v[k]+=q;return
  v=[0.,0.,0.];v[k]=q;out.append((m,v))
 for x in rows:
  if x['role']=='Reactivo':insert(x['mol'],x['mol_n'],0)
 for k,key in ((1,'left'),(2,'right')):
  for m,c in r[key]:insert(m,c*r['extent']*fraction,k)
 return [(m,(v[0],v[1],v[2],max(0.,v[0]-v[1]+v[2]))) for m,v in out]
def table_page(data,f,grams=False):
 lcd=M5.Lcd;
 for i,t in enumerate(('Inicio','Consume','Produce','Final')):txt(t,8+i*78,33,MUTED)
 for i,(m,v) in enumerate(data):
  y=53+i*45;txt(m['name'][:31],8,y,CYAN)
  for j,q in enumerate(v):txt('%.4g'%(q*(molar_mass(m) if grams else 1)),8+j*78,y+18)
  lcd.drawLine(8,y+34,312,y+34,0x40556b)
 txt('Conversion supuesta %.1f%%'%(f*100),8,189,AMBER)
def sketch(m,x,y):
 lcd=M5.Lcd;aa=m['atoms']
 raw=[(a[1]+.3*a[3],a[2]+.3*a[3]) for a in aa]
 lo=min(a[0] for a in raw);hi=max(a[0] for a in raw)
 ly=min(a[1] for a in raw);hy=max(a[1] for a in raw)
 z=min(88/max(.5,hi-lo),22/max(.5,hy-ly))
 pts=[(int(x+(u-(lo+hi)/2)*z),int(y-(v-(ly+hy)/2)*z)) for u,v in raw]
 for i,j,o in m['bonds']:
  u,v=pts[i];a,b=pts[j];lcd.drawLine(u,v,a,b,0xaabbd0)
  if o>1:lcd.drawLine(u,v+2,a,b+2,0xaabbd0)
 for i,(u,v) in enumerate(pts):
  sym=aa[i][0];lcd.fillCircle(u,v,2 if sym=='H' else 4,COL.get(sym,AMBER))
def diagram(r):
 lcd=M5.Lcd;txt('REACTIVOS',9,34,CYAN);txt('PRODUCTOS',190,34,GREEN)
 l=r['left'];p=r['right']
 for side,x,c in ((l,8,CYAN),(p,185,GREEN)):
  for i,(m,n) in enumerate(side[:2]):
   y=52+i*65;txt((str(n)+' ' if n!=1 else '')+formula(m),x,y,c)
   txt(m['name'][:18],x,y+14,MUTED);sketch(m,x+60,y+44)
  if len(side)>2:txt('Mas en ecuacion',x,176,AMBER)
 lcd.drawLine(140,106,177,106,AMBER);lcd.drawLine(169,99,177,106,AMBER);lcd.drawLine(169,113,177,106,AMBER)
 txt('Balance atomico OK' if tally(l)==tally(p) else 'Balance incorrecto',8,187,GREEN)
def energy_plot(dg):
 lcd=M5.Lcd;txt('Gibbs estandar relativo',8,35)
 txt('dG0 = %.4g kJ/mol'%dg,8,55,CYAN)
 y1=115 if dg>=0 else 89;y2=89 if dg>0 else (141 if dg<0 else y1)
 lcd.drawLine(25,y1,125,y1,CYAN);lcd.drawLine(195,y2,295,y2,GREEN)
 lcd.drawLine(125,y1,195,y2,MUTED)
 txt('Reactivos',25,y1+8);txt('Productos',195,y2+8)
 txt('Niveles relativos; no mecanismo',8,187,AMBER)
def report_pages(r,rows,cond):
 f=r.get('conversion',1.);data=balance_rows(r,rows,f)
 pp=[(r['name'],lambda:diagram(r))]
 pp+=block('Ecuacion y alcance',[equation(r['left']),'=> '+equation(r['right']),r['note'],'Reactivo limitante: '+', '.join(r['limit']),'No es rendimiento predicho'])
 for grams in (False,True):
  for i in range(0,len(data),3):
   part=data[i:i+3]
   pp.append(('Balance (g)' if grams else 'Balance (mol)',lambda part=part,grams=grams:table_page(part,f,grams)))
 mass=[sum(v[j]*molar_mass(m) for m,v in data) for j in range(4)]
 pp+=block('Conservacion de masa',['Inicial: %.5g g'%mass[0],'Consumida: %.5g g'%mass[1],'Producida: %.5g g'%mass[2],'Final total: %.5g g'%mass[3],'Sobrante reactivos: %.5g g'%(mass[0]-mass[1]),'Diferencia balance: %.4g g'%(mass[3]-mass[0]),'Catalizador y disolvente excluidos.'])
 pp+=block('Condiciones',['Temperatura: %.4g K'%cond['T'],'Presion: %.4g bar'%cond['P'],'pH: %.4g'%cond['pH'],'Disolvente: '+cond['solvent'],'Catalizador: '+cond['catalyst'],'Registradas; sin modelo de efecto P/pH.'])
 d=r.get('thermo',{})
 dh,ds,ea,A=[d.get(k) for k in ('dh','ds','ea','A')]
 lines=['T: %.4g K'%cond['T']]
 if dh is not None and ds is not None:
  dg,lk,lr=thermo(cond['T'],dh,ds,ea,A)
  lines+=['dH0: %.4g kJ/mol'%dh,'dS0: %.4g J/(mol K)'%ds,'dG0: %.4g kJ/mol'%dg,'log10 K: %.4g'%lk]
  if lr is not None:lines+=['log10 k: %.4g'%lr]
  lines+=['Datos del usuario; dH/dS constantes.']
 else:lines+=['Sin datos termodinamicos.','Usa Editar datos de energia.']
 if ea is not None:lines+=['Ea: %.4g kJ/mol'%ea]
 if A is not None:lines+=['Factor A: %.4g'%A]
 pp+=block('Energia y cinetica',lines)
 if dh is not None and ds is not None:pp.append(('Diagrama energetico',lambda:energy_plot(dg)))
 pp+=block('Viabilidad',['Regla local compatible' if r['family']!='Manual' else 'Solo validacion estructural','No demuestra viabilidad experimental.','Rendimiento y selectividad: sin datos.','Conversion introducida: %.1f%%'%(100*f)])
 return pp
def ejecutar():
 import wifi_v15 as ui
 mount();rows=[];results=[];selected=None
 cond={'T':298.15,'P':1.,'pH':7.,'solvent':'No definido','catalyst':'No definido'}
 def msg(t,*lines):pages(ui,block(t,lines))
 def num(title,lo,hi):
  s=ui.keyboard(title,False)
  if s is None or s=='':return None
  x=float(s.replace(',','.'))
  if not lo<=x<=hi:raise ValueError('Valor fuera de rango')
  return x
 def select_mol():
  j=ui.choose('ORIGEN',['Biblioteca compartida SD','Modelos locales','Volver'])
  if j==0:
   allm=shared()
   if not allm:raise ValueError('Guarda una molecula en Mol V0.5')
  elif j==1:
   k=ui.choose('MOLECULAS',[t[0] for t in TEMPLATES])
   return None if k is None else preset(k)
  else:return None
  k=ui.choose('MOLECULAS',[m['name']+' '+formula(m) for m in allm])
  return None if k is None else allm[k]
 def add():
  m=select_mol()
  if m is None:return
  roles=['Reactivo','Catalizador','Disolvente']
  j=ui.choose('FUNCION',roles)
  if j is None:return
  x=num('Cantidad mol (ej. 1)',.000001,1000000)
  if x is None:return
  if len(rows)>=8:raise ValueError('Maximo 8 componentes')
  rows.append({'mol':m,'role':roles[j],'mol_n':x})
 def reference(m):
  ui.screen('Consultando PubChem...');p=online_reference(m)
  msg('PUBCHEM | REFERENCIA',str(p.get('Title','')),'CID '+str(p.get('CID','')),'Formula '+p['MolecularFormula'],'Masa '+str(p.get('MolecularWeight',''))+' g/mol','No predice reacciones')
 def inspect_molecule(m,r=None):
  while True:
   opts=['Ver 3D','Abrir Mol 3D','Guardar SD','Referencia PubChem']
   if r is not None:opts.append('Datos de viabilidad')
   opts.append('Consultar ficha molecular')
   opts.append('Volver')
   p=ui.choose(m['name'],opts)
   if p is None or p==len(opts)-1:return
   if p==0:viewer(m,ui)
   elif p==1:launch_molecule(m,ui)
   elif p==2:save_mol(m);msg('Guardada',formula(m))
   elif p==3:reference(m)
   elif p==4 and r is not None:msg('VIABILIDAD','Regla local compatible' if r['family']!='Manual' else 'Solo validacion estructural','Rendimiento real: sin datos','Selectividad: sin datos','Limitante: '+','.join(r['limit']))
   elif p==len(opts)-2:msg('FICHA',m['name'],formula(m),'Masa molar %.3f g/mol'%molar_mass(m),status(m))
 def components():
  while True:
   k=ui.choose('COMPONENTES',['Anadir componente']+[r['role'][:3]+' '+r['mol']['name'] for r in rows])
   if k is None:return
   if k==0:add();continue
   r=rows[k-1];m=r['mol'];msg('COMPONENTE',m['name'],formula(m),r['role'],'Cantidad %.4g mol'%r['mol_n'],'Masa %.4g g'%(r['mol_n']*molar_mass(m)));j=ui.choose(r['mol']['name'],['Ver 3D','Abrir Mol 3D','Cantidad mol','Quitar','Guardar SD','Referencia PubChem','Volver'])
   if j==0:viewer(r['mol'],ui)
   elif j==1:launch_molecule(r['mol'],ui)
   elif j==2:
    x=num('Nueva cantidad mol',.000001,1000000)
    if x is not None:r['mol_n']=x
   elif j==3:rows.pop(k-1)
   elif j==4:save_mol(r['mol']);msg('Guardada','Biblioteca compartida')
   elif j==5:reference(r['mol'])
 def conditions():
  keys=['T','P','pH','solvent','catalyst']
  while True:
   msg('CONDICIONES','T: %.4g K'%cond['T'],'P: %.4g bar'%cond['P'],'pH: %.4g'%cond['pH'],'Disolvente: '+cond['solvent'],'Catalizador: '+cond['catalyst'])
   k=ui.choose('EDITAR CONDICIONES',['Cambiar temperatura','Cambiar presion','Cambiar pH','Cambiar disolvente','Cambiar catalizador'])
   if k is None:return
   if k<3:
    x=num(keys[k],(1,.00001,0)[k],(5000,10000,14)[k])
    if x is not None:cond[keys[k]]=x
   else:
    x=ui.keyboard(keys[k],False)
    if x:cond[keys[k]]=x
 def energy(r):
  d=r.setdefault('thermo',{'dh':None,'ds':None,'ea':None,'A':None})
  while True:
   msg('DATOS DE ENERGIA','dH0 kJ/mol: '+str(d['dh']),'dS0 J/(mol K): '+str(d['ds']),'Ea kJ/mol: '+str(d['ea']),'A: '+str(d['A']),'Datos de usuario, no calculados.')
   p=ui.choose('EDITAR ENERGIA',['Introducir dH','Introducir dS','Introducir Ea','Introducir A'])
   if p is None:return
   k=('dh','ds','ea','A')[p];x=num(k,1e-20 if p==3 else (0 if p==2 else -1e8),1e12)
   if x is not None:d[k]=x
 def detail(r):
  def report():pages(ui,report_pages(r,rows,cond))
  report()
  while True:
   n=ui.choose('ACCIONES DE REACCION',['Consultar resultados','Abrir productos','Abrir reactivos','Cambiar conversion','Editar datos energia','Etapas globales (3D)','Guardar reaccion','Encadenar producto','Editar condiciones'])
   if n is None:return
   if n==0:report()
   elif n in (1,2):
    parts=r['right' if n==1 else 'left']
    k=ui.choose('PRODUCTOS' if n==1 else 'REACTIVOS',[m['name'] for m,c in parts])
    if k is not None:inspect_molecule(parts[k][0],r if n==1 else None)
   elif n==3:
    f=num('Conversion supuesta % (0-100)',0,100)
    if f is not None:r['conversion']=f/100;report()
   elif n==4:energy(r);report()
   elif n==5:
    j=ui.choose('ETAPAS (NO MECANISMO)',['Reactivos iniciales','Productos finales'])
    if j is not None:viewer(combine(r['left'] if j==0 else r['right']),ui)
   elif n==6:
    write(fresh('r'),{'reaction':r,'conditions':cond,'components':rows});msg('Guardada','Historial microSD')
   elif n==7:
    j=ui.choose('ENCADENAR',[m['name'] for m,c in r['right']])
    if j is not None:
     m,c=r['right'][j];q=r['extent']*c*r.get('conversion',1.)
     if q<=0:msg('Sin producto','Conversion cero');continue
     if ui.choose('Nueva etapa?',['Cancelar','Usar producto como reactivo'])==1:
      save_mol(m);write(fresh('r'),{'reaction':r,'conditions':cond,'components':rows});rows[:]=[{'mol':m,'role':'Reactivo','mol_n':q}];return
   elif n==8:conditions();report()
 def predict(directed=False):
  family=None
  if directed:
   families=sorted(set(r[1] for r in RULES))
   k=ui.choose('TIPO DE REACCION',families)
   if k is None:return
   family=families[k]
  options=candidates(rows,family)
  if not options:
   hints=missing_rules(rows,family)
   if hints:
    k=ui.choose('FALTAN REACTIVOS',[x[0][0] for x in hints])
    if k is not None:
     r,missing=hints[k];l,p=rule_eq(r)
     msg('REACTIVOS NECESARIOS',equation(l)+' => '+equation(p),*['Falta '+x for x in missing])
   else:msg('Sin regla local','No implica reaccion imposible','Consulta catalogo o edicion')
   return
  k=ui.choose('CANDIDATAS',[r['name']+' | regla' for r in options])
  if k is not None:detail(options[k])
 def manual():
  parts=[(r['mol'],1) for r in rows if r['role']=='Reactivo']
  if not parts:raise ValueError('Anade reactivos')
  orig=combine(parts);m=orig;stages=[orig]
  while True:
   j=ui.choose('EDICION MANUAL',['Consultar valencias','Ver 3D','Cambiar enlace','Restaurar','Validar productos','Volver','Visor pasos manuales'])
   if j is None or j==5:return
   if j==0:msg('VALIDACION',status(m),formula(m))
   elif j==1:viewer(m,ui)
   elif j==2:
    labels=[str(i+1)+' '+a[0] for i,a in enumerate(m['atoms'])]
    i=ui.choose('ATOMO 1',labels)
    if i is None:continue
    k=ui.choose('ATOMO 2',labels)
    if k is None:continue
    o=ui.choose('ORDEN',['Romper','Simple','Doble','Triple'])
    if o is not None:
     m=edit_bond(m,i,k,o)
     if len(stages)<20:stages.append(m)
   elif j==3:m=orig;stages=[orig]
   elif j==6:
    k=ui.choose('PASOS MANUALES',['Ver paso '+str(i) for i,v in enumerate(stages)])
    if k is not None:viewer(stages[k],ui)
   elif j==4:
    if status(m)!='Valencias completas':msg('No validado',status(m));continue
    products=split(m)
    right=grouped([(p,1) for p in products]);left=grouped(parts)
    if tally(left)!=tally(right):raise ValueError('Balance incorrecto')
    if same_species(left,right):
     msg('Sin transformacion','Los reactivos siguen iguales','Cambia los enlaces o usa prediccion');continue
    extent=min(sum(x['mol_n'] for x in rows if x['role']=='Reactivo' and same(x['mol'],a))/c for a,c in left)
    detail({'name':'Transformacion manual','family':'Manual','left':left,'right':right,'extent':extent,'limit':['Modelo manual'],'note':'Valencias OK; viabilidad no demostrada','unused':[]})
 def history():
  fs=sorted(f for f in os.listdir(ROOT) if f.startswith('r') and f.endswith('.json') and f[1:-5].isdigit())
  if not fs:msg('Historial vacio');return
  k=ui.choose('HISTORIAL',fs)
  if k is not None:
   v=read(fs[k]);r=v['reaction']
   if r['family']=='Manual' and same_species(r['left'],r['right']):
    msg('Sin transformacion','Historial previo sin cambios','No es una reaccion validada');return
   cond.update(v['conditions']);rows[:]=v['components'];detail(r)
 def catalog():
  families=sorted(set(r[1] for r in RULES))
  k=ui.choose('CATALOGO',families)
  if k is None:return
  rr=[r for r in RULES if r[1]==families[k]]
  k=ui.choose('ECUACIONES LOCALES',[r[0] for r in rr])
  if k is None:return
  r=rr[k];l,p=rule_eq(r)
  msg(r[0],equation(l),'=> '+equation(p),*[str(c)+' '+m['name'] for m,c in l+p],r[4])
 while True:
  j=ui.choose('REACCIONES V0.4',['Componentes (%d)'%len(rows),'Prediccion automatica','Elegir tipo reaccion','Manual: cambiar enlaces','Condiciones','Historial SD','Salir','Catalogo de reacciones'])
  if j is None or j==6:return True
  try:
   if j==0:components()
   elif j==1:predict()
   elif j==2:predict(True)
   elif j==3:manual()
   elif j==4:conditions()
   elif j==5:history()
   elif j==7:catalog()
  except Exception as e:msg('Aviso',str(e))
  gc.collect()
