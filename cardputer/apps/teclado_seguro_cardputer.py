import M5, network, espnow, time, os, binascii
from hardware import MatrixKeyboard
def ejecutar():
    M5.begin()
    w=network.WLAN(network.STA_IF); w.active(True)
    kb=MatrixKeyboard(); e=None
    mac=binascii.hexlify(w.config('mac')).decode()
    def draw(lines):
        M5.Lcd.fillScreen(0x102638); M5.Lcd.setTextSize(1); M5.Lcd.setTextColor(0xffffff,0x102638)
        for i,s in enumerate(lines): M5.Lcd.drawString(s,4,5+i*19)
    def field(title,n):
        s=''
        while True:
            draw(['RKB2 - SOLO PRUEBA','Mi MAC: '+mac,title,s[-36:],'ENTER / G0 cancelar'])
            while True:
                M5.update(); kb.tick()
                if M5.BtnA.wasPressed(): return None
                if kb.is_pressed():
                    k=kb.get_key()
                    if k is not None: break
                time.sleep_ms(20)
            while kb.is_key_pressed(k):
                M5.update(); kb.tick(); time.sleep_ms(20)
            if k in (10,13) and len(s)==n: return s
            if k in (8,127): s=s[:-1]
            elif 32<=k<=126 and chr(k).lower() in '0123456789abcdef' and len(s)<n: s+=chr(k).lower()
    try:
        p=field('MAC Core2 (12 hex)',12)
        if p is None: return
        k=field('Clave Core2 (32 hex)',32)
        if k is None: return
        # channel entered as two digits
        c=field('Canal (01 a 13)',2)
        if c is None: return
        ch=int(c)
        if not 1<=ch<=13: raise ValueError('Canal')
        peer=binascii.unhexlify(p); key=binascii.unhexlify(k)
        w.disconnect(); time.sleep_ms(300); w.config(channel=ch)
        e=espnow.ESPNow(); e.active(True); e.set_pmk(os.urandom(16))
        e.add_peer(peer,lmk=key,channel=ch,encrypt=True)
        session=None; seq=0; pending=None; last=time.ticks_add(time.ticks_ms(),-1000)
        draw(['RKB2 cifrado','Conectando...','G0 salir'])
        while True:
            M5.update(); kb.tick()
            if M5.BtnA.wasPressed(): return
            now=time.ticks_ms()
            if time.ticks_diff(now,last)>=300:
                last=now
                try:
                    if session is None: e.send(peer,b'RKB2 HELLO',True)
                    elif pending is not None: e.send(peer,pending,True)
                except OSError: pass
            src,msg=e.recv(0)
            if msg and bytes(src)==peer:
                parts=msg.split()
                if session is None and len(parts)==3 and parts[:2]==[b'RKB2',b'OK']:
                    session=parts[2]; draw(['RKB2 cifrado','Conectado','Solo texto de prueba','G0 salir'])
                elif pending is not None and parts==[b'ACK',session,str(seq).encode()]:
                    seq+=1; pending=None; draw(['RKB2 cifrado','ACK: '+str(seq),'Solo texto de prueba','G0 salir'])
            if session is not None and pending is None and kb.is_pressed():
                k=kb.get_key()
                if k is not None and (k in (8,10,13,27,127) or 32<=k<=126):
                    pending=b'K '+session+b' '+str(seq).encode()+b' '+str(k).encode()
                    last=time.ticks_add(now,-300)
            time.sleep_ms(20)
    except Exception as ex:
        draw(['RKB2 ERROR',str(ex)[:35],'G0 salir'])
        while True:
            M5.update()
            if M5.BtnA.wasPressed(): break
            time.sleep_ms(30)
    finally:
        if e is not None: e.active(False)
        kb.deinit()
        try:
            import cp_wifi_v08a
            cp_wifi_v08a.auto()
        except Exception: pass
if __name__=='__main__': ejecutar()
