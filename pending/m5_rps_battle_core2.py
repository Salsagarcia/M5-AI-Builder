# M5 RPS Battle V0.1
import M5,time,random,math,gc
BG=0x101b2c
CARD=0x192c40
BLUE=0x315875
GREEN=0x168447
WHITE=0xffffff
COL=(0xa1a1aa,0x60a5fa,0xf87171)
NAMES=('PIEDRA','PAPEL','TIJERA')
W=38
H=18
SIZE=8
X=8
Y=40
def ejecutar():
    import wifi_v15 as ui
    M5.begin()
    lcd=M5.Lcd
    total=90
    smart=False
    manual=None
    speed=1
    wins=[0,0,0]
    agents=[]
    hist=[]
    counts=[0,0,0]
    running=False
    winner=-1
    steps=0
    elapsed=0
    def txt(s,x,y,size=1,c=WHITE,bg=BG):
        lcd.setTextSize(size); lcd.setTextColor(c,bg); lcd.drawString(str(s),x,y)
    def rect(x,y,w,h,c): lcd.fillRect(x,y,w,h,c)
    def sprite(x,y,t):
        x=X+x*SIZE; y=Y+y*SIZE
        rect(x,y,8,8,BG)
        if t==0:
            lcd.fillCircle(x+4,y+4,3,COL[0])
            lcd.drawLine(x+2,y+2,x+4,y+1,0xe4e4e7)
        elif t==1:
            rect(x+1,y,6,8,COL[1])
            lcd.drawLine(x+2,y+2,x+5,y+2,WHITE)
            lcd.drawLine(x+2,y+4,x+5,y+4,WHITE)
        else:
            lcd.drawCircle(x+2,y+6,1,COL[2])
            lcd.drawCircle(x+6,y+6,1,COL[2])
            lcd.drawLine(x+2,y+5,x+6,y,COL[2])
            lcd.drawLine(x+6,y+5,x+2,y,COL[2])
    def labels():
        return ('PAUSA' if running else ('NUEVA' if winner>=0 else 'INICIO'),'NUEVA','AJUSTES','SALIR')
    def button(i,flash=False):
        x=5+i*78; c=GREEN if flash else BLUE
        rect(x,214,74,22,c); txt(labels()[i],x+5,221,1,WHITE,c)
    def header():
        for i in range(3):
            x=5+i*105
            rect(x,4,100,32,CARD)
            txt(NAMES[i],x+4,8,1,COL[i],CARD)
            txt(counts[i],x+54,17,2,COL[i],CARD)
        x=5; acc=0
        for i in range(3):
            acc+=counts[i]
            end=5+310*acc//total
            if end>x: rect(x,188,end-x,6,COL[i])
            x=end
        rect(5,197,310,14,BG)
        if winner>=0: txt('GANA '+NAMES[winner],6,199,1,COL[winner])
        else: txt('%s  %02d:%02d  %s'%('AUTO' if not smart else 'INTEL',elapsed//60,elapsed%60,'PAUSA' if not running else ''),6,199)
    def redraw():
        lcd.fillScreen(BG)
        for a in agents: sprite(a[0],a[1],a[2])
        header()
        for i in range(4): button(i)
    def reset():
        nonlocal agents,hist,counts,running,winner,steps,elapsed
        agents=[]; counts=[0,0,0]; hist=[]; running=False; winner=-1; steps=0; elapsed=0
        occupied=set()
        types=[]
        if manual is not None:
            for t,n in enumerate(manual): types.extend([t]*n)
        else: types=[0,1,2]+[random.getrandbits(16)%3 for _ in range(total-3)]
        for t in types:
            while True:
                x=random.getrandbits(16)%W; y=random.getrandbits(16)%H
                if (x,y) not in occupied: break
            occupied.add((x,y)); agents.append([x,y,t]); counts[t]+=1
        hist.append(counts[:]); redraw()
    def step():
        nonlocal steps,running,winner
        # Occupancy map gives constant-time contact lookup.
        occ={a[1]*W+a[0]:i for i,a in enumerate(agents)}
        dirty=set()
        start=random.getrandbits(16)%total
        for k in range(total):
            i=(start+k)%total; a=agents[i]; x,y,t=a
            dx,dy=((1,0),(-1,0),(0,1),(0,-1))[random.getrandbits(2)]
            if smart and random.getrandbits(2)!=0:
                best=9999; target=None
                # Local search for nearest prey or threat, bounded to 12 samples.
                for _ in range(12):
                    b=agents[random.getrandbits(16)%total]
                    if b[2]==t: continue
                    d=abs(b[0]-x)+abs(b[1]-y)
                    if d<best: best=d; target=b
                if target is not None:
                    vx=target[0]-x; vy=target[1]-y
                    sign=1 if (t+2)%3==target[2] else -1
                    if abs(vx)>=abs(vy) and vx: dx=sign*(1 if vx>0 else -1); dy=0
                    elif vy: dy=sign*(1 if vy>0 else -1); dx=0
            nx=x+dx; ny=y+dy
            if not 0<=nx<W: nx=x-dx
            if not 0<=ny<H: ny=y-dy
            pos=ny*W+nx; old=y*W+x
            j=occ.get(pos)
            if j is None:
                del occ[old]; occ[pos]=i; a[0]=nx; a[1]=ny
                dirty.add(old); dirty.add(pos)
            elif j!=i:
                b=agents[j]; u=b[2]
                if t!=u:
                    if (t+2)%3==u: b[2]=t; counts[u]-=1; counts[t]+=1; dirty.add(pos)
                    else: a[2]=u; counts[t]-=1; counts[u]+=1; dirty.add(old)
        for p in dirty:
            x=p%W; y=p//W
            i=occ.get(p)
            if i is None: rect(X+x*SIZE,Y+y*SIZE,SIZE,SIZE,BG)
            else: sprite(x,y,agents[i][2])
        steps+=1
        if steps%10==0:
            hist.append(counts[:])
            if len(hist)>150: hist.pop(0)
        if total in counts:
            winner=counts.index(total); wins[winner]+=1; running=False
            hist.append(counts[:]); button(0)
        header()
    def graph():
        lcd.fillScreen(BG)
        txt('EVOLUCION DE POBLACIONES',8,8,1)
        for k in range(5):
            y=178-k*34; lcd.drawLine(32,y,310,y,CARD)
            txt(str(total*k//4),3,y-4)
        for t in range(3):
            txt(NAMES[t],8+t*105,25,1,COL[t])
            prev=None
            for j,v in enumerate(hist):
                x=33+j*276//max(1,len(hist)-1); y=178-v[t]*136//total
                if prev: lcd.drawLine(prev[0],prev[1],x,y,COL[t])
                prev=(x,y)
        txt('Ultimas %d muestras / 10 pasos'%len(hist),8,189)
        ui.button('VOLVER',8,210,304,26)
        while True:
            x,y=ui.touch()
            if 8<=x<312 and 210<=y<236:
                ui.flash_button('VOLVER',8,210,304,26); break
    def settings():
        nonlocal total,smart,speed,manual,running
        running=False
        while True:
            k=ui.choose('RPS BATTLE AJUSTES',['Poblacion: '+str(total),'Modo: '+('Inteligente' if smart else 'Aleatorio'),'Velocidad: '+str(speed+1),'Reparto: '+('Manual' if manual else 'Aleatorio'),'Grafica poblaciones','Victorias de esta sesion','Volver'])
            if k is None or k==6: break
            if k==0:
                sizes=[30,60,90,120,150,180,200]
                j=ui.choose('POBLACION',[str(n) for n in sizes]+['Cancelar'])
                if j is not None and j<len(sizes): total=sizes[j]; manual=None; reset()
            elif k==1: smart=not smart
            elif k==2:
                j=ui.choose('VELOCIDAD',['Lenta','Normal','Rapida','Maxima','Cancelar'])
                if j is not None and j<4: speed=j
            elif k==3:
                j=ui.choose('REPARTO',['Aleatorio','Manual','Cancelar'])
                if j==0: manual=None; reset()
                elif j==1:
                    vals=[]
                    for t in range(2):
                        rem=total-sum(vals)-(2-t)
                        options=list(range(1,rem+1))
                        a=ui.choose(NAMES[t],[str(n) for n in options]+['Cancelar'])
                        if a is None or a>=len(options): break
                        vals.append(options[a])
                    if len(vals)==2: manual=vals+[total-sum(vals)]; reset()
            elif k==4: graph()
            elif k==5: ui.choose('VICTORIAS',[NAMES[i]+': '+str(wins[i]) for i in range(3)]+['Volver'])
        redraw()
    reset()
    touched=True
    tick=time.ticks_ms()
    accum=0
    while True:
        M5.update()
        if M5.BtnC.wasPressed(): return True
        now=time.ticks_ms()
        dt=max(0,time.ticks_diff(now,tick)); tick=now
        if running:
            accum+=dt; elapsed+=accum//1000; accum%=1000
        touch=M5.Touch.getCount()>0
        if touch and not touched:
            p=M5.Touch.getTouchPointRaw(0); x,y=p[0],p[1]
            if 214<=y<236 and 5<=x<317:
                i=(x-5)//78
                if i<4 and (x-5)%78<74:
                    button(i,True); time.sleep_ms(200)
                    if i==0:
                        if winner>=0: reset(); accum=0
                        running=not running; redraw()
                    elif i==1: reset(); accum=0
                    elif i==2: settings(); accum=0
                    else: return True
                    tick=time.ticks_ms()
        touched=touch
        if running: step()
        time.sleep_ms((180,80,25,1)[speed] if running else 40)
