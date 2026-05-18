# PM07 — Patrones de Diseño

> **Temática:** Criaturas elementales. Fuego, agua, planta. Batallas con estrategias intercambiables.

---

## 🧠 Teoría del módulo

Este módulo implementa tres de los patrones más importantes del libro *Design Patterns* (GoF — Gang of Four). Son soluciones reutilizables a problemas comunes de diseño de software.

---

### Patrón 1: Abstract Factory

**Problema:** Quieres crear familias de objetos relacionados sin especificar sus clases concretas.

**Analogía:** Una fábrica de coches. La fábrica "Toyota" crea Toyota Corolla y Toyota Camry. La fábrica "Ford" crea Ford Focus y Ford Mustang. El cliente pide "dame el modelo básico" sin saber exactamente qué modelo es.

```
CreatureFactory (abstracta)
├── FlameFactory
│   ├── create_base()    → Flameling
│   └── create_evolved() → Pyrodon
└── AquaFactory
    ├── create_base()    → Aquabub
    └── create_evolved() → Torragon
```

```python
from abc import ABC, abstractmethod

class CreatureFactory(ABC):
    @abstractmethod
    def create_base(self) -> Creature:
        pass
    @abstractmethod
    def create_evolved(self) -> Creature:
        pass

class FlameFactory(CreatureFactory):
    def create_base(self):
        return Flameling()      # la fábrica decide qué crear
    def create_evolved(self):
        return Pyrodon()

# El cliente no sabe qué criatura concreta recibe
def battle(factory1, factory2):
    c1 = factory1.create_base()   # puede ser Flameling o Aquabub
    c2 = factory2.create_base()   # depende de la fábrica pasada
    print(c1.attack())            # polimorfismo — cada una ataca diferente
```

**Beneficio:** Puedes añadir una nueva familia (`LeafFactory`, `StormFactory`) sin cambiar el código del cliente.

---

### Patrón 2: Mixin

**Problema:** Quieres añadir capacidades a clases sin herencia múltiple profunda.

**Analogía:** Imagina que tienes `Creature` y quieres añadirle "puede curar" o "puede transformarse". En vez de crear `HealingCreature` y `TransformingCreature` como subclases separadas, defines `HealCapability` y `TransformCapability` como mixins que "mezclas" con la clase base.

```python
class HealCapability(ABC):
    @abstractmethod
    def heal(self, target: str = "itself") -> str:
        pass

class Sproutling(Creature, HealCapability):   # herencia múltiple = mixin
    def __init__(self):
        super().__init__("Sproutling", "Grass")

    def attack(self):                          # de Creature
        return f"{self._name} uses Vine Whip!"

    def heal(self, target="itself"):           # de HealCapability
        return f"{self._name} heals {target}"
```

**Herencia múltiple y MRO:** Python resuelve el orden de herencia con el **Method Resolution Order (MRO)**. Para `Sproutling(Creature, HealCapability)`, Python busca métodos en este orden: `Sproutling → Creature → HealCapability → ABC → object`.

**`super().__init__()`** en herencia múltiple: cuando hay dos `__init__` distintos (como en `TransformCapability` que tiene `self._transformed = False`), hay que llamarlos explícitamente:

```python
class Shiftling(Creature, TransformCapability):
    def __init__(self):
        Creature.__init__(self, "Shiftling", "Normal")       # llamada explícita
        TransformCapability.__init__(self)                    # llamada explícita
```

---

### Patrón 3: Strategy

**Problema:** Quieres cambiar el comportamiento de un objeto en tiempo de ejecución, sin cambiar la clase.

**Analogía:** Un navegador GPS con distintas estrategias de ruta: "más rápida", "menos peajes", "más pintoresca". El coche es el mismo — solo cambia el algoritmo de navegación.

```python
class BattleStrategy(ABC):
    @abstractmethod
    def is_valid(self, creature: Creature) -> bool:
        pass
    @abstractmethod
    def act(self, creature: Creature) -> None:
        pass

class NormalStrategy(BattleStrategy):
    def is_valid(self, creature): return True    # válida para cualquiera
    def act(self, creature): print(creature.attack())

class AggressiveStrategy(BattleStrategy):
    def is_valid(self, creature):
        return isinstance(creature, TransformCapability)  # solo transformers
    def act(self, creature):
        if not isinstance(creature, TransformCapability):
            raise InvalidBattleError(...)
        print(creature.transform())
        print(creature.attack())
        print(creature.revert())

class DefensiveStrategy(BattleStrategy):
    def is_valid(self, creature):
        return isinstance(creature, HealCapability)       # solo healers
    def act(self, creature):
        print(creature.attack())
        print(creature.heal())
```

