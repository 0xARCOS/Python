# PM10 — Programación Funcional

> **Temática:** Magia. Los hechizos son funciones. Los magos son higher-order functions. Los decoradores son encantamientos.

---

## 🧠 Teoría del módulo

La programación funcional trata las funciones como ciudadanos de primera clase — puedes pasarlas como argumentos, retornarlas desde otras funciones y guardarlas en variables. Python no es un lenguaje funcional puro, pero soporta todos sus patrones principales.

---

### Lambdas — funciones anónimas

Una lambda es una función de una sola expresión, sin `def` y sin nombre:

```python
# Función normal
def double(x):
    return x * 2

# Lambda equivalente
double = lambda x: x * 2

# Uso típico: como argumento de sorted/filter/map
scores = [{"name": "Alice", "score": 85}, {"name": "Bob", "score": 92}]
sorted_scores = sorted(scores, key=lambda s: s["score"])  # ordena por score
```

**Límite:** Las lambdas solo pueden contener **una expresión** — nada de `if/else` multilínea, nada de `for`. Para lógica compleja, usa `def`.

### `filter()`, `map()`, `sorted()`

```python
numbers = [1, 2, 3, 4, 5, 6]

# filter(función, iterable) — filtra los que devuelven True
evens = list(filter(lambda x: x % 2 == 0, numbers))  # [2, 4, 6]

# map(función, iterable) — transforma cada elemento
doubled = list(map(lambda x: x * 2, numbers))         # [2, 4, 6, 8, 10, 12]

# sorted(iterable, key=función) — ordena por el valor que devuelve key
sorted_nums = sorted(numbers, key=lambda x: -x)       # [6, 5, 4, 3, 2, 1]
```

> En Python moderno, las comprensiones suelen preferirse sobre `map`/`filter` por legibilidad. Pero en exámenes de 42 y para entender el paradigma funcional, es fundamental dominarlos.

---

### Higher-Order Functions — funciones que devuelven funciones

Una función que retorna otra función. El concepto central de la programación funcional:

```python
def power_amplifier(base_spell, multiplier):
    # Esta función "captura" multiplier en su ámbito
    def amplified_spell(target, power):
        amplified_power = power * multiplier   # usa el multiplier capturado
        return base_spell(target, amplified_power)

    return amplified_spell   # retorna la función, sin llamarla

# Uso
mega_fireball = power_amplifier(fireball, 3)  # crea la función
result = mega_fireball("Dragon", 10)          # llama la función creada
# equivalente a: fireball("Dragon", 30)
```

---

### Closures — funciones con memoria

Un closure es una función interna que "recuerda" el estado del ámbito en el que fue creada, incluso después de que la función externa haya terminado.

```python
def mage_counter():
    count = 0              # esta variable vive en el closure

    def counter():
        nonlocal count     # indicamos que queremos MODIFICAR count del ámbito superior
        count += 1
        return count

    return counter

# Cada llamada a mage_counter() crea un closure INDEPENDIENTE
counter_a = mage_counter()
counter_b = mage_counter()

counter_a()  # 1
counter_a()  # 2
counter_b()  # 1  ← estado independiente de counter_a
```

**`nonlocal`:** Necesario cuando quieres modificar (no solo leer) una variable del ámbito exterior. Sin `nonlocal`, Python crea una variable local nueva en vez de modificar la exterior.

```python
x = 10
def outer():
    x = 20          # nueva variable local — NO modifica la global
    def inner():
        nonlocal x  # ahora sí modifica la x de outer
        x += 1
    inner()
    return x        # 21
```

**Por qué los dicts mutables no necesitan `nonlocal`:**
```python
def memory_vault():
    vault = {}              # dict mutable

    def store(key, value):
        vault[key] = value  # modifica el CONTENIDO del dict — no la variable vault
                            # no necesita nonlocal

    def recall(key):
        return vault.get(key, "not found")

    return {"store": store, "recall": recall}
```

---

### `functools` — herramientas funcionales

