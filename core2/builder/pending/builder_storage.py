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
# Two-file SD transaction: code + catalog proof. Flash remains intact
# until both SD files are verified and the transaction is committed.
def exists(p):
    import os
    try:os.stat(p);return True
    except OSError as e:
        if e.args and e.args[0]==2:return False
        raise
def sync():
    import os
    if hasattr(os,'sync'):os.sync()
def remove_if(p):
    import os
    if exists(p):os.remove(p)
def hash_hex(p):
    import binascii
    return binascii.hexlify(digest(p)).decode()
def data_hash(b):
    import hashlib,binascii
    return binascii.hexlify(hashlib.sha256(b).digest()).decode()
def sd_paths(n):
    return SD_APPS+'/'+n+'.py',SD_APPS+'/'+n+'.proof'
def transaction_paths(n):
    base=SD_APPS+'/'+n
    return base+'.sdtxn',base+'.sdcommit'
def recover_sd(n):
    import os,json
    journal,commit=transaction_paths(n)
    paths=sd_paths(n)
    siblings=[p+s for p in paths for s in ('.sdnew','.sdbak')]
    if not exists(journal):
        if any(exists(p) for p in siblings):raise ValueError('Transaccion SD sin registro')
        if exists(commit):remove_if(commit);sync()
        return
    try:
        with open(journal,'r') as f:record=json.loads(f.read(1024))
        if not isinstance(record,list) or len(record)!=2:raise ValueError('Registro SD')
        for pair in record:
            if not isinstance(pair,list) or len(pair)!=2:raise ValueError('Registro SD')
            for pos,h in enumerate(pair):
                if pos==0 and h is None:continue
                if not isinstance(h,str) or len(h)!=64 or any(c not in '0123456789abcdef' for c in h):
                    raise ValueError('Registro SD')
    except (ValueError,TypeError):
        # A partial journal before staging touches no app files.
        if not exists(commit) and not any(exists(p) for p in siblings):
            remove_if(journal);sync();return
        raise
    if exists(commit):
        # Committed: do not clean backups until BOTH new files match.
        for p,pair in zip(paths,record):
            if not exists(p) or hash_hex(p)!=pair[1]:raise ValueError('SD comprometida; conservar Flash')
        for p in siblings:remove_if(p)
        sync()
        # Delete journal first; a lone commit marker is safe to clean later.
        remove_if(journal);sync();remove_if(commit);sync()
        return
    # Incomplete: restore the old code and its exact old proof, idempotently.
    for p,pair in zip(paths,record):
        old,new=pair
        bak=p+'.sdbak'
        if exists(bak):
            if old is None or hash_hex(bak)!=old:raise ValueError('Respaldo SD incorrecto')
            if exists(p):
                if hash_hex(p)!=new:raise ValueError('Destino SD inesperado')
                remove_if(p);sync()
            os.rename(bak,p);sync()
        elif old is not None:
            if not exists(p) or hash_hex(p)!=old:raise ValueError('Copia anterior SD no recuperable')
        elif exists(p):
            if hash_hex(p)!=new:raise ValueError('Destino SD inesperado')
            remove_if(p);sync()
        remove_if(p+'.sdnew')
    sync();remove_if(journal);sync()

def write_exclusive(path,data):
    with open(path,'xb') as f:
        f.write(data);f.flush()
    sync()
def stage_code(src,dst):
    with open(src,'rb') as f:
        with open(dst,'xb') as g:
            while True:
                b=f.read(1024)
                if not b:break
                g.write(b)
            g.flush()
    sync()
