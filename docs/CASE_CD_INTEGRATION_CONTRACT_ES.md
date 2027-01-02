# Decisión del investigador — desarrollo independiente C1 y D1, futura integración E1

**Fecha:** 2027-01-02. **Estado:** decisión de arquitectura aceptada por el investigador; implementación acoplada no autorizada ni validada.

## Responsabilidades y límites

| Caso | Responsabilidad | Rama |
|---|---|---|
| C1/v1 | Conservación de masa, densidad, volumen, presión, flujo, superficie libre y alimentación | postprimeravance/caso-c-contraccion |
| D1/v1 | Cinética metalúrgica, nucleación, crecimiento, carbono, calor latente y recalescencia | postprimeravance/caso-d-recalentamiento |
| E1 (reserva conceptual) | Integración futura de ambos modelos con energía, masa y volumen coherentes | No creada |

A1 y B1 se preservan. C1 y D1 continúan en sus ramas y worktrees oficiales; no se fusionan entre sí. E1 es un identificador de planificación, no una configuración activa, un worktree, una rama oficial ni autorización para CFD. La futura identidad/ruta se incorpora al registro de nomenclatura únicamente cuando se apruebe su apertura.

## Interfaz común propuesta v0.1

Estado intrínseco del metal en cada celda o trayectoria material, no fracciones de volumen metal/aire:
- T [K], p [Pa], composición nominal y carbono en cada inventario de fase [kg C/kg metal]; base másica explícita.
- fL, fGammaPrimary, fGammaEutectic, fGraphite [kg fase/kg metal]; suma unitaria y no negatividad. La austenita total es la suma de sus dos contribuciones. Cementita u otras fases requieren una extensión versionada.
- Tasas de reacción netas, separadas de advección [kg fase/(kg metal s)], con suma cero; incrementos de reacción y transporte no se confunden. Calor latente por reacción [J/(kg metal s)], computado una sola vez.
- Propiedades sensibles y densidades intrínsecas de fase con procedencia, temperatura, composición y presión cuando proceda; intervalos de validez explícitos. Sin extrapolación silenciosa.
- Identificación del modelo, versión del esquema, SHA de código e insumos, tiempo, paso temporal, región y soporte espacial; estado persistente completo para reinicio.

D1 es autoridad única sobre la evolución cinética de fases en el futuro modo acoplado. C1 consume ese estado y no ejecuta otra ley independiente de solidificación. M0/M1/M2 y los modelos C1 históricos conservan sus usos autónomos como referencias. No inventar particiones grafito/austenita para modelos agregados; declarar capacidad ausente y rechazar acoplamiento que la requiera.

## Conservación y convenciones

Para fracciones másicas f_i y densidades intrínsecas rho_i, cierre inicial de volumen aditivo: v = sum(f_i/rho_i), rho_metal = 1/v. Es hipótesis a verificar con propiedades reales, no calibración de expansión grafítica. La composición global de carbono es la suma de inventarios de carbono por fase; el carbono transportado y el transferido por reacción deben conservarse según condiciones de contorno. Las fracciones VOF metal/gas son distintas de las fracciones de fase dentro del metal. El volumen metálico se obtiene de masas y densidades sin crear ni destruir masa por contracción. El cambio de volumen se descompone en contribuciones térmica, de reacción y presión mediante una convención de orden documentada; no se suma una segunda fuente de contracción derivada de la misma transformación.

Un único contrato de energía debe fijar la referencia y elegir entalpía con latente incorporado o calor sensible más fuente explícita; nunca ambas a la vez. Resolver trabajo mecánico, transporte de energía, contacto metal-molde y fuentes con coherencia temporal. La presión y la velocidad deben responder al cambio de volumen en el acoplamiento bidireccional; una caída de volumen local no demuestra porosidad ni cavidad.

## Escalera de integración (sin ejecutar aún)

1. C1 y D1: preservar pruebas independientes y referencias; verificar conservación, reinicio y discretización. D1 continúa laboratorio M0–M3, C1 continúa volumen/masa/presión.
2. Congelar interfaz versionada y comprobar intercambio 0D: D1 entrega una trayectoria metalúrgica y C1 calcula volumen por fase, sin realimentación. Pruebas sintéticas: contracción pura, expansión grafítica, compensación, reacción nula, carbon/masa/energía, unidades y rechazo de datos incompatibles.
3. Acoplamiento unidireccional espacial en geometría simple: homologar coordenadas/tiempos, transportar inventarios conservativamente, comparar con C1/D1 aislados y controlar densidades, fracciones y fuentes.
4. Abrir caso E1 solo después de revisión explícita de insumos y gates anteriores; acoplar presión, flujo, energía y cinética en un paso con rollback/reinicio, sin duplicar reacción, calor o cambio volumétrico durante correctores. Verificar límites desacoplados, malla y dt, balance de masa, carbono, energía, volumen y flujo de alimentación.
5. QuickCup 3D y validación experimental independiente: composición, propiedades con procedencia, curvas T(t), dT/dt, d²T/dt² cuando corresponda, evolución volumétrica medible y análisis espacial/termopares en FoamLens. No inferir validación física ni porosidad de un test sintético.

## Restricciones

No cambiar las leyes físicas aceptadas en C1/D1 por esta decisión. No mover, fusionar, resetear ni tocar worktrees o resultados nativos existentes. No iniciar CFD, seleccionar termopar real ni alterar los porcentajes de hitos. La creación de código de integración y su ejecución son entregas posteriores con evidencia propia. La ruta de diseño es común y se refleja en main y ramas C/D.

## Procedencia de la decisión

Decisión explícita del investigador del 2027-01-02: desarrollar contracción y recalescencia por separado, diseñando su interfaz desde ahora y acoplando posteriormente en caso independiente. Referencias de código en el momento de la decisión: C1 `2d51a480e10ea98637000dc51e9b2839f28a1329`; D1 `a21b9a669cce3f2351794f69fad71e05d44dd297`. No se declara aceptación física del modelo M3 ni del solver C1.
