# Gestor SD V0.1 - M5Stack Core2. Solo microSD, sin acceso a Flash.
import os,time,json,gc,M5
ROOT='/sd'
TRASH='.m5_sd_trash'
BG=0x172333
BLUE=0x315875
CYAN=0x71d7f0
WHITE=0xffffff
MUTED=0x9eafbf
GOLD=0xf5c566
DAYS=15*86400
TEXT_EXT=('.txt','.json','.csv','.log','.md','.ini','.xml','.yaml','.yml','.sdf','.mol')
SYS_DIRS=('m5_signed_apps','m5_ai_builder','system volume information','$recycle.bin','lost.dir','__macosx')
APP_DIRS=('m5chem','notasvoz')
FORBID_EXT=('.py','.mpy','.proof','.sdtxn','.sdcommit','.sdnew','.sdbak','.part','.partial','.tmp','.sig','.pem','.key')
BAD_NAMES=('password','credential','secret','psk','wifi_v15','private_key')
MAX_DEPTH=24

def join(p,n):return p+'/'+n
def parent(p):return p.rsplit('/',1)[0]
def base(p):return p.rsplit('/',1)[-1]
def trashdir():return join(ROOT,TRASH)
def sync():
    if hasattr(os,'sync'):os.sync()
def stat(p):return os.stat(p)
def exists(p):
    try:stat(p);return True
    except OSError as e:
        if e.args and e.args[0]==2:return False
        raise
def isdir(p):return bool(stat(p)[0]&0x4000)
def valid_path(p):
    return isinstance(p,str) and (p==ROOT or (p.startswith(ROOT+'/') and all(x not in ('','.','..') and '\\' not in x and ':' not in x for x in p[len(ROOT)+1:].split('/'))))
