# C1 — oportunidades FoamLens (2027-01-02)
Estado: propuesta, **no autorizada para implementación**. Caso C1 exclusivamente; no E1 ni D1.
- C1-FL01: grafo de conectividad hidráulica de metal líquido usando movilidad de cara nativa, no umbral de alpha por sí solo; distinguir conexión al depósito, almacenamiento y componente flotante. Mostrar defecto integrado original de filas gauge.
- C1-FL02: auditor de inventario masa metal y volumen por celda, flujos orientados por cara y frontera; separar contracción térmica, transformación y presión. No convertir defecto en porosidad.
- C1-FL03: seguimiento de superficie libre con coordenadas físicas, área y volumen; comparación con columna prismática a masa fija, sin confundir altura teórica con CFD.
- C1-FL04: energía sensible/latente una sola vez, interfaz CHT bilateral, curvas T(t), dT/dt y d²T/dt² solo con resolución adecuada.
- C1-FL05: comparación 2D/3D y refinamiento de malla/dt a tiempos físicos comunes; conservar datos crudos y procedencia; distinguir referencia manufacturada, corrida nativa y validación experimental.
Fuente: MasterProject rama postprimeravance/caso-c-contraccion, Analysis/analysis_tools/fs_c08_spatial_reference.py. JSON/CSV con SI y alcance explícito; importación real en FoamLens no verificada. Ningún cambio funcional en FoamLens.
