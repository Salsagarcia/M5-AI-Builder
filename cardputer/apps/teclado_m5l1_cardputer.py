import M5,time,bluetooth,os,binascii,hashlib
from m5lib_textinput import read_text
try: import cryptolib as crypto
except ImportError: import ucryptolib as crypto
PATH='/flash/m5l1_peer.key'
def sha(x): return hashlib.sha256(x).digest()
def mac(k,m):
    k=k+bytes(64-len(k))
    return sha(bytes(x^92 for x in k)+sha(bytes(x^54 for x in k)+m))
def load():
    try:
        with open(PATH,'rb') as f: k=f.read()
        if len(k)==32: return k
    except OSError: pass
    return None
def draw(a,b='',c=''):
    M5.Lcd.fillScreen(0x102638); M5.Lcd.setTextSize(1); M5.Lcd.setTextColor(0xffffff,0x102638)
    for i,s in enumerate(('M5L1 V0.8.2',a,b,c,'G0 salir')):
        M5.Lcd.drawString(s[:36],4,5+i*24)
from hardware import MatrixKeyboard
def read_password(title,initial='',maxlen=64,allowed=None,validate=None):
    s=initial[:maxlen]; kb=MatrixKeyboard(); lcd=M5.Lcd; bg=0x102638
    try:
        while True:
            lcd.fillScreen(bg); lcd.setTextSize(1)
            lcd.setTextColor(0x54c9ff,bg); lcd.drawString(title[:36],4,4)
            lcd.setTextColor(0xffffff,bg)
            lcd.drawString('*'*min(len(s),30)+'_',4,35)
            lcd.drawString('%d/%d'%(len(s),maxlen),4,55)
            lcd.drawString('ENTER aceptar / DEL borrar',4,90)
            lcd.drawString('G0 cancelar',4,110)
            while True:
                M5.update(); kb.tick()
                if M5.BtnA.wasPressed(): return None
                if kb.is_pressed():
                    k=kb.get_key()
                    if not isinstance(k,int): continue
                    while kb.is_key_pressed(k):
                        M5.update(); kb.tick()
                        if M5.BtnA.wasPressed(): return None
                        while kb.is_pressed(): kb.get_key()
                        time.sleep_ms(5)
                    if k in (10,13):
                        if validate is None or validate(s): return s
                        lcd.drawString('Nombre no valido',4,72)
                        continue
                    if k in (8,127): s=s[:-1]; break
                    if 32<=k<=126 and len(s)<maxlen:
                        ch=chr(k)
                        if allowed is None or ch in allowed: s+=ch; break
                time.sleep_ms(20)
    finally: kb.deinit()

