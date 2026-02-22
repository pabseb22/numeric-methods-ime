import sympy as sp
from typing import Optional
from core.constants import X
from core.models import RootResult
from core.safe_eval import safe_eval_scalar

def run_fixed_point(
    f_expr: sp.Expr, 
    g_expr: sp.Expr, 
    interval: tuple[float, float], 
    tol: float, 
    max_iter: int,
    x0: Optional[float] = None  # <--- NUEVO PARÁMETRO
) -> RootResult:
    
    f_func = sp.lambdify(X, f_expr, "numpy")
    g_func = sp.lambdify(X, g_expr, "numpy")
    
    a, b = interval
    
    # LÓGICA DE ARRANQUE:
    # Si el usuario dio x0, lo usamos. Si no, usamos el punto medio del intervalo.
    x_curr = x0 if x0 is not None else (a + b) / 2.0

    rows = []
    last_err = 0.0

    # Iteración 0 (Estado inicial)
    # Es útil guardar la fila 0 para ver dónde empezamos
    # pero para mantener el formato estándar, empezamos el loop calculando x1
    
    for i in range(1, max_iter + 1):
        try:
            x_next = safe_eval_scalar(g_func, x_curr)
        except ValueError:
            # Captura errores si g(x) se sale del dominio (ej: raiz negativa)
            raise ValueError(f"Error evaluando g(x) en x={x_curr}. Revisa el dominio o cambia el punto de arranque.")

        last_err = abs(x_next - x_curr)
        rows.append([i, x_curr, x_next, last_err])

        x_curr = x_next
        
        # Criterio de parada
        if last_err < tol:
            break
        
        # Criterio de divergencia simple (opcional pero recomendado)
        if last_err > 1e10:
             raise ValueError("El método diverge (error tiende a infinito). Prueba otra g(x) o cambia el punto de arranque.")

    residual = abs(safe_eval_scalar(f_func, x_curr))
    
    return RootResult(
        method_name="Punto Fijo",
        interval=interval,
        root=float(x_curr),
        table_columns=["Iter", "x_n", "g(x_n)", "Error"],
        table_rows=rows,
        iterations=len(rows),
        final_error=float(last_err),
        residual=float(residual),
        extra={"g_expr": g_expr}
    )