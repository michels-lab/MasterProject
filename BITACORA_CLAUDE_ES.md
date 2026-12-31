# Bitácora de Claude (agente analista) — MasterProject

> **Nota de autoría:** este archivo lo escribe únicamente **Claude** (Anthropic), en el rol de agente analista, a petición del investigador. Contiene análisis y propuestas. **No es evidencia experimental, no es validación física, no cambia hitos ni porcentajes y no es una decisión del investigador.**

## Reglas de uso

- **Solo Claude escribe aquí.** El investigador y los demás agentes leen. Si algo debe corregirse, lo corrige Claude con una entrada nueva ("corrige a #NNN").
- **Append-only.** Las entradas no se reescriben. Cada una lleva fecha, SHA de lo que se leyó, qué se verificó, hallazgos, sugerencias y límites.
- **Cómo responde el agente ejecutor:** deja la evidencia (logs, manifiestos, SHA, máquina) en la rama del caso (C: `Sources/postprimeravance/caso-c-contraccion`; D: `Sources/postprimeravance/caso-d-recalentamiento`), no aquí. Claude la lee y registra aquí su análisis.
- **Lectura sin tocar worktrees vivos:** `git fetch origin main` y `git show origin/main:BITACORA_CLAUDE_ES.md`. No pull, checkout ni reset en un worktree que alimente un solver (AGENTS.md).
- **Roles:** Claude analiza y propone; el agente ejecutor corre pruebas; el investigador autoriza. Ninguna sugerencia se implementa ni se ejecuta como CFD sin autorización explícita.
- Una implementación que cambie la física es una versión nueva (v2) de C1 o D1, según `Sources/postprimeravance/NOMENCLATURA_CASOS_ES.md`.

## Índice de entradas

| # | Fecha | Tema | Estado |
|---|---|---|---|
| 001 | 2026-12-09 | Ecuaciones de contracción (C) y recalescencia (D): hallazgos y sugerencias | Abierta, a la espera de evidencia del ejecutor |

---

## Entrada 001 — 2026-12-09 — Ecuaciones de contracción (C) y recalescencia (D)

**Alcance.** Lectura del código que implementa la física de C (contracción, base FS-C08) y de D (recalescencia, D0/D1), más la reproducción local de sus pruebas sin OpenFOAM.

**Base inspeccionada.**

| Rama | SHA |
|---|---|
| main | `99e8db3f94bdcaf82c8f8cd7bd979f0fce28cc62` |
| C | `e103e878908f00a9c5ccbaac2698c29a22f1f22d` |
| D | `06d487faacbdd02a03f9ffa74a1a8cd23fb8c8ca` |

**Verificado localmente (contenedor del analista, sin OpenFOAM).**
- D0 y D1 reproducen los números declarados en la rama D (dt = 0.005 s: D0 +3.822185777 K γ y +7.872583039 K eutéctico; D1 +8.717547516 K y +11.26263033 K).
- C: test de presupuesto de volumen PASS (12 escenarios), 12/12 en el ledger y 4/4 en el contrato de aceptación.
- Orden temporal de D0 derivado de esos datos: 1.02 (γ) y 1.01 (eutéctico).

**Hallazgos principales.**
1. **D:** la fracción `cap·(1−exp(−Y))` subestima el crecimiento temprano si M_j es por volumen de celda (factor `cap` al inicio). La semántica de M_j es ambigua y debe fijarla el propietario del modelo.
2. **D:** el acoplamiento latente es explícito (orden 1 en dt). Una linealización semi-implícita debería llevarlo a orden 2.
3. **C:** el residuo del presupuesto discreto de volumen es una identidad algebraica; un PASS no prueba física de contracción.
4. **C:** `equilibrium` no puede producir recalescencia (si T sube, f_s baja). Falta nucleación y subenfriamiento.
5. **C:** `rhoSolidT(T)` única no puede representar la expansión grafítica del hierro (contrae, se expande en el eutéctico, vuelve a contraer).
6. **C (hipótesis, sin confirmar):** el escalado ∝ 1/Δt de la presión inicial (−20.79 → −167.09 kPa para dt 2 → 0.25 μs, cociente 8.04 con razón de dt 8) apunta a un salto de volumen por paso independiente de dt, es decir, una inconsistencia del estado inicial.
7. **C (hipótesis):** con K = 83.761 GPa la onda acústica recorre ~17 mm en 5 μs; el horizonte de 5 μs mide acústica de arranque, no contracción. La contracción ocurre en decenas a cientos de segundos.

