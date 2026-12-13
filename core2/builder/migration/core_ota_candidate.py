import os, json, binascii, hashlib, gc, machine
import core_boot as boot
BASE=boot.BASE
ROOT='https://raw.githubusercontent.com/Salsagarcia/M5-AI-Builder/main/'
PREFIX='core2/builder/releases/latest/'
FILES=('core_payload.py','wifi_v15.py')
def sha(b): return binascii.hexlify(hashlib.sha256(b).digest()).decode()
def read(p):
    with open(p,'rb') as f: return f.read()
def validate(raw,sig):
    import ecdsa_verify
    key=binascii.unhexlify(read(BASE+'/trusted_public_key.hex').strip())
    if not ecdsa_verify.verificar(raw,key,binascii.unhexlify(sig.strip())): raise ValueError('Firma invalida')
    m=json.loads(raw)
    if m.get('schema')!=1 or m.get('device')!='core2' or m.get('kind')!='builder': raise ValueError('Manifiesto incompatible')
    if type(m.get('revision')) is not int or not 1<=m['revision']<2147483647: raise ValueError('Revision invalida')
    if not isinstance(m.get('version'),str) or len(m['version'])>20: raise ValueError('Version invalida')
    a=m['files']
    if not isinstance(a,list) or not 2<=len(a)<=16: raise ValueError('Archivos invalidos')
    names=[x['name'] for x in a]
    if len(set(names))!=len(names) or not set(FILES).issubset(set(names)): raise ValueError('Archivos invalidos')
    for n in names:
        if n in FILES: continue
        if not isinstance(n,str) or not n.startswith('builder_') or not n.endswith('.py') or len(n)>40 or not all(c in 'abcdefghijklmnopqrstuvwxyz0123456789_' for c in n[:-3]): raise ValueError('Nombre invalido')
    for x in a:
        if type(x['bytes']) is not int or not 1<=x['bytes']<=32768 or len(x['sha256'])!=64 or not all(c in '0123456789abcdef' for c in x['sha256']): raise ValueError('Metadatos invalidos')
    return m
def verify_slot(slot):
    p=BASE+'/core_slot'+str(slot)
    m=validate(read(p+'/manifest.json'),read(p+'/manifest.sig'))
    names=set(a['name'] for a in m['files'])
    for n in os.listdir(p):
        if n.endswith(('.py','.mpy')) and n not in names: raise ValueError('Archivo no firmado')
    for a in m['files']:
        b=read(p+'/'+a['name'])
        if len(b)!=a['bytes'] or sha(b)!=a['sha256']: raise ValueError('Slot corrupto')
        del b
    gc.collect(); return p
def write(p,b):
    with open(p,'wb') as f: f.write(b)
    if read(p)!=b: raise OSError('Escritura incorrecta')
def menu():
    import wifi_v15 as ui
    from github_transport_v06k import descargar
    try:
        if boot.pending(): raise ValueError('Confirma version primero')
        ui.screen('Buscando actualizacion...')
        raw=descargar(ROOT+PREFIX+'manifest.json',4096)
        sig=descargar(ROOT+PREFIX+'manifest.sig',256)
        m=validate(raw,sig)
        if m['revision']<=boot.get('highest'):
            ui.choose('Sin actualizacion nueva',[]); return
        if ui.choose('Instalar '+m['version']+'?',['Cancelar','Instalar'])!=1: return
        slot=2 if boot.active()==1 else 1
        p=BASE+'/core_slot'+str(slot)
        try: os.mkdir(p)
        except OSError: pass
        for n in os.listdir(p):
            if n.endswith(('.py','.mpy')): os.remove(p+'/'+n)
        for a in m['files']:
            b=descargar(ROOT+PREFIX+a['name'],a['bytes'])
            if len(b)!=a['bytes'] or sha(b)!=a['sha256']: raise ValueError('Hash incorrecto')
            compile(b.decode(),a['name'],'exec'); write(p+'/'+a['name'],b); del b; gc.collect()
        write(p+'/manifest.json',raw); write(p+'/manifest.sig',sig)
        verify_slot(slot)
        if hasattr(os,'sync'): os.sync()
        boot.put('highest',m['revision']); boot.put('attempt',0); boot.put('trial',slot)
        machine.reset()
    except Exception as e:
        print(repr(e)); ui.choose('OTA: '+str(e)[:35],[])