```python
from functools import reduce, partial, lru_cache, singledispatch
import operator

# reduce — combina una lista en un solo valor
from functools import reduce
total = reduce(lambda a, b: a + b, [1, 2, 3, 4])  # 10
# equivale a: ((1+2)+3)+4

# Con operator (más eficiente que lambdas para operaciones básicas)
total = reduce(operator.add, [1, 2, 3, 4])         # 10

# partial — fija algunos argumentos de una función
def enchant(power, element, item):
    return f"{element} {item} (+{power})"

fire_enchant = partial(enchant, 50, "Fire")  # fija power=50, element="Fire"
result = fire_enchant("Sword")               # "Fire Sword (+50)"

# lru_cache — memoización automática
@lru_cache(maxsize=None)
def fibonacci(n):
    if n < 2: return n
    return fibonacci(n-1) + fibonacci(n-2)
# La primera vez calcula. Las siguientes, devuelve el resultado guardado.

# singledispatch — sobrecarga de funciones por tipo
@singledispatch
def process(data):
    return "unknown type"

@process.register(int)
def _(data):
    return f"integer: {data}"

@process.register(str)
def _(data):
    return f"string: {data}"

process(42)      # "integer: 42"
process("hello") # "string: hello"
```

---

### Decoradores

Un decorador es una función que envuelve a otra función para modificar o extender su comportamiento, sin modificar el código original.

```python
def my_decorator(func):           # recibe la función original
    def wrapper(*args, **kwargs): # la función envolvente
        print("Antes")
        result = func(*args, **kwargs)  # llama a la original
        print("Después")
        return result
    return wrapper                # retorna la envolvente

@my_decorator                     # azúcar sintáctica para:
def my_function():                # my_function = my_decorator(my_function)
    print("La función")
```

**`@wraps(func)`** — preserva el nombre y docstring de la función original:

```python
from functools import wraps

def spell_timer(func):
    @wraps(func)                  # sin esto, wrapper.__name__ sería "wrapper"
    def wrapper(*args, **kwargs): # con esto, es el nombre de la función original
        start = time.perf_counter()
        result = func(*args, **kwargs)
        end = time.perf_counter()
        print(f"{func.__name__} tardó {end-start:.3f}s")
        return result
    return wrapper
```

**Decoradores con argumentos** — un nivel extra de anidamiento:

```python
def power_validator(min_power: int):   # nivel 1: recibe el argumento
    def decorator(func):               # nivel 2: recibe la función
        @wraps(func)
        def wrapper(*args, **kwargs):  # nivel 3: la función envolvente
            power = kwargs.get("power") or args[-1]
            if power >= min_power:
                return func(*args, **kwargs)
            return "Insufficient power"
        return wrapper
    return decorator

@power_validator(min_power=10)         # se llama con argumentos
def cast_spell(spell_name, power):
    return f"Cast {spell_name} ({power})"
```

---

## 📁 Ejercicios

### ex0 — `lambda_spells.py`
**Objetivo:** Lambdas, `filter()`, `map()`, `sorted()`, `max()`, `min()`.

**Razonamiento:**

`artifact_sorter` — ordenar descendente por `power`:
```python
sorted(artifacts, key=lambda x: x["power"], reverse=True)
```

`power_filter` — filtrar con condición:
```python
list(filter(lambda mage: mage["power"] >= min_power, mages))
```

`spell_transformer` — añadir prefijo/sufijo:
```python
list(map(lambda name: f"* {name} *", spells))
```

`mage_stats` — estadísticas con lambdas como key:
```python
max(mages, key=lambda m: m["power"])["power"]  # el max de poder
```

---

### ex1 — `higher_magic.py`
**Objetivo:** Funciones que crean y retornan otras funciones.

**Razonamiento:**

`spell_combiner` — retorna una función que llama a dos hechizos y devuelve ambos resultados en una tupla:
```python
def spell_combiner(spell1, spell2):
    def combined(target, power):
        return (spell1(target, power), spell2(target, power))
    return combined
```

`power_amplifier` — captura `multiplier` en el closure y multiplica el power antes de lanzar:
```python
def power_amplifier(base_spell, multiplier):
    def amplified(target, power):
        return base_spell(target, power * multiplier)  # multiplier capturado
    return amplified
```

`conditional_caster` — retorna una función que evalúa la condición antes de lanzar:
```python
def conditional_caster(condition, spell):
    def wrapped(target, power):
        if condition(target, power):
            return spell(target, power)
        return "Spell fizzled"
    return wrapped
```

