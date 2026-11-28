import M5,time
from hardware import MatrixKeyboard
def crypto_report():
    import os
    rows=[]
    for name in ('espnow','cryptolib','hashlib','ssl','bluetooth','ucryptolib','cryptography','ecdsa','curve25519','mbedtls'):
        try:
            m=__import__(name)
            rows.append(name+': OK')
            for attr in ('ESPNow','AES','aes','sha256','SSLContext','BLE','X25519PrivateKey','x25519','ECDH'):
                if hasattr(m,attr): rows.append('  '+attr)
        except ImportError: rows.append(name+': NO')
        except Exception: rows.append(name+': ERROR')
    try:
        rows.append('urandom: '+('OK' if len(os.urandom(32))==32 else 'ERROR'))
    except Exception: rows.append('urandom: ERROR')
    return rows
def ejecutar():
    M5.begin()
    rows=crypto_report(); page=0; kb=MatrixKeyboard()
    try:
        while True:
            M5.Lcd.fillScreen(0x102638); M5.Lcd.setTextSize(1); M5.Lcd.setTextColor(0xffffff,0x102638)
            M5.Lcd.drawString('Crypto '+str(page+1)+'/'+str((len(rows)+4)//5),4,2)
            for i,s in enumerate(rows[page*5:page*5+5]): M5.Lcd.drawString(s,4,20+i*17)
            M5.Lcd.drawString('ENTER siguiente / G0 salir',4,115)
            while True:
                M5.update(); kb.tick()
                if M5.BtnA.wasPressed(): return
                if kb.is_pressed():
                    k=kb.get_key()
                    if k in (10,13):
                        while kb.is_key_pressed(k):
                            M5.update(); kb.tick(); time.sleep_ms(10)
                        break
                time.sleep_ms(20)
            page=(page+1)%((len(rows)+4)//5)
    finally: kb.deinit()
if __name__=='__main__': ejecutar()
