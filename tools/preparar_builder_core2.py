import os,json,hashlib
from pathlib import Path
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import ec,utils
PUBLIC=bytes.fromhex('04acb5836c64274024f7905abe43aa880ba9e4cd653223e7854e3f455697944a61b7100c09fd07a2396e7e91a5485ca474a811bac2ba5b7a2e699be49e26035181')
root=Path('core2/builder/releases/latest')
pending=Path('core2/builder/pending')
pub=ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(),PUBLIC)
def verify(raw,sig):
    if len(sig)!=64: raise ValueError('Signature size')
    pub.verify(utils.encode_dss_signature(int.from_bytes(sig[:32],'big'),int.from_bytes(sig[32:],'big')),raw,ec.ECDSA(hashes.SHA256()))
rev=0
if (root/'manifest.json').exists():
    raw=(root/'manifest.json').read_bytes()
    verify(raw,bytes.fromhex((root/'manifest.sig').read_text()))
    old=json.loads(raw)
    rev=old['revision']
    for a in old['files']:
        b=(root/a['name']).read_bytes()
        if len(b)!=a['bytes'] or hashlib.sha256(b).hexdigest()!=a['sha256']: raise ValueError('Previous release corrupt')
import re
version=os.environ['BUILDER_VERSION']
if not re.fullmatch(r'[0-9]+\.[0-9]+[a-z]?',version): raise ValueError('Version')
files=[]
payload={}
names=['core_payload.py','wifi_v15.py','builder_categories.py','builder_storage.py']
for name in names:
    p=pending/name
    if p.is_symlink(): raise ValueError('Symlink')
    b=p.read_bytes()
    if not 0<len(b)<=32768: raise ValueError('Size')
    compile(b.decode(),name,'exec')
    payload[name]=b
    files.append(dict(name=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
raw=(json.dumps(dict(schema=1,device='core2',kind='builder',revision=rev+1,version=version,files=files),indent=2)+'\n').encode()
key=serialization.load_pem_private_key(os.environ['M5_SIGNING_KEY'].encode(),password=os.environ['M5_SIGNING_PASSWORD'].encode())
if key.public_key().public_bytes(serialization.Encoding.X962,serialization.PublicFormat.UncompressedPoint)!=PUBLIC: raise ValueError('Key')
r,s=utils.decode_dss_signature(key.sign(raw,ec.ECDSA(hashes.SHA256())))
sig=r.to_bytes(32,'big')+s.to_bytes(32,'big')
verify(raw,sig)
root.mkdir(parents=True,exist_ok=True)
for name,b in payload.items(): (root/name).write_bytes(b)
(root/'manifest.json').write_bytes(raw)
(root/'manifest.sig').write_text(sig.hex()+'\n')
