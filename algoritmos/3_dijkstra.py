"""
3. Dijkstra: ¿por qué ruta ir?

Halla la ruta más rápida desde el almacén (P) hasta el distrito de destino (D) en un mapa de 9 puntos y 16 vías.
Análisis de Algoritmos (SI3337) - Universidad Nacional de Piura
Datos simulados. Uso: python 3_dijkstra.py
"""
import heapq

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


def mostrar_pasos(grafo, origen):
    """Imprime los tiempos después de visitar cada nodo."""
    nodos = [v for v in grafo if v != origen]
    dist = {v: INF for v in grafo}
    dist[origen] = 0
    visitados = set()
    print("Visita     " + "".join(f"{v:>6}" for v in nodos))
    while len(visitados) < len(grafo):
        u = min((v for v in grafo if v not in visitados), key=lambda v: dist[v])
        visitados.add(u)
        marcas = set()
        for v, t in grafo[u]:
            if v not in visitados and dist[u] + t < dist[v]:
                dist[v] = dist[u] + t
                marcas.add(v)
        celda = lambda v: ("∞" if dist[v] == INF else str(dist[v])) + ("*" if v in marcas else " ")
        print(f"{u} ({dist[u]})".ljust(11) + "".join(f"{celda(v):>6}" for v in nodos))
    print("* = el tiempo mejoró en ese paso")


grafo = crear_grafo(VIAS)
mostrar_pasos(grafo, "P")

dist, previo = dijkstra(grafo, "P")
ruta = reconstruir(previo, "D")
print(f"\nRuta más rápida: {' -> '.join(ruta)} ({dist['D']} min)")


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


c = contar_dijkstra(grafo, "P")
V, E = len(grafo), len(VIAS)
print(f"V = {V}, E = {E}")
print(f"Extracciones del montículo: {c['extracciones']} (máximo 2E + 1 = {2*E + 1})")
print(f"Entradas antiguas descartadas: {c['antiguas']}")
print(f"Vecinos revisados: {c['vecinos']} (2E = {2*E})")
