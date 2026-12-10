# M5 Life V0.1 - Conway B3/S23
import M5,time,random,gc
W=40
H=22
CELL=8
Y=24
BG=0x172333
DEAD=0x20323d
LIVE=0x64df8a
BLUE=0x315875
GREEN=0x168447
GUN=((0,4),(0,5),(1,4),(1,5),(10,4),(10,5),(10,6),(11,3),(11,7),(12,2),(12,8),(13,2),(13,8),(14,5),(15,3),(15,7),(16,4),(16,5),(16,6),(17,5),(20,2),(20,3),(20,4),(21,2),(21,3),(21,4),(22,1),(22,5),(24,0),(24,1),(24,5),(24,6),(34,2),(34,3),(35,2),(35,3))
def advance(a,b):
    for y in range(H):
        u=((y-1)%H)*W
        m=y*W
        d=((y+1)%H)*W
        for x in range(W):
            l=(x-1)%W
            r=(x+1)%W
            n=a[u+l]+a[u+x]+a[u+r]+a[m+l]+a[m+r]+a[d+l]+a[d+x]+a[d+r]
            b[m+x]=1 if n==3 or (n==2 and a[m+x]) else 0

def ejecutar():
    import wifi_v15 as ui
    M5.begin()
    lcd=M5.Lcd
    a=bytearray(W*H)
    b=bytearray(W*H)
    gen=0
    running=False
    speed=1
    intervals=(1000,400,150,0)
    labels=('1s','0.4s','0.15s','MAX')
    def txt(s,x,y,bg=BG):
        lcd.setTextSize(1)
        lcd.setTextColor(0xffffff,bg)
        lcd.drawString(s,x,y)
    def cell(i):
        lcd.fillRect((i%W)*CELL+1,Y+(i//W)*CELL+1,CELL-1,CELL-1,LIVE if a[i] else DEAD)
    def header():
        lcd.fillRect(0,0,320,Y,BG)
        txt('M5 LIFE  G:%d  Vivas:%d'%(gen,sum(a)),5,7)
    def button(i,flash=False):
        names=('PAUSA' if running else 'INICIO','PASO',labels[speed],'PATRON','SALIR')
        x=i*64
        color=GREEN if flash else BLUE
        lcd.fillRect(x+1,204,62,32,color)
        txt(names[i],x+5,214,color)
    def redraw():
        lcd.fillScreen(BG)
        for i in range(len(a)): cell(i)
        header()
        for i in range(5): button(i)
    def seed(k):
        nonlocal gen,running
        running=False
        gen=0
        for i in range(len(a)): a[i]=0
        def put(x,y): a[y*W+x]=1
        if k==0:
            for x,y in ((1,0),(2,1),(0,2),(1,2),(2,2)): put(x+18,y+9)
        elif k==1:
            for x in range(19,22): put(x,10)
        elif k==2:
            for x in (19,20):
                for y in (10,11): put(x,y)
        elif k==3:
            for i in (2,3,4,8,9,10):
                for j in (0,5,7,12):
                    put(13+i,4+j)
                    put(13+j,4+i)
        elif k==4:
            for x,y in GUN: put(x+2,y+2)
        elif k==5:
            for i in range(len(a)): a[i]=1 if random.getrandbits(8)<72 else 0
    def step():
        nonlocal a,b,gen
        advance(a,b)
        a,b=b,a
        gen+=1
        for i in range(len(a)):
            if a[i]!=b[i]: cell(i)
        header()
    seed(0)
    redraw()
    last=time.ticks_ms()
    touched=True
    lastcell=-1
    paint=0
    gc.collect()
    while True:
        M5.update()
        if M5.BtnC.wasPressed(): return True
        touch=M5.Touch.getCount()>0
        if touch:
            p=M5.Touch.getTouchPointRaw(0)
            x,y=p[0],p[1]
            if 0<=x<320 and Y<=y<Y+H*CELL and not running:
                i=((y-Y)//CELL)*W+x//CELL
                if not touched:
                    paint=1-a[i]
                    lastcell=-1
                if i!=lastcell and (not touched or lastcell>=0):
                    a[i]=paint
                    cell(i)
                    header()
                    lastcell=i
            elif not touched and 0<=x<320 and 204<=y<236:
                i=x//64
                button(i,True)
                time.sleep_ms(200)
                if i==0: running=not running
                elif i==1:
                    running=False
                    step()
                elif i==2: speed=(speed+1)%len(intervals)
                elif i==3:
                    running=False
                    k=ui.choose('M5 LIFE - PATRONES',['Planeador','Intermitente','Bloque','Pulsar','Canon Gosper','Aleatorio','Vacio','Volver'])
                    if k is not None and 0<=k<=6: seed(k)
                    redraw()
                elif i==4: return True
                for j in range(5): button(j)
                last=time.ticks_ms()
        else: lastcell=-1
        touched=touch
        if running and time.ticks_diff(time.ticks_ms(),last)>=intervals[speed]:
            step()
            last=time.ticks_ms()
        time.sleep_ms(15)
