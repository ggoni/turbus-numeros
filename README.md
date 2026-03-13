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

## Stack

- **Streamlit** — UI
- **PyMuPDF** — lectura de PDF
- **SQLite** — persistencia histórica (`cuponeras.db`, gitignored)
