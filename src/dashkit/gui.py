"""App de escritorio de Dashboard Kit (tkinter, sin dependencias extra)."""
from __future__ import annotations

import os
import sys
import traceback
from datetime import datetime
from pathlib import Path
from tkinter import Tk, StringVar, filedialog, messagebox, Frame, Label, Entry, Button
from tkinter import ttk

from dashkit.reader import load_rows
from dashkit.analyze import analyze
from dashkit.dashboard import write_excel, write_html

BG = "#0f1720"; CARD = "#1b2836"; INK = "#eaf2f7"; ACC = "#2dd4bf"; MUT = "#8aa0b2"


class App:
    def __init__(self, root: Tk) -> None:
        self.root = root
        root.title("Dashboard Kit"); root.configure(bg=BG); root.geometry("600x560")
        self.path = StringVar(); self.title_var = StringVar(value="Dashboard")
        self.cat = StringVar(); self.val = StringVar(); self.date = StringVar()
        self.headers: list[str] = []
        s = ttk.Style()
        try: s.theme_use("clam")
        except Exception: pass
        s.configure("TCombobox", fieldbackground=CARD, background=CARD, foreground=INK, arrowcolor=ACC)
        s.configure("Accent.TButton", background=ACC, foreground="#06231f",
                    font=("Segoe UI", 11, "bold"), borderwidth=0, padding=10)
        s.map("Accent.TButton", background=[("active", "#26b8a6")])
        self._build()

    def _lbl(self, txt, color=INK, bold=True):
        Label(self.root, text=txt, bg=BG, fg=color,
              font=("Segoe UI", 10, "bold" if bold else "normal")).pack(anchor="w", padx=24, pady=(14, 4))

    def _build(self):
        Label(self.root, text="Dashboard Kit", bg=BG, fg=INK, font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=24, pady=(20, 0))
        Label(self.root, text="De un CSV/Excel a un dashboard visual, en un clic.", bg=BG, fg=MUT,
              font=("Segoe UI", 10)).pack(anchor="w", padx=24)

        self._lbl("1. Archivo de entrada (.csv o .xlsx)")
        row = Frame(self.root, bg=BG); row.pack(fill="x", padx=24)
        Entry(row, textvariable=self.path, bg=CARD, fg=INK, insertbackground=INK, relief="flat",
              font=("Segoe UI", 10)).pack(side="left", fill="x", expand=True, ipady=6)
        Button(row, text="Examinar...", command=self.pick, bg=CARD, fg=ACC, relief="flat",
               font=("Segoe UI", 10, "bold"), padx=14).pack(side="left", padx=(8, 0))

        self._lbl("2. Titulo"); Entry(self.root, textvariable=self.title_var, bg=CARD, fg=INK,
              insertbackground=INK, relief="flat", font=("Segoe UI", 10)).pack(fill="x", padx=24, ipady=6)

        self._lbl("3. Categoria (eje)"); self.c_cat = ttk.Combobox(self.root, textvariable=self.cat, state="readonly"); self.c_cat.pack(fill="x", padx=24, ipady=4)
        self._lbl("4. Valor (a sumar)"); self.c_val = ttk.Combobox(self.root, textvariable=self.val, state="readonly"); self.c_val.pack(fill="x", padx=24, ipady=4)
        self._lbl("5. Fecha (opcional, tendencia)"); self.c_date = ttk.Combobox(self.root, textvariable=self.date, state="readonly"); self.c_date.pack(fill="x", padx=24, ipady=4)

        ttk.Button(self.root, text="Generar dashboard", style="Accent.TButton", command=self.go).pack(fill="x", padx=24, pady=(22, 8))
        self.status = Label(self.root, text="Elige un archivo para empezar.", bg=BG, fg=MUT,
                            font=("Segoe UI", 9), wraplength=540, justify="left"); self.status.pack(anchor="w", padx=24)

    def pick(self):
        f = filedialog.askopenfilename(filetypes=[("Datos", "*.csv *.xlsx *.xlsm"), ("Todos", "*.*")])
        if not f: return
        self.path.set(f)
        try:
            self.headers, _ = load_rows(f)
            for combo in (self.c_cat, self.c_val, self.c_date):
                combo["values"] = self.headers
            self.c_date["values"] = ["(ninguna)"] + self.headers
            self.date.set("(ninguna)")
            self.status.config(text=f"{len(self.headers)} columnas detectadas.", fg=ACC)
        except Exception as e:
            self.status.config(text=f"No se pudo leer: {e}", fg="#ff7a7a")

    def go(self):
        if not self.path.get().strip():
            messagebox.showwarning("Falta archivo", "Elige un archivo."); return
        if not self.cat.get() or not self.val.get():
            messagebox.showwarning("Faltan columnas", "Elige categoria y valor."); return
        try:
            headers, rows = load_rows(self.path.get())
            date_col = None if self.date.get() in ("", "(ninguna)") else self.date.get()
            d = analyze(headers, rows, title=self.title_var.get() or "Dashboard",
                        category=self.cat.get(), value=self.val.get(), date_col=date_col)
            out = Path(self.path.get()).parent / "dashkit_outputs"
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            slug = (self.title_var.get() or "dashboard").lower().replace(" ", "_")
            h = write_html(d, out / f"{slug}_{stamp}.html")
            write_excel(d, out / f"{slug}_{stamp}.xlsx")
            self.status.config(text=f"Listo: {d.row_count} registros. Abriendo...", fg=ACC)
            try:
                os.startfile(out); os.startfile(h)  # type: ignore[attr-defined]
            except Exception: pass
        except Exception as e:
            messagebox.showerror("Error", f"{e}\n\n{traceback.format_exc()}")
            self.status.config(text=f"Error: {e}", fg="#ff7a7a")


def main() -> int:
    root = Tk(); App(root); root.mainloop(); return 0


if __name__ == "__main__":
    sys.exit(main())
