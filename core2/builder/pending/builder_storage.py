import core_payload as c
from core_payload import BASE, manager, digest, mount_sd, catalogo_organizado
# SD execution with verified catalog proof.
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
    sd_guard(n)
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

def sd_guard(n):
    import os
    import lote_v06o as lote
    letters='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
    if not isinstance(n,str) or not n or len(n)>48 or n[0] not in letters or any(x not in letters+'0123456789_' for x in n) or n in ('boot','main','menu','manager'):
        raise ValueError('Nombre invalido')
    if lote.existe(lote.REGISTRO):raise ValueError('Actualizacion pendiente')
    if not mount_sd():raise ValueError('microSD no disponible')
    for root in (BASE+'/apps',SD_APPS):
        for suffix in ('.new','.newtxn','.bak','.txn','.old','.commit','.partial'):
            if lote.existe(root+'/'+n+'.py'+suffix):raise ValueError('Transaccion pendiente')

def verify_sd(n,raw,manifest,sig):
    import binascii,hashlib,json,ecdsa_verify,signed_catalog,revision_store
    with open(BASE+'/trusted_public_key.hex','r') as f:
        key=binascii.unhexlify(f.read().strip())
    if len(key)!=65 or key[0]!=4 or len(sig)!=128 or not ecdsa_verify.verificar(manifest,key,binascii.unhexlify(sig)):
        raise ValueError('Firma ECDSA invalida')
    cat=json.loads(manifest.decode('utf-8'))
    if cat['schema_version']!=2:raise ValueError('Esquema invalido')
    revision_store.comprobar(cat['revision'])
    matches=[a for a in cat['applications'] if a['name']==n]
    if len(matches)!=1:raise ValueError('App no firmada')
    a=matches[0]
    signed_catalog._validar_app(a)
    if len(raw)!=a['bytes'] or binascii.hexlify(hashlib.sha256(raw).digest()).decode()!=a['sha256']:
        raise ValueError('SHA256 no coincide con catalogo')

def sd_proof(n,raw):
    import os
    import github_integracion_v06l as gi
    import wifi_v15 as ui
    import lote_v06o as lote
    p=SD_APPS+'/'+n+'.proof'
    if lote.existe(p):
        with open(p,'rb') as f: data=f.read(8322)
        if len(data)>8321 or data[128:129]!=b'\n':raise ValueError('Referencia SD invalida')
        verify_sd(n,raw,data[129:],data[:128])
        return
    if ui.choose('Primera verificacion SD',['Cancelar','Verificar por Internet'])!=1:
        raise ValueError('Verificacion cancelada')
    import catalogo_v09b as old
    old.operacion('VERIFICAR SD',gi.descargar_catalogo)
    manifest,sig=gi._cache_raw,gi._cache_sig
    verify_sd(n,raw,manifest,sig)
    tmp=p+'.partial'
    if lote.existe(tmp):raise ValueError('Referencia temporal pendiente')
    with open(tmp,'xb') as f:
        f.write(sig+b'\n'+manifest)
        f.flush()
    if hasattr(os,'sync'):os.sync()
    with open(tmp,'rb') as f: data=f.read(8322)
    if data!=sig+b'\n'+manifest:raise ValueError('Referencia no guardada')
    os.rename(tmp,p)
    if hasattr(os,'sync'):os.sync()

def ejecutar_sd(n):
    import gc
    sd_guard(n)
    path=SD_APPS+'/'+n+'.py'
    with open(path,'rb') as f: raw=f.read(32769)
    if not raw or len(raw)>32768:raise ValueError('Tamano invalido')
    sd_proof(n,raw)
    sd_guard(n)
    source=raw.decode('utf-8')
    del raw
    gc.collect()
    program=compile(source,path,'exec')
    del source
    env={'__name__':n,'__file__':path}
    exec(program,env)
    del program
    env['ejecutar']()
    return True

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
                    ok=manager.ejecutar(nombre) if nombre in manager.listar() else ejecutar_sd(nombre)
                    msg='Ejecucion correcta' if ok else 'Error ejecucion'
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