def replace_sd(n,src,proof,source_hash):
    import json,os
    paths=sd_paths(n)
    journal,commit=transaction_paths(n)
    if hash_hex(src)!=source_hash:raise ValueError('Origen cambio antes de copiar')
    expected=(source_hash,data_hash(proof))
    record=[[hash_hex(p) if exists(p) else None,h] for p,h in zip(paths,expected)]
    # No work is needed if the code and proof are already identical.
    if all(old==new for old,new in record):return
    try:
        write_exclusive(journal,json.dumps(record).encode())
        stage_code(src,paths[0]+'.sdnew')
        write_exclusive(paths[1]+'.sdnew',proof)
        for p,h in zip(paths,expected):
            if hash_hex(p+'.sdnew')!=h:raise ValueError('Copia temporal SHA256 incorrecta')
        for p,pair in zip(paths,record):
            if pair[0] is not None:os.rename(p,p+'.sdbak');sync()
            os.rename(p+'.sdnew',p);sync()
        for p,h in zip(paths,expected):
            if hash_hex(p)!=h:raise ValueError('Copia SD SHA256 incorrecta')
        write_exclusive(commit,b'OK')
        recover_sd(n)
    except Exception:
        # If recovery cannot run (e.g. card removed), the Flash source stays.
        recover_sd(n)
        raise

def storage_move(n,to_sd):
    import os
    sd_guard(n)
    if not exists(SD_APPS):os.mkdir(SD_APPS)
    f=BASE+'/apps/'+n+'.py'; d,p=sd_paths(n)
    src,dst=(f,d) if to_sd else (d,f)
    if not exists(src):raise ValueError('Origen no disponible')
    if not to_sd and exists(dst):raise ValueError('Flash ya existe; resolver desde Flash')
    # Authenticate the exact source against a signed catalog before moving it.
    size=os.stat(src)[6]; h=hash_hex(src)
    proof=proof_for(n,size,h)
    if to_sd:
        replace_sd(n,src,proof,h)
        if hash_hex(d)!=h or hash_hex(p)!=data_hash(proof):raise ValueError('SD no verificada')
    else:
        storage_copy(src,dst)
    if hash_hex(src)!=h or hash_hex(dst)!=h:raise ValueError('Origen o destino cambio')
    os.remove(src);sync()
    if not to_sd:remove_if(p);sync()

def delete_sd(n):
    import os
    sd_guard(n)
    code,proof=sd_paths(n)
    if not exists(code):raise ValueError('App SD no disponible')
    os.remove(code);sync()
    remove_if(proof);sync()
def sd_has(n):
    if c._sd_manual_off:return False
    try:return exists(sd_paths(n)[0]) or exists(transaction_paths(n)[0])
    except OSError:return False
def storage_label(n):
    flash=n in manager.listar()
    sd=sd_has(n)
    if flash and sd:return 'F+SD'
    return 'F' if flash else 'SD' if sd else '?'
def catalog_status(a):
    import os
    n=a['name']
    if not sd_has(n):return None
    d,p=sd_paths(n)
    if n in manager.listar():return 'F+SD'
    if not exists(d):return 'RECUPERAR SD'
    if os.stat(d)[6]==a['bytes'] and hash_hex(d)==a['sha256']:return 'INSTALADA SD'
    return 'ACTUALIZAR SD'

def install_catalog(a,revision,old):
    # Reuse the legacy signed installer; only placement changes.
    import os
    import wifi_v15 as ui
    n=a['name']
    if old.existe_lote():
        c.choose('BLOQUEADO',['Lote pendiente','Recuperar via WebTerminal']);return
    status=catalog_status(a)
    keep_sd=status is not None
    if status=='INSTALADA SD':
        c.choose('YA INSTALADA',['Coincide con catalogo firmado','En microSD']);return
    state=old.estado_app(a)
    if state=='INSTALADA' and not keep_sd:
        c.choose('YA INSTALADA',['Coincide con catalogo firmado']);return
    title='Actualizar en microSD?' if keep_sd else 'Confirmar instalacion'
    action='Completar traslado SD' if keep_sd and state=='INSTALADA' else 'Instalar '+n
    if c.choose(title,['Cancelar',action])!=1:return
    if keep_sd:sd_guard(n)
    if state!='INSTALADA':
        result=old.operacion('INSTALANDO',old.individual.instalar,n,revision,a['sha256'])
        if not keep_sd:
            c.choose('Resultado',['Instalacion OK' if result else 'Sin cambios']);return
    # The installer may have returned without updating; never move a stale
    # Flash copy merely because an SD copy was detected.
    src=BASE+'/apps/'+n+'.py'
    if not exists(src) or os.stat(src)[6]!=a['bytes'] or hash_hex(src)!=a['sha256']:
        raise ValueError('Actualizacion Flash no verificada')
    try:
        ui.screen('Actualizando microSD...')
        storage_move(n,True)
        c.choose('Resultado',['Actualizada en microSD','Flash liberada'])
    except Exception as e:
        msg='Comprobar almacenamiento'
        try:
            if exists(src) and hash_hex(src)==a['sha256']:msg='Actualizacion en Flash'
        except OSError:pass
        c.choose('Traslado SD no finalizado',[msg,repr(e)[:43],'Reintentar Mover Flash / SD'])

