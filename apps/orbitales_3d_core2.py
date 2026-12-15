# Orbitales 3D V0.2 - hydrogenic real orbitals, sampled probability cloud
import M5,time,math,random,gc
from array import array
BG=0x101c2c
PI=math.pi
def lag(k,a,x):
    if k==0: return 1.0
    p=1.0; q=1+a-x
    for j in range(2,k+1):
        p,q=q,((2*j-1+a-x)*q-(j-1+a)*p)/j
    return q
def angular(l,m,sg,z,phi):
    p=1.0
    for j in range(1,m+1): p*=-(2*j-1)*math.sqrt(max(0,1-z*z))
    if l>m:
        q=z*(2*m+1)*p
        for j in range(m+2,l+1): p,q=q,((2*j-1)*z*q-(j+m-1)*p)/(j-m)
        p=q
    if m: p*=math.cos(m*phi) if sg==0 else math.sin(m*phi)
    return p
def radial(n,l,r):
    x=2*r/n
    return x**l*math.exp(-x/2)*lag(n-l-1,2*l+1,x)
def cloud(n,l,m,sg):
    # Independent inverse CDF radial and rejection angular sampling.
    N=650; limit=4*n*n+12; steps=320
    cdf=array('f'); total=0.
    for i in range(steps):
        r=(i+.5)*limit/steps
        total+=r*r*radial(n,l,r)**2
        cdf.append(total)
    bound=1.
    for j in range(1,m+1): bound*=2*j-1
    # conservative bound for associated Legendre recurrence
    if l>m:
        p=bound; q=(2*m+1)*p
        for j in range(m+2,l+1): p,q=q,((2*j-1)*q+(j+m-1)*p)/(j-m)
        bound=q
    pts=array('f'); signs=bytearray()
    for i in range(N):
        u=random.random()*total; a=0; b=steps-1
        while a<b:
            j=(a+b)//2
            if cdf[j]<u: a=j+1
            else: b=j
        r=(a+random.random())*limit/steps
        while True:
            z=2*random.random()-1; phi=2*PI*random.random()
            v=angular(l,m,sg,z,phi)
            if random.random()*bound*bound<=v*v: break
        t=r*math.sqrt(max(0,1-z*z))
        pts.append(t*math.cos(phi)); pts.append(t*math.sin(phi)); pts.append(r*z)
        signs.append(1 if v*radial(n,l,r)>=0 else 0)
    return pts,signs
def mesh(l,m,sg):
    pts=[]; peak=0.
    for i in range(19):
        theta=PI*i/18; z=math.cos(theta); t=math.sin(theta)
        for j in range(36):
            phi=2*PI*j/36
            v=angular(l,m,sg,z,phi); r=abs(v)
            peak=max(peak,r)
            pts.append((r*t*math.cos(phi),r*t*math.sin(phi),r*z,v>=0))
    return [(x/peak,y/peak,z/peak,sgn) for x,y,z,sgn in pts]

