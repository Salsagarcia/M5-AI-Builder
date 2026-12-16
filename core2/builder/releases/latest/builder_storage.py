import core_payload as c
from core_payload import BASE, manager, digest, mount_sd, catalogo_organizado
# SD archive: signed apps are restored to the original manager path before execution.
SD_APPS='/sd/m5_signed_apps'
def sd_signed():
    import os
    try:
        if c._sd_manual_off:return []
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

