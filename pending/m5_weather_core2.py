# M5 Weather V0.1 - Open-Meteo personal use
import M5,time,gc,json,esp32
BG=0x0c1828
CARD=0x192c40
BLUE=0x315875
GREEN=0x168447
WHITE=0xffffff
MUTED=0xa8bed2
CYAN=0x66cfff
GOLD=0xffc65b
DEFAULT=['Madrid','Espana',40.4168,-3.7038]
def encode(s):
    return ''.join(chr(c) if 48<=c<=57 or 65<=c<=90 or 97<=c<=122 or c in (45,46,95,126) else '%%%02X'%c for c in s.encode('utf-8'))
def request(url):
    import requests
    gc.collect()
    response=None
    try:
        response=requests.get(url,timeout=12)
        if response.status_code!=200: raise ValueError('HTTP '+str(response.status_code))
        return response.json()
    finally:
        if response is not None: response.close()
        gc.collect()
def forecast(city):
    url='https://api.open-meteo.com/v1/forecast?latitude=%.5f&longitude=%.5f'%(city[2],city[3])
    url+='&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,is_day,wind_speed_10m,wind_direction_10m&hourly=temperature_2m,precipitation_probability&forecast_hours=25&timezone=auto'
    d=request(url)
    c=d['current']; h=d['hourly']
    for k in ('temperature_2m','relative_humidity_2m','apparent_temperature','weather_code','wind_speed_10m','wind_direction_10m'):
        if c.get(k) is None: raise ValueError('Dato ausente: '+k)
    if not h['time']: raise ValueError('Sin prevision')
    # Probability for the next hourly interval ending after current time.
    idx=next((i for i,t in enumerate(h['time']) if t>c['time']),0)
    return c,h,idx
def load():
    try:
        n=esp32.NVS('m5weather')
        buf=bytearray(4096)
        size=n.get_blob('cities',buf)
        d=json.loads(bytes(buf[:size]).decode())
        cities=d['cities']; selected=d['selected']
        if not 1<=len(cities)<=20 or not 0<=selected<len(cities): raise ValueError('config')
        for c in cities:
            if len(c)!=4 or not isinstance(c[0],str) or not isinstance(c[1],str) or not -90<=c[2]<=90 or not -180<=c[3]<=180: raise ValueError('city')
        return cities,selected
    except Exception: return [DEFAULT[:]],0
def save(cities,selected):
    data=json.dumps({'cities':cities,'selected':selected}).encode()
    if len(data)>4096: raise ValueError('Config demasiado grande')
    n=esp32.NVS('m5weather'); n.set_blob('cities',data); n.commit()
def condition(code):
    if code==0: return 'Despejado'
    if code in (1,2): return 'Parcial nuboso'
    if code==3: return 'Cubierto'
    if code in (45,48): return 'Niebla'
    if code in (71,73,75,77,85,86): return 'Nieve'
    if code>=95: return 'Tormenta'
    return 'Lluvia'