def menu_principal():
    lcd=M5.Lcd; bg=0x102638; kb=MatrixKeyboard()
    labels=('Enviar texto','Configurar clave','Borrar clave','Test de seguridad','Archivo de prueba F1','Password WiFi','Enviar archivo F2','Recibir archivo R2')
    sel=0; top=0
    try:
        while True:
            lcd.fillScreen(bg); lcd.setTextSize(1)
            lcd.setTextColor(0x54c9ff,bg); lcd.drawString('M5L1 V0.8.2',5,2)
            for i in range(top,min(top+5,len(labels))):
                y=20+(i-top)*19
                color=0x23618a if i==sel else bg
                lcd.fillRect(2,y,230,18,color)
                lcd.setTextColor(0xffffff,color)
                lcd.drawString(str(i+1)+'. '+labels[i],5,y+1)
            lcd.fillRect(235,20,3,95,0x354b5d)
            lcd.fillRect(235,20+36*top//3,3,59,0x54c9ff)
            lcd.setTextColor(0xffffff,bg)
            lcd.drawString(';/.: mover ENTER G0 %d/8'%(sel+1),3,119)
            while True:
                M5.update(); kb.tick()
                if M5.BtnA.wasPressed(): return None
                if kb.is_pressed():
                    k=kb.get_key()
                    if isinstance(k,int) and (k in (59,46,119,115,87,83,10,13) or 49<=k<=56):
                        while kb.is_key_pressed(k):
                            M5.update(); kb.tick()
                            if M5.BtnA.wasPressed(): return None
                            while kb.is_pressed(): kb.get_key()
                            time.sleep_ms(5)
                        if k in (10,13) or 49<=k<=56:
                            n=sel if k in (10,13) else k-49
                            if top<=n<top+5: y=20+(n-top)*19
                            else:
                                lcd.fillScreen(bg); y=58
                            lcd.fillRect(2,y,230,18,0x168447)
                            lcd.setTextColor(0xffffff,0x168447)
                            lcd.drawString(str(n+1)+'. '+labels[n],5,y+1)
                            time.sleep_ms(200)
                            return str(n+1)
                        sel=max(0,min(7,sel+(-1 if k in (59,119,87) else 1)))
                        if sel<top: top=sel
                        if sel>=top+5: top=sel-4
                        break
                time.sleep_ms(20)
    finally: kb.deinit()

def ejecutar():
    M5.begin()
    choice=menu_principal()
    if choice is None: return
    if choice=='3':
        if read_text('Borrar clave? S/N','N',1,'SNsn') in ('S','s'):
            try: os.remove(PATH)
            except OSError: pass
            if hasattr(os,'sync'): os.sync()
        return
    if choice=='2':
        h=read_text('Clave privada 64 hex (visible)','',64,'0123456789abcdefABCDEF',lambda s:len(s)==64)
        if h is None: return
        k=binascii.unhexlify(h)
        with open(PATH,'wb') as f: f.write(k)
        if hasattr(os,'sync'): os.sync()
        if load()!=k: raise ValueError('Clave no guardada')
    if choice=='7':
        root=read_text('Carpeta /flash o /sd','/flash',64)
        if root is None: return
        if root not in ('/flash','/sd','/flash/outbox','/sd/outbox'): return
        try:
            names=sorted(n for n in os.listdir(root) if not n.startswith('.') and n.endswith(('.txt','.csv','.json','.py','.bin')) and len(n)<=64)
        except OSError: names=[]
        if not names:
            draw('Sin archivos compatibles'); time.sleep_ms(2500); return
        for i,name in enumerate(names):
            if read_text(name[:36]+' S/N','N',1,'SNsn') in ('S','s'):
                source=root+'/'+name; break
        else: return
        total=os.stat(source)[6]
        if total>262144:
            draw('Maximo 256 KiB'); time.sleep_ms(2500); return
    key=load()
    if key is None:
        draw('Crear clave primero'); time.sleep_ms(2000); return
    if crypto.aes(bytes(16),1).encrypt(bytes(16))!=binascii.unhexlify('66e94bd4ef8a2c3b884cfa59ca342b2e'): raise ValueError('AES')
    b=bluetooth.BLE()
    u=bluetooth.UUID('8c7d1101-91a2-4c36-b205-63d44a3a5010')
    ur=bluetooth.UUID('8c7d1102-91a2-4c36-b205-63d44a3a5010')
    uw=bluetooth.UUID('8c7d1103-91a2-4c36-b205-63d44a3a5010')
    ua=bluetooth.UUID('8c7d1104-91a2-4c36-b205-63d44a3a5010')
    ah=None; ack=None
    state='scan'; target=None; conn=None; bounds=None; rh=None; wh=None; mtu=23; nonce=None; result=None; seq=0
    def irq(e,d):
        nonlocal state,target,conn,bounds,rh,wh,mtu,nonce,result,ah,ack
        if e==5 and state=='scan':
            at,addr,typ,rssi,adv=d
            raw=bytes(adv); i=0
            while i<len(raw):
                n=raw[i]
                if not n or i+n>=len(raw): break
                if raw[i+1] in (6,7) and bytes(u) in raw[i+2:i+n+1]:
                    target=(at,bytes(addr)); state='found'; break
                i+=n+1
        elif e==6 and state=='scan': state='not found'
        elif e==7: conn=d[0]; state='connected'
        elif e==8: conn=None; state='disconnected'
        elif e==9 and d[3]==u: bounds=(d[1],d[2])
        elif e==10: state='service done' if bounds and d[1]==0 else 'service error'
        elif e==11:
            if d[4]==ur: rh=d[2]
            elif d[4]==uw: wh=d[2]
            elif d[4]==ua: ah=d[2]
        elif e==12: state='chars done' if rh and wh and d[1]==0 else 'chars error'
        elif e==21: mtu=d[1]; state='mtu done'
        elif e==15 and d[1]==rh: nonce=bytes(d[2])
        elif e==15 and d[1]==ah: ack=bytes(d[2])
        elif e==16: state='read done' if d[2]==0 else 'read error'
        elif e==17: result=d[2]
    def wait(states,ms=8000):
        start=time.ticks_ms()
        while state not in states:
            M5.update()
            if M5.BtnA.wasPressed() or state=='disconnected' or time.ticks_diff(time.ticks_ms(),start)>ms: raise ValueError(state+' timeout/cancel')
            time.sleep_ms(20)
    try:
        b.active(True); b.irq(irq); b.config(bond=False,mitm=False,mtu=100)
        draw('Buscando Core2 M5L1'); b.gap_scan(6000,30000,30000)
        wait(('found','not found'))
        if state!='found': raise ValueError('Core2 no encontrado')
        b.gap_scan(None); state='connecting'; b.gap_connect(*target); wait(('connected',))
        state='service'; b.gattc_discover_services(conn); wait(('service done','service error'))
        if state!='service done': raise ValueError(state)
        state='chars'; b.gattc_discover_characteristics(conn,*bounds); wait(('chars done','chars error'))
        if state!='chars done': raise ValueError(state)
        state='mtu'; b.gattc_exchange_mtu(conn); wait(('mtu done',))
        if mtu<24: raise ValueError('MTU insuficiente')
        state='read'; b.gattc_read(conn,rh); wait(('read done','read error'))
        if state!='read done' or nonce is None or len(nonce)!=16: raise ValueError('Reto invalido')
        enc=mac(key,b'M5L1 enc'+nonce)[:16]; auth=mac(key,b'M5L1 mac'+nonce)
        ackkey=mac(key,b'M5L1 ack key'+nonce)
        def verify_ack(packet,domain=None):
            nonlocal state,ack
            if ah is None: raise ValueError('Actualizar Core2: falta ACK')
            expected=packet[:4]+mac(ackkey,(domain or (b'M5L1 password ack' if choice=='6' else b'M5L1 ack'))+nonce+packet)[:16]
            start=time.ticks_ms()
            while time.ticks_diff(time.ticks_ms(),start)<5000:
                ack=None; state='read'; b.gattc_read(conn,ah)
                wait(('read done','read error'),2000)
                if state=='read done' and ack==expected: return
                time.sleep_ms(100)
            raise ValueError('ACK no autenticado')
        def build(part, number):
            header=number.to_bytes(4,'big'); aes=crypto.aes(enc,1); ct=bytearray()
            for i in range(0,len(part),16):
                stream=aes.encrypt(header+(i//16).to_bytes(4,'big')+bytes(8))
                ct.extend(bytes(x^y for x,y in zip(part[i:i+16],stream)))
            ct=bytes(ct)
            return header+ct+mac(auth,b'M5L1 data'+nonce+header+ct)[:16]
        def send(packet):
            nonlocal result
            result=None; b.gattc_write(conn,wh,packet,1)
            start=time.ticks_ms()
            while result is None and conn is not None and time.ticks_diff(time.ticks_ms(),start)<5000:
                M5.update(); time.sleep_ms(20)
            if result!=0: raise ValueError('Escritura BLE fallida')
            time.sleep_ms(350)
        if choice=='8':
            if ah is None or mtu<72: raise ValueError('MTU minimo 72')
            root='/flash/inbox'
            try: os.mkdir(root)
            except OSError: pass
            tmp=root+'/.incoming'
            target=None; f=None; meta=bytearray(); count=0; total=None; digest=None
            def command(part,domain):
                nonlocal seq
                packet=build(part,seq); send(packet); verify_ack(packet,domain); seq+=1
            def pull():
                nonlocal seq,state,ack
                packet=build(b'\x01',seq); send(packet)
                header=packet[:4]
                start=time.ticks_ms()
                while time.ticks_diff(time.ticks_ms(),start)<5000:
                    ack=None; state='read'; b.gattc_read(conn,ah)
                    wait(('read done','read error'),2000)
                    if ack and len(ack)>=21 and ack[:4]==header:
                        ct=ack[4:-16]
                        if ack[-16:]==mac(mac(key,b'M5L1 reverse mac'+nonce),b'M5L1 reverse data'+nonce+header+ct)[:16]:
                            aes=crypto.aes(mac(key,b'M5L1 reverse enc'+nonce)[:16],1)
                            out=bytearray()
                            for i in range(0,len(ct),16):
                                pad=aes.encrypt(header+(i//16).to_bytes(4,'big')+bytes(8))
                                out.extend(bytes(x^y for x,y in zip(ct[i:i+16],pad)))
                            seq+=1; return bytes(out)
                    time.sleep_ms(100)
                raise ValueError('R2 autenticacion')
            try:
                command(b'\x00R2',b'M5L1 reverse ready')
                h=hashlib.sha256()
                while True:
                    M5.update()
                    if M5.BtnA.wasPressed(): raise ValueError('Cancelado')
                    part=pull(); k=part[0]; d=part[1:]
                    if k==4 and total is None and len(meta)+len(d)<=68: meta.extend(d)
                    elif k==5 and total is None and not d:
                        total=int.from_bytes(meta[:4],'big'); name=bytes(meta[4:]).decode()
                        if total>262144 or not name or name.startswith('.') or len(name)>64 or not all(c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-' for c in name): raise ValueError('Nombre/tamano')
                        if name in os.listdir(root): raise ValueError('Ya existe')
                        target=root+'/'+name; f=open(tmp,'wb')
                    elif k==1 and f is not None and digest is None and count+len(d)<=total:
                        if f.write(d)!=len(d): raise OSError('Disco')
                        h.update(d); count+=len(d); draw(name,str(count)+'/'+str(total)+' bytes')
                    elif k==2 and f is not None and count==total and len(d)==32 and digest is None: digest=d
                    elif k==3 and not d and f is not None and digest is not None:
                        f.close(); f=None
                        if h.digest()!=digest: raise ValueError('SHA')
                        os.rename(tmp,target)
                        if hasattr(os,'sync'): os.sync()
                        check=hashlib.sha256()
                        with open(target,'rb') as g:
                            while True:
                                block=g.read(1024)
                                if not block: break
                                check.update(block)
                        if check.digest()!=digest:
                            os.remove(target); raise ValueError('SHA flash')
                        command(b'\x02',b'M5L1 reverse stored')
                        draw('Guardado SHA256 OK',name,root); time.sleep_ms(5000); return
                    else: raise ValueError('Trama R2')
            finally:
                if f is not None: f.close()
                try: os.remove(tmp)
                except OSError: pass
        if choice=='7':
            if ah is None or mtu<26: raise ValueError('Core2/MTU incompatible')
            size=min(63,mtu-24)
            def transfer(part,final=False):
                nonlocal seq
                M5.update()
                if M5.BtnA.wasPressed(): raise ValueError('Cancelado')
                packet=build(part,seq)
                send(packet)
                verify_ack(packet,b'M5L1 file2 stored' if final else b'M5L1 file2 ack')
                seq+=1
            transfer(b'\x00F2')
            meta=total.to_bytes(4,'big')+name.encode()
            for off in range(0,len(meta),size): transfer(b'\x04'+meta[off:off+size])
            transfer(b'\x05')
            h=hashlib.sha256(); count=0
            start=time.ticks_ms()
            with open(source,'rb') as f:
                while True:
                    data=f.read(size)
                    if not data: break
                    transfer(b'\x01'+data); h.update(data); count+=len(data)
                    elapsed=max(1,time.ticks_diff(time.ticks_ms(),start))
                    draw(name,str(count)+'/'+str(total)+' bytes',str(count*1000//elapsed)+' B/s')
            if count!=total: raise ValueError('Archivo modificado')
            digest=h.digest()
            for off in range(0,32,size): transfer(b'\x02'+digest[off:off+size])
            transfer(b'\x03',True)
            draw('Guardado en Core2',name,'SHA256 OK')
            time.sleep_ms(5000)
            return
        if choice=='6':
            if ah is None or mtu<26: raise ValueError('Core2/MTU incompatible')
            def transfer(part):
                nonlocal seq
                packet=build(part,seq)
                send(packet)
                verify_ack(packet)
                seq+=1
            transfer(b'\x00P1')
            pwd=read_password('Password WiFi - ENTER envia')
            if pwd is None or conn is None: return
            raw=pwd.encode()
            size=min(63,mtu-24)
            for off in range(0,len(raw),size):
                transfer(b'\x01'+raw[off:off+size])
            transfer(b'\x02')
            pwd=None; raw=None
            draw('Password recibido','Confirmar B en Core2','No confirma conexion WiFi')
            time.sleep_ms(3500)
            return
        if choice=='5':
            if ah is None or mtu<26: raise ValueError('Core2/MTU incompatible')
            data=b'0123456789ABCDEF'*64
            digest=sha(data)
            size=min(63,mtu-24)
            def transfer(part):
                nonlocal seq
                packet=build(part,seq)
                send(packet)
                verify_ack(packet)
                seq+=1
            transfer(b'\x00F1')
            for off in range(0,len(data),size):
                transfer(b'\x01'+data[off:off+size])
                draw('Enviando archivo',str(min(off+size,1024))+'/1024 bytes')
            for off in range(0,32,size):
                transfer(b'\x02'+digest[off:off+size])
            transfer(b'\x03')
            draw('Archivo confirmado','1024/1024 - SHA256 OK','G0 para salir')
            while conn is not None:
                M5.update()
                if M5.BtnA.wasPressed(): break
                time.sleep_ms(50)
            return
        if choice=='4':
            first=build(b'A',0)
            second=build(b'B',1)
            third=build(b'C',2)
            bad_mac=second[:-1]+bytes([second[-1]^1])
            bad_ct=third[:4]+bytes([third[4]^1])+third[5:]
            for i,packet in enumerate((first,bad_mac,second,bad_ct,third)):
                draw('Diagnostico '+str(i+1)+'/6')
                send(packet)
            draw('Core2: ABC / 2 rechazos','ENTER para probar replay')
            if read_text('ENTER: tercer rechazo','',1) is None: return
            result=None
            b.gattc_write(conn,wh,first,1)
            start=time.ticks_ms()
            while conn is not None and time.ticks_diff(time.ticks_ms(),start)<6000:
                M5.update(); time.sleep_ms(50)
            if conn is not None: raise ValueError('No desconecta tras 3 rechazos')
            draw('Desconexion observada','Core2: ABC / 3 rechazos','Repetir opcion 1: enviar D')
            time.sleep_ms(5000)
            return
        if ah is None: raise ValueError('Actualizar Core2: falta ACK')
        while conn is not None:
            msg=read_text('Texto prueba - ENTER envia','',64)
            if msg is None or conn is None: break
            raw=msg.encode()
            size=min(64,mtu-23)
            for off in range(0,len(raw),size):
                packet=build(raw[off:off+size],seq)
                send(packet)
                verify_ack(packet)
                seq+=1
            draw('ACK autenticado','Bloques OK: '+str(seq),'Recepcion confirmada'); time.sleep_ms(1200)
    except Exception as ex:
        draw('Error',str(ex)); time.sleep_ms(3500)
    finally:
        try: b.gap_scan(None)
        except Exception: pass
        try:
            if conn is not None: b.gap_disconnect(conn)
        except Exception: pass
        b.active(False)
if __name__=='__main__': ejecutar()
