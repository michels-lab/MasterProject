# Bitácora de correcciones — primer avance de tesis

**Apertura:** 30-11-2026, hora local de México.  
**Base:** versión final entregada por el investigador, 22 páginas, `Primer Avance de Tesis - Michel Duarte.docx`; [registro del corte](README.md).  
**Alcance:** revisión editorial y científico-documental a partir de las observaciones del director de tesis comunicadas por el investigador. No es una transcripción de conversaciones privadas ni una nueva validación CFD. El Word original permanece intacto.

## Estado y reglas de continuidad

- Etapa editorial 1/3: captura y contraste de observaciones; etapa 2: edición integrada de una copia Word; etapa 3: control visual, referencias cruzadas y aprobación.
- Corte vigente: 34 observaciones registradas; 0/34 aplicadas al Word y 0/34 verificadas en una versión revisada. El total crecerá conforme lleguen observaciones. No equivale a progreso científico de la tesis.
- IDs permanentes C01–C34; agregar C35 en adelante, sin duplicar. Si se amplía una observación previa, conservar su ID y añadir la precisión con fecha. Leer esta bitácora antes de continuar en otro chat. Estados: REGISTRADA, POR VERIFICAR, PROPUESTA, APLICADA, VERIFICADA. No marcar aplicada sin editar el Word ni verificada sin comprobar el resultado.
- Preservar el original, ecuaciones matemáticas, datos, citas, figuras y formato institucional salvo modificación explícitamente acordada. No ejecutar CFD ni alterar casos o resultados para resolver observaciones editoriales.
- Prioridad de evidencia: caso original del director, propuesta de agosto 2026 y bibliografía ya usada, configuración efectiva del caso reportado, código fuente de OpenFOAM; bibliografía externa adicional si hace falta. Diferenciar evidencia comprobada de propuesta. No inventar versiones, datos de JMatPro o mediciones.

## Registro acumulado

