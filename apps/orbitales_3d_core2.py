# Orbitales 3D V0.4 - hydrogenic real orbitals, sampled probability cloud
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
def cloud(n,l,m,sg,N):
    # Independent inverse CDF radial and rejection angular sampling.
    limit=4*n*n+12; steps=640
    cdf=array('f'); total=0.
    for i in range(steps):
        r=(i+.5)*limit/steps
        total+=r*r*radial(n,l,r)**2
        cdf.append(total)
    # Radius containing 90 percent of radial probability.
    k90=0
    while k90<steps-1 and cdf[k90]<.9*total:k90+=1
    r90=(k90+1)*limit/steps
    bound=1.
    for j in range(1,m+1): bound*=2*j-1
    # conservative bound for associated Legendre recurrence
    if l>m:
        p=bound; q=(2*m+1)*p
        for j in range(m+2,l+1): p,q=q,((2*j-1)*q+(j+m-1)*p)/(j-m)
        bound=q
    # Tighter rigorous bound: normalized spherical harmonic addition theorem.
    ratio=1.
    for j in range(l-m+1,l+m+1):ratio*=j
    bound=min(bound,math.sqrt(ratio))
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
    return pts,signs,r90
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

SYMBOLS=('H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og').split()
ORDER=((1,0),(2,0),(2,1),(3,0),(3,1),(4,0),(3,2),(4,1),(5,0),(4,2),(5,1),(6,0),(4,3),(5,2),(6,1),(7,0),(5,3),(6,2),(7,1))
# Ground-state exceptions to Madelung filling; superheavy assignments predicted.
EX={24:((4,0,1),(3,2,5)),29:((4,0,1),(3,2,10)),41:((5,0,1),(4,2,4)),42:((5,0,1),(4,2,5)),44:((5,0,1),(4,2,7)),45:((5,0,1),(4,2,8)),46:((5,0,0),(4,2,10)),47:((5,0,1),(4,2,10)),57:((4,3,0),(5,2,1)),58:((4,3,1),(5,2,1)),64:((4,3,7),(5,2,1)),78:((6,0,1),(5,2,9)),79:((6,0,1),(5,2,10)),89:((5,3,0),(6,2,1)),90:((5,3,0),(6,2,2)),91:((5,3,2),(6,2,1)),92:((5,3,3),(6,2,1)),93:((5,3,4),(6,2,1)),96:((5,3,7),(6,2,1)),103:((6,2,0),(7,1,1)),110:((7,0,1),(6,2,9)),111:((7,0,1),(6,2,10))}
def config(z):
    d={}; left=z
    for n,l in ORDER:
        k=min(left,4*l+2); d[n,l]=k; left-=k
    for n,l,k in EX.get(z,()):d[n,l]=k
    return d
def zeff(z,n,l,d):
    shield=0.
    for (a,b),k in d.items():
        if l<2:
            if a==n and b<2:shield+=k*(.30 if n==1 else .35)
            elif a==n-1:shield+=.85*k
            elif a<n-1:shield+=k
        else:
            if a<n or (a==n and b<l):shield+=k
            elif a==n and b==l:shield+=.35*k
    if d.get((n,l),0):shield-=.30 if n==1 else .35
    return max(.1,z-shield)
