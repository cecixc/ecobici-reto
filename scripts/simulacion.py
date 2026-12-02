# Etapa 4 - Simulación y comparación de estrategias
# Reto Ecobici, subred Polanco (MA2004B)
# Para correrlo: python scripts/simulacion.py --modelo out/modelo --opt out/optimizacion --out out/simulacion

import argparse, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# Lista de estaciones (igual que en la Etapa 3)

NODOS = ["211+212", "208", "204", "210", "217", "207", "205", "201", "225"]

# Horario del día y tamaño de los pasos de la simulación

T0, T1 = 5 * 60, 24 * 60 + 30  # de 05:00 a 00:30, en minutos
BLK = 15  # las tasas cambian cada 15 minutos
DT = 0.25  # cada paso de la simulación dura 15 segundos
PASOS = int((T1 - T0) / DT)  # número de pasos en el día

# Parámetros de la simulación

N_DIAS = 1000  # días simulados por escenario
SEMILLA = 2026
SD_DIARIO = 0.075  # variación del volumen de un día a otro (sale de la Etapa 2)
C_BASE = 0.2  # costo de mover una bici en fallas (igual que la Etapa 3)
HURWICZ_ALFA = 0.5  # peso del peor caso en el criterio de Hurwicz

# Escenarios de demanda: multiplican las tasas λ y μ de todo el día
# lluvia = 0.78 porque el 30 de septiembre (día con lluvia) tuvo 78% de los viajes de un miércoles normal

ESCENARIOS = {
    "Normal": dict(media=1.00, retraso=0),
    "Demanda alta (+20%)": dict(media=1.20, retraso=0),
    "Demanda baja (−20%)": dict(media=0.80, retraso=0),
    "Lluvia (−22%)": dict(media=0.78, retraso=0),
    "Tráfico (camión hasta 60 min tarde)": dict(media=1.00, retraso=60),
}

# Diccionario con cuántas bicis mete el operador en cada hora (sale al final de modelo.py)

PERFIL_OPERADOR = {7: 237, 8: 817, 9: 597, 10: 240, 11: 62, 12: 16, 13: 15, 14: 6, 15: 6,
                   16: 29, 17: 121, 18: 115, 19: 39, 20: 44, 21: 143, 22: 13, 23: 1}


# Leer las carpetas de entrada y salida desde la terminal

ap = argparse.ArgumentParser()
ap.add_argument("--modelo", default="out/modelo")
ap.add_argument("--opt", default="out/optimizacion")
ap.add_argument("--out", default="out/simulacion")
args = ap.parse_args()
os.makedirs(args.out, exist_ok=True)

# Leer los archivos de las Etapas 2 y 3

res = pd.read_csv(f"{args.modelo}/resumen_estaciones.csv", dtype={"codigo": str}).set_index("codigo")
tas = pd.read_csv(f"{args.modelo}/tasas_15min.csv", dtype={"codigo": str})
rep = pd.read_csv(f"{args.modelo}/reposiciones.csv", dtype={"codigo": str}).set_index("codigo")
pol = pd.read_csv(f"{args.opt}/politicas.csv", dtype={"codigo": str})
cmp3 = pd.read_csv(f"{args.opt}/comparacion.csv")

K = np.array([int(res.loc[s, "K"]) for s in NODOS])  # capacidad de cada estación


# Armar las tasas por paso de 15 segundos (una fila por bloque, una columna por estación)

def tasas(tp):
    m = []
    for s in NODOS:
        t = tas[(tas.codigo == s) & (tas.tasa == tp)].sort_values("min_inicio")
        m.append(t["corregida_por_hora"].to_numpy() / 60.0 * DT)  # eventos esperados en 15 s
    return np.array(m).T


LAM = tasas("lambda")  # retiros
MU = tasas("mu")  # arribos


def paso(h):
    # en qué paso de la simulación empieza la hora h
    return int((h * 60 - T0) / DT)


# ---------- Las estrategias ----------
# Cada estrategia dice con cuántas bicis empieza cada estación a las 05:00,
# en qué rondas pasa el camión (hora y objetivo) y si usa los movimientos del operador

