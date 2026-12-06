# Core2 diagnostics V0.2
import M5, time, gc, os, sys
BASE='/flash/m5_ai_builder'
def ejecutar():
    M5.begin()
    import wifi_v15 as ui
    def report(title,fn):
        try: rows=fn()
        except Exception as e: rows=['ERROR: '+str(e)[:35]]
        ui.choose(title,rows+['Volver'])
    def memory():
        gc.collect()
        return ['RAM libre: %d B'%gc.mem_free(),'RAM usada: %d B'%gc.mem_alloc()]
    def storage():
        rows=[]
        for p in ('/flash','/sd'):
            try:
                v=os.statvfs(p)
                rows.extend([p+' total: %d KiB'%(v[1]*v[2]//1024),p+' libre: %d KiB'%(v[1]*v[3]//1024)])
            except OSError: rows.append(p+' no disponible')
        return rows
    def wifi():
        import network
        w=network.WLAN(network.STA_IF)
        if not w.isconnected(): return ['WiFi desconectado']
        rows=['WiFi conectado','IP: '+w.ifconfig()[0]]
        try: rows.append('RSSI: %s dBm'%w.status('rssi'))
        except Exception: pass
        return rows
    def imu():
        import math
        a=M5.Imu.getAccel()
        x,y,z=a[0],a[1],a[2]
        n=math.sqrt(x*x+y*y+z*z)
        return ['X: %.3f g'%x,'Y: %.3f g'%y,'Z: %.3f g'%z,'Norma: %.3f g'%n,'Rango estatico OK' if 0.85<n<1.15 else 'Fuera rango estatico']
    def libraries():
        import core_payload as core
        return ['M5Lib IMU SHA256 OK' if core.library_status() else 'IMU ausente o hash distinto']+sorted(n for n in os.listdir(BASE+'/libraries') if n.startswith('m5lib_') and n.endswith('.py'))
    def files():
        rows=[]
        for n in ('core_payload.py','wifi_v15.py','inbox','local_apps'):
            try: rows.append(n+': '+('presente' if n in ('inbox','local_apps') else '%d B'%os.stat(BASE+'/'+n)[6]))
            except OSError: rows.append(n+': ausente')
        return rows
    tests=[('Memoria RAM',memory),('Almacenamiento',storage),('WiFi',wifi),('Sensor IMU',imu),('Bibliotecas',libraries),('Archivos Builder',files)]
    def export():
        import json
        root=BASE+'/inbox'
        try: os.mkdir(root)
        except OSError: pass
        names=os.listdir(root)
        n=1
        while 'diagnostico_%03d.json'%n in names: n+=1
        name='diagnostico_%03d.json'%n
        dst=root+'/'+name
        tmp=dst+'.new'
        data={'schema':1,'device':'core2','diagnostic_version':'0.2','checks':{}}
        for title,fn in tests:
            try: data['checks'][title]={'rows':fn()}
            except Exception as e: data['checks'][title]={'error':str(e)}
        try:
            with open(tmp,'w') as f: json.dump(data,f)
            with open(tmp) as f: verified=json.load(f)
            if verified!=data: raise ValueError('Verificacion JSON')
            os.rename(tmp,dst)
            if hasattr(os,'sync'): os.sync()
            ui.choose('INFORME GUARDADO',[name,'Carpeta: inbox','Enviar con Gestor archivos','Volver'])
        except Exception as e:
            try: os.remove(tmp)
            except OSError: pass
            ui.choose('ERROR EXPORTACION',[str(e)[:40],'Volver'])
    while True:
        k=ui.choose('DIAGNOSTICO V0.2',[t[0] for t in tests]+['Exportar informe JSON','Volver'])
        if k is None or k>len(tests): return True
        if k==len(tests):
            if ui.choose('Exportar datos e IP?',['Guardar informe','Cancelar'])==0: export()
        else: report(tests[k][0],tests[k][1])
