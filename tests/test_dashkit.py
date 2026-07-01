from pathlib import Path

import pytest

from dashkit.analyze import analyze
from dashkit.dashboard import build_html, write_excel, write_html
from dashkit.reader import load_rows, resolve_input

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "sample_sales.csv"


@pytest.fixture
def data():
    return load_rows(EXAMPLE)


def test_load(data):
    headers, rows = data
    assert "region" in headers and "sales" in headers
    assert len(rows) == 9


def test_analyze_totals(data):
    headers, rows = data
    d = analyze(headers, rows, title="Ventas", category="region", value="sales")
    assert d.row_count == 9
    assert d.kpis["Categorias"] == 3
    # total = suma de la columna sales
    assert d.kpis["Total"] == 11990.0
    # ordenado desc
    assert d.category_totals[0][1] >= d.category_totals[-1][1]


def test_analyze_trend(data):
    headers, rows = data
    d = analyze(headers, rows, title="Ventas", category="region", value="sales", date_col="date")
    assert len(d.trend) == 3  # 3 fechas distintas


def test_analyze_bad_column(data):
    headers, rows = data
    with pytest.raises(ValueError):
        analyze(headers, rows, category="nope", value="sales")


def test_outputs(data, tmp_path):
    headers, rows = data
    d = analyze(headers, rows, title="Ventas", category="region", value="sales", date_col="date")
    assert "Dashboard Kit" in build_html(d) or "Ventas" in build_html(d)
    h = write_html(d, tmp_path / "d.html")
    x = write_excel(d, tmp_path / "d.xlsx")
    assert h.exists() and h.stat().st_size > 0
    assert x.exists() and x.stat().st_size > 0


def test_resolve_input_newest(tmp_path):
    import os, time
    a = tmp_path / "a.csv"; b = tmp_path / "b.csv"
    a.write_text("x\n1\n"); b.write_text("x\n2\n")
    past = time.time() - 500
    os.utime(a, (past, past))
    assert resolve_input(tmp_path) == b
