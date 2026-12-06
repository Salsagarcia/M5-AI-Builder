# Core2 backup V0.1: selected user files, no credentials or restore.
import M5, os, json, hashlib, binascii
BASE='/flash/m5_ai_builder'
GROUPS=('local_apps','libraries','inbox')
def digest(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        while True:
            b=f.read(1024)
            if not b: break
            h.update(b)
    return binascii.hexlify(h.digest()).decode()
def safe(n):
    return 0<len(n)<=64 and not n.startswith('.') and all(c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-' for c in n) and not any(k in n.lower() for k in ('key','secret','password','credential','psk','wifi'))
def backup(ui):
    if ui.choose('SD sin cifrar',['Confirmar copia','Cancelar'])!=0: return True
    try:
        os.statvfs('/sd')
        root='/sd/m5_backups'
        try: os.mkdir(root)
        except OSError: pass
        n=1
        names=os.listdir(root)
        while 'backup_%03d'%n in names or 'backup_%03d.partial'%n in names: n+=1
        dst=root+'/backup_%03d'%n
        tmp=dst+'.partial'
        os.mkdir(tmp)
        entries=[]
        for group in GROUPS:
            src=BASE+'/'+group
            try: names=os.listdir(src)
            except OSError: continue
            os.mkdir(tmp+'/'+group)
            for name in sorted(names):
                if not safe(name): continue
                if group=='libraries' and not (name.startswith('m5lib_') and name.endswith('.py')): continue
                if group=='local_apps' and not name.endswith('.py'): continue
                if group=='inbox' and not name.endswith(('.txt','.csv','.json','.py','.bin')): continue
                p=src+'/'+name
                st=os.stat(p)
                if st[0]&0x4000: continue
                q=tmp+'/'+group+'/'+name
                expected=digest(p)
                with open(p,'rb') as f,open(q,'wb') as g:
                    while True:
                        b=f.read(1024)
                        if not b: break
                        g.write(b)
                if digest(q)!=expected or os.stat(q)[6]!=st[6]: raise ValueError('Copia incorrecta: '+name)
                entries.append({'group':group,'name':name,'bytes':st[6],'sha256':expected})
        with open(tmp+'/manifest.json','w') as f:
            json.dump({'schema':1,'device':'core2','files':entries},f)
        if hasattr(os,'sync'): os.sync()
        os.rename(tmp,dst)
        if hasattr(os,'sync'): os.sync()
        ui.choose('COPIA COMPLETADA',[dst.split('/')[-1],'%d archivos verificados'%len(entries),'SD / m5_backups','Volver'])
    except Exception as e:
        ui.choose('COPIA NO COMPLETADA',[str(e)[:40],'Revisar SD y espacio','Volver'])
    return True

def inspect(ui,restore=False):
    root='/sd/m5_backups'
    names=sorted(n for n in os.listdir(root) if n.startswith('backup_') and n[7:].isdigit())
    k=ui.choose('Elegir copia',names+['Volver'])
    if k is None or k>=len(names): return
    base=root+'/'+names[k]
    with open(base+'/manifest.json') as f: m=json.load(f)
    if m.get('schema')!=1 or m.get('device')!='core2': raise ValueError('Manifiesto incompatible')
    entries=m['files']
    good=[]
    bad=0
    for a in entries:
        try:
            g,n=a['group'],a['name']
            if g not in GROUPS or not safe(n): raise ValueError('Nombre invalido')
            p=base+'/'+g+'/'+n
            if os.stat(p)[6]!=a['bytes'] or digest(p)!=a['sha256']: raise ValueError('Hash')
            good.append(a)
        except Exception: bad+=1
    if not restore:
        ui.choose('VERIFICACION',['Correctos: %d'%len(good),'Incorrectos: %d'%bad,'Volver'])
        return
    # All recovered files go to inbox; never auto-load code.
    k=ui.choose('Recuperar a recibidos',[a['group']+'/'+a['name'] for a in good]+['Volver'])
    if k is None or k>=len(good): return
    a=good[k]
    if ui.choose('Copia no firmada',['Recuperar a inbox','Cancelar'])!=0: return
    inbox=BASE+'/inbox'
    try: os.mkdir(inbox)
    except OSError: pass
    n=a['name']
    if n in os.listdir(inbox): raise ValueError('Destino ya existe')
    tmp=inbox+'/.restore'
    if '.restore' in os.listdir(inbox): raise ValueError('Temporal previo existe')
    try:
        with open(base+'/'+a['group']+'/'+n,'rb') as f,open(tmp,'wb') as g:
            while True:
                b=f.read(1024)
                if not b: break
                g.write(b)
        if digest(tmp)!=a['sha256'] or os.stat(tmp)[6]!=a['bytes']: raise ValueError('Hash incorrecto')
        os.rename(tmp,inbox+'/'+n)
        if hasattr(os,'sync'): os.sync()
        ui.choose('RECUPERADO',[n,'SHA256 OK','En recibidos','Volver'])
    finally:
        try: os.remove(tmp)
        except OSError: pass

def ejecutar():
    M5.begin()
    import wifi_v15 as ui
    while True:
        k=ui.choose('COPIA V0.2',['Copiar archivos a SD','Verificar copia','Recuperar archivo','Volver'])
        if k is None or k==3: return True
        try:
            if k==0: backup(ui)
            else: inspect(ui,k==2)
        except Exception as e: ui.choose('ERROR',[str(e)[:40],'Volver'])
