import M5,time,bluetooth
from hardware import MatrixKeyboard

# BLE bonding store; only native authenticated LE Secure Connections accepted.
def bond_store(path):
    import json,binascii,os
    secrets={}
    try:
        with open(path) as f:
            for t,k,v in json.load(f):
                secrets[(t,binascii.unhexlify(k))]=binascii.unhexlify(v)
    except OSError: pass
    def save():
        with open(path+'.new','w') as f:
            json.dump([[t,binascii.hexlify(k).decode(),binascii.hexlify(v).decode()] for (t,k),v in secrets.items()],f)
        os.rename(path+'.new',path)
        if hasattr(os,'sync'): os.sync()
    def event(e,d):
        if e==29:
            t,index,key=d
            if key is None:
                rows=[v for (typ,k),v in secrets.items() if typ==t]
                return rows[index] if 0<=index<len(rows) else None
            return secrets.get((t,bytes(key)))
        if e==30:
            t,k,v=d; k=(t,bytes(k))
            if v is None:
                if k not in secrets: return False
                del secrets[k]
            else: secrets[k]=bytes(v)
            try: save(); return True
            except Exception: return False
    return event

def ejecutar():
    M5.begin()
    b=bluetooth.BLE(); kb=None
    uuid=bluetooth.UUID('8c7d1001-91a2-4c36-b205-63d44a3a5010')
    char=bluetooth.UUID('8c7d1002-91a2-4c36-b205-63d44a3a5010')
    target=None; conn=None; service=None; handle=None; state='scan'; result=None; code=None; secure=False; reject=False; trace=[]; shown=''; pair_start=0; irq_error=None; security_info=''; config_info=''
    store=bond_store('/flash/ble_keyboard_bonds.json')
    def draw(s):
        M5.Lcd.fillScreen(0x102638); M5.Lcd.setTextSize(1); M5.Lcd.setTextColor(0xffffff,0x102638)
        for i,v in enumerate(['BLE V0.5 '+s[:25],config_info,security_info]+[v[:38] for v in trace[-3:]]+['G0 salir']): M5.Lcd.drawString(v[:39],4,3+i*18)
    def process(event,data):
        nonlocal target,conn,service,handle,state,result,code,secure,reject
        if event!=5:
            trace.append(str(time.ticks_ms())+' E'+str(event)+(' A'+str(data[1]) if event==31 else ''))
            if len(trace)>16: trace.pop(0)
        if event in (29,30): return store(event,data)
        if event==31 and data[0]==conn:
            if data[1]==4: code=data[2]; state='confirm'
            else: reject=True
        if event==28 and data[0]==conn:
            secure=bool(data[1] and data[2] and data[3] and data[4]>=16)
            state='services' if secure else 'failed'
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
            conn=data[0]; secure=False; state='pair'
        elif event==8:
            conn=None; handle=None; service=None; secure=False; code=None; state='retry'
        elif event==9 and data[3]==uuid: service=(data[1],data[2])
        elif event==10: state='chars' if service else 'failed'
        elif event==11 and data[4]==char: handle=data[2]
        elif event==12: state='ready' if handle is not None else 'failed'
        elif event==17: result=data[2]
    def irq(event,data):
        nonlocal irq_error,security_info
        try:
            if event==28:
                security_info='28 E%d A%d B%d K%d'%(data[1],data[2],data[3],data[4])
            return process(event,data)
        except Exception as ex:
            irq_error=str(ex)
            return None
    try:
        b.active(True); b.config(bond=True,mitm=True,le_secure=True,io=1); b.irq(irq); kb=MatrixKeyboard()
        try: config_info='IO%s MITM%s SC%s'%(b.config('io'),b.config('mitm'),b.config('le_secure'))
        except Exception: config_info='Config lectura no disponible'
        state='retry'; pending=False; count=0; last=time.ticks_ms()
        while True:
            M5.update(); kb.tick()
            if M5.BtnA.wasPressed(): return
            if irq_error: raise RuntimeError('IRQ: '+irq_error)
            if reject: raise RuntimeError('Emparejamiento no compatible')
            if state=='pair':
                state='wait'; pair_start=time.ticks_ms(); draw('Esperando seguridad Core2')
            elif code is not None and not secure and state!='confirm_wait':
                state='confirm_wait'; draw('%06d Y: SI / N: NO'%code)
            elif state=='confirm_wait':
                if kb.is_pressed():
                    k=kb.get_key()
                    if k in (89,121,78,110):
                        state='wait'; code=None; b.gap_passkey(conn,4,int(k in (89,121)))
            elif state=='retry':
                if pair_start and not secure: raise RuntimeError('Emparejamiento interrumpido')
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
                draw('Autenticado'); state='typing'
            elif state=='typing' and secure:
                if pending and result is not None:
                    if result: raise RuntimeError('Error escritura BLE')
                    pending=False; result=None; count+=1; draw('Teclas: '+str(count))
                if pending and time.ticks_diff(time.ticks_ms(),last)>3000: raise RuntimeError('Sin respuesta BLE')
                if not pending and kb.is_pressed():
                    k=kb.get_key()
                    if isinstance(k,int) and (k in (8,10,13,127) or 32<=k<=126):
                        pending=True; result=None; last=time.ticks_ms()
                        b.gattc_write(conn,handle,bytes((k,)),1)
            if state=='wait' and not secure and pair_start and time.ticks_diff(time.ticks_ms(),pair_start)>40000:
                raise RuntimeError('Tiempo seguridad agotado')
            if state=='wait' and not secure and trace and shown!=trace[-1]:
                shown=trace[-1]; draw('Emparejando...')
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
