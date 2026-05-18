# PM01 — Funciones y Clases

> **Temática:** El jardín crece. Necesitas organizar las plantas en objetos.

---

## 🧠 Teoría del módulo

### Programación Orientada a Objetos (OOP)

En C, agrupabas datos en structs. En Python, agrupas datos **y comportamiento** en clases.

```c
// C — struct: solo datos
struct Plant {
    char name[50];
    int height;
    int age;
};
```

```python
# Python — clase: datos + métodos
class Plant:
    def __init__(self, name, height, age):
        self.name = name
        self.height = height
        self.age = age

    def grow(self, cm):
        self.height += cm
```

### `__init__` — el constructor

`__init__` es el equivalente al constructor en C++. Se llama automáticamente cuando creas un objeto:

```python
rose = Plant("Rose", 25, 30)
# Python llama automáticamente: Plant.__init__(rose, "Rose", 25, 30)
```

`self` es el equivalente a `this` en C++ — es una referencia al objeto actual. **Siempre es el primer parámetro** de cualquier método de instancia.

### Atributos de instancia vs de clase

```python
class GardenManager:
    total_gardens = 0          # atributo de CLASE — compartido por todos

    def __init__(self, name):
        self.name = name       # atributo de INSTANCIA — único por objeto
        GardenManager.total_gardens += 1
```

### Métodos especiales (dunder methods)

Los métodos con doble guion bajo son "mágicos" — Python los llama automáticamente en ciertas situaciones:

```python
class Plant:
    def __str__(self):          # llamado por print() y str()
        return f"{self.name}: {self.height}cm"

    def __repr__(self):         # representación para debugging
        return f"Plant('{self.name}', {self.height}, {self.age})"
```

### Encapsulación — atributos privados

Python no tiene `private` como C++, pero hay una convención: prefijo `__` para indicar "no toques esto":

```python
class SecurePlant:
    def __init__(self, name, height):
        self.__name = name      # "privado" — Python lo renombra internamente
        self.__height = 0
        self.set_height(height) # usamos el setter para validar

    def get_height(self):       # getter
        return self.__height

    def set_height(self, value): # setter con validación
        if value < 0:
            print("Rejected: negative height")
        else:
            self.__height = value
```

> **¿Por qué no es realmente privado?** Python no lo bloquea del todo — renombra `__height` a `_SecurePlant__height`. Es una convención, no una restricción dura. En 42 esto es suficiente.

### Herencia

```python
class Plant:                        # clase base (padre)
    def __init__(self, name, height, age):
        self.name = name
        ...

class Flower(Plant):                # hereda de Plant
    def __init__(self, name, height, age, color):
        super().__init__(name, height, age)  # llama al __init__ del padre
        self.color = color          # atributo propio de Flower

    def bloom(self):                # método propio de Flower
        print(f"{self.name} is blooming!")
```

`super()` es clave — evita repetir código del padre y garantiza que la cadena de herencia se llame correctamente.

### Métodos de clase y estáticos

```python
class GardenManager:
    total_gardens = 0

    @classmethod
    def create_garden_network(cls, names):
        # cls = la clase misma (no una instancia)
        # Útil para crear instancias de formas alternativas
        return [cls(name) for name in names]

    @staticmethod
    def validate_height(height):
        # No recibe ni self ni cls
        # Función auxiliar que "pertenece" a la clase conceptualmente
        return height >= 0
```

### Clases anidadas (nested classes)

```python
class GardenManager:
    class GardenStats:          # clase definida DENTRO de otra
        def __init__(self):
            self.plants_added = 0

    def __init__(self, name):
        self.stats = GardenManager.GardenStats()  # instancia de la nested
```

Las clases anidadas se usan cuando una clase solo tiene sentido en el contexto de otra.

---

## 📁 Ejercicios

### ex0 — `ft_garden_intro.py`
**Objetivo:** Imprimir datos fijos sobre una planta.