**Beneficio:** Añadir una nueva estrategia (`StealthStrategy`, `BerserkerStrategy`) no requiere modificar las criaturas existentes.

---

## 📁 Estructura de archivos

```
pm07/
├── ex0/
│   ├── __init__.py        → expone FlameFactory, AquaFactory
│   ├── creature.py        → ABC: Creature, CreatureFactory
│   └── creatures.py       → Flameling, Pyrodon, Aquabub, Torragon + Factories
├── ex1/
│   ├── __init__.py        → expone HealingCreatureFactory, TransformCreatureFactory
│   ├── capability.py      → HealCapability, TransformCapability (mixins)
│   ├── creatures.py       → Sproutling, Bloomelle, Shiftling, Morphagon + Factories
│   └── factory.py         → re-exporta las factories de creatures.py
├── ex2/
│   ├── __init__.py        → expone strategies + InvalidBattleError
│   ├── base_strategy.py   → ABC: BattleStrategy
│   ├── strategies.py      → NormalStrategy, DefensiveStrategy, AggressiveStrategy
│   └── exceptions.py      → InvalidBattleError
├── battle.py              → prueba ex0: factories y criaturas
├── capacitor.py           → prueba ex1: mixins y capacidades
└── tournament.py          → prueba ex2: torneo completo con estrategias
```

---

## 📁 Ejercicios por archivo

### `ex0/creature.py` — ABCs base

```python
class Creature(ABC):
    def __init__(self, name, creature_type):
        self._name = name      # atributo "protegido" (un guion bajo)
        self._type = creature_type

    @abstractmethod
    def attack(self) -> str:
        pass

    def describe(self) -> str:      # método concreto
        return f"{self._name} is a {self._type} type Creature"
```

> `_name` con un solo guion bajo = "protegido por convención". No es privado (no hay name mangling), pero indica "uso interno, no toques desde fuera".

### `ex0/creatures.py` — Criaturas concretas y Factories

**Razonamiento:** Cada criatura implementa solo `attack()` — `describe()` lo hereda de `Creature`. Las factories implementan `create_base()` y `create_evolved()` devolviendo instancias concretas.

### `ex1/capability.py` — Mixins

**Razonamiento:** `HealCapability` tiene solo `heal()` abstracto. `TransformCapability` tiene `__init__` (para `self._transformed`) y dos métodos abstractos. El estado `_transformed` cambia el comportamiento de `attack()` en las criaturas.

### `ex1/creatures.py` — Criaturas con mixins

**Razonamiento clave para `Shiftling` y `Morphagon`:** Tienen dos padres con `__init__`. Hay que llamar a ambos explícitamente:
```python
Creature.__init__(self, "Shiftling", "Normal")
TransformCapability.__init__(self)    # inicializa self._transformed = False
```

Si solo usas `super().__init__()`, solo llamarías al primero de la cadena MRO.

### `ex2/strategies.py` — Estrategias

**Razonamiento:** Cada estrategia valida primero con `is_valid()` y luego actúa. `AggressiveStrategy` requiere `TransformCapability` porque llama a `.transform()` y `.revert()`. `DefensiveStrategy` requiere `HealCapability` porque llama a `.heal()`.

La excepción `InvalidBattleError` se lanza si se intenta usar una estrategia con una criatura incompatible — esto hace el sistema seguro y explícito.

### `tournament.py` — Sistema de torneo

**Razonamiento:** El torneo es un round-robin (cada criatura pelea contra todas las demás). Si una batalla lanza `InvalidBattleError`, el torneo aborta:

```python
for i in range(len(opponents)):
    for j in range(i + 1, len(opponents)):  # j empieza en i+1 para no repetir
        factory1, strategy1 = opponents[i]
        factory2, strategy2 = opponents[j]
        # ... batalla
```

---

## ✅ Checklist de conceptos dominados

- [ ] Abstract Factory: fábrica abstracta + fábricas concretas
- [ ] Productos abstractos (`Creature`) y concretos (`Flameling`)
- [ ] Mixin con herencia múltiple
- [ ] MRO (Method Resolution Order) en Python
- [ ] `super().__init__()` vs llamadas explícitas al `__init__`
- [ ] Strategy Pattern: comportamiento intercambiable en runtime
- [ ] `isinstance()` para validar capacidades
- [ ] `InvalidBattleError` para hacer el sistema seguro
- [ ] `__init__.py` para controlar exports del paquete
- [ ] Importaciones entre paquetes (`from ex0.creature import ...`)
- [ ] Round-robin con doble bucle `for i / for j in range(i+1, ...)`
