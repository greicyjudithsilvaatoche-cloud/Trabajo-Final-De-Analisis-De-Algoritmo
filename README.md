# Cuatro algoritmos para llevar ayuda en Piura

Trabajo del curso **Análisis de Algoritmos (SI3337)**, Universidad Nacional de Piura, semestre 2026-2.

Un camión con 15 toneladas de capacidad debe llevar ayuda durante lluvias de El Niño, por vías que pueden bloquearse. El problema se resuelve con cuatro algoritmos conectados entre sí.

| Pregunta | Algoritmo | Paradigma | Complejidad | Resultado |
|---|---|---|---|---|
| ¿A quién atender primero? | Mergesort | Divide y vencerás | Θ(n log n) | Cura Mori, índice 95 |
| ¿Qué cargar? | Mochila 0/1 | Programación dinámica | Θ(n·W) | Agua, medicinas e higiene; valor 135 |
| ¿Por dónde ir? | Dijkstra | Voraz | O((V + E) log V) | P-B-C-G-F-H-D, 135 minutos |
| ¿Llegará a tiempo? | Monte Carlo | Probabilístico | O(N (V + E) log V) | 70,0 % ± 0,9 en 150 minutos o menos |

Además, el análisis muestra que reforzar la vía F-H sube esa probabilidad a 88,2 %.

![Ruta óptima](imagenes/ruta_optima.png)

## Contenido

```
ayuda-piura-algoritmos/
├── ayuda_piura.py              Programa completo: une los cuatro algoritmos
├── algoritmos/
│   ├── 1_mergesort.py          Orden de los 12 distritos
│   ├── 2_mochila.py            Carga del camión
│   ├── 3_dijkstra.py           Ruta más rápida
│   └── 4_monte_carlo.py        Probabilidad de llegar a tiempo
├── cuaderno/
│   └── Analisis_Algoritmico_Ayuda_Humanitaria_Piura.ipynb
├── imagenes/                   Gráficos del cuaderno
├── requirements.txt
└── README.md
```

## Cómo ejecutar

Se necesita Python 3 (probado en 3.11, 3.12 y 3.13). Los programas no requieren instalar nada.

```bash
python algoritmos/1_mergesort.py
python algoritmos/2_mochila.py
python algoritmos/3_dijkstra.py
python algoritmos/4_monte_carlo.py
```

Cada archivo funciona por separado. Para resolver el caso completo:

```bash
python ayuda_piura.py               # resuelve el caso
python ayuda_piura.py --analisis    # además cuenta las operaciones
python ayuda_piura.py --medir       # además mide los tiempos
python ayuda_piura.py --graficos    # además guarda gráficos (requiere matplotlib)
```

Para usar `--graficos` o el cuaderno fuera de Colab:

```bash
pip install -r requirements.txt
```

### Cuaderno en Google Colab

1. Entrar a [colab.research.google.com](https://colab.research.google.com) y elegir **Archivo → Subir cuaderno**.
2. Elegir **Entorno de ejecución → Ejecutar todas**. Las celdas dependen unas de otras, así que deben ejecutarse en orden.

## Sobre los datos

Los nombres de los distritos son reales. Los puntajes, pesos, valores, tiempos de viaje y probabilidades de bloqueo son **simulados con fines académicos**. La simulación usa la semilla 2026, por lo que los resultados se pueden reproducir.

## Autor

Francisco Eduardo Castillo Garcia
