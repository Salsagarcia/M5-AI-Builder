# Gestor OTA Core2 V0.1 - read only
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

def ejecutar():
    import core_boot as boot
    import wifi_v15 as ui
    while True:
        k=ui.choose('GESTOR OTA V0.1',['Estado del Builder','Informacion Slot 1','Informacion Slot 2','Verificar ambos slots','Estado recuperacion','Volver'])
        if k is None or k==5: return True
        if k==0:
            a=boot.active()
            ui.choose('BUILDER ACTIVO',['Confirmado: '+str(a),'Prueba: '+str(boot.trial()),'Revision maxima: '+str(boot.get('highest')),'Pendiente: '+str(boot.pending()),'Volver'])
        elif k in (1,2):
            ui.choose('INTEGRIDAD SLOT',slot_info(k)+['Volver'])
        elif k==3:
            rows=slot_info(1)+slot_info(2)
            ui.choose('VERIFICACION OTA',rows+['Volver'])
        elif k==4:
            ui.choose('RECUPERACION',['Activo: '+str(boot.active()),'Trial: '+str(boot.trial()),'Attempt: '+str(boot.get('attempt')),'Slot 0: baseline no auditado','Solo lectura','Volver'])