| ID | Sección / alcance | Corrección acordada o propuesta | Estado |
|---|---|---|---|
| C01 | Preliminares / índice | Portada sin número visible; índice i, resumen ii; reiniciar arábiga en Introducción 1 mediante salto de sección. Actualizar índice tras paginar. | REGISTRADA |
| C02 | Resumen, resultados, tablas, conclusiones | Cambiar «inventario energético» por «balance energético» o «balance energético aproximado», conservando la distinción frente a cierre discreto del sistema metal–molde. No alterar valores ni ecuaciones; revisar símbolos de energía almacenada/liberada y nomenclatura. | REGISTRADA |
| C03 | Todo el documento | Escribir «método de Newton» y «método de Fourier» (o análisis térmico mediante las aproximaciones de Newton y Fourier); no tratarlos como autores de las afirmaciones. | REGISTRADA |
| C04 | Todas las ecuaciones | Identificador a la derecha dentro de paréntesis con prefijo «Ec.» (p. ej. (Ec. 1)); también en referencias del texto, con nombre físico cuando proceda. Renumerar y verificar concordancia tras agregar TAS–CE y decidir numeración por capítulo. | REGISTRADA |
| C05 | 2.3.3 | Explicar malla fija: discretización espacial y nodos no cambian por solidificación; la interfaz se representa por la evolución local de fracción líquida. No confundir con paso temporal fijo. Nombre informático del campo en implementación si resulta pertinente. | REGISTRADA |
| C06 | Introducción | Usar «En este trabajo, se mantendrá constante el contenido de manganeso (Mn)». No declarar valor definido sin evidencia (C11). | REGISTRADA |
| C07 | Introducción, resumen, objetivo y menciones pertinentes | Precisar «temperatura de inicio de solidificación de la austenita proeutéctica» (T_AS). Conservar título oficial hasta aprobación expresa para cambiarlo. | REGISTRADA |
| C08 | Introducción | Incorporar una relación empírica TAS–CE con referencia, unidades, límites y distinción CE químico / CE_AT. Usar fuentes de la propuesta, no atribuir una correlación al caso CFD original. | POR VERIFICAR |
| C09 | Introducción, ley de Fourier | Eliminar explicación simplificada del signo negativo; conservar ecuación y definición de variables. | REGISTRADA |
| C10 | Introducción | Sustituir «antecedente térmico» por identificación concreta del trabajo de Estrada Guzman (2022); explicar ampliación al incluir cantidad de movimiento y cambio de fase sin afirmaciones de validación. | REGISTRADA |
| C11 | 2.1, 2.2, cronograma | Verificar si se hicieron cálculos JMatPro y valor objetivo de Mn. Si no hay evidencia, redactar como actividad prevista: se determinará considerando interacción Mn–S y estabilidad de sulfuros; se mantendrá constante en las cuatro condiciones. Revisar afirmaciones de propiedades obtenidas y estado del cronograma. | POR VERIFICAR |
| C12 | Todas las tablas, figuras y ecuaciones | Introducir y mencionar cada elemento en texto antes de mostrarlo. Figura 1: geometría basada en copa QuickCup mostrada en la figura. Referenciar Tabla 4. Corregir referencia huérfana a Tabla 12 en pie de Figura 7 (no aparece en versión final). | REGISTRADA |
| C13 | Software | Identificar versión y desarrollador de cada software; JMatPro requiere versión, base de datos y módulo utilizados. OpenFOAM Foundation 14 confirmado para simulaciones; caso del director v13. Verificar SolidWorks, Gmsh, OpenCASCADE cuando corresponda y ParaView/FoamLens solo si se mencionan o utilizaron. No inventar versiones ni incluir herramientas no usadas. Referencias APA 7 pertinentes. | POR VERIFICAR |
| C14 | 2.3 | Omitir atribución informal al director en inicio de ecuaciones gobernantes, describir CHT metal/molde, foamMultiRun, módulos fluid/solid y volúmenes finitos. No atribuirse autoría del modelo original. Si se conserva atribución, comunicación personal/interna según criterio institucional (APA 7 normalmente solo en texto para comunicaciones no recuperables). | REGISTRADA |
| C15 | Todas las ecuaciones | Introducir físicamente cada ecuación antes de mostrarla, luego definir símbolos y unidades; iniciar continuidad explicando conservación de masa. Evitar elementos huérfanos. | REGISTRADA |
| C16 | 2.3.1 | «La flotabilidad y la resistencia de la zona pastosa integran el término fuente S_U». Eliminar «la velocidad resultante transporta energía». | REGISTRADA |
| C17 | 2.3.2 | Introducir ecuación de conservación de energía/transporte de entalpía en metal y ecuación de conducción transitoria del molde estacionario. Eliminar «El flujo de (4) transporta energía por advección; la conducción responde a grad T». Conservar expresiones y variables salvo revisión técnica explícita. | REGISTRADA |
| C18 | 2.3.3 | Usar «flotabilidad», formulación de tipo Boussinesq como término fuente de momento (no ecuación de estado Boussinesq); distinguir C14-3DB geométrico de familia física B14. Precisar temperatura de equilibrio en función de fracción líquida. Verificar signo del término fuente y referencia térmica contra código nativo antes de fijar expresión final. | REGISTRADA |
| C19 | 2.4.2–2.4.3 | Eliminar encabezado 2.4.3, integrar contenido en 2.4.2 «Selección y adaptación de las condiciones de frontera»; introducir Tabla 4 en texto antes de mostrarla; conservar información técnica. | REGISTRADA |
| C20 | Numeración global | Director recomienda numeración por capítulo para tesis final. Propuesta de aplicarla desde avance: Ec. 1.1, Ec. 2.1, Tabla 2.1, Figura 2.1, Figura 4.1; secuencias independientes y todas las referencias cruzadas actualizadas. Distinguir recomendación futura de requisito del avance. | PROPUESTA |

| C21 | 2.4.2 (antes 2.4.3) | Eliminar la frase de verificación de flujo normal nulo en 80 caras a 10 s en condiciones de frontera. Conservar el resultado y su alcance en 2.7.4; explicar volumen fijo mediante geometría fija y fronteras impermeables. | REGISTRADA |
| C22 | 2.4.2 y 2.6 | Aclarar que el 3D conserva coeficientes convectivos, emisividades y resistencia de contacto del 2D; agrupar superficies exteriores térmicamente equivalentes. Separar el detalle de referencia de presión para MPI: trasladar a configuración numérica solo si aporta información relevante y está verificado para las ejecuciones finales. | REGISTRADA |
| C23 | 2.5 | Sustituir «Se utilizaron seis bloques de blockMesh» por «Se utilizó la utilidad blockMesh de OpenFOAM para generar la malla del dominio bidimensional». | REGISTRADA |
| C24 | 2.5 y referencias | Citar Gmsh (Geuzaine & Remacle, 2009), explicar uso de OpenCASCADE para compartir interfaz conforme; comprobar versión efectiva según C13. Añadir referencia APA 7 verificada. | REGISTRADA |
| C25 | 2.5 y resto del manuscrito | Suprimir identificadores internos malla A/B no presentados; referirse a malla tridimensional conforme de 270 788 celdas hexaédricas utilizada para comparar paso fijo/adaptativo. Mantener nombres y trazabilidad en Git, no renombrar casos. Referenciar figura de malla y tabla geométrica antes de mostrarlas (C12). | REGISTRADA |

