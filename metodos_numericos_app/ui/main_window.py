import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import numpy as np
import sympy as sp
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from core.constants import APP_TITLE, AUTHOR_LINE
from core.parsing import parse_expression, get_possible_g_expressions
from core.validation import validate_interval, validate_tol_iter
from core.safe_eval import safe_eval_vector
from services.solver_service import SolverService
from services.export_service import export_table_to_csv, save_figure_png
from methods.lagrange import run_lagrange


class MainWindow:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1250x800")
        self.root.minsize(1050, 700)

        self.solver = SolverService()
        self.results = []

        self._setup_style()
        self._build_layout()
        self._update_method_fields()

    def _setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#f4f1ec")
        style.configure("TLabel", background="#f4f1ec", foreground="#2b2b2b")
        style.configure("Header.TLabel", font=("Georgia", 18, "bold"))
        style.configure("Sub.TLabel", font=("Calibri", 11, "bold"))
        style.configure("Muted.TLabel", font=("Calibri", 10), foreground="#5b5b5b")
        style.configure("TButton", font=("Calibri", 11), padding=6)
        style.configure("TCombobox", padding=4)

    def _build_layout(self):
        main = ttk.Frame(self.root)
        main.pack(fill="both", expand=True)

        self.left = ttk.Frame(main, padding=16)
        self.left.pack(side="left", fill="y")

        self.right = ttk.Frame(main, padding=12)
        self.right.pack(side="right", fill="both", expand=True)

        ttk.Label(self.left, text="Métodos Numéricos", style="Header.TLabel").pack(anchor="w", pady=(0, 6))
        ttk.Label(self.left, text=AUTHOR_LINE, style="Muted.TLabel").pack(anchor="w", pady=(0, 12))

        ttk.Label(self.left, text="Método:").pack(anchor="w")
        self.method_var = tk.StringVar(value=self.solver.supported_methods()[0])
        self.method_combo = ttk.Combobox(self.left, textvariable=self.method_var, values=self.solver.supported_methods(), state="readonly")
        self.method_combo.pack(fill="x", pady=6)
        self.method_combo.bind("<<ComboboxSelected>>", lambda e: self._update_method_fields())

        self.form = ttk.Frame(self.left)
        self.form.pack(fill="x", pady=8)

        self.f_entry = self._add_entry("Función f(x):", "x^2 - 2*x - 3")
        
        self.g_frame = ttk.Frame(self.form)
        self.g_frame.pack(fill="x", pady=3)
        
        g_header = ttk.Frame(self.g_frame)
        g_header.pack(fill="x")
        ttk.Label(g_header, text="Función g(x):").pack(side="left")
        ttk.Button(g_header, text="⚡ Auto-Despejar", width=14, command=self._auto_find_g).pack(side="right")

        self.g_combo = ttk.Combobox(self.g_frame)
        self.g_combo.pack(fill="x")
        self.g_combo['values'] = ["(x+3)^(1/2)", "(x^2 - 3)/2"]

        self.a_entry = self._add_entry("Intervalo a:", "-5")
        self.b_entry = self._add_entry("Intervalo b:", "5")
        
        self.x0_entry = self._add_entry("Punto de Arranque x0 (Opcional):", "")

        self.tol_entry = self._add_entry("Tolerancia:", "1e-6")
        self.iter_entry = self._add_entry("Máx iteraciones:", "50")
        self.delta_entry = self._add_entry("Delta (secante mod):", "0.01")

        self.points_label = ttk.Label(self.form, text="Puntos (x,y por línea):")
        self.points_text = tk.Text(self.form, height=7, width=28, font=("Consolas", 10))
        self.xeval_entry = self._add_entry("Evaluar x (opcional):", "")

        self.interval_btn = ttk.Button(self.left, text="Buscar intervalos", command=self._find_intervals)
        self.interval_btn.pack(fill="x", pady=(10, 4))

        self.interval_list = tk.Listbox(self.left, height=6, font=("Consolas", 10))
        self.interval_list.pack(fill="x")

        btn_row = ttk.Frame(self.left)
        btn_row.pack(fill="x", pady=(10, 0))

        ttk.Button(btn_row, text="Resolver (seleccionado)", command=self._solve_selected).pack(side="left", fill="x", expand=True)
        ttk.Button(btn_row, text="Resolver todos", command=self._solve_all).pack(side="left", fill="x", expand=True, padx=(8, 0))

        export_row = ttk.Frame(self.left)
        export_row.pack(fill="x", pady=(10, 0))

        ttk.Button(export_row, text="Exportar tabla CSV", command=self._export_csv).pack(side="left", fill="x", expand=True)
        ttk.Button(export_row, text="Guardar gráfica PNG", command=self._save_png).pack(side="left", fill="x", expand=True, padx=(8, 0))

        self.summary_var = tk.StringVar(value="Listo para resolver.")
        ttk.Label(self.right, textvariable=self.summary_var, font=("Calibri", 11, "bold")).pack(anchor="w")

        top = ttk.Frame(self.right)
        top.pack(fill="x", pady=(8, 6))
        ttk.Label(top, text="Soluciones:", style="Sub.TLabel").pack(side="left")

        self.sol_list = tk.Listbox(top, height=4, font=("Consolas", 10))
        self.sol_list.pack(side="left", fill="x", expand=True, padx=(8, 0))
        self.sol_list.bind("<<ListboxSelect>>", lambda e: self._render_selected_solution())

        self.notebook = ttk.Notebook(self.right)
        self.notebook.pack(fill="both", expand=True, pady=8)

        self.tab_table = ttk.Frame(self.notebook)
        self.tab_plot = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_table, text="Resultados (Tabla)")
        self.notebook.add(self.tab_plot, text="Gráfica")

        self.table = ttk.Treeview(self.tab_table, show="headings")
        self.table.pack(fill="both", expand=True, padx=4, pady=4)

        self.figure = Figure(figsize=(5, 4), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.tab_plot)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self.status_var = tk.StringVar(value="Estado: OK")
        ttk.Label(self.root, textvariable=self.status_var, anchor="w", padding=6).pack(fill="x", side="bottom")

    def _add_entry(self, label: str, default: str) -> ttk.Entry:
        wrap = ttk.Frame(self.form)
        wrap.pack(fill="x", pady=3)
        ttk.Label(wrap, text=label).pack(anchor="w")
        e = ttk.Entry(wrap)
        e.pack(fill="x")
        if default:
            e.insert(0, default)
        return e

    def _toggle(self, widget, show: bool):
        parent = widget.master
        if widget == self.g_combo:
            if show: self.g_frame.pack(fill="x", pady=3)
            else: self.g_frame.pack_forget()
            return
        if show:
            parent.pack(fill="x", pady=3)
        else:
            parent.pack_forget()

    def _update_method_fields(self):
        m = self.method_var.get()
        is_lagrange = (m == "Interpolación Lagrange")
        uses_g = m in {"Punto Fijo", "Aitken Δ²"}
        uses_delta = m == "Secante Modificada"
        uses_x0 = m in {"Newton-Raphson", "Newton Modificado", "Steffensen", "Punto Fijo", "Aitken Δ²"}

        self._toggle(self.f_entry, not is_lagrange)
        self._toggle(self.a_entry, not is_lagrange)
        self._toggle(self.b_entry, not is_lagrange)
        self._toggle(self.tol_entry, not is_lagrange)
        self._toggle(self.iter_entry, not is_lagrange)
        
        if uses_g:
            self.g_frame.pack(fill="x", pady=3)
        else:
            self.g_frame.pack_forget()
            
        self._toggle(self.delta_entry, uses_delta)
        self._toggle(self.xeval_entry, is_lagrange)
        self._toggle(self.x0_entry, uses_x0)

        if is_lagrange:
            self.points_label.pack(anchor="w", pady=(6, 0))
            self.points_text.pack(fill="x")
            self.interval_btn.configure(state="disabled")
            self.interval_list.configure(state="disabled")
        else:
            self.points_label.pack_forget()
            self.points_text.pack_forget()
            self.interval_btn.configure(state="normal")
            self.interval_list.configure(state="normal")

        self.results = []
        self.sol_list.delete(0, tk.END)
        self._clear_table()
        self.ax.clear()
        self.canvas.draw()
        self.summary_var.set("Listo para resolver.")
        self.status_var.set("Estado: OK")
    
    # =========================================================
    # NUEVOS BLOQUES DE VALIDACIÓN ESPECÍFICA DE ENTRADAS
    # =========================================================

    def _parse_f(self):
        expr_str = self.f_entry.get().strip()
        if not expr_str:
            raise ValueError("Error en 'Función f(x)': El campo no puede estar vacío.")
        try:
            return parse_expression(expr_str)
        except Exception as e:
            raise ValueError(f"Error en 'Función f(x)': Expresión matemática inválida.\nDetalle: {e}")

    def _parse_g(self, m):
        if m not in {"Punto Fijo", "Aitken Δ²"}:
            return None
        expr_str = self.g_combo.get().strip()
        if not expr_str:
            raise ValueError("Error en 'Función g(x)': Este método requiere una función.")
        try:
            return parse_expression(expr_str)
        except Exception as e:
            raise ValueError(f"Error en 'Función g(x)': Expresión matemática inválida.\nDetalle: {e}")

    def _get_interval(self):
        try:
            a_str = self.a_entry.get().strip()
            if not a_str: raise ValueError("Vacío")
            a = float(a_str)
        except Exception:
            raise ValueError("Error en 'Intervalo a': Debe ingresar un número válido (ej: -5, 2.5).")
            
        try:
            b_str = self.b_entry.get().strip()
            if not b_str: raise ValueError("Vacío")
            b = float(b_str)
        except Exception:
            raise ValueError("Error en 'Intervalo b': Debe ingresar un número válido (ej: 5, 3.1).")
            
        try:
            return validate_interval(a, b)
        except Exception as e:
            raise ValueError(f"Error en los Intervalos: {e}")

    def _get_tol_iter(self):
        try:
            tol_str = self.tol_entry.get().strip()
            if not tol_str: raise ValueError("Vacío")
            tol = float(tol_str)
        except Exception:
            raise ValueError("Error en 'Tolerancia': Debe ingresar un número válido (ej: 1e-6).")
            
        try:
            iter_str = self.iter_entry.get().strip()
            if not iter_str: raise ValueError("Vacío")
            max_iter = int(float(iter_str))
        except Exception:
            raise ValueError("Error en 'Máx iteraciones': Debe ingresar un número entero positivo.")
            
        try:
            validate_tol_iter(tol, max_iter)
        except Exception as e:
            raise ValueError(f"Error de Parámetros: {e}")
            
        return tol, max_iter

    def _get_delta(self, m):
        if m != "Secante Modificada":
            return None
        try:
            d_str = self.delta_entry.get().strip()
            if not d_str: raise ValueError("Vacío")
            return float(d_str)
        except Exception:
            raise ValueError("Error en 'Delta': Ingrese un número válido para Secante Modificada.")

    def _get_x0(self):
        x0_str = self.x0_entry.get().strip()
        if not x0_str:
            return None
        try:
            return float(x0_str)
        except Exception:
            raise ValueError("Error en 'Punto de Arranque x0': Si lo usa, debe ser un número válido.")

    # =========================================================

    def _auto_find_g(self):
        try:
            expr_str = self.f_entry.get().strip()
            if not expr_str:
                messagebox.showwarning("Aviso", "Error en 'Función f(x)': Ingrese primero una función.")
                return
            
            f_expr = parse_expression(expr_str)
            options = get_possible_g_expressions(f_expr)
            
            if not options:
                messagebox.showinfo("Auto-Despeje", "No se encontraron despejes algebraicos simples.\nIntente ingresar g(x) manualmente.")
                return
            
            str_options = [str(g).replace("**", "^") for g in options]
            self.g_combo['values'] = str_options
            self.g_combo.current(0)
            messagebox.showinfo("Éxito", f"Se encontraron {len(options)} posibles funciones g(x).")
            
        except Exception as e:
            messagebox.showerror("Error en Función f(x)", f"No se pudo analizar f(x):\n{str(e)}")

    def _clear_table(self):
        self.table.delete(*self.table.get_children())
        self.table["columns"] = ()

    def _set_table(self, columns, rows):
        self._clear_table()
        self.table["columns"] = columns
        for c in columns:
            self.table.heading(c, text=c)
            self.table.column(c, width=120, anchor="center")
        for r in rows:
            fmt = []
            for v in r:
                fmt.append(f"{v:.10g}" if isinstance(v, float) else v)
            self.table.insert("", "end", values=fmt)

    def _selected_interval(self):
        sel = self.interval_list.curselection()
        if not sel:
            return None
        text = self.interval_list.get(sel[0])
        if not text.startswith("["):
            return None
        a, b = text.strip("[]").split(",")
        return float(a), float(b)

    def _plot_base_function(self, f_expr, a, b, g_expr=None):
        self.ax.clear()
        f_func = sp.lambdify(sp.symbols("x"), f_expr, "numpy")
        span = b - a
        if span == 0:
            left, right = a - 0.5, b + 0.5
        else:
            left = a - 0.15 * span
            right = b + 0.15 * span

        xs = np.linspace(left, right, 700)
        ys = safe_eval_vector(f_func, xs)

        self.ax.axhline(0, linewidth=1, color="black")
        self.ax.plot(xs, ys, label="f(x)")

        if g_expr:
            try:
                g_func = sp.lambdify(sp.symbols("x"), g_expr, "numpy")
                gy = safe_eval_vector(g_func, xs)
                self.ax.plot(xs, gy, linestyle="--", label="g(x)")
                self.ax.plot(xs, xs, linestyle=":", color="gray", label="y=x")
            except Exception:
                pass

        self.ax.set_xlim(left, right)
        self.ax.grid(True, linestyle=":")
        self.ax.legend()
        self.canvas.draw()

    def _find_intervals(self):
        try:
            f_expr = self._parse_f()
            a, b = self._get_interval()
            
            m = self.method_var.get()
            g_expr = self._parse_g(m)
            self._plot_base_function(f_expr, a, b, g_expr)
            
            intervals = self.solver.find_intervals(f_expr, a, b)
            self.interval_list.delete(0, tk.END)
            if not intervals:
                self.interval_list.insert(tk.END, "No se detectó cambio de signo.")
                self.summary_var.set("No se detectaron intervalos.")
            else:
                for ia, ib in intervals:
                    self.interval_list.insert(tk.END, f"[{ia:.10g},{ib:.10g}]")
                self.summary_var.set(f"Intervalos detectados: {len(intervals)}")
            self.status_var.set("Estado: OK")
        except Exception as e:
            self.status_var.set("Estado: Error")
            messagebox.showerror("Error de Ingreso de Datos", str(e))

    def _solve_selected(self):
        try:
            m = self.method_var.get()
            if m == "Interpolación Lagrange":
                self._solve_lagrange()
                return

            f_expr = self._parse_f()
            a, b = self._get_interval()
            tol, max_iter = self._get_tol_iter()
            interval = self._selected_interval() or (a, b)

            g_expr = self._parse_g(m)
            
            self._plot_base_function(f_expr, interval[0], interval[1], g_expr)

            delta = self._get_delta(m)
            x0 = self._get_x0()
            
            res = self.solver.solve_one(m, f_expr, interval, tol, max_iter, g_expr=g_expr, delta=delta, x0=x0)
            
            self.results = [res]
            self._load_results()
            self.status_var.set("Estado: OK")
        except Exception as e:
            self.status_var.set("Estado: Error")
            self._clear_table() 
            messagebox.showerror("Error de Ingreso de Datos", str(e))

    def _solve_all(self):
        try:
            m = self.method_var.get()
            if m == "Interpolación Lagrange":
                self._solve_lagrange()
                return

            f_expr = self._parse_f()
            a, b = self._get_interval()
            tol, max_iter = self._get_tol_iter()

            g_expr = self._parse_g(m)
            delta = self._get_delta(m)

            self._plot_base_function(f_expr, a, b, g_expr)
            
            self.results = self.solver.solve_all(m, f_expr, a, b, tol, max_iter, g_expr=g_expr, delta=delta)
            self._load_results(select=0)
            self.status_var.set("Estado: OK")
        except Exception as e:
            self.status_var.set("Estado: Error")
            self._clear_table()
            messagebox.showerror("Error de Ingreso de Datos", str(e))

    def _load_results(self, select: int = 0):
        self.sol_list.delete(0, tk.END)
        for i, r in enumerate(self.results, start=1):
            a, b = r.interval
            self.sol_list.insert(tk.END, f"{i}) itv=[{a:.6g},{b:.6g}] raiz={r.root:.8g} |f|={r.residual:.2e}")
        if self.results:
            self.sol_list.selection_set(select)
            self._render_selected_solution()

    def _render_selected_solution(self):
        if not self.results:
            return
        sel = self.sol_list.curselection()
        idx = sel[0] if sel else 0
        idx = max(0, min(idx, len(self.results) - 1))
        r = self.results[idx]

        self._set_table(r.table_columns, r.table_rows)
        self._plot_root(r)

        a, b = r.interval
        self.summary_var.set(
            f"{r.method_name} | [{a:.6g},{b:.6g}] | raíz≈{r.root:.10g} | |f|={r.residual:.2e} | "
            f"iter={r.iterations} | err≈{r.final_error:.2e}"
        )

    def _plot_root(self, r):
        self.ax.clear()
        m = self.method_var.get()
        if m == "Interpolación Lagrange":
            self.canvas.draw()
            return

        f_expr = parse_expression(self.f_entry.get())
        f_func = sp.lambdify(sp.symbols("x"), f_expr, "numpy")

        a, b = r.interval
        span = b - a
        if span == 0:
            left, right = a - 0.5, b + 0.5
        else:
            left = a - 0.15 * span
            right = b + 0.15 * span

        xs = np.linspace(left, right, 700)
        ys = safe_eval_vector(f_func, xs)

        self.ax.axhline(0, linewidth=1, color="black")
        self.ax.plot(xs, ys, label="f(x)")

        if "g_expr" in r.extra:
            try:
                g_expr = r.extra["g_expr"]
                g_func = sp.lambdify(sp.symbols("x"), g_expr, "numpy")
                gy = safe_eval_vector(g_func, xs)
                self.ax.plot(xs, gy, linestyle="--", label="g(x)")
                self.ax.plot(xs, xs, linestyle=":", color="gray", label="y=x")
            except Exception:
                pass

        self.ax.plot(r.root, 0, "ro", label=f"raíz≈{r.root:.6g}")
        self.ax.grid(True, linestyle=":")
        self.ax.legend()
        
        self.ax.set_xlim(left, right)
        self.canvas.draw()

    def _solve_lagrange(self):
        raw = self.points_text.get("1.0", "end").strip()
        if not raw:
            raise ValueError("Error en 'Puntos': El cuadro de texto está vacío.")
        points = []
        for line in raw.splitlines():
            line = line.strip()
            if not line:
                continue
            parts = line.replace(";", ",").split(",")
            if len(parts) < 2:
                raise ValueError(f"Error en 'Puntos': La línea '{line}' no tiene un formato correcto de x,y.")
            try:
                points.append((float(parts[0]), float(parts[1])))
            except Exception:
                raise ValueError(f"Error en 'Puntos': La línea '{line}' contiene caracteres que no son números.")

        x_eval = None
        eval_str = self.xeval_entry.get().strip()
        if eval_str:
            try:
                x_eval = float(eval_str)
            except Exception:
                raise ValueError("Error en 'Evaluar x': Ingrese un número válido.")

        poly, y_eval = run_lagrange(points, x_eval)

        self._set_table(["x", "y"], [[px, py] for px, py in points])

        self.ax.clear()
        xs = np.array([p[0] for p in points])
        x_min, x_max = xs.min(), xs.max()
        x_plot = np.linspace(x_min - 1, x_max + 1, 600)
        fx = sp.lambdify(sp.symbols("x"), poly, "numpy")
        y_plot = safe_eval_vector(fx, x_plot)
        self.ax.plot(x_plot, y_plot, label="P(x)")
        self.ax.scatter(xs, np.array([p[1] for p in points]), label="Puntos")
        if x_eval is not None and y_eval is not None:
            self.ax.plot([x_eval], [y_eval], "o", label=f"P({x_eval})≈{y_eval:.6g}")
        self.ax.grid(True, linestyle=":")
        self.ax.legend()
        self.canvas.draw()

        self.results = []
        self.sol_list.delete(0, tk.END)
        self.summary_var.set(f"P(x) = {poly}" + (f" | P({x_eval})≈{y_eval:.10g}" if y_eval is not None else ""))
        self.status_var.set("Estado: OK")

    def _export_csv(self):
        cols = self.table["columns"]
        if not cols:
            messagebox.showinfo("Exportar", "No hay tabla para exportar.")
            return
        rows = [self.table.item(i, "values") for i in self.table.get_children()]
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not path:
            return
        export_table_to_csv(list(cols), rows, path)
        messagebox.showinfo("Exportar", f"Tabla exportada:\n{path}")

    def _save_png(self):
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")])
        if not path:
            return
        save_figure_png(self.figure, path)
        messagebox.showinfo("Guardar", f"Gráfica guardada:\n{path}")