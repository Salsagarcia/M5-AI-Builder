# Gestor OTA Core2 V0.4 - verified trial switch
import gc,os
def slot_info(slot):
    import core_boot as boot
    import core_ota as ota
    p=boot.BASE+'/core_slot'+str(slot)
    try:
        os.stat(p)
    except OSError:
        return ['Slot %d: no disponible'%slot]
    try:
        gc.collect()
        m=ota.validate(ota.read(p+'/manifest.json'),ota.read(p+'/manifest.sig'))
        ota.verify_slot(slot)
        return ['Slot %d: integro'%slot,'Version: '+m['version'],'Revision: '+str(m['revision']),'Firma y SHA256 OK']
    except Exception as e:
        return ['Slot %d: ERROR'%slot,repr(e)[:43]]
    finally: gc.collect()

def switch_slot():
    import core_boot as boot
    import core_ota as ota
    import wifi_v15 as ui
    import machine
    try:
        active=boot.active()
        highest=boot.get('highest')
        if active not in (1,2) or boot.trial()!=0 or boot.get('attempt')!=0:
            raise ValueError('Estado OTA no estable')
        target=3-active
        def verified(slot):
            p=ota.verify_slot(slot)
            m=ota.validate(ota.read(p+'/manifest.json'),ota.read(p+'/manifest.sig'))
            if m['revision']>highest: raise ValueError('Revision no registrada')
            return m
        old=verified(active)
        new=verified(target)
        if ui.choose('Cambiar slot provisional?',['Cancelar','Probar '+new['version']])!=1: return
        if ui.choose('Reinicio: '+old['version']+' -> '+new['version'],['Cancelar','Confirmar reinicio'])!=1: return
        if boot.active()!=active or boot.trial()!=0 or boot.get('attempt')!=0 or boot.get('highest')!=highest:
            raise ValueError('Estado OTA cambiado')
        verified(active); verified(target)
        if hasattr(os,'sync'): os.sync()
        boot.put('attempt',0)
        boot.put('trial',target)
        machine.reset()
    except Exception as e:
        ui.choose('ERROR CAMBIO OTA',[repr(e)[:43],'Volver'])

def baseline():
    import core_boot as boot
    import wifi_v15 as ui
    import hashlib,binascii,sys
    paths=[boot.BASE+'/core_baseline.py','/flash/core_baseline.py']
    for d in sys.path:
        if isinstance(d,str) and d.startswith('/flash') and '/core_slot' not in d:
            p=d.rstrip('/')+'/core_baseline.py'
            if p not in paths: paths.append(p)
    found=[]
    for p in paths:
        try:
            if os.stat(p)[0]&0x4000==0: found.append(p)
        except OSError: pass
    if not found:
        ui.choose('BASELINE',['Fuente .py no localizada','Puede ser modulo compilado','Volver']); return
    if len(found)>1:
        ui.choose('BASELINE',['Varias fuentes encontradas','No se puede identificar activa','Volver']); return
    p=found[0]
    def digest(path):
        h=hashlib.sha256()
        n=0
        with open(path,'rb') as f:
            while True:
                b=f.read(512)
                if not b: break
                h.update(b); n+=len(b)
        return n,binascii.hexlify(h.digest()).decode()
    try:
        n,h=digest(p)
        ui.choose('BASELINE',['Fuente localizada',p[:43],str(n)+' bytes','SHA256: '+h[:16],h[16:32],h[32:48],h[48:],'Sin referencia firmada','Volver'])
        if ui.choose('Exportar fuente baseline?',['Cancelar','Exportar a inbox'])!=1: return
        root=boot.BASE+'/inbox'
        dst=root+'/audit_core_baseline.txt'
        tmp=root+'/.baseline_audit.new'
        if 'audit_core_baseline.txt' in os.listdir(root) or '.baseline_audit.new' in os.listdir(root):
            raise ValueError('Destino ya existe')
        if n>131072: raise ValueError('Fuente demasiado grande')
        try:
            with open(p,'rb') as f,open(tmp,'wb') as g:
                while True:
                    b=f.read(512)
                    if not b: break
                    g.write(b)
            if digest(tmp)!=(n,h): raise ValueError('Copia incorrecta')
            os.rename(tmp,dst)
            if hasattr(os,'sync'): os.sync()
        finally:
            try: os.remove(tmp)
            except OSError: pass
        ui.choose('BASELINE EXPORTADO',['audit_core_baseline.txt','Copia SHA256 OK','Volver'])
    except Exception as e:
        ui.choose('ERROR BASELINE',[repr(e)[:43],'Volver'])