def politica(nombre):
    p = pol[pol.estrategia == nombre].copy()
    x0 = np.array([int(p[p.codigo == s].x_05h.iloc[0]) for s in NODOS])
    rondas = []
    for h in sorted(p.hora.dropna().unique()):
        q = p[p.hora == h]
        rondas.append((int(h), np.array([int(q[q.codigo == s].objetivo.iloc[0]) for s in NODOS])))
    return x0, rondas


mitad = K // 2
ESTRATEGIAS = {
    "Sin intervención": dict(x0=mitad, rondas=[], operador=False),
    "Operador actual": dict(x0=mitad, rondas=[], operador=True),
    "P1: solo inventario": dict(x0=politica("P1")[0], rondas=[], operador=False),
    "P2: 1 ronda (9 h)": dict(zip(["x0", "rondas"], politica("P2_1")), operador=False),
    "P2: 2 rondas (9 y 17 h)": dict(zip(["x0", "rondas"], politica("P2_2")), operador=False),
    # Aquí se agrega la estrategia asignada por el curso cuando la tengamos, con el mismo formato:
    # "Asignada: ...": dict(x0=..., rondas=[(hora, objetivos), ...], operador=False),
}

# Movimientos netos del operador por hora y estación (igual que en la Etapa 3)

w = np.array([PERFIL_OPERADOR.get(h, 0) for h in range(24)], float)
w /= w.sum()
NETO = np.array([float(rep.loc[s, "neto_dia"]) for s in NODOS])
OPER = {paso(h): NETO * w[h] for h in range(5, 24) if w[h] > 0}


# ---------- El simulador ----------
# Simula todas las estrategias al mismo tiempo con los MISMOS números aleatorios
# (números aleatorios comunes): así las diferencias entre estrategias no son suerte

