# Core2 WiFi manager, independent of signed application installer.
import M5, network, time, os, json
PATH='/flash/m5_ai_builder/wifi_v15.json'
BG=0x172333

def load():
    for p in (PATH,PATH+'.bak'):
        try:
            with open(p) as f: a=json.load(f)
            if isinstance(a,list) and all(isinstance(x,list) and len(x)==2 and all(isinstance(y,str) for y in x) for x in a): return a[:12]
        except Exception: pass
    return []

def save(a):
    with open(PATH+'.new','w') as f: json.dump(a[:12],f)
    try: os.remove(PATH+'.bak')
    except OSError: pass
    try: os.rename(PATH,PATH+'.bak')
    except OSError: pass
    os.rename(PATH+'.new',PATH)
    if hasattr(os,'sync'): os.sync()

def wlan():
    w=network.WLAN(network.STA_IF); w.active(True); return w

def connect(w,s,p):
    w.disconnect(); time.sleep_ms(250)
    try:
        w.connect(s,p) if p else w.connect(s)
        for i in range(60):
            if w.isconnected(): return True
            M5.update(); time.sleep_ms(250)
    except Exception: pass
    try: w.disconnect()
    except Exception: pass
    return False

def auto():
    w=wlan()
    if w.isconnected(): return True
    for s,p in load()[:3]:
        if connect(w,s,p): return True
    return False

def text(s,x,y):
    M5.Lcd.setTextSize(1); M5.Lcd.setTextColor(0xffffff,BG); M5.Lcd.drawString(str(s),x,y)

def screen(s):
    M5.Lcd.fillScreen(BG); text(s,8,8)

def button(s,x,y,w,h):
    M5.Lcd.fillRect(x,y,w,h,0x315875); text(s,x+3,y+8)

def touch():
    while True:
        M5.update()
        if not M5.Touch.getCount(): break
        time.sleep_ms(30)
    while True:
        M5.update()
        if M5.Touch.getCount():
            p=M5.Touch.getTouchPointRaw(0); x,y=p[0],p[1]
            while M5.Touch.getCount(): M5.update(); time.sleep_ms(30)
            return x,y
        time.sleep_ms(30)

