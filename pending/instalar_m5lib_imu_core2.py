# Signed catalog bootstrap for shared IMU module.
import M5
import os
import sys
import time
import hashlib
SOURCE="# M5Lib IMU Core2 v0.1\nimport math\n\nclass M5LibIMU:\n    VERSION='0.1'\n    def __init__(self, imu, alpha=0.15):\n        self.imu=imu\n        self.alpha=alpha\n        self.filtered=None\n    def read(self):\n        a=self.imu.getAccel()\n        x,y,z=float(a[0]),float(a[1]),float(a[2])\n        norm=math.sqrt(x*x+y*y+z*z)\n        valid=0.85<norm<1.15 and abs(z)>0.17\n        if valid:\n            if self.filtered is None: self.filtered=(x,y,z)\n            else: self.filtered=tuple(v+self.alpha*(w-v) for v,w in zip(self.filtered,(x,y,z)))\n            fx,fy,fz=self.filtered\n            angles=(math.atan2(fx,abs(fz))*180/math.pi,math.atan2(fy,abs(fz))*180/math.pi)\n        else:\n            self.filtered=None\n            angles=None\n        return (x,y,z),norm,angles\n"
ROOT='/flash/m5_ai_builder/libraries'
def digest(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        while True:
            b=f.read(512)
            if not b: break
            h.update(b)
    return h.digest()

def ejecutar():
    M5.begin()
    lcd=M5.Lcd
    bg=0x172333
    lcd.fillScreen(bg)
    lcd.setTextSize(1)
    lcd.setTextColor(0xffffff,bg)
    lcd.drawString('INSTALAR M5LIB IMU V0.1',10,20)
    lcd.drawString('A Instalar / C Cancelar',10,60)
    while True:
        M5.update()
        if M5.BtnC.wasPressed(): return True
        if M5.BtnA.wasPressed(): break
        time.sleep_ms(40)
    tmp=ROOT+'/.imu.new'
    dst=ROOT+'/m5lib_imu.py'
    ok=False
    try:
        try: os.mkdir(ROOT)
        except OSError: pass
        raw=SOURCE.encode()
        h=hashlib.sha256()
        h.update(raw)
        expected=h.digest()
        if 'm5lib_imu.py' in os.listdir(ROOT):
            if digest(dst)!=expected: raise ValueError('Otra version instalada')
        else:
            compile(SOURCE,dst,'exec')
            with open(tmp,'wb') as f:
                if f.write(raw)!=len(raw): raise OSError('Escritura')
            if digest(tmp)!=expected: raise ValueError('SHA256 incorrecto')
            os.rename(tmp,dst)
            if hasattr(os,'sync'): os.sync()
        if digest(dst)!=expected: raise ValueError('SHA256 incorrecto')
        if ROOT not in sys.path: sys.path.insert(0,ROOT)
        import m5lib_imu
        if m5lib_imu.M5LibIMU.VERSION!='0.1': raise ValueError('Version incorrecta')
        msg='M5Lib IMU instalada - SHA256 OK'
        ok=True
    except Exception as e:
        msg=str(e)[:45]
    finally:
        try: os.remove(tmp)
        except OSError: pass
    lcd.fillScreen(bg)
    lcd.drawString(msg,10,60)
    lcd.drawString('C Volver',10,200)
    while True:
        M5.update()
        if M5.BtnC.wasPressed(): return ok
        time.sleep_ms(40)
