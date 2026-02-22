import sympy as sp
from core.constants import X
from core.models import RootResult
from core.safe_eval import safe_eval_scalar

def run_secant_modified(f_expr: sp.Expr, interval: tuple[float, float], tol: float, max_iter: int, delta: float) -> RootResult:
    if delta == 0:
        raise ValueError("Delta no puede ser 0.")
    f_func = sp.lambdify(X, f_expr, "numpy")

    a, b = interval
    p = (a + b) / 2.0
    rows = []
    last_err = 0.0

    for i in range(1, max_iter + 1):
        fp = safe_eval_scalar(f_func, p)
        shift = (delta * p) if p != 0 else delta
        fp_delta = safe_eval_scalar(f_func, p + shift)
        denom = fp_delta - fp
        if abs(denom) < 1e-14:
            raise ValueError("Secante Modificada: denominador ~0.")
        p_next = p - (shift * fp) / denom
        last_err = abs(p_next - p)
        rows.append([i, p, fp, p_next, last_err])

        p = p_next
        if last_err < tol:
            break

    residual = abs(safe_eval_scalar(f_func, p))
    return RootResult(
        method_name="Secante Modificada",
        interval=interval,
        root=float(p),
        table_columns=["Iter", "p_n", "f(p_n)", "p_next", "Error"],
        table_rows=rows,
        iterations=len(rows),
        final_error=float(last_err),
        residual=float(residual),
        extra={"delta": delta}
    )
