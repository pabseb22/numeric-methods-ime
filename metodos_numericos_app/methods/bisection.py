import sympy as sp
from core.constants import X
from core.models import RootResult
from core.safe_eval import safe_eval_scalar

def run_bisection(f_expr: sp.Expr, interval: tuple[float, float], tol: float, max_iter: int) -> RootResult:
    f_func = sp.lambdify(X, f_expr, "numpy")
    a, b = interval

    fa = safe_eval_scalar(f_func, a)
    fb = safe_eval_scalar(f_func, b)
    if abs(fa) < tol:
        return RootResult("Bisección (Extremo Exacto)", interval, float(a), ["Iter", "x", "Err"], [[0, a, 0]], 0, 0.0, float(abs(fa)), {})
    if abs(fb) < tol:
        return RootResult("Bisección (Extremo Exacto)", interval, float(b), ["Iter", "x", "Err"], [[0, b, 0]], 0, 0.0, float(abs(fb)), {})
    if fa * fb > 0:
        raise ValueError("Bisección requiere cambio de signo (Bolzano) en el intervalo.")

    rows = []
    last_err = 0.0
    p = (a + b) / 2.0

    for i in range(1, max_iter + 1):
        p = (a + b) / 2.0
        fp = safe_eval_scalar(f_func, p)
        last_err = abs(b - a) / 2.0
        rows.append([i, a, b, p, fp, last_err])

        if abs(fp) < tol or last_err < tol:
            break

        if fa * fp < 0:
            b = p
            fb = fp
        else:
            a = p
            fa = fp

    residual = abs(safe_eval_scalar(f_func, p))
    return RootResult(
        method_name="Bisección",
        interval=interval,
        root=float(p),
        table_columns=["Iter", "a", "b", "p", "f(p)", "Error"],
        table_rows=rows,
        iterations=len(rows),
        final_error=float(last_err),
        residual=float(residual),
        extra={}
    )
