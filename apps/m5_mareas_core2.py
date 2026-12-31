# Mareas V0.1.1 - M5Stack Core2. IHM y NOAA, cache microSD.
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
NOAA_PORTS='9414290:San Francisco CA|8518750:The Battery New York|8443970:Boston MA|9447130:Seattle WA|1612340:Honolulu HI|9410170:San Diego CA|8724580:Key West FL|8665530:Charleston SC|8771450:Galveston TX|9455920:Anchorage AK'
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
    if not s.isdigit() or not (1<=len(s)<=4 if provider=='IHM' else len(s)==7):raise ValueError('ID de puerto no valido')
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
        k=ui.choose('FUENTE DE MAREAS',['IHM Espana, Lisboa, Tanger','NOAA EE.UU.','NOAA: introducir ID','Actualizar catalogo IHM'])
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
                q=ui.keyboard('ID NOAA (7 digitos)',False)
                if q is None:return
                q=ident(q,'NOAA')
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
        header();txt('%02d/%02d  Pleamar / bajamar'%(day,m),8,42,WHITE)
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
    def source_info():
        lines=['Marea astronomica, sin efecto meteorologico.','Horas base UTC. Calendario por dia UTC.','P = pleamar (dorado), B = bajamar (azul).','Local: hora oficial Espana/Lisboa; un dia distinto se indica antes de la hora.','Tanger y NOAA: UTC solamente.','Alturas en metros, datum de cada fuente. No mezclar referencias verticales.','IHM: Anuario; NOAA: MLLW.','La grafica diaria interpola extremos, no es nivel real medido.','No sustituye cartas, mareografo ni boletines oficiales para maniobras.','SD: /sd/Mareas. Usa Gestor SD para borrar meses.','IHM: catalogo oficial, no incluye todos los puertos mediterraneos.','NOAA: puertos seleccionados o ID de estacion.']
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
                k=ui.choose('MAREAS V0.1.1',['Cambiar puerto','Elegir mes y ano','Actualizar / descargar','Grafica mensual','Ver dia','Fuente / ayuda','Salir'])
                if k is None:continue
                if k==0:choose_port()
                elif k==1:choose_month()
                elif k==2:load(True)
                elif k==3:view=2
                elif k==4:view=1
                elif k==5:source_info()
                elif k==6:return
        elif view==0 and data and 55<=a<199 and 5<=x<313:
            n=(a-55)//24*7+(x-5)//44-weekday(y,m,1)+1
            if 1<=n<=days(y,m):day=n;view=1
        elif view==1:
            if data and len(groups(data,y,m)[day-1])>6:
                info('TODOS LOS EXTREMOS',[htime(t)+' '+('Pleamar' if k=='H' else 'Bajamar')+' '+fmt(h)+' m' for d,t,h,k in groups(data,y,m)[day-1]])
            else:view=3
        elif view==2 and data and 37<=x<312 and 60<=a<189:
            day=max(1,min(days(y,m),1+int((x-38)*(days(y,m)-1)/270+.5)));view=1
