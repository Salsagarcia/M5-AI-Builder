# M5Lib IMU Core2 v0.1
import math

class M5LibIMU:
    VERSION='0.1'
    def __init__(self, imu, alpha=0.15):
        self.imu=imu
        self.alpha=alpha
        self.filtered=None
    def read(self):
        a=self.imu.getAccel()
        x,y,z=float(a[0]),float(a[1]),float(a[2])
        norm=math.sqrt(x*x+y*y+z*z)
        valid=0.85<norm<1.15 and abs(z)>0.17
        if valid:
            if self.filtered is None: self.filtered=(x,y,z)
            else: self.filtered=tuple(v+self.alpha*(w-v) for v,w in zip(self.filtered,(x,y,z)))
            fx,fy,fz=self.filtered
            angles=(math.atan2(fx,abs(fz))*180/math.pi,math.atan2(fy,abs(fz))*180/math.pi)
        else:
            self.filtered=None
            angles=None
        return (x,y,z),norm,angles

import M5
import time

def ejecutar():
    M5.begin()
    lcd=M5.Lcd
    bg=0x172333
    sensor=M5LibIMU(M5.Imu)
    def text(s,x,y,size=1,color=0xffffff):
        lcd.setTextSize(size)
        lcd.setTextColor(color,bg)
        lcd.drawString(s,x,y)
    lcd.fillScreen(bg)
    text('M5LIB IMU V0.1',10,10,2)
    text('A: Cero relativo   C: Salir',10,220)
    zero=(0.0,0.0)
    while True:
        M5.update()
        if M5.BtnC.wasPressed(): return True
        try:
            a,norm,angles=sensor.read()
            if M5.BtnA.wasPressed() and angles is not None: zero=angles
            lcd.fillRect(8,45,304,165,bg)
            text('X: %+.3f g'%a[0],10,48,2)
            text('Y: %+.3f g'%a[1],10,74,2)
            text('Z: %+.3f g'%a[2],10,100,2)
            text('Modulo: %.3f g'%norm,10,126)
            if angles is not None:
                text('X: %+.2f deg'%(angles[0]-zero[0]),10,150,2,0x79d899)
                text('Y: %+.2f deg'%(angles[1]-zero[1]),10,177,2,0x79d899)
            else: text('Inclinacion no valida',10,160,1,0xffc46b)
        except Exception as e:
            lcd.fillRect(8,45,304,165,bg)
            text('Error IMU',10,60,2)
            text(str(e)[:36],10,90)
        time.sleep_ms(200)
