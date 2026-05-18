# PM05 — Clases Abstractas y Polimorfismo

> **Temática:** Code Nexus. Un sistema que procesa flujos de datos de distintos tipos sin saber exactamente qué tipo es cada uno.

---

## 🧠 Teoría del módulo

### El problema que resuelven las ABCs

Imagina que tienes un sistema que procesa datos. Los datos pueden ser números, texto o logs. La lógica de procesamiento es diferente para cada tipo, pero la interfaz (cómo se usan) debe ser idéntica.

Sin ABCs, el código del cliente tendría que verificar el tipo manualmente:

```python
# Sin ABCs — frágil y no escalable
if isinstance(proc, NumericProcessor):
    proc.process_number(data)
elif isinstance(proc, TextProcessor):
    proc.process_text(data)
```

Con ABCs, el cliente simplemente llama `proc.validate(data)` y `proc.ingest(data)` — sin importar el tipo.

### `abc` — Abstract Base Classes

```python
from abc import ABC, abstractmethod

class DataProcessor(ABC):           # heredar de ABC lo hace abstracto
    @abstractmethod
    def validate(self, data) -> bool:
        pass                        # sin implementación

    @abstractmethod
    def ingest(self, data) -> None:
        pass

    def output(self) -> tuple:      # método concreto — SÍ tiene implementación
        ...
```

Reglas:
- Una clase con `@abstractmethod` **no puede ser instanciada directamente**
- Una subclase debe implementar **todos** los métodos abstractos, o también será abstracta
- Los métodos concretos (sin `@abstractmethod`) pueden tener implementación y ser heredados

```python
# Esto falla — ABC tiene métodos abstractos sin implementar
proc = DataProcessor()   # TypeError: Can't instantiate abstract class

# Esto funciona — NumericProcessor implementa todos los abstractos
proc = NumericProcessor()   # OK
```

### Polimorfismo en acción

El poder real está aquí: puedes tener una lista de procesadores de distintos tipos y llamar al mismo método en todos:

```python
processors = [NumericProcessor(), TextProcessor(), LogProcessor()]

for proc in processors:
    if proc.validate(data):     # mismo método, comportamiento diferente
        proc.ingest(data)       # mismo método, comportamiento diferente
```

Esto se llama **despacho polimórfico** — Python elige la implementación correcta según el tipo real del objeto en tiempo de ejecución.

### Por qué no simplemente heredar de `object`?

Sin `@abstractmethod`, una subclase podría "olvidar" implementar un método y el error aparecería solo en tiempo de ejecución cuando se llama. Con `@abstractmethod`, el error aparece en el momento de instanciar la clase — mucho más temprano y claro.

### `Protocol` — duck typing estructural

`Protocol` es una forma más flexible de definir interfaces — no requiere herencia explícita:

```python
from typing import Protocol

class ExportPlugin(Protocol):
    def process_output(self, data: list[tuple[int, str]]) -> None:
        ...

# CSVExport NO hereda de ExportPlugin
class CSVExport:
    def process_output(self, data):   # pero implementa el método
        ...

# Python acepta CSVExport donde se espera ExportPlugin (duck typing)
stream.output_pipeline(3, CSVExport())  # OK
```

> **Duck typing:** "Si camina como un pato y grazna como un pato, es un pato." Python no exige que declares la herencia — solo que implementes los métodos esperados.

### FIFO con lista

El patrón de cola FIFO (First In, First Out) con lista:

```python
self._storage = []

# Añadir al final
self._storage.append(item)

# Sacar del principio (FIFO)
item = self._storage.pop(0)   # O(n) — lento para listas grandes
                               # Para producción usar collections.deque
```

---

## 📁 Ejercicios

### ex0 — `data_processor.py`
**Objetivo:** Definir la ABC y tres implementaciones concretas.

**Arquitectura:**
```
DataProcessor (ABC)
├── validate(data) → bool    [abstracto]
├── ingest(data) → None      [abstracto]
└── output() → tuple[int,str] [concreto — FIFO]
    |
    ├── NumericProcessor  — acepta int, float, list[number]
    ├── TextProcessor     — acepta str, list[str]
    └── LogProcessor      — acepta dict con "log_level"+"log_message"
```

**Razonamiento por procesador:**

`NumericProcessor.validate()` — tres casos:
```python
if isinstance(data, (int, float)):    # número suelto
    return True
if isinstance(data, list):
    return all(isinstance(x, (int, float)) for x in data)  # lista de números
return False
```

`LogProcessor.validate()` — el más complejo. Un log válido es un dict con exactamente las claves `"log_level"` y `"log_message"`, ambas con valores string. La función anidada `is_log()` encapsula esta validación.

`output()` — FIFO con contador:
```python
def output(self):
    rank = self._count      # número de extracción (0, 1, 2...)
    self._count += 1
    return (rank, self._storage.pop(0))  # pop del principio = FIFO
```

---

### ex1 — `data_stream.py`
**Objetivo:** `DataStream` que enruta datos al procesador correcto.

**Razonamiento:** `DataStream` no sabe qué tipo son los datos — pregunta a cada procesador:

```python
def process_stream(self, stream):
    for element in stream:
        for proc in self._processors:
            if proc.validate(element):  # ¿este procesador puede manejarlo?
                proc.ingest(element)    # sí → procesar
                break                  # no probar más procesadores
```

El orden de registro importa: el primero que diga "puedo con esto" se lleva el dato. Si `NumericProcessor` va antes que `TextProcessor`, los números van a Numeric.

---

### ex2 — `data_pipeline.py`
**Objetivo:** Añadir `Protocol` y plugins de exportación (`CSVExport`, `JSONExport`).

**Razonamiento:** `ExportPlugin` es un `Protocol` — define qué métodos debe tener un plugin sin requerir herencia. `output_pipeline()` recibe cualquier objeto que tenga `process_output()`:

```python
def output_pipeline(self, nb: int, plugin: ExportPlugin) -> None:
    for proc in self._processors:
        collected = []
        for _ in range(nb):
            if proc._storage:
                collected.append(proc.output())
        if collected:
            plugin.process_output(collected)  # el plugin formatea la salida
```

`CSVExport` une valores con comas. `JSONExport` construye un objeto JSON manualmente. Ambos implementan `process_output()` pero con comportamiento diferente — polimorfismo sin herencia.

---

## ✅ Checklist de conceptos dominados

- [ ] `from abc import ABC, abstractmethod`
- [ ] Definir una ABC con `@abstractmethod`
- [ ] Entender que las ABCs no se pueden instanciar directamente
- [ ] Implementar todos los métodos abstractos en subclases
- [ ] Despacho polimórfico — llamar el mismo método en distintos tipos
- [ ] `isinstance()` para validación de tipos
- [ ] `all()` para verificar una condición en todos los elementos
- [ ] Patrón FIFO con lista (`append` + `pop(0)`)
- [ ] `Protocol` para duck typing estructural
- [ ] Diseño de pipeline de datos con procesadores intercambiables
