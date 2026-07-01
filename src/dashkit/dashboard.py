"""Generacion del dashboard: HTML (con SVG) y Excel (con grafico nativo)."""
from __future__ import annotations

from pathlib import Path

from .analyze import Dashboard


def _fmt(n: float) -> str:
    if isinstance(n, (int, float)) and float(n) == int(n):
        return f"{int(n):,}".replace(",", ".")
    return f"{n:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _svg_bars(pairs, width=680, bar_h=34, gap=14, pad=160) -> str:
    top = pairs[:8]
    if not top:
        return ""
    mx = max(v for _, v in top) or 1
    height = len(top) * (bar_h + gap) + gap
    rows = []
    y = gap
    for name, val in top:
        w = int((width - pad - 90) * (val / mx))
        label = (name[:20] + "...") if len(name) > 22 else name
        rows.append(
            f'<text x="0" y="{y + bar_h*0.66:.0f}" fill="#8aa0b2" font-size="15">{label}</text>'
            f'<rect x="{pad}" y="{y}" width="{w}" height="{bar_h}" rx="7" fill="#2dd4bf"/>'
            f'<text x="{pad + w + 10}" y="{y + bar_h*0.66:.0f}" fill="#eaf2f7" font-size="14" font-weight="700">{_fmt(val)}</text>'
        )
        y += bar_h + gap
    return f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" font-family="Segoe UI">{"".join(rows)}</svg>'


def build_html(d: Dashboard) -> str:
    cards = "".join(
        f'<div class="card"><div class="n">{_fmt(v)}</div><div class="l">{k}</div></div>'
        for k, v in d.kpis.items()
    )
    bars = _svg_bars(d.category_totals)
    trend_block = ""
    if d.trend:
        trend_block = (
            '<h2>Tendencia</h2>' + _svg_bars([(dte, v) for dte, v in d.trend[-10:]])
        )
    style = """
  body{font-family:'Segoe UI',Arial,sans-serif;background:#0a0f15;color:#eaf2f7;margin:0;padding:36px}
  .wrap{max-width:900px;margin:0 auto}
  h1{font-size:30px;margin:0}
  .sub{color:#8aa0b2;margin:6px 0 26px}
  .cards{display:flex;gap:16px;flex-wrap:wrap;margin-bottom:34px}
  .card{flex:1;min-width:150px;background:#16212e;border:1px solid #26384a;border-radius:14px;padding:20px}
  .card .n{font-size:32px;font-weight:800;color:#2dd4bf}
  .card .l{color:#8aa0b2;font-size:13px;margin-top:4px;text-transform:uppercase;letter-spacing:.05em}
  h2{font-size:19px;margin:26px 0 14px}
  .panel{background:#111a24;border:1px solid #26384a;border-radius:14px;padding:22px}
  .foot{color:#8aa0b2;font-size:12px;margin-top:30px;border-top:1px solid #26384a;padding-top:16px}
"""
    return (
        '<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8">'
        f'<title>{d.title}</title><style>{style}</style></head><body><div class="wrap">'
        f'<h1>{d.title}</h1><div class="sub">Generado el {d.generated_at} · {d.value} por {d.category}</div>'
        f'<div class="cards">{cards}</div>'
        f'<h2>{d.value} por {d.category}</h2><div class="panel">{bars}</div>'
        f'{("<div class=" + chr(34) + "panel" + chr(34) + ">" + trend_block + "</div>") if trend_block else ""}'
        '<div class="foot">Dashboard Kit · Cesar Romero del Palacio</div>'
        '</div></body></html>'
    )


def write_html(d: Dashboard, out_path: str | Path) -> Path:
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(build_html(d), encoding="utf-8")
    return p


def write_excel(d: Dashboard, out_path: str | Path) -> Path:
    from openpyxl import Workbook
    from openpyxl.chart import BarChart, Reference
    from openpyxl.styles import Font, PatternFill

    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "Dashboard"
    ws["A1"] = d.title
    ws["A1"].font = Font(size=15, bold=True)
    ws["A2"] = f"Generado el {d.generated_at}"
    ws["A2"].font = Font(color="8AA0B2")

    ws.append([])
    hdr_row = ws.max_row + 1
    ws.append([d.category, d.value])
    for c in ws[ws.max_row]:
        c.fill = PatternFill("solid", fgColor="0F1720")
        c.font = Font(color="FFFFFF", bold=True)
    for name, val in d.category_totals:
        ws.append([name, val])

    last = ws.max_row
    chart = BarChart()
    chart.type = "bar"
    chart.title = f"{d.value} por {d.category}"
    data = Reference(ws, min_col=2, min_row=hdr_row, max_row=last)
    cats = Reference(ws, min_col=1, min_row=hdr_row + 1, max_row=last)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    chart.height = 9
    chart.width = 18
    ws.add_chart(chart, "D3")
    ws.column_dimensions["A"].width = 24
    ws.column_dimensions["B"].width = 16

    wb.save(p)
    return p
