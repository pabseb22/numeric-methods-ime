import sympy as sp
from core.constants import X
from core.models import RootResult
from core.safe_eval import safe_eval_scalar

def run_newton(f_expr: sp.Expr, interval: tuple[float, float], tol: float, max_iter: int) -> RootResult:
    df_expr = sp.diff(f_expr, X)
    f_func = sp.lambdify(X, f_expr, "numpy")
    df_func = sp.lambdify(X, df_expr, "numpy")

    a, b = interval
    xn = (a + b) / 2.0
    rows = []
    last_err = 0.0

    for i in range(1, max_iter + 1):
        fxn = safe_eval_scalar(f_func, xn)
        dfxn = safe_eval_scalar(df_func, xn)
        if abs(dfxn) < 1e-12:
            raise ValueError("Newton: derivada muy cercana a cero. Cambia intervalo o método.")
        x_next = xn - fxn / dfxn
        last_err = abs(x_next - xn)
        rows.append([i, xn, fxn, dfxn, x_next, last_err])

        xn = x_next
        if last_err < tol:
            break

    residual = abs(safe_eval_scalar(f_func, xn))
    return RootResult(
        method_name="Newton-Raphson",
        interval=interval,
        root=float(xn),
        table_columns=["Iter", "x_n", "f(x_n)", "f'(x_n)", "x_next", "Error"],
        table_rows=rows,
        iterations=len(rows),
        final_error=float(last_err),
        residual=float(residual),
        extra={"df_expr": df_expr}
    )
