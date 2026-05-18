# PM09 — Pydantic

> **Temática:** Space Station. Validas datos de misiones espaciales, contactos alienígenas y tripulaciones.

---

## 🧠 Teoría del módulo

### ¿Qué es Pydantic?

Pydantic es una librería de validación de datos. Defines la estructura de tus datos con clases Python (con type hints), y Pydantic se encarga de validar, convertir y reportar errores automáticamente.

```python
# Sin Pydantic — validación manual
def add_crew(data):
    if not isinstance(data["age"], int):
        raise TypeError("age must be int")
    if data["age"] < 18:
        raise ValueError("age must be >= 18")
    ...

# Con Pydantic — declarativo y automático
class CrewMember(BaseModel):
    age: int = Field(ge=18)   # eso es todo — Pydantic valida solo
```

### `BaseModel` — la clase base

```python
from pydantic import BaseModel, Field

class Plant(BaseModel):
    name: str
    height: float
    age: int

# Crear una instancia — Pydantic valida automáticamente
p = Plant(name="Rose", height=25.0, age=30)

# Acceder como atributos normales
print(p.name)      # "Rose"
print(p.height)    # 25.0

# JSON automático
print(p.model_dump())        # {"name": "Rose", "height": 25.0, "age": 30}
print(p.model_dump_json())   # '{"name":"Rose","height":25.0,"age":30}'
```

### `Field()` — constraints en los campos

```python
from pydantic import Field

class Station(BaseModel):
    station_id: str = Field(min_length=3, max_length=10)
    crew_size: int = Field(ge=1, le=20)      # ge=≥, le=≤, gt=>, lt=<
    power_level: float = Field(ge=0.0, le=100.0)
    notes: str | None = Field(None, max_length=200)  # opcional, default None
    is_operational: bool = Field(default=True)       # valor por defecto
```

Constraints disponibles:
- Strings: `min_length`, `max_length`, `pattern` (regex)
- Números: `ge` (≥), `le` (≤), `gt` (>), `lt` (<), `multiple_of`
- Listas: `min_length`, `max_length` (número de elementos)

### `Enum` con Pydantic

```python
from enum import Enum

class ContactType(str, Enum):   # hereda de str para serialización JSON
    radio = "radio"
    visual = "visual"
    physical = "physical"

class Contact(BaseModel):
    contact_type: ContactType   # solo acepta los valores del Enum

# Uso
c = Contact(contact_type="radio")          # OK — convierte automáticamente
c = Contact(contact_type=ContactType.radio) # también OK
c = Contact(contact_type="unknown")        # ValidationError
```

Heredar de `str` en el Enum permite que Pydantic serialice el valor como string en JSON.

### `Optional` y valores por defecto

```python
from typing import Optional

class Contact(BaseModel):
    message: Optional[str] = None          # puede ser str o None, default None
    message: str | None = None             # equivalente (Python 3.10+)
    message: Optional[str] = Field(default=None, max_length=500)  # con constraints
```

### `model_validator` — validaciones de negocio

`@model_validator` te permite escribir lógica de validación que involucra múltiples campos:

```python
from pydantic import model_validator

class Contact(BaseModel):
    contact_type: ContactType
    signal_strength: float
    message_received: Optional[str] = None
    witness_count: int

    @model_validator(mode="after")
    def validate_business_rules(self) -> "Contact":
        # mode="after" → se ejecuta DESPUÉS de validar cada campo individualmente
        # self ya tiene todos los valores validados y convertidos

        if self.signal_strength > 7.0 and not self.message_received:
            raise ValueError("Strong signals should include messages")

        if self.contact_type == ContactType.telepathic and self.witness_count < 3:
            raise ValueError("Telepathic contact requires 3 witnesses")

        return self   # SIEMPRE retornar self en mode="after"
```

### `ValidationError` — errores de validación

