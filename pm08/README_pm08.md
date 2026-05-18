# PM08 — Entornos y Dependencias

> **Temática:** The Matrix. El entorno virtual es el Construct. Las dependencias son los programas que cargas.

---

## 🧠 Teoría del módulo

### ¿Por qué entornos virtuales?

Sin `venv`, todos los paquetes que instalas con `pip` van al Python global del sistema. El problema: dos proyectos pueden necesitar versiones diferentes del mismo paquete. Con `venv`, cada proyecto tiene su propio Python y sus propios paquetes — aislados.

```
Sistema
├── Python global (3.12)
│   └── pip install pandas==1.5  ← contamina todo el sistema
└── mi_proyecto/
    └── venv/                    ← Python aislado
        └── pandas==2.1          ← solo para este proyecto
```

### Crear y activar un venv

```bash
# Crear
python3 -m venv nombre_del_venv

# Activar (Linux/Mac)
source nombre_del_venv/bin/activate

# Activar (Windows)
.\nombre_del_venv\Scripts\activate

# Desactivar
deactivate
```

### Detectar si estás en un venv (desde Python)

```python
import sys

is_venv = sys.prefix != sys.base_prefix
# sys.prefix      = ruta del Python activo (el venv si está activado)
# sys.base_prefix = ruta del Python del sistema (siempre el global)
# Si son iguales → estás en el Python global
```

### `pip` — instalador de paquetes

```bash
pip install pandas                     # instala la última versión
pip install pandas==2.0.0              # versión específica
pip install -r requirements.txt        # instala desde lista
pip freeze > requirements.txt          # genera la lista de instalados
pip list                               # muestra paquetes instalados
pip show pandas                        # info sobre un paquete
```

### `requirements.txt`

Archivo de texto con dependencias y versiones mínimas:

```
pandas>=2.0.0
numpy>=1.24.0
matplotlib>=3.7.0
```

### `Poetry` — gestión moderna de dependencias

Poetry es una alternativa a pip+requirements.txt. Usa `pyproject.toml` (estándar moderno) y tiene varias ventajas:

| pip + requirements.txt | Poetry |
|------------------------|--------|
| Versiones no deterministas | Lock file — versiones exactas reproducibles |
| Sin separación dev/prod | `[tool.poetry.dev-dependencies]` |
| Sin gestión de venv | Crea y gestiona el venv automáticamente |
| `requirements.txt` manual | `pyproject.toml` automático |

```bash
poetry new proyecto         # crear proyecto nuevo
poetry add pandas           # añadir dependencia
poetry install              # instalar todo del pyproject.toml
poetry run python script.py # ejecutar en el venv de poetry
poetry shell                # activar el venv de poetry
```

### `importlib.metadata` — versiones en runtime

```python
import importlib.metadata

version = importlib.metadata.version("pandas")   # "2.1.0"
# Lanza PackageNotFoundError si no está instalado
```

Mejor que importar el paquete para ver la versión — falla antes y con mensaje claro.

### Variables de entorno y `.env`

**Nunca hardcodear secretos en el código.** Los secretos (API keys, contraseñas, URLs de DB) van en variables de entorno:

```bash
# Terminal
export API_KEY="mi_clave_secreta"
echo $API_KEY
```

```python
import os
api_key = os.environ.get("API_KEY")           # None si no existe
api_key = os.environ.get("API_KEY", "default") # con valor por defecto
```

### `python-dotenv` — cargar `.env` automáticamente

En desarrollo, no es práctico exportar variables a mano. `.env` es un archivo con pares clave=valor:

```bash
# .env
DATABASE_URL=postgresql://localhost/mydb
API_KEY=abc123
DEBUG=true
```

```python
from dotenv import load_dotenv
import os

load_dotenv()   # carga el .env automáticamente
db_url = os.environ.get("DATABASE_URL")
```

> **Importante:** `.env` NUNCA va al repositorio. Añádelo al `.gitignore`. Se comparte un `.env.example` con las claves vacías como referencia.

### `logging` — logging estructurado

Mejor que `print()` para debug y producción:

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,                           # nivel mínimo a mostrar
    format='%(asctime)s - [%(levelname)s] - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("mi_modulo")

logger.debug("Mensaje de debug")      # solo si level=DEBUG
logger.info("Información")
logger.warning("Advertencia")
logger.error("Error")
logger.critical("Crítico")
```

Niveles en orden: `DEBUG < INFO < WARNING < ERROR < CRITICAL`

---

## 📁 Ejercicios

### ex0 — `construct.py`
**Objetivo:** Detectar si estás dentro de un venv.

**Razonamiento:** Comparar `sys.prefix` con `sys.base_prefix`. Si son iguales, estás en el Python global. Si no, estás en un venv. El ejercicio también muestra la ruta del venv y dónde instalan los paquetes.

```python
is_venv = sys.prefix != sys.base_prefix
if is_venv:
    print(f"Virtual Environment: {os.path.basename(sys.prefix)}")
    print(f"Site-Packages: {site.getsitepackages()[0]}")
```

---

### ex1 — `loading.py`
**Objetivo:** Usar librerías externas (`pandas`, `numpy`, `matplotlib`) y verificar dependencias.

**Razonamiento:**
1. Verificar que cada librería está instalada con `importlib.metadata.version()`
2. Si falta alguna → salir con instrucciones de instalación
3. Usar numpy para generar datos, pandas para analizarlos, matplotlib para visualizar

**Flujo:**
```
Verificar versiones → Importar → Generar datos con numpy
→ Crear DataFrame en pandas → .describe() y .groupby()
→ Histograma con matplotlib → guardar como PNG
```

> Para ejecutar este ejercicio necesitas el venv activado con las dependencias instaladas:
> ```bash
> pip install -r requirements.txt
> # o
> poetry install
> ```

---

### ex2 — `oracle.py`
**Objetivo:** Variables de entorno + `.env` + `logging`.

**Razonamiento:** El flujo es:
1. `load_dotenv()` — carga el `.env`
2. `security_check()` — verifica que la configuración es correcta
3. `validate_environment()` — verifica que los secretos obligatorios existen
4. `setup_logger()` — configura el logger según `LOG_LEVEL` del `.env`
5. `run_oracle()` — lógica principal, usando `logger.info/warning/debug`

Para ejecutar, copia `.env.example` a `.env` y rellena los valores:
```bash
cp .env.example .env
# editar .env con tus valores
python oracle.py
```

---

## ✅ Checklist de conceptos dominados

- [ ] `python3 -m venv nombre` — crear venv
- [ ] `source venv/bin/activate` — activar
- [ ] `sys.prefix != sys.base_prefix` — detectar venv en runtime
- [ ] `site.getsitepackages()` — ruta de packages
- [ ] `pip install`, `pip freeze`, `requirements.txt`
- [ ] `importlib.metadata.version()` — versión en runtime
- [ ] `pyproject.toml` — estructura de Poetry
- [ ] `poetry install`, `poetry add`, `poetry run`
- [ ] `.env` + `.env.example` + `.gitignore`
- [ ] `python-dotenv`: `load_dotenv()` + `os.environ.get()`
- [ ] `logging.basicConfig()` + `getLogger()` + niveles
- [ ] Logger condicional según variable de entorno
