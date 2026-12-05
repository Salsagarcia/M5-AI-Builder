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

# Cooperative reconnection: only serviced by Builder home screen.
_auto_enabled=True
_retry_at=None
_attempt_at=None
_candidates=[]
_candidate=0

def reset_auto(enabled=True):
    global _auto_enabled,_retry_at,_attempt_at,_candidates,_candidate
    _auto_enabled=enabled; _retry_at=None; _attempt_at=None
    _candidates=[]; _candidate=0

def auto_tick():
    global _retry_at,_attempt_at,_candidates,_candidate
    if not _auto_enabled: return False
    now=time.ticks_ms()
    w=wlan()
    if w.isconnected():
        _attempt_at=None; _retry_at=None; _candidates=[]; _candidate=0
        return True
    if _attempt_at is not None:
        if time.ticks_diff(now,_attempt_at)<12000: return False
        w.disconnect(); _attempt_at=None
        _retry_at=time.ticks_add(now,500)
        return False
    if _retry_at is not None and time.ticks_diff(now,_retry_at)<0: return False
    if not _candidates:
        _candidates=load(); _candidate=0
    if _candidate>=len(_candidates):
        _candidates=[]; _candidate=0
        _retry_at=time.ticks_add(now,30000)
        return False
    s,p=_candidates[_candidate]; _candidate+=1
    try:
        w.disconnect()
        w.connect(s,p) if p else w.connect(s)
        _attempt_at=now
    except Exception:
        _retry_at=time.ticks_add(now,500)
    return False

def auto():
    reset_auto()
    return auto_tick()

def text(s,x,y):
    M5.Lcd.setTextSize(1); M5.Lcd.setTextColor(0xffffff,BG); M5.Lcd.drawString(str(s),x,y)

def screen(s):
    M5.Lcd.fillScreen(BG); text(s,8,8)

def button(s,x,y,w,h,color=0x315875):
    M5.Lcd.fillRect(x,y,w,h,color)
    M5.Lcd.setTextSize(1); M5.Lcd.setTextColor(0xffffff,color); M5.Lcd.drawString(str(s),x+3,y+8)