**Sugerencias.** Cada una indica archivo y línea (según los SHA de arriba), propuesta, criterio de aceptación fijado antes de ejecutar y dependencias.

### Sugerencias del caso D (recalescencia)

#### D-01 — Fracción transformada restringida al inventario (Y/cap)
- **Dónde:** `populationKinetics.H:37-39`, función `fraction`: `f = cap·(1−exp(−4π/3·M3))`.
- **Observación:** si M_j es por volumen de celda (así lo dice el comentario del código), al inicio f ≈ cap·Y, mientras que el volumen real de esferas es Y (densidad constante). Con cap=0.2 (γ) la fracción temprana queda 5 veces por debajo; con cap=0.8 (eutéctico), 1.25 veces. El README de D dice "impingement within each prescribed reaction inventory", lo que sugiere otra normalización. **La semántica de M_j es ambigua y debe fijarla el propietario del modelo.**
- **Propuesta:** si M_j es por volumen de celda, usar `f = cap·(1−exp(−Y/cap))`. Como segunda fase, referir Y_e al líquido remanente (1−f_γ), porque γ y eutéctico compiten por el mismo líquido.
- **Aceptación (local, C++, sin OpenFOAM):** test de cohorte única con solución analítica: para Y≪1, f/Y→1; para Y→∞, f→cap; f monótona. Recalcular los 13 variantes de sensibilidad y reportar el delta sin reajustar parámetros.
- **Riesgo:** cambia la amplitud de la recalescencia sintética. Los parámetros son sintéticos: no ajustar a B14.

#### D-02 — Núcleos nuevos crecen un paso completo
- **Dónde:** `populationKinetics.H:47-51`. Se actualiza `m[0]` con los núcleos nuevos y luego se usa `a*m[0]`, de modo que los recién nacidos reciben el avance `a` completo.
- **Propuesta:** separar M0 anterior y Δ nuevos; los nuevos crecen con `a/2` (punto medio).
- **Aceptación:** con tres dt, la diferencia respecto al esquema actual disminuye con dt y el orden aparente no empeora. Cierre energético sin degradarse (hoy ~1e-6 J/kg).

#### D-03 — Acoplamiento latente semi-implícito
- **Dónde:** `caseDPopulationRecalescence.C:47` (`T.oldTime()`) y `:129` (`eqn += rho*latentRate_`): acoplamiento explícito. Medido: orden 1.02/1.01.
- **Propuesta:** linealizar S(T) ≈ S0 + S'(T−T0). Como la liberación decrece al subir T (S' < 0), el término se añade como `fvm::Sp` y es estabilizador. Requiere dΔf/dT analítico a partir de `a = μ·dT^n·dt` y `N = Ns·exp(−b/dT)`.
- **Aceptación:** banco de una celda con dt = 0.02, 0.01, 0.005 s: orden aparente ≥ 1.8; residuo energético no mayor que el actual; control sin latente = 0 K; reinicio idéntico. Primero referencia C++ local, luego nativo con autorización.

#### D-04 — Teq acopladas a la composición del líquido
- **Dónde:** `kinetics.H` (`validate`) y `populationKinetics.H`: `equilibriumK` constante por reacción, capacidades fijas e independientes.
- **Observación:** en un hierro hipoeutéctico real, el crecimiento de γ enriquece el líquido y desplaza el liquidus hacia el eutéctico. Hoy el eutéctico solo se activa por su propio subenfriamiento y γ puede crecer hasta su `cap` a cualquier T.
- **Propuesta:** Teq como función del estado (por ejemplo, lever rule o Scheil linealizada con CE/Si/Mn), con parámetros de procedencia. No importar coeficientes de otros hierros.
- **Aceptación:** con pendiente cero, regresión bit a bit con el comportamiento actual; con pendiente no nula, el eutéctico no se activa antes de que el líquido remanente alcance su Teq.
- **Estado:** requiere decisión del investigador (es un cambio de modelo) y datos (hito D7).

#### D-05 — Formulación entálpica y L(T)
- **Propuesta:** entalpía total H = h_s(T) + L·f_l y L(T) = L(Tref) − ∫Δcp dθ. **Estimación del analista, sin fuente:** con Δcp ~100 J/(kg·K) y 30 K de subenfriamiento, el ajuste sería del orden del 1% de L. Verificar con datos.
- **Dependencia:** datos trazables de cp(T) por fase (hito D7).

### Sugerencias del caso C (contracción)

