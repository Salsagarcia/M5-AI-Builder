import M5,os,json,time,gc,math
ROOT='/sd/Mareas'
IHM='https://ideihm.covam.es/api-ihm/getmarea?'
NOAA='https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?'
BG=0x102335
PN=0x203b50
W=0xffffff
MU=0x9eb7c9
CY=0x71d9fa
GO=0xffc763
BL=0x315875
GR=0x168447
MOS=['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre']
IPS='71:A Guarda|49:Algeciras|57:Arinaga GC|53:Arrecife|7:Aviles|32:Ayamonte|30:Baiona|47:Barbate|72:Bermeo|2:Bilbao|37:Bonanza|13:Burela|42:Cadiz|22:Camarinas|16:Carino|17:Cedeira|51:Ceuta|39:Chipiona|15:Cillero|46:Conil|20:A Coruna|8:Cudillero|41:El Puerto Santa Maria|18:Ferrol|23:Fisterra|12:Foz|44:Gallineras|6:Gijon|64:Granadilla Tenerife|33:Isla Canela|34:Isla Cristina|43:La Carraca|70:Langosteira|31:Lisboa Portugal|4:Llanes|63:Los Cristianos|61:Los Gigantes|21:Malpica|28:Marin|36:Mazagon|55:Morro Jable|9:Navia|1:Pasajes|58:Pasito Blanco GC|24:Portosin|62:Puerto de la Cruz|67:La Estaca El Hierro|56:Puerto de la Luz GC|59:Puerto de las Nieves|54:Puerto del Rosario|35:Punta Umbria|11:Ribadeo|5:Ribadesella|40:Rota|19:Sada Fontan|14:San Cibrao|45:Sancti Petri|65:San Sebastian Gomera|3:Santander|25:Santa Uxia de Ribeira|27:Sanxenxo|38:Sevilla|50:Sotogrande|66:Santa Cruz La Palma|60:Santa Cruz Tenerife|52:Tanger Marruecos|10:Tapia|48:Tarifa|29:Vigo|26:Vilagarcia'
NPS='9414290:San Francisco CA|8518750:The Battery New York|8443970:Boston MA|9447130:Seattle WA|1612340:Honolulu HI|9410170:San Diego CA|8724580:Key West FL|8665530:Charleston SC|8771450:Galveston TX|9455920:Anchorage AK|9755371:San Juan Puerto Rico|1630000:Apra Harbor Guam|1631428:Pago Bay Guam|1633227:Tanapag Saipan|1770000:Pago Pago Samoa|1820000:Kwajalein Marshall|1890000:Wake Island|1619910:Midway|8638610:Sewells Point Norfolk|TPT2623:Saipan Harbor|TPT2625:Tinian|TPT2627:Rota Islas Marianas'
CANARY=(53,54,55,56,57,58,59,60,61,62,63,64,65,66,67)
def ascii_text(s):
 out=''
 a='áéíóúüñÁÉÍÓÚÜÑ'
 b='aeiouunAEIOUUN'
 for c in str(s):
  i=a.find(c)
  out+=b[i]if i>=0 else(c if 32<=ord(c)<127 else '?')
 return out
def ports(s,prv):
 return[[prv]+r.split(':',1)for r in s.split('|')]
PAPI='https://portus.puertos.es/portussvr/api/'
POEM='https://poem.puertos.es/portus/'
PCHART='https://portus.puertos.es/PortusData/'
PPS='11120,3114,3114:Bilbao|11130,3109,3109:Santander|11210,3108,3108:Gijon-Musel|12110,3215,3215:Ferrol|12130,3219,3219:A Coruna|12140,3214,0:Langosteira|12210,3220,3220:Vilagarcia de Arousa|12220,3223,3223:Marin|12230,3221,3221:Vigo|13120,3329,3329:Huelva|13130,3333,3333:Chipiona-Sevilla|14110,3465,3465:Santa Cruz de la Palma|14120,3459,3459:La Estaca (El Hierro)|14130,3463,3463:San Sebastian de la Gomera|14150,3471,3471:Santa Cruz de Tenerife|14210,3450,3450:Las Palmas de Gran Canaria|14220,3469,3469:Puerto del Rosario (Fuerteventura)|14230,3470,3470:Arrecife (Lanzarote)|15110,3540,3540:Tarifa|15120,3541,3541:Algeciras-La Linea|15210,3546,3546:Malaga|15220,3543,3543:Motril|15230,3510,3510:Melilla|15240,3545,0:Almeria|15250,3547,0:Carboneras|16210,3656,0:Gandia|16220,3651,0:Valencia|16230,3655,0:Sagunto|17110,3756,0:Tarragona|17120,3758,0:Barcelona|18110,3855,0:La Savina (Formentera)|18120,3856,0:Ibiza|18130,3851,0:Palma de Mallorca|18210,3853,0:Alcudia|18220,3860,0:Mahon|12120,3210,8226:San Cibrao|11110,3115,8102:Pasaia|11220,3107,8115:Aviles|14140,0,0:Los Cristianos (Tenerife Sur)|13150,0,8308:Bahia de Cadiz|16240,0,0:Castellon|15140,0,3540:Estrecho de Gibraltar|16250,0,0:Vinaroz|14160,0,3461:Granadilla|16130,0,0:Alicante|14240,0,3466:Arinaga (Gran Canaria)|14290,0,0:PLOCAN|15130,0,8312:Ceuta|16110,0,0:Cartagena'
def pids(i):
 for r in PPS.split('|'):
  ids=r.split(':')[0].split(',')
  if ids[0]==i:return ids[1],ids[2]
 raise ValueError('Puerto PORTUS no registrado')
def pp():
 return[['PORTUS',r.split(',')[0],r.split(':',1)[1]]for r in PPS.split('|')]