def ejecutar():
    import wifi_v15 as ui
    lcd=M5.Lcd
    n=1;l=0;m=0;sg=0; Z=1; cfg=config(Z); effective=1.
    yaw=.5; pitch=.3; zoom=1.; axes=True
    pts=None; signs=None; surface=None; mode=0
    count_points=1500; auto_scale=True; r90=1.; nodes=False
    def radial_nodes():
        roots=[]; prev=lag(n-l-1,2*l+1,0); old=0.
        for i in range(1,641):
            x=i*(4*n+24)/640; val=lag(n-l-1,2*l+1,x)
            if val*prev<0 or val==0:
                lo=old; hi=x
                for j in range(16):
                    mid=(lo+hi)/2
                    if lag(n-l-1,2*l+1,lo)*lag(n-l-1,2*l+1,mid)<=0:hi=mid
                    else:lo=mid
                roots.append((lo+hi)*n/4/effective)
            old=x;prev=val
        return roots
    roots=[]
    def select():
        a=ui.choose('NIVEL PRINCIPAL n',['1','2','3','4','5','6','7'])
        if a is None:return None
        b=ui.choose('SUBNIVEL',['%s (%d e)'%('spdfghi'[j],cfg.get((a+1,j),0)) for j in range(a+1)])
        if b is None:return None
        labels=(['s'] if b==0 else ['pz','px','py'] if b==1 else ['dz2','dxz','dyz','dx2-y2','dxy'] if b==2 else ['f z3','f xz2','f yz2','f z(x2-y2)','f xyz','f x(x2-3y2)','f y(3x2-y2)'])
        if b>3:labels=['m=0']+[str(j)+t for j in range(1,b+1) for t in (' cos',' sin')]
        count=cfg.get((a+1,b),0); cap=2*b+1
        labels=[v+' '+('2e' if j+cap<count else '1e' if j<count else '0e') for j,v in enumerate(labels)]
        c=ui.choose('ORBITAL REAL',labels)
        if c is None:return None
        return a+1,b,(c+1)//2,(c-1)%2 if c else 0
    def render():
        lcd.fillRect(0,30,320,170,BG)
        ca=math.cos(yaw);sa=math.sin(yaw);cb=math.cos(pitch);sb=math.sin(pitch)
        scale=(zoom*65/max(r90,.00001) if auto_scale else zoom*53.0) if mode==0 else zoom*74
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
        if nodes and mode==0:
            for rr in roots:
                radius=int(rr*scale)
                if 2<=radius<=80:
                    for k in range(72):
                        t=k*PI/36
                        lcd.fillRect(int(160+radius*math.cos(t)),int(115+radius*math.sin(t)),1,1,0x8293a5)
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
                lcd.fillRect(x,y,1 if count_points>=1500 else 2,1 if count_points>=1500 else 2,col)
        lcd.fillRect(159,114,3,3,0xffffff)
        if mode==0:
            lcd.fillRect(8,181,125,18,BG)
            lcd.fillRect(10,195,53,1,0xffffff)
            lcd.fillRect(10,192,1,6,0xffffff);lcd.fillRect(62,192,1,6,0xffffff)
            ui.text('%.2g pm'%(53*52.9177/scale),10,181)
    def header():
        lcd.fillScreen(BG)
        ui.text('%s %d%s | %s | Zef %.2f'%(SYMBOLS[Z-1],n,'spdfghi'[l],'Nube' if mode==0 else 'Malla',effective),6,4)
        ui.text(('Auto' if auto_scale else 'Fisica')+' R90 %.2g pm | %d pts'%(r90*52.9177,count_points) if mode==0 else 'Malla angular normalizada',6,17)
        for i,label in enumerate(('Orbital','-','+','Modo','Menu')):
            ui.button(label,i*64+1,204,62,32)
    while True:
        if pts is None:
            ui.screen('Calculando nube...')
            gc.collect();effective=zeff(Z,n,l,cfg);pts,signs,r90=cloud(n,l,m,sg,count_points);surface=None
            for i in range(len(pts)):pts[i]/=effective
            r90/=effective;roots=radial_nodes()
        if mode==1 and surface is None:surface=mesh(l,m,sg)
        header();render()
        last=None; lastdraw=time.ticks_ms()
        while True:
            M5.update()
            if M5.Touch.getCount():
                p=M5.Touch.getTouchPointRaw(0);x,y=p[0],p[1]
                if last is None and 204<=y<236 and 0<=x<320:
                    k=x//64
                    while M5.Touch.getCount():M5.update();time.sleep_ms(20)
                    ui.flash_button(('Orbital','-','+','Modo','Menu')[k],k*64+1,204,62,32)
                    if k==4:
                        j=ui.choose('OPCIONES',['Ejes ON/OFF','Restablecer vista','Informacion','Salir','Elemento','Configuracion','Escala Auto / Fisica','Numero de puntos','Nodos radiales ON/OFF'])
                        if j==3:return
                        if j==4:
                            g=ui.choose('NUMERO ATOMICO',['%d-%d'%(i+1,min(i+20,118)) for i in range(0,118,20)])
                            if g is not None:
                                q=ui.choose('ELEMENTO',['%d %s'%(i+1,SYMBOLS[i]) for i in range(g*20,min(g*20+20,118))])
                                if q is not None:Z=g*20+q+1;cfg=config(Z);pts=None;zoom=1.
                        elif j==5:
                            ui.choose('CONFIG '+SYMBOLS[Z-1],['%d%s %d e'%(a,'spdfghi'[b],cfg[a,b]) for a,b in ORDER if cfg[a,b]])
                        if j==6:auto_scale=not auto_scale;zoom=1.
                        elif j==7:
                            q=ui.choose('PUNTOS',['650','1500','3000'])
                            if q is not None:count_points=(650,1500,3000)[q];pts=None
                        elif j==8:nodes=not nodes
                        if j==0:axes=not axes
                        elif j==1:yaw=.5;pitch=.3;zoom=1.
                        elif j==2:ui.choose('MODELO APROXIMADO',[ 'n=%d l=%d |m|=%d'%(n,l,m),'E aprox %.3f eV'%(-13.6057*effective**2/n**2),'Nodos radiales: %d'%(n-l-1),'Nodos angulares: %d'%l,'R90 %.3g pm'%(r90*52.9177),'Nodos: '+', '.join('%.2g'%(v*52.9177) for v in roots)+' pm','Nube: densidad |psi|^2','Malla: amplitud angular','Naranja + / azul -'])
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
                        if time.ticks_diff(time.ticks_ms(),lastdraw)>(160 if count_points>=3000 else 100):
                            render();lastdraw=time.ticks_ms()
                    last=(x,y)
            elif last is not None:
                last=None;render()
            time.sleep_ms(20)
