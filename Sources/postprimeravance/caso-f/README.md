# F1/v1 — Densidad variable
Decisión del investigador 2027-01-02. Rama independiente. No modifica A1/B1/C1/D1 ni abre E1. Referencia histórica B14 2D: icoTabulated, hConst, beta explícita cero en fvModels. B14 histórico no es B1 Gmsh. Tabla original de 293.15 a 1773.15 K; cinco puntos adicionales son extrapolación diagnóstica histórica, no material validado. Cp=827 J/kg/K y mu=0.0055 Pa s, Pr=0.14 constantes; no se afirma Cp/k/mu variables. La tabla completa y SHA quedan en b14_reference.json y se contrasta con el archivo histórico intacto.

## Física y alcance
En volumen rígido, densidad prescrita variable y masa cerrada son incompatibles si cambia la densidad media. Se necesita flujo de frontera, cambio de volumen o un modelo termodinámico adecuado. El banco calcula el flujo neto requerido como diagnóstico; no introduce fuentes de masa en CFD. La comparación a volumen constante y masa constante son dos límites cinemáticos, no predicción de rechupe ni intervención en C1. No duplicar flotación explícita con EOS variable, ni calor latente con entalpía que ya lo contiene. No confundir la derivada beta=-rho'/rho de una tabla agregada con expansión térmica intrínseca de una fase.

## Próximo hito
Verificar referencia 0D y después auditar continuidad B14 real mediante campos rho, phi y V, con reloj nativo y frontera. Preparar caso Gmsh en copia independiente usando misma geometría y controles C14, comparar EOS y fuente de flotación como conjunto explícito, no cambiar A1/B1. No ejecutar CFD sin autorización específica. Propiedades adicionales requieren procedencia y consistencia de entalpía e integración. Salidas térmicas prescritas CSV no son curvas CFD; FoamLens import pendiente.

## Evidencia verificada
CI [53295145616](https://github.com/michels-lab/MasterProject/actions/runs/53295145616), fuente fe170b4f5e528d8be62758661c88f15bba15da51: 6 pruebas y dos controles PASS. En volumen prescrito de 1 cm3, enfriamiento de 1573.15 a 1373.15 K: 6740 a 6910 kg/m3; entrada neta requerida 0.00017 kg, residuo contable cero. Alternativa a masa fija: volumen cinemático -2.4602%. No es CFD, rechupe ni contracción física validada. Etapa 3/7, 2/7 hitos de referencia.
