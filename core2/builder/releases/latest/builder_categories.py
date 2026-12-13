def installed_menu(k=None):
    import core_payload as c
    import esp32,json
    while True:
        apps=c.all_apps()
        groups=[[] for _ in c.CAT_GROUPS]
        for n,l in apps: groups[c.installed_group(n,l)].append((n,l))
        if k is None: k=c.choose('APLICACIONES INSTALADAS',['Todas (%d)'%len(apps)]+[g+' (%d)'%len(groups[i]) for i,g in enumerate(c.CAT_GROUPS)]+['Buscar'])
        if k is None: return
        selected=k
        k=None
        if selected==7:
            q=c.keyboard('Buscar aplicacion',False)
            if not q: continue
            rows=[a for a in apps if q.lower() in a[0].lower()]
        else: rows=apps if selected==0 else groups[selected-1]
        j=c.choose('INSTALADAS',[('[L] ' if l else '[C] ')+n for n,l in rows])
        if j is None: continue
        n,l=rows[j]
        j=c.choose(n,['Ejecutar / gestionar','Cambiar categoria'])
        if j==0:
            try: c.gestionar_app(n,l)
            except (Exception,SystemExit,KeyboardInterrupt) as e: c.choose('Error aplicacion',[repr(e)[:43]])
        elif j==1:
            g=c.choose('CATEGORIA',list(c.CAT_GROUPS))
            if g is None: continue
            try:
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
            except Exception as e: c.choose('Error guardado',[repr(e)[:43]])

COLORS=(0xb6c4d5,0xffc65b,0x66cfff,0xc4a0ff,0x65dfad,0xf0a35e,0x94a3b8,0x66cfff)
def tile(i,x,y,label,count=None):
    import M5
    lcd=M5.Lcd
    color=COLORS[i%8]
    bg=0x30445a
    lcd.fillRect(x,y,150,30,bg)
    lcd.fillRect(x,y,3,30,color)
    # Pixel icons, using only the verified fillRect API.
    patterns=('11011/11011/00000/11011/11011','00001/00011/00101/01001/11111','10101/01110/11111/01110/10101','01110/11111/10101/11111/10001','10001/11011/01110/00100/01100','11111/10001/10101/01110/00100','11000/11111/10001/10001/11111','01100/10010/10010/01110/00001')
    for yy,line in enumerate(patterns[i%8].split('/')):
        for xx,v in enumerate(line):
            if v=='1': lcd.fillRect(x+8+xx*3,y+7+yy*3,3,3,color)
    lcd.setTextSize(1); lcd.setTextColor(color,bg)
    lcd.drawString(label,x+28,y+10)
    if count is not None:
        lcd.setTextColor(0xffffff,bg); lcd.drawString(str(count),x+133,y+10)
def draw_home():
    import core_payload as c
    apps=c.all_apps()
    counts=[0]*6
    for n,l in apps:
        g=c.installed_group(n,l)
        if g not in range(6): g=5
        counts[g]+=1
    labels=['Todas','Ingenieria','Meteorologia','Juegos','Utilidades','Sistema/pruebas','Otros','Buscar']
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
    labels=['Todas','Ingenieria','Meteorologia','Juegos','Utilidades','Sistema/pruebas','Otros','Papelera','Buscar','Refrescar']
    nums=[total]+counts+[trash,None,None]
    for i,label in enumerate(labels):
        tile(i if i<7 else (6 if i==7 else 7 if i==8 else 0),8+154*(i%2),36+34*(i//2),label,nums[i])
    c.button('VOLVER',8,208,304,27)
    while True:
        x,y=c.touch()
        if 8<=x<312 and 208<=y<235:
            c.flash_button('VOLVER',8,208,304,27); return None
        for i in range(10):
            xx=8+154*(i%2); yy=36+34*(i//2)
            if xx<=x<xx+150 and yy<=y<yy+30:
                c.flash_button(labels[i],xx,yy,150,30); return i