def ejecutar():
    import wifi_v15 as ui
    M5.begin()
    lcd=M5.Lcd
    cities,selected=load()
    data=None
    updated=None
    error=''
    page=0
    last=time.ticks_ms()
    def txt(s,x,y,size=1,color=WHITE,bg=BG):
        lcd.setTextSize(size); lcd.setTextColor(color,bg); lcd.drawString(str(s),x,y)
    def rect(x,y,w,h,c): lcd.fillRect(x,y,w,h,c)
    def button(i,label,flash=False):
        x=8+i*103
        color=GREEN if flash else BLUE
        rect(x,212,98,24,color); txt(label,x+5,220,1,WHITE,color)
    def status():
        try: connected=ui.wlan().isconnected()
        except Exception: connected=False
        txt('WiFi' if connected else 'OFF',245,8,1,GREEN if connected else GOLD)
        try: txt(str(M5.Power.getBatteryLevel())+'%',278,8,1,MUTED)
        except Exception: txt('--%',278,8,1,MUTED)
    def icon(code,day):
        if code in (0,1,2):
            lcd.fillCircle(248,67,18,GOLD if day else MUTED)
        if code!=0:
            for x,y,r in ((223,85,13),(241,78,17),(260,85,13)): lcd.fillCircle(x,y,r,0xd9e7f4)
            rect(223,85,37,12,0xd9e7f4)
            if code>=51:
                for x in (225,239,253): lcd.drawLine(x,100,x-3,106,CYAN)
    def value(v,suffix=''):
        return '--' if v is None else str(int(round(v)))+suffix
    def draw():
        lcd.fillScreen(BG)
        txt(cities[selected][0][:19],10,8,2)
        txt(cities[selected][1][:35]+'  >',10,30,1,MUTED)
        status()
        rect(8,43,304,1,CARD)
        if data is None:
            txt('Sin datos meteorologicos',12,72,2)
            txt(error[:45],12,110,1,GOLD)
        elif page==0:
            c,h,idx=data
            txt(value(c['temperature_2m'])+' C',10,54,4)
            txt('Sensacion: '+value(c['apparent_temperature'],' C'),12,107,1,MUTED)
            icon(c['weather_code'],c.get('is_day',1))
            txt(condition(c['weather_code']),204,111,1,MUTED)
            direction=c['wind_direction_10m']
            cardinal=('N','NE','E','SE','S','SO','O','NO')[int((direction+22.5)//45)%8]
            for i,(label,v,sub) in enumerate((('HUMEDAD',value(c['relative_humidity_2m'],'%'),''),('VIENTO',value(c['wind_speed_10m']),'km/h '+cardinal),('LLUVIA 1h',value(h['precipitation_probability'][idx],'%'),h['time'][idx][-5:]))):
                x=8+i*104; rect(x,125,96,66,CARD)
                txt(label,x+7,134,1,MUTED,CARD)
                txt(v,x+7,150,2,CYAN if i!=1 else WHITE,CARD)
                txt(sub,x+7,177,1,MUTED,CARD)
        else:
            c,h,idx=data
            txt('PROXIMAS 24h',10,48,1,MUTED)
            ids=list(range(idx,min(idx+24,len(h['time'])),4))
            vals=[h['temperature_2m'][i] for i in ids]
            valid=[v for v in vals if v is not None]
            lo=min(valid) if valid else 0
            hi=max(valid) if valid else 1
            prev=None
            for j,i in enumerate(ids):
                x=28+j*52; v=vals[j]
                if v is not None:
                    y=118-int(45*(v-lo)/max(1,hi-lo))
                    if prev: lcd.drawLine(prev[0],prev[1],x,y,GOLD)
                    lcd.fillCircle(x,y,3,GOLD); txt(value(v),x-8,y-12,1,GOLD)
                    prev=(x,y)
                else: prev=None
                p=h['precipitation_probability'][i]
                if p is not None:
                    bh=int(p*0.42); rect(x-9,184-bh,18,max(1,bh),CYAN)
                    txt(value(p,'%'),x-10,170-bh,1,CYAN)
                txt(h['time'][i][-5:],x-15,190,1,MUTED)
        if data is not None:
            stale=bool(error) or time.ticks_diff(time.ticks_ms(),updated)>900000
            txt(('ANTIGUO ' if stale else 'Datos ')+data[0]['time'][-5:]+'  Open-Meteo',8,201,1,GOLD if stale else MUTED)
        else: txt('Open-Meteo',8,201,1,MUTED)
        for i,label in enumerate(('ACTUALIZAR','VOLVER' if page else 'PREVISION','SALIR')): button(i,label)
    def refresh():
        nonlocal data,updated,error,last
        rect(8,195,304,15,BG); txt('Consultando Internet...',8,199,1,MUTED)
        try:
            if not ui.wlan().isconnected(): raise ValueError('WiFi desconectada')
            new=forecast(cities[selected])
            data=new; updated=time.ticks_ms(); error=''
        except Exception as e: error=str(e)[:45]
        last=time.ticks_ms()
        draw()
    def locations():
        nonlocal selected,data,updated,error,page
        old=cities[selected][:]
        while True:
            rows=[('* ' if i==selected else '')+c[0]+' / '+c[1] for i,c in enumerate(cities)]
            k=ui.choose('UBICACIONES',rows+['Anadir ciudad','Eliminar ciudad','Volver'])
            if k is None or k==len(cities)+2: break
            if k<len(cities):
                selected=k; break
            if k==len(cities):
                if len(cities)>=20:
                    ui.choose('Limite de ciudades',['Maximo 20','Volver']); continue
                q=ui.keyboard('Buscar ciudad',False)
                if not q or len(q.strip())<2: continue
                try:
                    d=request('https://geocoding-api.open-meteo.com/v1/search?name='+encode(q.strip())+'&count=8&language=es&format=json')
                    found=d.get('results',[])
                    if not found: raise ValueError('Sin coincidencias')
                    j=ui.choose('RESULTADOS',[str(c['name'])+' / '+str(c.get('country',''))+' '+str(c.get('admin1','')) for c in found]+['Cancelar'])
                    if j is not None and j<len(found):
                        c=found[j]; item=[c['name'][:40],c.get('country','')[:40],c['latitude'],c['longitude']]
                        if item not in cities: cities.append(item)
                        selected=cities.index(item); break
                except Exception as e: ui.choose('ERROR BUSQUEDA',[str(e)[:45],'Volver'])
            else:
                if len(cities)==1: continue
                j=ui.choose('Eliminar ciudad',[c[0]+' / '+c[1] for c in cities]+['Cancelar'])
                if j is not None and j<len(cities) and ui.choose('Eliminar '+cities[j][0],['Cancelar','Eliminar'])==1:
                    cities.pop(j)
                    if j<selected: selected-=1
                    elif j==selected: selected=0
        try: save(cities,selected)
        except Exception as e: ui.choose('ERROR GUARDADO',[str(e)[:45],'Volver'])
        if cities[selected]!=old:
            data=None; updated=None; error=''; page=0; refresh()
        else: draw()
    draw(); refresh()
    touched=True
    while True:
        M5.update()
        if M5.BtnC.wasPressed(): return True
        touch=M5.Touch.getCount()>0
        if touch and not touched:
            p=M5.Touch.getTouchPointRaw(0); x,y=p[0],p[1]
            if 0<=x<240 and 0<=y<43:
                rect(8,4,230,36,GREEN); txt(cities[selected][0][:19],10,8,2,WHITE,GREEN)
                time.sleep_ms(200); locations()
            elif 212<=y<236 and 8<=x<312:
                i=(x-8)//103
                if i<3 and (x-8)%103<98:
                    button(i,('ACTUALIZAR','VOLVER' if page else 'PREVISION','SALIR')[i],True)
                    time.sleep_ms(200)
                    if i==0: refresh()
                    elif i==1: page=1-page; draw()
                    else: return True
        touched=touch
        if time.ticks_diff(time.ticks_ms(),last)>=900000: refresh()
        time.sleep_ms(40)
