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
def ejecutar():
    M5.begin()
    import wifi_v15 as ui
    if ui.choose('COPIA V0.1',['Copiar archivos a SD','Volver'])!=0: return True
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
