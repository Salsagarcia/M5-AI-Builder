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
# Shared Core2 touch UI, signed as part of Builder.
BG=FONDO
def text(s,x,y):
    M5.Lcd.setTextSize(1); M5.Lcd.setTextColor(0xffffff,BG); M5.Lcd.drawString(str(s),x,y)

def screen(s):
    M5.Lcd.fillScreen(BG); text(s,8,8)

def button(s,x,y,w,h,color=0x315875):
    M5.Lcd.fillRect(x,y,w,h,color)
    M5.Lcd.setTextSize(1); M5.Lcd.setTextColor(0xffffff,color); M5.Lcd.drawString(str(s),x+3,y+8)

def flash_button(s,x,y,w,h):
    button(s,x,y,w,h,0x168447); time.sleep_ms(200)

def touch():
    while True:
        M5.update()
        if not M5.Touch.getCount(): break
        time.sleep_ms(30)
    while True:
        M5.update()
        if M5.Touch.getCount():
            p=M5.Touch.getTouchPointRaw(0); x,y=p[0],p[1]
            while M5.Touch.getCount(): M5.update(); time.sleep_ms(30)
            return x,y
        time.sleep_ms(30)

def choose(title,items):
    page=0
    while True:
        screen(title)
        for i,s in enumerate(items[page*5:page*5+5]): button(s[:43],8,28+i*34,304,30)
        button('<',8,204,65,30); button('VOLVER',85,204,150,30); button('>',247,204,65,30)
        x,y=touch()
        if 204<=y<234:
            if 8<=x<73:
                flash_button('<',8,204,65,30); page=max(0,page-1)
            elif 247<=x<312:
                flash_button('>',247,204,65,30); page=min(max(0,(len(items)-1)//5),page+1)
            elif 85<=x<235:
                flash_button('VOLVER',85,204,150,30); return None
        elif 28<=y<198 and 8<=x<312 and (y-28)%34<30:
            i=page*5+(y-28)//34
            if i<len(items):
                flash_button(items[i][:43],8,28+(i%5)*34,304,30); return i

def keyboard(title,secret=True):
    pages=('abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ','0123456789!@#$%^&*()-_=+[]','{};:\'\",.<>/?\\|`~ ')
    value=''; page=0; reveal=False
    limit=64 if secret else 32
    while True:
        screen(title[:42])
        text((value if not secret or reveal else '*'*len(value))[-35:],8,25)
        text(str(len(value))+'/'+str(limit),270,25)
        chars=pages[page]
        for i,c in enumerate(chars): button(c if c!=' ' else 'SP',4+(i%10)*31,48+(i//10)*38,29,34)
        button(('abc','ABC','123','SYM')[(page+1)%4],4,166,65,30)
        button('BORRAR',73,166,78,30)
        button('ESPACIO',155,166,78,30)
        if secret: button('OCULTAR' if reveal else 'VER',237,166,79,30)
        button('CANCELAR',4,204,150,30); button('OK',166,204,150,30)
        x,y=touch()
        for label,bx,by,bw,bh in [(c if c!=' ' else 'SP',4+j%10*31,48+j//10*38,29,34) for j,c in enumerate(chars)]+[(('abc','ABC','123','SYM')[(page+1)%4],4,166,65,30),('BORRAR',73,166,78,30),('ESPACIO',155,166,78,30)]+([('OCULTAR' if reveal else 'VER',237,166,79,30)] if secret else [])+[('CANCELAR',4,204,150,30),('OK',166,204,150,30)]:
            if bx<=x<bx+bw and by<=y<by+bh:
                flash_button(label,bx,by,bw,bh); break
        else: continue
        if 48<=y<162 and 4<=x<314:
            i=((y-48)//38)*10+(x-4)//31
            if i<len(chars) and len(value)<limit: value+=chars[i]
        elif 166<=y<196:
            if x<70: page=(page+1)%len(pages)
            elif x<153: value=value[:-1]
            elif x<235 and len(value)<limit: value+=' '
            elif x>=237 and secret: reveal=not reveal
        elif 204<=y<234:
            screen('WiFi')
            return None if x<160 else value

# Core2 V1.1 native SD, validated SPI configuration.
_sd_device=None
_sd_error=None
_sd_manual_off=False
def mount_sd(manual=False):
    global _sd_device,_sd_error,_sd_manual_off
    if _sd_manual_off and not manual:
        _sd_error='Desmontada manualmente'
        return False
    import os
    try:
        os.listdir('/sd')
        _sd_error=None
        _sd_manual_off=False
        return True
    except OSError: pass
    try:
        import machine
        if _sd_device is None:
            _sd_device=machine.SDCard(slot=2,sck=machine.Pin(18),miso=machine.Pin(38),mosi=machine.Pin(23),cs=machine.Pin(4),freq=1000000)
        os.mount(_sd_device,'/sd')
        os.listdir('/sd')
        _sd_error=None
        return True
    except Exception as e:
        _sd_error=repr(e)
        return False

def sd_menu():
    global _sd_device,_sd_error,_sd_manual_off
    import os
    import wifi_v15 as ui
    while True:
        try:
            os.listdir('/sd')
            mounted=True
        except OSError: mounted=False
        k=ui.choose('microSD: '+('Montada' if mounted else 'No montada'),['Informacion','Montar tarjeta','Desmontar tarjeta','Volver'])
        if k is None or k==3: return
        try:
            if k==0:
                if not mounted:
                    ui.choose('microSD no montada',[_sd_error or 'Montar primero','Volver'])
                    continue
                v=os.statvfs('/sd')
                ui.choose('Capacidad microSD',['Total: %d MiB'%(v[1]*v[2]//1048576),'Libre: %d MiB'%(v[1]*v[3]//1048576),'Volver'])
            elif k==1:
                ok=mount_sd(manual=True)
                ui.choose('Resultado',['Montada' if ok else (_sd_error or 'Error montaje'),'Volver'])
            elif k==2:
                if not mounted: continue
                if ui.choose('Desmontar microSD?',['Cancelar','Desmontar'])!=1: continue
                if hasattr(os,'sync'): os.sync()
                os.umount('/sd')
                _sd_manual_off=True
                _sd_error='Desmontada manualmente'
                # Keep native device alive: SPI is shared with display.
                ui.choose('microSD desmontada',['Apagar antes de extraer','Volver'])
        except Exception as e:
            ui.choose('Error microSD',[repr(e)[:60],'Volver'])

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
        if roots[k]=='/sd' and not mount_sd():
            ui.choose('microSD no disponible',[_sd_error or 'Error montaje','Comprobar tarjeta','Volver'])
            continue
        browse(roots[k])

def local_names(d):
    import os
    try: return sorted(n for n in os.listdir(d) if n.endswith('.py') and len(n)<=64 and not n.startswith('.') and all(c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-' for c in n) and not os.stat(d+'/'+n)[0]&0x4000)
    except OSError: return []

# SD archive: signed apps are restored to the original manager path before execution.
SD_APPS='/sd/m5_signed_apps'
def sd_signed():
    import os
    try:
        if _sd_manual_off:return []
        os.statvfs('/sd')
        return [n[:-3] for n in os.listdir(SD_APPS) if n.endswith('.py') and n[:-3] and all(c in 'abcdefghijklmnopqrstuvwxyz0123456789_' for c in n[:-3])]
    except OSError:return []
def storage_copy(src,dst):
    import os
    try:os.stat(dst)
    except OSError:pass
    else:raise ValueError('Destino ya existe')
    tmp=dst+'.partial'
    expected=digest(src)
    try:
        with open(src,'rb') as f:
            with open(tmp,'wb') as g:
                while True:
                    b=f.read(1024)
                    if not b:break
                    g.write(b)
        if hasattr(os,'sync'):os.sync()
        if digest(tmp)!=expected:raise ValueError('SHA256 incorrecto')
        os.rename(tmp,dst)
        if hasattr(os,'sync'):os.sync()
        if digest(dst)!=expected:raise ValueError('Copia incorrecta')
    finally:
        try:os.remove(tmp)
        except OSError:pass
def storage_move(n,to_sd):
    import os
    if not mount_sd():raise ValueError('microSD no disponible')
    try:os.mkdir(SD_APPS)
    except OSError:pass
    f=BASE+'/apps/'+n+'.py'; d=SD_APPS+'/'+n+'.py'
    src,dst=(f,d) if to_sd else (d,f)
    storage_copy(src,dst)
    os.remove(src)
    if hasattr(os,'sync'):os.sync()
def storage_label(n):
    if n in manager.listar():return 'F'
    return 'SD' if n in sd_signed() else '?'

def all_apps():
    return [(n,False) for n in sorted(set(manager.listar()+sd_signed()))]+[(n,True) for n in local_names(BASE+'/local_apps')]

def digest(p):
    import hashlib
    h=hashlib.sha256()
    with open(p,'rb') as f:
        while True:
            b=f.read(1024)
            if not b: break
            h.update(b)
    return h.digest()

def apps_locales():
    import os,gc
    import wifi_v15 as ui
    root=BASE+'/local_apps'; inbox=BASE+'/inbox'
    for d in (root,inbox):
        try: os.mkdir(d)
        except OSError: pass
    while True:
        try:
            rows=local_names(inbox)
            if not rows:
                ui.choose('Sin programas recibidos',['Volver']); return
            i=ui.choose('Instalar desde recibidos',rows)
            if i is None: return
            n=rows[i]; dst=root+'/'+n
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
                expected=digest(tmp)
                os.rename(tmp,dst)
                if hasattr(os,'sync'): os.sync()
                if digest(dst)!=expected: raise ValueError('Hash final incorrecto')
                with open(dst+'.sha256','wb') as f: f.write(expected)
                if hasattr(os,'sync'): os.sync()
            finally:
                try: os.remove(tmp)
                except OSError: pass
            ui.choose('Instalada - no ejecutada',['Volver'])

        except Exception as e:
            ui.choose('Error instalacion',[str(e)[:70],'Volver'])
        finally: gc.collect()

def gestionar_app(nombre,local,direct=False):
    import os,gc
    import wifi_v15 as ui
    dst=BASE+'/local_apps/'+nombre if local else None
    while True:
        opts=['Ejecutar','Informacion','Actualizar','Ver codigo fuente','Enviar Cardputer','Desinstalar','Volver','Mover Flash / SD']
        once=direct
        j=0 if direct else ui.choose(nombre[:40],opts)
        direct=False
        if j is None or j==6: return
        try:
            if j==0:
                if local:
                    if ui.choose('Codigo con acceso al equipo',['Cancelar','Ejecutar si confias'])!=1:
                        if once: return
                        continue
                    gc.collect()
                    try:
                        with open(dst+'.sha256','rb') as f: expected=f.read(33)
                    except OSError:
                        ui.choose('Sin referencia de integridad',['Reinstalar desde recibidos','Volver'])
                        continue
                    with open(dst,'rb') as f: raw=f.read(32769)
                    import hashlib
                    if not raw or len(raw)>32768 or hashlib.sha256(raw).digest()!=expected:
                        ui.choose('Integridad incorrecta',['Reinstalar aplicacion','Volver'])
                        continue
                    data=raw.decode()
                    del raw
                    program=compile(data,dst,'exec'); del data
                    exec(program,{'__name__':'__main__','__file__':dst}); del program
                    msg='Ejecucion finalizada'
                else:
                    if nombre not in manager.listar():
                        ui.choose('Aplicacion en microSD',['Restaurar a Flash para ejecutar','Volver'])
                        if ui.choose('Confirmar restauracion',['Cancelar','Restaurar'])!=1:return
                        storage_move(nombre,False)
                    msg='Ejecucion correcta' if manager.ejecutar(nombre) else 'Error ejecucion'
                ui.choose('Resultado',[msg,'Volver'])
            elif j==1:
                if local:
                    import binascii
                    h=binascii.hexlify(digest(dst)).decode()
                    ui.choose('Informacion',[nombre,'Local no firmada',str(os.stat(dst)[6])+' bytes',h[:32],h[32:],'Volver'])
                else: ui.choose('Informacion',[nombre,'Almacenamiento: '+storage_label(nombre),'Catalogo / gestor anterior','Volver'])
            elif j==2:
                if local: ui.choose('Actualizacion local',['Desinstalar e instalar nueva copia','Volver'])
                else:
                    catalogo_organizado()
            elif j in (3,4):
                if not local:
                    ui.choose('Origen gestionado por catalogo',['No disponible en esta version','Volver']); continue
                if j==4:
                    if ui.choose('Enviar codigo',['Cancelar','Enviar'])==1: ui.ble_psk_test(source=dst)
                else:
                    with open(dst,'rb') as f:
                        while True:
                            b=f.read(240)
                            if not b: break
                            lines=[]
                            for line in b.decode('utf-8','replace').split('\n'):
                                lines.extend(line[i:i+38] for i in range(0,len(line),38))
                            if ui.choose('Codigo - solo lectura',lines+['Siguiente bloque']) is None: break
            elif j==7:
                if local:ui.choose('Apps locales',['No disponible en esta version','Volver'])
                else:
                    to_sd=nombre in manager.listar()
                    if ui.choose('Mover a '+('microSD' if to_sd else 'Flash'),['Cancelar','Mover'])==1:
                        storage_move(nombre,to_sd)
                        ui.choose('Resultado',['Copia SHA256 OK','Traslado finalizado','Volver'])
                        return
            elif j==5 and ui.choose('Confirmar desinstalacion',['Cancelar','Borrar'])==1:
                if local:
                    os.remove(dst)
                    try: os.remove(dst+'.sha256')
                    except OSError: pass
                    if hasattr(os,'sync'): os.sync()
                    ok,msg=True,'Desinstalada'
                else:
                    if nombre not in manager.listar():
                        ui.choose('Aplicacion en SD',['Restaurar a Flash antes de borrar','Volver']);continue
                    ok,msg=manager.desinstalar(nombre)
                ui.choose('Resultado',[msg,'Volver'])
                if ok: return
        except (Exception,SystemExit,KeyboardInterrupt) as e:
            import sys
            try: sys.print_exception(e)
            except Exception: print('App:',repr(e))
            gc.collect()
            ui.choose('Error aplicacion',[repr(e)[:70],'Volver'])
        finally:
            gc.collect()
            if once: return

LIB_ROOT=BASE+'/libraries'
# Reference bytes from the validated IMU library, covered by Builder signature.
IMU_REFERENCE="# M5Lib IMU Core2 v0.1\nimport math\n\nclass M5LibIMU:\n    VERSION='0.1'\n    def __init__(self, imu, alpha=0.15):\n        self.imu=imu\n        self.alpha=alpha\n        self.filtered=None\n    def read(self):\n        a=self.imu.getAccel()\n        x,y,z=float(a[0]),float(a[1]),float(a[2])\n        norm=math.sqrt(x*x+y*y+z*z)\n        valid=0.85<norm<1.15 and abs(z)>0.17\n        if valid:\n            if self.filtered is None: self.filtered=(x,y,z)\n            else: self.filtered=tuple(v+self.alpha*(w-v) for v,w in zip(self.filtered,(x,y,z)))\n            fx,fy,fz=self.filtered\n            angles=(math.atan2(fx,abs(fz))*180/math.pi,math.atan2(fy,abs(fz))*180/math.pi)\n        else:\n            self.filtered=None\n            angles=None\n        return (x,y,z),norm,angles\n"

def library_status():
    import hashlib
    h=hashlib.sha256()
    h.update(IMU_REFERENCE.encode())
    try: return digest(LIB_ROOT+'/m5lib_imu.py')==h.digest()
    except OSError: return False

def enable_libraries():
    if library_status() and LIB_ROOT not in sys.path:
        sys.path.append(LIB_ROOT)

def bibliotecas():
    import os
    import wifi_v15 as ui
    while True:
        try: entries=sorted(n for n in os.listdir(LIB_ROOT) if n.startswith('m5lib_') and n.endswith('.py'))
        except OSError: entries=[]
        k=ui.choose('BIBLIOTECAS',entries+['Catalogo / instaladores','Volver'])
        if k is None or k==len(entries)+1: return
        if k==len(entries):
            catalogo_organizado()
            continue
        n=entries[k]
        try:
            import binascii
            h=binascii.hexlify(digest(LIB_ROOT+'/'+n)).decode()
            status=('V0.1 - SHA256 OK' if library_status() else 'SHA256 NO coincide') if n=='m5lib_imu.py' else 'Sin referencia firmada'
            ui.choose('Informacion biblioteca',[n,status,str(os.stat(LIB_ROOT+'/'+n)[6])+' bytes',h[:32],h[32:],'Volver'])
        except Exception as e: ui.choose('Error biblioteca',[str(e)[:60],'Volver'])


# Local catalog preferences, independent of signed application metadata.
CAT_GROUPS=('Ingenieria','Meteorologia','Juegos','Utilidades','Sistema y pruebas','Otros')
def cat_default(n):
    if n in ('inclinometro_core2','nivel_ingenieria_core2'): return 0
    if n=='m5_weather_core2': return 1
    if n in ('m5_life_core2','m5_rps_battle_core2'): return 2
    if n in ('reloj_core2','cronometro_core2','contador_core2','m5_file_server_core2'): return 3
    if n.startswith(('prueba_','diagnostico_','instalar_','auditoria_','gestor_ota','backup_')): return 4
    return 5

def cat_clock():
    import wifi_v15
    return wifi_v15.cat_clock()

def catalogo_organizado():
    import json,esp32,gc
    import catalogo_v09b as old
    nv=esp32.NVS('cat_ui')
    def load():
        try: nv.get_i32('ready')
        except OSError: return {}
        b=bytearray(8192)
        n=nv.get_blob('prefs',b)
        d=json.loads(bytes(b[:n]).decode())
        if not isinstance(d,dict): raise ValueError('Preferencias invalidas')
        for v in d.values():
            if not isinstance(v,list) or len(v)!=2 or v[0] not in range(6) or type(v[1]) is not int or v[1]<-2: raise ValueError('Preferencias invalidas')
        return d
    def save(d):
        b=json.dumps(d).encode()
        if len(b)>8192: raise ValueError('Limite preferencias')
        nv.set_blob('prefs',b); nv.set_i32('ready',1); nv.commit()
    try: prefs=load()
    except Exception as e:
        choose('Error preferencias',[repr(e)[:43]]); return
    now=cat_clock()
    def expire():
        if now is None: return
        d={k:list(v) for k,v in prefs.items()}
        for v in d.values():
            if v[1]==-2: v[1]=now
            elif v[1]>0 and now-v[1]>=1296000: v[1]=-1
        if d!=prefs: save(d); prefs.update(d)
    def change(n,g,t):
        d=dict(prefs); d[n]=[g,t]; save(d); prefs.update(d)
    def state(n): return prefs.get(n,[cat_default(n),0])
    def fetch():
        return old.operacion('CONSULTANDO',old.gi.descargar_catalogo)
    try: expire(); catalog=fetch()
    except Exception as e:
        choose('Error catalogo',[old.pr.error(e)[:43]]); return
    while True:
        gc.collect()
        apps=sorted(catalog['applications'],key=lambda a:a['name'])
        active=[a for a in apps if state(a['name'])[1]==0]
        trash=[a for a in apps if state(a['name'])[1] not in (0,-1)]
        groups=[[a for a in active if state(a['name'])[0]==i] for i in range(6)]
        import builder_categories
        k=builder_categories.catalog_grid(catalog['revision'],len(active),[len(g) for g in groups],len(trash))
        if k is None: return
        if k==9:
            try:
                now=cat_clock(); expire(); catalog=fetch()
            except Exception as e: choose('Error consulta',[old.pr.error(e)[:43]])
            continue
        if k==8:
            q=keyboard('Buscar aplicacion',False)
            if not q: continue
            rows=[a for a in active if q.lower() in a['name'].lower()]
        elif k==7: rows=trash
        elif k==0: rows=active
        else: rows=groups[k-1]
        if k==7:
            labels=[]
            for a in rows:
                t=state(a['name'])[1]
                days='?d' if now is None or t<0 else str(max(0,(1296000-max(0,now-t)+86399)//86400))+'d'
                labels.append(days+' '+a['name'])
            j=choose('PAPELERA - 15 dias',labels+['Vaciar papelera'])
            if j is None: continue
            if j==len(rows):
                if rows and choose('Ocultar definitivamente?',['Cancelar','Confirmar'])==1:
                    try:
                        d=dict(prefs)
                        for a in rows:
                            n=a['name']; d[n]=[state(n)[0],-1]
                        save(d); prefs.update(d)
                    except Exception as e: choose('Error guardado',[repr(e)[:43]])
                continue
            n=rows[j]['name']
            if choose(n,['Restaurar','Volver'])==0:
                try: change(n,state(n)[0],0)
                except Exception as e: choose('Error guardado',[repr(e)[:43]])
            continue
        j=choose('APLICACIONES',[a['name'] for a in rows])
        if j is None: continue
        a=rows[j]; n=a['name']; g=state(n)[0]
        j=choose(n,['Instalar / actualizar','Informacion','Cambiar categoria','Mover a papelera'])
        try:
            if j==0:
                if old.existe_lote(): choose('BLOQUEADO',['Lote pendiente','Recuperar via WebTerminal'])
                elif old.estado_app(a)=='INSTALADA': choose('YA INSTALADA',['Coincide con catalogo firmado'])
                elif choose('Confirmar instalacion',[ 'Cancelar','Instalar '+n])==1:
                    result=old.operacion('INSTALANDO',old.individual.instalar,n,catalog['revision'],a['sha256'])
                    choose('Resultado',['Instalacion OK' if result else 'Sin cambios'])
            elif j==1: choose('INFORMACION',[n,'Version '+a['version'],old.estado_app(a),CAT_GROUPS[g]])
            elif j==2:
                c=choose('CATEGORIA',list(CAT_GROUPS))
                if c is not None: change(n,c,0)
            elif j==3 and choose('Mover a papelera?',['Cancelar','Confirmar 15 dias'])==1:
                change(n,g,now if now is not None else -2)
        except Exception as e:
            choose('Error operacion',[old.pr.error(e)[:43],'Lote pendiente: '+str(old.existe_lote())])

def installed_group(n,local):
    import esp32,json
    try:
        nv=esp32.NVS('cat_ui')
        b=bytearray(8192); z=nv.get_blob('prefs',b)
        d=json.loads(bytes(b[:z]).decode())
        return d.get(('local:'+n) if local else n,[cat_default(n[:-3] if local else n),0])[0]
    except Exception: return cat_default(n[:-3] if local else n)

def installed_menu():
    import builder_categories
    builder_categories.installed_menu()

def iniciar():
    M5.begin()
    enable_libraries()
    mount_sd()
    def texto(msg, x, y, tam=1):
        M5.Lcd.setTextSize(tam)
        M5.Lcd.setTextColor(BLANCO, FONDO)
        M5.Lcd.drawString(str(msg), x, y)
    def bateria():
        level=None
        try:
            v=int(M5.Power.getBatteryLevel())
            if 0<=v<=100: level=v
        except Exception: pass
        M5.Lcd.fillRect(12,33,145,17,FONDO)
        color=0x9ca3af if level is None else (0xe34b4b if level<=15 else (0xe9a23b if level<=30 else 0x35c875))
        M5.Lcd.fillRect(12,35,28,13,color)
        M5.Lcd.fillRect(14,37,24,9,FONDO)
        M5.Lcd.fillRect(40,39,3,5,color)
        if level is not None and level>0:
            M5.Lcd.fillRect(14,37,max(1,24*level//100),9,color)
        texto('--%' if level is None else str(level)+'%',49,35)
        try:
            if M5.Power.isCharging(): texto('Cargando',84,35)
        except Exception: pass
    pagina = 0
    def dibujar():
        nonlocal pagina
        apps = all_apps()
        total_paginas = max(1, (len(apps) + 2) // 3)
        if pagina >= total_paginas:
            pagina = total_paginas - 1
        zonas = []
        M5.Lcd.fillScreen(FONDO)
        texto("M5-AI Builder", 15, 12, 2)
        texto("V0.21a", 250, 17)
        w,c=pr.wifi()
        M5.Lcd.setTextSize(1)
        M5.Lcd.setTextColor(c,FONDO)
        M5.Lcd.drawString(w,190,35)
        bateria()
        texto("APLICACIONES INSTALADAS", 15, 52)
        import builder_categories
        builder_categories.invalidate()
        builder_categories.draw_home()
        M5.Lcd.fillRect(12, 207, 143, 28, VERDE)
        M5.Lcd.fillRect(165, 207, 143, 28, AZUL)
        M5.Lcd.setTextColor(BLANCO,VERDE); M5.Lcd.drawString("AJUSTES",55,215)
        M5.Lcd.setTextColor(BLANCO,AZUL); M5.Lcd.drawString("CATALOGO",205,215)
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
    battery_poll=time.ticks_ms()
    print("M5-AI Builder V0.21a iniciado")
    while True:
        M5.update()
        if time.ticks_diff(time.ticks_ms(),wifi_poll)>=1000:
            wifi_poll=time.ticks_ms()
            try:
                connected=wifi_v15.auto_tick()
                if connected!=wifi_last:
                    wifi_last=connected; zonas=dibujar()
            except Exception: pass
        if time.ticks_diff(time.ticks_ms(),battery_poll)>=10000:
            battery_poll=time.ticks_ms()
            bateria()
        if M5.BtnA.wasPressed():
            paginas = max(1, (len(all_apps()) + 2) // 3)
            pagina = (pagina - 1) % paginas
            zonas = dibujar()
        elif M5.BtnC.wasPressed():
            paginas = max(1, (len(all_apps()) + 2) // 3)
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
                        flash_button('AJUSTES',12,207,143,28)
                        import wifi_v15
                        k=wifi_v15.choose("AJUSTES",["WiFi","Actualizar Builder","Prueba teclado BLE","BLE propio experimental","Gestor de archivos","Instalar desde recibidos","Bibliotecas","Gestion microSD"])
                        if k==0: wifi_v15.menu()
                        elif k==2: wifi_v15.ble_keyboard_test()
                        elif k==3: wifi_v15.ble_psk_test()
                        elif k==4: archivos()
                        elif k==5: apps_locales()
                        elif k==6: bibliotecas()
                        elif k==7: sd_menu()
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
                    flash_button('CATALOGO',165,207,143,28)
                    print("Abriendo catalogo...")
                    while M5.Touch.getCount() > 0:
                        M5.update()
                        time.sleep_ms(50)
                    time.sleep_ms(150)
                    try:
                        catalogo_organizado()
                    except Exception as e:
                        choose('Error catalogo',[repr(e)[:43]])
                    while M5.Touch.getCount() > 0:
                        M5.update()
                        time.sleep_ms(50)
                    zonas = dibujar()
            else:
                import builder_categories
                k=builder_categories.hit(x,y)
                if k is not None:
                    while M5.Touch.getCount()>0:
                        M5.update(); time.sleep_ms(30)
                    try: builder_categories.open_tile(k)
                    except (Exception,SystemExit,KeyboardInterrupt) as e:
                        msg=repr(e)
                        choose('Error categoria',[msg[i:i+38] for i in range(0,len(msg),38)])
                    zonas=dibujar()
        anterior = pulsado
        time.sleep_ms(50)
