# Notas de voz V0.3 - M5Stack Core2. WAV y TXT en SD, sincronizacion local.
import os, time, gc, struct, M5

ROOT='/sd/NotasVoz'
RATE=16000
BLOCK=16000 # 0.5 s, signed 16-bit mono PCM
MAX_SECONDS=600

def exists(path):
    try:os.stat(path);return True
    except OSError:return False

def sync():
    if hasattr(os,'sync'):os.sync()

def mount():
    import core_payload as core
    if not core.mount_sd():
        raise ValueError('Monta microSD desde Builder')
    if not exists(ROOT):os.mkdir(ROOT)
    os.listdir(ROOT)

def safe_name(name):
    name=name.strip()
    if not 1<=len(name)<=32 or name.endswith('.') or not all(c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 _-' for c in name):
        raise ValueError('Usa letras, numeros, espacio, _ o -')
    if name.upper().split('.')[0] in ('CON','PRN','AUX','NUL','COM1','COM2','COM3','COM4','LPT1','LPT2','LPT3','LPT4'):
        raise ValueError('Nombre reservado')
    return name

def path(name,ext):return ROOT+'/'+safe_name(name)+ext

def occupied(name):
    names={f.lower() for f in os.listdir(ROOT)}
    return any((name+ext).lower() in names for ext in ('.wav','.txt','.wav.part','.txt.part'))

def new_name():
    names={f.lower() for f in os.listdir(ROOT)}
    for k in range(1,10000):
        name='Nota_%04d'%k
        if not any((name+ext).lower() in names for ext in ('.wav','.txt','.wav.part','.txt.part')):return name
    raise ValueError('Demasiadas notas')

def notes():
    files=os.listdir(ROOT)
    out=set()
    for f in files:
        if f.endswith(('.wav','.txt')):
            try:
                if safe_name(f[:-4])==f[:-4]:out.add(f[:-4])
            except ValueError:pass
    return sorted(out)

def wav_header(n):
    return struct.pack('<4sI4s4sIHHIIHH4sI',b'RIFF',36+n,b'WAVE',b'fmt ',16,1,1,RATE,RATE*2,2,16,b'data',n)

def wav_size(p):
    with open(p,'rb') as f:h=f.read(44)
    if len(h)!=44 or h[:4]!=b'RIFF' or h[8:12]!=b'WAVE' or h[36:40]!=b'data':raise ValueError('WAV no valido')
    n=struct.unpack('<I',h[40:44])[0]
    if n==0 or n%2 or os.stat(p)[6]!=44+n or h!=wav_header(n):raise ValueError('WAV incompleto o formato distinto')
    return n

def capture(name,on_tick):
    # Two native capture slots and a spare. Refill before writing to SD.
    mount()
    if occupied(name):raise ValueError('Nombre ya utilizado')
    dest=path(name,'.wav');tmp=dest+'.part'
    mic=M5.Mic
    speaker=M5.Speaker
    running=bool(getattr(speaker,'isRunning',lambda:False)())
    buffers=[bytearray(BLOCK),bytearray(BLOCK),bytearray(BLOCK)]
    count=0;scheduled=0;pending=[];free=[0,1,2]
    stopping=False;paused=False;gap=0;started=False;err=None
    limit=MAX_SECONDS*RATE*2
    try:
        if running:speaker.end()
        if not mic.begin():raise ValueError('No inicia microfono')
        started=True
        with open(tmp,'wb') as f:
            if f.write(wav_header(0))!=44:raise OSError('Cabecera WAV')
            try:
                def fill_queue():
                    nonlocal scheduled,stopping
                    while free and len(pending)<2 and not stopping and not paused:
                        if scheduled+BLOCK>limit:
                            stopping=True;break
                        i=free.pop(0)
                        if not mic.record(buffers[i],RATE,False):
                            free.append(i);raise ValueError('Fallo microfono')
                        pending.append(i);scheduled+=BLOCK
                        if scheduled>=limit:stopping=True
                fill_queue()
                last=time.ticks_ms()
                while pending or not stopping:
                    M5.update()
                    action=on_tick(count/RATE/2,gap)
                    if action==1:stopping=True
                    elif action==2 and not stopping:paused=not paused
                    if not pending:
                        if stopping:break
                        if paused:time.sleep_ms(10);continue
                        fill_queue();last=time.ticks_ms()
                    queued=mic.isRecording()
                    if queued>len(pending) or queued<0:raise ValueError('Cola microfono')
                    completed=len(pending)-queued
                    if completed:
                        # Keep completed buffers until their contents reach SD.
                        if queued==0 and not stopping and not paused:gap+=1
                        done=pending[:completed]
                        del pending[:completed]
                        fill_queue()
                        for i in done:
                            if f.write(buffers[i])!=BLOCK:raise OSError('Escritura microSD')
                            count+=BLOCK
                            free.append(i)
                            fill_queue()
                        last=time.ticks_ms()
                    elif time.ticks_diff(time.ticks_ms(),last)>3000:raise ValueError('Microfono sin respuesta')
                    else:
                        # Resume while a last block from PAUSE is still active.
                        fill_queue()
                    time.sleep_ms(3)
            except Exception as e:
                err=e
            finally:
                mic.end();started=False
                if count:
                    f.seek(0)
                    if f.write(wav_header(count))!=44:raise OSError('Cabecera WAV')
        sync()
        if count:
            wav_size(tmp)
            if exists(dest):raise ValueError('Nombre ya utilizado')
            os.rename(tmp,dest);sync()
        else:
            if exists(tmp):os.remove(tmp)
            if err:raise err
            raise ValueError('Sin audio grabado')
        return count/(RATE*2),gap,err
    finally:
        if started:
            try:mic.end()
            except Exception:pass
        if running:
            try:speaker.begin()
            except Exception:pass
        gc.collect()

def save_text(name,text):
    if not isinstance(text,str) or not text.strip():raise ValueError('Sin texto')
    if len(text.encode('utf-8'))>32768:raise ValueError('TXT supera 32 KB')
    dest=path(name,'.txt');tmp=dest+'.part'
    if exists(dest) or exists(tmp):raise ValueError('Texto ya existe')
    try:
        with open(tmp,'wb') as f:
            data=text.encode('utf-8')
            if f.write(data)!=len(data):raise OSError('Escritura incompleta')
        sync();os.rename(tmp,dest);sync()
    except Exception:
        if exists(tmp):os.remove(tmp)
        raise

def rename_note(old,new):
    new=safe_name(new)
    if new==old:return
    if occupied(new):raise ValueError('Nombre ya utilizado')
    moved=[]
    try:
        for ext in ('.wav','.txt'):
            src=path(old,ext);dst=path(new,ext)
            if exists(src):os.rename(src,dst);moved.append((src,dst))
        sync()
    except Exception:
        for src,dst in reversed(moved):
            try:os.rename(dst,src)
            except Exception:pass
        sync();raise

def dur(seconds):
    n=int(seconds);return '%02d:%02d'%(n//60,n%60)

# Local HTTP exchange. No external servers, no cloud code, no access outside ROOT.
import socket, binascii
MAX_TEXT=32768
SESSION_MS=1800000
PAGE_SIZE=12

def wire_send(c,data,check):
    off=0
    while off<len(data):
        if not check():raise OSError('Sincronizacion detenida')
        n=c.send(data[off:off+2048])
        if not n:raise OSError('Conexion cerrada')
        off+=n

def header(c,status,ctype,size,check,extra=''):
    wire_send(c,('HTTP/1.1 '+status+'\r\nContent-Type: '+ctype+'\r\nContent-Length: '+str(size)+'\r\nConnection: close\r\nCache-Control: no-store\r\nReferrer-Policy: no-referrer\r\nX-Content-Type-Options: nosniff\r\nX-Frame-Options: DENY\r\n'+extra+'\r\n').encode(),check)

def reply(c,status,body,check,ctype='text/plain; charset=utf-8'):
    if isinstance(body,str):body=body.encode('utf-8')
    header(c,status,ctype,len(body),check)
    wire_send(c,body,check)

def http_file(c,p,name,check):
    size=os.stat(p)[6]
    header(c,'200 OK','audio/wav' if name.endswith('.wav') else 'text/plain; charset=utf-8',size,check,'Content-Disposition: attachment; filename="'+name+'"\r\n')
    with open(p,'rb') as f:
        left=size
        while left:
            buf=f.read(min(4096,left))
            if not buf:raise OSError('Archivo incompleto')
            wire_send(c,buf,check);left-=len(buf)

def url_name(name):return safe_name(name).replace(' ','%20')

# This page is served by Core2. Escape-free names are guaranteed by safe_name.
HTML_HEAD="""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Notas de voz</title><style>
*{box-sizing:border-box}body{margin:0;background:#f2f5f8;color:#182a3d;font:16px -apple-system,BlinkMacSystemFont,Arial,sans-serif}main{max-width:680px;margin:auto;padding:20px}h1{font-size:27px;margin:0 0 8px}p{line-height:1.45}small{color:#506477}article{background:white;border:1px solid #d5dfe6;border-radius:14px;padding:16px;margin:12px 0}article h2{margin:0 0 7px;font-size:19px;overflow-wrap:anywhere}a,button{display:inline-block;font:inherit;text-decoration:none;background:#16577f;color:white;border:0;border-radius:9px;padding:11px 14px;margin:5px 3px 4px 0;cursor:pointer}a.alt{background:#e5edf3;color:#214158}textarea{width:100%;min-height:110px;border:1px solid #9db0bf;border-radius:8px;padding:10px;font:inherit}input{max-width:100%;margin:8px 0}summary{cursor:pointer;color:#16577f;margin:13px 0 3px}output{display:block;color:#126432;white-space:pre-wrap}button:disabled{opacity:.5}.done{color:#126432}.pending{color:#9a5300}</style><main><h1>Notas de voz</h1><p>Descarga el WAV, transcríbelo en Whisper en el iPhone y vuelve aquí para importar el TXT o pegar el texto.</p><p><small>Conexión local temporal. Si caduca, vuelve a activar la sincronización en Core2. No se envían archivos a internet.</small></p>"""
HTML_END="""<script>
async function loadFile(input){let card=input.closest('article'),out=card.querySelector('output');if(!input.files.length)return;try{let f=input.files[0];if(f.size>32768)throw Error('TXT supera 32 KB');card.querySelector('textarea').value=await f.text();out.textContent='TXT listo para enviar';}catch(e){out.textContent=e.message;}}
async function save(btn){let card=btn.closest('article'),out=card.querySelector('output'),value=card.querySelector('textarea').value;if(!value.trim()){out.textContent='Introduce el texto';return;}if(new Blob([value]).size>32768){out.textContent='TXT supera 32 KB';return;}if(!confirm('¿Guardar el texto en esta nota?'))return;btn.disabled=true;out.textContent='Enviando…';try{let r=await fetch(btn.dataset.url,{method:'POST',headers:{'Content-Type':'text/plain; charset=utf-8'},body:value,cache:'no-store'});out.textContent=await r.text();if(r.ok){out.textContent+=' · Recarga para ver el estado';}else btn.disabled=false;}catch(e){out.textContent='No se ha confirmado el guardado. Reactiva Wi-Fi, recarga y comprueba el estado antes de reintentar.';btn.disabled=false;}}
</script></main></html>"""

def page(prefix,index):
    entries=notes()
    full=[]
    for n in entries:
        try:
            if exists(path(n,'.wav')):
                count=wav_size(path(n,'.wav'))
                full.append((n,count))
        except (OSError,ValueError):pass
    pages=max(1,(len(full)+PAGE_SIZE-1)//PAGE_SIZE)
    index=max(0,min(index,pages-1))
    items=[HTML_HEAD,'<p><b>'+str(len(full))+' grabaciones</b> · Página '+str(index+1)+' de '+str(pages)+'</p>']
    if not full:items.append('<p>No hay grabaciones WAV completas.</p>')
    for n,count in full[index*PAGE_SIZE:(index+1)*PAGE_SIZE]:
        u=prefix+url_name(n)
        done=exists(path(n,'.txt'))
        items.append('<article><h2>'+n+'</h2><small>'+dur(count/(RATE*2))+' · '+str((count+1023)//1024)+' KB · <b class="'+('done">Transcrita' if done else 'pending">Pendiente')+'</b></small><div><a href="'+u+'.wav" download>Descargar WAV</a>')
        if done:items.append('<a class="alt" href="'+u+'.txt" download>Descargar TXT</a></div><p><small>Texto protegido. Para reemplazarlo, borra solo el TXT desde Core2.</small></p>')
        else:items.append('</div><details><summary>Importar transcripción</summary><input type="file" accept=".txt,text/plain" onchange="loadFile(this)"><textarea placeholder="Pega aquí el texto de Whisper"></textarea><button data-url="'+u+'.txt" onclick="save(this)">Guardar TXT en Core2</button><output></output></details>')
        items.append('</article>')
    if index:items.append('<a class="alt" href="'+prefix+'?p='+str(index-1)+'">Anterior</a>')
    if index+1<pages:items.append('<a class="alt" href="'+prefix+'?p='+str(index+1)+'">Siguiente</a>')
    items.append(HTML_END)
    return ''.join(items)

def http_request(c,prefix,check):
    req=b''
    while b'\r\n\r\n' not in req:
        if len(req)>=8192:raise ValueError('Cabeceras demasiado grandes')
        if not check():raise OSError('Detenido')
        b=c.recv(512)
        if not b:raise ValueError('Cabeceras incompletas')
        req+=b
    head,body=req.split(b'\r\n\r\n',1)
    if len(head)>8192:raise ValueError('Cabeceras demasiado grandes')
    lines=head.decode('ascii').split('\r\n')
    parts=lines[0].split()
    if len(parts)!=3 or parts[2] not in ('HTTP/1.0','HTTP/1.1'):raise ValueError('Solicitud HTTP')
    method,target,_=parts
    if not target.startswith(prefix):
        reply(c,'403 Forbidden','Acceso denegado. Usa el enlace completo de Core2.',check);return
    route=target[len(prefix):]
    hs={}
    for line in lines[1:]:
        k,sep,v=line.partition(':')
        if not sep or k.lower() in hs:raise ValueError('Cabeceras invalidas')
        hs[k.lower()]=v.strip()
    if 'transfer-encoding' in hs:raise ValueError('Transferencia no admitida')
    if method=='GET' and (not route or route.startswith('?p=')):
        index=int(route[3:]) if route else 0
        reply(c,'200 OK',page(prefix,index),check,'text/html; charset=utf-8');return
    if method=='GET' and route=='api/notes':
        import json
        records=[]
        for n in notes():
            try:
                sec=wav_size(path(n,'.wav'))/(RATE*2)
            except (OSError,ValueError):continue
            u=prefix+url_name(n)
            records.append({'name':n,'seconds':sec,'transcribed':exists(path(n,'.txt')),'wav':u+'.wav','txt':u+'.txt'})
        reply(c,'200 OK',json.dumps(records),check,'application/json');return
    if len(route)>104 or not route.endswith(('.wav','.txt')):
        reply(c,'404 Not Found','No disponible',check);return
    decoded=route[:-4].replace('%20',' ')
    name=safe_name(decoded)
    if name!=decoded:raise ValueError('Nombre invalido')
    ext=route[-4:]
    p=path(name,ext)
    if method=='GET':
        if name not in notes() or not exists(p):
            reply(c,'404 Not Found','Archivo no disponible',check);return
        if ext=='.wav':wav_size(p)
        http_file(c,p,name+ext,check);return
    if method!='POST' or ext!='.txt':
        reply(c,'405 Method Not Allowed','Metodo no admitido',check);return
    if name not in notes() or not exists(path(name,'.wav')):
        reply(c,'404 Not Found','No existe la grabacion original',check);return
    wav_size(path(name,'.wav'))
    if exists(p):
        reply(c,'409 Conflict','Ya existe una transcripcion; no se ha modificado.',check);return
    if hs.get('content-type','').split(';')[0].strip().lower()!='text/plain':
        reply(c,'415 Unsupported Media Type','Envia texto UTF-8 sin formato',check);return
    n=int(hs.get('content-length','-1'))
    if not 0<n<=MAX_TEXT or len(body)>n:
        reply(c,'413 Payload Too Large','Longitud de TXT invalida (maximo 32 KB)',check);return
    buf=bytearray(n);buf[:len(body)]=body;offset=len(body)
    while offset<n:
        if not check():raise OSError('Detenido')
        b=c.recv(min(2048,n-offset))
        if not b:raise OSError('Envio incompleto')
        buf[offset:offset+len(b)]=b;offset+=len(b)
    value=bytes(buf).decode('utf-8');del buf
    if value.startswith('\ufeff'):value=value[1:]
    save_text(name,value)
    reply(c,'200 OK','Texto guardado correctamente en microSD.',check)

def serve(ui,direct=False):
    import network
    ap=None;srv=None;owns_ap=False
    token=binascii.hexlify(os.urandom(8)).decode()
    stop=[False];start=time.ticks_ms()
    try:
        if direct:
            ap=network.WLAN(network.AP_IF)
            if ap.active():raise ValueError('Ya existe una red AP activa')
            ssid='M5-Notas-'+token[:4]
            password=binascii.hexlify(os.urandom(6)).decode()
            auth=getattr(network,'AUTH_WPA2_PSK',3)
            owns_ap=True
            # Legacy ESP32 WLAN API used by UIFlow2.
            ap.active(True)
            ap.config(essid=ssid,password=password,authmode=auth)
            if ap.config('authmode')!=auth:raise ValueError('No se pudo proteger WiFi')
            ip=ap.ifconfig()[0]
        else:
            w=network.WLAN(network.STA_IF)
            if not w.isconnected():raise ValueError('Conecta Core2 a WiFi primero')
            ip=w.ifconfig()[0]
        srv=socket.socket()
        try:srv.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        except Exception:pass
        srv.bind((ip,8080));srv.listen(2);srv.settimeout(0.25)
        prefix='/'+token+'/'
        ui.screen('NOTAS DE VOZ - WiFi')
        ui.text('http://'+ip+':8080',8,44)
        ui.text(prefix,8,66)
        if direct:
            ui.text('Red: '+ssid,8,94);ui.text('Clave: '+password,8,113)
        else:ui.text('iPhone y Core2 en la misma red',8,94)
        ui.text('Safari: unir URL y codigo',8,137)
        ui.text('HTTP local  |  30 minutos',8,157)
        ui.button('DETENER WiFi',8,204,304,30)
        while M5.Touch.getCount():M5.update();time.sleep_ms(20)
        start=time.ticks_ms()
        def check():
            M5.update()
            if M5.Touch.getCount():
                pt=M5.Touch.getTouchPointRaw(0)
                if 8<=pt[0]<312 and 204<=pt[1]<234:stop[0]=True
            return not stop[0] and time.ticks_diff(time.ticks_ms(),start)<SESSION_MS
        while check():
            try:c,addr=srv.accept()
            except OSError:continue
            try:
                c.settimeout(3)
                http_request(c,prefix,check)
            except ValueError as e:
                try:reply(c,'400 Bad Request',str(e),check)
                except Exception:pass
            except OSError:pass
            except Exception:
                try:reply(c,'500 Internal Server Error','No se ha completado la operacion',check)
                except Exception:pass
            finally:
                c.close();gc.collect()
        if stop[0]:
            ui.flash_button('DETENER WiFi',8,204,304,30)
            while M5.Touch.getCount():M5.update();time.sleep_ms(20)
    finally:
        if srv:srv.close()
        if owns_ap:
            try:ap.active(False)
            except Exception:pass
        gc.collect()


# Local volume in percent. Reset only when app is relaunched.
_play_volume=50
MAX_VOLUME=300

def volume_step(value,direction):
    # Fine adjustment at normal levels; above 100%, 25% boost steps.
    step=25 if (value>100 or (value==100 and direction>0)) else 10
    return max(0,min(MAX_VOLUME,value+direction*step))

def pcm_boost(buf,percent):
    # Digital gain only for playback; signed little-endian 16 bit samples.
    if percent<=100:return buf
    out=bytearray(buf)
    for i in range(0,len(out),2):
        v=out[i] | (out[i+1]<<8)
        if v>=32768:v-=65536
        v=(v*percent)//100
        if v>32767:v=32767
        elif v<-32768:v=-32768
        out[i]=v & 255
        out[i+1]=(v>>8) & 255
    return out

def stream_audio(f,sp,total,on_tick,volume=None):
    # Preserve references to both native queued buffers. Read the next block
    # while the hardware is playing, instead of waiting for silence to read.
    pending=[]
    sent=0;done=0;gaps=0;nextbuf=None
    canceled=False
    def read_next():
        return f.read(min(BLOCK,total-sent)) if sent<total else b''
    def enqueue(buf):
        nonlocal sent
        if not buf or len(buf)%2:raise OSError('WAV incompleto')
        if volume is not None:buf=pcm_boost(buf,volume())
        if not sp.playRaw(buf,RATE,False,1,0,False):raise ValueError('Error al reproducir')
        pending.append(buf);sent+=len(buf)
    def queue_count():
        q=sp.isPlaying(0)
        if isinstance(q,bool) or q<0 or q>2:
            raise ValueError('Firmware sin contador de cola de audio')
        return q
    def cleanup():
        # stop is asynchronous; hold buffers until the native task releases them.
        try:
            if sp.isPlaying(0):sp.stop(0)
            start=time.ticks_ms()
            while sp.isPlaying(0):
                if time.ticks_diff(time.ticks_ms(),start)>1000:
                    sp.end();break
                time.sleep_ms(3)
        except Exception:
            sp.end()
    try:
        if queue_count():raise ValueError('Canal de audio ocupado')
        first=read_next()
        if len(first)!=min(BLOCK,total):raise OSError('WAV incompleto')
        # Prefetch second block before starting playback.
        second=f.read(min(BLOCK,total-len(first))) if total>len(first) else b''
        if len(second)!=min(BLOCK,total-len(first)):raise OSError('WAV incompleto')
        enqueue(first)
        if second:enqueue(second)
        del first,second
        last=time.ticks_ms()
        def reap():
            nonlocal done,gaps,last
            q=queue_count()
            if q>len(pending):raise ValueError('Cola altavoz')
            completed=len(pending)-q
            if completed:
                for _ in range(completed):done+=len(pending.pop(0))
                last=time.ticks_ms()
                if q==0 and done<total:gaps+=1
        while pending:
            reap()
            if on_tick(done,gaps):
                canceled=True;break
            # Refill first with a prefetched block whenever a slot frees.
            while len(pending)<2 and sent<total:
                if nextbuf is None:
                    nextbuf=read_next()
                    reap() # SD may have blocked until the last native slot drained.
                if len(nextbuf)!=min(BLOCK,total-sent):raise OSError('WAV incompleto')
                enqueue(nextbuf);nextbuf=None
            # Prepare one more block while both slots are occupied.
            if len(pending)==2 and sent<total and nextbuf is None:
                nextbuf=read_next()
                if len(nextbuf)!=min(BLOCK,total-sent):raise OSError('WAV incompleto')
            if pending and time.ticks_diff(time.ticks_ms(),last)>3000:raise ValueError('Altavoz sin respuesta')
            time.sleep_ms(3)
        if not canceled and done!=total:raise OSError('Reproduccion incompleta')
        return gaps,canceled
    finally:
        if pending:cleanup()

def play(name,ui):
    global _play_volume
    p=path(name,'.wav');total=wav_size(p)
    sp=M5.Speaker
    running=bool(sp.isRunning());old_volume=sp.getVolume()
    lcd=M5.Lcd
    ui.screen('Reproduciendo '+name)
    ui.button('VOL -',8,116,90,44)
    ui.button('VOL +',222,116,90,44)
    ui.button('DETENER',8,204,304,30)
    held=False;action=0;pressed_at=0;shown=-1;shown_gap=-1
    def setvol():
        sp.setVolume((min(100,_play_volume)*255+50)//100)
        lcd.fillRect(100,115,120,45,0x172333)
        lcd.setTextSize(2);lcd.setTextColor(0xffffff,0x172333)
        lcd.drawString(str(_play_volume)+'%',122,128)
        if _play_volume>100:
            lcd.setTextSize(1);lcd.setTextColor(0xfbbf24,0x172333)
            lcd.drawString('REFUERZO',122,148)
    def on_tick(n,gaps):
        global _play_volume
        nonlocal held,action,pressed_at,shown,shown_gap
        M5.update()
        now=time.ticks_ms()
        pressed=bool(M5.Touch.getCount())
        if pressed and not held and action==0:
            pt=M5.Touch.getTouchPointRaw(0);x,y=pt[0],pt[1]
            if 116<=y<160 and 8<=x<98:
                action=1;ui.button('VOL -',8,116,90,44,0x168447)
            elif 116<=y<160 and 222<=x<312:
                action=2;ui.button('VOL +',222,116,90,44,0x168447)
            elif 204<=y<234 and 8<=x<312:
                action=3;ui.button('DETENER',8,204,304,30,0x168447)
            if action:pressed_at=now
        held=pressed
        if action and time.ticks_diff(now,pressed_at)>=200:
            if action==3:return True
            _play_volume=volume_step(_play_volume,-1 if action==1 else 1)
            setvol()
            if action==1:ui.button('VOL -',8,116,90,44)
            else:ui.button('VOL +',222,116,90,44)
            action=0
        sec=n//(RATE*2)
        if sec!=shown:
            shown=sec
            lcd.fillRect(8,48,304,60,0x172333)
            ui.text(dur(sec)+' / '+dur(total/(RATE*2)),8,56)
            lcd.fillRect(8,84,304,12,0x30445a)
            if n:lcd.fillRect(8,84,min(304,n*304//total),12,0x36b37e)
        if gaps!=shown_gap:
            shown_gap=gaps
            lcd.fillRect(8,172,304,18,0x172333)
            ui.text('Cortes de cola: '+str(gaps),8,172)
        return False
    try:
        if not running and not sp.begin():raise ValueError('No inicia altavoz')
        setvol()
        # Clear the selection touch, but before playback starts.
        while M5.Touch.getCount():M5.update();time.sleep_ms(10)
        with open(p,'rb') as f:
            f.seek(44)
            gaps,canceled=stream_audio(f,sp,total,on_tick,lambda:_play_volume)
    finally:
        sp.setVolume(old_volume)
        if not running and sp.isRunning():sp.end()
        elif running and not sp.isRunning():sp.begin();sp.setVolume(old_volume)
        while M5.Touch.getCount():M5.update();time.sleep_ms(15)
        gc.collect()
    if not canceled or gaps:
        ui.choose('REPRODUCCION',[('Detenida' if canceled else 'Audio terminado'),'Cortes de cola: '+str(gaps),'Volver'])

def ejecutar():
    import wifi_v15 as ui
    lcd=M5.Lcd
    def text(s,x,y,col=0xffffff,bg=0x172333,size=1):
        lcd.setTextSize(size);lcd.setTextColor(col,bg);lcd.drawString(str(s),x,y)
    def notify(s):
        ui.choose('NOTAS DE VOZ',[str(s)[:43],'Volver'])
    def edit_name(current):
        value=ui.keyboard(('Nombre (OK: '+current+')')[:42],False)
        if value is None:return None
        if value=='':return current
        return safe_name(value)
    def record():
        name=new_name()
        name=edit_name(name)
        if name is None:return
        if occupied(name):raise ValueError('Nombre ya utilizado')
        ui.screen('Grabando: '+name)
        lcd.fillCircle(30,66,8,0xf43f5e)
        text('GRABANDO',48,58,0xf43f5e,size=2)
        ui.button('PAUSA',8,204,142,30)
        ui.button('GUARDAR',158,204,154,30,0x912f3b)
        last=[-1];held=[False];paused=[False];changed=[0]
        def progress(seconds,gap):
            n=int(seconds)
            if n!=last[0]:
                lcd.fillRect(8,94,304,88,0x172333)
                text(dur(seconds),24,103,bg=0x172333,size=4)
                text('PCM 16 kHz | SD | max 10 min',12,152,0x9badc3,0x172333)
                if gap:text('Cortes de captura: '+str(gap),12,174,0xfbbf24,0x172333)
                last[0]=n
            pressed=bool(M5.Touch.getCount())
            if pressed and not held[0]:
                held[0]=True
                p=M5.Touch.getTouchPointRaw(0)
                if 204<=p[1]<234:
                    if 158<=p[0]<312:
                        ui.button('GUARDAR',158,204,154,30,0x168447)
                        return 1
                    if 8<=p[0]<150:
                        paused[0]=not paused[0]
                        ui.button('REANUDAR' if paused[0] else 'PAUSA',8,204,142,30,0x168447)
                        lcd.fillRect(48,58,264,25,0x172333)
                        text('EN PAUSA' if paused[0] else 'GRABANDO',48,58,0xfbbf24 if paused[0] else 0xf43f5e,0x172333,size=2)
                        changed[0]=time.ticks_ms()
                        return 2
            elif not pressed:held[0]=False
            if changed[0] and time.ticks_diff(time.ticks_ms(),changed[0])>=200:
                ui.button('REANUDAR' if paused[0] else 'PAUSA',8,204,142,30)
                changed[0]=0
            return 0
        seconds,gap,err=capture(name,progress)
        while M5.Touch.getCount():M5.update();time.sleep_ms(15)
        ui.flash_button('GUARDAR',158,204,154,30)
        notify('Guardada: '+name+' '+dur(seconds))
        if err:notify('Audio parcial: '+str(err))
        if gap:notify('Cortes de captura: '+str(gap))
    def detail(name):
        while True:
            haswav=exists(path(name,'.wav'));hastxt=exists(path(name,'.txt'))
            state=''
            if haswav:
                try:state='WAV '+dur(wav_size(path(name,'.wav'))/(RATE*2))
                except ValueError:state='WAV no valido'
            if hastxt:state+=' | TXT'
            items=['Estado: '+state,'Renombrar','Leer texto','Reproducir WAV','Borrar nota','Borrar solo TXT','Volver']
            j=ui.choose(name,items)
            if j is None or j==6:return
            if j==1:
                new=edit_name(name)
                if new and new!=name:rename_note(name,new);name=new
            elif j==2:
                if not hastxt:notify('No hay transcripcion');continue
                with open(path(name,'.txt'),'r') as f:val=f.read(32768)
                lines=[]
                for paragraph in val.split('\n'):
                    while len(paragraph)>42:
                        k=paragraph.rfind(' ',0,42)
                        if k<1:k=42
                        lines.append(paragraph[:k]);paragraph=paragraph[k:].lstrip()
                    lines.append(paragraph)
                ui.choose(name,lines or ['Texto vacio'])
            elif j==3:
                if haswav:play(name,ui)
                else:notify('No hay WAV')
            elif j==5:
                if hastxt and ui.choose('Borrar solo TXT?',['Cancelar','Borrar texto'])==1:
                    os.remove(path(name,'.txt'));sync()
            elif j==4:
                if ui.choose('Borrar '+name+'?',['Cancelar','Borrar WAV y TXT'])!=1:continue
                for ext in ('.wav','.txt'):
                    p=path(name,ext)
                    if exists(p):os.remove(p)
                sync();return
    while True:
        j=ui.choose('NOTAS DE VOZ V0.3',['Nueva grabacion','Mis notas','Sincronizar WiFi','Salir'])
        if j is None or j==3:return True
        try:
            mount()
            if j==0:record()
            elif j==1:
                items=notes()
                if not items:notify('No hay notas');continue
                labels=[('TXT ' if exists(path(n,'.txt')) else 'PEND ') + n for n in items]
                k=ui.choose('MIS NOTAS',labels)
                if k is not None:detail(items[k])
            elif j==2:
                mode=ui.choose('HTTP local sin cifrar',['Misma red WiFi','WiFi directo (sin router)','Cancelar'])
                if mode in (0,1):serve(ui,mode==1)
        except Exception as e:notify(str(e))
