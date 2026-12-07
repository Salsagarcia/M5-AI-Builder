# M5 File Server V0.3 - temporary read-only LAN HTTP
import M5,os,time,socket,network,binascii
ROOT='/flash/m5_ai_builder/inbox'
def safe(n):
    return 0<len(n)<=64 and not n.startswith('.') and all(c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-' for c in n) and not any(k in n.lower() for k in ('password','secret','credential','psk','wifi','key'))
def send(c,b):
    while b:
        n=c.send(b)
        if not n: raise OSError('Conexion cerrada')
        b=b[n:]
def reply(c,status,body):
    send(c,('HTTP/1.1 '+status+'\r\nContent-Type: text/html; charset=utf-8\r\nCache-Control: no-store\r\nConnection: close\r\nContent-Length: '+str(len(body))+'\r\n\r\n').encode())
    send(c,body)
def ejecutar():
    import wifi_v15 as ui
    w=network.WLAN(network.STA_IF)
    if not w.isconnected():
        ui.choose('Sin WiFi',['Conectar primero','Volver']); return True
    if ui.choose('HTTP local sin cifrar',['Cancelar','Iniciar 10 minutos'])!=1: return True
    token=binascii.hexlify(os.urandom(8)).decode()
    ip=w.ifconfig()[0]
    srv=socket.socket()
    try:
        srv.bind(('0.0.0.0',8080)); srv.listen(1); srv.settimeout(0.25)
        ui.screen('M5 FILE SERVER V0.3')
        ui.text('Safari: http://'+ip+':8080',8,40)
        ui.text('/'+token+'/',8,65)
        ui.text('Unir ambas lineas en Safari',8,90)
        ui.text('Caduca en 10 minutos',8,120)
        ui.button('DETENER',8,190,304,40)
        start=time.ticks_ms()
        count=0
        ui.text('Conexiones: 0',8,145)
        while M5.Touch.getCount():
            M5.update(); time.sleep_ms(30)
        while time.ticks_diff(time.ticks_ms(),start)<600000:
            M5.update()
            if M5.Touch.getCount():
                pt=M5.Touch.getTouchPointRaw(0)
                if 8<=pt[0]<312 and 190<=pt[1]<230: break
            try: c,addr=srv.accept()
            except OSError: continue
            count+=1
            M5.Lcd.fillRect(8,145,304,35,0x172333)
            ui.text('Conexiones: '+str(count),8,145)
            try:
                c.settimeout(2)
                req=b''
                while b'\r\n\r\n' not in req and len(req)<8192:
                    b=c.recv(512)
                    if not b: break
                    req+=b
                if b'\r\n\r\n' not in req: raise ValueError('Cabeceras incompletas')
                parts=req.split(b'\r\n',1)[0].decode().split()
                ui.text('HTTP recibido',8,163)
                prefix='/'+token+'/'
                if len(parts)!=3 or parts[0]!='GET' or not parts[1].startswith(prefix):
                    reply(c,'403 Forbidden',b'Acceso denegado'); continue
                n=parts[1][len(prefix):]
                if not n:
                    links=[]
                    for f in sorted(os.listdir(ROOT)):
                        if safe(f) and not os.stat(ROOT+'/'+f)[0]&0x4000:
                            links.append('<p><a href="'+prefix+f+'">'+f+'</a></p>')
                    reply(c,'200 OK',('<meta name="viewport" content="width=device-width"><h2>M5 archivos</h2>'+''.join(links)).encode())
                elif safe(n) and n in os.listdir(ROOT) and not os.stat(ROOT+'/'+n)[0]&0x4000:
                    p=ROOT+'/'+n
                    send(c,('HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\nContent-Disposition: attachment; filename="'+n+'"\r\nCache-Control: no-store\r\nConnection: close\r\nContent-Length: '+str(os.stat(p)[6])+'\r\n\r\n').encode())
                    with open(p,'rb') as f:
                        while time.ticks_diff(time.ticks_ms(),start)<600000:
                            b=f.read(1024)
                            if not b: break
                            send(c,b)
                else: reply(c,'404 Not Found',b'No disponible')
            except Exception as e:
                ui.text(repr(e)[:43],8,163)
            finally:
                try: c.shutdown(1)
                except Exception: pass
                c.close()
    except Exception as e: ui.choose('Error servidor',[repr(e)[:43],'Volver'])
    finally: srv.close()
    ui.choose('Servidor detenido',['Volver'])
    return True