def dependencies():
    import core_boot as boot
    import wifi_v15 as ui
    import hashlib,binascii
    names=('core_baseline','manager','progreso_v13a','wifi_v15','core_ota','core_boot','catalogo_v09b','catalogo','ecdsa_verify')
    rows=[]
    report=[]
    for name in names:
        found=[]
        for root in (boot.BASE,'/flash','/flash/lib',boot.BASE+'/lib'):
            for ext in ('.py','.mpy'):
                p=root+'/'+name+ext
                try:
                    st=os.stat(p)
                    if st[0]&0x4000==0 and p not in found: found.append(p)
                except OSError: pass
        rows.append(name+': '+('NO LOCALIZADO' if not found else 'LOCALIZADO' if len(found)==1 else 'VARIAS COPIAS'))
        report.append(name+':')
        for p in found:
            try:
                h=hashlib.sha256()
                n=0
                with open(p,'rb') as f:
                    while True:
                        b=f.read(512)
                        if not b: break
                        h.update(b); n+=len(b)
                report.append(p+' | '+str(n)+' bytes | '+binascii.hexlify(h.digest()).decode())
            except Exception as e:
                report.append(p+' | ERROR '+repr(e))
            gc.collect()
        if not found: report.append('No localizado en rutas examinadas; puede ser congelado o estar en otra ruta')
    ui.choose('DEPENDENCIAS SLOT 0',rows+['Volver'])
    if ui.choose('Exportar inventario?',['Cancelar','Exportar a inbox'])!=1: return
    root=boot.BASE+'/inbox'
    tmp=root+'/.deps_audit.new'
    try:
        existing=os.listdir(root)
        if '.deps_audit.new' in existing: raise ValueError('Temporal existente')
        for i in range(100):
            name='audit_baseline_deps_%02d.txt'%i
            if name not in existing: break
        else: raise ValueError('Sin nombres libres')
        data=('Slot 0: inventario estatico, sin importar dependencias\nHashes sin referencia firmada\n'+ '\n'.join(report)+'\n').encode()
        try:
            with open(tmp,'wb') as f: f.write(data)
            with open(tmp,'rb') as f:
                if f.read()!=data: raise ValueError('Copia incorrecta')
            os.rename(tmp,root+'/'+name)
            if hasattr(os,'sync'): os.sync()
        finally:
            try: os.remove(tmp)
            except OSError: pass
        ui.choose('INVENTARIO EXPORTADO',[name,'Copia verificada','Volver'])
    except Exception as e:
        ui.choose('ERROR INVENTARIO',[repr(e)[:43],'Volver'])

def ejecutar():
    import core_boot as boot
    import wifi_v15 as ui
    while True:
        k=ui.choose('GESTOR OTA V0.4',['Estado del Builder','Informacion Slot 1','Informacion Slot 2','Verificar ambos slots','Estado recuperacion','Cambiar slot provisional','Auditar Slot 0','Dependencias Slot 0','Volver'])
        if k is None or k==8: return True
        if k==0:
            a=boot.active()
            ui.choose('BUILDER ACTIVO',['Confirmado: '+str(a),'Prueba: '+str(boot.trial()),'Revision maxima: '+str(boot.get('highest')),'Pendiente: '+str(boot.pending()),'Volver'])
        elif k in (1,2):
            ui.choose('INTEGRIDAD SLOT',slot_info(k)+['Volver'])
        elif k==3:
            rows=slot_info(1)+slot_info(2)
            ui.choose('VERIFICACION OTA',rows+['Volver'])
        elif k==7:
            dependencies()
        elif k==6:
            baseline()
        elif k==5:
            switch_slot()
        elif k==4:
            ui.choose('RECUPERACION',['Activo: '+str(boot.active()),'Trial: '+str(boot.trial()),'Attempt: '+str(boot.get('attempt')),'Slot 0: arranque no probado','Cambio solo con confirmacion','Volver'])
