"""
Distribución de ayuda en Piura durante lluvias de El Niño
Análisis de Algoritmos (SI3337) - Universidad Nacional de Piura

Cuatro algoritmos que resuelven juntos un solo problema:
  1. Mergesort    -> ¿a qué distrito atender primero?
  2. Mochila 0/1  -> ¿qué cargar en el camión?
  3. Dijkstra     -> ¿por qué ruta ir?
  4. Monte Carlo  -> ¿qué tan probable es llegar a tiempo?

Los nombres de los distritos son reales. Los puntajes, los pesos, los valores,
los tiempos de viaje y las probabilidades de bloqueo son SIMULADOS.

Uso:
  python ayuda_piura.py             resuelve el caso completo
  python ayuda_piura.py --analisis  además cuenta cuántas veces corre cada parte
  python ayuda_piura.py --medir     además mide los tiempos de ejecución
  python ayuda_piura.py --graficos  además guarda dos gráficos (pide matplotlib)

Solo usa la biblioteca estándar de Python 3, salvo --graficos.
"""
import heapq
import random
import sys
from itertools import product
from math import ceil, sqrt
from time import perf_counter

INF = float("inf")

# ---------------------------------------------------------------- DATOS

# (distrito, daño, población vulnerable, aislamiento), cada uno de 0 a 100
DISTRITOS = [
    ("Castilla", 70, 60, 45), ("Cura Mori", 96, 90, 100),
    ("Las Lomas", 30, 50, 50), ("La Arena", 80, 80, 70),
    ("El Tallán", 84, 80, 95), ("Tambogrande", 20, 40, 40),
    ("Catacaos", 94, 90, 80), ("La Unión", 60, 50, 50),
    ("Chulucanas", 72, 70, 55), ("Morropón", 50, 60, 75),
    ("Sechura", 56, 60, 45), ("Bernal", 70, 80, 70),
]

# (suministro, peso en toneladas, valor)
SUMINISTROS = [
    ("Carpas", 6, 35), ("Alimentos", 4, 35), ("Agua", 7, 60),
    ("Medicinas", 6, 55), ("Higiene", 2, 20), ("Frazadas", 5, 10),
]
CAPACIDAD = 15  # toneladas

# (punto, punto, minutos, probabilidad de que la lluvia bloquee la vía)
# P = almacén en Piura; D = distrito de destino
VIAS = [
    ("P", "A", 20, 0.05), ("P", "B", 50, 0.10), ("P", "C", 70, 0.10),
    ("A", "B", 65, 0.10), ("B", "C", 15, 0.05), ("A", "E", 50, 0.10),
    ("B", "E", 55, 0.20), ("B", "F", 70, 0.20), ("C", "G", 25, 0.20),
    ("F", "G", 15, 0.10), ("E", "F", 45, 0.10), ("E", "H", 65, 0.10),
    ("F", "H", 10, 0.20), ("F", "D", 50, 0.30), ("G", "D", 70, 0.30),
    ("H", "D", 20, 0.10),
]
LIMITE = 150  # minutos máximos para llegar


# ---------------------------------------------------------------- 1. MERGESORT

def indice(daño, vulnerables, aislamiento):
    """Índice de prioridad: 50 % daño, 30 % vulnerables, 20 % aislamiento."""
    return (5 * daño + 3 * vulnerables + 2 * aislamiento) / 10


def mergesort(lista):
    """Ordena pares (nombre, índice) de mayor a menor. Θ(n log n)."""
    if len(lista) <= 1:                  # caso base
        return lista
    medio = len(lista) // 2
    izq = mergesort(lista[:medio])       # T(n/2)
    der = mergesort(lista[medio:])       # T(n/2)
    return fusionar(izq, der)            # Θ(n)


def fusionar(izq, der):
    """Une dos listas ya ordenadas. Θ(n)."""
    res, i, j = [], 0, 0
    while i < len(izq) and j < len(der):
        if izq[i][1] >= der[j][1]:       # >= lo hace estable
            res.append(izq[i])
            i += 1
        else:
            res.append(der[j])
            j += 1
    return res + izq[i:] + der[j:]


def contar_comparaciones(lista, nivel=0, cuenta=None):
    """Comparaciones de Mergesort en cada nivel del árbol."""
    cuenta = {} if cuenta is None else cuenta
    if len(lista) <= 1:
        return lista, cuenta
    medio = len(lista) // 2
    izq, _ = contar_comparaciones(lista[:medio], nivel + 1, cuenta)
    der, _ = contar_comparaciones(lista[medio:], nivel + 1, cuenta)
    i = j = 0
    while i < len(izq) and j < len(der):
        cuenta[nivel] = cuenta.get(nivel, 0) + 1
        if izq[i][1] >= der[j][1]:
            i += 1
        else:
            j += 1
    return fusionar(izq, der), cuenta