def choose(title,items):
    page=0
    while True:
        screen(title)
        for i,s in enumerate(items[page*5:page*5+5]): button(s[:43],8,28+i*34,304,30)
        button('<',8,204,65,30); button('VOLVER',85,204,150,30); button('>',247,204,65,30)
        x,y=touch()
        if 204<=y<234:
            if x<75: page=max(0,page-1)
            elif x>245: page=min(max(0,(len(items)-1)//5),page+1)
            else: return None
        elif 28<=y<198 and 8<=x<312:
            i=page*5+(y-28)//34
            if i<len(items): return i

def keyboard(title,secret=True):
    pages=('abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ','0123456789!@#$%^&*()-_=+[]','{};:\'\",.<>/?\\|`~ ')
    value=''; page=0
    while True:
        screen(title); text(('*'*len(value) if secret else value)[-43:],8,25)
        chars=pages[page]
        for i,c in enumerate(chars): button(c if c!=' ' else 'SP',4+(i%10)*31,48+(i//10)*38,29,34)
        button('abc/ABC/123',4,166,110,30); button('BORRAR',118,166,94,30); button('ESPACIO',216,166,100,30)
        button('CANCELAR',4,204,150,30); button('OK',166,204,150,30)
        x,y=touch()
        if 48<=y<162 and 4<=x<314:
            i=((y-48)//38)*10+(x-4)//31
            if i<len(chars) and len(value)<64: value+=chars[i]
        elif 166<=y<196:
            if x<116: page=(page+1)%len(pages)
            elif x<214: value=value[:-1]
            elif len(value)<64: value+=' '
        elif 204<=y<234: return None if x<160 else value

def menu():
    w=wlan()
    while True:
        a=load(); status=w.ifconfig()[0] if w.isconnected() else 'Sin conexion'
        k=choose('WiFi: '+status,['Buscar redes','Red oculta / manual','Redes guardadas','Olvidar red guardada','Reconectar guardadas'])
        if k is None: return
        if k==3:
            i=choose('Olvidar red',[s for s,p in a])
            if i is not None and choose('Confirmar: '+a[i][0],['Cancelar','Olvidar'])==1: del a[i]; save(a)
            continue
        if k==4:
            screen('Reconectando...'); auto(); continue
        if k==2:
            i=choose('Redes guardadas',[s for s,p in a])
            if i is None: continue
            s,p=a[i]
        elif k==1:
            s=keyboard('Nombre SSID',False)
            if not s: continue
            p=keyboard('Password (vacio si abierta)')
        else:
            screen('Buscando redes...')
            try:
                rows={}
                for ssid,bssid,ch,rssi,auth,hidden in w.scan():
                    try: s=ssid.decode('utf-8')
                    except Exception: continue
                    if s and (s not in rows or rssi>rows[s][0]): rows[s]=(rssi,auth)
                names=sorted(rows,key=lambda s:rows[s][0],reverse=True)
            except Exception: choose('Error escaneo',[]); continue
            i=choose('Redes disponibles',[s[:29]+' '+str(rows[s][0])+'dBm' for s in names])
            if i is None: continue
            s=names[i]; p='' if rows[s][1]==0 else keyboard('Password: '+s[:28])
        if p is None: continue
        screen('Conectando: '+s[:35])
        if connect(w,s,p):
            save([[s,p]]+[v for v in a if v[0]!=s]); choose('Conectado: '+w.ifconfig()[0],[])
        else:
            screen('Fallo. Recuperando red guardada...'); auto(); choose('No se pudo conectar',[])

def remote_test():
    import espnow, binascii
    w=wlan()
    if not w.isconnected():
        choose('Conecta WiFi primero',[]); return
    e=None
    try:
        key=os.urandom(16)
        mac=binascii.hexlify(w.config('mac')).decode()
        ch=w.config('channel')
        e=espnow.ESPNow(); e.active(True)
        e.set_pmk(os.urandom(16))
        screen('RKB2 - SOLO TEXTO DE PRUEBA')
        text('MAC: '+mac,8,35)
        text('Canal: '+str(ch),8,55)
        text('Clave: '+binascii.hexlify(key).decode(),8,75)
        text('A: autorizar MAC del Cardputer',8,100)
        # Peer MAC is entered locally; no unencrypted discovery.
        peerhex=keyboard('MAC Cardputer (12 hex)',False)
        if peerhex is None: return
        peer=binascii.unhexlify(peerhex)
        if len(peer)!=6: raise ValueError('MAC invalida')
        e.add_peer(peer,lmk=key,channel=ch,encrypt=True)
        session=binascii.hexlify(os.urandom(8))
        last=-1; value=''; start=time.ticks_ms()
        while time.ticks_diff(time.ticks_ms(),start)<180000:
            M5.update()
            if M5.BtnA.wasPressed(): return
            screen('RKB2 PRUEBA - NO PASSWORD')
            text('MAC: '+mac+' CH:'+str(ch),8,30)
            text(binascii.hexlify(key).decode(),8,50)
            text('Texto: '+value[-36:],8,100)
            text('A: salir',8,200)
            src,msg=e.recv(100)
            if not msg or bytes(src)!=peer: continue
            if msg==b'RKB2 HELLO':
                e.send(peer,b'RKB2 OK '+session,True); continue
            parts=msg.split()
            if len(parts)!=4 or parts[0]!=b'K' or parts[1]!=session: continue
            try: seq=int(parts[2]); k=int(parts[3])
            except ValueError: continue
            if seq not in (last,last+1): continue
            if k not in (8,10,13,27,127) and not 32<=k<=126: continue
            if seq!=last:
                last=seq
                if k in (8,127): value=value[:-1]
                elif k in (10,13): value=''
                elif k==27: return
                elif len(value)<64: value+=chr(k)
            e.send(peer,b'ACK '+session+b' '+str(seq).encode(),True)
    except Exception as ex:
        choose('RKB2: '+str(ex)[:35],[])
    finally:
        if e is not None: e.active(False)

def crypto_report():
    import os
    rows=[]
    for name in ('espnow','cryptolib','hashlib','ssl','bluetooth','ucryptolib','cryptography','ecdsa','curve25519','mbedtls'):
        try:
            m=__import__(name)
            rows.append(name+': OK')
            for attr in ('ESPNow','AES','aes','sha256','SSLContext','BLE','X25519PrivateKey','x25519','ECDH'):
                if hasattr(m,attr): rows.append('  '+attr)
        except ImportError: rows.append(name+': NO')
        except Exception: rows.append(name+': ERROR')
    try:
        rows.append('urandom: '+('OK' if len(os.urandom(32))==32 else 'ERROR'))
    except Exception: rows.append('urandom: ERROR')
    return rows

def crypto_menu():
    choose('Diagnostico criptografia',crypto_report())
