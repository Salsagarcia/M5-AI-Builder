# Mareas V0.2 - M5Stack Core2. IHM y NOAA, cache microSD.
import M5,os,json,time,gc,math
ROOT='/sd/Mareas'
IHM='https://ideihm.covam.es/api-ihm/getmarea?'
NOAA='https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?'
BG=0x102335
PANEL=0x203b50
WHITE=0xffffff
MUTED=0x9eb7c9
CYAN=0x71d9fa
GOLD=0xffc763
BLUE=0x315875
GREEN=0x168447
MONTHS=['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre']
# Cached fallback catalog: IDs checked against IHM getlist, 2026.
IHM_PORTS='71:A Guarda|49:Algeciras|57:Arinaga GC|53:Arrecife|7:Aviles|32:Ayamonte|30:Baiona|47:Barbate|72:Bermeo|2:Bilbao|37:Bonanza|13:Burela|42:Cadiz|22:Camarinas|16:Carino|17:Cedeira|51:Ceuta|39:Chipiona|15:Cillero|46:Conil|20:A Coruna|8:Cudillero|41:El Puerto Santa Maria|18:Ferrol|23:Fisterra|12:Foz|44:Gallineras|6:Gijon|64:Granadilla Tenerife|33:Isla Canela|34:Isla Cristina|43:La Carraca|70:Langosteira|31:Lisboa Portugal|4:Llanes|63:Los Cristianos|61:Los Gigantes|21:Malpica|28:Marin|36:Mazagon|55:Morro Jable|9:Navia|1:Pasajes|58:Pasito Blanco GC|24:Portosin|62:Puerto de la Cruz|67:La Estaca El Hierro|56:Puerto de la Luz GC|59:Puerto de las Nieves|54:Puerto del Rosario|35:Punta Umbria|11:Ribadeo|5:Ribadesella|40:Rota|19:Sada Fontan|14:San Cibrao|45:Sancti Petri|65:San Sebastian Gomera|3:Santander|25:Santa Uxia de Ribeira|27:Sanxenxo|38:Sevilla|50:Sotogrande|66:Santa Cruz La Palma|60:Santa Cruz Tenerife|52:Tanger Marruecos|10:Tapia|48:Tarifa|29:Vigo|26:Vilagarcia'
# NOAA known station identifiers; live validation uses official predictions endpoint.
NOAA_PORTS='9414290:San Francisco CA|8518750:The Battery New York|8443970:Boston MA|9447130:Seattle WA|1612340:Honolulu HI|9410170:San Diego CA|8724580:Key West FL|8665530:Charleston SC|8771450:Galveston TX|9455920:Anchorage AK|9755371:San Juan Puerto Rico|1630000:Apra Harbor Guam|1631428:Pago Bay Guam|1633227:Tanapag Saipan|1770000:Pago Pago Samoa|1820000:Kwajalein Marshall|1890000:Wake Island|1619910:Midway|8638610:Sewells Point Norfolk|TPT2623:Saipan Harbor|TPT2625:Tinian|TPT2627:Rota Islas Marianas'
CANARY=(53,54,55,56,57,58,59,60,61,62,63,64,65,66,67)
def ascii_text(s):
    out=''
    a='áéíóúüñÁÉÍÓÚÜÑ'
    b='aeiouunAEIOUUN'
    for c in str(s):
        i=a.find(c)
        out+=b[i] if i>=0 else (c if 32<=ord(c)<127 else '?')
    return out
def ports(s,provider):
    return [[provider]+r.split(':',1) for r in s.split('|')]
def ident(s,provider):
    s=str(s)
    if provider=='IHM':ok=s.isdigit() and 1<=len(s)<=4
    elif provider=='NOAA':ok=len(s)==7 and all(c in '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ' for c in s)
    else:ok=False
    if not ok:raise ValueError('ID de puerto no valido')
    return s
def leap(y):return y%4==0 and (y%100!=0 or y%400==0)
def days(y,m):
    if not 1<=m<=12 or not 1900<=y<=2100:raise ValueError('Fecha fuera de rango')
    return (31,29 if leap(y) else 28,31,30,31,30,31,31,30,31,30,31)[m-1]
def month_key(y,m):
    days(y,m);return '%04d%02d'%(y,m)
def change_month(y,m,d):
    n=y*12+m-1+d;return n//12,n%12+1