`spell_sequence` — retorna una función que lanza todos los hechizos de la lista:
```python
def spell_sequence(spells):
    def flurry(target, power):
        return [spell(target, power) for spell in spells]
    return flurry
```

---

### ex2 — `scope_mistery.py`
**Objetivo:** Closures, `nonlocal`, estado privado con dicts.

**Razonamiento:**

`mage_counter` — closure con `nonlocal`:
- `count` vive en el ámbito de `mage_counter`
- `counter()` usa `nonlocal count` para modificarlo
- Cada llamada a `mage_counter()` crea un `count` independiente

`spell_accumulator` — mismo patrón pero acumulando:
- `total_power = initial_power` en el ámbito exterior
- `accumulator(added)` usa `nonlocal total_power` y suma

`enchantment_factory` — closure que captura `enchantment_type`:
- La función interna usa `enchantment_type` del ámbito exterior
- No necesita `nonlocal` porque no lo modifica, solo lo lee

`memory_vault` — closure con dict mutable:
- `vault_storage = {}` en el ámbito exterior
- `store()` y `recall()` comparten el mismo dict
- No necesita `nonlocal` porque el dict es mutable — modificamos su contenido, no la variable

---

### ex3 — `functools_artifacts.py`
**Objetivo:** `reduce`, `partial`, `lru_cache`, `singledispatch`.

**Razonamiento:**

`spell_reducer` — usar `reduce` con operaciones distintas según `operation`:
```python
ops = {
    "add": operator.add,
    "multiply": operator.mul,
    "max": lambda a, b: a if a > b else b,
    "min": lambda a, b: a if a < b else b,
}
return reduce(ops[operation], spells)
```

`partial_enchanter` — fijar `power=50` y el elemento:
```python
fire_enchant = partial(base_enchantment, 50, "Fire")
# Cuando se llama fire_enchant("Sword"), es como:
# base_enchantment(50, "Fire", "Sword")
```

`memoized_fibonacci` — `@lru_cache` convierte una función recursiva exponencial en lineal. Sin caché: `O(2^n)`. Con caché: `O(n)`.

`spell_dispatcher` — `@singledispatch` + `@spell_dispatcher.register(tipo)` para sobrecarga por tipo.

---

### ex4 — `decorador_mastery.py`
**Objetivo:** Decoradores con y sin argumentos, `@wraps`, decoradores en métodos de clase.

**Razonamiento:**

`spell_timer` — decorador sin argumentos:
- `@wraps(func)` para preservar el nombre
- `time.perf_counter()` antes y después
- Retornar el resultado de `func(*args, **kwargs)`

`power_validator(min_power)` — decorador con argumento:
- Tres niveles: `power_validator` → `contador` (el decorador real) → `wrapper`
- Extraer `power` de `kwargs` o de `args[-1]` (el último argumento posicional)

`retry_spell(max_attempts)` — decorador con argumento para reintentar:
- Bucle `for attempt in range(1, max_attempts + 1)`
- Si hay excepción y no es el último intento → imprimir y continuar
- Si es el último intento → retornar mensaje de fallo

`@staticmethod` + decorador: `@power_validator` puede decorar métodos de clase porque `wrapper(*args, **kwargs)` es flexible — funciona tanto con `self` como sin él.

---

## ✅ Checklist de conceptos dominados

- [ ] Lambdas: sintaxis y limitaciones
- [ ] `filter()`, `map()`, `sorted(key=lambda...)`
- [ ] `max()`, `min()` con `key=`
- [ ] Higher-order functions: funciones que devuelven funciones
- [ ] Closures: estado capturado del ámbito exterior
- [ ] `nonlocal` para modificar variables capturadas
- [ ] Diferencia entre modificar variable (`nonlocal`) y modificar contenido (dict mutable)
- [ ] Estado independiente entre closures distintos
- [ ] `functools.reduce` con `operator`
- [ ] `functools.partial` para fijar argumentos
- [ ] `@functools.lru_cache` para memoización
- [ ] `@singledispatch` + `.register()` para sobrecarga por tipo
- [ ] Decorador sin argumentos: `def deco(func) → wrapper`
- [ ] Decorador con argumentos: `def deco(arg) → decorator → wrapper`
- [ ] `@functools.wraps(func)` — preservar metadatos
- [ ] `*args, **kwargs` en el wrapper para ser transparente
