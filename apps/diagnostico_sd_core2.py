# Core2 V1.1 SD diagnostic, non-invasive
import M5, os, sys, machine
def ejecutar():
    M5.begin()
    import wifi_v15 as ui
    rows=[]
    try: rows.append('Raiz: '+','.join(os.listdir('/')))
    except Exception as e: rows.append('Raiz error: '+str(e))
    rows.append('SDCard API: '+str(hasattr(machine,'SDCard')))
    rows.append('mount API: '+str(hasattr(os,'mount')))
    for p in ('/sd','/sdcard','/flash'):
        try:
            names=os.listdir(p)
            v=os.statvfs(p)
            rows.extend([p+' accesible',p+' archivos: '+str(len(names)),p+' total MiB: '+str(v[0]*v[2]//1048576)])
        except Exception as e: rows.append(p+': '+repr(e))
    try:
        import sdcard
        rows.append('Modulo sdcard disponible')
    except ImportError: rows.append('Modulo sdcard ausente')
    rows.append('Sin cambios en SPI ni tarjeta')
    while True:
        k=ui.choose('DIAG microSD V0.1',rows+['Volver'])
        if k is None or k==len(rows): return True