def epoch_min(y,m,d=1):
 n=y-1
 return(365*n+n//4-n//100+n//400-719162+sum(days(y,k)for k in range(1,m))+d-1)*1440
def pd(y,m,d=1):
 return '%04d%02d%02d'%(y,m,d)
def cmeta(url,key):
 import requests
 r=None
 try:
  gc.collect();r=requests.get(url,timeout=18)
  if r.status_code!=200:raise ValueError('HTTP PORTUS')
  s=r.text
  k=s.index('var '+key)+len(key)+4
  a=s.index('=',k)+1;b=s.index(';',a)
  return json.loads(s[a:b].strip())
 finally:
  if r is not None:r.close()
  gc.collect()
def portus_month(po,y,m):
 st,ast=pids(po[1])
 ids=[st]if st!='0' else[]
 if ast!='0' and ast!=st:ids.append(ast)
 if not ids:raise ValueError('Sin mes; menu Nivel total')
 for i in ids:
  try:
   q=POEM+'Foreman/Data?code='+i+'&from='+pd(y,m)+'@0000&to='+pd(y,m,days(y,m))+'@2359&mode=ext'
   raw=rq(q);base=epoch_min(y,m);rr=[]
   for r in raw:
    t=int(r['date'])//60-base
    if not 0<=t<days(y,m)*1440:raise ValueError('Fecha PORTUS incorrecta')
    ki={0:'H',1:'L'}[r['hL']]
    rr.append([t//1440+1,t%1440,float(r['data']),ki])
   rr.sort()
   if not rr:raise ValueError('Sin extremos PORTUS')
   if i==st:
    det=rq(PAPI+'mareografoDetalle/'+i+'?locale=es')
    if str(det['id'])!=i:raise ValueError('Estacion no coincide')
    dm='REDMAR: '+ascii_text(det['ceroRedmar'])
   else:
    det=cmeta(PCHART+'tablasMareas?code='+i+'&locale=es','ceros')
    dm=ascii_text(det['cRef']['text'])
   return val({'source':'PORTUS','id':po[1],'name':po[2],'month':month_key(y,m),'datum':dm+' ('+i+')','rows':rr},po,y,m)
  except Exception as e:last=e
 raise last
def pvl(v):
 try:
  x=float(v)
  return x if-30<=x<=30 else None
 except Exception:return None
def pf(po):
 st,ast=pids(po[1])
 ref='0' if st!='0' else '1'
 raw=rq(PAPI+'predData/portus/SEA_LEVEL/'+po[1]+'?locale=es&cero='+ref)
 if not isinstance(raw,list)or len(raw)>100:raise ValueError('Respuesta PORTUS invalida')
 rr=[];mn=None
 for r in raw:
  if str(r['ceroRef'])!=ref:raise ValueError('Referencia PORTUS no coincide')
  t=r['fecha'][:16];v={}
  for z in r['datos']:v[z['nombreParametro']]=pvl(z['valor'])
  tot=v.get('Nivel (m)');a=v.get('Marea (m)');res=v.get('Residuo (m)')
  if tot is None or a is None or r.get('tipoDato')!='Prediccion':continue
  if res is None or abs(tot-a-res)>.004:res=tot-a
  rr.append([t,a,tot,res])
  mn=r.get('nivelRef')
 if not rr:raise ValueError('Sin prevision PORTUS')
 del raw;gc.collect()
 rr.sort()
 if len(set(r[0]for r in rr))!=len(rr):raise ValueError('Horas duplicadas')
 rst={'id':po[1],'datum':'Cero REDMAR ('+st+')' if ref=='0' else 'Nivel medio local','rows':rr,'model':'PORTUS: modelo publicado','obs':[],'bands':[]}
 if st!='0':
  try:
   det=rq(PAPI+'mareografoDetalle/'+st+'?locale=es')
   if str(det['id'])!=st or abs(float(det['nivelmedio'])-float(mn))>.01:raise ValueError('Referencia distinta')
   rst['datum']='REDMAR: '+ascii_text(det['ceroRedmar'])+' ('+st+')'
   off=float(mn)/1000
   t=rr[0][0];y=int(t[:4]);m=int(t[5:7]);d=int(t[8:10]);a,b,c=shd(y,m,d,-1)
   raw=rq(POEM+'ObservedHourlyLevel?fields=Datetime,SeaLevel&code='+st+'&from='+pd(a,b,c)+'@0000&to='+pd(y,m,d)+'@2359')
   start=epoch_min(a,b,c)
   for r in raw:
    v=pvl(float(r[1])/1000+off)if r[1]is not None else None
    n=int(r[0])//60-start
    if v is not None and 0<=n<2880:
     date=pd(a,b,c)if n<1440 else pd(y,m,d)
     rst['obs'].append([date[:4]+'-'+date[4:6]+'-'+date[6:]+' '+htime(n%1440),v])
  except Exception:pass
  try:
   det=rq(PAPI+'mareografoDetalle/'+st+'?locale=es')
   if str(det['id'])!=st or abs(float(det['nivelmedio'])-float(mn))>.01:raise ValueError('Referencia distinta')
   off=float(mn)/1000
   md=cmeta(PCHART+'nivmarChart?code='+po[1]+'&var=SeaLevel,SeaSea,Residual&station='+st+'&verVar=sl&int=min&locale=es','datumNiv')
   for k in md:
    z=md[k]
    if not z.get('id05')or not z.get('id95'):continue
    ids=[str(z['id']),str(md[z['id05']]['id']),str(md[z['id95']]['id'])]
    raw=rq(POEM+'Ensemble/forecast?fields=Datetime,Source,SeaLevel&code='+st+'&sources='+','.join(ids))
    vals={}
    for r in raw:
     if r[2]is not None and str(int(r[1]))in ids:
      vals.setdefault(int(r[0])//60,{})[str(int(r[1]))]=pvl(float(r[2])/1000+off)
    for t,a,tot,res in rr:
     n=epoch_min(int(t[:4]),int(t[5:7]),int(t[8:10]))+int(t[11:13])*60+int(t[14:16])
     v=vals.get(n,{})
     mid,lo,hi=[v.get(i)for i in ids]
     if mid is not None and lo is not None and hi is not None and lo<=mid<=hi:rst['bands'].append([t,mid,lo,hi])
    break
  except Exception:pass
 return rst
def ident(s,prv):
 s=str(s)
 if prv=='IHM':ok=s.isdigit()and 1<=len(s)<=4
 elif prv=='NOAA':ok=len(s)==7 and all(c in '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ' for c in s)
 elif prv=='PORTUS':pids(s);ok=True
 else:ok=False
 if not ok:raise ValueError('ID de puerto no valido')
 return s
def leap(y):return y%4==0 and(y%100!=0 or y%400==0)
def days(y,m):
 if not 1<=m<=12 or not 1900<=y<=2100:raise ValueError('Fecha fuera de rango')
 return(31,29 if leap(y)else 28,31,30,31,30,31,31,30,31,30,31)[m-1]
def month_key(y,m):
 days(y,m);return '%04d%02d'%(y,m)
def change_month(y,m,d):
 n=y*12+m-1+d;return n//12,n%12+1
def wd(y,m,d):
 n=y-1
 return(365*n+n//4-n//100+n//400+sum(days(y,k)for k in range(1,m))+d-1)%7
def shd(y,m,d,k):
 d+=k
 if d<1:
  y,m=change_month(y,m,-1);d=days(y,m)
 elif d>days(y,m):
  y,m=change_month(y,m,1);d=1
 return y,m,d
def htime(t):
 return '%02d:%02d'%(t//60,t%60)
def local_hour(po,y,m,d,t):
 if po[0]=='PORTUS':std=0 if po[1].startswith('14')else 1
 elif po[0]=='IHM' and po[1]!='52' and int(po[1])<=72:std=0 if int(po[1])in CANARY or po[1]=='31' else 1
 else:return None
 start=31-(wd(y,3,31)+1)%7
 end=31-(wd(y,10,31)+1)%7
 summer=(3<m<10 or m==3 and(d>start or d==start and t>=60)or m==10 and(d<end or d==end and t<60))
 v=t+60*(std+int(summer));dd=d
 if v>=1440:
  _,_,dd=shd(y,m,d,1);v-=1440
 return('%02d '%dd if dd!=d else '')+htime(v)
def mount():
 import core_payload as core
 if not core.mount_sd():return False
 try:os.mkdir(ROOT)
 except OSError:pass
 os.listdir(ROOT);return True
def sync():
 if hasattr(os,'sync'):os.sync()
def exists(p):
 try:os.stat(p);return True
 except OSError:return False
def cache_read(nm,limit=40000):
 for suffix in('','.bak'):
  try:
   with open(ROOT+'/'+nm+suffix,'r')as f:s=f.read(limit+1)
   if len(s)>limit:raise ValueError('Cache demasiado grande')
   return json.loads(s)
  except Exception:pass
 return None
def cache_write(nm,d):
 p=ROOT+'/'+nm;t=p+'.tmp';b=p+'.bak'
 with open(t,'w')as f:json.dump(d,f)
 sync()
 if exists(p):
  if exists(b):os.remove(b)
  os.rename(p,b);sync()
 try:os.rename(t,p);sync()
 except Exception:
  if not exists(p)and exists(b):os.rename(b,p);sync()
  raise
 if exists(b):os.remove(b);sync()
def rq(url):
 import requests
 gc.collect();r=None
 try:
  r=requests.get(url,timeout=18)
  if r.status_code!=200:raise ValueError('HTTP '+str(r.status_code))
  return r.json()
 finally:
  if r is not None:r.close()
  gc.collect()
def dlcat():
 d=rq(IHM+'request=getlist&format=json')
 root=d.get('estaciones',d.get('mareas',{}))
 out=[];seen=set()
 for r in root['puertos']:
  i=ident(r['id'],'IHM')
  nm=ascii_text(r.get('puerto','Puerto '+i))[:60]
  if i not in seen:out.append(['IHM',i,nm]);seen.add(i)
 if not 1<=len(out)<=300:raise ValueError('Catalogo vacio o invalido')
 return sorted(out,key=lambda x:x[2].lower())
def parse_event(date,hour,ht,ki,y,m):
 prefix='%04d-%02d-'%(y,m)
 if not isinstance(date,str)or len(date)!=10 or not date.startswith(prefix):raise ValueError('Fecha de respuesta incorrecta')
 day=int(date[8:])
 if not 1<=day<=days(y,m):raise ValueError('Dia incorrecto')
 if not isinstance(hour,str)or len(hour)!=5 or hour[2]!=':':raise ValueError('Hora incorrecta')
 h=int(hour[:2]);n=int(hour[3:])
 if not 0<=h<24 or not 0<=n<60:raise ValueError('Hora incorrecta')
 v=float(ht)
 if not-30<=v<=30:raise ValueError('Altura no valida')
 if ki not in('H','L'):raise ValueError('Tipo de marea desconocido')
 return[day,h*60+n,v,ki]
def val(d,po,y,m):
 if d['source']!=po[0]or d['id']!=po[1]or d['month']!=month_key(y,m):raise ValueError('Cache no corresponde')
 rr=d['rows']
 if not 1<=len(rr)<=250:raise ValueError('Sin eventos o demasiados')
 old=(-1,-1)
 for day,t,v,k in rr:
  if type(day)!=int or type(t)!=int or not 1<=day<=days(y,m)or not 0<=t<1440 or not-30<=v<=30 or k not in('H','L')or(day,t)<=old:raise ValueError('Evento invalido')
  old=(day,t)
 return d
def dl(po,y,m):
 prv,i,nm=po;ident(i,prv);key=month_key(y,m)
 if prv=='PORTUS':return portus_month(po,y,m)
 if prv=='IHM':
  d=rq(IHM+'request=gettide&id='+i+'&format=json&month='+key)
  a=d['mareas']
  if str(a['id'])!=i:raise ValueError('Puerto incorrecto')
  raw=a['datos']['marea'];nm=ascii_text(a.get('puerto',nm))[:60]
  rr=[parse_event(r['fecha'],r['hora'],r['altura'],{'pleamar':'H','bajamar':'L'}.get(r['tipo']),y,m)for r in raw]
  dm='Cero hidrogr. (IHM)' if i not in('31','52')else 'Referencia local IHM'
 elif prv=='NOAA':
  d=rq(NOAA+'begin_date='+key+'01&end_date='+key+('%02d'%days(y,m))+'&station='+i+'&product=predictions&datum=MLLW&time_zone=gmt&interval=hilo&units=metric&format=json&application=M5Mareas')
  if 'error' in d:raise ValueError(str(d['error'].get('message','Error NOAA'))[:90])
  rr=[parse_event(r['t'][:10],r['t'][11:16],r['v'],r['type'],y,m)for r in d['predictions']]
  dm='MLLW (NOAA)'
 else:raise ValueError('Fuente desconocida')
 rr.sort(key=lambda r:(r[0],r[1]))
 return val({'source':prv,'id':i,'name':nm,'month':key,'datum':dm,'rows':rr},po,y,m)
def cache_name(po,y,m):
 return po[0]+'_'+ident(po[1],po[0])+'_'+month_key(y,m)+'.json'
def gp(d,y,m):
 out=[[]for _ in range(days(y,m))]
 if d:
  for r in d['rows']:out[r[0]-1].append(r)
 return out
def ex(gr):
 hi=[r[2]for r in gr if r[3]=='H'];lo=[r[2]for r in gr if r[3]=='L']
 return max(hi)if hi else None,min(lo)if lo else None
def fmt(v):return '--' if v is None else '%.2f'%v
def cfg(sd):
 d=cache_read('preferencias.json',4096)if sd else None
 if isinstance(d,dict):
  try:
   p=d['port'];ident(p[1],p[0])
   if p[0]in('IHM','NOAA','PORTUS')and isinstance(p[2],str):return p
  except Exception:pass
 return['IHM','56','Puerto de la Luz GC']
def tl(cur,pv=None,nxt=None):
 if not cur:return[]
 k=cur['month'];y=int(k[:4]);m=int(k[4:])
 out=[];py,pm=change_month(y,m,-1)
 for d,off,lim in((pv,-days(py,pm)*1440 if pv else 0,2),(cur,0,0),(nxt,days(y,m)*1440,0)):
  if not d:continue
  if d['source']!=cur['source']or d['id']!=cur['id']or d['datum']!=cur['datum']:continue
  rr=d['rows']
  if lim>0:rr=rr[-lim:]
  elif lim<0:rr=rr[:-lim]
  for day,t,h,ki in rr:out.append(((day-1)*1440+t+off,h,ki))
 return sorted(out)
def vs(a,b):
 return 0<b[0]-a[0]<=1200 and a[2]!=b[2]and((a[2]=='H')==(a[1]>=b[1]))
def ha(rr,t):
 for i,a in enumerate(rr):
  if a[0]==t:return a[1]
  if i+1<len(rr):
   b=rr[i+1]
   if a[0]<t<b[0]:
    if not vs(a,b):return None
    f=(t-a[0])/(b[0]-a[0])
    return a[1]+(b[1]-a[1])*(1-math.cos(math.pi*f))/2
 return None
def win(rr,start,end,h):
 out=[]
 for i in range(len(rr)-1):
  a,b=rr[i:i+2]
  if not vs(a,b)or b[0]<=start or a[0]>=end:continue
  x,y=a[0],b[0];u,v=a[1],b[1]
  if max(u,v)<h:continue
  if min(u,v)<h:
   q=max(-1.,min(1.,1-2*(h-u)/(v-u)))
   cross=x+(y-x)*math.acos(q)/math.pi
   if u<h:x=cross
   else:y=cross
  x=max(x,start);y=min(y,end)
  if y<=x:continue
  if out and abs(x-out[-1][1])<.00001:out[-1]=(out[-1][0],y)
  else:out.append((x,y))
 return out
def coverage(rr,start,end):
 n=0
 for i in range(len(rr)-1):
  a,b=rr[i:i+2]
  if vs(a,b):n+=max(0,min(end,b[0])-max(start,a[0]))
 return min(end-start,n)
def range_classes(gr):
 vals=[]
 for r in gr:
  h,l=ex(r);vals.append(h-l if h is not None and l is not None else None)
 a=sorted(v for v in vals if v is not None)
 if len(a)<7 or a[-1]-a[0]<.05:return vals,['--']*len(vals)
 lo=a[(len(a)-1)//3];hi=a[2*(len(a)-1)//3]
 if hi-lo<.005:return vals,['--']*len(vals)
 return vals,[('--' if v is None else 'Viva' if v>=hi else 'Muerta' if v<=lo else 'Media')for v in vals]
def stamp(t):
 t=int(t);d=t//1440+1
 return '%02d %s'%(d,htime(t%1440))
def noaa_residual(po,y,m,day):
 if po[0]!='NOAA':raise ValueError('Sin modelo residual compatible para IHM')
 key=month_key(y,m)+'%02d'%day
 q=NOAA+'begin_date='+key+'&end_date='+key+'&station='+ident(po[1],'NOAA')+'&datum=MLLW&time_zone=gmt&units=metric&format=json&application=M5Mareas'
 ac=rq(q+'&product=predictions&interval=h')
 if 'error' in ac:raise ValueError(str(ac['error'].get('message','Sin marea')))
 ast={}
 for r in ac['predictions']:
  if r['t'][:10]=='%04d-%02d-%02d'%(y,m,day):
   v=float(r['v'])
   if-30<=v<=30:ast[r['t']]=v
 del ac;gc.collect()
 fc=rq(q+'&product=ofs_water_level')
 if 'error' in fc:raise ValueError(str(fc['error'].get('message','Sin OFS')))
 if str(fc.get('metadata',{}).get('id',''))!=po[1]:raise ValueError('Estacion OFS no verificada')
 rr=[]
 for r in fc['data']:
  t=r['t']
  if t in ast:
   try:v=float(r['v'])
   except(ValueError,TypeError):continue
   if-30<=v<=30:rr.append([t[11:16],ast[t],v,v-ast[t]])
 rr.sort()
 if not rr:raise ValueError('No hay horas coincidentes')
 return rr
def ejecutar():
 import wifi_v15 as ui
 lcd=M5.Lcd
 try:sd=mount()
 except Exception:sd=False
 po=cfg(sd);dat=None;org='';err=''
 try:
  z=time.localtime();y,m=z[:2]
  if not 2024<=y<=2099:raise ValueError()
 except Exception:y,m=2027,1
 day=1;view=0
 def txt(s,x,y,col=W,bg=BG,size=1):
  lcd.setTextSize(size);lcd.setTextColor(col,bg);lcd.drawString(ascii_text(s),x,y)
 def rect(x,y,w,h,c):lcd.fillRect(x,y,w,h,c)
 def btn(s,x,w,c=BL):
  rect(x,205,w,29,c);txt(s,x+5,215,W,c)
 def nav():
  while M5.Touch.getCount():M5.update();time.sleep_ms(15)
  while True:
   M5.update()
   if M5.BtnA.wasPressed():x,y=40,220
   elif M5.BtnB.wasPressed():x,y=160,220
   elif M5.BtnC.wasPressed():x,y=280,220
   elif M5.Touch.getCount():
    p=M5.Touch.getTouchPointRaw(0);x,y=p[0],p[1]
    while M5.Touch.getCount():M5.update();time.sleep_ms(15)
   else:time.sleep_ms(15);continue
   if y>=205:
    if x<80:btn('< A',8,65,GR)
    elif x>=240:btn('C >',247,65,GR)
    else:btn('B',85,150,GR)
    time.sleep_ms(200)
   return x,y
 def inf(title,ls):
  fl=[]
  for line in ls:
   s=ascii_text(line)
   while len(s)>46:
    k=s.rfind(' ',0,47)
    if k<1:k=46
    fl.append(s[:k]);s=s[k:].lstrip()
   fl.append(s)
  k=0
  while True:
   lcd.fillScreen(BG);txt(title[:43],8,8,CY)
   txt('%d/%d'%(k//9+1,max(1,(len(fl)+8)//9)),272,8,MU)
   for i,s in enumerate(fl[k:k+9]):txt(s,8,36+18*i)
   btn('< A',8,65);btn('VOLVER B',85,150);btn('C >',247,65)
   x,a=nav()
   if a>=205:
    if x<80:k=max(0,k-9)
    elif x>=240:k=min(max(0,(len(fl)-1)//9)*9,k+9)
    else:return
 def load(fr=False):
  nonlocal dat,org,err,sd
  dat=None;org='';err=''
  nm=cache_name(po,y,m)
  if sd:
   try:old=val(cache_read(nm),po,y,m)
   except Exception:old=None
  else:old=None
  if old is not None and not fr:dat=old;org='SD';return
  ui.screen('Consultando '+po[0]+'...')
  try:
   new=dl(po,y,m)
   dat=new;org='RED' if sd else 'RED sin SD'
   if sd:
    try:cache_write(nm,new);org='RED+SD'
    except Exception:err='No se pudo guardar en SD'
  except Exception as e:
   err=ascii_text(str(e))[:80]
   if old is not None:dat=old;org='SD (sin actualizar)'
 def cp():
  nonlocal po,day,view
  k=ui.choose('FUENTE DE MAREAS',['IHM Espana, Lisboa, Tanger','NOAA America / Pacifico','NOAA: introducir ID','Actualizar catalogo IHM','PORTUS Espana (Mediterraneo)'])
  if k is None:return
  try:
   if k in(0,3):
    if k==3:
     arr=dlcat()
     if sd:cache_write('catalogo_ihm.json',arr)
    else:arr=cache_read('catalogo_ihm.json')if sd else None
    if not isinstance(arr,list)or not arr:arr=ports(IPS,'IHM')
   elif k==1:arr=ports(NPS,'NOAA')
   elif k==4:arr=pp()
   else:
    q=ui.keyboard('ID NOAA (7 caracteres)',False)
    if q is None:return
    q=ident(q.upper(),'NOAA')
    n=ui.keyboard('Nombre del puerto',False)
    if not n:return
    arr=[['NOAA',q,ascii_text(n)[:50]]]
   if len(arr)>1:
    f=ui.choose('BUSCAR PUERTO',['Todos','Buscar por nombre'])
    if f is None:return
    if f==1:
     q=ui.keyboard('Nombre o parte',False)
     if q is None:return
     arr=[p for p in arr if ascii_text(q).lower()in p[2].lower()]
    if not arr:inf('PUERTOS',['Sin coincidencias']);return
    arr=sorted(arr,key=lambda p:p[2].lower())
    j=ui.choose('PUERTOS',[p[2][:39]for p in arr])
    if j is None:return
   else:j=0
   p=arr[j];ident(p[1],p[0]);po=p;day=1;view=0
   if sd:
    try:cache_write('preferencias.json',{'port':po})
    except Exception:pass
   load()
  except Exception as e:inf('ERROR',[str(e)])
 def gm(delta):
  nonlocal y,m,day
  a,b=change_month(y,m,delta)
  if not 1900<=a<=2100:return
  y,m=a,b;day=1;load()
 def cm():
  nonlocal y,m,day,view
  s=ui.keyboard('Ano (YYYY)',False)
  if s is None:return
  try:
   a=int(s)
   j=ui.choose('MES',MOS)
   if j is None:return
   days(a,j+1);y,m=a,j+1;day=1;view=0;load()
  except Exception as e:inf('FECHA',[str(e)])
 def hdr():
  lcd.fillScreen(BG)
  txt((dat['name']if dat else po[2])[:42],8,7,CY)
  txt(MOS[m-1]+' '+str(y),8,22,W)
  txt(po[0]+' UTC '+org[:9],180,22,MU)
 def cal():
  hdr()
  if not dat:
   txt('Sin datos del mes',10,72,GO,size=2)
   txt(err[:46],10,106,MU);txt('B: menu / nivel total',10,135)
  else:
   gr=gp(dat,y,m);w=wd(y,m,1)
   for i,s in enumerate(('L','M','X','J','V','S','D')):txt(s,19+i*44,43,MU)
   for i,r in enumerate(gr):
    j=i+w;x=5+j%7*44;a=55+j//7*24
    bg=PN if i+1!=day else 0x34617b
    rect(x,a,42,23,bg);txt(str(i+1),x+2,a+1,W,bg)
    hi,lo=ex(r)
    txt('--' if hi is None else(('%.2f'%hi).replace('0.','.')if po[0]=='PORTUS' and-1<hi<1 else '%.1f'%hi),x+17,a+1,GO,bg)
    txt('--' if lo is None else(('%.2f'%lo).replace('0.','.')if po[0]=='PORTUS' and-1<lo<1 else '%.1f'%lo),x+17,a+12,CY,bg)
  btn('< MES',8,65);btn('B MENU',85,150);btn('MES >',247,65)
 def dy():
  hdr();txt('%02d/%02d  Pleamar / bajamar'%(day,m),8,42,W);rect(245,39,67,16,BL);txt('CALC.',250,44,W,BL)
  if not dat:txt('Sin datos',8,84,GO)
  else:
   r=gp(dat,y,m)[day-1]
   lc=local_hour(po,y,m,day,0)is not None
   txt('UTC        Altura m     '+('Local' if lc else 'Tipo'),8,58,MU)
   for i,v in enumerate(r[:6]):
    d,t,h,k=v;col=GO if k=='H' else CY
    txt(('P ' if k=='H' else 'B ')+htime(t),8,74+i*17,col)
    txt('%.3f'%h,105,74+i*17,col)
    txt(local_hour(po,y,m,d,t)if lc else('Pleamar' if k=='H' else 'Bajamar'),214,74+i*17,col)
   if len(r)>6:txt('Mas eventos: toca tabla',8,179,GO)
   elif r:
    hi,lo=ex(r)
    txt('Rango dia: '+(fmt(hi-lo)+' m' if hi is not None and lo is not None else 'N/D'),8,179,MU)
   else:txt('Sin extremos publicados',8,103,GO)
   txt(dat['datum'][:46],8,191,MU)
  btn('< DIA',8,65);btn('B MES',85,150);btn('DIA >',247,65)
 def grf():
  hdr()
  txt('Envolvente mensual (m)',8,43,CY)
  if dat:
   gr=gp(dat,y,m);vals=[r[2]for r in dat['rows']];lo=min(vals);hi=max(vals);sp=max(.1,hi-lo)
   for k in range(5):
    p=171-k*25;lcd.drawLine(37,p,310,p,PN);txt('%.2f'%(lo+sp*k/4),2,p-4,MU)
   for i,r in enumerate(gr):
    h,l=ex(r);x=38+i*270//max(1,len(gr)-1)
    if h is not None and l is not None:lcd.drawLine(x,171-int(100*(l-lo)/sp),x,171-int(100*(h-lo)/sp),MU)
    if h is not None:lcd.fillCircle(x,171-int(100*(h-lo)/sp),2,GO)
    if l is not None:lcd.fillCircle(x,171-int(100*(l-lo)/sp),2,CY)
    if i%5==0:txt(str(i+1),x-4,178,MU)
   txt('P max '+fmt(hi)+'    B min '+fmt(lo)+' m',8,191,MU)
  else:txt('Sin datos',8,85,GO)
  btn('< MES',8,65);btn('B VOLVER',85,150);btn('MES >',247,65)
 def dg():
  gs(1)
  btn('< DIA',8,65);btn('B VOLVER',85,150);btn('DIA >',247,65)
 def sdn(d):
  nonlocal day,y,m
  n=day+d
  if n<1 or n>days(y,m):
   a,b,c=shd(y,m,day,d)
   if 1900<=a<=2100:y,m,day=a,b,c;load()
  else:day=n
 def flank(delta):
  a,b=change_month(y,m,delta)
  if not 1900<=a<=2100:return None
  nm=cache_name(po,a,b)
  try:
   if sd:return val(cache_read(nm),po,a,b)
  except Exception:pass
  try:
   ui.screen('Buscando mes adyacente...')
   r=dl(po,a,b)
   if sd:
    try:cache_write(nm,r)
    except Exception:pass
   return r
  except Exception:return None
 def ser(start,end):
  n=days(y,m)*1440
  base=tl(dat)
  if not base:return[]
  pv=flank(-1)if start<base[0][0]else None
  nxt=flank(1)if end>base[-1][0]else None
  return tl(dat,pv,nxt)
 def qh():
  if not dat:inf('ALTURA',['No hay datos del mes']);return
  q=ui.keyboard('Hora UTC HH:MM',False)
  if q is None:return
  try:
   a,b=q.split(':');h=int(a);mi=int(b)
   if not 0<=h<24 or not 0<=mi<60:raise ValueError('Hora UTC no valida')
   t=(day-1)*1440+h*60+mi
   r=ser(t,t);v=ha(r,t)
   inf('ALTURA ESTIMADA',[dat['name'],'%02d/%02d/%04d %02d:%02d UTC'%(day,m,y,h,mi),'Altura: '+(fmt(v)+' m' if v is not None else 'N/D; faltan extremos validos'),dat['datum'],'Interpolacion cosenoidal de marea astronomica. No nivel observado.'])
  except Exception as e:inf('HORA',[str(e)])
 def thr():
  if not dat:inf('VENTANAS',['No hay datos del mes']);return
  q=ui.keyboard('Altura minima (m)',False)
  if q is None:return
  try:
   h=float(q.replace(',','.'))
   if not-30<=h<=30:raise ValueError('Altura no valida')
   k=ui.choose('PERIODO',['Dia seleccionado','Mes completo'])
   if k is None:return
   start=(day-1)*1440 if k==0 else 0
   end=start+1440 if k==0 else days(y,m)*1440
   r=ser(start,end);w=win(r,start,end,h)
   ls=['Umbral: %.2f m | %s %04d'%(h,MOS[m-1],y),dat['datum'],'UTC: dia hh:mm - dia hh:mm','Interpolado, no margen de seguridad']
   for a,b in w:
    a=int(math.ceil(a-1e-8));b=int(math.floor(b+1e-8))
    if b<=a:continue
    es=stamp(b)if b<days(y,m)*1440 else 'fin mes 24:00'
    ls.append(stamp(a)+' - '+es+' (%dh%02d)'%((b-a)//60,(b-a)%60))
   if len(ls)==4:ls.append('Sin ventana en tramos calculables.')
   c=coverage(r,start,end)
   if c<end-start:ls.append('AVISO: %.1f%% de periodo sin cobertura.'%(100*(1-c/(end-start))))
   inf('VENTANAS DE MAREA',ls)
  except Exception as e:inf('VENTANAS',[str(e)])
 def multi():
  if not dat:inf('GRAFICA',['Sin datos']);return
  k=ui.choose('PERIODO',['3 dias','7 dias'])
  if k is None:return
  gs((3,7)[k])
  btn('B VOLVER',85,150)
  while True:
   x,a=nav()
   if a>=205 and 80<=x<240:return
 def gs(cnt):
  start=(day-1)*1440
  end=start+cnt*1440;r=ser(start,end)
  smp=[]
  step=30
  for t in range(start,end+1,step):smp.append((t,ha(r,t)))
  vals=[v for t,v in smp if v is not None]
  lcd.fillScreen(BG);txt('MAREA ASTRONOMICA (m)',8,8,CY)
  txt('%02d/%02d/%04d | %d dias UTC'%(day,m,y,cnt),8,26,MU)
  if vals:
   lo,hi=min(vals),max(vals);sp=max(.1,hi-lo)
   for i in range(5):
    a=169-i*29;lcd.drawLine(37,a,310,a,PN);txt('%.2f'%(lo+sp*i/4),2,a-4,MU)
   pv=None
   for t,v in smp:
    if v is None:pv=None;continue
    x=37+int(273*(t-start)/(end-start));a=169-int(116*(v-lo)/sp)
    if pv:lcd.drawLine(pv[0],pv[1],x,a,CY)
    pv=(x,a)
   for t,h,ki in r:
    if start<=t<end:
     x=37+int(273*(t-start)/(end-start));a=169-int(116*(h-lo)/sp)
     if 35<=a<=169:lcd.fillCircle(x,a,2,GO if ki=='H' else CY)
   for t in range(start,end,1440):
    txt(str(t//1440+1-(days(y,m)if t>=days(y,m)*1440 else 0)),37+int(273*(t-start)/(end-start)),176,MU)
  else:txt('Sin tramos validos',8,90,GO)
  txt('Interpolada | cobertura %.0f%%'%(100*coverage(r,start,end)/(end-start)),8,190,MU)
 def spring():
  if not dat:inf('VIVAS / MUERTAS',['Sin datos']);return
  v,lab=range_classes(gp(dat,y,m))
  ls=['Clasificacion relativa del rango diario.','Terciles; no fase lunar.','Dia      Rango m       Tipo']
  for i in range(len(v)):ls.append('%02d       %7s       %s'%(i+1,fmt(v[i]),lab[i]))
  inf('AMPLITUD DEL MES',ls)
 def plvl():
  ui.screen('Consultando PORTUS...')
  key='PORTUS_'+po[1]+'_nivel.json'
  try:
   d=pf(po)
   if sd:
    try:cache_write(key,d)
    except Exception:pass
   sts='RED'
  except Exception as e:
   d=cache_read(key)if sd else None
   if not isinstance(d,dict)or d.get('id')!=po[1]or not d.get('rows'):
    inf('PORTUS NO DISPONIBLE',[str(e),'Sin datos.']);return
   sts='SD anterior'
  rr=d['rows'];ob=d.get('obs',[]);bd=d.get('bands',[])
  while True:
   k=ui.choose('PORTUS NIVEL DEL MAR',['Grafica 3 componentes','Tabla horaria','Observaciones REDMAR','Incertidumbre BMA / IC90%','Fuente y referencia','Volver'])
   if k is None or k==5:return
   if k==1:
    inf('PREVISION UTC',[sts,d['datum'],'Astro / total / residuo (m)']+[t[5:]+' %.3f %.3f %+.3f'%(a,b,c)for t,a,b,c in rr])
   elif k==2:
    inf('MEDIDAS REDMAR',[sts,d['datum'],'Observaciones horarias (m), no previsiones.']+([t+' %.3f m'%v for t,v in ob]if ob else['Sin observaciones.']))
   elif k==3:
    inf('BMA: INTERVALO 90%',[sts,d['datum'],'UTC | BMA / P05 / P95 (m)']+([t[5:]+' %.3f %.3f %.3f'%(v,a,b)for t,v,a,b in bd]if bd else['PORTUS no devolvio bandas de confianza.','No disponible.']))
   elif k==4:
    inf('FUENTE PORTUS',['Puertos del Estado / PORTUS',sts,d['datum'],d['model'],'Desde '+rr[0][0]+' UTC','Hasta '+rr[-1][0]+' UTC','Nivel total: modelo + marea.','Residuo = total menos astro.','IC90% BMA, solo si publicado.','Revisa fecha y datum.'])
   elif k==0:
    lcd.fillScreen(BG);txt('PORTUS (m) | '+po[2][:27],8,5,CY)
    txt(sts+' | '+rr[0][0][:10]+' UTC',8,20,MU)
    vals=[v for r in rr for v in r[1:]]
    lo,hi=min(vals),max(vals);sp=max(.05,hi-lo)
    for i in range(5):
     a=169-i*29;lcd.drawLine(37,a,310,a,PN);txt('%.2f'%(lo+sp*i/4),2,a-4,MU)
    def tm(t):return epoch_min(int(t[:4]),int(t[5:7]),int(t[8:10]))+int(t[11:13])*60+int(t[14:16])
    t0=tm(rr[0][0]);dt=max(1,tm(rr[-1][0])-t0)
    for j,col in((1,CY),(2,GO),(3,0x68d391)):
     pv=None;pt=None
     for i,r in enumerate(rr):
      t=r[0];tt=tm(t);xx=37+int(273*(tt-t0)/dt);yy=169-int(116*(r[j]-lo)/sp)
      if pv and tt-pt==60:lcd.drawLine(pv[0],pv[1],xx,yy,col)
      pv=(xx,yy);pt=tt
      if j==1 and t[11:16]=='00:00':txt(t[8:10],min(298,xx),175,MU)
    txt('Astro',8,190,CY);txt('Total',82,190,GO);txt('Residuo',154,190,0x68d391)
    btn('B VOLVER',85,150)
    while True:
     x,a=nav()
     if a>=205 and 80<=x<240:break
 def rsd():
  if po[0]=='PORTUS':plvl();return
  if po[0]!='NOAA':
   inf('RESIDUO METEOROLOGICO',['IHM sin modelo compatible.','Elige PORTUS.']);return
  ui.screen('Consultando NOAA OFS...')
  try:
   rr=noaa_residual(po,y,m,day)
   ls=['%02d/%02d/%04d UTC, MLLW'%(day,m,y),'NOAA: OFS menos astro, ambos MLLW.','Hora   Astro  Total  Difer. (m)']
   for t,h,v,r in rr:ls.append('%s %6.2f %6.2f %+6.2f'%(t,h,v,r))
   ls+=['Max dif.: %+.2f m'%max(r[3]for r in rr),'Min dif.: %+.2f m'%min(r[3]for r in rr),'Diferencia de modelo; no es residuo medido.','OFS: analisis y prevision.']
   inf('NIVEL TOTAL / RESIDUO',ls)
  except Exception as e:inf('OFS NO DISPONIBLE',[str(e),'Sin datos.'])
 def sinfo():
  ls=['Marea astronomica. UTC; P pleamar, B bajamar.','Alturas m; no mezclar datums.','IHM: Anuario; NOAA: MLLW; PORTUS: Puertos del Estado, REDMAR o referencia local.','Graficas y ventanas astronomicas interpoladas; sin margen de seguridad.','No sustituye cartas, mareografo ni boletines oficiales para maniobras.','SD: /sd/Mareas; Gestor SD para borrar.','Vivas/muertas: terciles del rango.','Nivel total: NOAA OFS o PORTUS a corto plazo.']
  if dat:ls.insert(0,dat['datum'])
  if err:ls.insert(0,'Ultimo aviso: '+err)
  inf('FUENTE Y REFERENCIAS',ls)
 load()
 while True:
  gc.collect()
  if view==0:cal()
  elif view==1:dy()
  elif view==2:grf()
  else:dg()
  x,a=nav()
  if a>=205:
   if x<80:
    if view in(0,2):gm(-1)
    else:sdn(-1)
   elif x>=240:
    if view in(0,2):gm(1)
    else:sdn(1)
   elif view==1 or view==2:view=0
   elif view==3:view=1
   else:
    k=ui.choose('MAREAS V0.3',['Cambiar puerto','Elegir mes y ano','Actualizar / descargar','Grafica mensual','Ver dia','Fuente / ayuda','Salir','Altura a una hora','Ventanas de marea','Grafica 3 / 7 dias','Vivas / muertas','Nivel total / residuo'])
    if k is None:continue
    if k==0:cp()
    elif k==1:cm()
    elif k==2:load(True)
    elif k==3:view=2
    elif k==4:view=1
    elif k==5:sinfo()
    elif k==6:return
    elif k==7:qh()
    elif k==8:thr()
    elif k==9:multi()
    elif k==10:spring()
    elif k==11:rsd()
  elif view==0 and dat and 55<=a<199 and 5<=x<313:
   n=(a-55)//24*7+(x-5)//44-wd(y,m,1)+1
   if 1<=n<=days(y,m):day=n;view=1
  elif view==1:
   if a<57 and x>=240:
    k=ui.choose('HERRAMIENTAS DEL DIA',['Altura a una hora','Ventanas de marea','Grafica 3 / 7 dias','Vivas / muertas','Nivel total / residuo','Grafica diaria'])
    if k==0:qh()
    elif k==1:thr()
    elif k==2:multi()
    elif k==3:spring()
    elif k==4:rsd()
    elif k==5:view=3
   elif dat and len(gp(dat,y,m)[day-1])>6:
    inf('TODOS LOS EXTREMOS',[htime(t)+' '+('Pleamar' if k=='H' else 'Bajamar')+' '+fmt(h)+' m' for d,t,h,k in gp(dat,y,m)[day-1]])
   else:view=3
  elif view==2 and dat and 37<=x<312 and 60<=a<189:
   day=max(1,min(days(y,m),1+int((x-38)*(days(y,m)-1)/270+.5)));view=1