**Razonamiento:** Sin clases todavía. Solo practica el formato de salida que usarás en los siguientes ejercicios. Familiarizarte con la estructura de un fichero Python con `if __name__ == "__main__":`.

> **¿Qué es `if __name__ == "__main__":`?**
> Cuando ejecutas un fichero directamente, Python define `__name__` como `"__main__"`. Cuando lo importas desde otro fichero, `__name__` es el nombre del módulo. Este bloque garantiza que el código solo se ejecuta cuando lanzas el fichero directamente, no cuando lo importas.

---

### ex1 — `ft_garden_data.py`
**Objetivo:** Tu primera clase `Plant`.

**Razonamiento:**
1. Definir la clase con `__init__`
2. Crear tres instancias con datos distintos
3. Acceder a los atributos con `.`

```python
p1 = Plant("Rose", 25, 30)
print(f"{p1.name}: {p1.height}cm, {p1.age} days old")
```

---

### ex2 — `ft_plant_growth.py`
**Objetivo:** Añadir métodos que modifican el estado del objeto.

**Razonamiento:** `grow()` y `add_age()` modifican `self.height` y `self.age`. Los métodos son funciones que tienen acceso al objeto a través de `self`. Esto es equivalente a pasar un puntero `this` en C.

---

### ex3 — `ft_plant_factory.py`
**Objetivo:** Crear múltiples objetos a partir de una lista de datos.

**Razonamiento:** Iterar sobre `plant_data` y crear una instancia por cada elemento. Primera vez que creas objetos en masa — anticipa el Factory Pattern de PM07.

```python
for name, height, age in plant_data:    # desempaquetado de tuplas
    new_plant = Plant(name, height, age)
    garden.append(new_plant)
```

> **Desempaquetado de tuplas:** `for a, b, c in lista_de_tuplas` asigna automáticamente cada elemento de la tupla a una variable.

---

### ex4 — `ft_garden_security.py`
**Objetivo:** Encapsulación con atributos privados y getters/setters.

**Razonamiento:**
- Atributos con `__` → "privados"
- Setters validan antes de asignar → el objeto siempre está en estado válido
- Getters devuelven el valor sin exposición directa

El patrón es: **crear en estado seguro** (el `__init__` usa el setter, no asigna directamente).

---

### ex5 — `ft_plant_types.py`
**Objetivo:** Herencia con tres subclases.

**Razonamiento:**
- `Flower`, `Tree`, `Vegetable` heredan de `Plant`
- Cada una añade atributos y métodos propios
- `super().__init__(...)` delega la inicialización común al padre

La jerarquía: `Plant` es el contrato base. Las subclases lo especializan.

---

### ex6 — `ft_garden_analytics.py`
**Objetivo:** Sistema completo con herencia múltiple, clases anidadas, métodos de clase y estáticos.

**Razonamiento:** Este es el ejercicio más complejo del módulo. Construye por capas:
1. `Plant` → base
2. `FloweringPlant(Plant)` → añade `color` y `blooming`
3. `PrizeFlower(FloweringPlant)` → añade `prize_points`
4. `GardenManager` → gestiona la colección, con `GardenStats` como nested class

El método `garden_score()` usa `isinstance()` para detectar el tipo real del objeto:

```python
def garden_score(self):
    score = 0
    for plant in self.plants:
        score += plant.height
        if isinstance(plant, PrizeFlower):   # ¿es de este tipo?
            score += plant.prize_points
    return score
```

---

## ✅ Checklist de conceptos dominados

- [ ] `class` con `__init__` y `self`
- [ ] Atributos de instancia
- [ ] Métodos que modifican estado (`self.x += y`)
- [ ] `__str__` y `__repr__`
- [ ] Atributos privados con `__`
- [ ] Getters y setters
- [ ] Herencia con `super()`
- [ ] `isinstance()` para detectar tipos
- [ ] Atributos de clase (compartidos)
- [ ] `@classmethod` y `@staticmethod`
- [ ] Clases anidadas
- [ ] `if __name__ == "__main__":`
