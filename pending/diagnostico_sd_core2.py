import M5, os, machine
_sd=None
def ejecutar():
    global _sd
    M5.begin()
    import wifi_v15 as ui
    while True:
        k=ui.choose('DIAG microSD V0.3',['Montar /sd lectura','Comprobar /sd','Prueba escritura','Volver'])
        if k is None or k==3: return True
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
            if k==2:
                if ui.choose('Prueba escritura SD',['Confirmar','Cancelar'])!=0: continue
                try: os.listdir('/sd')
                except OSError: pass
                else: os.umount('/sd')
                if _sd is None:
                    _sd=machine.SDCard(slot=2,sck=machine.Pin(18),miso=machine.Pin(38),mosi=machine.Pin(23),cs=machine.Pin(4),freq=1000000)
                os.mount(_sd,'/sd')
                n=1
                names=os.listdir('/sd')
                while 'm5_sd_test_%03d.tmp'%n in names: n+=1
                p='/sd/m5_sd_test_%03d.tmp'%n
                data=b'M5Stack SD test 0123456789'*40
                with open(p,'wb') as f: f.write(data)
                if hasattr(os,'sync'): os.sync()
                with open(p,'rb') as f: result=f.read()
                if result!=data: raise ValueError('Lectura distinta')
                rows.append('Escritura y lectura OK')
                os.remove(p)
                if hasattr(os,'sync'): os.sync()
                rows.append('Temporal eliminado OK')
            names=os.listdir('/sd')
            v=os.statvfs('/sd')
            rows.extend(['Total MiB: %d'%(v[1]*v[2]//1048576),'Libre MiB: %d'%(v[1]*v[3]//1048576),'Entradas: %d'%len(names)])
            rows.extend(names[:10])
        except Exception as e:
            rows.append('ERROR: '+repr(e))
            rows.append('Si falla, reiniciar antes de repetir')
        ui.choose('RESULTADO microSD',rows+['Volver'])
