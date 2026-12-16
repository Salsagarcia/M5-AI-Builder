import time
_cache=None
def invalidate():
    global _cache
    _cache=None
def snapshot():
    global _cache
    if _cache is not None: return _cache
    import core_payload as c
    import esp32,json
    apps=c.all_apps()
    d={}
    try:
        nv=esp32.NVS('cat_ui')
        b=bytearray(8192); z=nv.get_blob('prefs',b)
        d=json.loads(bytes(b[:z]).decode())
    except Exception: pass
    groups=[[] for _ in range(6)]
    for n,l in apps:
        default=c.cat_default(n[:-3] if l else n)
        try: g=d.get('local:'+n if l else n,[default,0])[0]
        except Exception: g=default
        if g not in range(6): g=default
        groups[g].append((n,l))
    _cache=(apps,groups)
    return _cache
def name(n):
    names={'inclinometro_core2':'Inclinometro','nivel_ingenieria_core2':'Nivel de ingenieria','m5_weather_core2':'Meteorologia','m5_life_core2':'Juego de la vida','m5_rps_battle_core2':'Piedra papel tijera','m5_file_server_core2':'Servidor de archivos'}
    if n in names: return names[n]
    label=n.replace('.py','').replace('_core2','').replace('_',' ')
    return label[:1].upper()+label[1:]
def installed_menu(k=None):
    import core_payload as c
    import M5,esp32,json
    if k is None: return
    q=None
    if k==7:
        q=c.keyboard('Buscar aplicacion',False)
        if not q: return
    page=0
    while True:
        t=time.ticks_ms()
        apps,groups=snapshot()
        rows=([a for a in apps if q.lower() in (a[0]+' '+name(a[0])).lower()] if k==7 else apps if k==0 else groups[k-1])
        pages=max(1,(len(rows)+3)//4); page=min(page,pages-1)
        c.screen(('TODAS' if k==0 else 'BUSCAR' if k==7 else c.CAT_GROUPS[k-1].upper())+' '+str(len(rows)))
        for i,(n,l) in enumerate(rows[page*4:page*4+4]):
            y=36+i*40
            c.button(('L: ' if l else c.storage_label(n)+': ')+name(n)[:25],8,y,248,35)
            c.button('...',262,y,50,35,0x66539b)
        c.button('<',8,204,55,30); c.button('VOLVER',69,204,182,30); c.button('>',257,204,55,30)
        print('Menu apps ms:',time.ticks_diff(time.ticks_ms(),t))
        x,y=c.touch()
        if 204<=y<234:
            if 69<=x<251: return
            if x<63: page=(page-1)%pages
            elif x>=257: page=(page+1)%pages
            continue
        i=(y-36)//40
        if not 0<=i<4 or (y-36)%40>=35 or page*4+i>=len(rows): continue
        n,l=rows[page*4+i]
        try:
            if 8<=x<256:
                c.flash_button(name(n)[:28],8,36+i*40,248,35)
                c.gestionar_app(n,l,True)
            elif 262<=x<312:
                j=c.choose(name(n),['Gestionar','Cambiar categoria'])
                if j==0: c.gestionar_app(n,l)
                elif j==1:
                    g=c.choose('CATEGORIA',list(c.CAT_GROUPS))
                    if g is not None:
                        nv=esp32.NVS('cat_ui')
                        try: nv.get_i32('ready')
                        except OSError: d={}
                        else:
                            b=bytearray(8192); z=nv.get_blob('prefs',b)
                            d=json.loads(bytes(b[:z]).decode())
                        key='local:'+n if l else n
                        d[key]=[g,d.get(key,[g,0])[1]]
                        b=json.dumps(d).encode()
                        if len(b)>8192: raise ValueError('Limite preferencias')
                        nv.set_blob('prefs',b); nv.set_i32('ready',1); nv.commit()
        except (Exception,SystemExit,KeyboardInterrupt) as e: c.choose('Error aplicacion',[repr(e)[:43]])
        finally: invalidate()

COLORS=(0xb6c4d5,0xffc65b,0x66cfff,0xc4a0ff,0x65dfad,0xf0a35e,0x94a3b8,0x66cfff,0xff6565,0x65dfad)
def tile(i,x,y,label,count=None):
    import M5
    lcd=M5.Lcd
    color=COLORS[i%10]
    bg=0x30445a
    lcd.fillRect(x,y,150,30,bg)
    lcd.fillRect(x,y,3,30,color)
    # Pixel icons, using only the verified fillRect API.
    patterns=('11011/11011/00000/11011/11011','00001/00011/00101/01001/11111','10101/01110/11111/01110/10101','01110/11111/10101/11111/10001','10010/11110/01100/00110/00011','11111/10001/10101/01110/00100','11000/11111/10001/10001/11111','01100/10010/10010/01110/00001','01110/11111/01010/01010/01110','01110/10001/10011/10000/01110')
    for yy,line in enumerate(patterns[i%10].split('/')):
        for xx,v in enumerate(line):
            if v=='1': lcd.fillRect(x+8+xx*3,y+7+yy*3,3,3,color)
    lcd.setTextSize(1); lcd.setTextColor(color,bg)
    lcd.drawString(label,x+28,y+10)
    if count is not None:
        lcd.setTextColor(0xffffff,bg); lcd.drawString(str(count),x+133,y+10)
def draw_home():
    import core_payload as c
    apps,groups=snapshot()
    counts=[len(g) for g in groups]
    labels=['Todas','Ingenieria','Meteorologia','Juegos','Utilidades','Sistema','Otros','Buscar']
    for i,label in enumerate(labels):
        tile(i,8+154*(i%2),66+34*(i//2),label,([len(apps)]+counts+[None])[i])
def hit(x,y):
    for i in range(8):
        xx=8+154*(i%2); yy=66+34*(i//2)
        if xx<=x<xx+150 and yy<=y<yy+30: return i
    return None
def open_tile(i):
    import core_payload as c
    c.flash_button('Abrir',8+154*(i%2),66+34*(i//2),150,30)
    installed_menu(i)

def catalog_grid(revision,total,counts,trash):
    import core_payload as c
    c.screen('CATALOGO FIRMADO r'+str(revision))
    labels=['Todas','Ingenieria','Meteorologia','Juegos','Utilidades','Sistema','Otros','Papelera','Buscar','Refrescar']
    nums=[total]+counts+[trash,None,None]
    for i,label in enumerate(labels):
        tile(i if i<7 else (8 if i==7 else 7 if i==8 else 9),8+154*(i%2),36+34*(i//2),label,nums[i])
    c.button('VOLVER',8,208,304,27)
    while True:
        x,y=c.touch()
        if 8<=x<312 and 208<=y<235:
            c.flash_button('VOLVER',8,208,304,27); return None
        for i in range(10):
            xx=8+154*(i%2); yy=36+34*(i//2)
            if xx<=x<xx+150 and yy<=y<yy+30:
                c.flash_button(labels[i],xx,yy,150,30); return i