#### C-01 — Diagnóstico de arranque: ¿salto de volumen en el paso 1? (prioridad 1)
- **Evidencia ya en el repo (README de C, sexto lote):** la presión inicial atribuida al término volumétrico metálico pasa de −20.79 a −167.09 kPa cuando dt baja de 2 a 0.25 μs. Cociente 8.04 con razón de dt 8: la presión escala ∝ 1/Δt. Un ritmo físico (dV/dt constante) daría una presión independiente de dt. Un escalado ∝ 1/Δt es lo esperable de un **salto de volumen por paso independiente de dt**.
- **Hipótesis (no demostrada):** el estado inicial no es consistente entre la densidad con que se inicializan `ml`/`ms` (`FS_C08_PhaseMassTransport.C:339-345`) y la densidad del paso 1 (T, geometría o transporte).
- **Procedimiento:** con los ledgers ya expuestos (términos de transporte, conversión y densidad, L1 y extremos locales), tabular para dt = 1, 0.5, 0.25, 0.125 μs y pasos 1 a 5 el volumen por paso (no el ritmo). Localizar celdas (índice, T, α) donde aparece.
- **Aceptación (falsable):** volumen del paso 1 ≈ constante con dt → hipótesis confirmada. Proporcional a dt → ritmo físico, hipótesis descartada.
- **Ejecución:** primero recuperar los logs existentes del lote 12. Solo si no existen, una corrida de ≤ 5 pasos con autorización.

#### C-02 — Escala temporal: el horizonte de 5 μs es acústico
- **Cuentas del analista:** K = 83.761 GPa y ρ ≈ 7000 kg/m³ → c ≈ 3.46 km/s; en 5 μs la onda recorre 17 mm (independiente de dt); c·dt = 3.5 / 1.7 / 0.86 / 0.43 mm por paso para dt = 1 / 0.5 / 0.25 / 0.125 μs.
- **Escala de la contracción:** tiempo difusivo ~ L²/α. Con α ≈ 6e-6 m²/s (**estimación sin fuente**, sustituir) son 67 s (2 cm) a 417 s (5 cm). A dt = 1 μs serían 7e7 a 4e8 pasos.
- **Propuesta:** formulación de bajo Mach: metal incompresible, ∇·u = S_v (térmica + cambio de fase) y dt ≫ acústico (1e-3 a 1e-1 s). El código ya trae `solveVolumePressureIncrement` (K=0). Usarlo con estado inicial consistente (C-01).
- **Aceptación:** independencia del dt (por ejemplo 1e-3, 5e-4, 2.5e-4 s) en un observable físico (volumen contraído integrado, T(t)) con orden aparente reportado.
- **Dependencia:** C-01. No se autoriza un horizonte mayor sin decisión del investigador.

#### C-03 — Γ cinético con la cinética de D1
- **Dónde:** `FS_C08_PhaseMassTransport.C:382-408` (`evaluateGamma`).
- **Observación:** `equilibrium` impone f_s(T) instantáneo: si T sube, f_s baja (remelting), así que produce meseta, no recalescencia. `kineticRelaxation` relaja hacia f_s(T) con τ(T): tampoco incluye nucleación ni subenfriamiento previo.
- **Propuesta:** Γ = ρ_metal·(Δf_γ + Δf_e)/dt con el estado de momentos persistido por celda. El transporte de esos campos con el líquido lo resuelve D5 en D: acoplar después de que D5 cierre. Mientras tanto, banco de una celda en C.
- **Aceptación:** T(t) de una celda con latente que reproduzca la recalescencia sintética de D1 (tolerancia fijada antes de ejecutar); masa conservada y ±Γ iguales y opuestas.

#### C-04 — Densidad del sólido dependiente de la composición (expansión grafítica)
- **Dónde:** `fsC08Material.template` (`rhoSolidT(T)` única) y `FS_C08_PhaseMassTransport.C` (densidades).
- **Observación:** el hierro con grafito contrae antes del eutéctico, se expande durante él y contrae después. Con una sola `rhoSolidT(T)` independiente de la historia no se puede representar. `STATUS.json` ya declara `graphitic_expansion_calibrated: false`.
- **Propuesta:** ρ_s = 1 / Σ(x_i/ρ_i(T)) con i = γ, grafito (cementita opcional) y x_i entregadas por D1. ρ_γ y ρ_gr con procedencia (JMatPro o fuente experimental); sin números inventados.
- **Aceptación (celda sintética):** v(T) con contracción antes del eutéctico, expansión neta durante y contracción posterior (signo de dV por tramo); con grafito = 0 reproduce el comportamiento actual bit a bit.
- **Nota:** el término `density` de `FS_C08_DiscreteVolumeBudget.H` ya absorbe el cambio si `rs` y `rs0` reflejan la composición. Verificarlo.

