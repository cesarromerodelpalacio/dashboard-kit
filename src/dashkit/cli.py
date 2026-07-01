"""CLI de Dashboard Kit."""
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

from . import __version__
from .analyze import analyze
from .dashboard import write_excel, write_html
from .reader import load_rows, resolve_input


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="dashkit",
        description="De un CSV/Excel a un dashboard visual (HTML + Excel con grafico).")
    p.add_argument("input", help="Archivo (.csv/.xlsx) o carpeta (coge el mas reciente)")
    p.add_argument("-c", "--category", required=True, help="Columna de categoria (eje)")
    p.add_argument("-v", "--value", required=True, help="Columna numerica a sumar")
    p.add_argument("-d", "--date", default=None, help="Columna de fecha (tendencia, opcional)")
    p.add_argument("-t", "--title", default="Dashboard", help="Titulo")
    p.add_argument("-o", "--output", default="outputs", help="Carpeta de salida")
    p.add_argument("--no-html", action="store_true")
    p.add_argument("--no-excel", action="store_true")
    p.add_argument("--version", action="version", version=f"dashkit {__version__}")
    return p


def run(args) -> int:
    path = resolve_input(args.input)
    headers, rows = load_rows(path)
    if not rows:
        print("[dashkit] El archivo no tiene filas.", file=sys.stderr)
        return 2
    d = analyze(headers, rows, title=args.title, category=args.category,
                value=args.value, date_col=args.date)
    out = Path(args.output)
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    slug = args.title.lower().replace(" ", "_")
    if not args.no_html:
        print(f"[dashkit] HTML  -> {write_html(d, out / f'{slug}_{stamp}.html')}")
    if not args.no_excel:
        print(f"[dashkit] Excel -> {write_excel(d, out / f'{slug}_{stamp}.xlsx')}")
    print(f"[dashkit] Listo. {d.row_count} registros, {len(d.category_totals)} categorias.")
    return 0


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return run(args)
    except (FileNotFoundError, ValueError) as e:
        print(f"[dashkit] Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
