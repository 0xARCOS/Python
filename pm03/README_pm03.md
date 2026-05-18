# PM03 — Estructuras de Datos

> **Temática:** El jardín se convierte en un videojuego. Inventarios, logros, coordenadas, flujos de datos.

---

## 🧠 Teoría del módulo

### `sys.argv` — argumentos por línea de comandos

```python
import sys

# sys.argv es una lista de strings
# sys.argv[0] = nombre del script
# sys.argv[1:] = los argumentos del usuario

# python3 mi_script.py hello world 42
# sys.argv = ["mi_script.py", "hello", "world", "42"]
```

Equivalente al `argc/argv` de C, pero Python ya lo empaqueta en una lista.

### Diccionarios (`dict`)

El diccionario es la estructura más usada en Python. Equivale a un hash map en C (pero con sintaxis limpia).

```python
# Crear
inventory = {}
inventory = {"sword": 1, "shield": 2}

# Acceder (lanza KeyError si no existe)
count = inventory["sword"]

# Acceder de forma segura (devuelve default si no existe)
count = inventory.get("sword", 0)   # 0 si no existe

# Insertar / actualizar
inventory["sword"] = 5
inventory.update({"potion": 3})

# Verificar existencia
if "sword" in inventory:
    ...

# Iterar
for key in inventory:               # solo claves
for key, value in inventory.items():# clave y valor
for value in inventory.values():    # solo valores

# Eliminar
del inventory["sword"]
inventory.pop("sword", None)        # elimina y devuelve, sin error si no existe
```

### Conjuntos (`set`)

Un set es como un dict sin valores — solo claves únicas. Ideal para operaciones de conjuntos (álgebra de conjuntos).

```python
alice = {"Achievement A", "Achievement B", "Achievement C"}
bob   = {"Achievement B", "Achievement D"}

# Unión — todo lo que tiene alguno
alice | bob
set.union(alice, bob)

# Intersección — lo que tienen en común
alice & bob
set.intersection(alice, bob)

# Diferencia — lo que tiene alice pero no bob
alice - bob
set.difference(alice, bob)

# Diferencia simétrica — lo que tiene uno u otro, pero no ambos
alice ^ bob
```

### Listas y operaciones

```python
scores = [85, 92, 70, 88]

total = sum(scores)
average = sum(scores) / len(scores)
maximum = max(scores)
minimum = min(scores)

# Ordenar
scores.sort()                    # in-place (modifica la lista)
sorted_scores = sorted(scores)   # devuelve nueva lista
```

### Tuplas

Tuplas = listas inmutables. Se usan para datos que no deben cambiar (coordenadas, resultados).

```python
coord = (1.0, 2.5, -3.0)
x, y, z = coord     # desempaquetado

# Las tuplas son hashables → pueden ser claves de dict o elementos de set
```

### Generadores (`yield`)

Un generador es una función que produce valores uno a uno, sin cargarlos todos en memoria. Ideal para flujos infinitos o muy grandes.

```python
def gen_event():
    while True:             # bucle infinito — válido porque usamos yield
        yield "evento"      # pausa aquí y devuelve el valor

stream = gen_event()        # crea el generador (no ejecuta nada aún)
event = next(stream)        # ejecuta hasta el próximo yield
```

**Diferencia clave:** `return` termina la función. `yield` la pausa y permite reanudarla.

### Comprensiones (Comprehensions)

La forma más "Pythonica" de crear listas y diccionarios:

```python
# List comprehension — equivale a un for + append
squares = [x**2 for x in range(10)]

# Con condición (filtro)
evens = [x for x in range(20) if x % 2 == 0]

# Dict comprehension
scores = {name: random.randint(0, 100) for name in players}

# Comprehension anidada
capitalized = [name.capitalize() for name in players]
```

---

## 📁 Ejercicios

### ex0 — `ft_command_quest.py`
**Objetivo:** Procesar `sys.argv` y crear excepciones propias.

**Razonamiento:**
- `sys.argv[0]` = nombre del programa
- Si `len(sys.argv) == 1` → no hay argumentos → lanzar `ZeroArgv`
- Iterar con `while` (no `for`) para ejercitar el patrón índice