def simular(estrategias, media, retraso, n, semilla, sd=SD_DIARIO):
    rng = np.random.default_rng(semilla)
    nombres = list(estrategias)
    S, E = len(nombres), len(NODOS)

    # Factor del día: cada día simulado tiene más o menos gente que el promedio
    theta = media * np.clip(rng.normal(1, sd, n), 0.5, 1.5) if sd > 0 else np.full(n, media)

    # Bicis al inicio del día para cada estrategia, día y estación
    x = np.array([np.broadcast_to(estrategias[k]["x0"], (n, E)) for k in nombres]).astype(int)
    perdidos = np.zeros((S, n))
    rechazados = np.zeros((S, n))
    movidas = np.zeros((S, n))

    # Pasos en que llega el camión: si hay retraso, cada estación lo recibe en un momento al azar
    rondas = []
    for i, k in enumerate(nombres):
        for h, y in estrategias[k]["rondas"]:
            llegada = paso(h) + rng.integers(0, int(retraso / DT) + 1, size=(n, E))
            rondas.append((i, llegada, y))

    for t in range(PASOS):
        # Movimientos del operador al inicio de cada hora
        if t in OPER:
            d = OPER[t]
            d_entero = np.floor(d) + (rng.random((n, E)) < d - np.floor(d))  # si es 2.3, a veces 2 y a veces 3
            for i, k in enumerate(nombres):
                if estrategias[k]["operador"]:
                    x[i] = np.clip(x[i] + d_entero, 0, K)
                    movidas[i] += np.abs(d).sum()

        # Rondas del camión: deja la estación en su objetivo
        for i, llegada, y in rondas:
            m = llegada == t
            if m.any():
                movidas[i] += (np.abs(x[i] - y) * m).sum(axis=1)
                x[i] = np.where(m, y, x[i])

        # Llegadas aleatorias en este paso (Poisson con la tasa del bloque)
        b = int(t * DT // BLK)
        r = rng.poisson(theta[:, None] * LAM[b])  # gente que quiere sacar bici
        a = rng.poisson(theta[:, None] * MU[b])  # gente que quiere dejar bici
        primero_retiro = rng.random((n, E)) < 0.5  # si pasan las dos cosas, el orden es al azar

        # Retiro primero
        x1 = x - np.minimum(r, x)
        x1 = x1 + np.minimum(a, K - x1)
        # Arribo primero
        x2 = x + np.minimum(a, K - x)
        x2 = x2 - np.minimum(r, x2)

        # Contar fallas según el orden
        pr1 = r - np.minimum(r, x)  # retiros perdidos si el retiro va primero
        ra1 = a - np.minimum(a, K - (x - np.minimum(r, x)))
        ra2 = a - np.minimum(a, K - x)  # arribos rechazados si el arribo va primero
        pr2 = r - np.minimum(r, x + np.minimum(a, K - x))
        perdidos += np.where(primero_retiro, pr1, pr2).sum(axis=2)
        rechazados += np.where(primero_retiro, ra1, ra2).sum(axis=2)
        x = np.where(primero_retiro, x1, x2)

    fallas = perdidos + rechazados
    return {k: dict(fallas=fallas[i], movidas=movidas[i]) for i, k in enumerate(nombres)}


def ic(v):
    # media e intervalo de confianza del 95%
    m = v.mean()
    hw = 1.96 * v.std(ddof=1) / np.sqrt(len(v))
    return m, hw


# ---------- 1. Validación contra la Etapa 3 ----------
# Sin variación diaria (theta = 1) la simulación tiene que dar lo mismo que la fórmula de Kolmogorov

sim = simular(ESTRATEGIAS, media=1.0, retraso=0, n=N_DIAS, semilla=SEMILLA, sd=0)
analitico = dict(zip(["Sin intervención", "Operador actual", "P1: solo inventario",
                      "P2: 1 ronda (9 h)", "P2: 2 rondas (9 y 17 h)"], cmp3.E_fallas_dia))
val = []
for k, v in sim.items():
    m, hw = ic(v["fallas"])
    val.append(dict(estrategia=k, simulacion=round(m, 1), ic95=round(hw, 1),
                    analitico_etapa3=analitico.get(k, np.nan),
                    dentro_del_ic=bool(abs(m - analitico.get(k, np.nan)) <= hw)))
VAL = pd.DataFrame(val)
VAL.to_csv(f"{args.out}/validacion_simulacion.csv", index=False)
print("Validación contra la Etapa 3:\n" + VAL.to_string(index=False))


# ---------- 2. Todas las estrategias en todos los escenarios ----------

filas = []
for j, (esc, p) in enumerate(ESCENARIOS.items()):
    sim = simular(ESTRATEGIAS, p["media"], p["retraso"], N_DIAS, SEMILLA + j + 1)
    for k, v in sim.items():
        mf, hf = ic(v["fallas"])
        mm, hm = ic(v["movidas"])
        mj, hj = ic(v["fallas"] + C_BASE * v["movidas"])
        filas.append(dict(escenario=esc, estrategia=k,
                          fallas=round(mf, 1), fallas_ic95=round(hf, 1),
                          movidas=round(mm, 1), movidas_ic95=round(hm, 1),
                          costo=round(mj, 1), costo_ic95=round(hj, 1),
                          p95_fallas=round(np.percentile(v["fallas"], 95), 1)))
RES = pd.DataFrame(filas)
RES.to_csv(f"{args.out}/resultados_escenarios.csv", index=False)


# ---------- 3. Criterios de decisión ----------
# Matriz de costos: estrategias x escenarios, costo = fallas + c * bicis movidas (lo que minimizamos)

M = RES.pivot(index="estrategia", columns="escenario", values="costo")[list(ESCENARIOS)]
M = M.loc[list(ESTRATEGIAS)]
arrep = M - M.min(axis=0)  # matriz de arrepentimiento (Savage)

crit = pd.DataFrame({
    "Laplace (promedio)": M.mean(axis=1),
    "Wald (peor caso)": M.max(axis=1),
    f"Hurwicz (α = {HURWICZ_ALFA})": HURWICZ_ALFA * M.max(axis=1) + (1 - HURWICZ_ALFA) * M.min(axis=1),
    "Savage (máx. arrepentimiento)": arrep.max(axis=1),
}).round(1)
ganadores = {c: crit[c].idxmin() for c in crit.columns}  # en todos se escoge el menor costo
crit.to_csv(f"{args.out}/criterios_decision.csv")
M.round(1).to_csv(f"{args.out}/matriz_costos.csv")
arrep.round(1).to_csv(f"{args.out}/matriz_arrepentimiento.csv")


# ---------- 4. Robustez al tráfico: qué pasa si el camión llega cada vez más tarde ----------

retrasos = [0, 15, 30, 45, 60, 90, 120]
filas = []
for d in retrasos:
    sim = simular({k: ESTRATEGIAS[k] for k in ["Operador actual", "P2: 1 ronda (9 h)", "P2: 2 rondas (9 y 17 h)"]},
                  1.0, d, N_DIAS, SEMILLA + 100)
    for k, v in sim.items():
        m, hw = ic(v["fallas"])
        filas.append(dict(retraso_max_min=d, estrategia=k, fallas=round(m, 1), ic95=round(hw, 1)))
RET = pd.DataFrame(filas)
RET.to_csv(f"{args.out}/robustez_retraso.csv", index=False)


# ---------- Figuras ----------

plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False})
COL = ["#8a8a8a", "#d1495b", "#edae49", "#66a182", "#2e4057", "#6a4c93"]

