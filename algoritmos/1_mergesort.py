"""
1. Mergesort: ¿a qué distrito atender primero?

Ordena 12 distritos por un índice de prioridad: 50 % daño, 30 % población vulnerable y 20 % aislamiento.
Análisis de Algoritmos (SI3337) - Universidad Nacional de Piura
Datos simulados. Uso: python 1_mergesort.py
"""
import random

# (distrito, daño, población vulnerable, aislamiento), cada uno de 0 a 100
DISTRITOS = [
    ("Castilla", 70, 60, 45), ("Cura Mori", 96, 90, 100),
    ("Las Lomas", 30, 50, 50), ("La Arena", 80, 80, 70),
    ("El Tallán", 84, 80, 95), ("Tambogrande", 20, 40, 40),
    ("Catacaos", 94, 90, 80), ("La Unión", 60, 50, 50),
    ("Chulucanas", 72, 70, 55), ("Morropón", 50, 60, 75),
    ("Sechura", 56, 60, 45), ("Bernal", 70, 80, 70),
]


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


def mostrar_pasos(lista):
    """Imprime cómo se divide la lista y cómo se vuelve a unir."""
    niveles = [[lista]]
    while any(len(g) > 1 for g in niveles[-1]):
        nuevo = []
        for g in niveles[-1]:
            m = len(g) // 2
            nuevo += [g[:m], g[m:]] if len(g) > 1 else [g]
        niveles.append(nuevo)
    ver = lambda grupos: "  ".join(str([f"{x[1]:g}" for x in g]).replace("'", "") for g in grupos)
    print("DIVIDIR")
    for k, grupos in enumerate(niveles):
        print(f"  Nivel {k}: {ver(grupos)}")
    print("FUSIONAR")
    for k in range(len(niveles) - 2, -1, -1):
        print(f"  Nivel {k}: {ver([mergesort(g) for g in niveles[k]])}")


datos = [(nombre, indice(*x)) for nombre, *x in DISTRITOS]
mostrar_pasos(datos)

print("\nORDEN DE ATENCIÓN")
for k, (nombre, i) in enumerate(mergesort(datos), 1):
    print(f"  {k:>2}. {nombre:<12} {i:g}")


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


_, cuenta = contar_comparaciones(datos)
n, niveles = len(datos), len(cuenta)
print(f"Comparaciones por nivel: {dict(sorted(cuenta.items()))}")
print(f"Total: {sum(cuenta.values())} de {n * niveles - 2**niveles + 1} posibles")

print("\nComparaciones frente a n log2 n, con listas al azar")
for k in (4, 8, 12, 16):
    m = 2**k
    azar = random.Random(m)  # semilla fija: siempre da los mismos números
    lista = [("", azar.random()) for _ in range(m)]
    total = sum(contar_comparaciones(lista)[1].values())
    print(f"  n = {m:>6}: {total:>7}   n log2 n = {m * k:>8}   razón {total / (m * k):.2f}")
