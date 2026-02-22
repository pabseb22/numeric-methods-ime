import sympy as sp
from core.constants import X
from core.models import RootResult
from core.safe_eval import safe_eval_scalar

def run_newton_modified(f_expr: sp.Expr, interval: tuple[float, float], tol: float, max_iter: int) -> RootResult:
    f1 = sp.diff(f_expr, X)
    f2 = sp.diff(f1, X)

    f_func = sp.lambdify(X, f_expr, "numpy")
    df_func = sp.lambdify(X, f1, "numpy")
    d2f_func = sp.lambdify(X, f2, "numpy")

    a, b = interval
    p = (a + b) / 2.0
    rows = []
    last_err = 0.0

    for i in range(1, max_iter + 1):
        fp = safe_eval_scalar(f_func, p)
        
        # --- CORRECCIÓN 1: Cláusula de éxito anticipado ---
        # Si f(p) ya es 0 (o menor a la tolerancia), ¡ya terminamos!
        # No tiene sentido arriesgarse a dividir por cero.
        if abs(fp) < tol:
            last_err = 0.0
            rows.append([i, p, fp, 0, 0, p, 0]) # Rellenamos con ceros los valores no calculados
            break
        # --------------------------------------------------

        dfp = safe_eval_scalar(df_func, p)
        d2fp = safe_eval_scalar(d2f_func, p)

        denom = dfp**2 - fp*d2fp
        
        if abs(denom) < 1e-12:
            # Si el denominador es casi cero, pero f(p) no lo era (ya lo comprobamos arriba),
            # entonces es un fallo real del método o una derivada nula.
            if abs(dfp) < 1e-14:
                 raise ValueError("Newton modificado: Derivada nula. Imposible continuar.")
            # Fallback a Newton normal si Newton Modificado falla
            p_next = p - fp/dfp
        else:
            p_next = p - (fp*dfp)/denom

        last_err = abs(p_next - p)
        rows.append([i, p, fp, dfp, d2fp, p_next, last_err])

        p = p_next
        if last_err < tol:
            break

    residual = abs(safe_eval_scalar(f_func, p))
    return RootResult(
        method_name="Newton Modificado",
        interval=interval,
        root=float(p),
        table_columns=["Iter", "x_n", "f(x_n)", "f'(x_n)", "f''(x_n)", "x_next", "Error"],
        table_rows=rows,
        iterations=len(rows),
        final_error=float(last_err),
        residual=float(residual),
        extra={"df_expr": f1, "d2f_expr": f2}
    )