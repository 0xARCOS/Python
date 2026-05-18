# PM04 — Entrada / Salida de Archivos

> **Temática:** Cyber Archives. Recuperas datos de archivos antiguos, los transformas y los preservas.

---

## 🧠 Teoría del módulo

### Abrir y cerrar archivos (modo manual)

```python
# Forma básica — igual que fopen/fclose en C
f = open("archivo.txt", "r")   # abrir en modo lectura
content = f.read()              # leer todo el contenido
f.close()                       # CERRAR — obligatorio

# Modos:
# "r"  — lectura (por defecto)
# "w"  — escritura (crea/sobreescribe)
# "a"  — append (añade al final)
# "r+" — lectura y escritura
```

El problema: si hay una excepción entre `open()` y `close()`, el archivo queda abierto → fuga de recursos.

### `with` statement — context manager

La solución elegante: `with` garantiza que el archivo se cierra automáticamente, incluso si hay una excepción:

```python
with open("archivo.txt", "r") as f:
    content = f.read()
# f.close() se llama automáticamente aquí — siempre

# Equivalente a:
f = open("archivo.txt", "r")
try:
    content = f.read()
finally:
    f.close()
```

`with` funciona con cualquier objeto que implemente `__enter__` y `__exit__` (el "context manager protocol").

### Métodos de lectura

```python
with open("archivo.txt", "r") as f:
    content = f.read()          # todo el archivo como un string
    lines = f.readlines()       # lista de líneas (incluye \n)
    line = f.readline()         # una línea cada vez
```

### Métodos de escritura

```python
with open("archivo.txt", "w") as f:
    f.write("línea 1\n")        # escribe string
    f.writelines(["a\n", "b\n"]) # escribe lista de strings
```

### Manejo de errores de archivo

Los errores de archivo son `OSError` (o sus subclases `FileNotFoundError`, `PermissionError`):

```python
try:
    with open("no_existe.txt", "r") as f:
        ...
except FileNotFoundError as e:
    print(f"Archivo no encontrado: {e}")
except PermissionError as e:
    print(f"Sin permisos: {e}")
except OSError as e:
    print(f"Error de sistema: {e}")
```

### `sys.stdin`, `sys.stdout`, `sys.stderr`

En Unix, todo es un stream. Python expone los tres streams estándar:

```python
import sys

sys.stdout.write("mensaje\n")   # equivalente a print()
sys.stderr.write("error\n")    # salida de errores (no se redirige con >)
linea = sys.stdin.readline()    # leer línea de entrada estándar
sys.stdout.flush()              # forzar escritura del buffer
```

Por qué usar `sys.stderr` para errores: si el usuario redirige la salida con `> archivo.txt`, los mensajes de error siguen apareciendo en la terminal.

### `readline()` vs `input()`

```python
# input() — limpia el \n automáticamente
name = input("Nombre: ")   # "Alice" (sin \n)

# sys.stdin.readline() — incluye el \n
line = sys.stdin.readline()    # "Alice\n"
name = line.rstrip("\n")       # quitar el \n
# o también:
name = line.replace("\n", "")
```

### Procesar líneas

Patrón común: leer un archivo, transformar línea a línea, escribir el resultado:

```python
with open("fuente.txt", "r") as f:
    content = f.read()

lines = content.split("\n")
new_content = ""
for line in lines:
    if line:                        # ignorar líneas vacías
        new_content += line + "#\n" # transformar

with open("destino.txt", "w") as f:
    f.write(new_content)
```

---

## 📁 Ejercicios

### ex0 — `ft_ancient_text.py`
**Objetivo:** Leer un archivo y mostrar su contenido.

**Razonamiento:** El ejercicio más simple de I/O. Tres pasos:
1. Verificar que se pasó el argumento (`sys.argv`)
2. Abrir el archivo con `open()` + `f.close()` (modo manual, sin `with`)
3. Capturar `OSError` si el archivo no existe

```python
try:
    f = open(filename)
    content = f.read()
    f.close()
    print(content, end="")  # end="" para no añadir \n extra
except OSError as e:
    print(f"Error: {e}")
```

> **¿Por qué `print(content, end="")`?** El archivo ya termina con `\n`. Si usamos `print()` normal, añadiría otro `\n` extra. `end=""` evita eso.

---

### ex2 — `ft_archive_creation.py`
**Objetivo:** Leer → transformar → escribir, con elección del usuario.

**Razonamiento:** El pipeline completo:
1. Leer archivo fuente
2. Mostrar contenido original
3. Transformar: añadir `#` al final de cada línea no vacía
4. Pedir nombre para guardar
5. Si el usuario escribe algo → guardar; si no → no guardar

```python
lines = content.split("\n")
for line in lines:
    if len(line) > 0:           # ignorar líneas vacías
        new_line = line + "#\n"
        new_content += new_line
```

---

### ex2 — `ft_stream_management.py`
**Objetivo:** Reemplazar `print()` e `input()` por sus equivalentes de stream.

**Razonamiento:** Mismo algoritmo que ex1, pero:
- `print(x)` → `sys.stdout.write(x + "\n")`
- `input()` → `sys.stdout.write(prompt); sys.stdout.flush(); sys.stdin.readline()`
- Errores → `sys.stderr.write(msg)`

Por qué: en entornos sin terminal interactiva (scripts, pipelines), controlar exactamente qué va a stdout y qué a stderr es crítico.

```python
# Importante: flush() antes de readline()
sys.stdout.write("Enter name: ")
sys.stdout.flush()          # vacía el buffer — el mensaje aparece ANTES de esperar
name_raw = sys.stdin.readline()
name = name_raw.replace("\n", "")
```

---

### ex3 — `ft_vault_security.py`
**Objetivo:** `with` statement obligatorio. Función que retorna `(bool, str)`.

**Razonamiento:** El ejercicio fuerza el uso de `with` — la forma correcta de trabajar con archivos. La función `secure_archive()` encapsula la lógica y retorna una tupla `(éxito, resultado_o_error)`:

```python
def secure_archive(filename, action="read", content="") -> tuple[bool, str]:
    try:
        if action == "read":
            with open(filename, "r") as f:    # with garantiza el cierre
                return (True, f.read())
        else:
            with open(filename, "w") as f:
                f.write(content)
                return (True, "Content successfully written")
    except OSError as e:
        return (False, str(e))    # str(e) convierte el error a mensaje legible
```

El patrón `(bool, str)` es un estilo funcional de manejo de errores — en vez de lanzar excepciones, retornas el resultado con un indicador de éxito. Útil cuando quieres que el llamante decida qué hacer.

---

## ✅ Checklist de conceptos dominados

- [ ] `open(filename, mode)` en modo manual
- [ ] `f.read()`, `f.readlines()`, `f.readline()`
- [ ] `f.write()`, `f.writelines()`
- [ ] `f.close()` — siempre cerrar
- [ ] `with open(...) as f:` — context manager
- [ ] `OSError`, `FileNotFoundError` — capturar errores de archivo
- [ ] `str(e)` — convertir excepción a mensaje
- [ ] `sys.stdout.write()` vs `print()`
- [ ] `sys.stderr.write()` para errores
- [ ] `sys.stdin.readline()` vs `input()`
- [ ] `sys.stdout.flush()` — vaciar buffer
- [ ] `content.split("\n")` — procesar líneas
- [ ] Retornar `(bool, str)` como resultado/error
