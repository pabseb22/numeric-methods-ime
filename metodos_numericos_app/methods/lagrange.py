from typing import List, Tuple, Optional
import sympy as sp

def run_lagrange(points: List[Tuple[float, float]], x_eval: Optional[float] = None) -> Tuple[sp.Expr, Optional[float]]:
    x = sp.symbols("x")
    if len(points) < 2:
        raise ValueError("Lagrange requiere al menos 2 puntos.")
    xs = [p[0] for p in points]
    if len(set(xs)) != len(xs):
        raise ValueError("Hay valores x repetidos (no permitido).")

    poly = 0
    n = len(points)
    for i in range(n):
        xi, yi = points[i]
        Li = 1
        for j in range(n):
            if i != j:
                xj, _ = points[j]
                Li *= (x - xj) / (xi - xj)
        poly += yi * Li

    poly = sp.simplify(poly)
    y_eval = float(poly.subs(x, x_eval)) if x_eval is not None else None
    return poly, y_eval