def safe_name(n):
    if not isinstance(n,str):raise ValueError('Nombre invalido')
    n=n.strip()
    if not n or len(n)>64 or n.startswith('.') or n.endswith('.') or not all(c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 _-.' for c in n):raise ValueError('Usa letras, numeros, _ - .')
    if n.split('.')[0].upper() in ('CON','PRN','AUX','NUL','COM1','COM2','COM3','COM4','COM5','COM6','COM7','COM8','COM9','LPT1','LPT2','LPT3','LPT4','LPT5','LPT6','LPT7','LPT8','LPT9'):raise ValueError('Nombre reservado')
    return n
def protected(p,container=False):
    if not valid_path(p):return True
    if p==ROOT:return not container
    parts=p[len(ROOT)+1:].lower().split('/')
    for n in parts:
        if n.startswith('.') or n in SYS_DIRS or n.endswith(FORBID_EXT) or any(x in n for x in BAD_NAMES):return True
    if parts[0]=='m5chem' and len(parts)>1 and parts[1]=='abrir.json':return True
    if len(parts)==1 and parts[0] in APP_DIRS:return not container
    return False
def fixed_chem(p):
    n=base(p).lower()
    return parent(p).lower()==ROOT.lower()+'/m5chem' and n.endswith('.json') and (n.startswith('thermo') or (n[0] in 'mr' and n[1:-5].isdigit()))
def check(p,container=False):
    if protected(p,container):raise ValueError('Archivo o carpeta protegida')
def available(p):
    # FAT names are case insensitive, even on the test host.
    if any(n.lower()==base(p).lower() for n in os.listdir(parent(p))):raise ValueError('Ya existe: '+base(p))
def walk_check(p,depth=0):
    check(p)
    if depth>MAX_DEPTH:raise ValueError('Demasiados niveles')
    if isdir(p):
        for n in os.listdir(p):walk_check(join(p,n),depth+1)
def bytes_of(p,depth=0):
    if depth>MAX_DEPTH:raise ValueError('Demasiados niveles')
    s=stat(p)
    if s[0]&0x4000:
        total=0
        for n in os.listdir(p):total+=bytes_of(join(p,n),depth+1)
        return total
    return s[6]
def capacity():
    v=os.statvfs(ROOT);block=v[1] or v[0]
    return block*v[2],block*v[3]
def fmt(n):
    if n<1024:return '%d B'%n
    if n<1048576:return '%.1f KB'%(n/1024)
    if n<1073741824:return '%.1f MB'%(n/1048576)
    return '%.2f GB'%(n/1073741824)
def date(t):
    try:
        a=time.localtime(t)
        if not 2000<=a[0]<=2099:return 'Fecha N/D'
        return '%04d-%02d-%02d %02d:%02d'%a[:5]
    except Exception:return 'Fecha N/D'
def now():
    try:
        t=int(time.time())
        return t if 2024<=time.localtime(t)[0]<=2099 else None
    except Exception:return None
def purge_tree(p,depth=0):
    # Internal helper only: never called on a live user path.
    if not valid_path(p) or p==ROOT or depth>MAX_DEPTH+2:raise ValueError('Ruta invalida')
    if isdir(p):
        for n in os.listdir(p):purge_tree(join(p,n),depth+1)
        os.rmdir(p)
    else:os.remove(p)
def make_folder(p,n):
    check(p,True);n=safe_name(n);dst=join(p,n)
    check(dst,True)
    if fixed_chem(dst):raise ValueError('Nombre reservado por Quimica')
    available(dst);os.mkdir(dst);sync()
def note_pair(p):
    if parent(p).lower()!=ROOT.lower()+'/notasvoz' or not base(p).lower().endswith(('.wav','.txt')):return [p]
    stem=base(p)[:-4].lower()
    return [join(parent(p),n) for n in os.listdir(parent(p)) if n.lower() in (stem+'.wav',stem+'.txt')]
def expand(paths):
    out=[]
    for p in paths:
        for q in note_pair(p):
            if q not in out:out.append(q)
    return out
def preflight(paths,kind,dest=None):
    if dest is not None:check(dest,True)
    targets=set()
    for p in paths:
        walk_check(p)
        if kind in ('move','rename') and fixed_chem(p):raise ValueError('Quimica: nombre/ruta fijos. Copia o papelera.')
        if dest is not None:
            q=join(dest,base(p))
            if dest.lower()==p.lower() or dest.lower().startswith(p.lower()+'/'):raise ValueError('Destino dentro del origen')
            check(q);available(q)
            if q.lower() in targets:raise ValueError('Nombres duplicados')
            targets.add(q.lower())
def rename_item(p,n,paths):
    paired=parent(p).lower()==ROOT.lower()+'/notasvoz' and base(p).lower().endswith(('.wav','.txt'))
    n=safe_name(n);preflight(paths,'rename')
    if paired and n.lower().endswith(('.wav','.txt')):raise ValueError('Escribe nombre sin .wav/.txt')
    pairs=[]
    for q in paths:
        dst=join(parent(q),n+(base(q)[-4:] if paired else ''))
        check(dst);available(dst)
        if fixed_chem(dst):raise ValueError('Nombre reservado por Quimica')
        pairs.append((q,dst))
    done=[]
    try:
        for q,d in pairs:
            os.rename(q,d);done.append((q,d))
        sync()
    except Exception:
        for q,d in reversed(done):
            try:os.rename(d,q)
            except Exception:pass
        sync();raise
def copy_tree(src,dst,progress,depth=0):
    if depth>MAX_DEPTH:raise ValueError('Demasiados niveles')
    if isdir(src):
        os.mkdir(dst)
        for n in os.listdir(src):copy_tree(join(src,n),join(dst,n),progress,depth+1)
    else:
        expected=stat(src)[6];total=0
        import hashlib
        h=hashlib.sha256()
        with open(src,'rb') as f,open(dst,'wb') as g:
            while True:
                b=f.read(4096)
                if not b:break
                h.update(b)
                if g.write(b)!=len(b):raise OSError('Escritura incompleta')
                total+=len(b)
                progress(len(b))
        if total!=expected or stat(dst)[6]!=total:raise OSError('Tamano copia incorrecto')
        v=hashlib.sha256()
        with open(dst,'rb') as f:
            while True:
                b=f.read(4096)
                if not b:break
                v.update(b)
                M5.update()
        if h.digest()!=v.digest():raise OSError('Copia SHA256 incorrecta')
def id_dir(folder,prefix):
    j=1
    while exists(join(folder,prefix+str(j))):j+=1
    p=join(folder,prefix+str(j))
    os.mkdir(p);return p
def transfer(paths,dest,kind,progress=lambda n:None):
    if kind not in ('copy','move'):raise ValueError('Operacion invalida')
    preflight(paths,kind,dest)
    if kind=='copy':
        total=sum(bytes_of(p) for p in paths)
        if total>capacity()[1]:raise ValueError('Espacio insuficiente')
    if kind=='move':
        done=[]
        try:
            for p in paths:
                target=join(dest,base(p));available(target)
                os.rename(p,target);done.append((p,target));sync()
        except Exception:
            for p,target in reversed(done):
                try:available(p);os.rename(target,p);sync()
                except Exception:pass
            raise
        return len(done)
    done=0
    for p in paths:
        target=join(dest,base(p))
        if kind=='copy':
            tmp=id_dir(dest,'.m5copy')
            try:
                payload=join(tmp,'data')
                copy_tree(p,payload,progress)
                sync();available(target);os.rename(payload,target);sync()
            finally:
                # The staging directory never contains the original.
                if exists(tmp):purge_tree(tmp);sync()
        done+=1
    return done
def setup_trash():
    p=trashdir()
    if not exists(p):os.mkdir(p);sync()
    if not isdir(p):raise ValueError('Papelera no disponible')
def trash_put(p,batch=None):
    walk_check(p);setup_trash()
    folder=id_dir(trashdir(),'t')
    meta={'path':p,'time':now(),'batch':batch}
    # Commit metadata before moving original; no risk of overwriting.
    with open(join(folder,'meta.json'),'w') as f:json.dump(meta,f)
    sync()
    try:os.rename(p,join(folder,'data'));sync()
    except Exception:
        # Keep recovery metadata if rename occurred before an I/O failure.
        if not exists(join(folder,'data')):purge_tree(folder);sync()
        raise
def trash_entries():
    setup_trash();out=[];bad=0
    for n in sorted(os.listdir(trashdir())):
        p=join(trashdir(),n)
        try:
            if not n.startswith('t') or not n[1:].isdigit() or not isdir(p):raise ValueError('Entrada')
            with open(join(p,'meta.json')) as f:m=json.loads(f.read(2048))
            path=m['path'];t=m.get('time')
            if not valid_path(path) or protected(path) or not exists(join(p,'data')) or (t is not None and type(t)!=int):raise ValueError('Entrada')
            out.append((p,path,t,m.get('batch')))
        except Exception:bad+=1
    return out,bad
def expired(row,t):
    return t is not None and row[2] is not None and t-row[2]>=DAYS
def restore(row):
    folder,p,t=row[:3]
    check(p);check(parent(p),True)
    if not isdir(parent(p)):raise ValueError('No existe carpeta original')
    available(p)
    os.rename(join(folder,'data'),p);sync()
    os.remove(join(folder,'meta.json'));os.rmdir(folder);sync()
def trash_batch(paths):
    rows,bad=trash_entries()
    batch=1+max([0]+[r[3] for r in rows if type(r[3])==int])
    for p in paths:trash_put(p,batch)
def related(row,rows):
    p=row[1];b=row[3]
    if b is None or parent(p).lower()!=ROOT.lower()+'/notasvoz' or not base(p).lower().endswith(('.wav','.txt')):return [row]
    stem=p[:-4].lower()
    return [r for r in rows if r[3]==b and r[1][:-4].lower()==stem and r[1].lower().endswith(('.wav','.txt'))]
def restore_many(rows):
    for row in rows:
        p=row[1];check(p);check(parent(p),True)
        available(p)
    for row in rows:restore(row)
def trash_delete(row):
    p=row[0]
    if parent(p)!=trashdir() or not base(p).startswith('t') or not base(p)[1:].isdigit():raise ValueError('Entrada invalida')
    purge_tree(p);sync()
def txt(s,x,y,color=WHITE,bg=BG):
    lcd=M5.Lcd;lcd.setTextSize(1);lcd.setTextColor(color,bg);lcd.drawString(str(s),x,y)
def cut(s,n):
    return s if len(s)<=n else s[:n-3]+'...'
def lines_of(s,width=46):
    out=[]
    for l in str(s).replace('\r','').split('\n'):
        if not l:out.append('')
        while l:
            out.append(l[:width]);l=l[width:]
    return out
def event():
    # Physical A/B/C and touch; wait until finger released.
    while M5.Touch.getCount():M5.update();time.sleep_ms(15)
    while True:
        M5.update()
        if M5.BtnA.wasPressed():return (40,220)
        if M5.BtnB.wasPressed():return (160,220)
        if M5.BtnC.wasPressed():return (280,220)
        if M5.Touch.getCount():
            p=M5.Touch.getTouchPointRaw(0);x,y=p[0],p[1]
            while M5.Touch.getCount():M5.update();time.sleep_ms(15)
            return x,y
        time.sleep_ms(15)
def page(ui,title,lines):
    all_lines=[]
    for s in lines:all_lines.extend(lines_of(s))
    k=0
    while True:
        M5.Lcd.fillScreen(BG);txt(cut(title,42),8,8,CYAN)
        M5.Lcd.drawLine(8,26,312,26,0x40556b)
        for i,s in enumerate(all_lines[k:k+9]):txt(s,8,36+18*i)
        ui.button('< A',8,204,65,30);ui.button('B VOLVER',85,204,150,30);ui.button('C >',247,204,65,30)
        x,y=event()
        if y>=204:
            if x<80:k=max(0,k-9)
            elif x>=240:k=min(max(0,(len(all_lines)-1)//9)*9,k+9)
            else:return
def error(ui,e):page(ui,'OPERACION NO COMPLETADA',[str(e),'Los archivos no sobrescritos se conservan.','Revisa la lista actual.'])
def confirm(ui,title,lines,action):
    # Information is not a button; confirmation is a distinct action.
    M5.Lcd.fillScreen(BG);txt(cut(title,43),8,8,GOLD)
    flat=[]
    for s in lines:flat.extend(lines_of(s))
    for i,s in enumerate(flat[:9]):txt(s,8,34+18*i)
    ui.button('CANCELAR',8,204,143,30)
    ui.button(action,166,204,146,30,0x784238)
    x,y=event()
    while y<204:x,y=event()
    return x>=166
def preview(ui,p):
    if protected(p) or isdir(p) or not base(p).lower().endswith(TEXT_EXT):raise ValueError('Vista solo para texto/JSON permitido')
    pos=0;offsets=[0]
    with open(p,'rb') as f:
        while True:
            f.seek(offsets[pos]);b=f.read(300)
            if not b and pos:pos-=1;continue
            # Split at newline when possible; avoid chopping UTF-8 bytes.
            if len(b)==300:
                k=b.rfind(b'\n')
                if k>120:b=b[:k+1]
                else:
                    k=len(b)-1
                    while k>=0 and b[k]&192==128:k-=1
                    if k>=0 and b[k]>=192:b=b[:k]
            try:s=b.decode('utf-8')
            except Exception:
                s=''.join(chr(c) if 32<=c<127 or c in (10,13,9) else '?' for c in b)
            body=lines_of(s,46)
            # fit screen; shrink bytes until wrapped lines fit, preserving character boundary.
            while len(body)>9 and len(b)>1:
                k=len(b)-1
                while k>0 and b[k]&192==128:k-=1
                b=b[:k]
                try:s=b.decode('utf-8')
                except Exception:s=''.join(chr(c) if c<128 else '?' for c in b)
                body=lines_of(s,46)
            end=offsets[pos]+len(b);more=end<stat(p)[6]
            M5.Lcd.fillScreen(BG);txt(cut(base(p),35),8,8,CYAN);txt(str(pos+1),285,8)
            for i,l in enumerate(body):txt(l,8,36+i*18)
            ui.button('< A',8,204,65,30);ui.button('B VOLVER',85,204,150,30);ui.button('C >',247,204,65,30)
            x,y=event()
            if y>=204:
                if x<80:pos=max(0,pos-1)
                elif x>=240 and more and len(b):
                    if pos+1==len(offsets):offsets.append(end)
                    pos+=1
                elif 80<=x<240:return
def details(ui,p):
    s=stat(p)
    data=[display_name(p),p,'Tipo: '+('Carpeta' if s[0]&0x4000 else 'Archivo'),'Tamano: '+fmt(bytes_of(p)),'Modificado: '+date(s[8])]
    if protected(p):data.append('PROTEGIDO: solo consulta')
    elif fixed_chem(p):data.append('Nombre y ruta usados por Quimica')
    page(ui,'DETALLES',data)
def display_name(p):
    n=base(p);l=n.lower()
    if parent(p)==ROOT:
        return {'m5chem':'Quimica (M5Chem)','notasvoz':'Notas de voz (NotasVoz)','m5_signed_apps':'Apps firmadas (solo lectura)'}.get(l,n)
    # Display the molecule's real saved label, retaining its backing filename.
    if fixed_chem(p):
        try:
            if l.startswith('thermo'):
                with open(p) as f:m=json.loads(f.read(16001))
                return 'Termo: '+str(m.get('name',n))+' ['+n+']'
            with open(p) as f:m=json.loads(f.read(24001))
            if l.startswith('r'):return 'Reac: '+str(m.get('reaction',{}).get('name',n))+' ['+n+']'
            return str(m.get('name',n))+' ['+n+']'
        except Exception:pass
    return n
def destination(ui,start):
    p=start
    while True:
        names=sorted(n for n in os.listdir(p) if not protected(join(p,n),True) and isdir(join(p,n)))
        i=ui.choose(cut(p,42),['Usar esta carpeta','.. Subir','Nueva carpeta']+names)
        if i is None:return None
        if i==0:return p
        if i==1:p=parent(p) if p!=ROOT else ROOT
        elif i==2:
            n=ui.keyboard('Nombre de carpeta',False)
            if n:make_folder(p,n)
        else:p=join(p,names[i-3])
def storage(ui):
    total,free=capacity();used=total-free
    M5.Lcd.fillScreen(BG);txt('CAPACIDAD microSD',8,8,CYAN)
    for i,s in enumerate(['Total: '+fmt(total),'Usado: '+fmt(used),'Libre: '+fmt(free)]):txt(s,8,42+i*24)
    M5.Lcd.fillRect(8,124,304,16,0x40556b)
    if total and used>0:M5.Lcd.fillRect(8,124,min(304,int(304*used/total)),16,0x31a77a)
    try:txt('Papelera: '+fmt(bytes_of(trashdir())),8,157,MUTED)
    except Exception:pass
    ui.button('B VOLVER',85,204,150,30)
    while True:
        x,y=event()
        if y>=204 and 80<=x<240:return
def trash_ui(ui):
    while True:
        rows,bad=trash_entries()
        opts=['Vaciar papelera','Limpiar >15 dias']
        for row in rows:opts.append(cut(base(row[1]),27)+' '+(date(row[2])[:10] if row[2] is not None else 'Sin fecha'))
        if bad:opts.append('Entradas incompletas: '+str(bad))
        k=ui.choose('PAPELERA (%d)'%len(rows),opts)
        if k is None:return
        try:
            if k<=1:
                if k==1 and now() is None:page(ui,'RELOJ NO VALIDO',['No se puede determinar la antiguedad.']);continue
                targets=rows if k==0 else [r for r in rows if expired(r,now())]
                if not targets:page(ui,'PAPELERA',['No hay archivos para eliminar.']);continue
                if confirm(ui,'BORRADO DEFINITIVO',[str(len(targets))+' entradas','No se pueden recuperar.'],'ELIMINAR'):
                    ui.screen('Vaciando papelera...')
                    for row in targets:trash_delete(row)
            elif k-2>=len(rows):page(ui,'ENTRADAS INCOMPLETAS',['Se conservan para no perder datos.','No se eliminan automaticamente.'])
            else:
                r=rows[k-2]
                j=ui.choose(cut(base(r[1]),42),['Detalles','Restaurar','Eliminar definitivamente'])
                if j==0:page(ui,'PAPELERA',[r[1],date(r[2]) if r[2] is not None else 'Sin fecha','Tamano: '+fmt(bytes_of(join(r[0],'data')))])
                elif j==1:
                    targets=related(r,rows)
                    if confirm(ui,'RESTAURAR',[x[1] for x in targets]+['No se sustituye ningun archivo.'],'RESTAURAR'):restore_many(targets)
                elif j==2:
                    targets=related(r,rows)
                    if confirm(ui,'BORRADO DEFINITIVO',[x[1] for x in targets]+['No se puede recuperar.'],'ELIMINAR'):
                        for x in targets:trash_delete(x)
        except Exception as e:error(ui,e)
def operation(ui,paths,k):
    paths=expand(paths)
    if not paths:return
    if k==0:
        p=paths[0];page(ui,'SELECCION',[str(len(paths))+' archivos/carpetas']+[base(x) for x in paths]);return
    if k==1:
        if confirm(ui,'MOVER A PAPELERA',[str(len(paths))+' archivos/carpetas']+[cut(base(x),44) for x in paths[:5]]+['Podras restaurarlos.'],'PAPELERA'):
            preflight(paths,'trash')
            ui.screen('Moviendo a papelera...')
            trash_batch(paths)
    elif k in (2,3):
        dest=destination(ui,ROOT)
        if dest is None:return
        kind='copy' if k==2 else 'move'
        if confirm(ui,'COPIAR' if k==2 else 'MOVER',[str(len(paths))+' archivos/carpetas','Destino: '+dest,'No se sobrescribe ningun archivo.'],'COPIAR' if k==2 else 'MOVER'):
            progress=[0,0]
            def tick(n):
                progress[0]+=n
                if progress[0]-progress[1]>=262144:
                    progress[1]=progress[0];ui.screen('Copiados: '+fmt(progress[0]));M5.update()
            ui.screen('Procesando...')
            count=transfer(paths,dest,kind,tick)
            page(ui,'OPERACION COMPLETA',[str(count)+' archivos/carpetas','Destino: '+dest])
def ordenar(p,mode,rev,ui):
    names=[n for n in os.listdir(p) if not n.startswith('.')]
    if mode=='Nombre':return sorted(names,key=lambda n:n.lower(),reverse=rev)
    ui.screen('Ordenando '+mode+'...')
    data=[]
    for n in names:
        f=join(p,n)
        try:s=bytes_of(f) if mode=='Tamano' else stat(f)[8]
        except Exception:s=-1
        data.append((s,n))
    data.sort(reverse=rev)
    return [n for s,n in data]
def browser(ui):
    path=ROOT;selected=set();idx=0;mode='Nombre';rev=False
    names=None;sizes={}
    while True:
        try:
            if names is None:
                names=ordenar(path,mode,rev,ui);sizes={};idx=min(idx,max(0,(len(names)-1)//5));selected=set(n for n in selected if n in names)
            M5.Lcd.fillScreen(BG)
            ui.button('SUBIR',5,4,48,22)
            txt(cut(path,33),60,7,CYAN);txt('%d/%d'%(idx+1,max(1,(len(names)+4)//5)),272,7,MUTED)
            txt('%d archivos | %d marcados'%(len(names),len(selected)),8,28,MUTED)
            for i,n in enumerate(names[idx*5:idx*5+5]):
                p=join(path,n);y=44+31*i
                s=stat(p);d=bool(s[0]&0x4000)
                color=0x25445a if n in selected else 0x203341
                M5.Lcd.fillRect(5,y,310,29,color)
                lock=protected(p)
                txt('X' if lock else ('[x]' if n in selected else '[ ]'),9,y+7,GOLD if lock else WHITE,color)
                txt(cut(display_name(p),43),34,y+2,GOLD if d else WHITE,color)
                if p not in sizes:
                    try:sizes[p]=bytes_of(p) if d else s[6]
                    except Exception:sizes[p]=None
                z=sizes[p]
                txt(('DIR ' if d else '')+('N/D' if z is None else fmt(z))+(' | Protegido' if lock else ''),34,y+16,MUTED,color)
            ui.button('< A',8,204,65,30);ui.button('B OPCIONES',85,204,150,30);ui.button('C >',247,204,65,30)
            x,y=event()
            if y<27 and x<55:
                if path==ROOT:return
                path=parent(path);selected=set();idx=0;names=None;continue
            if y>=204:
                if x<80:idx=max(0,idx-1);continue
                if x>=240:idx=min(max(0,(len(names)-1)//5),idx+1);continue
                opt=ui.choose('OPCIONES',['Acciones seleccion','Seleccionar todo','Limpiar seleccion','Nueva carpeta','Ordenar','Capacidad SD','Papelera','Subir / Salir','Actualizar'])
                if opt==0:
                    if not selected:page(ui,'SELECCION',['Marca archivos tocando [ ].'])
                    else:
                        paths=[join(path,n) for n in sorted(selected)]
                        opts=['Ver seleccion','Mover a papelera','Copiar','Mover']
                        if len(paths)==1:opts+=['Renombrar','Detalles']
                        k=ui.choose('ACCIONES (%d)'%len(selected),opts)
                        if k is not None:
                            if k==4:
                                p=paths[0];paired=parent(p).lower()==ROOT.lower()+'/notasvoz' and base(p).lower().endswith(('.wav','.txt'))
                                n=ui.keyboard('Nombre sin .wav/.txt' if paired else 'Nuevo nombre',False)
                                if n and confirm(ui,'RENOMBRAR',[base(q) for q in note_pair(p)]+['Nuevo: '+n],'RENOMBRAR'):rename_item(p,n,note_pair(p))
                            elif k==5:details(ui,paths[0])
                            else:operation(ui,paths,k)
                            selected=set();names=None
                elif opt==1:selected=set(n for n in names if not protected(join(path,n)))
                elif opt==2:selected=set()
                elif opt==3:
                    n=ui.keyboard('Nombre de carpeta',False)
                    if n:make_folder(path,n);names=None
                elif opt==4:
                    k=ui.choose('ORDENAR',['Nombre A-Z','Nombre Z-A','Tamano mayor','Tamano menor','Fecha reciente','Fecha antigua'])
                    if k is not None:mode=('Nombre','Tamano','Fecha')[k//2];rev=k in (1,2,4);idx=0;names=None
                elif opt==5:storage(ui)
                elif opt==6:trash_ui(ui);names=None
                elif opt==7:
                    if path==ROOT:return
                    path=parent(path);selected=set();idx=0;names=None
                elif opt==8:names=None
                continue
            if 44<=y<199:
                i=(y-44)//31+idx*5
                if i>=len(names):continue
                n=names[i];p=join(path,n)
                if x<32:
                    if protected(p):page(ui,'PROTEGIDO',['Carpeta o archivo protegido.','Gestiona su contenido permitido o usa Builder para las apps.'])
                    elif n in selected:selected.remove(n)
                    else:selected.add(n)
                    continue
                if isdir(p):
                    path=p;idx=0;selected=set();names=None;continue
                k=ui.choose(cut(base(p),42),['Detalles','Ver texto','Renombrar','Mover a papelera','Copiar','Mover'])
                if k==0:details(ui,p)
                elif k==1:preview(ui,p)
                elif k==2:
                    n=ui.keyboard('Nombre nuevo (nota sin ext.)' if len(note_pair(p))>1 or parent(p).lower()==ROOT.lower()+'/notasvoz' else 'Nuevo nombre con extension',False)
                    if n and confirm(ui,'RENOMBRAR',[base(q) for q in note_pair(p)]+['Nuevo: '+n],'RENOMBRAR'):rename_item(p,n,note_pair(p));names=None
                elif k in (3,4,5):operation(ui,[p],k-2);names=None
        except Exception as e:
            error(ui,e);names=None;selected=set()
            try:os.listdir(path)
            except Exception:path=ROOT;idx=0
def ejecutar():
    import wifi_v15 as ui
    import core_payload as core
    try:
        if not core.mount_sd():
            page(ui,'MICROSD NO DISPONIBLE',['Monta la tarjeta desde Builder.']);return
        try:rows,bad=trash_entries()
        except OSError:rows=[]
        old=[r for r in rows if expired(r,now())]
        if old and confirm(ui,'PAPELERA: MAS DE 15 DIAS',[str(len(old))+' entradas caducadas.','Eliminar definitivamente?','Cancelar conserva los archivos.'],'ELIMINAR'):
            for r in old:trash_delete(r)
        while True:
            k=ui.choose('GESTOR SD V0.1',['Explorar microSD','Capacidad SD','Papelera','Ayuda'])
            if k is None:return
            try:
                if k==0:browser(ui)
                elif k==1:storage(ui)
                elif k==2:trash_ui(ui)
                elif k==3:page(ui,'GESTOR SD',['Toca nombre para abrir. Marca [ ] para seleccionar.','B: opciones. A/C: pagina. SUBIR: carpeta anterior.','Carpetas: marca y usa B para copiar, mover o borrar.','Notas WAV/TXT se gestionan juntas.','Papelera: recuperar o borrar; aviso a los 15 dias.','Apps y archivos criticos protegidos.','No se sustituye ningun archivo.'])
            except Exception as e:error(ui,e)
            gc.collect()
    except Exception as e:error(ui,e)
