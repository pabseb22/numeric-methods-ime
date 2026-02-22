import sympy as sp
from core.constants import X
from core.models import RootResult
from core.safe_eval import safe_eval_scalar

def run_secant(f_expr: sp.Expr, interval: tuple[float, float], tol: float, max_iter: int) -> RootResult:
    f_func = sp.lambdify(X, f_expr, "numpy")
    x0, x1 = interval
    rows = []
    last_err = 0.0

    for i in range(1, max_iter + 1):
        fx0 = safe_eval_scalar(f_func, x0)
        fx1 = safe_eval_scalar(f_func, x1)
        denom = fx1 - fx0
        if abs(denom) < 1e-14:
            raise ValueError("Secante: denominador ~0 (f(x1)≈f(x0)). Cambia intervalo.")
        x_next = x1 - fx1 * (x1 - x0) / denom
        last_err = abs(x_next - x1)
        fx_next = safe_eval_scalar(f_func, x_next)
        rows.append([i, x0, x1, x_next, fx_next, last_err])

        x0, x1 = x1, x_next
        if last_err < tol:
            break

    residual = abs(safe_eval_scalar(f_func, x1))
    return RootResult(
        method_name="Secante",
        interval=interval,
        root=float(x1),
        table_columns=["Iter", "x0", "x1", "x_next", "f(x_next)", "Error"],
        table_rows=rows,
        iterations=len(rows),
        final_error=float(last_err),
        residual=float(residual),
        extra={}
    )