def ejecutar():
    import wifi_v15 as ui
    lcd=M5.Lcd
    n=1;l=0;m=0;sg=0
    yaw=.5; pitch=.3; zoom=1.; axes=True
    pts=None; signs=None; surface=None; mode=0
    def select():
        a=ui.choose('NIVEL PRINCIPAL n',['1','2','3','4'])
        if a is None:return None
        b=ui.choose('SUBNIVEL',['spdf'[j] for j in range(a+1)])
        if b is None:return None
        labels=(['s'] if b==0 else ['pz','px','py'] if b==1 else ['dz2','dxz','dyz','dx2-y2','dxy'] if b==2 else ['f z3','f xz2','f yz2','f z(x2-y2)','f xyz','f x(x2-3y2)','f y(3x2-y2)'])
        c=ui.choose('ORBITAL REAL',labels)
        if c is None:return None
        return a+1,b,(c+1)//2,(c-1)%2 if c else 0
    def render():
        lcd.fillRect(0,30,320,170,BG)
        ca=math.cos(yaw);sa=math.sin(yaw);cb=math.cos(pitch);sb=math.sin(pitch)
        scale=zoom*74/(2.6*n*n+4) if mode==0 else zoom*74
        def project(x,y,z):
            u=ca*x-sa*y; v=sa*x+ca*y
            return int(160+scale*u),int(115-scale*(cb*z-sb*v)),sb*z+cb*v
        if axes:
            for j,label in enumerate('XYZ'):
                v=[0.,0.,0.];v[j]=74/scale
                x,y,d=project(*v)
                for k in range(1,16):
                    xx=160+(x-160)*k//16; yy=115+(y-115)*k//16
                    if 0<=xx<320 and 30<=yy<200:lcd.fillRect(xx,yy,1,1,0x8394a5)
                if 0<=x<305 and 30<=y<185:ui.text(label,x,y)
        if mode==1:
            projected=[project(x,y,z) for x,y,z,sgn in surface]
            for i in range(19):
                for j in range(36):
                    k=i*36+j
                    for h in (i*36+(j+1)%36,k+36 if i<18 else k):
                        if surface[k][3]!=surface[h][3]: continue
                        x,y,d=projected[k]; xx,yy,dd=projected[h]
                        col=(0xffb05c if surface[k][3] else 0x55caff) if d+dd>=0 else (0x95602c if surface[k][3] else 0x28698e)
                        if 1<=x<319 and 31<=y<199 and 1<=xx<319 and 31<=yy<199:
                            lcd.drawLine(x,y,xx,yy,col)
        for i in range(len(signs) if mode==0 else 0):
            j=3*i;x,y,d=project(pts[j],pts[j+1],pts[j+2])
            if 1<=x<318 and 31<=y<198:
                col=(0xffb05c if signs[i] else 0x55caff) if d>=0 else (0x95602c if signs[i] else 0x28698e)
                lcd.fillRect(x,y,2,2,col)
        lcd.fillRect(159,114,3,3,0xffffff)
    def header():
        lcd.fillScreen(BG)
        ui.text('%d%s | %s | %.2f eV'%(n,'spdf'[l],'Nube' if mode==0 else 'Malla angular',-13.6057/n**2),6,4)
        ui.text('Nodos: radial %d / angular %d'%(n-l-1,l),6,17)
        for i,label in enumerate(('Orbital','-','+','Modo','Menu')):
            ui.button(label,i*64+1,204,62,32)
    while True:
        if pts is None:
            ui.screen('Calculando nube...')
            gc.collect();pts,signs=cloud(n,l,m,sg);surface=mesh(l,m,sg)
        header();render()
        last=None; lastdraw=time.ticks_ms()
        while True:
            M5.update()
            if M5.Touch.getCount():
                p=M5.Touch.getTouchPointRaw(0);x,y=p[0],p[1]
                if last is None and 204<=y<236 and 0<=x<320:
                    k=x//64
                    while M5.Touch.getCount():M5.update();time.sleep_ms(20)
                    ui.flash_button(('Orbital','-','+','Ejes','Salir')[k],k*64+1,204,62,32)
                    if k==4:
                        j=ui.choose('OPCIONES',['Ejes ON/OFF','Restablecer vista','Informacion','Salir'])
                        if j==3:return
                        if j==0:axes=not axes
                        elif j==1:yaw=.5;pitch=.3;zoom=1.
                        elif j==2:ui.choose('ORBITAL HIDROGENO',[ 'n=%d l=%d |m|=%d'%(n,l,m),'Energia %.3f eV'%(-13.6057/n**2),'Nodos radiales: %d'%(n-l-1),'Nodos angulares: %d'%l,'Nube: densidad |psi|^2','Malla: amplitud angular','Naranja + / azul -'])
                        break
                    if k==0:
                        v=select()
                        if v is not None:n,l,m,sg=v;pts=None;zoom=1.
                    elif k==1:zoom=max(.4,zoom/1.25)
                    elif k==2:zoom=min(4.,zoom*1.25)
                    else:mode=1-mode
                    break
                if 30<=y<200:
                    if last is not None:
                        yaw+=(x-last[0])*.018;pitch+=(y-last[1])*.018
                        if time.ticks_diff(time.ticks_ms(),lastdraw)>100:
                            render();lastdraw=time.ticks_ms()
                    last=(x,y)
            elif last is not None:
                last=None;render()
            time.sleep_ms(20)
