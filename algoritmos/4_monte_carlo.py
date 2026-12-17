"""
4. Monte Carlo: ¿qué tan probable es llegar a tiempo?

Cada vía puede bloquearse por la lluvia. Se sortean los bloqueos, se repite Dijkstra y se cuenta cuántas veces se llega en 150 minutos o menos.
Análisis de Algoritmos (SI3337) - Universidad Nacional de Piura
Datos simulados. Uso: python 4_monte_carlo.py
"""
import heapq
import random
from itertools import product
from math import ceil, sqrt

INF = float("inf")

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


azar = random.Random(2026)
exitos = 0
for k in range(1, 11):
    abiertas = [v for v in VIAS if azar.random() >= v[3]]
    bloqueadas = [f"{v[0]}-{v[1]}" for v in VIAS if v not in abiertas]
    t = tiempo_llegada(abiertas, "P", "D")
    exitos += t <= LIMITE
    print(f"{k:>2}. {'llega' if t <= LIMITE else 'NO llega':<9} {t} min   bloqueadas: {', '.join(bloqueadas) or 'ninguna'}")
print(f"\nLlegó a tiempo en {exitos} de 10 simulaciones")


for N in (10, 100, 1_000, 10_000):
    p, margen = monte_carlo(VIAS, N, LIMITE)
    print(f"N = {N:>6}: {p:.1%} ± {margen:.1%}")

q = round(p, 2)
print(f"\nPara un margen de 1 punto: N = {ceil(1.96**2 * q * (1 - q) / 0.01**2)}")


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


exacta, reforzada = probabilidad_exacta(VIAS, LIMITE)
print(f"Valor exacto ({2**len(VIAS)} escenarios): {exacta:.2%}")
print("\nVías que más conviene reforzar:")
for nueva, v in sorted(zip(reforzada, VIAS), reverse=True)[:5]:
    print(f"  {v[0]}-{v[1]}: sube a {nueva:.1%} (+{(nueva - exacta) * 100:.1f} puntos)")
