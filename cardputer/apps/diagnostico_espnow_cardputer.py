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
    broadcast=b'\xff'*6
    try:
        w.disconnect()
        time.sleep_ms(400)
        e=espnow.ESPNow()
        e.active(True)
        e.add_peer(broadcast,channel=0)
        token=binascii.hexlify(os.urandom(8))
        peer=None
        ch=1
        while peer is None:
            if stop(): return
            try:
                w.config(channel=ch)
                draw(['ESP-NOW Cardputer','Buscando canal '+str(ch),'MAC: '+macstr(w.config('mac')),'G0: salir'])
                e.send(broadcast,b'D16HELLO '+token,False)
                start=time.ticks_ms()
                while time.ticks_diff(time.ticks_ms(),start)<350:
                    if stop(): return
                    src,msg=e.recv(30)
                    if msg==b'D16OK '+token:
                        peer=bytes(src)
                        break
            except OSError:
                pass
            if peer is None: ch=ch%13+1
        e.add_peer(peer,channel=0)
        ok=0
        total=0
        maximum=0
        for n in range(100):
            if stop(): return
            seq=str(n).encode()
            start=time.ticks_ms()
            e.send(peer,b'D16PING '+token+b' '+seq,False)
            while time.ticks_diff(time.ticks_ms(),start)<500:
                if stop(): return
                src,msg=e.recv(20)
                if src==peer and msg==b'D16ACK '+token+b' '+seq:
                    dt=time.ticks_diff(time.ticks_ms(),start)
                    ok+=1
                    total+=dt
                    maximum=max(maximum,dt)
                    break
            draw(['ESP-NOW TEST CH:'+str(ch),'Core2: '+macstr(peer),'ACK: '+str(ok)+'/'+str(n+1),'Perdidos: '+str(n+1-ok),'RTT med/max: '+str(total//max(1,ok))+'/'+str(maximum)+' ms','G0: salir'])
            time.sleep_ms(50)
        while not stop(): time.sleep_ms(30)
    except Exception as ex:
        draw(['ESP-NOW ERROR',str(ex)[:35],'G0: salir'])
        while not stop(): time.sleep_ms(30)
    finally:
        if e is not None: e.active(False)
        try:
            import cp_wifi_v08a
            cp_wifi_v08a.auto()
        except Exception as ex: print('WiFi restore:',ex)
if __name__=='__main__': ejecutar()
