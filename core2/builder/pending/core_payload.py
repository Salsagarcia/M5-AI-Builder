import M5
import sys
import time
BASE = "/flash/m5_ai_builder"
if BASE not in sys.path:
    sys.path.insert(0, BASE)
import manager
import progreso_v13a as pr
FONDO = 0x172333
PANEL = 0x30445A
VERDE = 0x205030
AZUL = 0x315875
BLANCO = 0xFFFFFF
def iniciar():
    M5.begin()
    def texto(msg, x, y, tam=1):
        M5.Lcd.setTextSize(tam)
        M5.Lcd.setTextColor(BLANCO, FONDO)
        M5.Lcd.drawString(str(msg), x, y)
    pagina = 0
    def dibujar():
        nonlocal pagina
        apps = manager.listar()
        total_paginas = max(1, (len(apps) + 2) // 3)
        if pagina >= total_paginas:
            pagina = total_paginas - 1
        zonas = []
        M5.Lcd.fillScreen(FONDO)
        texto("M5-AI Builder", 15, 12, 2)
        texto("V0.17f", 250, 17)
        w,c=pr.wifi()
        M5.Lcd.setTextSize(1)
        M5.Lcd.setTextColor(c,FONDO)
        M5.Lcd.drawString(w,190,35)
        texto("APLICACIONES", 15, 52)
        texto(str(pagina + 1) + "/" + str(total_paginas), 275, 52)
        for i, nombre in enumerate(apps[pagina*3:pagina*3+3]):
            y = 72 + i * 43
            M5.Lcd.fillRect(12, y, 296, 37, PANEL)
            texto(nombre[:30], 25, y + 12)
            zonas.append((y, y + 37, nombre))
        M5.Lcd.fillRect(12, 207, 143, 28, VERDE)
        M5.Lcd.fillRect(165, 207, 143, 28, AZUL)
        texto("AJUSTES", 55, 215)
        texto("CATALOGO", 205, 215)
        print("Aplicaciones:", apps)
        return zonas
    def esperar_toque():
        while M5.Touch.getCount() > 0:
            M5.update()
            time.sleep_ms(40)
        while True:
            M5.update()
            if M5.Touch.getCount() > 0:
                p = M5.Touch.getTouchPointRaw(0)
                x, y = p[0], p[1]
                while M5.Touch.getCount() > 0:
                    M5.update()
                    time.sleep_ms(40)
                return x, y
            time.sleep_ms(40)
    def boton(etiqueta, x, y, ancho, color):
        M5.Lcd.fillRect(x, y, ancho, 38, color)
        texto(etiqueta, x + 12, y + 13)
    def gestionar(nombre):
        while True:
            M5.Lcd.fillScreen(FONDO)
            texto("GESTION DE APP", 15, 12, 2)
            texto(nombre[:35], 15, 58)
            boton("EJECUTAR", 12, 94, 143, VERDE)
            boton("DESINSTALAR", 165, 94, 143, 0x853737)
            boton("VOLVER", 12, 166, 296, AZUL)
            x, y = esperar_toque()
            if 166 <= y <= 204 and 12 <= x <= 308:
                return
            if 94 <= y <= 132:
                if 12 <= x <= 155:
                    print("Ejecutando:", nombre)
                    ok = manager.ejecutar(nombre)
                    M5.Lcd.fillScreen(FONDO)
                    texto("Ejecucion correcta" if ok else "Error ejecucion", 15, 80)
                    boton("VOLVER", 12, 166, 296, AZUL)
                    esperar_toque()
                elif 165 <= x <= 308:
                    M5.Lcd.fillScreen(FONDO)
                    texto("CONFIRMAR BORRADO", 12, 20, 2)
                    texto(nombre[:35], 15, 76)
                    texto("Se borrara su archivo .py", 15, 100)
                    boton("SI, BORRAR", 12, 166, 143, 0x853737)
                    boton("CANCELAR", 165, 166, 143, AZUL)
                    xx, yy = esperar_toque()
                    if 166 <= yy <= 204 and 12 <= xx <= 155:
                        ok, mensaje = manager.desinstalar(nombre)
                        M5.Lcd.fillScreen(FONDO)
                        texto(mensaje, 15, 85)
                        boton("VOLVER", 12, 166, 296, AZUL)
                        esperar_toque()
                        if ok:
                            return
    try:
        import wifi_v15
        if wifi_v15.load():
            wifi_v15.auto()
    except Exception as e:
        print("WiFi auto: error")
    zonas = dibujar()
    import core_boot
    if core_boot.pending():
        import wifi_v15
        if wifi_v15.choose("Confirmar nuevo Builder",["Conservar version","Restaurar anterior"])==0:
            core_boot.confirm()
        else:
            import machine
            machine.reset()
        zonas = dibujar()
    anterior = False
    wifi_last=None
    wifi_poll=time.ticks_ms()
    print("M5-AI Builder V0.17f iniciado")
    while True:
        M5.update()
        if time.ticks_diff(time.ticks_ms(),wifi_poll)>=1000:
            wifi_poll=time.ticks_ms()
            try:
                connected=wifi_v15.auto_tick()
                if connected!=wifi_last:
                    wifi_last=connected; zonas=dibujar()
            except Exception: pass
        if M5.BtnA.wasPressed():
            paginas = max(1, (len(manager.listar()) + 2) // 3)
            pagina = (pagina - 1) % paginas
            zonas = dibujar()
        elif M5.BtnC.wasPressed():
            paginas = max(1, (len(manager.listar()) + 2) // 3)
            pagina = (pagina + 1) % paginas
            zonas = dibujar()
        elif M5.BtnB.wasPressed():
            zonas = dibujar()
        pulsado = M5.Touch.getCount() > 0
        if pulsado and not anterior:
            punto = M5.Touch.getTouchPointRaw(0)
            x, y = punto[0], punto[1]
            if 207 <= y <= 235:
                if 12 <= x <= 155:
                    try:
                        import wifi_v15
                        k=wifi_v15.choose("AJUSTES",["WiFi","Actualizar Builder","Prueba teclado BLE","BLE propio experimental"])
                        if k==0: wifi_v15.menu()
                        elif k==2: wifi_v15.ble_keyboard_test()
                        elif k==3: wifi_v15.ble_psk_test()
                        elif k==1:
                            import core_ota
                            core_ota.menu()
                    except Exception as e:
                        print("Error en ajustes")
                        M5.Lcd.fillScreen(FONDO)
                        texto("Error en ajustes", 8, 80)
                        esperar_toque()
                    zonas = dibujar()
                elif 165 <= x <= 308:
                    print("Abriendo catalogo...")
                    while M5.Touch.getCount() > 0:
                        M5.update()
                        time.sleep_ms(50)
                    time.sleep_ms(150)
                    try:
                        import catalogo_v09b
                        catalogo_v09b.iniciar()
                    except Exception as e:
                        print("Error catalogo V0.9b:", repr(e))
                        try:
                            import catalogo
                            catalogo.iniciar()
                        except Exception as e2:
                            print("Error catalogo anterior:", repr(e2))
                    while M5.Touch.getCount() > 0:
                        M5.update()
                        time.sleep_ms(50)
                    zonas = dibujar()
            elif 12 <= x <= 308:
                for y1, y2, nombre in zonas:
                    if y1 <= y <= y2:
                        while M5.Touch.getCount() > 0:
                            M5.update()
                            time.sleep_ms(40)
                        gestionar(nombre)
                        zonas = dibujar()
                        break
        anterior = pulsado
        time.sleep_ms(50)
