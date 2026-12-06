import M5, os, machine
_sd=None
def ejecutar():
    global _sd
    M5.begin()
    import wifi_v15 as ui
    while True:
        k=ui.choose('DIAG microSD V0.2',['Montar /sd','Comprobar /sd','Volver'])
        if k is None or k==2: return True
        rows=[]
        try:
            if k==0:
                try: os.listdir('/sd'); mounted=True
                except OSError: mounted=False
                if not mounted:
                    ui.screen('Inicializando SD - esperar')
                    print('SD: constructor')
                    _sd=machine.SDCard(slot=2,sck=machine.Pin(18),miso=machine.Pin(38),mosi=machine.Pin(23),cs=machine.Pin(4),freq=1000000)
                    rows.append('Constructor OK')
                    print('SD: info')
                    rows.append('Info: '+str(_sd.info()))
                    print('SD: mount')
                    os.mount(_sd,'/sd',readonly=True)
                    rows.append('Montaje solo lectura OK')
            names=os.listdir('/sd')
            v=os.statvfs('/sd')
            rows.extend(['Total MiB: %d'%(v[1]*v[2]//1048576),'Libre MiB: %d'%(v[1]*v[3]//1048576),'Entradas: %d'%len(names)])
            rows.extend(names[:10])
        except Exception as e:
            rows.append('ERROR: '+repr(e))
            rows.append('Si falla, reiniciar antes de repetir')
        ui.choose('RESULTADO microSD',rows+['Volver'])
