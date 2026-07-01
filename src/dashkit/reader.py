"""Lectura generica de CSV/Excel y utilidades."""
from __future__ import annotations

import csv
from pathlib import Path


def to_number(value: object) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    t = str(value).strip()
    if not t:
        return None
    c = t.replace(" ", "")
    try:
        return float(c)
    except ValueError:
        c = c.replace(".", "").replace(",", ".")
        try:
            return float(c)
        except ValueError:
            return None


def resolve_input(path: str | Path) -> Path:
    p = Path(path)
    if p.is_dir():
        cands = [f for f in p.iterdir() if f.is_file() and f.suffix.lower() in (".csv", ".xlsx", ".xlsm")]
        if not cands:
            raise FileNotFoundError(f"No hay .csv/.xlsx en la carpeta: {p}")
        return max(cands, key=lambda f: f.stat().st_mtime)
    return p


def load_rows(path: str | Path) -> tuple[list[str], list[dict]]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"No existe el archivo: {p}")
    s = p.suffix.lower()
    if s == ".csv":
        with p.open(newline="", encoding="utf-8-sig") as fh:
            r = csv.DictReader(fh)
            return list(r.fieldnames or []), [dict(x) for x in r]
    if s in (".xlsx", ".xlsm"):
        from openpyxl import load_workbook
        wb = load_workbook(p, read_only=True, data_only=True)
        ws = wb.active
        it = ws.iter_rows(values_only=True)
        try:
            head = next(it)
        except StopIteration:
            return [], []
        headers = [str(h) if h is not None else f"col_{i}" for i, h in enumerate(head)]
        rows = []
        for raw in it:
            if raw is None or all(c is None for c in raw):
                continue
            rows.append({headers[i]: raw[i] if i < len(raw) else None for i in range(len(headers))})
        wb.close()
        return headers, rows
    raise ValueError(f"Formato no soportado: '{s}'. Usa .csv o .xlsx.")


def detect_numeric_columns(headers: list[str], rows: list[dict]) -> list[str]:
    out = []
    for col in headers:
        vals = [r.get(col) for r in rows]
        ne = [v for v in vals if v not in (None, "")]
        if ne and all(to_number(v) is not None for v in ne):
            out.append(col)
    return out
