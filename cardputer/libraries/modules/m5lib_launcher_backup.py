import os,gc,json,time,M5,hashlib,binascii
from m5lib_storage import Storage,exists,join,mkdir,copyfile,sync
from cp_catalogo_v08a import hash_archivo
VERSION='0.3'
ROOTS={'apps':'/flash/apps','libs':'/flash/m5_libs','data':'/flash/m5_data','config':'/flash'}
CONFIG=('m5_hardware.json','launcher_mode.txt')
def allowed(group,n):
    if not n or n in ('.','..') or '/' in n or chr(92) in n or chr(0) in n: return False
    if group=='config': return n in CONFIG
    if group=='apps': return n.endswith('.py') or n.endswith('.py.deps.json')
    if group=='libs': return n.startswith('m5lib_') and n.endswith('.py')
    return not n.endswith(('.m5part','.new'))
def walk(path,prefix='',depth=0):
    if depth>12: raise ValueError('Demasiados niveles')
    for n in sorted(os.listdir(path)):
        p=join(path,n); rel=prefix+n
        if os.stat(p)[0]&0x4000:
            yield from walk(p,rel+'/',depth+1)
        elif allowed('data',n): yield rel
def target(root,rel,create=False):
    parts=rel.split('/')
    if len(parts)>13: raise ValueError('Ruta larga')
    for i,n in enumerate(parts):
        root=join(root,n)
        if create and i<len(parts)-1 and not exists(root): mkdir(root)
    return root
