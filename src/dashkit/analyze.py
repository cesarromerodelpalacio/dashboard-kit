"""Analisis: KPIs, totales por categoria y tendencia opcional."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from .reader import to_number


@dataclass
class Dashboard:
    title: str
    generated_at: str
    row_count: int
    category: str
    value: str
    kpis: dict = field(default_factory=dict)
    category_totals: list = field(default_factory=list)  # [(nombre, total)]
    trend: list = field(default_factory=list)            # [(fecha, total)]


def analyze(headers, rows, *, title="Dashboard", category=None, value=None, date_col=None) -> Dashboard:
    for col in filter(None, [category, value, date_col]):
        if col not in headers:
            raise ValueError(f"La columna '{col}' no existe. Disponibles: {headers}")
    if value is None:
        raise ValueError("Indica la columna de valor con --value.")
    if category is None:
        raise ValueError("Indica la columna de categoria con --category.")

    total = 0.0
    per_cat: dict[str, float] = {}
    per_date: dict[str, float] = {}
    for r in rows:
        v = to_number(r.get(value)) or 0.0
        total += v
        cat = str(r.get(category))
        per_cat[cat] = per_cat.get(cat, 0.0) + v
        if date_col:
            d = str(r.get(date_col))[:10]
            per_date[d] = per_date.get(d, 0.0) + v

    count = len(rows)
    avg = total / count if count else 0.0
    cat_totals = sorted(per_cat.items(), key=lambda kv: kv[1], reverse=True)
    trend = sorted(per_date.items()) if date_col else []

    kpis = {
        "Total": total,
        "Registros": count,
        "Media": round(avg, 2),
        "Categorias": len(per_cat),
    }
    return Dashboard(
        title=title,
        generated_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
        row_count=count,
        category=category,
        value=value,
        kpis=kpis,
        category_totals=cat_totals,
        trend=trend,
    )
