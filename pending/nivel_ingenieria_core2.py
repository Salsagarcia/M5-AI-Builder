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
    text('V0.2 | Grados / % / mm/m',12,43)
    text('A -0.5   B +0.5   C Salir',12,212)
    text('Toque pantalla: poner a cero',12,190)
    touched=False
    while True:
        M5.update()
        if M5.BtnC.wasPressed(): return True
        if M5.BtnA.wasPressed(): angle=max(-450,angle-5)
        if M5.BtnB.wasPressed(): angle=min(450,angle+5)
        touch=M5.Touch.getCount()>0
        if touch and not touched: angle=0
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
