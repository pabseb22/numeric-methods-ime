import sympy as sp
from core.constants import X
from core.models import RootResult
from core.safe_eval import safe_eval_scalar

def run_steffensen(f_expr: sp.Expr, interval: tuple[float, float], tol: float, max_iter: int) -> RootResult:
    f_func = sp.lambdify(X, f_expr, "numpy")

    def g(v: float) -> float:
        # Nota: g(x) = x + f(x)
        return v + safe_eval_scalar(f_func, v)

    a, b = interval
    p0 = (a + b) / 2.0
    rows = []
    last_err = 0.0

    for i in range(1, max_iter + 1):
        # Evaluar paso 1
        p1 = g(p0)
        
        # --- CORRECCIÓN: Chequeo de convergencia intermedia ---
        # En Steffensen, p1 = p0 + f(p0). 
        # Si p1 es casi igual a p0, significa que f(p0) es casi 0. 
        # ¡Ya encontramos la raíz! Evitamos dividir por cero más adelante.
        if abs(p1 - p0) < 1e-15: 
            p_next = p0
            last_err = 0.0
            rows.append([i, p0, p_next, last_err])
            break
        # -----------------------------------------------------

        p2 = g(p1)
        denom = p2 - 2*p1 + p0
        
        if abs(denom) < 1e-14:
            # Si el denominador es 0, Steffensen falla matemáticamente.
            # Pero a veces falla porque ya estamos en la solución.
            # Si el error es pequeño, asumimos éxito. Si no, lanzamos error.
            if abs(p1 - p0) < tol:
                p_next = p1
                last_err = abs(p_next - p0)
                rows.append([i, p0, p_next, last_err])
                p0 = p_next
                break
            else:
                raise ValueError(f"Steffensen: Denominador nulo en iter {i}. El método diverge o la raíz es múltiple.")

        p_next = p0 - (p1 - p0)**2 / denom
        last_err = abs(p_next - p0)
        rows.append([i, p0, p_next, last_err])

        p0 = p_next
        if last_err < tol:
            break

    residual = abs(safe_eval_scalar(f_func, p0))
    return RootResult(
        method_name="Steffensen",
        interval=interval,
        root=float(p0),
        table_columns=["Iter", "x_n", "x_next", "Error"],
        table_rows=rows,
        iterations=len(rows),
        final_error=float(last_err),
        residual=float(residual),
        extra={}
    )