def sd_guard(n):
    import lote_v06o as lote
    letters='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
    if not isinstance(n,str) or not n or len(n)>48 or n[0] not in letters or any(x not in letters+'0123456789_' for x in n) or n in ('boot','main','menu','manager'):
        raise ValueError('Nombre invalido')
    if lote.existe(lote.REGISTRO):raise ValueError('Actualizacion pendiente')
    if not mount_sd():raise ValueError('microSD no disponible')
    for root in (BASE+'/apps',SD_APPS):
        for suffix in ('.new','.newtxn','.bak','.txn','.old','.commit','.partial'):
            if lote.existe(root+'/'+n+'.py'+suffix):raise ValueError('Transaccion pendiente')
    recover_sd(n)

def verify_sd_hash(n,size,h,manifest,sig):
    import binascii,json,ecdsa_verify,signed_catalog,revision_store
    if not 0<size<=32768 or len(manifest)>8192:raise ValueError('Tamano invalido')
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
    if size!=a['bytes'] or h!=a['sha256']:
        raise ValueError('SHA256 no coincide con catalogo')
def verify_sd(n,raw,manifest,sig):
    verify_sd_hash(n,len(raw),data_hash(raw),manifest,sig)

def proof_for(n,size,h):
    import github_integracion_v06l as gi
    import wifi_v15 as ui
    p=sd_paths(n)[1]
    if exists(p):
        try:
            with open(p,'rb') as f:data=f.read(8322)
            if len(data)>8321 or data[128:129]!=b'\n':raise ValueError('Referencia SD invalida')
            verify_sd_hash(n,size,h,data[129:],data[:128])
            return data
        except Exception:pass
    # A previous SD proof may be stale. Use the already verified catalog
    # from installation, or obtain it through the existing signed flow.
    try:
        manifest,sig=gi._cache_raw,gi._cache_sig
        verify_sd_hash(n,size,h,manifest,sig)
    except Exception:
        if ui.choose('Verificar aplicacion SD',['Cancelar','Verificar por Internet'])!=1:
            raise ValueError('Verificacion cancelada')
        import catalogo_v09b as old
        old.operacion('VERIFICAR SD',gi.descargar_catalogo)
        manifest,sig=gi._cache_raw,gi._cache_sig
        verify_sd_hash(n,size,h,manifest,sig)
    return sig+b'\n'+manifest

def sd_proof(n,raw):
    p=sd_paths(n)[1]
    proof=proof_for(n,len(raw),data_hash(raw))
    if not exists(p) or hash_hex(p)!=data_hash(proof):
        # Also refresh existing stale proofs without leaving an unpaired file.
        replace_sd(n,sd_paths(n)[0],proof,data_hash(raw))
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
                    duplicate=to_sd and sd_has(nombre)
                    title='Reemplazar copia microSD?' if duplicate else 'Mover a '+('microSD' if to_sd else 'Flash')
                    if ui.choose(title,['Cancelar','Reemplazar' if duplicate else 'Mover'])==1:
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
                    flash=nombre in manager.listar()
                    sd=sd_has(nombre)
                    if flash and sd:
                        choice=ui.choose('Dos copias instaladas',['Cancelar','Borrar solo microSD','Borrar solo Flash','Borrar ambas'])
                        if choice is None or choice==0:continue
                        if choice==1 or choice==3:delete_sd(nombre)
                        if choice==2 or choice==3:ok,msg=manager.desinstalar(nombre)
                        else:ok,msg=True,'Copia SD borrada; Flash conservada'
                    elif sd:
                        delete_sd(nombre);ok,msg=True,'Desinstalada de microSD'
                    else:ok,msg=manager.desinstalar(nombre)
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

