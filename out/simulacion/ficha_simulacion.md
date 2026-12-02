# Etapa 4 — ficha de resultados (generada por simulacion.py)

1000 días simulados por escenario, pasos de 15 s, números aleatorios comunes.

## Validación contra la Etapa 3 (sin variación diaria)

| estrategia              |   simulacion |   ic95 |   analitico_etapa3 | dentro_del_ic   |
|:------------------------|-------------:|-------:|-------------------:|:----------------|
| Sin intervención        |        446.7 |    2.5 |              447.6 | True            |
| Operador actual         |        332   |    2.3 |              333.2 | True            |
| P1: solo inventario     |        342.9 |    2.4 |              343.5 | True            |
| P2: 1 ronda (9 h)       |        224.6 |    2.1 |              225.7 | True            |
| P2: 2 rondas (9 y 17 h) |        157.4 |    1.8 |              158   | True            |

## Resultados por escenario

| escenario                           | estrategia              |   fallas |   fallas_ic95 |   movidas |   movidas_ic95 |   costo |   costo_ic95 |   p95_fallas |
|:------------------------------------|:------------------------|---------:|--------------:|----------:|---------------:|--------:|-------------:|-------------:|
| Normal                              | Sin intervención        |    450.6 |           4.2 |       0   |            0   |   450.6 |          4.2 |          563 |
| Normal                              | Operador actual         |    335.8 |           4.1 |     162.9 |            0   |   368.4 |          4.1 |          443 |
| Normal                              | P1: solo inventario     |    346.7 |           4.2 |       0   |            0   |   346.7 |          4.2 |          457 |
| Normal                              | P2: 1 ronda (9 h)       |    228.4 |           3.5 |     146.1 |            0.7 |   257.6 |          3.5 |          322 |
| Normal                              | P2: 2 rondas (9 y 17 h) |    160.7 |           2.9 |     252.9 |            1.3 |   211.3 |          3   |          242 |
| Demanda alta (+20%)                 | Sin intervención        |    578.5 |           4.7 |       0   |            0   |   578.5 |          4.7 |          712 |
| Demanda alta (+20%)                 | Operador actual         |    460.4 |           4.6 |     162.9 |            0   |   493   |          4.6 |          588 |
| Demanda alta (+20%)                 | P1: solo inventario     |    473.6 |           4.6 |       0   |            0   |   473.6 |          4.6 |          607 |
| Demanda alta (+20%)                 | P2: 1 ronda (9 h)       |    337.8 |           4.2 |     155.8 |            0.6 |   369   |          4.2 |          452 |
| Demanda alta (+20%)                 | P2: 2 rondas (9 y 17 h) |    255.9 |           3.7 |     267.8 |            1.2 |   309.5 |          3.8 |          358 |
| Demanda baja (−20%)                 | Sin intervención        |    320.9 |           3.2 |       0   |            0   |   320.9 |          3.2 |          408 |
| Demanda baja (−20%)                 | Operador actual         |    214.6 |           2.9 |     162.9 |            0   |   247.2 |          2.9 |          293 |
| Demanda baja (−20%)                 | P1: solo inventario     |    221.8 |           3.1 |       0   |            0   |   221.8 |          3.1 |          306 |
| Demanda baja (−20%)                 | P2: 1 ronda (9 h)       |    134.5 |           2.3 |     126.7 |            0.9 |   159.9 |          2.4 |          201 |
| Demanda baja (−20%)                 | P2: 2 rondas (9 y 17 h) |     83.1 |           1.8 |     230.6 |            1.4 |   129.2 |          1.9 |          135 |
| Lluvia (−22%)                       | Sin intervención        |    305.2 |           3.2 |       0   |            0   |   305.2 |          3.2 |          388 |
| Lluvia (−22%)                       | Operador actual         |    200.9 |           2.8 |     162.9 |            0   |   233.5 |          2.8 |          277 |
| Lluvia (−22%)                       | P1: solo inventario     |    207.2 |           2.9 |       0   |            0   |   207.2 |          2.9 |          285 |
| Lluvia (−22%)                       | P2: 1 ronda (9 h)       |    124.9 |           2.2 |     123.6 |            1   |   149.6 |          2.2 |          186 |
| Lluvia (−22%)                       | P2: 2 rondas (9 y 17 h) |     75.8 |           1.6 |     226.9 |            1.5 |   121.2 |          1.7 |          123 |
| Tráfico (camión hasta 60 min tarde) | Sin intervención        |    448.3 |           4.1 |       0   |            0   |   448.3 |          4.1 |          563 |
| Tráfico (camión hasta 60 min tarde) | Operador actual         |    334.5 |           4   |     162.9 |            0   |   367   |          4   |          444 |
| Tráfico (camión hasta 60 min tarde) | P1: solo inventario     |    344.6 |           4.1 |       0   |            0   |   344.6 |          4.1 |          457 |
| Tráfico (camión hasta 60 min tarde) | P2: 1 ronda (9 h)       |    256.4 |           3.5 |     157.1 |            0.5 |   287.8 |          3.6 |          355 |
| Tráfico (camión hasta 60 min tarde) | P2: 2 rondas (9 y 17 h) |    188.8 |           3   |     288.9 |            1.1 |   246.6 |          3.1 |          274 |

