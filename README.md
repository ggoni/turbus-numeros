# Cuponera Turbus

Gestiona cuponeras de pasajes Turbus. Sube un PDF, extrae los cupones y marca su uso.

## Requisitos

- Python 3.11+
- [uv](https://docs.astral.sh/uv/getting-started/installation/)

## Instalación

### macOS / Linux

```bash
# Instalar uv (si no lo tienes)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clonar e instalar dependencias
git clone <repo-url> && cd turbus-numeros
uv sync
```

### Windows

```powershell
# Instalar uv (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# Clonar e instalar dependencias
git clone <repo-url>
cd turbus-numeros
uv sync
```

> En Windows, asegúrate de que `uv` esté en el PATH. El instalador lo configura automáticamente; puede requerir reiniciar la terminal.

## Uso

```bash
uv run streamlit run app.py
```

1. Sube el PDF de la cuponera
2. Los cupones se extraen automáticamente (origen, destino, nº cupón, clave)
3. Marca cada cupón como usado/pendiente
4. Al subir un nuevo PDF, los registros anteriores persisten en SQLite

## Consulta de data histórica

Desde la UI, usa los filtros de estado (Usado/Pendiente) para ver el historial.

Desde terminal:

**macOS / Linux:**

```bash
sqlite3 cuponeras.db "SELECT numero_cupon, origen, destino, usado, fecha_uso FROM cupones ORDER BY numero"
```

**Windows (PowerShell):**

```powershell
# SQLite no viene preinstalado en Windows. Opciones:
# 1. Descargar sqlite3.exe desde https://www.sqlite.org/download.html y agregar al PATH
# 2. Usar uv para ejecutar consultas desde Python:
uv run python -c "import sqlite3; c=sqlite3.connect('cuponeras.db'); [print(r) for r in c.execute('SELECT numero_cupon, origen, destino, usado, fecha_uso FROM cupones ORDER BY numero')]"
```

Consultas útiles (reemplazar el SELECT según necesidad):

```sql
-- Solo usados
SELECT numero_cupon, origen, destino, fecha_uso FROM cupones WHERE usado = 1

-- Solo pendientes
SELECT numero_cupon, origen, destino FROM cupones WHERE usado = 0
```

## Stack

- **Streamlit** — UI
- **PyMuPDF** — lectura de PDF
- **SQLite** — persistencia histórica (`cuponeras.db`, gitignored)
