# Orbitales 3D V0.6 - hydrogenic real orbitals, sampled probability cloud
import M5,time,math,random,gc
from array import array
BG=0x101c2c
PI=math.pi
POINT_OPTIONS=(650,1500,3000,6000)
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
def cloud(n,l,m,sg,N,compact=False):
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
    # High density: use a signed 16-bit grid spanning the sampled radial limit.
    # The PDF, random samples and phase signs are unchanged.
    pts=array('h' if compact else 'f'); signs=bytearray(N)
    packing=32767.0/limit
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
        x=t*math.cos(phi); y=t*math.sin(phi); z=r*z
        if compact:
            for coord in (x,y,z):pts.append(max(-32767,min(32767,int(round(coord*packing)))))
        else:
            pts.append(x); pts.append(y); pts.append(z)
        signs[i]=1 if v*radial(n,l,r)>=0 else 0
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
# Screen-space virtual trackball. x right, y up, z toward viewer.
def qmul(a,b):
    w,x,y,z=a; v,i,j,k=b
    return (w*v-x*i-y*j-z*k,w*i+x*v+y*k-z*j,
            w*j-x*k+y*v+z*i,w*k+x*j-y*i+z*v)
def qunit(q):
    f=1/math.sqrt(sum(v*v for v in q))
    return tuple(v*f for v in q)
def initial_view():
    # Match the previous yaw=.5, pitch=.3 projected orientation.
    a=(-PI/2-.3)/2
    return qmul((math.cos(a),math.sin(a),0,0),
                (math.cos(.25),0,0,math.sin(.25)))
def trackball(x,y,radius):
    u=(x-160)/radius; v=(115-y)/radius; d=u*u+v*v
    # Spherical centre, smooth hyperbolic continuation near/outside the rim.
    w=math.sqrt(1-d) if d<=.5 else .5/math.sqrt(d)
    f=1/math.sqrt(d+w*w)
    return u*f,v*f,w*f
def rotate_drag(q,a,b):
    x,y,z=a; i,j,k=b
    dq=(1+x*i+y*j+z*k,y*k-z*j,z*i-x*k,x*j-y*i)
    # Both vectors are on the front hemisphere; no pole singularity.
    if dq[0]<.000001:return q
    return qunit(qmul(qunit(dq),q))
def rotation_matrix(q):
    w,x,y,z=q
    return (1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),
            2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),
            2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y))