class Cancelled(Exception): pass
def progress(phase,name,count,total,done,size,start):
    M5.update()
    if M5.BtnA.wasPressed(): raise Cancelled()
    lcd=M5.Lcd; bg=0x102638
    lcd.fillScreen(bg); lcd.setTextSize(1); lcd.setTextColor(0xffffff,bg)
    lcd.drawString(phase,4,4)
    lcd.drawString(name[-35:],4,24)
    lcd.drawString('Archivos: %d/%d'%(count,total),4,44)
    lcd.drawString('%d/%d bytes'%(done,size),4,62)
    lcd.fillRect(4,82,232,10,0x354b5d)
    if size: lcd.fillRect(4,82,min(232,232*done//size),10,0x54c9ff)
    lcd.drawString('Tiempo: %d s'%(time.ticks_diff(time.ticks_ms(),start)//1000),4,100)
    lcd.drawString('G0 cancelar',4,120)
def files():
    for group,src in ROOTS.items():
        if not exists(src): continue
        names=walk(src) if group=='data' else (n for n in os.listdir(src) if allowed(group,n))
        for n in names:
            p=target(src,n); st=os.stat(p)
            if not st[0]&0x4000: yield group,n,p,st[6]
def backup(root):
    start=time.ticks_ms(); total=0; size=0
    progress('Inventario','',0,0,0,0,start)
    for g,n,p,length in files():
        total+=1; size+=length
        progress('Inventario',n,total,total,0,size,start)
    i=0
    while exists(root+'/backup_%03d'%i): i+=1
    dst=root+'/backup_%03d'%i; mkdir(dst)
    count=0; done=0
    for g in ROOTS: mkdir(dst+'/'+g)
    for g,n,p,length in files():
        q=target(dst+'/'+g,n,True)
        progress('Copiando',n,count,total,done,size,start)
        h=hashlib.sha256(); copied=0; last=time.ticks_ms()
        with open(p,'rb') as f, open(q,'wb') as out:
            while True:
                b=f.read(1024)
                if not b: break
                if out.write(b)!=len(b): raise OSError('Escritura parcial')
                h.update(b); copied+=len(b)
                M5.update()
                if M5.BtnA.wasPressed(): raise Cancelled()
                if time.ticks_diff(time.ticks_ms(),last)>=300:
                    progress('Copiando',n,count,total,done+copied,size,start)
                    last=time.ticks_ms()
        if copied!=length: raise ValueError('Archivo cambiado')
        digest=binascii.hexlify(h.digest()).decode()
        progress('Verificando',n,count,total,done+copied,size,start)
        v=hashlib.sha256(); last=time.ticks_ms()
        with open(q,'rb') as f:
            while True:
                b=f.read(1024)
                if not b: break
                v.update(b); M5.update()
                if M5.BtnA.wasPressed(): raise Cancelled()
                if time.ticks_diff(time.ticks_ms(),last)>=300:
                    progress('Verificando',n,count,total,done+copied,size,start)
                    last=time.ticks_ms()
        if binascii.hexlify(v.digest()).decode()!=digest: raise ValueError('Hash incorrecto')
        with open(dst+'/index.jsonl','a') as f: f.write(json.dumps([g,n,digest])+'\n')
        done+=copied; count+=1; gc.collect()
    if count!=total or done!=size: raise ValueError('Inventario cambiado')
    if not total:
        with open(dst+'/index.jsonl','w') as f: pass
    progress('Sincronizando','',count,total,done,size,start)
    sync()
    with open(dst+'/complete','w') as f: f.write(str(count))
    sync()
    elegir('COPIA COMPLETA',[dst.split('/')[-1],'%d archivos'%count,'%d bytes'%done,'Volver'])
def records(src):
    with open(src+'/index.jsonl') as f:
        for line in f:
            g,n,h=json.loads(line)
            if g not in ROOTS or (g!='data' and not allowed(g,n)) or not allowed(g,n.split('/')[-1]): raise ValueError('Ruta invalida')
            p=target(src+'/'+g,n)
            if hash_archivo(p)!=h: raise ValueError('Hash incorrecto')
            yield g,n,h,p
def restore(src):
    start=time.ticks_ms()
    with open(src+'/complete') as f: expected=int(f.read())
    count=0
    for g,n,h,p in records(src):
        count+=1
        progress('Verificando copia',n,count,expected,count,expected,start)
    if count!=expected: raise ValueError('Copia incompleta')
    k=elegir('RESTAURAR AUSENTES',['Datos','Configuracion','Bibliotecas firmadas','Apps firmadas','Volver'])
    if k is None or k==4: return
    group=('data','config','libs','apps')[k]
    if elegir('CONFIRMAR RESTAURACION',['Cancelar','Solo archivos ausentes'])!=1: return
    trusted={}
    if group in ('libs','apps'):
        import cp_catalogo_v08a as cat
        entries=libcatalog() if group=='libs' else cat.validar(cat.descarga('releases/latest/manifest.json',8192),cat.descarga('releases/latest/manifest.sig',256))
        trusted={a['name']+'.py':a for a in entries}
        del entries
    restored=0; skipped=0; count=0
    for g,n,h,p in records(src):
        count+=1
        progress('Restaurando',n,count,expected,count,expected,start)
        if g!=group: continue
        q=target(ROOTS[g],n,True)
        if exists(q): skipped+=1; continue
        if g in ('libs','apps'):
            a=trusted.get(n)
            if a is None or a['sha256']!=h: skipped+=1; continue
            if g=='apps':
                # Require all declared dependencies to match current signed library entries.
                deps=a.get('dependencies')
                if deps is None: skipped+=1; continue
                libs={b['name']:b for b in libcatalog()} if deps else {}
                ok=True
                for d in deps:
                    b=libs.get(d['name']); lp='/flash/m5_libs/'+d['name']+'.py'
                    if b is None or versionnum(b['version'])<versionnum(d['min_version']) or not exists(lp) or hash_archivo(lp)!=b['sha256']: ok=False; break
                if not ok: skipped+=1; continue
        elif g=='config':
            if n=='launcher_mode.txt':
                with open(p) as f: valid=f.read(32).strip() in ('menu','keyboard')
            else:
                from m5lib_hardware import load
                valid=load(p)[1]==p
            if not valid: skipped+=1; continue
        tmp=q+'.restorepart'
        if exists(tmp): skipped+=1; continue
        copyfile(p,tmp)
        if hash_archivo(tmp)!=h:
            os.remove(tmp); raise ValueError('Hash restauracion')
        os.rename(tmp,q); sync()
        restored+=1
        if g=='apps':
            # Rebuild receipt from authenticated catalog, never from SD.
            receipt=q+'.deps.json'
            if not exists(receipt):
                with open(receipt,'w') as f: json.dump({'sha256':h,'dependencies':a['dependencies']},f)
                sync()
    elegir('RESTAURACION',['Nuevos: %d'%restored,'Omitidos: %d'%skipped,'Volver'])
def versionnum(v):
    nums=[int(x) for x in v.split('.')]
    while len(nums)>1 and nums[-1]==0: nums.pop()
    return tuple(nums)
def menu():
    s=Storage()
    try:
        s.mount()
        root='/sd/m5_backups'
        if not exists(root): mkdir(root)
        while True:
            k=elegir('COPIAS DE SEGURIDAD',['Crear copia','Verificar / restaurar','Volver'])
            if k is None or k==2: return
            if k==0: backup(root)
            else:
                names=sorted(n for n in os.listdir(root) if n.startswith('backup_') and exists(join(root,n)+'/complete'))
                i=elegir('COPIAS COMPLETAS',names or ['Sin copias'])
                if i is not None and names: restore(join(root,names[i]))
    except Cancelled: elegir('OPERACION CANCELADA',['Archivos existentes intactos','Volver'])
    except Exception as e: elegir('ERROR COPIA',[str(e)[:30],'Volver'])
    finally: s.close()
