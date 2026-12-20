# 4 en raya V0.1 - M5Stack Core2
import M5,time,random,gc

COLS=7
ROWS=6
ORDER=(3,2,4,1,5,0,6)
BOTTOM=tuple(1<<(7*c) for c in range(COLS))
COLMASK=tuple(63<<(7*c) for c in range(COLS))
TOP=tuple(32<<(7*c) for c in range(COLS))
CENTER=COLMASK[3]
BG=0x101b2c
BOARD=0x28445d
HOLE=0x0b1624
RIM=0x456279
WHITE=0xffffff
MUTED=0x9aafc4
GREEN=0x168447
PANEL=0x192c40
COLORS=(0xf7b733,0x39c5ee)
SHADES=(0xb87720,0x187caa)
X=7
Y=29
STEP=30
WIN=100000

def bit(c,r):
    return 1<<(7*c+r)

def valid(occ,c):
    return 0<=c<COLS and not (occ&TOP[c])

def drop(occ,c):
    if not valid(occ,c):return 0
    return (occ+BOTTOM[c])&COLMASK[c]

def won(p):
    for shift in (1,7,6,8):
        v=p&(p>>shift)
        if v&(v>>(2*shift)):return True
    return False

def line_cells(p,c,r):
    # Collect every winning line passing through the last piece.
    result=[]
    for dx,dy in ((1,0),(0,1),(1,1),(1,-1)):
        line=[(c,r)]
        for sign in (-1,1):
            x=c+sign*dx;y=r+sign*dy
            while 0<=x<COLS and 0<=y<ROWS and p&bit(x,y):
                line.append((x,y));x+=sign*dx;y+=sign*dy
        if len(line)>=4:
            for cell in line:
                if cell not in result:result.append(cell)
    return result

def windows():
    result=[]
    for c in range(COLS):
        for r in range(ROWS):
            for dc,dr in ((1,0),(0,1),(1,1),(1,-1)):
                if 0<=c+3*dc<COLS and 0<=r+3*dr<ROWS:
                    mask=0
                    for k in range(4):mask|=bit(c+k*dc,r+k*dr)
                    result.append(mask)
    return tuple(result)

WINDOWS=windows()

def popcount(n):
    k=0
    while n:n&=n-1;k+=1
    return k

def evaluate(p,q):
    # Open lines, centre preference, and immediate playable threats.
    score=5*(popcount(p&CENTER)-popcount(q&CENTER))
    weights=(0,1,9,65,0)
    occ=p|q
    playable=0
    for c in ORDER:playable|=drop(occ,c)
    for mask in WINDOWS:
        a=p&mask;b=q&mask
        if a and not b:
            k=popcount(a);score+=weights[k]
            if k==3 and (mask^a)&playable:score+=95
        elif b and not a:
            k=popcount(b);score-=weights[k]
            if k==3 and (mask^b)&playable:score-=95
    return score

def winning_moves(p,q):
    occ=p|q
    result=[]
    for c in ORDER:
        b=drop(occ,c)
        if b and won(p|b):result.append(c)
    return result

class SearchTimeout(Exception):
    pass

def choose_cpu(p,q,level):
    # p is the side to move. The bitboards contain one sentinel bit per column.
    occ=p|q
    legal=[c for c in ORDER if valid(occ,c)]
    if not legal:return None
    own=winning_moves(p,q)
    if own:return own[0]
    threats=winning_moves(q,p)
    if len(threats)==1 and (level>0 or random.getrandbits(2)!=0):
        return threats[0]
    if level==0:
        return legal[random.getrandbits(16)%len(legal)]
    # Iterative deepening keeps a complete answer if the CPU is slow.
    budget=450 if level==1 else 1100
    cap=2300 if level==1 else 8500
    depth_limit=3 if level==1 else 6
    start=time.ticks_ms()
    nodes=0
    def search(a,b,depth,alpha,beta):
        nonlocal nodes
        nodes+=1
        if nodes>=cap or (nodes&15)==0 and time.ticks_diff(time.ticks_ms(),start)>=budget:
            raise SearchTimeout()
        if won(b):return -WIN-depth
        total=a|b
        if all(total&t for t in TOP):return 0
        if depth==0:return evaluate(a,b)
        best=-WIN-10
        for c in ORDER:
            piece=drop(total,c)
            if not piece:continue
            val=-search(b,a|piece,depth-1,-beta,-alpha)
            if val>best:best=val
            if val>alpha:alpha=val
            if alpha>=beta:break
        return best
    best=legal[0]
    for depth in range(1,depth_limit+1):
        try:
            score=-WIN-10
            candidate=best
            # Search the previous best first, for stronger pruning.
            moves=[best]+[c for c in legal if c!=best]
            for c in moves:
                if time.ticks_diff(time.ticks_ms(),start)>=budget:raise SearchTimeout()
                piece=drop(occ,c)
                value=-search(q,p|piece,depth-1,-WIN-10,-score)
                if value>score:score=value;candidate=c
            best=candidate
            if score>=WIN or score<=-WIN:break
        except SearchTimeout:break
    return best