# Fallas por escenario con intervalos de confianza

fig, ax = plt.subplots(figsize=(10, 4.5))
ancho = 0.8 / len(ESTRATEGIAS)
xs = np.arange(len(ESCENARIOS))
for i, (k, cl) in enumerate(zip(ESTRATEGIAS, COL)):
    sub = RES[RES.estrategia == k].set_index("escenario").loc[list(ESCENARIOS)]
    ax.bar(xs + i * ancho, sub.fallas, ancho, yerr=sub.fallas_ic95, color=cl, label=k, capsize=2)
ax.set_xticks(xs + ancho * (len(ESTRATEGIAS) - 1) / 2)
ax.set_xticklabels([e.replace(" (", "\n(") for e in ESCENARIOS], fontsize=8)
ax.set_ylabel("Fallas por día (media ± IC 95%)")
ax.set_title("Fallas por estrategia y escenario de demanda")
ax.legend(frameon=False, fontsize=7, ncol=3)
fig.tight_layout()
fig.savefig(f"{args.out}/fig_escenarios.png")
plt.close(fig)

# Fallas según cuánto se retrasa el camión

fig, ax = plt.subplots(figsize=(7, 4))
for k, cl in zip(["Operador actual", "P2: 1 ronda (9 h)", "P2: 2 rondas (9 y 17 h)"], [COL[1], COL[3], COL[4]]):
    sub = RET[RET.estrategia == k]
    ax.errorbar(sub.retraso_max_min, sub.fallas, yerr=sub.ic95, marker="o", ms=4, color=cl, label=k, capsize=2)
ax.set_xlabel("Retraso máximo del camión (min)")
ax.set_ylabel("Fallas por día (media ± IC 95%)")
ax.set_title("Robustez al tráfico")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(f"{args.out}/fig_retraso.png")
plt.close(fig)


# Guardar todo en un markdown para copiarlo al reporte

with open(f"{args.out}/ficha_simulacion.md", "w") as f:
    f.write("# Etapa 4 — ficha de resultados (generada por simulacion.py)\n\n")
    f.write(f"{N_DIAS} días simulados por escenario, pasos de {int(DT * 60)} s, números aleatorios comunes.\n\n")
    f.write("## Validación contra la Etapa 3 (sin variación diaria)\n\n" + VAL.to_markdown(index=False) + "\n\n")
    f.write("## Resultados por escenario\n\n" + RES.to_markdown(index=False) + "\n\n")
    f.write(f"## Matriz de costos (fallas + {C_BASE} × movidas)\n\n" + M.round(1).to_markdown() + "\n\n")
    f.write("## Criterios de decisión\n\n" + crit.to_markdown() + "\n\n")
    f.write("Ganador por criterio: " + ", ".join(f"{c}: **{g}**" for c, g in ganadores.items()) + "\n\n")
    f.write("## Robustez al retraso del camión\n\n" + RET.to_markdown(index=False) + "\n")


# Ver los resultados en la terminal

print("\nFallas por escenario (media ± IC 95%):")
print(RES.pivot(index="estrategia", columns="escenario", values="fallas")[list(ESCENARIOS)].loc[list(ESTRATEGIAS)].to_string())
print(f"\nMatriz de costos (fallas + {C_BASE} × movidas):\n" + M.round(1).to_string())
print("\nCriterios de decisión:\n" + crit.to_string())
print("\nGanador por criterio:", ganadores)
print("\nRobustez al retraso:\n" + RET.pivot(index="retraso_max_min", columns="estrategia", values="fallas").to_string())