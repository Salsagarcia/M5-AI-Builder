import M5
import sys
import time
BASE = "/flash/m5_ai_builder"
if BASE not in sys.path:
    sys.path.insert(0, BASE)
import manager
import progreso_v13a as pr
FONDO = 0x172333
PANEL = 0x30445A
VERDE = 0x205030
AZUL = 0x315875
BLANCO = 0xFFFFFF
def archivos():
    import os
    import wifi_v15 as ui
    inbox=BASE+'/inbox'
    try: os.mkdir(inbox)
    except OSError: pass
    roots=[inbox,'/flash','/sd']
    def writable(path):
        return path==inbox or path.startswith(inbox+'/') or path=='/sd' or path.startswith('/sd/')
    def valid(n):
        return bool(n) and not n.startswith('.') and all(c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-' for c in n)
    def browse(root):
        path=root
        while True:
            try:
                entries=sorted(os.listdir(path))
                # Hide credentials and internal Builder directory from general browsing.
                entries=[n for n in entries if not n.startswith('.') and not (path=='/flash' and n=='m5_ai_builder') and not any(k in n.lower() for k in ('key','password','secret','credential','wifi_v15','psk'))]
                rows=[]
                for n in entries:
                    try:
                        st=os.stat(path+'/'+n)
                        rows.append((n,bool(st[0]&0x4000),st[6]))
                    except OSError: pass
            except OSError:
                ui.choose('Carpeta no disponible',[]); return
            i=ui.choose(path[-40:],['.. Subir','Espacio disponible']+[('[DIR] ' if d else str(z)+' B ')+n for n,d,z in rows])
            if i is None: return
            if i==0:
                if path==root: return
                path=path.rsplit('/',1)[0]; continue
            if i==1:
                try:
                    v=os.statvfs(path)
                    ui.choose('Espacio almacenamiento',['Libre: %d KiB'%(v[0]*v[3]//1024),'Total: %d KiB'%(v[0]*v[2]//1024)])
                except Exception: ui.choose('Espacio no disponible',[])
                continue
            n,d,z=rows[i-2]; src=path+'/'+n
            if d: path=src; continue
            while True:
                k=ui.choose(n[:40],['Ver contenido','Detalles','Copiar a recibidos','Renombrar','Borrar','Enviar Cardputer'])
                if k is None: break
                try:
                    if k==0:
                        if not n.lower().endswith(('.txt','.csv','.json','.py','.log','.md')):
                            ui.choose('Vista solo para texto',[]); continue
                        with open(src,'rb') as f:
                            while True:
                                raw=f.read(240)
                                if not raw: break
                                lines=[]
                                for line in raw.decode('utf-8','replace').split('\n'):
                                    lines.extend(line[j:j+38] for j in range(0,len(line),38))
                                if ui.choose('Vista previa - solo lectura',lines+['Siguiente bloque']) is None: break
                    elif k==1:
                        ui.choose('Detalles',[n,str(z)+' bytes',path])
                    elif k==2:
                        if not valid(n) or n in os.listdir(inbox):
                            ui.choose('Destino existe o nombre invalido',[]); continue
                        tmp=inbox+'/.copy'
                        try:
                            with open(src,'rb') as f,open(tmp,'wb') as g:
                                while True:
                                    b=f.read(1024)
                                    if not b: break
                                    if g.write(b)!=len(b): raise OSError('write')
                            os.rename(tmp,inbox+'/'+n)
                            if hasattr(os,'sync'): os.sync()
                        finally:
                            try: os.remove(tmp)
                            except OSError: pass
                        ui.choose('Copia guardada',[])
                    elif k==5:
                        if not writable(path): ui.choose('Copiar a recibidos primero',[]); continue
                        if ui.choose('Enviar '+n[:30],['Cancelar','Enviar'])==1: ui.ble_psk_test(source=src)
                    elif k in (3,4):
                        if not writable(path):
                            ui.choose('Carpeta protegida',[]); continue
                        if k==3:
                            new=ui.keyboard('Nuevo nombre',False)
                            if new is None: continue
                            if not valid(new) or new in os.listdir(path):
                                ui.choose('Nombre invalido o existente',[]); continue
                            os.rename(src,path+'/'+new)
                        elif ui.choose('Borrar '+n[:30],['Cancelar','Confirmar borrado'])==1:
                            os.remove(src)
                        else: continue
                        if hasattr(os,'sync'): os.sync()
                        break
                except Exception: ui.choose('Error operacion archivo',[])
    while True:
        k=ui.choose('GESTOR DE ARCHIVOS',['Archivos recibidos','Memoria interna','Tarjeta microSD'])
        if k is None: return
        browse(roots[k])

def apps_locales():
    import os,gc,hashlib
    import wifi_v15 as ui
    root=BASE+'/local_apps'
    inbox=BASE+'/inbox'
    for d in (root,inbox):
        try: os.mkdir(d)
        except OSError: pass
    def names(d):
        return sorted(n for n in os.listdir(d) if n.endswith('.py') and len(n)<=64 and not n.startswith('.') and all(c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-' for c in n) and not os.stat(d+'/'+n)[0]&0x4000)
    def digest(p):
        h=hashlib.sha256()
        with open(p,'rb') as f:
            while True:
                b=f.read(1024)
                if not b: break
                h.update(b)
        return h.digest()
    while True:
        k=ui.choose('APLICACIONES LOCALES',['Instalar desde recibidos','Aplicaciones instaladas','Volver'])
        if k is None or k==2: return
        try:
            rows=names(inbox if k==0 else root)
            if not rows:
                ui.choose('Sin aplicaciones',['Volver']); continue
            i=ui.choose('Seleccionar programa',rows)
            if i is None: continue
            n=rows[i]; dst=root+'/'+n
            if k==0:
                src=inbox+'/'+n
                size=os.stat(src)[6]
                if size>32768 or size==0: raise ValueError('Limite 32 KiB')
                if n in os.listdir(root):
                    ui.choose('Ya instalada',['Volver']); continue
                if ui.choose('Codigo local NO firmado',['Cancelar','Instalar si confias'])!=1: continue
                tmp=root+'/.install'
                try:
                    gc.collect()
                    with open(src,'rb') as f:
                        data=f.read(32769)
                    if len(data)!=size: raise ValueError('Tamano cambiado')
                    compile(data.decode(),dst,'exec')
                    del data
                    gc.collect()
                    with open(src,'rb') as f,open(tmp,'wb') as g:
                        while True:
                            b=f.read(1024)
                            if not b: break
                            if g.write(b)!=len(b): raise OSError('Escritura')
                    if digest(src)!=digest(tmp): raise ValueError('Hash incorrecto')
                    os.rename(tmp,dst)
                    if hasattr(os,'sync'): os.sync()
                finally:
                    try: os.remove(tmp)
                    except OSError: pass
                ui.choose('Instalada - no ejecutada',['Volver'])
            else:
                j=ui.choose(n,['Ejecutar','Detalles','Desinstalar','Volver'])
                if j==0:
                    if ui.choose('Codigo con acceso al equipo',['Cancelar','Ejecutar si confias'])!=1: continue
                    gc.collect()
                    try:
                        with open(dst,'r') as f: data=f.read()
                        program=compile(data,dst,'exec')
                        del data
                        exec(program,{'__name__':'__main__','__file__':dst})
                        del program
                        msg='Ejecucion finalizada'
                    except Exception as e:
                        print('App local:',repr(e)); msg=str(e)[:70]
                    finally: gc.collect()
                    ui.choose('Resultado',[msg,'Volver'])
                elif j==1:
                    import binascii
                    h=binascii.hexlify(digest(dst)).decode()
                    ui.choose('Detalles',[n,str(os.stat(dst)[6])+' bytes','Local no firmada',h[:32],h[32:],'Volver'])
                elif j==2 and ui.choose('Confirmar desinstalacion',['Cancelar','Borrar'])==1:
                    os.remove(dst)
                    if hasattr(os,'sync'): os.sync()
        except Exception as e:
            print('Apps locales:',repr(e)); ui.choose('Error aplicacion',[str(e)[:70],'Volver'])
        finally: gc.collect()

def iniciar():
    M5.begin()
    def texto(msg, x, y, tam=1):
        M5.Lcd.setTextSize(tam)
        M5.Lcd.setTextColor(BLANCO, FONDO)
        M5.Lcd.drawString(str(msg), x, y)
    pagina = 0
    def dibujar():
        nonlocal pagina
        apps = manager.listar()
        total_paginas = max(1, (len(apps) + 2) // 3)
        if pagina >= total_paginas:
            pagina = total_paginas - 1
        zonas = []
        M5.Lcd.fillScreen(FONDO)
        texto("M5-AI Builder", 15, 12, 2)
        texto("V0.18", 250, 17)
        w,c=pr.wifi()
        M5.Lcd.setTextSize(1)
        M5.Lcd.setTextColor(c,FONDO)
        M5.Lcd.drawString(w,190,35)
        texto("APLICACIONES", 15, 52)
        texto(str(pagina + 1) + "/" + str(total_paginas), 275, 52)
        for i, nombre in enumerate(apps[pagina*3:pagina*3+3]):
            y = 72 + i * 43
            M5.Lcd.fillRect(12, y, 296, 37, PANEL)
            texto(nombre[:30], 25, y + 12)
            zonas.append((y, y + 37, nombre))
        M5.Lcd.fillRect(12, 207, 143, 28, VERDE)
        M5.Lcd.fillRect(165, 207, 143, 28, AZUL)
        texto("AJUSTES", 55, 215)
        texto("CATALOGO", 205, 215)
        print("Aplicaciones:", apps)
        return zonas
    def esperar_toque():
        while M5.Touch.getCount() > 0:
            M5.update()
            time.sleep_ms(40)
        while True:
            M5.update()
            if M5.Touch.getCount() > 0:
                p = M5.Touch.getTouchPointRaw(0)
                x, y = p[0], p[1]
                while M5.Touch.getCount() > 0:
                    M5.update()
                    time.sleep_ms(40)
                return x, y
            time.sleep_ms(40)
    def boton(etiqueta, x, y, ancho, color):
        M5.Lcd.fillRect(x, y, ancho, 38, color)
        texto(etiqueta, x + 12, y + 13)
    def gestionar(nombre):
        while True:
            M5.Lcd.fillScreen(FONDO)
            texto("GESTION DE APP", 15, 12, 2)
            texto(nombre[:35], 15, 58)
            boton("EJECUTAR", 12, 94, 143, VERDE)
            boton("DESINSTALAR", 165, 94, 143, 0x853737)
            boton("VOLVER", 12, 166, 296, AZUL)
            x, y = esperar_toque()
            if 166 <= y <= 204 and 12 <= x <= 308:
                return
            if 94 <= y <= 132:
                if 12 <= x <= 155:
                    print("Ejecutando:", nombre)
                    ok = manager.ejecutar(nombre)
                    M5.Lcd.fillScreen(FONDO)
                    texto("Ejecucion correcta" if ok else "Error ejecucion", 15, 80)
                    boton("VOLVER", 12, 166, 296, AZUL)
                    esperar_toque()
                elif 165 <= x <= 308:
                    M5.Lcd.fillScreen(FONDO)
                    texto("CONFIRMAR BORRADO", 12, 20, 2)
                    texto(nombre[:35], 15, 76)
                    texto("Se borrara su archivo .py", 15, 100)
                    boton("SI, BORRAR", 12, 166, 143, 0x853737)
                    boton("CANCELAR", 165, 166, 143, AZUL)
                    xx, yy = esperar_toque()
                    if 166 <= yy <= 204 and 12 <= xx <= 155:
                        ok, mensaje = manager.desinstalar(nombre)
                        M5.Lcd.fillScreen(FONDO)
                        texto(mensaje, 15, 85)
                        boton("VOLVER", 12, 166, 296, AZUL)
                        esperar_toque()
                        if ok:
                            return
    try:
        import wifi_v15
        if wifi_v15.load():
            wifi_v15.auto()
    except Exception as e:
        print("WiFi auto: error")
    zonas = dibujar()
    import core_boot
    if core_boot.pending():
        import wifi_v15
        if wifi_v15.choose("Confirmar nuevo Builder",["Conservar version","Restaurar anterior"])==0:
            core_boot.confirm()
        else:
            import machine
            machine.reset()
        zonas = dibujar()
    anterior = False
    wifi_last=None
    wifi_poll=time.ticks_ms()
    print("M5-AI Builder V0.18 iniciado")
    while True:
        M5.update()
        if time.ticks_diff(time.ticks_ms(),wifi_poll)>=1000:
            wifi_poll=time.ticks_ms()
            try:
                connected=wifi_v15.auto_tick()
                if connected!=wifi_last:
                    wifi_last=connected; zonas=dibujar()
            except Exception: pass
        if M5.BtnA.wasPressed():
            paginas = max(1, (len(manager.listar()) + 2) // 3)
            pagina = (pagina - 1) % paginas
            zonas = dibujar()
        elif M5.BtnC.wasPressed():
            paginas = max(1, (len(manager.listar()) + 2) // 3)
            pagina = (pagina + 1) % paginas
            zonas = dibujar()
        elif M5.BtnB.wasPressed():
            zonas = dibujar()
        pulsado = M5.Touch.getCount() > 0
        if pulsado and not anterior:
            punto = M5.Touch.getTouchPointRaw(0)
            x, y = punto[0], punto[1]
            if 207 <= y <= 235:
                if 12 <= x <= 155:
                    try:
                        import wifi_v15
                        k=wifi_v15.choose("AJUSTES",["WiFi","Actualizar Builder","Prueba teclado BLE","BLE propio experimental","Gestor de archivos","Aplicaciones locales"])
                        if k==0: wifi_v15.menu()
                        elif k==2: wifi_v15.ble_keyboard_test()
                        elif k==3: wifi_v15.ble_psk_test()
                        elif k==4: archivos()
                        elif k==5: apps_locales()
                        elif k==1:
                            import core_ota
                            core_ota.menu()
                    except Exception as e:
                        print("Error en ajustes")
                        M5.Lcd.fillScreen(FONDO)
                        texto("Error en ajustes", 8, 80)
                        esperar_toque()
                    zonas = dibujar()
                elif 165 <= x <= 308:
                    print("Abriendo catalogo...")
                    while M5.Touch.getCount() > 0:
                        M5.update()
                        time.sleep_ms(50)
                    time.sleep_ms(150)
                    try:
                        import catalogo_v09b
                        catalogo_v09b.iniciar()
                    except Exception as e:
                        print("Error catalogo V0.9b:", repr(e))
                        try:
                            import catalogo
                            catalogo.iniciar()
                        except Exception as e2:
                            print("Error catalogo anterior:", repr(e2))
                    while M5.Touch.getCount() > 0:
                        M5.update()
                        time.sleep_ms(50)
                    zonas = dibujar()
            elif 12 <= x <= 308:
                for y1, y2, nombre in zonas:
                    if y1 <= y <= y2:
                        while M5.Touch.getCount() > 0:
                            M5.update()
                            time.sleep_ms(40)
                        gestionar(nombre)
                        zonas = dibujar()
                        break
        anterior = pulsado
        time.sleep_ms(50)