| C26 | 2.6 Configuración numérica | Eliminar «Si el flujo es másico, se convierte mediante ρ» del párrafo de Courant; presentar la ecuación de Co local antes de mostrarla, conservar fórmula y unidades de flujo volumétrico. Introducir Tabla 6 antes de mostrarla, indicando 3001 registros por configuración cada 0.1 s; distinguir máximo muestreado del máximo de todos los pasos. Mantener parámetros fijo/adaptativo, duración y MPI. Numeración provisional hasta C20. | REGISTRADA |

| C27 | 2.7.1 Curvas de enfriamiento | Introducir antes de Figura 3 la explicación física preliminar de las diferencias 2D/3D: el mayor cociente área de contacto metal–molde/volumen metálico en 3D favorece, en parte, la extracción térmica por unidad de volumen. Remitir al análisis cuantitativo posterior sin duplicarlo ni atribuir toda la diferencia a dimensionalidad. Conservar 3001 instantes comunes cada 0.1 s y rango 0–300 s. | REGISTRADA |

| C28 | 2.7.1 Factor de aceleración | Escribir S = t_fijo/t_adaptativo con «fijo» y «adaptativo» en subíndice real de Word; revisar subíndices y exponentes en toda la notación matemática. No confundir S de aceleración con contenido de azufre. | REGISTRADA |
| C29 | Tabla 8 (tiempos de ejecución) | Presentar tiempos acumulados de pared en segundos enteros: 2D fijo 36 758, adaptativo 667; 3D fijo 86 917, adaptativo 9 654. Mantener S=55.08 y 9.00 con dos decimales como propuesta editorial; calcular S con datos originales sin redondear. Conservar advertencia de equipos y escritura distintos; no benchmark controlado. | REGISTRADA |
| C30 | 2.7.2 Sensibilidad temporal | Reemplazar «La similitud térmica final no demuestra independencia temporal» por explicación explícita: temperaturas centrales finales similares no implican trayectorias de solidificación equivalentes; hay discrepancias transitorias de fracción líquida local, y falta evaluar distintos tamaños de paso temporal. No afirmar convergencia temporal demostrada. | REGISTRADA |
| C31 | Figuras 4–6, ejes, pies, tablas y discusión | Figura 4: denominar «Porcentaje volumétrico global de sólido (%)», 0–100; promedio ponderado por volumen de celda, multiplicado por 100. Figuras 5–6: «Fracción líquida local en el centro (–)», 0–1. Distinguir global/local en texto y usar «cuatro casos» en vez de «cuatro modelos» cuando sean combinaciones geometría/esquema temporal. Actualizar imágenes originales y pies, sin cambiar datos, colores o escalas. | REGISTRADA |
| C32 | 2.7.3 Velocidades | Usar notación científica para velocidades centrales residuales a 300 s: 2D fijo/adaptativo 3.77×10⁻⁴ mm/s; 3D fijo 1.786×10⁻³ y adaptativo 1.795×10⁻³ mm/s. Indicar que son pequeñas respecto a máximos centrales y no estrictamente nulas por resistencia finita de Darcy. Revisar magnitudes muy pequeñas en el documento. | REGISTRADA |
| C33 | Perfiles espaciales | Eliminar «Barridos espaciales.» como frase/título ambiguo y «Su análisis espacial detallado continúa». Explicar propósito, posiciones, orientaciones, muestreo y análisis pendiente de gradientes, velocidades y solidificación; distinguir configuración de perfiles de análisis efectivamente realizado. | REGISTRADA |