def ejecutar():
    import wifi_v15 as ui
    lcd=M5.Lcd
    n=1;l=0;m=0;sg=0; Z=1; cfg=config(Z); effective=1.
    orientation=initial_view(); zoom=1.; axes=True
    sensitivity=1; show_fps=False
    canvas=None; canvas_tried=False; preview_limit=400; mesh_step=2
    ring=[(math.cos(k*PI/36),math.sin(k*PI/36)) for k in range(72)]
    pts=None; signs=None; surface=None; mode=0; point_unit=1.
    mesh_projection=None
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
    def paint(target,yoff,preview,fps):
        # Draw either into a viewport-sized canvas or directly to the LCD.
        cy=115-yoff; top=30-yoff; bottom=200-yoff
        rect=target.fillRect; line=target.drawLine
        pixel=getattr(target,'drawPixel',None)
        if pixel is None:
            def pixel(x,y,col):rect(x,y,1,1,col)
        if yoff:
            def label(text,x,y):
                target.drawString(text,x,y)
        else:
            label=ui.text
        rect(0,top,320,170,BG)
        a,b,c,d,e,f,g,h,i=rotation_matrix(orientation)
        scale=(zoom*65/max(r90,.00001) if auto_scale else zoom*53.0) if mode==0 else zoom*74
        a*=scale;b*=scale;c*=scale;d*=scale;e*=scale;f*=scale
        def project(x,y,z):
            return int(160+a*x+b*y+c*z),int(cy-d*x-e*y-f*z),g*x+h*y+i*z
        if axes:
            for j,name in enumerate('XYZ'):
                v=[0.,0.,0.];v[j]=74/scale
                x,y,depth=project(*v)
                for k in range(1,16):
                    xx=160+(x-160)*k//16; yy=cy+(y-cy)*k//16
                    if 0<=xx<320 and top<=yy<bottom:pixel(xx,yy,0x8394a5)
                if 0<=x<305 and top<=y<bottom-15:label(name,x,y)
        if nodes and mode==0:
            for rr in roots:
                radius=int(rr*scale)
                if 2<=radius<=80:
                    for k in range(0,72,3 if preview else 1):
                        u,v=ring[k]
                        pixel(int(160+radius*u),int(cy+radius*v),0x8293a5)
        if mode==1:
            step=mesh_step if preview else 1
            # 18 and 36 are divisible by 2 and 3, including the poles/seam.
            for row in range(0,19,step):
                for col in range(0,36,step):
                    k=row*36+col
                    x0,y0,z0,sgn=surface[k]
                    x,y,depth=project(x0,y0,z0)
                    j=3*k;mesh_projection[j]=x;mesh_projection[j+1]=y;mesh_projection[j+2]=depth
            for row in range(0,19,step):
                for col in range(0,36,step):
                    k=row*36+col;sgn=surface[k][3];j=3*k
                    x=int(mesh_projection[j]);y=int(mesh_projection[j+1]);depth=mesh_projection[j+2]
                    for hidx in (row*36+(col+step)%36,k+36*step if row<18 else k):
                        if hidx==k or sgn!=surface[hidx][3]:continue
                        hj=3*hidx
                        xx=int(mesh_projection[hj]);yy=int(mesh_projection[hj+1]);dd=mesh_projection[hj+2]
                        color=(0xffb05c if sgn else 0x55caff) if depth+dd>=0 else (0x95602c if sgn else 0x28698e)
                        if 1<=x<319 and top+1<=y<bottom-1 and 1<=xx<319 and top+1<=yy<bottom-1:
                            line(x,y,xx,yy,color)
        else:
            # First N samples are an unbiased, stable subset of the full cloud.
            # No random regeneration, sorting or trig inside the point loop.
            count=min(len(signs),preview_limit) if preview else len(signs)
            size=2 if preview or count_points<1500 else 1
            # Unpack only through matrix coefficients, once per frame.
            a*=point_unit;b*=point_unit;c*=point_unit
            d*=point_unit;e*=point_unit;f*=point_unit
            j=0
            for k in range(count):
                x0=pts[j];y0=pts[j+1];z0=pts[j+2];j+=3
                x=int(160+a*x0+b*y0+c*z0)
                y=int(cy-d*x0-e*y0-f*z0)
                if 1<=x<318 and top+1<=y<bottom-2:
                    depth=g*x0+h*y0+i*z0
                    color=(0xffb05c if signs[k] else 0x55caff) if depth>=0 else (0x95602c if signs[k] else 0x28698e)
                    if size==1:pixel(x,y,color)
                    else:rect(x,y,2,2,color)
        rect(159,cy-1,3,3,0xffffff)
        if mode==0:
            rect(8,181-yoff,125,18,BG)
            rect(10,195-yoff,53,1,0xffffff)
            rect(10,192-yoff,1,6,0xffffff);rect(62,192-yoff,1,6,0xffffff)
            label('%.2g pm'%(53*52.9177/scale),10,181-yoff)
        if show_fps and preview:
            rect(222,top+2,98,15,BG)
            label('%d FPS'%fps if fps else '-- FPS',250,top+2)
    def render(preview=False,fps=0):
        nonlocal canvas,canvas_tried
        if not canvas_tried:
            canvas_tried=True
            try:
                # Allocate once in PSRAM, never a full screen buffer in heap.
                canvas=lcd.newCanvas(320,170,16,True)
                if canvas is None:raise MemoryError()
                if canvas.width()!=320 or canvas.height()!=170:raise MemoryError()
                canvas.setTextColor(0xffffff,BG)
                canvas.setTextSize(1)
            except Exception:
                canvas=None
                gc.collect()
        if canvas is not None:
            try:
                paint(canvas,30,preview,fps)
                canvas.push(0,30)
                return
            except Exception:
                # Older firmware or failed native allocation: use known LCD API.
                canvas=None
                gc.collect()
        # Batch direct LCD writes where supported; always close the transaction.
        start=getattr(lcd,'startWrite',None); end=getattr(lcd,'endWrite',None)
        if start is not None and end is not None:
            try:start()
            except Exception:start=None
        if start is not None and end is not None:
            try:paint(lcd,0,preview,fps)
            finally:end()
        else:paint(lcd,0,preview,fps)
    def header():
        lcd.fillScreen(BG)
        ui.text('%s %d%s | %s | Zef %.2f'%(SYMBOLS[Z-1],n,'spdfghi'[l],'Nube' if mode==0 else 'Malla',effective),6,4)
        ui.text(('Auto' if auto_scale else 'Fisica')+' R90 %.2g pm | %d pts'%(r90*52.9177,count_points) if mode==0 else 'Malla angular normalizada',6,17)
        for i,label in enumerate(('Orbital','-','+','Modo','Menu')):
            ui.button(label,i*64+1,204,62,32)
    while True:
        if pts is None:
            signs=None;surface=None;mesh_projection=None
            gc.collect()
            ui.screen('Calculando nube... %d pts'%count_points)
            effective=zeff(Z,n,l,cfg)
            compact=count_points==6000
            failed=False
            try:
                pts,signs,r90=cloud(n,l,m,sg,count_points,compact)
            except MemoryError:
                failed=True
            if failed:
                pts=None;signs=None;gc.collect()
                if count_points==650:
                    ui.choose('Memoria insuficiente',['Salir']);return
                fallback=POINT_OPTIONS[POINT_OPTIONS.index(count_points)-1]
                if ui.choose('Memoria insuficiente',['Usar %d puntos'%fallback,'Salir'])!=0:return
                count_points=fallback;continue
            if compact:
                point_unit=(4*n*n+12)/32767.0/effective
            else:
                point_unit=1.
                for i in range(len(pts)):pts[i]/=effective
            r90/=effective;roots=radial_nodes()
        if mode==1 and surface is None:
            surface=mesh(l,m,sg)
            if mesh_projection is None:
                mesh_projection=array('f')
                for _ in range(3*len(surface)):mesh_projection.append(0.)
        header();render()
        last=None; pressed=False; dirty=False; moved=False
        lastdraw=time.ticks_ms(); fps=0; preview_started=False
        while True:
            M5.update()
            if M5.Touch.getCount():
                p=M5.Touch.getTouchPointRaw(0);x,y=p[0],p[1]
                if not pressed and 204<=y<236 and 0<=x<320:
                    k=x//64
                    while M5.Touch.getCount():M5.update();time.sleep_ms(20)
                    ui.flash_button(('Orbital','-','+','Modo','Menu')[k],k*64+1,204,62,32)
                    if k==4:
                        j=ui.choose('OPCIONES',['Ejes ON/OFF','Restablecer vista','Informacion','Salir','Elemento','Configuracion','Escala Auto / Fisica','Numero de puntos','Nodos radiales ON/OFF','Sensibilidad de giro','FPS ON/OFF'])
                        if j==3:
                            canvas=None;gc.collect();return
                        if j==4:
                            g=ui.choose('NUMERO ATOMICO',['%d-%d'%(i+1,min(i+20,118)) for i in range(0,118,20)])
                            if g is not None:
                                q=ui.choose('ELEMENTO',['%d %s'%(i+1,SYMBOLS[i]) for i in range(g*20,min(g*20+20,118))])
                                if q is not None:Z=g*20+q+1;cfg=config(Z);pts=None;zoom=1.
                        elif j==5:
                            ui.choose('CONFIG '+SYMBOLS[Z-1],['%d%s %d e'%(a,'spdfghi'[b],cfg[a,b]) for a,b in ORDER if cfg[a,b]])
                        if j==6:auto_scale=not auto_scale;zoom=1.
                        elif j==7:
                            q=ui.choose('PUNTOS',[str(v) for v in POINT_OPTIONS])
                            if q is not None and count_points!=POINT_OPTIONS[q]:count_points=POINT_OPTIONS[q];pts=None
                        elif j==8:nodes=not nodes
                        elif j==9:
                            q=ui.choose('SENSIBILIDAD',['Baja','Normal','Alta'])
                            if q is not None:sensitivity=q
                        elif j==10:show_fps=not show_fps
                        if j==0:axes=not axes
                        elif j==1:orientation=initial_view();zoom=1.
                        elif j==2:ui.choose('MODELO APROXIMADO',[ 'n=%d l=%d |m|=%d'%(n,l,m),'E aprox %.3f eV'%(-13.6057*effective**2/n**2),'Nodos radiales: %d'%(n-l-1),'Nodos angulares: %d'%l,'R90 %.3g pm'%(r90*52.9177),'Nodos: '+', '.join('%.2g'%(v*52.9177) for v in roots)+' pm','Nube: densidad |psi|^2','Malla: amplitud angular','Naranja + / azul -'])
                        break
                    if k==0:
                        v=select()
                        if v is not None:n,l,m,sg=v;pts=None;zoom=1.
                    elif k==1:zoom=max(.4,zoom/1.25)
                    elif k==2:zoom=min(4.,zoom*1.25)
                    else:mode=1-mode
                    break
                if not pressed:
                    # Only a gesture STARTED in the viewport can rotate.
                    pressed=True
                    if 0<=x<320 and 30<=y<200:
                        last=trackball(x,y,(115,85,60)[sensitivity])
                        previous=(x,y)
                elif last is not None and (x,y)!=previous:
                    current=trackball(x,y,(115,85,60)[sensitivity])
                    orientation=rotate_drag(orientation,last,current)
                    last=current;previous=(x,y);dirty=True;moved=True
                now=time.ticks_ms()
                elapsed=time.ticks_diff(now,lastdraw)
                if last is not None and dirty and elapsed>=30:
                    fps=int(1000/max(1,elapsed)) if preview_started and elapsed<=250 else 0
                    preview_started=True
                    lastdraw=now;render(True,fps);dirty=False
                    cost=max(1,time.ticks_diff(time.ticks_ms(),now))
                    # Adjust workload to the actual display/CPU, without extra
                    # delay after a slow frame. Rate-limit changes in density.
                    if mode==0:
                        if cost>55:preview_limit=max(160,preview_limit*3//4)
                        elif cost<30:preview_limit=min(650,preview_limit+40)
                    elif cost>55:mesh_step=3
                    elif cost<25:mesh_step=2
            elif pressed:
                pressed=False;last=None;dirty=False;preview_started=False
                if moved:render()
                moved=False
            time.sleep_ms(5)