def flash_button(s,x,y,w,h):
    button(s,x,y,w,h,0x168447); time.sleep_ms(200)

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
            if 8<=x<73:
                flash_button('<',8,204,65,30); page=max(0,page-1)
            elif 247<=x<312:
                flash_button('>',247,204,65,30); page=min(max(0,(len(items)-1)//5),page+1)
            elif 85<=x<235:
                flash_button('VOLVER',85,204,150,30); return None
        elif 28<=y<198 and 8<=x<312 and (y-28)%34<30:
            i=page*5+(y-28)//34
            if i<len(items):
                flash_button(items[i][:43],8,28+(i%5)*34,304,30); return i

def keyboard(title,secret=True):
    pages=('abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ','0123456789!@#$%^&*()-_=+[]','{};:\'\",.<>/?\\|`~ ')
    value=''; page=0; reveal=False
    limit=64 if secret else 32
    while True:
        screen(title[:42])
        text((value if not secret or reveal else '*'*len(value))[-35:],8,25)
        text(str(len(value))+'/'+str(limit),270,25)
        chars=pages[page]
        for i,c in enumerate(chars): button(c if c!=' ' else 'SP',4+(i%10)*31,48+(i//10)*38,29,34)
        button(('abc','ABC','123','SYM')[(page+1)%4],4,166,65,30)
        button('BORRAR',73,166,78,30)
        button('ESPACIO',155,166,78,30)
        if secret: button('OCULTAR' if reveal else 'VER',237,166,79,30)
        button('CANCELAR',4,204,150,30); button('OK',166,204,150,30)
        x,y=touch()
        for label,bx,by,bw,bh in [(c if c!=' ' else 'SP',4+j%10*31,48+j//10*38,29,34) for j,c in enumerate(chars)]+[(('abc','ABC','123','SYM')[(page+1)%4],4,166,65,30),('BORRAR',73,166,78,30),('ESPACIO',155,166,78,30)]+([('OCULTAR' if reveal else 'VER',237,166,79,30)] if secret else [])+[('CANCELAR',4,204,150,30),('OK',166,204,150,30)]:
            if bx<=x<bx+bw and by<=y<by+bh:
                flash_button(label,bx,by,bw,bh); break
        else: continue
        if 48<=y<162 and 4<=x<314:
            i=((y-48)//38)*10+(x-4)//31
            if i<len(chars) and len(value)<limit: value+=chars[i]
        elif 166<=y<196:
            if x<70: page=(page+1)%len(pages)
            elif x<153: value=value[:-1]
            elif x<235 and len(value)<limit: value+=' '
            elif x>=237 and secret: reveal=not reveal
        elif 204<=y<234:
            screen('WiFi')
            return None if x<160 else value

def wifi_password(title):
    method=choose('Entrada password',['Teclado tactil','Cardputer M5L1'])
    if method==0: return keyboard(title)
    if method==1: return ble_psk_test(True)
    return None

def menu():
    reset_auto()
    w=wlan()
    while True:
        a=load(); status=w.ifconfig()[0] if w.isconnected() else 'Sin conexion'
        k=choose('WiFi: '+status,['Buscar redes','Red oculta / manual','Redes guardadas','Olvidar red guardada','Reconectar guardadas','Estado WiFi','Desconectar WiFi','Prioridad redes','Comprobar GitHub'])
        if k is None: return
        if k==8:
            if not w.isconnected(): choose('Sin conexion WiFi',[]); continue
            screen('Comprobando GitHub...')
            response=None
            try:
                import requests
                response=requests.get('https://raw.githubusercontent.com/Salsagarcia/M5-AI-Builder/main/core2/builder/releases/latest/manifest.json',timeout=5)
                ok=response.status_code==200
                choose('GitHub accesible' if ok else 'GitHub no disponible',[])
            except Exception: choose('No se pudo verificar GitHub',[])
            finally:
                if response is not None: response.close()
            continue
        if k==7:
            i=choose('Elegir red prioritaria',[s for s,p in a])
            if i is not None:
                a.insert(0,a.pop(i)); save(a); reset_auto()
            continue
        if k==5:
            if w.isconnected():
                try: name=w.config('essid')
                except Exception: name='Red conectada'
                choose('Estado WiFi',[str(name)[:40],'IP: '+w.ifconfig()[0]])
            else: choose('Sin conexion',[])
            continue
        if k==6:
            reset_auto(False); w.disconnect(); w.active(False); return
        if k==3:
            i=choose('Olvidar red',[s for s,p in a])
            if i is not None and choose('Confirmar: '+a[i][0],['Cancelar','Olvidar'])==1: del a[i]; save(a)
            continue
        if k==4:
            reset_auto(); w.disconnect(); return
        if k==2:
            i=choose('Redes guardadas',[s for s,p in a])
            if i is None: continue
            s,p=a[i]
            action=choose(s[:40],['Conectar','Cambiar password'])
            if action is None: continue
            if action==1: p=wifi_password('Password WiFi')
        elif k==1:
            s=keyboard('Nombre SSID',False)
            if not s: continue
            p=wifi_password('Password (vacio si abierta)')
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
            s=names[i]
            saved=next((v[1] for v in a if v[0]==s),None)
            if rows[s][1]==0: p=''
            elif saved is not None:
                action=choose(s[:40],['Usar password guardado','Introducir otro password'])
                if action is None: continue
                p=saved if action==0 else wifi_password('Password WiFi')
            else: p=wifi_password('Password WiFi')
        if p is None: continue
        screen('Conectando: '+s[:35])
        if connect(w,s,p):
            save([[s,p]]+[v for v in a if v[0]!=s]); reset_auto(); choose('Conectado: '+w.ifconfig()[0],[])
        else:
            reset_auto(); choose('Fallo. Reintento al salir',[])


# BLE bonding store; only native authenticated LE Secure Connections accepted.
def bond_store(path):
    import json,binascii,os
    secrets={}
    stats={'loaded':0,'saved':0,'get':0,'hit':0,'error':'','pending':False,'generation':0,'types':'-','ops':[],'security':'-','reason':'-'}
    def read(p):
        with open(p) as f: obj=json.load(f)
        gen,rows=(obj['generation'],obj['keys']) if isinstance(obj,dict) else (0,obj)
        return gen,{(t,binascii.unhexlify(k)):binascii.unhexlify(v) for t,k,v in rows}
    for p in (path,path+'.0',path+'.1'):
        try:
            gen,rows=read(p)
            if gen>=stats['generation']:
                secrets=rows; stats['generation']=gen
        except OSError: pass
        except Exception: stats['error']='Lectura invalida'
    def types():
        counts={}
        for t,k in secrets: counts[t]=counts.get(t,0)+1
        stats['types']=','.join('%s:%s'%(t,counts[t]) for t in sorted(counts)) or '-'
    def log(op):
        stats['ops'].append(op)
        if len(stats['ops'])>5: stats['ops'].pop(0)
    stats['loaded']=len(secrets)
    types()
    def save():
        gen=stats['generation']+1
        p=path+'.'+str(gen%2)
        with open(p,'w') as f:
            json.dump({'generation':gen,'keys':[[t,binascii.hexlify(k).decode(),binascii.hexlify(v).decode()] for (t,k),v in secrets.items()]},f)
        if hasattr(os,'sync'): os.sync()
        g,rows=read(p)
        if g!=gen or rows!=secrets: raise ValueError('Verificacion')
        stats['generation']=gen; stats['saved']+=1
    def event(e,d):
        try:
            if e==29:
                t,index,key=d
                stats['get']+=1
                if key is None:
                    rows=[v for (typ,k),v in secrets.items() if typ==t]
                    v=rows[index] if 0<=index<len(rows) else None
                else: v=secrets.get((t,bytes(key)))
                if v is not None: stats['hit']+=1
                log('G%d%s'%(t,'+' if v is not None else '-'))
                return v
            if e==30:
                t,k,v=d; k=(t,bytes(k))
                old=secrets.get(k)
                if v is None:
                    if k not in secrets: return False
                    del secrets[k]
                else: secrets[k]=bytes(v)
                try:
                    stats['pending']=True; types(); log('S%d%s'%(t,'-' if v is None else '+')); return True
                except Exception:
                    if old is None: secrets.pop(k,None)
                    else: secrets[k]=old
                    log('S%d!'%t)
                    raise
        except Exception as ex:
            stats['error']='Claves: '+str(ex)[:24]
            return False if e==30 else None
    def flush():
        if not stats['pending']: return True
        try:
            stats['pending']=False
            save()
            return True
        except Exception as ex:
            stats['pending']=True; stats['error']='Disco: '+str(ex)[:23]
            return False
    return event,stats,flush

def ble_apply_text(value, payload, limit=64):
    # ASCII text and existing keyboard control bytes.
    for k in payload:
        if k in (8,127): value=value[:-1]
        elif k in (10,13): value=''
        elif 32<=k<=126 and len(value)<limit: value+=chr(k)
    return value

def ble_keyboard_test():
    import bluetooth
    b=bluetooth.BLE()
    conn=None; queue=[]; value=''; dirty=True; secure=False; code=None; reject=False; start_pair=False
    path='/flash/m5_ai_builder/ble_bonds.json'
    choice=choose('Teclado BLE seguro',['Conectar','Olvidar emparejamientos'])
    if choice is None: return
    if choice==1:
        if choose('Borrar claves BLE?',['Cancelar','Borrar'])==1:
            for p in (path,path+'.0',path+'.1',path+'.new'):
                try: os.remove(p)
                except OSError: pass
            if hasattr(os,'sync'): os.sync()
        return
    store,stats,flush=bond_store(path)
    uuid=bluetooth.UUID('8c7d1001-91a2-4c36-b205-63d44a3a5010')
    char=bluetooth.UUID('8c7d1002-91a2-4c36-b205-63d44a3a5010')
    adv=b'\x02\x01\x06'+bytes((17,7))+bytes(uuid)
    try:
        events=[]; handle=None; early=True; identity='?'; pair_at=0; connected_at=0
        def irq(event,data):
            nonlocal conn,dirty,secure,code,reject,start_pair,pair_at,connected_at
            if event in (1,2,28,29,30,31):
                events.append(event)
                if len(events)>12: events.pop(0)
                dirty=True
            if event in (29,30):
                result=store(event,data); dirty=True
                if event==30 and not result and stats['error']: reject=True
                return result
            if event==31 and data[0]==conn:
                if data[1]==4: code=data[2]; dirty=True
                else: reject=True; stats['reason']='Accion PIN %d'%data[1]
            if event==28:
                stats['security']='E%d A%d B%d K%d'%(data[1],data[2],data[3],data[4])
                dirty=True
                if data[0]==conn:
                    secure=bool(data[1] and data[2] and data[3] and data[4]>=16)
                    if not secure: stats['reason']='Esperando seguridad'
                    else: start_pair=False; stats['reason']='OK'
                else: stats['reason']='Evento sin conexion'
            if event==1:
                reject=False; conn=data[0]; secure=False; code=None; dirty=True; start_pair=True; pair_at=time.ticks_ms(); connected_at=pair_at
            elif event==2:
                reject=False; conn=None; secure=False; code=None; queue.clear(); dirty=True; start_pair=False
            elif event==3 and secure and data[0]==conn and data[1]==handle:
                v=b.gatts_read(handle)
                if 0<len(v)<=128 and len(queue)<8: queue.append(bytes(v))
        try: b.irq(irq)
        except Exception: early=False
        b.active(True)
        b.irq(irq)
        try:
            b.config(addr_mode=0)
            import binascii
            identity=binascii.hexlify(b.config('mac')[1]).decode()
        except Exception: identity='No disponible'
        b.config(bond=True,mitm=True,le_secure=True,io=1)
        b.config(gap_name='M5-Core2')
        ((handle,),)=b.gatts_register_services(((uuid,((char,bluetooth.FLAG_WRITE | 0x2000),)),))
        b.gatts_set_buffer(handle,128,False)
        b.gap_advertise(100000,adv_data=adv,resp_data=b'\x09\x09M5-Core2')
        previous=False
        while True:
            M5.update()
            if M5.BtnA.wasPressed(): break
            if start_pair and conn is not None and time.ticks_diff(time.ticks_ms(),pair_at)>=6000 and code is None:
                start_pair=False
                try: b.gap_pair(conn)
                except Exception as ex:
                    stats['error']='Pair: '+str(ex)[:22]; dirty=True
            if stats['pending']:
                if not flush(): reject=True; secure=False
                dirty=True
            if conn is not None and not secure and time.ticks_diff(time.ticks_ms(),connected_at)>45000:
                stats['reason']='Tiempo seguridad'; reject=True; dirty=True
            if reject and conn is not None:
                reject=False; b.gap_disconnect(conn)
            if code is not None and conn is not None:
                if M5.BtnB.wasPressed(): b.gap_passkey(conn,4,1); code=None; dirty=True
                elif M5.BtnC.wasPressed(): b.gap_passkey(conn,4,0); code=None; dirty=True
            if conn is None and not previous:
                b.gap_advertise(100000,adv_data=adv,resp_data=b'\x09\x09M5-Core2'); previous=True
            elif conn is not None: previous=False
            while queue:
                value=ble_apply_text(value,queue.pop(0))
                dirty=True
            if dirty:
                screen('BLE SEGURO - PRUEBA')
                text('Autenticado' if secure else ('Emparejando...' if conn is not None else 'Esperando teclado BLE...'),8,40)
                if code is not None: text('%06d B: aceptar C: rechazar'%code,8,85)
                text('NO introducir passwords',8,60)
                text(value[:40],8,100); text(value[40:],8,115)
                text('C%d S%d G%d H%d'%(stats['loaded'],stats['saved'],stats['get'],stats['hit']),8,130)
                text('Tipos: '+stats['types'],8,145)
                text(' '.join(stats['ops']),8,160)
                text(stats['security']+' '+stats['reason'],8,175)
                text(stats['error'] or ('IRQ '+('pre' if early else 'post')+' '+identity),8,190)
                text('E: '+','.join(str(e) for e in events[-8:]),8,205)
                text('A: salir',8,225)
                dirty=False
            time.sleep_ms(30)
    except Exception as ex:
        choose('BLE: '+str(ex)[:36],[])
    finally:
        try:
            b.gap_advertise(None)
            if conn is not None: b.gap_disconnect(conn)
        except Exception: pass
        b.active(False)
        flush()


# Experimental application-layer PSK channel. No native BLE bonding.
# Protocol M5L1: fresh 16-byte challenge, AES-CTR + HMAC-SHA256 (encrypt then MAC).
def ble_psk_test(password_mode=False, source=None):
    import bluetooth, binascii, hashlib
    try: import cryptolib as crypto
    except ImportError: import ucryptolib as crypto
    path='/flash/m5_ai_builder/ble_psk_v1.bin'
    def sha(x): return hashlib.sha256(x).digest()
    def mac(k,m):
        k=k+bytes(64-len(k))
        return sha(bytes(x^92 for x in k)+sha(bytes(x^54 for x in k)+m))
    def equal(a,b):
        if len(a)!=len(b): return False
        d=0
        for x,y in zip(a,b): d|=x^y
        return d==0
    def loadkey():
        try:
            with open(path,'rb') as f: k=f.read()
            if len(k)==32: return k
        except OSError: pass
        return None
    choice=0 if password_mode or source else choose('BLE propio - experimental',['Conectar','Crear nueva clave','Borrar clave'])
    if choice is None: return
    if choice==2:
        if choose('Revocar clave?',['Cancelar','Borrar'])==1:
            try: os.remove(path)
            except OSError: pass
            if hasattr(os,'sync'): os.sync()
        return
    key=loadkey()
    if choice==1:
        if choose('Sustituir clave anterior?',['Cancelar','Crear'])!=1: return
        key=os.urandom(32)
        with open(path,'wb') as f: f.write(key)
        if hasattr(os,'sync'): os.sync()
        if loadkey()!=key: raise ValueError('Clave no guardada')
        h=binascii.hexlify(key).decode()
        screen('CLAVE PRIVADA - NO COMPARTIR')
        for i in range(4): text(h[i*16:(i+1)*16],8,45+25*i)
        text('Anotar en privado. Tocar para salir.',8,180)
        touch()
        return
    if key is None:
        choose('Crear clave primero',[]); return
    # Verify required crypto primitive before opening radio.
    if crypto.aes(bytes(16),1).encrypt(bytes(16))!=binascii.unhexlify('66e94bd4ef8a2c3b884cfa59ca342b2e'):
        raise ValueError('AES self-test')
    b=bluetooth.BLE()
    service=bluetooth.UUID('8c7d1101-91a2-4c36-b205-63d44a3a5010')
    readid=bluetooth.UUID('8c7d1102-91a2-4c36-b205-63d44a3a5010')
    writeid=bluetooth.UUID('8c7d1103-91a2-4c36-b205-63d44a3a5010')
    ackid=bluetooth.UUID('8c7d1104-91a2-4c36-b205-63d44a3a5010')
    adv=b'\x02\x01\x06'+bytes((17,7))+bytes(service)
    conn=None; queue=[]; challenge=None; seq=0; value=''; status='Esperando cliente M5L1'; dirty=True
    rh=None; wh=None; failures=0; restart=True
    filedata=None; filehash=None; filemode=False
    secret=bytearray(); started=False; received=False; confirmed=False
    dest='/flash/m5_ai_builder/prueba_m5l1.txt'
    real=False; rf=None; meta=bytearray(); digest=bytearray(); total=0; count=0; target=None
    inbox='/flash/m5_ai_builder/inbox'
    tmp=inbox+'/.incoming'
    def cleanup():
        nonlocal rf,real
        if rf is not None:
            rf.close(); rf=None
        if real:
            try: os.remove(tmp)
            except OSError: pass
        real=False
    def real_file(plain):
        nonlocal real,rf,meta,digest,total,count,target,value
        if plain==b'\x00F2':
            cleanup()
            try: os.mkdir(inbox)
            except OSError: pass
            real=True; meta=bytearray(); digest=bytearray(); count=0; target=None
            value='Esperando nombre y tamano'; return
        k=plain[0]; data=plain[1:]
        if k==4 and target is None and len(meta)+len(data)<=68:
            meta.extend(data)
        elif k==5 and not data and target is None:
            total=int.from_bytes(meta[:4],'big')
            name=bytes(meta[4:]).decode()
            if not name or name.startswith('.') or len(name)>64 or not all(c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-' for c in name) or total>262144: raise ValueError('Nombre/tamano')
            target=inbox+'/'+name
            if name in os.listdir(inbox): raise ValueError('Ya existe')
            rf=open(tmp,'wb')
        elif k==1 and rf is not None and not digest and count+len(data)<=total:
            if rf.write(data)!=len(data): raise ValueError('Disco')
            count+=len(data); value='%d/%d bytes'%(count,total)
        elif k==2 and rf is not None and count==total and len(digest)+len(data)<=32:
            digest.extend(data)
        elif k==3 and not data and rf is not None and count==total and len(digest)==32:
            rf.close(); rf=None
            h=hashlib.sha256()
            with open(tmp,'rb') as f:
                while True:
                    block=f.read(1024)
                    if not block: break
                    h.update(block)
            if not equal(h.digest(),digest): raise ValueError('SHA')
            os.rename(tmp,target)
            if hasattr(os,'sync'): os.sync()
            h=hashlib.sha256()
            with open(target,'rb') as f:
                while True:
                    block=f.read(1024)
                    if not block: break
                    h.update(block)
            if not equal(h.digest(),digest): raise ValueError('Lectura final')
            value='Guardado SHA256 OK: '+target.split('/')[-1]; real=False
        else: raise ValueError('Trama F2')
    def outbound():
        name=source.rsplit('/',1)[-1]
        size=os.stat(source)[6]
        if size>262144 or not name or name.startswith('.') or len(name)>64 or not all(c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-' for c in name): raise ValueError('Nombre/tamano')
        m=size.to_bytes(4,'big')+name.encode()
        for i in range(0,len(m),48): yield b'\x04'+m[i:i+48]
        yield b'\x05'
        h=hashlib.sha256(); count=0
        with open(source,'rb') as f:
            while True:
                d=f.read(48)
                if not d: break
                count+=len(d); h.update(d)
                yield b'\x01'+d
        if count!=size: raise ValueError('Tamano cambiado')
        yield b'\x02'+h.digest()
        yield b'\x03'
    stream=None; sent_end=False; stored=False
    def reverse_packet(part,n,header):
        aes=crypto.aes(mac(key,b'M5L1 reverse enc'+n)[:16],1)
        ct=bytearray()
        for i in range(0,len(part),16):
            pad=aes.encrypt(header+(i//16).to_bytes(4,'big')+bytes(8))
            ct.extend(bytes(x^y for x,y in zip(part[i:i+16],pad)))
        ct=bytes(ct)
        return header+ct+mac(mac(key,b'M5L1 reverse mac'+n),b'M5L1 reverse data'+n+header+ct)[:16]
    def apply_file(plain):
        nonlocal filedata,filehash,filemode,value
        if plain==b'\x00F1':
            filedata=bytearray(); filehash=bytearray(); filemode=True; value='Archivo: 0/1024'; return
        if not filemode: raise ValueError('Sin inicio')
        kind=plain[0]; data=plain[1:]
        if kind==1 and len(filedata)+len(data)<=1024 and not filehash:
            filedata.extend(data); value='Archivo: %d/1024'%len(filedata)
        elif kind==2 and len(filedata)==1024 and len(filehash)+len(data)<=32:
            filehash.extend(data)
        elif kind==3 and not data and len(filedata)==1024 and len(filehash)==32:
            if not equal(sha(filedata),filehash): raise ValueError('SHA incorrecto')
            tmp=dest+'.tmp'
            with open(tmp,'wb') as f: f.write(filedata)
            with open(tmp,'rb') as f: check=f.read()
            if not equal(sha(check),filehash): raise ValueError('Lectura incorrecta')
            os.rename(tmp,dest)
            if hasattr(os,'sync'): os.sync()
            with open(dest,'rb') as f: check=f.read()
            if not equal(sha(check),filehash): raise ValueError('Archivo incorrecto')
            value='1024/1024 bytes - SHA256 OK'; filemode=False; filedata=None; filehash=None
        else: raise ValueError('Bloque invalido')
    def irq(e,d):
        nonlocal conn,challenge,seq,dirty,status,failures,restart,value,filedata,filehash,filemode,started,received
        if e==1 or (e==2 and not received):
            secret[:]=b''; started=False; received=False
        if e==1:
            filedata=None; filehash=None; filemode=False
            conn=d[0]; challenge=None; seq=0; failures=0; queue.clear(); value=''; dirty=True
        elif e==2:
            conn=None; challenge=None; queue.clear(); restart=True; dirty=True; status='Esperando cliente M5L1'
        elif e==3 and d[0]==conn and d[1]==wh and challenge is not None:
            v=b.gatts_read(wh)
            if 21<=len(v)<=84 and len(queue)<4: queue.append(bytes(v))
    try:
        b.active(True); b.irq(irq)
        b.config(bond=False,mitm=False,le_secure=True,gap_name='M5-Core2-L')
        ((rh,wh,ah),)=b.gatts_register_services(((service,((readid,bluetooth.FLAG_READ),(writeid,bluetooth.FLAG_WRITE),(ackid,bluetooth.FLAG_READ))),))
        b.gatts_set_buffer(wh,84,False)
        b.gatts_set_buffer(ah,84 if source else 20,False)
        while True:
            M5.update()
            if M5.BtnA.wasPressed(): break
            if password_mode and received:
                if M5.BtnB.wasPressed():
                    confirmed=True; break
                if M5.BtnC.wasPressed(): break
            if conn is None and restart:
                cleanup()
                if stream is not None: stream.close(); stream=None
                sent_end=False
                if stored: break
                restart=False
                b.gatts_write(rh,b'')
                b.gatts_write(ah,b'')
                b.gap_advertise(100000,adv_data=adv)
            if conn is not None and challenge is None:
                b.gatts_write(ah,b'')
                challenge=os.urandom(16)
                b.gatts_write(rh,challenge)
                status='Reto listo - esperando mensaje'; dirty=True
            while queue and conn is not None:
                packet=queue.pop(0)
                n=challenge
                if n is None: break
                header=packet[:4]; ct=packet[4:-16]; tag=packet[-16:]
                enc=mac(key,b'M5L1 enc'+n)[:16]
                auth=mac(key,b'M5L1 mac'+n)
                if int.from_bytes(header,'big')!=seq or not equal(tag,mac(auth,b'M5L1 data'+n+header+ct)[:16]):
                    failures+=1; status='Mensaje rechazado'; dirty=True
                    if failures>=3: b.gap_disconnect(conn); break
                    continue
                aes=crypto.aes(enc,1)
                plain=bytearray()
                for i in range(0,len(ct),16):
                    stream=aes.encrypt(header+(i//16).to_bytes(4,'big')+bytes(8))
                    plain.extend(bytes(x^y for x,y in zip(ct[i:i+16],stream)))
                if conn is None or challenge!=n: break
                domain=b'M5L1 ack'
                try:
                    if source:
                        if plain==b'\x00R2' and stream is None:
                            stream=outbound(); domain=b'M5L1 reverse ready'
                        elif plain==b'\x01' and stream is not None and not sent_end:
                            part=next(stream); sent_end=part==b'\x03'
                            b.gatts_write(ah,reverse_packet(part,n,header)); seq+=1
                            value='Enviando archivo'; dirty=True; continue
                        elif plain==b'\x02' and sent_end:
                            stored=True; domain=b'M5L1 reverse stored'; value='Cardputer SHA256 OK'
                        else: raise ValueError('Protocolo R2')
                    elif password_mode:
                        if received: raise ValueError('Fin')
                        if plain==b'\x00P1' and not started:
                            started=True
                        elif started and plain[0]==1 and len(secret)+len(plain)-1<=64 and all(32<=c<=126 for c in plain[1:]):
                            secret.extend(plain[1:])
                        elif started and plain==b'\x02': received=True
                        else: raise ValueError('Protocolo')
                    elif plain==b'\x00P1': raise ValueError('Modo incorrecto')
                    elif real or plain==b'\x00F2':
                        domain=b'M5L1 file2 stored' if plain==b'\x03' else b'M5L1 file2 ack'
                        real_file(bytes(plain))
                    elif filemode or plain==b'\x00F1': apply_file(bytes(plain))
                    else: value=ble_apply_text(value,plain)
                except Exception as ex:
                    value='Error de protocolo' if password_mode else 'Archivo ERROR: '+str(ex); dirty=True
                    cleanup()
                    filemode=False; filedata=None; filehash=None
                    b.gap_disconnect(conn); break
                seq+=1
                ackkey=mac(key,b'M5L1 ack key'+n)
                ack=header+mac(ackkey,(b'M5L1 password ack' if password_mode else domain)+n+packet)[:16]
                b.gatts_write(ah,ack)
                status='M5L1 autenticado: %d'%seq; dirty=True
            if dirty:
                if password_mode:
                    screen('PASSWORD WIFI - M5L1')
                    text('Recibido: %d caracteres'%len(secret) if received else 'Esperando Cardputer opcion 6',8,65)
                    text('B: aceptar / C: cancelar' if received else 'A: cancelar',8,125)
                    dirty=False
                    continue
                screen('ENVIAR ARCHIVO - OPCION 8' if source else 'BLE PROPIO M5L1 - PRUEBA')
                text(status,8,40); text('NO introducir passwords',8,65)
                text(value[:40],8,100); text(value[40:],8,125)
                text('Rechazos: %d'%failures,8,165); text('A: salir',8,210)
                dirty=False
            time.sleep_ms(30)
    finally:
        try:
            b.gap_advertise(None)
            if conn is not None: b.gap_disconnect(conn)
        except Exception: pass
        b.active(False)
        cleanup()
        if stream is not None: stream.close()
        if password_mode and not confirmed: secret[:]=b''
    if password_mode and confirmed:
        result=secret.decode(); secret[:]=b''; return result
