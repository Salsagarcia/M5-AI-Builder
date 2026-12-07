# OTA source export V0.1
import os
def ejecutar():
    import wifi_v15 as ui
    import core_boot,core_ota
    if ui.choose('Diagnostico OTA',['Exportar fuentes a recibidos','Cancelar'])!=0: return True
    root='/flash/m5_ai_builder/inbox'
    try: os.mkdir(root)
    except OSError: pass
    rows=[]
    for mod,name in ((core_boot,'core_boot'),(core_ota,'core_ota')):
        try:
            p=getattr(mod,'__file__','')
            if not p.endswith('.py'): raise ValueError('Fuente no disponible')
            if not p.startswith('/'): p='/flash/m5_ai_builder/'+p
            dst=root+'/audit_'+name+'.txt'
            if 'audit_'+name+'.txt' in os.listdir(root): raise ValueError('Ya exportado')
            with open(p,'rb') as f,open(dst,'wb') as g:
                while True:
                    b=f.read(512)
                    if not b: break
                    g.write(b)
            rows.append(name+': exportado')
        except Exception as e: rows.append(name+': '+str(e)[:25])
    if hasattr(os,'sync'): os.sync()
    ui.choose('Resultado OTA',rows+['Volver'])
    return True
