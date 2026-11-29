import M5,time,bluetooth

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
    b=bluetooth.BLE()
    uuid=bluetooth.UUID('8c7d1001-91a2-4c36-b205-63d44a3a5010')
    store=bond_store('/flash/ble_keyboard_bonds.json')
    config=[]; trace=[]; target=None; conn=None; state='scan'
    code=None; error=''; security=''; started=0; page=0
    def irq(e,d):
        nonlocal target,conn,state,code,error,security
        try:
            if e!=5:
                trace.append('E%d %d'%(e,time.ticks_ms()))
                if len(trace)>24: trace.pop(0)
            if e in (29,30): return store(e,d)
            if e==5 and state=='scan':
                at,addr,typ,rssi,adv=d
                raw=bytes(adv); i=0
                while i<len(raw):
                    n=raw[i]
                    if not n or i+n>=len(raw): break
                    if raw[i+1] in (6,7) and bytes(uuid) in raw[i+2:i+n+1]:
                        target=(at,bytes(addr)); state='found'; break
                    i+=n+1
            elif e==6 and state=='scan': state='retry'
            elif e==7: conn=d[0]; state='wait'
            elif e==8: state='done'; conn=None
            elif e==31:
                code=(d[0],d[1],d[2])
                trace.append('31 H%d A%d'%(d[0],d[1]))
                state='code'
            elif e==28:
                security='E%d A%d B%d K%d'%tuple(d[1:5])
                state='done'
        except Exception as ex:
            error=repr(ex); state='done'
    def draw():
        M5.Lcd.fillScreen(0x102638); M5.Lcd.setTextSize(1); M5.Lcd.setTextColor(0xffffff,0x102638)
        if page==0:
            rows=['BLE V0.6 '+state]+config[:4]+config[4:6]
        else:
            rows=['BLE V0.6 '+state,security,error[:38]]+trace[-3:]
            if code is not None: rows.append('31: %06d A%d'%(code[2],code[1]))
        for i,v in enumerate(rows[:7]): M5.Lcd.drawString(v[:39],4,3+i*17)
    try:
        b.active(True); b.irq(irq)
        for k,v in (('bond',True),('mitm',True),('le_secure',True),('io',1)):
            try:
                b.config(**{k:v})
                try: config.append(k+'='+str(b.config(k)))
                except Exception as ex: config.append(k+' set OK / '+str(ex)[:20])
            except Exception as ex:
                config.append(k+' SET FAIL '+str(ex)[:18]); error='Config failed'
        config.append('pair:'+str(hasattr(b,'gap_pair')))
        config.append('passkey:'+str(hasattr(b,'gap_passkey')))
        draw(); time.sleep_ms(3500)
        page=1
        state='done' if error else 'retry'
        last=0
        while True:
            M5.update()
            if M5.BtnA.wasPressed(): break
            if state=='retry':
                state='scan'; b.gap_scan(4000,30000,30000)
            elif state=='found':
                state='connecting'; started=time.ticks_ms(); b.gap_scan(None); b.gap_connect(*target)
            elif state in ('wait','connecting') and time.ticks_diff(time.ticks_ms(),started)>45000:
                error='Timeout'; state='done'
            # Diagnostic only: never approve or send data.
            if time.ticks_diff(time.ticks_ms(),last)>500:
                last=time.ticks_ms()
                if state in ('done','code'): page=(time.ticks_ms()//4000)%2
                draw()
            time.sleep_ms(30)
    finally:
        try: b.gap_scan(None)
        except Exception: pass
        try:
            if conn is not None: b.gap_disconnect(conn)
        except Exception: pass
        b.active(False)
if __name__=='__main__': ejecutar()
