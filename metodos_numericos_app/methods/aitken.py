import sympy as sp
from core.constants import X
from core.models import RootResult
from core.safe_eval import safe_eval_scalar

def run_aitken(f_expr: sp.Expr, g_expr: sp.Expr, interval: tuple[float, float], tol: float, max_iter: int) -> RootResult:
    f_func = sp.lambdify(X, f_expr, "numpy")
    g_func = sp.lambdify(X, g_expr, "numpy")
    a, b = interval
    p0 = (a + b) / 2.0

    rows = []
    last_err = 0.0

    for i in range(1, max_iter + 1):
        p1 = safe_eval_scalar(g_func, p0)
        p2 = safe_eval_scalar(g_func, p1)
        
        # El denominador en Aitken es: (p2 - p1) - (p1 - p0) = p2 - 2*p1 + p0
        denom = p2 - 2*p1 + p0
        
        # --- CORRECCIÓN: Manejo de denominador nulo ---
        if abs(denom) < 1e-14:
            # Si el denominador es 0, significa que la aceleración no es posible.
            # Esto pasa a menudo cuando ya estamos en la raíz (p0 ≈ p1 ≈ p2).
            # Verificamos si la diferencia entre p1 y p0 es pequeña (éxito).
            if abs(p1 - p0) < tol:
                p_hat = p1
                last_err = abs(p_hat - p0)
                rows.append([i, p0, p1, p2, p_hat, last_err])
                p0 = p_hat
                break
            else:
                # Si no estamos cerca de la raíz, es una divergencia real o linealidad perfecta.
                raise ValueError(f"Aitken: Denominador nulo en iteración {i}. La aceleración falló (posible convergencia lineal perfecta o raíz múltiple).")
        # ----------------------------------------------

        p_hat = p0 - (p1 - p0)**2 / denom
        last_err = abs(p_hat - p0)
        rows.append([i, p0, p1, p2, p_hat, last_err])

        p0 = p_hat
        if last_err < tol:
            break

    residual = abs(safe_eval_scalar(f_func, p0))
    return RootResult(
        method_name="Aitken Δ²",
        interval=interval,
        root=float(p0),
        table_columns=["Iter", "p0", "p1=g(p0)", "p2=g(p1)", "p_hat", "Error"],
        table_rows=rows,
        iterations=len(rows),
        final_error=float(last_err),
        residual=float(residual),
        extra={"g_expr": g_expr}
    )