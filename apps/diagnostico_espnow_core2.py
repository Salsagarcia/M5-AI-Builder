import M5, network, espnow, time, os, binascii
def macstr(m):
    return binascii.hexlify(m).decode()
def draw(rows):
    M5.Lcd.fillScreen(0x102638)
    M5.Lcd.setTextSize(1)
    M5.Lcd.setTextColor(0xffffff,0x102638)
    for i,s in enumerate(rows):
        M5.Lcd.drawString(str(s),4,3+i*18)
def stop():
    M5.update()
    return M5.BtnA.wasPressed()
def ejecutar():
    M5.begin()
    w=network.WLAN(network.STA_IF)
    w.active(True)
    e=None
    try:
        if not w.isconnected():
            raise ValueError('Conecta WiFi primero')
        ch=w.config('channel')
        e=espnow.ESPNow()
        e.active(True)
        peer=None
        token=None
        seen=set()
        tx=0
        last=time.ticks_add(time.ticks_ms(),-1000)
        while not stop():
            src,msg=e.recv(30)
            if msg:
                src=bytes(src)
                p=msg.split()
                if len(p)==2 and p[0]==b'D16HELLO' and len(p[1])==16:
                    if peer is None:
                        e.add_peer(src,channel=0)
                        peer=src
                        token=p[1]
                    if src==peer and p[1]==token:
                        e.send(peer,b'D16OK '+token,False)
                elif src==peer and len(p)==3 and p[0]==b'D16PING' and p[1]==token:
                    try:
                        n=int(p[2])
                    except ValueError:
                        continue
                    if 0<=n<100:
                        seen.add(n)
                        e.send(peer,b'D16ACK '+token+b' '+p[2],False)
                        tx+=1
            now=time.ticks_ms()
            if time.ticks_diff(now,last)>=300:
                last=now
                draw(['ESP-NOW Core2 / TEST','MAC: '+macstr(w.config('mac')),'WiFi: '+str(w.isconnected())+' CH:'+str(ch),'Peer: '+(macstr(peer) if peer else 'esperando'),'RX unicos: '+str(len(seen))+' ACK TX: '+str(tx),'A: salir'])
    except Exception as ex:
        draw(['ESP-NOW ERROR',str(ex)[:40],'A: salir'])
        while not stop(): time.sleep_ms(30)
    finally:
        if e is not None: e.active(False)
if __name__=='__main__': ejecutar()
