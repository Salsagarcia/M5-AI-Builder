# Reacciones químicas V0.1 y Moléculas 3D V0.5
Primero instalar Moléculas 3D V0.5; después Reacciones V0.1. Ambas aplicaciones usan microSD (/sd/M5Chem). No se formatea nada y no se cambia el motor de optimización molecular. El Builder firma cada aplicación por separado.

## Prueba inicial
1. Moléculas 3D > Abrir > Guardar SD. Elegir un nombre. La biblioteca compartida se abre desde Abrir > Compartidas.
2. En Reacciones > Componentes > Añadir componente, escoger biblioteca compartida o modelos locales; seleccionar función y moles.
3. Por ejemplo, añadir etanol y ácido acético (1 mol de cada uno); elegir predicción automática o Esterificación. El balance teórico muestra acetato de etilo y agua (1 mol máximo de cada uno). Es una ecuación global educativa, no instrucciones de laboratorio ni garantía de rendimiento.
4. Productos > seleccionar producto > Ver 3D o Abrir Mol 3D. El modelo se guarda en la biblioteca y se abre con el lanzador firmado del Builder. Si no abre por falta de RAM, volver a Builder, abrir Moléculas 3D V0.5 y seleccionar el modelo desde Compartidas. El producto no se pierde.
5. Encadenar producto guarda la reacción y abre nueva etapa con el producto como reactivo.
6. Edición manual permite romper, unir y cambiar órdenes de enlaces, con control de valencia y conservación de átomos. Los pasos manuales son modificaciones hipotéticas, no intermediarios demostrados.

## Alcance y límites
- 9 ecuaciones globales iniciales orgánicas e inorgánicas, 12 modelos neutros con H explícito. Coincidencia de conectividad, no solo fórmula. Máximo 40 átomos por modelo de reacción, 8 componentes. No se admiten iones ni estereoquímica en V0.1.
- Predicción por reglas locales; estado compatible no equivale a viabilidad experimental. No se calcula selectividad o rendimiento real sin evidencia. Las cantidades son máximos estequiométricos.
- Condiciones T, P, pH, disolvente y catalizador registradas. Cálculo de ΔG° = ΔH° − TΔS° y log10 K, y log10 k de Arrhenius con datos introducidos por el usuario para esa reacción; unidades: T K, ΔH y Ea kJ/mol, ΔS J/(mol K). Se supone ΔH/ΔS constantes; no se modela aún el efecto cuantitativo de pH, P, disolvente ni catalizador, ni actividad/concentración real.
- Consulta opcional a PubChem de nombre, fórmula y masa de estructuras conocidas; no es un servicio de predicción de reacciones. La predicción local no requiere internet.
- Visualización rotatoria de estructuras 3D aproximadas y pasos manuales, no una animación de mecanismos reales ni cálculo cuántico. La optimización energética en Moléculas conserva el motor anterior. Pruebas simuladas de ecuaciones, conservación, edición, cálculo y biblioteca cruzada; pendiente validar el lanzamiento y la interfaz en el equipo físico.