def ejecutar():
    import wifi_v15 as ui
    lcd=M5.Lcd
    mode=1 # 0 easy, 1 normal, 2 hard, 3 two players
    scores=[0,0,0]
    boards=[0,0]
    turn=0
    moves=0
    result=None
    last=None
    highlights=[]
    names=('CPU facil','CPU normal','CPU dificil','2 jugadores')

    def txt(s,x,y,color=WHITE,bg=BG,size=1):
        lcd.setTextSize(size);lcd.setTextColor(color,bg);lcd.drawString(str(s),x,y)
    def rect(x,y,w,h,c):lcd.fillRect(x,y,w,h,c)
    def center(c,r):
        return X+STEP*c+STEP//2,Y+STEP*(ROWS-1-r)+STEP//2
    def player_label(i):
        if mode==3:return 'JUGADOR '+str(i+1)
        return 'TU' if i==0 else 'CPU'
    def token(c,r,owner=None,mark=False,win=False):
        x,y=center(c,r)
        if owner is None:
            v=bit(c,r)
            owner=0 if boards[0]&v else 1 if boards[1]&v else -1
        if owner<0:
            lcd.fillCircle(x,y,13,RIM)
            lcd.fillCircle(x,y,11,HOLE)
        else:
            lcd.fillCircle(x,y,13,0x0d1b2b)
            lcd.fillCircle(x,y,12,SHADES[owner])
            lcd.fillCircle(x,y-1,10,COLORS[owner])
            lcd.drawLine(x-5,y-7,x+2,y-8,WHITE)
            if mark:lcd.drawCircle(x,y,12,WHITE)
            if win:
                lcd.drawCircle(x,y,13,WHITE)
                lcd.drawCircle(x,y,11,WHITE)
                lcd.fillCircle(x,y,3,WHITE)
    def footer():
        ui.button('NUEVA',7,213,99,24)
        ui.button('MODO',110,213,99,24)
        ui.button('SALIR',213,213,99,24)
    def sidebar(message=None,active=False):
        rect(224,29,89,180,PANEL)
        txt('TURNO',232,36,MUTED,PANEL)
        if result is None:
            lcd.fillCircle(235,59,7,COLORS[turn])
            txt(player_label(turn),247,54,WHITE,PANEL)
            if mode!=3 and turn==1:txt('Pensando...',230,74,MUTED,PANEL)
            else:txt('Toca columna',229,74,MUTED,PANEL)
        else:
            if result==2:txt('EMPATE',230,56,WHITE,PANEL)
            else:
                lcd.fillCircle(235,59,7,COLORS[result])
                txt('GANA',247,54,WHITE,PANEL)
                txt(player_label(result),230,74,COLORS[result],PANEL)
        rect(231,94,75,1,RIM)
        txt('MARCADOR',230,101,MUTED,PANEL)
        txt('J1' if mode==3 else 'TU',231,121,COLORS[0],PANEL)
        txt(scores[0],279,121,WHITE,PANEL)
        txt('J2' if mode==3 else 'CPU',231,139,COLORS[1],PANEL)
        txt(scores[1],279,139,WHITE,PANEL)
        txt('Iguales',231,157,MUTED,PANEL)
        txt(scores[2],279,157,WHITE,PANEL)
        rect(231,174,75,1,RIM)
        if message:
            if active:rect(227,181,83,23,GREEN)
            txt(message,230,188,WHITE,GREEN if active else PANEL)
        else:txt('%d/42 fichas'%moves,230,188,MUTED,PANEL)
    def board_draw():
        rect(X,Y,COLS*STEP,ROWS*STEP,BOARD)
        for c in range(COLS):
            for r in range(ROWS):
                token(c,r,mark=last==(c,r),win=(c,r) in highlights)
    def draw():
        lcd.fillScreen(BG)
        txt('4 EN RAYA',8,6,WHITE,BG,2)
        txt(names[mode],225,10,MUTED)
        board_draw()
        sidebar()
        footer()
    def reset():
        nonlocal boards,turn,moves,result,last,highlights
        boards=[0,0];turn=0;moves=0;result=None;last=None;highlights=[]
        draw()
    def col_ack(c):
        x=X+c*STEP
        rect(x,Y,1,ROWS*STEP,GREEN);rect(x+STEP-1,Y,1,ROWS*STEP,GREEN)
        sidebar('Columna '+str(c+1),True)
        time.sleep_ms(200)
        rect(x,Y,1,ROWS*STEP,BOARD);rect(x+STEP-1,Y,1,ROWS*STEP,BOARD)
    def play(c,animate=True):
        nonlocal turn,moves,last,result,highlights
        occ=boards[0]|boards[1]
        piece=drop(occ,c)
        if not piece:return False
        r=0
        while piece!=bit(c,r):r+=1
        owner=turn
        if last is not None:token(last[0],last[1])
        if animate:
            for rr in range(ROWS-1,r-1,-1):
                if rr<ROWS-1:token(c,rr+1)
                token(c,rr,owner)
                M5.update();time.sleep_ms(32)
        boards[owner]|=piece
        moves+=1;last=(c,r)
        token(c,r,mark=True)
        if won(boards[owner]):
            result=owner;scores[owner]+=1
            highlights=line_cells(boards[owner],c,r)
            for cc,rr in highlights:token(cc,rr,win=True)
        elif moves==COLS*ROWS:
            result=2;scores[2]+=1
        else:turn=1-owner
        sidebar()
        return True
    def confirm_new(title):
        if moves and result is None:
            return ui.choose(title,['Cancelar','Confirmar'])==1
        return True
    def pick_mode():
        nonlocal mode,scores
        j=ui.choose('MODO DE JUEGO',list(names)+['Volver'])
        if j is not None and j<4:
            if j==mode:
                draw();return
            if confirm_new('Cambiar y perder partida?'):
                mode=j;scores=[0,0,0];reset();return
        draw()

    # Optional initial mode selection; Back keeps default CPU normal.
    j=ui.choose('4 EN RAYA',list(names)+['Volver'])
    if j is not None and j<4:mode=j
    reset()
    while True:
        if result is None and mode!=3 and turn==1:
            gc.collect()
            c=choose_cpu(boards[1],boards[0],mode)
            if c is not None:play(c)
            # Ignore a touch left over from animation/CPU turn.
            if M5.Touch.getCount():
                while M5.Touch.getCount():M5.update();time.sleep_ms(10)
        x,y=ui.touch()
        if 213<=y<237:
            if 7<=x<106:
                ui.flash_button('NUEVA',7,213,99,24)
                if confirm_new('Empezar nueva partida?'):reset()
                else:draw()
            elif 110<=x<209:
                ui.flash_button('MODO',110,213,99,24);pick_mode()
            elif 213<=x<312:
                ui.flash_button('SALIR',213,213,99,24)
                if confirm_new('Volver a Builder?'):return True
                draw()
        elif X<=x<X+COLS*STEP and Y<=y<Y+ROWS*STEP and result is None:
            col=(x-X)//STEP
            if not valid(boards[0]|boards[1],col):
                sidebar('Col. llena');time.sleep_ms(500);sidebar()
            else:
                col_ack(col);play(col)
