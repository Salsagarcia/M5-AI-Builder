import M5,time,bluetooth
from hardware import MatrixKeyboard
def ejecutar():
    M5.begin()
    b=bluetooth.BLE(); kb=None
    uuid=bluetooth.UUID('8c7d1001-91a2-4c36-b205-63d44a3a5010')
    char=bluetooth.UUID('8c7d1002-91a2-4c36-b205-63d44a3a5010')
    target=None; conn=None; service=None; handle=None; state='scan'; result=None
    def draw(s):
        M5.Lcd.fillScreen(0x102638); M5.Lcd.setTextSize(1); M5.Lcd.setTextColor(0xffffff,0x102638)
        for i,v in enumerate(['Remote Keyboard BLE',s,'SOLO TEXTO DE PRUEBA','G0 salir']): M5.Lcd.drawString(v,4,8+i*24)
    def irq(event,data):
        nonlocal target,conn,service,handle,state,result
        if event==5 and state=='scan':
            at,addr,typ,rssi,adv=data
            raw=bytes(adv); i=0
            while i<len(raw):
                n=raw[i]
                if not n: break
                if raw[i+1] in (6,7) and bytes(uuid) in raw[i+2:i+n+1]:
                    target=(at,bytes(addr)); state='found'; break
                i+=n+1
        elif event==6 and state=='scan': state='retry'
        elif event==7:
            conn=data[0]; state='services'
        elif event==8:
            conn=None; handle=None; service=None; state='retry'
        elif event==9 and data[3]==uuid: service=(data[1],data[2])
        elif event==10: state='chars' if service else 'failed'
        elif event==11 and data[4]==char: handle=data[2]
        elif event==12: state='ready' if handle is not None else 'failed'
        elif event==17: result=data[2]
    try:
        b.active(True); b.irq(irq); kb=MatrixKeyboard()
        state='retry'; pending=False; count=0; last=time.ticks_ms()
        while True:
            M5.update(); kb.tick()
            if M5.BtnA.wasPressed(): return
            if state=='retry':
                pending=False; result=None; target=None
                draw('Buscando Core2...'); state='scan'; b.gap_scan(4000,30000,30000)
            elif state=='found':
                state='connecting'; b.gap_scan(None); b.gap_connect(*target)
                draw('Conectando...')
            elif state=='services':
                state='wait'; b.gattc_discover_services(conn,uuid)
            elif state=='chars':
                state='wait'; b.gattc_discover_characteristics(conn,*service)
            elif state=='failed':
                raise RuntimeError('Servicio BLE no disponible')
            elif state=='ready':
                draw('Conectado'); state='typing'
            elif state=='typing':
                if pending and result is not None:
                    if result: raise RuntimeError('Error escritura BLE')
                    pending=False; result=None; count+=1; draw('Teclas: '+str(count))
                if pending and time.ticks_diff(time.ticks_ms(),last)>3000: raise RuntimeError('Sin respuesta BLE')
                if not pending and kb.is_pressed():
                    k=kb.get_key()
                    if isinstance(k,int) and (k in (8,10,13,127) or 32<=k<=126):
                        pending=True; result=None; last=time.ticks_ms()
                        b.gattc_write(conn,handle,bytes((k,)),1)
            time.sleep_ms(20)
    except Exception as ex:
        draw(str(ex)[:35])
        while True:
            M5.update()
            if M5.BtnA.wasPressed(): break
            time.sleep_ms(30)
    finally:
        if kb is not None: kb.deinit()
        try:
            b.gap_scan(None)
            if conn is not None: b.gap_disconnect(conn)
        except Exception: pass
        b.active(False)
if __name__=='__main__': ejecutar()
