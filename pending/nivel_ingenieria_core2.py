import M5
import time
import math

def ejecutar():
    M5.begin()
    lcd=M5.Lcd
    bg=0x172333
    angle=0
    last=None
    def text(s,x,y,size=1,color=0xffffff):
        lcd.setTextSize(size)
        lcd.setTextColor(color,bg)
        lcd.drawString(s,x,y)
    lcd.fillScreen(bg)
    text('CONVERSOR PENDIENTE',12,12,2)
    text('V0.2.1 | Grados / % / mm/m',12,43)
    text('A -0.5   B +0.5   C Salir',12,212)
    lcd.fillRect(180,188,128,20,0x315875)
    lcd.setTextSize(1)
    lcd.setTextColor(0xffffff,0x315875)
    lcd.drawString('PONER A CERO',190,192)
    touched=False
    while True:
        M5.update()
        if M5.BtnC.wasPressed(): return True
        minus=M5.BtnA.wasPressed()
        plus=M5.BtnB.wasPressed()
        touch=M5.Touch.getCount()>0
        if minus: angle=max(-450,angle-5)
        elif plus: angle=min(450,angle+5)
        elif touch and not touched:
            point=M5.Touch.getTouchPointRaw(0)
            if 180<=point[0]<=308 and 188<=point[1]<208:
                angle=0
        touched=touch
        if angle!=last:
            deg=angle/10
            slope=math.tan(deg*math.pi/180)
            lcd.fillRect(8,65,304,120,bg)
            text('Angulo: %.1f deg'%deg,12,72,2)
            text('Pendiente: %.2f %%'%(100*slope),12,114,2,0x79d899)
            text('%.1f mm/m'%(1000*slope),12,150,2)
            text('Desnivel en 10 m: %.3f m'%(10*slope),12,176,1)
            last=angle
        time.sleep_ms(40)
