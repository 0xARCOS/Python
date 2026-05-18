# PM02 — Manejo de Excepciones

> **Temática:** El jardín falla. El agua se desborda. Las plantas no existen. Aprende a fallar con gracia.

---

## 🧠 Teoría del módulo

### ¿Qué es una excepción?

En C, cuando algo falla retornabas `-1` o `NULL` y el que llamaba tenía que verificar. En Python, cuando algo falla se **lanza una excepción** que sube por la pila de llamadas hasta que alguien la captura — o el programa termina con un traceback.

```python
# En C
int result = divide(10, 0);
if (result == -1) { /* manejar error */ }

# En Python — la excepción se lanza automáticamente
result = 10 / 0   # ZeroDivisionError: division by zero
```

### La jerarquía de excepciones

Python tiene una jerarquía de clases de excepción. Las más importantes:

```
BaseException
└── Exception
    ├── ValueError      — valor incorrecto (ej: int("abc"))
    ├── TypeError       — tipo incorrecto (ej: "a" + 1)
    ├── ZeroDivisionError
    ├── KeyError        — clave no existe en dict
    ├── IndexError      — índice fuera de rango
    ├── FileNotFoundError (subclase de OSError)
    ├── OSError         — error de sistema (archivos, red...)
    └── ... (y muchas más)
```

Puedes capturar una clase padre para atrapar todas sus subclases:
```python
except OSError:   # captura FileNotFoundError, PermissionError, etc.
```

### `try / except / else / finally`

```python
try:
    # código que puede fallar
    result = int(user_input)

except ValueError as e:
    # se ejecuta SOLO si ocurre ValueError
    print(f"Valor inválido: {e}")

except (TypeError, ZeroDivisionError):
    # puedes capturar varios tipos juntos
    print("Error de tipo o división por cero")

except Exception as e:
    # captura cualquier excepción (usa con cuidado)
    print(f"Error inesperado: {e}")

else:
    # se ejecuta SOLO si NO hubo excepción
    print(f"Todo fue bien, resultado: {result}")

finally:
    # se ejecuta SIEMPRE — con o sin excepción
    print("Limpieza de recursos")
```

> **Regla de oro:** `finally` es para cleanup. Si abriste un archivo, conéctaste a una DB, o iniciaste un recurso → ciérralo en `finally`.

### `raise` — lanzar excepciones

```python
def check_temperature(temp):
    if temp > 40:
        raise ValueError(f"{temp}°C es demasiado caliente")
    return temp

# También puedes re-lanzar la misma excepción
try:
    something()
except ValueError:
    print("Lo capturé pero no puedo manejarlo")
    raise   # re-lanza la misma excepción sin argumentos
```

### Excepciones personalizadas

La clave es **heredar de `Exception`** (o de una subclase más específica). Esto crea tu propia jerarquía:

```python
class GardenError(Exception):       # base de tu sistema
    pass

class PlantNotFoundError(GardenError):   # error específico
    pass

class WaterLevelError(GardenError):
    pass

# Puedes capturar por nivel de la jerarquía:
try:
    ...
except PlantNotFoundError:   # solo este error específico
    ...
except GardenError:          # cualquier error del jardín
    ...
except Exception:            # cualquier excepción de Python
    ...
```

### Tupla de excepciones

Puedes crear una tupla de tipos para capturar varios a la vez:

```python
GENERIC_ERRORS = (TypeError, ValueError, ZeroDivisionError, KeyError)

try:
    int("abc")
except GENERIC_ERRORS as e:
    print(e)
```

Esto es útil cuando tienes un conjunto fijo de errores "esperados" en tu sistema.

---

## 📁 Ejercicios

### ex0 — `ft_first_exception.py`
**Objetivo:** Tu primer `try/except` con `ValueError`.

**Razonamiento:** Dos fuentes de error posibles:
1. El usuario mete texto no numérico → `int()` lanza `ValueError`
2. El número está fuera del rango permitido → nosotros lanzamos `ValueError`

El patrón es: capturar el error de conversión y re-lanzar uno más descriptivo:

```python
try:
    temp = int(temp_str)
except ValueError:
    raise ValueError(f"Caught input_temperature error: invalid literal...")
```

---

### ex1 — `ft_different_errors.py`
**Objetivo:** Conocer los tipos de excepción más comunes.

**Razonamiento:** Un repaso de los errores que Python lanza automáticamente. La idea de usar una tupla `GENERIC_ERRORS` para agruparlos es elegante — evita repetir el `except` múltiples veces cuando el manejo es idéntico.

---

### ex2 — `ft_custom_errors.py`
**Objetivo:** Tu primera jerarquía de excepciones propia.

**Razonamiento:**
```
GardenError (base)
├── PlantError
└── WaterError
```

Por qué una base común: puedes capturar `GardenError` para manejar cualquier error de tu sistema, o ser más específico con `PlantError` o `WaterError`.

```python
# Captura específica
try:
    check_plant()
except PlantError as e:
    ...

# Captura genérica — útil para logging
try:
    check_plant()
except GardenError as e:
    log(f"Garden system error: {e}")
```

---

### ex3 — `ft_finally_block.py`
**Objetivo:** `finally` para cleanup de recursos.

**Razonamiento:** El sistema de riego siempre debe cerrarse, haya error o no. Este es el patrón "open → try → finally → close":

```
Opening watering system
  ↓
  try: regar cada planta
  ↓
  except: manejar error
  ↓
  finally: ALWAYS closes the watering system
```

En la práctica: archivos, conexiones a DB, sockets — siempre en `finally`.

---

### ex4 — `ft_raise_errors.py`
**Objetivo:** Funciones que validan y lanzan excepciones propias.

**Razonamiento:** La arquitectura es limpia — una función de validación por cada parámetro, todas encapsuladas dentro de `check_plant_health`:

```
check_plant_health(name, water, sunlight)
  → check_name()      # puede lanzar NameError
  → check_water()     # puede lanzar WaterError
  → check_sunlight()  # puede lanzar SunlightError
  → return "healthy!" # solo si todo pasa
```

> **Ojo con el naming:** en ex4 se llama `NameError` a una clase propia — pero Python ya tiene un `NameError` built-in. No es un bug en 42 (el tuyo "shadowing" al built-in dentro del módulo), pero en código real usarías `PlantNameError` o similar.

---

### ex5 — `ft_garden_management.py`
**Objetivo:** Sistema completo — combina clases, herencia y excepciones.

**Razonamiento:** Este es el ejercicio de integración. La arquitectura:

```
GardenError (base)
├── InvalidPlantError    → nombre vacío
├── PlantNotFoundError   → planta no existe
└── WaterLevelError      → agua > MAX_WATER

Plant
  └── check_health() → puede lanzar WaterLevelError

GardenManager
  ├── add_plant()    → puede lanzar InvalidPlantError
  ├── water_plants() → try/finally para cleanup
  └── check_health() → captura WaterLevelError por planta
```

El `water_plants()` usa `try/finally` para garantizar que el sistema de riego siempre se cierra, aunque haya error en medio de la lista.

---

## ✅ Checklist de conceptos dominados

- [ ] `try / except / finally`
- [ ] Capturar excepciones específicas por tipo
- [ ] Capturar múltiples tipos en un `except`
- [ ] `raise` para lanzar excepciones
- [ ] `raise` sin argumentos para re-lanzar
- [ ] Crear excepciones personalizadas heredando de `Exception`
- [ ] Jerarquías de excepciones propias
- [ ] `finally` para cleanup de recursos
- [ ] `as e` para capturar el objeto excepción
- [ ] Integrar excepciones en un sistema de clases