```python
from pydantic import ValidationError

try:
    Station(crew_size=25, ...)   # excede le=20
except ValidationError as e:
    print(e.errors())   # lista de dicts con info de cada error
    for error in e.errors():
        print(error["msg"])    # mensaje del error
        print(error["loc"])    # ubicación (qué campo falló)
        print(error["type"])   # tipo de error
```

### Modelos anidados

Pydantic valida en cascada:

```python
class CrewMember(BaseModel):
    name: str
    rank: Rank

class Mission(BaseModel):
    mission_name: str
    crew: List[CrewMember]   # lista de objetos validados

# Pydantic valida cada CrewMember de la lista
m = Mission(
    mission_name="Apollo",
    crew=[
        {"name": "Alice", "rank": "commander"},  # se convierte automáticamente
        CrewMember(name="Bob", rank=Rank.officer) # también funciona
    ]
)
```

---

## 📁 Ejercicios

### ex0 — `space_station.py`
**Objetivo:** Tu primer `BaseModel` con `Field` y constraints básicos.

**Razonamiento:** Definir la clase y verificar que Pydantic lanza `ValidationError` cuando los datos no cumplen los constraints. El campo `notes` es opcional (`str | None = Field(None, ...)`). El campo `is_operational` tiene `default=True`.

```python
class SpaceStation(BaseModel):
    station_id: str = Field(min_length=3, max_length=10)
    crew_size: int = Field(ge=1, le=20)       # max 20 tripulantes
    ...
    notes: str | None = Field(None, max_length=200)  # opcional
```

Prueba el error: `crew_size=25` → `ValidationError: crew_size must be ≤ 20`.

---

### ex1 — `alien_contact.py`
**Objetivo:** `Enum`, `Optional`, `model_validator` con reglas de negocio.

**Razonamiento:** Las cuatro reglas de negocio en `validate_business_rules`:

1. `contact_id` debe empezar con "AC" → `self.contact_id.startswith("AC")`
2. Contacto físico → debe estar verificado → `self.contact_type == "physical" and not self.is_verified`
3. Contacto telepático → mínimo 3 testigos → `self.contact_type == "telepathic" and self.witness_count < 3`
4. Señal fuerte (> 7.0) → debe incluir mensaje → `self.signal_strength > 7.0 and not self.message_received`

Clave: estas reglas son imposibles de expresar con `Field()` solo — necesitan comparar múltiples campos entre sí.

---

### ex2 — `space_crew.py`
**Objetivo:** Modelos anidados, listas validadas, reglas complejas.

**Razonamiento:** `SpaceMission` contiene una lista de `CrewMember`. Las reglas de `validate_mission_rules`:

1. `mission_id` empieza con "M"
2. Al menos un `commander` o `captain` en la tripulación — requiere iterar `self.crew`
3. Todos los miembros están activos — `all(m.is_active for m in self.crew)`
4. Misiones largas (> 365 días) → 50% de la tripulación con ≥ 5 años de experiencia

```python
# Regla 4 — experiencia
if self.duration_days > 365:
    experienced = sum(1 for m in self.crew if m.years_experience >= 5)
    if experienced / len(self.crew) < 0.5:
        raise ValueError("Long missions need 50% experienced crew")
```

---

## ✅ Checklist de conceptos dominados

- [ ] `from pydantic import BaseModel, Field`
- [ ] Definir campos con type hints
- [ ] `Field(ge=, le=, min_length=, max_length=, default=)`
- [ ] Campos opcionales: `str | None = None`
- [ ] `Enum` con `(str, Enum)` para serialización
- [ ] `@model_validator(mode="after")` para reglas multi-campo
- [ ] Retornar `self` en `model_validator`
- [ ] `ValidationError` y `e.errors()`
- [ ] Limpiar mensajes con `.replace("Value error, ", "")`
- [ ] Modelos anidados y listas de modelos
- [ ] `List[CrewMember]` con validación en cascada
- [ ] `model_dump()` y `model_dump_json()`