| C34 | 2.7.3 Extracción de calor y balance aproximado; Tabla 11; verificación energética | Precisar volumen de control metálico y contribuciones: calor transferido del metal al molde y al ambiente por superficie superior; disminución de entalpía sensible del metal; calor latente liberado por cambio de fase. Cambiar título a «Balance energético aproximado del dominio metálico a 300 s» y Q_inv por Q_lib de forma consistente. Definir discrepancia relativa absoluta, calor por unidad de masa y presentar Tabla 11 antes de mostrarla. Conservar datos originales; no confundir con cierre discreto del sistema metal–molde. Amplía C02. | REGISTRADA |

## Evidencia y pendientes específicos

### TAS–CE (C08)

- Propuesta de tesis de agosto 2026: CE = C + (Si + P)/3, atribuida a Domeij et al. (2025); antecedentes citan Stefanescu (2015) y del Campo-Castro et al. (2025) sobre TAS y composición. No se archivó aquí el binario de la propuesta.
- [Caso original CHT, fvModels](../../../doctor_original/cht/constant/metal/fvModels) y [bcFourier, fvModels](../../../doctor_original/bcFourier/constant/fvModels) prescriben Tsol=1423 K, Tliq=1473 K, L=228600 J/kg, alpha1e=0.8; no contienen una correlación TAS–CE en esos archivos.
- Correlación candidata identificada durante la revisión de referencias: CE_AT = 14.45 − 0.0089 T_AS, con T_AS en °C, despejable como (14.45 − CE_AT)/0.0089. Existe discrepancia de signo en el artículo de del Campo-Castro según la revisión previa; antes de incorporar, verificar texto original, fuente técnica primaria, signo, unidades, referencia APA exacta y aplicabilidad. No sustituir CE químico 3.9/4.2 directamente ni presentar los umbrales CFD como mediciones TAS. Mantener C08 abierta hasta resolverlo.

### JMatPro y Mn (C11, C13)

- [Trazabilidad JMatPro](../../../JMATPRO_OPENFOAM_TRACEABILITY_ES.md) y [carpeta termodinámica](../../../thermodynamics/jmatpro/) documentan plantillas y requisitos, no exportaciones originales verificadas por composición en el corte consultado. No consta aquí valor definitivo de Mn, versión ni base de datos. Solicitar confirmación o evidencia del investigador si los archivos no están en Git.
- Revisar metadatos STEP, logs de mallado y registros de instalación para SolidWorks, Gmsh y demás programas; no deducir la versión usada de la última versión disponible.

### Flotabilidad (C18)

