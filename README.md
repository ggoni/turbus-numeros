# Cuponera Turbus

Gestiona cuponeras de pasajes Turbus. Sube un PDF, extrae los cupones y marca su uso.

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

```bash
# Ver todos los cupones y su estado
sqlite3 cuponeras.db "SELECT numero_cupon, origen, destino, usado, fecha_uso FROM cupones ORDER BY numero"

# Solo usados
sqlite3 cuponeras.db "SELECT numero_cupon, origen, destino, fecha_uso FROM cupones WHERE usado = 1"

# Solo pendientes
sqlite3 cuponeras.db "SELECT numero_cupon, origen, destino FROM cupones WHERE usado = 0"
```

## Stack

- **Streamlit** — UI
- **PyMuPDF** — lectura de PDF
- **SQLite** — persistencia histórica (`cuponeras.db`, gitignored)
