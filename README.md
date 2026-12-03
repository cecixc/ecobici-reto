# Reto Ecobici — Smart Bicycle Redistribution under Uncertainty
MA2004B Optimización Estocástica · Equipo 4 · Subred Polanco (10 estaciones), días hábiles de septiembre 2026

## Dónde está cada etapa
| Etapa | Código | Resultados |
|---|---|---|
| 1. Datos y subred | `scripts/limpieza.py`, `scripts/subred.py` | `datos/`, `out/polanco/` |
| 2. Modelo estocástico | `scripts/modelo.py` | `out/modelo/` |
| 3. Optimización | `scripts/optimizacion.py` | `out/optimizacion/` |
| 4. Simulación y escenarios | `scripts/simulacion.py` | `out/simulacion/` |
| 5. Impacto y conclusiones | — | en proceso |

Documentos: `docs/` (Parte 1 y Etapa 2). Notebook de la Etapa 2: `notebooks/`.

## Instalación
    python3 -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt

## Reproducir
Con el CSV limpio incluido (`datos/viajes_limpios.csv.gz`, 1,173,180 viajes):

    python scripts/subred.py --limpios datos/viajes_limpios.csv.gz --estaciones datos/estaciones.csv --out out/polanco
    python scripts/modelo.py --limpios datos/viajes_limpios.csv.gz --estaciones datos/estaciones.csv --out out/modelo
    python scripts/optimizacion.py --modelo out/modelo --out out/optimizacion
    python scripts/simulacion.py --modelo out/modelo --opt out/optimizacion --out out/simulacion

Desde los datos crudos (no incluidos por tamaño):
- `public_data_web_2026-09.csv`: https://ecobici.cdmx.gob.mx/datos-abiertos/
- `station_information.json`: https://gbfs.mex.lyftbikes.com/gbfs/en/station_information.json

      python scripts/limpieza.py --csv public_data_web_2026-09.csv --gbfs station_information.json --out out

`optimizacion.py` tarda ~1 min y `simulacion.py` ~1.5 min.

## Resultados principales
| Estrategia | Fallas/día | Bicis movidas/día |
|---|---|---|
| Operador actual | 333 | 163 |
| Solo inventario a las 05:00 | 344 | 0 |
| 1 ronda a las 9 h | 226 (−32%) | 146 |
| 2 rondas (9 y 17 h) | 158 (−53%) | 253 |

La simulación (1,000 días por escenario, IC 95%) confirma que las dos políticas le ganan al operador con demanda normal, alta, baja, lluvia y retraso del camión.