def weekday(y,m,d):
    # Monday=0. Gregorian calendar.
    n=y-1
    return (365*n+n//4-n//100+n//400+sum(days(y,k) for k in range(1,m))+d-1)%7
def shift_day(y,m,d,k):
    d+=k
    if d<1:
        y,m=change_month(y,m,-1);d=days(y,m)
    elif d>days(y,m):
        y,m=change_month(y,m,1);d=1
    return y,m,d
def htime(t):
    return '%02d:%02d'%(t//60,t%60)
def local_hour(port,y,m,d,t):
    # UTC calendar, local time displayed alongside each event. EU DST switch at 01 UTC.
    if port[0]!='IHM' or port[1]=='52' or int(port[1])>72:return None
    std=0 if int(port[1]) in CANARY or port[1]=='31' else 1
    start=31-(weekday(y,3,31)+1)%7
    end=31-(weekday(y,10,31)+1)%7
    summer=(3<m<10 or m==3 and (d>start or d==start and t>=60) or m==10 and (d<end or d==end and t<60))
    v=t+60*(std+int(summer));dd=d
    if v>=1440:
        _,_,dd=shift_day(y,m,d,1);v-=1440
    return ('%02d '%dd if dd!=d else '')+htime(v)
def mount():
    import core_payload as core
    if not core.mount_sd():return False
    try:os.mkdir(ROOT)
    except OSError:pass
    os.listdir(ROOT);return True
def sync():
    if hasattr(os,'sync'):os.sync()
def file_exists(p):
    try:os.stat(p);return True
    except OSError:return False
def cache_read(name,limit=40000):
    for suffix in ('','.bak'):
        try:
            with open(ROOT+'/'+name+suffix,'r') as f:s=f.read(limit+1)
            if len(s)>limit:raise ValueError('Cache demasiado grande')
            return json.loads(s)
        except Exception:pass
    return None
def cache_write(name,d):
    p=ROOT+'/'+name;t=p+'.tmp';b=p+'.bak'
    with open(t,'w') as f:json.dump(d,f)
    sync()
    if file_exists(p):
        if file_exists(b):os.remove(b)
        os.rename(p,b);sync()
    try:os.rename(t,p);sync()
    except Exception:
        if not file_exists(p) and file_exists(b):os.rename(b,p);sync()
        raise
    if file_exists(b):os.remove(b);sync()
def request(url):
    import requests
    gc.collect();r=None
    try:
        r=requests.get(url,timeout=18)
        if r.status_code!=200:raise ValueError('HTTP '+str(r.status_code))
        return r.json()
    finally:
        if r is not None:r.close()
        gc.collect()
def download_catalog():
    d=request(IHM+'request=getlist&format=json')
    root=d.get('estaciones',d.get('mareas',{}))
    out=[];seen=set()
    for r in root['puertos']:
        i=ident(r['id'],'IHM')
        name=ascii_text(r.get('puerto','Puerto '+i))[:60]
        if i not in seen:out.append(['IHM',i,name]);seen.add(i)
    if not 1<=len(out)<=300:raise ValueError('Catalogo vacio o invalido')
    return sorted(out,key=lambda x:x[2].lower())
def parse_event(date,hour,height,kind,y,m):
    prefix='%04d-%02d-'%(y,m)
    if not isinstance(date,str) or len(date)!=10 or not date.startswith(prefix):raise ValueError('Fecha de respuesta incorrecta')
    day=int(date[8:])
    if not 1<=day<=days(y,m):raise ValueError('Dia incorrecto')
    if not isinstance(hour,str) or len(hour)!=5 or hour[2]!=':':raise ValueError('Hora incorrecta')
    h=int(hour[:2]);n=int(hour[3:])
    if not 0<=h<24 or not 0<=n<60:raise ValueError('Hora incorrecta')
    v=float(height)
    if not -30<=v<=30:raise ValueError('Altura no valida')
    if kind not in ('H','L'):raise ValueError('Tipo de marea desconocido')
    return [day,h*60+n,v,kind]
def validate(d,port,y,m):
    if d['source']!=port[0] or d['id']!=port[1] or d['month']!=month_key(y,m):raise ValueError('Cache no corresponde')
    rows=d['rows']
    if not 1<=len(rows)<=250:raise ValueError('Sin eventos o demasiados')
    old=(-1,-1)
    for day,t,v,k in rows:
        if type(day)!=int or type(t)!=int or not 1<=day<=days(y,m) or not 0<=t<1440 or not -30<=v<=30 or k not in ('H','L') or (day,t)<=old:raise ValueError('Evento invalido')
        old=(day,t)
    return d
def download(port,y,m):
    provider,i,name=port;ident(i,provider);key=month_key(y,m)
    if provider=='IHM':
        d=request(IHM+'request=gettide&id='+i+'&format=json&month='+key)
        a=d['mareas']
        if str(a['id'])!=i:raise ValueError('Puerto incorrecto')
        raw=a['datos']['marea'];name=ascii_text(a.get('puerto',name))[:60]
        rows=[parse_event(r['fecha'],r['hora'],r['altura'],{'pleamar':'H','bajamar':'L'}.get(r['tipo']),y,m) for r in raw]
        datum='Cero hidrografico (Anuario IHM)' if i not in ('31','52') else 'Referencia local IHM'
    elif provider=='NOAA':
        d=request(NOAA+'begin_date='+key+'01&end_date='+key+('%02d'%days(y,m))+'&station='+i+'&product=predictions&datum=MLLW&time_zone=gmt&interval=hilo&units=metric&format=json&application=M5Mareas')
        if 'error' in d:raise ValueError(str(d['error'].get('message','Error NOAA'))[:90])
        rows=[parse_event(r['t'][:10],r['t'][11:16],r['v'],r['type'],y,m) for r in d['predictions']]
        datum='MLLW (NOAA)'
    else:raise ValueError('Fuente desconocida')
    rows.sort(key=lambda r:(r[0],r[1]))
    return validate({'source':provider,'id':i,'name':name,'month':key,'datum':datum,'rows':rows},port,y,m)
def cache_name(port,y,m):
    return port[0]+'_'+ident(port[1],port[0])+'_'+month_key(y,m)+'.json'
def groups(d,y,m):
    out=[[] for _ in range(days(y,m))]
    if d:
        for r in d['rows']:out[r[0]-1].append(r)
    return out
def extrema(gr):
    hi=[r[2] for r in gr if r[3]=='H'];lo=[r[2] for r in gr if r[3]=='L']
    return max(hi) if hi else None,min(lo) if lo else None
def fmt(v):return '--' if v is None else '%.2f'%v
def config(sd):
    d=cache_read('preferencias.json',4096) if sd else None
    if isinstance(d,dict):
        try:
            p=d['port'];ident(p[1],p[0])
            if p[0] in ('IHM','NOAA') and isinstance(p[2],str):return p
        except Exception:pass
    return ['IHM','56','Puerto de la Luz GC']
# Times relative to the beginning of the selected UTC month, in minutes.
def timeline(current,prev=None,nxt=None):
    if not current:return []
    k=current['month'];y=int(k[:4]);m=int(k[4:])
    out=[];py,pm=change_month(y,m,-1)
    for d,off,lim in ((prev,-days(py,pm)*1440 if prev else 0,2),
                      (current,0,0),(nxt,days(y,m)*1440,0)):
        if not d:continue
        if d['source']!=current['source'] or d['id']!=current['id'] or d['datum']!=current['datum']:continue
        rows=d['rows']
        if lim>0:rows=rows[-lim:]
        elif lim<0:rows=rows[:-lim]
        for day,t,h,kind in rows:out.append(((day-1)*1440+t+off,h,kind))
    return sorted(out)
def validseg(a,b):
    return 0<b[0]-a[0]<=1200 and a[2]!=b[2] and ((a[2]=='H')==(a[1]>=b[1]))
def height_at(rows,t):
    for i,a in enumerate(rows):
        if a[0]==t:return a[1]
        if i+1<len(rows):
            b=rows[i+1]
            if a[0]<t<b[0]:
                if not validseg(a,b):return None
                f=(t-a[0])/(b[0]-a[0])
                return a[1]+(b[1]-a[1])*(1-math.cos(math.pi*f))/2
    return None
def windows(rows,start,end,h):
    # Analytic crossings of cosine interpolation. No gaps bridged.
    out=[]
    for i in range(len(rows)-1):
        a,b=rows[i:i+2]
        if not validseg(a,b) or b[0]<=start or a[0]>=end:continue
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
def coverage(rows,start,end):
    n=0
    for i in range(len(rows)-1):
        a,b=rows[i:i+2]
        if validseg(a,b):n+=max(0,min(end,b[0])-max(start,a[0]))
    return min(end-start,n)
def range_classes(gr):
    # Relative monthly daily tidal range, not a lunar ephemeris.
    vals=[]
    for r in gr:
        h,l=extrema(r);vals.append(h-l if h is not None and l is not None else None)
    a=sorted(v for v in vals if v is not None)
    if len(a)<7 or a[-1]-a[0]<.05:return vals,['--']*len(vals)
    lo=a[(len(a)-1)//3];hi=a[2*(len(a)-1)//3]
    if hi-lo<.005:return vals,['--']*len(vals)
    return vals,[('--' if v is None else 'Viva' if v>=hi else 'Muerta' if v<=lo else 'Media') for v in vals]
def stamp(t):
    t=int(t);d=t//1440+1
    return '%02d %s'%(d,htime(t%1440))
def noaa_residual(port,y,m,day):
    if port[0]!='NOAA':raise ValueError('Sin modelo residual compatible para IHM')
    key=month_key(y,m)+'%02d'%day
    q=NOAA+'begin_date='+key+'&end_date='+key+'&station='+ident(port[1],'NOAA')+'&datum=MLLW&time_zone=gmt&units=metric&format=json&application=M5Mareas'
    # Hourly astronomical predictions vs matching timestamps of 6-min OFS.
    ac=request(q+'&product=predictions&interval=h')
    if 'error' in ac:raise ValueError(str(ac['error'].get('message','Sin marea')))
    astro={}
    for r in ac['predictions']:
        if r['t'][:10]=='%04d-%02d-%02d'%(y,m,day):
            v=float(r['v'])
            if -30<=v<=30:astro[r['t']]=v
    del ac;gc.collect()
    fc=request(q+'&product=ofs_water_level')
    if 'error' in fc:raise ValueError(str(fc['error'].get('message','Sin OFS')))
    if str(fc.get('metadata',{}).get('id',''))!=port[1]:raise ValueError('Estacion OFS no verificada')
    rows=[]
    for r in fc['data']:
        t=r['t']
        if t in astro:
            try:v=float(r['v'])
            except (ValueError,TypeError):continue
            if -30<=v<=30:rows.append([t[11:16],astro[t],v,v-astro[t]])
    rows.sort()
    if not rows:raise ValueError('No hay horas coincidentes')
    return rows

def ejecutar():
    import wifi_v15 as ui
    lcd=M5.Lcd
    try:sd=mount()
    except Exception:sd=False
    port=config(sd);data=None;origin='';err=''
    try:
        z=time.localtime();y,m=z[:2]
        if not 2024<=y<=2099:raise ValueError()
    except Exception:y,m=2027,1
    day=1;view=0
    def txt(s,x,y,col=WHITE,bg=BG,size=1):
        lcd.setTextSize(size);lcd.setTextColor(col,bg);lcd.drawString(ascii_text(s),x,y)
    def rect(x,y,w,h,c):lcd.fillRect(x,y,w,h,c)
    def btn(s,x,w,c=BLUE):
        rect(x,205,w,29,c);txt(s,x+5,215,WHITE,c)
    def nav():
        while M5.Touch.getCount():M5.update();time.sleep_ms(15)
        while True:
            M5.update()
            if M5.BtnA.wasPressed():return 40,220
            if M5.BtnB.wasPressed():return 160,220
            if M5.BtnC.wasPressed():return 280,220
            if M5.Touch.getCount():
                p=M5.Touch.getTouchPointRaw(0);x,y=p[0],p[1]
                while M5.Touch.getCount():M5.update();time.sleep_ms(15)
                return x,y
            time.sleep_ms(15)
    def info(title,lines):
        flat=[]
        for line in lines:
            s=ascii_text(line)
            while len(s)>46:
                k=s.rfind(' ',0,47)
                if k<1:k=46
                flat.append(s[:k]);s=s[k:].lstrip()
            flat.append(s)
        k=0
        while True:
            lcd.fillScreen(BG);txt(title[:43],8,8,CYAN)
            txt('%d/%d'%(k//9+1,max(1,(len(flat)+8)//9)),272,8,MUTED)
            for i,s in enumerate(flat[k:k+9]):txt(s,8,36+18*i)
            btn('< A',8,65);btn('VOLVER B',85,150);btn('C >',247,65)
            x,a=nav()
            if a>=205:
                if x<80:k=max(0,k-9)
                elif x>=240:k=min(max(0,(len(flat)-1)//9)*9,k+9)
                else:return
    def load(force=False):
        nonlocal data,origin,err,sd
        data=None;origin='';err=''
        name=cache_name(port,y,m)
        if sd:
            try:old=validate(cache_read(name),port,y,m)
            except Exception:old=None
        else:old=None
        if old is not None and not force:data=old;origin='SD';return
        ui.screen('Consultando '+port[0]+'...')
        try:
            new=download(port,y,m)
            data=new;origin='RED' if sd else 'RED sin SD'
            if sd:
                try:cache_write(name,new);origin='RED+SD'
                except Exception:err='No se pudo guardar en SD'
        except Exception as e:
            err=ascii_text(str(e))[:80]
            if old is not None:data=old;origin='SD (sin actualizar)'
    def choose_port():
        nonlocal port,day,view
        k=ui.choose('FUENTE DE MAREAS',['IHM Espana, Lisboa, Tanger','NOAA America / Pacifico','NOAA: introducir ID','Actualizar catalogo IHM'])
        if k is None:return
        try:
            if k in (0,3):
                if k==3:
                    arr=download_catalog()
                    if sd:cache_write('catalogo_ihm.json',arr)
                else:arr=cache_read('catalogo_ihm.json') if sd else None
                if not isinstance(arr,list) or not arr:arr=ports(IHM_PORTS,'IHM')
            elif k==1:arr=ports(NOAA_PORTS,'NOAA')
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
                    arr=[p for p in arr if ascii_text(q).lower() in p[2].lower()]
                if not arr:info('PUERTOS',['Sin coincidencias']);return
                arr=sorted(arr,key=lambda p:p[2].lower())
                j=ui.choose('PUERTOS',[p[2][:39] for p in arr])
                if j is None:return
            else:j=0
            p=arr[j];ident(p[1],p[0]);port=p;day=1;view=0
            if sd:
                try:cache_write('preferencias.json',{'port':port})
                except Exception:pass
            load()
        except Exception as e:info('ERROR',[str(e)])
    def go_month(delta):
        nonlocal y,m,day
        a,b=change_month(y,m,delta)
        if not 1900<=a<=2100:return
        y,m=a,b;day=1;load()
    def choose_month():
        nonlocal y,m,day,view
        s=ui.keyboard('Ano (YYYY)',False)
        if s is None:return
        try:
            a=int(s)
            j=ui.choose('MES',MONTHS)
            if j is None:return
            days(a,j+1);y,m=a,j+1;day=1;view=0;load()
        except Exception as e:info('FECHA',[str(e)])
    def header():
        lcd.fillScreen(BG)
        txt((data['name'] if data else port[2])[:42],8,7,CYAN)
        txt(MONTHS[m-1]+' '+str(y),8,22,WHITE)
        txt(port[0]+' UTC '+origin[:9],180,22,MUTED)
    def calendar():
        header()
        if not data:
            txt('Sin datos del mes',10,72,GOLD,size=2)
            txt(err[:46],10,106,MUTED);txt('B: opciones / descargar',10,135)
        else:
            gr=groups(data,y,m);w=weekday(y,m,1)
            for i,s in enumerate(('L','M','X','J','V','S','D')):txt(s,19+i*44,43,MUTED)
            for i,r in enumerate(gr):
                j=i+w;x=5+j%7*44;a=55+j//7*24
                bg=PANEL if i+1!=day else 0x34617b
                rect(x,a,42,23,bg);txt(str(i+1),x+2,a+1,WHITE,bg)
                hi,lo=extrema(r)
                txt('--' if hi is None else '%.1f'%hi,x+17,a+1,GOLD,bg)
                txt('--' if lo is None else '%.1f'%lo,x+17,a+12,CYAN,bg)
            # Calendar cells: day number and rounded maximum/minimum.
            # Exact times and millimetres are in the daily view.
        btn('< MES',8,65);btn('B MENU',85,150);btn('MES >',247,65)
    def daily():
        header();txt('%02d/%02d  Pleamar / bajamar'%(day,m),8,42,WHITE);rect(245,39,67,16,BLUE);txt('CALC.',250,44,WHITE,BLUE)
        if not data:txt('Sin datos',8,84,GOLD)
        else:
            r=groups(data,y,m)[day-1]
            local=local_hour(port,y,m,day,0) is not None
            txt('UTC        Altura m     '+('Local' if local else 'Tipo'),8,58,MUTED)
            for i,v in enumerate(r[:6]):
                d,t,h,k=v;col=GOLD if k=='H' else CYAN
                txt(('P ' if k=='H' else 'B ')+htime(t),8,74+i*17,col)
                txt('%.3f'%h,105,74+i*17,col)
                txt(local_hour(port,y,m,d,t) if local else ('Pleamar' if k=='H' else 'Bajamar'),214,74+i*17,col)
            if len(r)>6:txt('Mas eventos: toca tabla',8,179,GOLD)
            elif r:
                hi,lo=extrema(r)
                txt('Rango dia: '+(fmt(hi-lo)+' m' if hi is not None and lo is not None else 'N/D'),8,179,MUTED)
            else:txt('Sin extremos publicados',8,103,GOLD)
            txt(data['datum'][:46],8,191,MUTED)
        btn('< DIA',8,65);btn('B MES',85,150);btn('DIA >',247,65)
    def graph():
        header()
        txt('Envolvente mensual (m)',8,43,CYAN)
        if data:
            gr=groups(data,y,m);vals=[r[2] for r in data['rows']];lo=min(vals);hi=max(vals);span=max(.1,hi-lo)
            for k in range(5):
                p=171-k*25;lcd.drawLine(37,p,310,p,PANEL);txt('%.1f'%(lo+span*k/4),2,p-4,MUTED)
            for i,r in enumerate(gr):
                h,l=extrema(r);x=38+i*270//max(1,len(gr)-1)
                if h is not None and l is not None:lcd.drawLine(x,171-int(100*(l-lo)/span),x,171-int(100*(h-lo)/span),MUTED)
                if h is not None:lcd.fillCircle(x,171-int(100*(h-lo)/span),2,GOLD)
                if l is not None:lcd.fillCircle(x,171-int(100*(l-lo)/span),2,CYAN)
                if i%5==0:txt(str(i+1),x-4,178,MUTED)
            txt('P max '+fmt(hi)+'    B min '+fmt(lo)+' m',8,191,MUTED)
        else:txt('Sin datos',8,85,GOLD)
        btn('< MES',8,65);btn('B VOLVER',85,150);btn('MES >',247,65)
    def day_graph():
        # Plot only published extrema for chosen UTC day; connectors are illustrative.
        r=groups(data,y,m)[day-1] if data else []
        lcd.fillScreen(BG);txt('%02d/%02d/%04d UTC'%(day,m,y),8,8,CYAN)
        txt('Altura (m) | extremos',8,27,MUTED)
        if r:
            lo=min(v[2] for v in r);hi=max(v[2] for v in r);span=max(.1,hi-lo)
            for k in range(5):
                a=163-k*28;lcd.drawLine(37,a,310,a,PANEL);txt('%.1f'%(lo+span*k/4),2,a-4,MUTED)
            for k in range(5):
                x=37+k*68;txt('%02d:00'%(k*6),min(288,x-12),171,MUTED)
            prev=None
            for d,t,h,k in r:
                x=37+int(273*t/1440);a=163-int(112*(h-lo)/span)
                if prev:
                    # Cosine interpolation between extrema, not additional predicted data.
                    x1,a1=prev
                    for j in range(1,21):
                        f=j/20;xx=int(x1+(x-x1)*f)
                        yy=int(a1+(a-a1)*(1-math.cos(math.pi*f))/2)
                        if j==1:lx,ly=x1,a1
                        lcd.drawLine(lx,ly,xx,yy,MUTED);lx,ly=xx,yy
                lcd.fillCircle(x,a,3,GOLD if k=='H' else CYAN);prev=x,a
            txt('Curva interpolada orientativa',8,190,MUTED)
        else:txt('Sin extremos publicados',8,80,GOLD)
        btn('< DIA',8,65);btn('B VOLVER',85,150);btn('DIA >',247,65)
    def step_day(d):
        nonlocal day,y,m
        n=day+d
        if n<1 or n>days(y,m):
            a,b,c=shift_day(y,m,day,d)
            if 1900<=a<=2100:y,m,day=a,b,c;load()
        else:day=n
    def flank(delta):
        a,b=change_month(y,m,delta)
        if not 1900<=a<=2100:return None
        name=cache_name(port,a,b)
        try:
            if sd:return validate(cache_read(name),port,a,b)
        except Exception:pass
        try:
            ui.screen('Buscando mes adyacente...')
            r=download(port,a,b)
            if sd:
                try:cache_write(name,r)
                except Exception:pass
            return r
        except Exception:return None
    def series(start,end):
        # Fetch bordering months only if needed; never extrapolate.
        n=days(y,m)*1440
        base=timeline(data)
        if not base:return []
        prev=flank(-1) if start<base[0][0] else None
        nxt=flank(1) if end>base[-1][0] else None
        return timeline(data,prev,nxt)
    def query_height():
        if not data:info('ALTURA',['No hay datos del mes']);return
        q=ui.keyboard('Hora UTC HH:MM',False)
        if q is None:return
        try:
            a,b=q.split(':');h=int(a);mi=int(b)
            if not 0<=h<24 or not 0<=mi<60:raise ValueError('Hora UTC no valida')
            t=(day-1)*1440+h*60+mi
            r=series(t,t);v=height_at(r,t)
            info('ALTURA ESTIMADA',[data['name'],'%02d/%02d/%04d %02d:%02d UTC'%(day,m,y,h,mi),
                 'Altura: '+(fmt(v)+' m' if v is not None else 'N/D; faltan extremos validos'),data['datum'],'Interpolacion cosenoidal de marea astronomica. No nivel observado.'])
        except Exception as e:info('HORA',[str(e)])
    def threshold():
        if not data:info('VENTANAS',['No hay datos del mes']);return
        q=ui.keyboard('Altura minima (m)',False)
        if q is None:return
        try:
            h=float(q.replace(',','.'))
            if not -30<=h<=30:raise ValueError('Altura no valida')
            k=ui.choose('PERIODO',['Dia seleccionado','Mes completo'])
            if k is None:return
            start=(day-1)*1440 if k==0 else 0
            end=start+1440 if k==0 else days(y,m)*1440
            r=series(start,end);w=windows(r,start,end,h)
            lines=['Umbral: %.2f m | %s %04d'%(h,MONTHS[m-1],y),data['datum'],
                   'UTC: dia hh:mm - dia hh:mm','Interpolado, no margen de seguridad']
            for a,b in w:
                a=int(math.ceil(a-1e-8));b=int(math.floor(b+1e-8))
                if b<=a:continue
                endstr=stamp(b) if b<days(y,m)*1440 else 'fin mes 24:00'
                lines.append(stamp(a)+' - '+endstr+' (%dh%02d)'%((b-a)//60,(b-a)%60))
            if len(lines)==4:lines.append('Sin ventana en tramos calculables.')
            c=coverage(r,start,end)
            if c<end-start:lines.append('AVISO: %.1f%% de periodo sin cobertura.'%(100*(1-c/(end-start))))
            info('VENTANAS DE MAREA',lines)
        except Exception as e:info('VENTANAS',[str(e)])
    def several_days():
        if not data:info('GRAFICA',['Sin datos']);return
        k=ui.choose('PERIODO',['3 dias','7 dias'])
        if k is None:return
        count=(3,7)[k];start=(day-1)*1440
        end=start+count*1440;r=series(start,end)
        samples=[]
        step=30
        for t in range(start,end+1,step):samples.append((t,height_at(r,t)))
        vals=[v for t,v in samples if v is not None]
        lcd.fillScreen(BG);txt('MAREA ASTRONOMICA (m)',8,8,CYAN)
        txt('%02d/%02d/%04d | %d dias UTC'%(day,m,y,count),8,26,MUTED)
        if vals:
            lo,hi=min(vals),max(vals);span=max(.1,hi-lo)
            for i in range(5):
                a=169-i*29;lcd.drawLine(37,a,310,a,PANEL);txt('%.1f'%(lo+span*i/4),2,a-4,MUTED)
            prev=None
            for t,v in samples:
                if v is None:prev=None;continue
                x=37+int(273*(t-start)/(end-start));a=169-int(116*(v-lo)/span)
                if prev:lcd.drawLine(prev[0],prev[1],x,a,CYAN)
                prev=(x,a)
            for t,h,kind in r:
                if start<=t<end:
                    x=37+int(273*(t-start)/(end-start));a=169-int(116*(h-lo)/span)
                    if 35<=a<=169:lcd.fillCircle(x,a,2,GOLD if kind=='H' else CYAN)
            for t in range(start,end,1440):
                txt(str(t//1440+1-(days(y,m) if t>=days(y,m)*1440 else 0)),37+int(273*(t-start)/(end-start)),176,MUTED)
        else:txt('Sin tramos validos',8,90,GOLD)
        txt('Interpolada | cobertura %.0f%%'%(100*coverage(r,start,end)/(end-start)),8,190,MUTED);btn('B VOLVER',85,150)
        while True:
            x,a=nav()
            if a>=205 and 80<=x<240:return
    def spring_neap():
        if not data:info('VIVAS / MUERTAS',['Sin datos']);return
        v,lab=range_classes(groups(data,y,m))
        lines=['Clasificacion relativa del rango diario.','Tercio mayor: viva; menor: muerta.','No calcula fase lunar ni coeficiente.','Dia      Rango m       Tipo']
        for i in range(len(v)):lines.append('%02d       %7s       %s'%(i+1,fmt(v[i]),lab[i]))
        info('AMPLITUD DEL MES',lines)
    def residual():
        if port[0]!='NOAA':
            info('RESIDUO METEOROLOGICO',['No hay modelo de nivel total compatible con el datum IHM integrado.','No se estima el residuo a partir de viento o presion solamente.','Consulta Puertos del Estado / PORTUS.']);return
        ui.screen('Consultando NOAA OFS...')
        try:
            rows=noaa_residual(port,y,m,day)
            lines=['%02d/%02d/%04d UTC, MLLW'%(day,m,y),'NOAA: OFS menos astro, ambos MLLW.','Hora   Astro  Total  Difer. (m)']
            for t,h,v,r in rows:lines.append('%s %6.2f %6.2f %+6.2f'%(t,h,v,r))
            lines+=['Max dif.: %+.2f m'%max(r[3] for r in rows),'Min dif.: %+.2f m'%min(r[3] for r in rows),'Diferencia de modelo; no es residuo medido.','Solo horas disponibles; OFS puede incluir nowcast y forecast.']
            info('NIVEL TOTAL / RESIDUO',lines)
        except Exception as e:info('OFS NO DISPONIBLE',[str(e),'No se inventan datos.'])
    def source_info():
        lines=['Marea astronomica, sin efecto meteorologico.','Horas base UTC. Calendario por dia UTC.','P = pleamar (dorado), B = bajamar (azul).','Local: hora oficial Espana/Lisboa; un dia distinto se indica antes de la hora.','Tanger y NOAA: UTC solamente.','Alturas en metros, datum de cada fuente. No mezclar referencias verticales.','IHM: Anuario; NOAA: MLLW.','La grafica diaria interpola extremos, no es nivel real medido.','No sustituye cartas, mareografo ni boletines oficiales para maniobras.','SD: /sd/Mareas. Usa Gestor SD para borrar meses.','IHM: catalogo oficial, no incluye todos los puertos mediterraneos.','NOAA: puertos seleccionados o ID de estacion.','Ventanas: umbral de marea astronomica; no incluyen el residuo.','Vivas/muertas: terciles relativos de amplitud del mes.','OFS: diferencia entre nivel total y marea astronomica NOAA, si disponible.']
        if data:lines.insert(0,data['datum'])
        if err:lines.insert(0,'Ultimo aviso: '+err)
        info('FUENTE Y REFERENCIAS',lines)
    load()
    while True:
        gc.collect()
        if view==0:calendar()
        elif view==1:daily()
        elif view==2:graph()
        else:day_graph()
        x,a=nav()
        if a>=205:
            if x<80:
                if view in (0,2):go_month(-1)
                else:step_day(-1)
            elif x>=240:
                if view in (0,2):go_month(1)
                else:step_day(1)
            elif view==1 or view==2:view=0
            elif view==3:view=1
            else:
                k=ui.choose('MAREAS V0.2',['Cambiar puerto','Elegir mes y ano','Actualizar / descargar','Grafica mensual','Ver dia','Fuente / ayuda','Salir','Altura a una hora','Ventanas de marea','Grafica 3 / 7 dias','Vivas / muertas','Nivel total / residuo'])
                if k is None:continue
                if k==0:choose_port()
                elif k==1:choose_month()
                elif k==2:load(True)
                elif k==3:view=2
                elif k==4:view=1
                elif k==5:source_info()
                elif k==6:return
                elif k==7:query_height()
                elif k==8:threshold()
                elif k==9:several_days()
                elif k==10:spring_neap()
                elif k==11:residual()
        elif view==0 and data and 55<=a<199 and 5<=x<313:
            n=(a-55)//24*7+(x-5)//44-weekday(y,m,1)+1
            if 1<=n<=days(y,m):day=n;view=1
        elif view==1:
            if a<57 and x>=240:
                k=ui.choose('HERRAMIENTAS DEL DIA',['Altura a una hora','Ventanas de marea','Grafica 3 / 7 dias','Vivas / muertas','Nivel total / residuo','Grafica diaria'])
                if k==0:query_height()
                elif k==1:threshold()
                elif k==2:several_days()
                elif k==3:spring_neap()
                elif k==4:residual()
                elif k==5:view=3
            elif data and len(groups(data,y,m)[day-1])>6:
                info('TODOS LOS EXTREMOS',[htime(t)+' '+('Pleamar' if k=='H' else 'Bajamar')+' '+fmt(h)+' m' for d,t,h,k in groups(data,y,m)[day-1]])
            else:view=3
        elif view==2 and data and 37<=x<312 and 60<=a<189:
            day=max(1,min(days(y,m),1+int((x-38)*(days(y,m)-1)/270+.5)));view=1
