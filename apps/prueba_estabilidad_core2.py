# Controlled exception diagnostic V0.1
import M5
def ejecutar():
    M5.begin()
    import wifi_v15 as ui
    k=ui.choose('PRUEBA ESTABILIDAD V0.1',['ValueError','RuntimeError','MemoryError simulado','SystemExit','KeyboardInterrupt','Retorno normal'])
    if k is None or k==5: return True
    if ui.choose('Provocar error controlado?',['Cancelar','Ejecutar prueba'])!=1: return True
    if k==0: raise ValueError('Prueba controlada')
    if k==1: raise RuntimeError('Prueba controlada')
    if k==2: raise MemoryError('Simulado sin agotar RAM')
    if k==3: raise SystemExit('Salida controlada')
    if k==4: raise KeyboardInterrupt('Interrupcion simulada')
    return True
