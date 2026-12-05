# Shared M5 graphical primitives, Core2 and Cardputer.
import time
VERSION='0.1'
BACKGROUND=0x172333
NORMAL=0x315875
FOCUS=0x23618a
ACTIVE=0x168447
DISABLED=0x666666
WARNING=0xb77919
ERROR=0xa83232
WHITE=0xffffff

class UI:
    def __init__(self,lcd):
        self.lcd=lcd
    def button(self,label,x,y,w,h,color=NORMAL,center=False):
        lcd=self.lcd
        lcd.fillRect(x,y,w,h,color)
        lcd.setTextSize(1)
        lcd.setTextColor(WHITE,color)
        tx=x+4
        if center: tx=x+max(4,(w-len(label)*6)//2)
        lcd.drawString(label,tx,y+max(0,(h-12)//2))
    def activate(self,label,x,y,w,h,center=False):
        self.button(label,x,y,w,h,ACTIVE,center)
        time.sleep_ms(200)
    def hit(self,x,y,rect):
        bx,by,w,h=rect
        return bx<=x<bx+w and by<=y<by+h
    def message(self,label,x,y,w,h,kind='normal'):
        color={'normal':NORMAL,'ok':ACTIVE,'warning':WARNING,'error':ERROR}.get(kind,NORMAL)
        self.button(label,x,y,w,h,color)
