# Migracion OTA modular V0.1 - solo preflight, sin modificar arranque
import os,gc
OLD="import os, json, binascii, hashlib, gc, machine\nimport core_boot as boot\nBASE=boot.BASE\nROOT='https://raw.githubusercontent.com/Salsagarcia/M5-AI-Builder/main/'\nPREFIX='core2/builder/releases/latest/'\nFILES=('core_payload.py','wifi_v15.py')\ndef sha(b): return binascii.hexlify(hashlib.sha256(b).digest()).decode()\ndef read(p):\n    with open(p,'rb') as f: return f.read()\ndef validate(raw,sig):\n    import ecdsa_verify\n    key=binascii.unhexlify(read(BASE+'/trusted_public_key.hex').strip())\n    if not ecdsa_verify.verificar(raw,key,binascii.unhexlify(sig.strip())): raise ValueError('Firma invalida')\n    m=json.loads(raw)\n    if m.get('schema')!=1 or m.get('device')!='core2' or m.get('kind')!='builder': raise ValueError('Manifiesto incompatible')\n    if type(m.get('revision')) is not int or not 1<=m['revision']<2147483647: raise ValueError('Revision invalida')\n    if not isinstance(m.get('version'),str) or len(m['version'])>20: raise ValueError('Version invalida')\n    a=m['files']\n    if len(a)!=len(FILES) or set(x['name'] for x in a)!=set(FILES): raise ValueError('Archivos invalidos')\n    for x in a:\n        if type(x['bytes']) is not int or not 1<=x['bytes']<=32768 or len(x['sha256'])!=64: raise ValueError('Metadatos invalidos')\n    return m\ndef verify_slot(slot):\n    p=BASE+'/core_slot'+str(slot)\n    m=validate(read(p+'/manifest.json'),read(p+'/manifest.sig'))\n    for a in m['files']:\n        b=read(p+'/'+a['name'])\n        if len(b)!=a['bytes'] or sha(b)!=a['sha256']: raise ValueError('Slot corrupto')\n        del b\n    gc.collect(); return p\ndef write(p,b):\n    with open(p,'wb') as f: f.write(b)\n    if read(p)!=b: raise OSError('Escritura incorrecta')\ndef menu():\n    import wifi_v15 as ui\n    from github_transport_v06k import descargar\n    try:\n        if boot.pending(): raise ValueError('Confirma version primero')\n        ui.screen('Buscando actualizacion...')\n        raw=descargar(ROOT+PREFIX+'manifest.json',4096)\n        sig=descargar(ROOT+PREFIX+'manifest.sig',256)\n        m=validate(raw,sig)\n        if m['revision']<=boot.get('highest'):\n            ui.choose('Sin actualizacion nueva',[]); return\n        if ui.choose('Instalar '+m['version']+'?',['Cancelar','Instalar'])!=1: return\n        slot=2 if boot.active()==1 else 1\n        p=BASE+'/core_slot'+str(slot)\n        try: os.mkdir(p)\n        except OSError: pass\n        for a in m['files']:\n            b=descargar(ROOT+PREFIX+a['name'],a['bytes'])\n            if len(b)!=a['bytes'] or sha(b)!=a['sha256']: raise ValueError('Hash incorrecto')\n            compile(b.decode(),a['name'],'exec'); write(p+'/'+a['name'],b); del b; gc.collect()\n        write(p+'/manifest.json',raw); write(p+'/manifest.sig',sig)\n        verify_slot(slot)\n        if hasattr(os,'sync'): os.sync()\n        boot.put('highest',m['revision']); boot.put('attempt',0); boot.put('trial',slot)\n        machine.reset()\n    except Exception as e:\n        print(repr(e)); ui.choose('OTA: '+str(e)[:35],[])"
NEW="import os, json, binascii, hashlib, gc, machine\nimport core_boot as boot\nBASE=boot.BASE\nROOT='https://raw.githubusercontent.com/Salsagarcia/M5-AI-Builder/main/'\nPREFIX='core2/builder/releases/latest/'\nFILES=('core_payload.py','wifi_v15.py')\ndef sha(b): return binascii.hexlify(hashlib.sha256(b).digest()).decode()\ndef read(p):\n    with open(p,'rb') as f: return f.read()\ndef validate(raw,sig):\n    import ecdsa_verify\n    key=binascii.unhexlify(read(BASE+'/trusted_public_key.hex').strip())\n    if not ecdsa_verify.verificar(raw,key,binascii.unhexlify(sig.strip())): raise ValueError('Firma invalida')\n    m=json.loads(raw)\n    if m.get('schema')!=1 or m.get('device')!='core2' or m.get('kind')!='builder': raise ValueError('Manifiesto incompatible')\n    if type(m.get('revision')) is not int or not 1<=m['revision']<2147483647: raise ValueError('Revision invalida')\n    if not isinstance(m.get('version'),str) or len(m['version'])>20: raise ValueError('Version invalida')\n    a=m['files']\n    if not isinstance(a,list) or not 2<=len(a)<=16: raise ValueError('Archivos invalidos')\n    names=[x['name'] for x in a]\n    if len(set(names))!=len(names) or not set(FILES).issubset(set(names)): raise ValueError('Archivos invalidos')\n    for n in names:\n        if n in FILES: continue\n        if not isinstance(n,str) or not n.startswith('builder_') or not n.endswith('.py') or len(n)>40 or not all(c in 'abcdefghijklmnopqrstuvwxyz0123456789_' for c in n[:-3]): raise ValueError('Nombre invalido')\n    for x in a:\n        if type(x['bytes']) is not int or not 1<=x['bytes']<=32768 or len(x['sha256'])!=64 or not all(c in '0123456789abcdef' for c in x['sha256']): raise ValueError('Metadatos invalidos')\n    return m\ndef verify_slot(slot):\n    p=BASE+'/core_slot'+str(slot)\n    m=validate(read(p+'/manifest.json'),read(p+'/manifest.sig'))\n    names=set(a['name'] for a in m['files'])\n    for n in os.listdir(p):\n        if n.endswith(('.py','.mpy')) and n not in names: raise ValueError('Archivo no firmado')\n    for a in m['files']:\n        b=read(p+'/'+a['name'])\n        if len(b)!=a['bytes'] or sha(b)!=a['sha256']: raise ValueError('Slot corrupto')\n        del b\n    gc.collect(); return p\ndef write(p,b):\n    with open(p,'wb') as f: f.write(b)\n    if read(p)!=b: raise OSError('Escritura incorrecta')\ndef menu():\n    import wifi_v15 as ui\n    from github_transport_v06k import descargar\n    try:\n        if boot.pending(): raise ValueError('Confirma version primero')\n        ui.screen('Buscando actualizacion...')\n        raw=descargar(ROOT+PREFIX+'manifest.json',4096)\n        sig=descargar(ROOT+PREFIX+'manifest.sig',256)\n        m=validate(raw,sig)\n        if m['revision']<=boot.get('highest'):\n            ui.choose('Sin actualizacion nueva',[]); return\n        if ui.choose('Instalar '+m['version']+'?',['Cancelar','Instalar'])!=1: return\n        slot=2 if boot.active()==1 else 1\n        p=BASE+'/core_slot'+str(slot)\n        try: os.mkdir(p)\n        except OSError: pass\n        for n in os.listdir(p):\n            if n.endswith(('.py','.mpy')): os.remove(p+'/'+n)\n        for a in m['files']:\n            b=descargar(ROOT+PREFIX+a['name'],a['bytes'])\n            if len(b)!=a['bytes'] or sha(b)!=a['sha256']: raise ValueError('Hash incorrecto')\n            compile(b.decode(),a['name'],'exec'); write(p+'/'+a['name'],b); del b; gc.collect()\n        write(p+'/manifest.json',raw); write(p+'/manifest.sig',sig)\n        verify_slot(slot)\n        if hasattr(os,'sync'): os.sync()\n        boot.put('highest',m['revision']); boot.put('attempt',0); boot.put('trial',slot)\n        machine.reset()\n    except Exception as e:\n        print(repr(e)); ui.choose('OTA: '+str(e)[:35],[])\n"
def ejecutar():
    import core_boot as boot
    import core_ota as ota
    import wifi_v15 as ui
    import machine
    root=boot.BASE
    p=root+'/core_ota.py'
    backup=root+'/core_ota_v1_backup.txt'
    tmp=root+'/core_ota_migration.new'
    def sync():
        if hasattr(os,'sync'): os.sync()
    def exists(path):
        try: os.stat(path); return True
        except OSError: return False
    def stage(path,data):
        if exists(path): raise ValueError('Temporal o respaldo ya existe')
        with open(path,'wb') as f: f.write(data)
        sync()
        if ota.read(path)!=data: raise ValueError('Escritura incorrecta')
    try:
        if boot.active() not in (1,2) or boot.trial()!=0 or boot.get('attempt')!=0: raise ValueError('OTA no estable')
        actual=ota.read(p)
        if actual.strip()!=OLD.encode().strip(): raise ValueError('Fuente OTA distinta')
        ns={'__name__':'ota_candidate_test'}
        exec(compile(NEW,'core_ota_candidate.py','exec'),ns)
        for slot in (1,2):
            ota.verify_slot(slot); ns['verify_slot'](slot)
        if ui.choose('Migrar OTA compartido?',['Cancelar','Continuar'])!=1: return
        if ui.choose('Con cargador conectado?',['Cancelar','Instalar y reiniciar'])!=1: return
        x=root+'/ota_rename_test_a.tmp'; y=root+'/ota_rename_test_b.tmp'
        if exists(x) or exists(y): raise ValueError('Temporales existentes')
        stage(x,b'a'); stage(y,b'b')
        try:
            os.rename(x,y)
            if ota.read(y)!=b'a' or exists(x): raise ValueError('Rename no compatible')
        finally:
            for z in (x,y):
                if exists(z): os.remove(z)
        if exists(backup):
            if ota.read(backup)!=actual: raise ValueError('Respaldo distinto')
        else: stage(backup,actual)
        stage(tmp,NEW.encode())
        if ota.read(p)!=actual or boot.trial()!=0 or boot.get('attempt')!=0: raise ValueError('Estado cambiado')
        os.rename(tmp,p)
        sync()
        if ota.read(p)!=NEW.encode(): raise ValueError('Verificacion final fallo')
        ui.choose('OTA MODULAR INSTALADO',['Respaldo original OK','Reiniciar'])
        machine.reset()
    except Exception as e:
        ui.choose('MIGRACION DETENIDA',[repr(e)[:43],'No borrar respaldo'])
    finally: gc.collect()
