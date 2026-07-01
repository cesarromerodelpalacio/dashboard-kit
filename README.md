# Dashboard Kit

Convierte un **CSV o Excel** en un **dashboard visual**: HTML con KPIs y grafico
de barras + un Excel con **grafico nativo**. Generico y reutilizable.

Hecho por **Cesar Romero del Palacio** · Licencia MIT · datos de ejemplo sinteticos.

## Uso

```bash
pip install -e .
dashkit examples/sample_sales.csv --category region --value sales --date date --title "Ventas"
```

- `--category` columna del eje (region, producto, area...).
- `--value` columna numerica a sumar.
- `--date` (opcional) anade una tendencia por fecha.
- El input puede ser una carpeta: coge el archivo mas reciente.

Salidas en `outputs/` (HTML + Excel con grafico).

## Desarrollo
```bash
pip install -e ".[dev]"
pytest -v
```
