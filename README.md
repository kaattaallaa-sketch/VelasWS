# VelasWS

Asesor MT5 e investigacion de la metodologia VELAS.

- WSCore.mqh y WS_Velas.mq5: referencia operativa V1.11.
- METODO.md y PLAN_IMPLEMENTACION.md: metodologia y seguimiento.
- estudio/: herramientas de verificacion y replicas.
- lab/: motores seleccionados de auditoria y tutoria.

Los datos historicos USTEC, terminales MT5, resultados generados y archivos de experimentos se mantienen localmente. Para reproducir las pruebas C++ se requieren los datos locales lab/USTEC/*.npy.

Referencia historica: 3425 operaciones, 242.02 R, PF 1.268, DD 13.86 R (2019-2026, replica C++). No equivale a resultados futuros.

Las correcciones deben partir de la idea de trade previa al resultado y validarse contra la referencia, sin optimizar parametros retrospectivamente.