#### C-05 — Poro en lugar de abortar por presión no positiva
- **Observación:** el código rechaza el paso con presión no positiva (p. ej. dp mínimo −164 kPa con dt = 0.25 μs, documentado en el README de C). Físicamente, el volumen no alimentado se convierte en poro cuando la presión del líquido cae bajo un umbral ligado al gas disuelto y a la tensión superficial.
- **Propuesta:** criterio de poro p < p_poro que reparta el déficit en una fracción de poro conservando masa y volumen, en lugar de abortar.
- **Aceptación:** caso de cavidad cerrada con déficit conocido: volumen de poro = déficit hasta que la presión recupera p_poro; conservación.
- **Estado:** requiere datos (gas disuelto) y decisión del investigador. Depende de C-01 y C-02.

#### C-06 — Cu de Darcy desde la microestructura
- **Dónde:** `fsC08MushyMomentum.C:40`: `R = (ml+ms)·Cu·fS²/(fL³+q)` (forma de Voller–Prakash).
- **Propuesta:** con permeabilidad de Carman–Kozeny, Cu = 180·μ_l / (ρ·λ₂²), con λ₂ (espaciado de brazos secundarios) y μ_l(T) como entradas con procedencia. Mantener Cu manual como override.

| λ₂ | Cu (μ=6 mPa·s, ρ=7000) |
|---|---|
| 30 μm | 1.7e5 s⁻¹ |
| 50 μm | 6.2e4 s⁻¹ |
| 100 μm | 1.5e4 s⁻¹ |

- **Nota:** μ = 6 mPa·s es una **estimación del analista sin fuente**. Sustituir por dato trazable. Cu varía ~10 veces en el rango plausible de λ₂.
- **Aceptación:** con el Cu numérico equivalente reproduce R actual bit a bit; test unitario de Cu(λ₂).

#### C-07 — El presupuesto discreto de volumen es una identidad
- **Dónde:** `FS_C08_DiscreteVolumeBudget.H:35`. Con ml = ml0 + A − G y ms = ms0 + G, el residuo de volumen es cero algebraicamente. Un PASS verifica la aritmética, no la física.
- **Propuesta:** no usarlo como evidencia de física de contracción. Añadir una referencia analítica independiente: barra 1D con un extremo cerrado y alimentación en el otro, líquido incompresible y enfriamiento uniforme con fuente S_v [1/s]. La velocidad de alimentación es u(x) = S_v·x (magnitud).
- **Aceptación:** error relativo de u(x) por debajo de una tolerancia declarada antes de ejecutar.

### Orden y dependencias

| ID | Ejecuta | ¿CFD nueva? | Depende de | Bloqueo |
|---|---|---|---|---|
| D-01 | agente (C++ local) | no | decisión sobre semántica de M_j | propietario del modelo |
| D-02 | agente (C++ local) | no | D-01 | — |
| D-03 | agente (C++ local, luego nativo) | solo nativo, con autorización | D-01, D-02 | — |
| C-01 | agente (logs; corrida corta solo si faltan) | no, o ≤ 5 pasos | — | recuperar logs del lote 12 |
| C-07 | agente | no | — | — |
| C-02 | agente | sí | C-01 | autorización de horizonte |
| D-04, D-05 | investigador / agente | no | D-01 | datos (D7) y decisión de modelo |
| C-03, C-04 | agente | no (celda sintética) | D5 cerrado, D-01 | datos (JMatPro) |
| C-06 | agente | no | — | dato de λ₂ y μ_l |
| C-05 | agente | sí | C-01, C-02 | datos de gas disuelto |

Orden sugerido: D-01 → D-02 → D-03, en paralelo C-01 y C-07; luego C-02. El resto cuando haya datos o decisión.

**Pendiente de Claude.**
- Leer la evidencia de C-01 cuando el ejecutor la deje en la rama C, y registrar aquí si la hipótesis se confirma o se descarta.
- Esperar la decisión del investigador sobre la semántica de M_j (D-01).

**Límites.**
- Los hallazgos 1 a 5 son lectura de código y aritmética. Los hallazgos 6 y 7 son hipótesis que deben confirmarse con evidencia.
- Los valores de viscosidad, difusividad térmica y Δcp usados en las sugerencias son estimaciones del analista sin fuente; hay que sustituirlos por datos trazables.
- No se leyeron logs crudos de WSL ni binarios. Las cifras de los lotes de C salen del README (consola del investigador).
- No se modificó código fuente de ningún caso.

---

<!-- Nuevas entradas de Claude debajo de esta línea, con el mismo formato. -->
