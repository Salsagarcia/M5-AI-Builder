# Core2 read-only diagnostics V0.1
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
    while True:
        k=ui.choose('DIAGNOSTICO V0.1',[t[0] for t in tests]+['Volver'])
        if k is None or k>=len(tests): return True
        report(tests[k][0],tests[k][1])