## Matriz de costos (fallas + 0.2 × movidas)

| estrategia              |   Normal |   Demanda alta (+20%) |   Demanda baja (−20%) |   Lluvia (−22%) |   Tráfico (camión hasta 60 min tarde) |
|:------------------------|---------:|----------------------:|----------------------:|----------------:|--------------------------------------:|
| Sin intervención        |    450.6 |                 578.5 |                 320.9 |           305.2 |                                 448.3 |
| Operador actual         |    368.4 |                 493   |                 247.2 |           233.5 |                                 367   |
| P1: solo inventario     |    346.7 |                 473.6 |                 221.8 |           207.2 |                                 344.6 |
| P2: 1 ronda (9 h)       |    257.6 |                 369   |                 159.9 |           149.6 |                                 287.8 |
| P2: 2 rondas (9 y 17 h) |    211.3 |                 309.5 |                 129.2 |           121.2 |                                 246.6 |

## Criterios de decisión

| estrategia              |   Laplace (promedio) |   Wald (peor caso) |   Hurwicz (α = 0.5) |   Savage (máx. arrepentimiento) |
|:------------------------|---------------------:|-------------------:|--------------------:|--------------------------------:|
| Sin intervención        |                420.7 |              578.5 |               441.8 |                           269   |
| Operador actual         |                341.8 |              493   |               363.2 |                           183.5 |
| P1: solo inventario     |                318.8 |              473.6 |               340.4 |                           164.1 |
| P2: 1 ronda (9 h)       |                244.8 |              369   |               259.3 |                            59.5 |
| P2: 2 rondas (9 y 17 h) |                203.6 |              309.5 |               215.4 |                             0   |

Ganador por criterio: Laplace (promedio): **P2: 2 rondas (9 y 17 h)**, Wald (peor caso): **P2: 2 rondas (9 y 17 h)**, Hurwicz (α = 0.5): **P2: 2 rondas (9 y 17 h)**, Savage (máx. arrepentimiento): **P2: 2 rondas (9 y 17 h)**

## Robustez al retraso del camión

|   retraso_max_min | estrategia              |   fallas |   ic95 |
|------------------:|:------------------------|---------:|-------:|
|                 0 | Operador actual         |    334.6 |    3.7 |
|                 0 | P2: 1 ronda (9 h)       |    227.6 |    3.2 |
|                 0 | P2: 2 rondas (9 y 17 h) |    159.9 |    2.7 |
|                15 | Operador actual         |    335.5 |    3.7 |
|                15 | P2: 1 ronda (9 h)       |    233.2 |    3.3 |
|                15 | P2: 2 rondas (9 y 17 h) |    163.4 |    2.7 |
|                30 | Operador actual         |    335.5 |    3.7 |
|                30 | P2: 1 ronda (9 h)       |    240.9 |    3.3 |
|                30 | P2: 2 rondas (9 y 17 h) |    170.3 |    2.7 |
|                45 | Operador actual         |    335.5 |    3.7 |
|                45 | P2: 1 ronda (9 h)       |    249.4 |    3.3 |
|                45 | P2: 2 rondas (9 y 17 h) |    179.3 |    2.8 |
|                60 | Operador actual         |    335.5 |    3.7 |
|                60 | P2: 1 ronda (9 h)       |    258.2 |    3.3 |
|                60 | P2: 2 rondas (9 y 17 h) |    190.1 |    2.9 |
|                90 | Operador actual         |    335.5 |    3.7 |
|                90 | P2: 1 ronda (9 h)       |    274.6 |    3.5 |
|                90 | P2: 2 rondas (9 y 17 h) |    212.6 |    3   |
|               120 | Operador actual         |    335.5 |    3.7 |
|               120 | P2: 1 ronda (9 h)       |    291.2 |    3.6 |
|               120 | P2: 2 rondas (9 y 17 h) |    234.5 |    3.2 |