```python
if len(args) == 1:
    raise ZeroArgv

i = 1
while i < len(args):
    print(f"Argument {i}: {args[i]}")
    i += 1
```

---

### ex1 — `ft_score_analytics.py`
**Objetivo:** Estadísticas básicas sobre una lista de números.

**Razonamiento:**
1. Validar que hay argumentos
2. Convertir cada argumento a `int`, capturando `ValueError` si no es número
3. Calcular estadísticas con `sum()`, `max()`, `min()`, `len()`

El truco: si después de filtrar no quedan scores válidos, salir con el mismo mensaje que si no hubiera argumentos.

---

### ex2 — `ft_coordinate_system.py`
**Objetivo:** Tuplas, desempaquetado, cálculo de distancia 3D.

**Razonamiento:**
- Leer coordenadas como `"x,y,z"` → split por `,` → convertir a float
- Retornar como tupla `(x, y, z)` — inmutable, adecuado para coordenadas
- Distancia al origen: `√(x² + y² + z²)` con `math.sqrt`
- Distancia entre dos puntos: `√((x2-x1)² + (y2-y1)² + (z2-z1)²)`

El bucle `while True` en `get_player_pos()` garantiza que se repite hasta obtener entrada válida.

---

### ex3 — `ft_achievement_tracker.py`
**Objetivo:** Álgebra de conjuntos con sets.

**Razonamiento:** El módulo brilla aquí — los sets son perfectos para "¿quién tiene qué logros?":

```python
# ¿Qué tiene Alice que no tienen los demás?
others = set.union(bob, charlie, dylan)
only_alice = set.difference(alice, others)

# ¿Qué le falta a Alice del total?
all_distinct = set.union(alice, bob, charlie, dylan)
alice_missing = set.difference(all_distinct, alice)
```

---

### ex4 — `ft_inventory_system.py`
**Objetivo:** Diccionarios avanzados con parseo de argumentos.

**Razonamiento:** El formato de entrada es `"item:cantidad"` → hay que splitear por `:`:

```python
parts = arg.split(":")
name, count_str = parts          # desempaquetado
inventory[name] = int(count_str)
```

Casos a manejar:
- Formato incorrecto (no hay `:` o hay más de uno)
- Item duplicado → ignorar (ya existe)
- Cantidad no es número → `ValueError`

---

### ex5 — `ft_data_stream.py`
**Objetivo:** Generadores infinitos con `yield`.

**Razonamiento:** `gen_event()` es un generador infinito — nunca termina. Usas `next(stream)` para pedir el siguiente evento. `consume_event()` es otro generador, pero finito — termina cuando la lista está vacía.

```python
def gen_event() -> Generator[tuple[str, str], Any, NoReturn]:
    while True:
        name = random.choice(PLAYERS)
        action = random.choice(ACTIONS)
        yield name, action          # pausa aquí, devuelve, espera next()
```

El tipo `NoReturn` en el return indica que la función nunca retorna normalmente (siempre hace yield en un bucle infinito).

---

### ex6 — `ft_data_alchemist.py`
**Objetivo:** Comprensiones de lista y diccionario.

**Razonamiento:** Este ejercicio es puro estilo Python — reemplaza bucles verbosos con comprensiones:

```python
# Sin comprensión
capitalized = []
for name in players:
    capitalized.append(name.capitalize())

# Con comprensión — más conciso y legible
capitalized = [name.capitalize() for name in players]

# Dict comprehension con random
scores = {name: random.randint(0, 1000) for name in players}

# Filtrar por condición
high_scores = {name: score for name, score in scores.items() if score > average}
```

---

## ✅ Checklist de conceptos dominados

- [ ] `sys.argv` para argumentos CLI
- [ ] Diccionarios: crear, acceder, iterar, `.get()`, `.items()`, `.update()`
- [ ] Sets: unión, intersección, diferencia
- [ ] Tuplas e inmutabilidad
- [ ] Desempaquetado de tuplas (`a, b, c = tupla`)
- [ ] `sum()`, `max()`, `min()`, `len()`
- [ ] Generadores con `yield`
- [ ] `next()` para extraer del generador
- [ ] List comprehensions `[expr for x in iterable if cond]`
- [ ] Dict comprehensions `{k: v for k, v in ...}`
- [ ] `str.split()` para parsear strings