# ---------------------------------------------------------------- 2. MOCHILA 0/1

def mochila(items, W):
    """Programación dinámica. Devuelve (valor, elegidos, tabla). O(n·W)."""
    n = len(items)
    dp = [[0] * (W + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        _, peso, valor = items[i - 1]
        for w in range(W + 1):
            dp[i][w] = dp[i - 1][w]        # no llevarlo
            if peso <= w:                  # llevarlo, si cabe
                con = valor + dp[i - 1][w - peso]
                dp[i][w] = max(dp[i][w], con)

    elegidos, w = [], W                    # reconstruir
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            elegidos.append(items[i - 1][0])
            w -= items[i - 1][1]
    return dp[n][W], elegidos[::-1], dp


def mochila_voraz(items, W):
    """Para comparar: toma primero el mejor valor/peso. No siempre es óptimo."""
    total, elegidos = 0, []
    for nombre, peso, valor in sorted(items, key=lambda x: -x[2] / x[1]):
        if peso <= W:
            W -= peso
            total += valor
            elegidos.append(nombre)
    return total, elegidos


# ---------------------------------------------------------------- 3. DIJKSTRA

def crear_grafo(vias):
    """Lista de adyacencia de un grafo no dirigido."""
    grafo = {}
    for u, v, t, *_ in vias:
        grafo.setdefault(u, []).append((v, t))
        grafo.setdefault(v, []).append((u, t))
    return grafo


def dijkstra(grafo, origen):
    """Tiempos mínimos desde el origen. O((V + E) log V)."""
    dist = {v: INF for v in grafo}
    previo = {}
    dist[origen] = 0
    cola = [(0, origen)]                     # montículo
    while cola:
        d, u = heapq.heappop(cola)           # el más cercano
        if d > dist[u]:                      # entrada antigua
            continue
        for v, t in grafo[u]:
            if d + t < dist[v]:              # relajar la vía
                dist[v] = d + t
                previo[v] = u
                heapq.heappush(cola, (dist[v], v))
    return dist, previo


def reconstruir(previo, destino):
    """Sigue los nodos previos desde el destino hasta el origen."""
    ruta = [destino]
    while ruta[-1] in previo:
        ruta.append(previo[ruta[-1]])
    return ruta[::-1]


# ---------------------------------------------------------------- 4. MONTE CARLO

def tiempo_llegada(vias, origen, destino):
    """Minutos de la mejor ruta con las vías dadas, o INF si no hay ruta."""
    grafo = crear_grafo(vias)
    grafo.setdefault(origen, [])
    dist, _ = dijkstra(grafo, origen)
    return dist.get(destino, INF)


def monte_carlo(vias, N, limite, semilla=2026):
    """Estima P(llegar en <= limite minutos). N veces Dijkstra."""
    azar = random.Random(semilla)
    exitos = 0
    for _ in range(N):
        abiertas = [v for v in vias if azar.random() >= v[3]]
        if tiempo_llegada(abiertas, "P", "D") <= limite:
            exitos += 1
    p = exitos / N
    margen = 1.96 * sqrt(p * (1 - p) / N)  # 95 % de confianza
    return p, margen


def probabilidad_exacta(vias, limite):
    """Recorre los 2^E escenarios. Solo sirve en grafos pequeños.

    Devuelve la probabilidad total y, para cada vía, la que habría
    si esa vía se reforzara y nunca se bloqueara.
    """
    total, reforzada = 0.0, [0.0] * len(vias)
    for estado in product([True, False], repeat=len(vias)):
        abiertas = [v for v, ok in zip(vias, estado) if ok]
        if tiempo_llegada(abiertas, "P", "D") > limite:
            continue
        prob = 1.0
        for v, abierta in zip(vias, estado):
            prob *= (1 - v[3]) if abierta else v[3]
        total += prob
        for k, abierta in enumerate(estado):
            if abierta:
                reforzada[k] += prob / (1 - vias[k][3])
    return total, reforzada


# ---------------------------------------------------------------- SOLUCIÓN INTEGRADA

def resolver_caso():
    datos = [(nombre, indice(*x)) for nombre, *x in DISTRITOS]
    orden = mergesort(datos)
    valor, carga, dp = mochila(SUMINISTROS, CAPACIDAD)
    dist, previo = dijkstra(crear_grafo(VIAS), "P")
    ruta = reconstruir(previo, "D")

    print("1. MERGESORT: orden de atención")
    for k, (nombre, i) in enumerate(orden, 1):
        print(f"   {k:>2}. {nombre:<12} {i:g}")
    _, cuenta = contar_comparaciones(datos)
    n, niveles = len(datos), len(cuenta)
    print(f"   Comparaciones por nivel: {cuenta}, total {sum(cuenta.values())}")
    print(f"   Máximo teórico: {n * niveles - 2**niveles + 1}")

    print("\n2. MOCHILA 0/1: carga del camión")
    for fila in dp:
        print("   " + " ".join(f"{x:>3}" for x in fila))
    print(f"   Programación dinámica: {carga}, valor {valor}")
    v_voraz, c_voraz = mochila_voraz(SUMINISTROS, CAPACIDAD)
    print(f"   Método voraz:          {c_voraz}, valor {v_voraz}")

    print("\n3. DIJKSTRA: ruta más rápida")
    print(f"   Tiempos desde P: {dist}")
    print(f"   Ruta: {' -> '.join(ruta)} ({dist['D']} min)")

    print(f"\n4. MONTE CARLO: probabilidad de llegar en {LIMITE} min o menos")
    for N in (10, 100, 1_000, 10_000):
        p, margen = monte_carlo(VIAS, N, LIMITE)
        print(f"   N = {N:>6}: {p:.1%} ± {margen:.1%}")
    q = round(p, 2)
    print(f"   Para un margen de 1 punto: N = {ceil(1.96**2 * q * (1 - q) / 0.01**2)}")
    exacta, reforzada = probabilidad_exacta(VIAS, LIMITE)
    print(f"   Valor exacto ({2**len(VIAS)} escenarios): {exacta:.2%}")
    print("   Vías que más conviene reforzar:")
    for q, v in sorted(zip(reforzada, VIAS), reverse=True)[:5]:
        print(f"      {v[0]}-{v[1]}: sube a {q:.1%} (+{q - exacta:.1%})")

    print("\nPLAN FINAL")
    print(f"   Atender primero a {orden[0][0]}, llevar {', '.join(carga)},")
    print(f"   ir por {' -> '.join(ruta)} en {dist['D']} min.")
    print(f"   Probabilidad de llegar a tiempo: {p:.1%} ± {margen:.1%}")


# ---------------------------------------------------------------- ANÁLISIS: CONTEO DE OPERACIONES

def contar_mochila(items, W):
    """Veces que se ejecuta cada parte de mochila()."""
    c = {"celdas creadas": (len(items) + 1) * (W + 1), "comparaciones": 0, "sumas": 0}
    for _, peso, _ in items:
        for w in range(W + 1):
            c["comparaciones"] += 1          # if peso <= w
            if peso <= w:
                c["sumas"] += 1              # con = valor + ...
    return c


def contar_dijkstra(grafo, origen):
    """Veces que se ejecuta cada parte de dijkstra()."""
    c = {"inserciones": 1, "extracciones": 0, "antiguas": 0, "vecinos": 0}
    dist = {v: INF for v in grafo}
    dist[origen] = 0
    cola = [(0, origen)]
    while cola:
        d, u = heapq.heappop(cola)
        c["extracciones"] += 1
        if d > dist[u]:
            c["antiguas"] += 1
            continue
        for v, t in grafo[u]:
            c["vecinos"] += 1
            if d + t < dist[v]:
                dist[v] = d + t
                heapq.heappush(cola, (dist[v], v))
                c["inserciones"] += 1
    return c


def analizar():
    print("\nCONTEO DE OPERACIONES")
    print("   Mergesort, comparaciones frente a n log2 n:")
    for k in (4, 8, 12, 16):
        n = 2**k
        _, cuenta = contar_comparaciones(lista_al_azar(n))
        total = sum(cuenta.values())
        print(f"      n = {n:>6}: {total:>7}   n log2 n = {n * k:>8}   razón {total / (n * k):.2f}")
    print(f"   Mochila:  {contar_mochila(SUMINISTROS, CAPACIDAD)}")
    print(f"   Dijkstra: {contar_dijkstra(crear_grafo(VIAS), 'P')}")


# ---------------------------------------------------------------- MEDICIONES

def burbuja(lista):
    """Para comparar con Mergesort. O(n²)."""
    a = lista[:]
    for i in range(len(a) - 1, 0, -1):
        cambio = False
        for j in range(i):
            if a[j][1] < a[j + 1][1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                cambio = True
        if not cambio:
            break
    return a


def cronometrar(funcion, *args, veces=5):
    """Mejor tiempo de varias repeticiones, en milisegundos."""
    mejor = INF
    for _ in range(veces):
        inicio = perf_counter()
        funcion(*args)
        mejor = min(mejor, perf_counter() - inicio)
    return mejor * 1000


def lista_al_azar(n):
    azar = random.Random(n)
    return [(f"d{i}", azar.random()) for i in range(n)]


def grafo_al_azar(V):
    """Grafo conexo con V nodos y 4V vías."""
    azar = random.Random(V)
    vias = [(i, azar.randrange(i), azar.randint(1, 100)) for i in range(1, V)]
    while len(vias) < 4 * V:
        u, v = azar.randrange(V), azar.randrange(V)
        if u != v:
            vias.append((u, v, azar.randint(1, 100)))
    return crear_grafo(vias)


def cobertura(repeticiones=1000, N=1000):
    """Fracción de intervalos del 95 % que contienen el valor exacto."""
    exacta, _ = probabilidad_exacta(VIAS, LIMITE)
    aciertos = 0
    for semilla in range(repeticiones):
        p, margen = monte_carlo(VIAS, N, LIMITE, semilla)
        aciertos += abs(p - exacta) <= margen
    return aciertos / repeticiones


def medir():
    """Cuadruplica la entrada y compara cuánto crece el tiempo."""
    azar = random.Random(1)
    items = [(f"s{i}", azar.randint(1, 50), azar.randint(1, 100)) for i in range(100)]
    pruebas = {
        "Burbuja (n)": ([1000, 2000, 4000], lambda n: (burbuja, lista_al_azar(n))),
        "Mergesort (n)": ([20_000, 40_000, 80_000], lambda n: (mergesort, lista_al_azar(n))),
        "Mochila (W)": ([2000, 4000, 8000], lambda W: (mochila, items, W)),
        "Dijkstra (V)": ([5000, 10_000, 20_000], lambda V: (dijkstra, grafo_al_azar(V), 0)),
        "Monte Carlo (N)": ([2500, 5000, 10_000],
                            lambda N: (monte_carlo, VIAS, N, LIMITE)),
    }
    print("\nMEDICIONES (ms, mejor de 5)")
    for nombre, (tams, preparar) in pruebas.items():
        ts = [cronometrar(*preparar(t)) for t in tams]
        datos = "  ".join(f"{t}: {ms:.1f}" for t, ms in zip(tams, ts))
        print(f"   {nombre:<16} {datos}   al cuadruplicar: x{ts[2]/ts[0]:.1f}")

    print(f"\nCOBERTURA: {cobertura():.1%} de 1000 intervalos contiene el valor exacto")

    print("\nMERGESORT Y BURBUJA CON LA MISMA ENTRADA (ms)")
    for n in (250, 500, 1000, 2000, 4000):
        datos = lista_al_azar(n)
        m = cronometrar(mergesort, datos)
        b = cronometrar(burbuja, datos, veces=3)
        print(f"   n = {n:>4}: mergesort {m:7.2f}   burbuja {b:8.2f}")


def graficos():
    import matplotlib.pyplot as plt

    tams = [250, 500, 1000, 2000, 4000]
    listas = [lista_al_azar(n) for n in tams]
    plt.figure()
    plt.plot(tams, [cronometrar(burbuja, x, veces=3) for x in listas], "o-", label="Burbuja")
    plt.plot(tams, [cronometrar(mergesort, x) for x in listas], "o-", label="Mergesort")
    plt.xlabel("Cantidad de distritos (n)")
    plt.ylabel("Milisegundos")
    plt.legend()
    plt.savefig("tiempos_ordenamiento.png", dpi=150)

    Ns = [10, 30, 100, 300, 1000, 3000, 10_000, 30_000]
    plt.figure()
    plt.plot(Ns, [monte_carlo(VIAS, N, LIMITE)[0] for N in Ns], "o-", label="Estimación")
    plt.axhline(probabilidad_exacta(VIAS, LIMITE)[0], ls="--", label="Valor exacto")
    plt.xscale("log")
    plt.xlabel("Simulaciones (N)")
    plt.ylabel("Probabilidad de llegar a tiempo")
    plt.legend()
    plt.savefig("convergencia_monte_carlo.png", dpi=150)
    print("\nGráficos guardados en la carpeta actual.")


if __name__ == "__main__":
    resolver_caso()
    if "--analisis" in sys.argv:
        analizar()
    if "--medir" in sys.argv:
        medir()
    if "--graficos" in sys.argv:
        graficos()