- [C14 castIron](../../../cases_controlled_buoyancy/C14_topFixedFlux_explicitRef/constant/metal/materials/castIron): rhoConst, rho=6820 kg/m³.
- [C14 fvModels](../../../cases_controlled_buoyancy/C14_topFixedFlux_explicitRef/constant/metal/fvModels): beta=1.13e-4 K^-1, rhoRef=6820, solidificationMeltingSource.
- [B14 castIron](../../../cases_controlled_buoyancy/B14_topFixedFlux_explicitRef/constant/metal/materials/castIron): icoTabulated, densidad dependiente de temperatura; [B14 fvModels](../../../cases_controlled_buoyancy/B14_topFixedFlux_explicitRef/constant/metal/fvModels): beta=0 para la fuente de fase.
- [Preparación de campaña](../../../tools/prepare_campaign_200s.py) transfiere ambos archivos físicos a 3DB; [preparación del caso geométrico B](../../../cases_3d/C3D_05_step_gmsh_conformal/c14_physics/stage_c14_3d_case_b.py) conserva contrato C14. Esta evidencia respalda la distinción de formulaciones; no se inspeccionaron directamente los archivos comprimidos de cada ejecución de 300 s.
- Contrastar la expresión exacta y convención de signos con [fuente OpenFOAM 14](https://cpp.openfoam.org/v14/solidificationMelting_8C_source.html), sin confundir fuerza física con signo algebraico de ensamblado de la matriz.

### Condiciones de frontera y mallado (C21–C25)

- [Preparación del caso geométrico B](../../../cases_3d/C3D_05_step_gmsh_conformal/c14_physics/stage_c14_3d_case_b.py): el registro de adaptaciones indica que cinco parches exteriores con condiciones térmicas equivalentes se agrupan en moldOuterUnclassified, y que la referencia de presión del 2D se adapta a pRefCell 0 en la región metálica 3D. No confundir condiciones de frontera con el datum de presión.
- [fvSolution C14 original](../../../cases_controlled_buoyancy/C14_topFixedFlux_explicitRef/system/metal/fvSolution): pRefPoint (0.02 0.04 0.005) y pRefValue 1e5. La posición efectiva en la campaña paralela de 300 s no se comprobó aquí; no afirmar una coordenada ni ajuste específico sin evidencia. Puede omitirse del manuscrito si no es relevante.
- C21: el resultado de flujo de las 80 caras no debe perderse del registro de verificación de 10 s; eliminar solo la repetición en condiciones de frontera.
- C24: referencia bibliográfica verificada: Geuzaine, C., & Remacle, J.-F. (2009). Gmsh: A 3-D finite element mesh generator with built-in pre- and post-processing facilities. *International Journal for Numerical Methods in Engineering, 79*(11), 1309–1331. https://doi.org/10.1002/nme.2579. La versión de ejecución permanece pendiente (C13).
- C25: no afirmar independencia de malla ni cambiar geometría, recuentos o resultados; se elimina solamente la nomenclatura A/B del manuscrito.

### Versión efectiva de Gmsh (ampliación C13 y C24, 30-11-2026)

- Se revisaron los scripts `cases_3d/C3D_05_step_gmsh_conformal/Allmesh` y `scripts/build_step_mesh.py`, así como las bitácoras del 18–19 de noviembre sobre la malla aceptada de 270 788 HEX8. El pipeline usa los bindings Python de Gmsh instalados en Ubuntu WSL, OpenCASCADE, Delaunay 3D y subdivisión a hexaedros. El ejecutor comprueba `import gmsh` pero no registra la versión del módulo; MSH 2.2 es el formato de archivo, no la versión de Gmsh.
- La búsqueda en conversaciones anteriores recuperó la instrucción de instalación mediante apt, pero no una salida que confirme la versión efectivamente instalada. No se debe inferir la versión del paquete a partir de Ubuntu ni de la versión actual publicada.
- Recuperar el registro histórico local de instalación de `python3-gmsh` / `gmsh` y consultar `python3 -c 'import gmsh; print(gmsh.__version__)'` con el mismo intérprete que usa Allmesh, junto con `dpkg-query -W python3-gmsh gmsh`. Si se actualizó después del 19-11-2026, priorizar el historial de dpkg y los logs originales. No repetir mallado ni CFD.
- Estado: versión exacta POR VERIFICAR. La cita bibliográfica Geuzaine y Remacle (2009) queda registrada independientemente de la versión del ejecutable.

### Introducción a curvas de enfriamiento (C27)

Redacción propuesta: «Se compararon las cuatro configuraciones en 3001 instantes comunes, a intervalos de 0.1 s, desde el estado inicial hasta los 300 s de tiempo físico. En la Figura 3 se presentan las curvas de enfriamiento correspondientes a la posición central de los dominios metálicos. Se observa un enfriamiento más rápido en el modelo tridimensional, comportamiento que puede atribuirse, en parte, a su mayor relación entre el área de contacto metal–molde y el volumen metálico. Esta diferencia geométrica favorece la extracción de calor por unidad de volumen. Su influencia sobre la evolución térmica y la solidificación se analiza con mayor detalle en las secciones posteriores.»

Evidencia del [registro documental](README.md): 2D, V=16.00 cm³, A=12.00 cm², A/V=75.00 m⁻¹; 3D, V=47.98 cm³, A=63.49 cm², A/V=132.34 m⁻¹. Incremento de A/V ~76.5 %. La comparación posterior de calor saliente por masa (~350.8 frente a ~560.1 kJ/kg) apoya la discusión, sin aislar causalmente los efectos geométricos, convectivos o de la posición de las sondas. No repetir todo ese análisis en la introducción ni afirmar equivalencia de las geometrías. Numeración de figura provisional.

### Resultados y discusión (C28–C33; ampliación C12)

- Fuente: [transcripción histórica](TRANSCRIPCION_DOCUMENTO_ES.txt) y [registro de datos](README.md), cotejados con las observaciones del director. No son resultados nuevos.
- C28: (S=t_{fijo}/t_{adaptativo}), con etiquetas descriptivas en subíndice; tiempo de pared acumulado del solver, no tiempo físico ni preparación/posproceso.
- C29: preservar originales 36758.19, 667.40, 86917.18 y 9653.78 s; los enteros son únicamente formato de tabla. Se propone conservar decimales en S.
- C30: diferencias centrales finales de temperatura 0.06 K (2D) y 0.07 K (3D), diferencias locales máximas de fracción líquida 0.271 y 0.338. Redacción: «Aunque las temperaturas centrales obtenidas a los 300 s son similares para ambos esquemas temporales, durante la solidificación se presentan diferencias en la evolución de la fracción líquida local. Por lo tanto, se requiere evaluar diferentes tamaños de paso temporal para determinar la sensibilidad de los resultados a la discretización temporal».
- C31: porcentaje volumétrico global de sólido = 100 × suma(f_s,i × V_i) / suma(V_i); no es porcentaje en la sonda. Las gráficas locales de fase permanecen adimensionales. Revisar también la diferencia máxima de fracción volumétrica cuando se expresa como porcentaje (puntos porcentuales, no porcentaje relativo).
- Ampliación C12, 01-12-2026: distribuir el párrafo que actualmente aparece después de Figuras 4 y 5 para presentar individualmente Figuras 4, 5 y 6 ANTES de mostrarlas. Conservar discusión del plateau local próximo a 0.8 (eutéctico idealizado), transición central 3D anterior a 2D y discrepancias temporales; ubicar Figura 6 junto a discusión de fase, antes del apartado de velocidad si el flujo del documento lo permite. Referenciar todas las tablas, figuras y ecuaciones antes de mostrarlas; actualizar identificadores con numeración final.
- C32: valores locales, no máximos globales; mantener unidades mm/s y precisión original. También pueden expresarse como 0.377, 1.786 y 1.795 µm/s si se decide usar otra unidad de forma homogénea.
- C33, redacción propuesta: «Para estudiar la distribución espacial de temperatura, velocidad y fracción líquida en el metal, se definieron perfiles horizontales a 10, 20 y 30 mm desde la base, así como un perfil vertical central. En los casos tridimensionales se incorporaron nueve perfiles horizontales adicionales con orientaciones de 45°, 90° y 135°, además de cuatro perfiles verticales desplazados 10 mm respecto al centro. En ambos dominios se incluyó un perfil próximo a la superficie superior, a 39.75 mm de la base. Se configuraron 80 puntos de muestreo por línea; en los perfiles horizontales axiales tridimensionales, entre 68 y 72 puntos se localizaron dentro del dominio metálico. Estos perfiles permitirán evaluar los gradientes térmicos, la distribución de velocidades y la evolución espacial de la solidificación. La comparación sistemática de dichas magnitudes se realizará en la siguiente etapa de la investigación».
- Numeración de figuras y tabla provisional hasta C20. Para cambiar los ejes de las figuras 4–6 recuperar las series reales y regenerar únicamente la presentación; no digitalizar aproximadamente las curvas ni inventar datos.

### Balance energético del metal (C34; ampliación C02)

- [Transcripción original](TRANSCRIPCION_DOCUMENTO_ES.txt), sección 2.7.3 y Tabla 11: integración trapezoidal de potencia saliente hacia molde y ambiente a 0.1 s (3001 registros, 0–300 s). [researchDiagnostics de C14](../../../cases_controlled_buoyancy/C14_topFixedFlux_explicitRef/system/researchDiagnostics): metalBoundaryEnergyPower es surfaceFieldValue, región metal, suma de parches metalTop y metal_to_mold, campos energyAdvectiveFlux, heatFlux, energyFlux; metalTopEnergyPower y metalMoldEnergyPower los separan. metalSensibleEnthalpy integra rho*h. El código respalda el alcance de frontera; no se releyeron las series originales de 300 s para confirmar la columna exacta y convención de signo empleadas en cada integración. Antes de cerrar el Word, verificar dicha selección y no sumar los tres campos entre sí (energyFlux ya incorpora contribuciones).
- Q_sal = integral temporal de la suma de potencias térmicas salientes metal–molde y metal–ambiente, con signo positivo hacia fuera del metal. No sumar además el flujo del exterior del molde.
- Q_lib = H_sens(0) − H_sens(t) + m L [1 − media volumétrica de f_l(t)], inicialmente f_l=1 y densidad constante. Cambio de entalpía sensible y liberación latente son contribuciones a la disminución de energía almacenada, no flujos independientes que deban sumarse de nuevo al calor transferido. Sustituir Q_inv por Q_lib en ecuación, definiciones y discrepancia 100 abs(Q_sal−Q_lib)/Q_sal; calor específico transferido Q_sal/m.
- Nuevas etiquetas Tabla 11: calor transferido del metal al molde y al ambiente (kJ); disminución de entalpía sensible del metal (kJ); calor latente liberado por el metal (kJ); discrepancia relativa absoluta del balance (%); calor transferido por unidad de masa metálica (kJ/kg). Mantener cifras de [registro](README.md), no modificar precisión ni recalcular desde los valores redondeados de tabla.
- Redacción propuesta: «Para evaluar la consistencia energética del dominio metálico, se comparó el calor total transferido del metal al molde y al ambiente con la disminución de la entalpía sensible del metal y el calor latente liberado durante la solidificación. El calor transferido se obtuvo mediante la integración temporal de las potencias térmicas correspondientes a la interfaz metal–molde y a la superficie superior del metal, utilizando 3001 registros a intervalos de 0.1 s. En la Tabla 11 se presentan los resultados del balance energético aproximado para los cuatro casos a los 300 s de tiempo físico. La discrepancia relativa se determinó comparando el calor total transferido a través de las fronteras del metal con la suma de las contribuciones sensible y latente».
- Numeración provisional hasta C20. Mantener discrepancias inferiores a 0.10 % como comparación aproximada documentada, no prueba de conservación discreta ni validación experimental. Verificar términos de trabajo, fuentes, advección y signos si se amplía a cierre energético completo.

## Control de entrega de la futura versión Word

- [ ] Confirmar datos y fuentes de C08, C11 y C13; decidir C20.
- [ ] Aplicar las correcciones en una copia, sin modificar el original.
- [ ] Revisar coincidencia de cada identificador de ecuación, tabla y figura con sus referencias e introducción previa; ninguna huérfana.
- [ ] Comprobar paginación romana/arábiga e índice, continuidad de secciones, fórmulas, tablas, figuras y referencias APA 7; evitar autorreferencia innecesaria.
- [ ] Renderizar y revisar visualmente todas las páginas, comparar resultados numéricos y registrar excepciones.
- [ ] Registrar versión final y fecha de aprobación; actualizar estados de cada ID con evidencia.

## Historial

- 30-11-2026: apertura del registro con C01–C20. No se modificó el Word ni se ejecutó CFD. Próxima acción: incorporar las siguientes observaciones a esta bitácora antes de la edición integrada.

- 30-11-2026: se añadieron C21–C25, se contrastó el agrupamiento de fronteras con el script C14 3DB y se verificó la referencia de Gmsh. Se mantiene etapa editorial 1/3. Word y resultados CFD intactos.

- 30-11-2026: ampliación C13/C24; se revisó el pipeline Gmsh y su procedencia sin encontrar versión efectiva archivada. Pendiente comprobación local de historial de paquetes. No se modificaron simulaciones ni Word.

- 01-12-2026: incorporada C26 por observación de eliminación en la ecuación de Courant; se mantiene la evidencia del cálculo en los registros técnicos, sin cambiar fórmula, datos ni simulaciones. Etapa editorial 1/3; Word intacto. La versión de Gmsh continúa pendiente porque la distribución Ubuntu no es accesible actualmente.

- 01-12-2026: incorporada C27 para anticipar la explicación física de las diferencias térmicas 2D/3D mediante A/V. Datos contrastados con el registro documental; etapa editorial 1/3. Word y simulaciones intactos.

- 01-12-2026: siete observaciones procesadas, seis IDs nuevos C28–C33 y ampliación de C12. Se conservan datos originales, se precisan unidades y alcance global/local y se planifica reordenamiento de figuras. Etapa editorial 1/3, Word intacto.

- 01-12-2026: incorporada C34, ampliación de C02. Contrastado alcance de fronteras con researchDiagnostics C14 y la transcripción histórica. Pendiente cotejo de columna y signo de los registros originales de 300 s. Etapa editorial 1/3; Word y CFD intactos.
