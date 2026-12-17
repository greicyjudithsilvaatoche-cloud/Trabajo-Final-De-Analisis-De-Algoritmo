"""
2. Mochila 0/1: ¿qué cargar en el camión?

Elige la carga de mayor valor para un camión de 15 t. Cada lote se lleva completo o no se lleva.
Análisis de Algoritmos (SI3337) - Universidad Nacional de Piura
Datos simulados. Uso: python 2_mochila.py
"""
from itertools import product

# (suministro, peso en toneladas, valor)
SUMINISTROS = [
    ("Carpas", 6, 35), ("Alimentos", 4, 35), ("Agua", 7, 60),
    ("Medicinas", 6, 55), ("Higiene", 2, 20), ("Frazadas", 5, 10),
]
CAPACIDAD = 15  # toneladas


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


def mostrar_tabla(items, W, dp):
    print("Toneladas   " + " ".join(f"{w:>3}" for w in range(W + 1)))
    for nombre, fila in zip(["Ninguno"] + [x[0] for x in items], dp):
        print(f"{nombre:<11} " + " ".join(f"{x:>3}" for x in fila))


def mostrar_rastro(items, W, dp):
    """Recorre la tabla hacia arriba para saber qué se cargó."""
    w = W
    for i in range(len(items), 0, -1):
        nombre, peso, _ = items[i - 1]
        actual, arriba = dp[i][w], dp[i - 1][w]
        texto = f"dp[{i}][{w}] = {actual:>3}, dp[{i-1}][{w}] = {arriba:>3}"
        if actual != arriba:
            w -= peso
            print(f"  {texto}  -> se lleva {nombre}, quedan {w} t")
        else:
            print(f"  {texto}  -> no se lleva {nombre}")


valor, carga, dp = mochila(SUMINISTROS, CAPACIDAD)
mostrar_tabla(SUMINISTROS, CAPACIDAD, dp)

print("\nRECORRIDO HACIA ATRÁS")
mostrar_rastro(SUMINISTROS, CAPACIDAD, dp)
print(f"\nCarga óptima: {', '.join(carga)}. Valor: {valor}")


def mochila_voraz(items, W):
    """Para comparar: toma primero el mejor valor/peso. No siempre es óptimo."""
    total, elegidos = 0, []
    for nombre, peso, valor in sorted(items, key=lambda x: -x[2] / x[1]):
        if peso <= W:
            W -= peso
            total += valor
            elegidos.append(nombre)
    return total, elegidos


def contar_mochila(items, W):
    """Veces que se ejecuta cada parte de mochila()."""
    c = {"celdas creadas": (len(items) + 1) * (W + 1), "comparaciones": 0, "sumas": 0}
    for _, peso, _ in items:
        for w in range(W + 1):
            c["comparaciones"] += 1          # if peso <= w
            if peso <= w:
                c["sumas"] += 1              # con = valor + ...
    return c


v_voraz, c_voraz = mochila_voraz(SUMINISTROS, CAPACIDAD)
print(f"Método voraz:          {v_voraz}  ({', '.join(c_voraz)})")
print(f"Programación dinámica: {valor}  ({', '.join(carga)})")

# Fuerza bruta: prueba las 2^n cargas para confirmar el óptimo
mejor = max(
    sum(x[2] for x, va in zip(SUMINISTROS, sel) if va)
    for sel in product([0, 1], repeat=len(SUMINISTROS))
    if sum(x[1] for x, va in zip(SUMINISTROS, sel) if va) <= CAPACIDAD
)
print(f"Fuerza bruta ({2**len(SUMINISTROS)} cargas): {mejor}")
print(f"\nOperaciones: {contar_mochila(SUMINISTROS, CAPACIDAD)}")
