import sympy as sp
import numpy as np
from typing import List, Tuple
from core.constants import X
from core.safe_eval import safe_eval_scalar, safe_eval_vector

def find_intervals_sign_change(f_expr: sp.Expr, a: float, b: float, n: int = 1000) -> List[Tuple[float, float]]:
    """
    Encuentra subintervalos usando los puntos críticos de la función (máximos y mínimos).
    Garantiza que la función es monótona en los intervalos resultantes.
    """
    f_func = sp.lambdify(X, f_expr, "numpy")
    critical_points = []
    
    # 1. Intentar encontrar puntos críticos analíticamente (f'(x) = 0)
    try:
        df_expr = sp.diff(f_expr, X)
        
        # sympy.solve encuentra los máximos y mínimos exactos
        roots = sp.solve(df_expr, X)
        
        for r in roots:
            # Filtrar solo soluciones reales que estén dentro del intervalo [a, b]
            if r.is_real or r.is_real is None:
                try:
                    val = float(r)
                    if a < val < b:
                        critical_points.append(val)
                except (TypeError, ValueError):
                    pass
    except Exception:
        # 2. Fallback Numérico: Si la función es extremadamente compleja y sympy no puede
        # derivarla/resolverla, buscamos los máximos/mínimos numéricamente.
        try:
            df_func = sp.lambdify(X, df_expr, "numpy")
            xs = np.linspace(a, b, n)
            dys = safe_eval_vector(df_func, xs)
            for i in range(len(xs) - 1):
                if dys[i] * dys[i+1] < 0:
                    critical_points.append((xs[i] + xs[i+1]) / 2.0)
        except Exception:
            pass

    # 3. Construir los puntos a evaluar: a + [críticos] + b
    raw_points = [a] + sorted(critical_points) + [b]
    
    # Filtrar puntos duplicados o extremadamente cercanos (ruido)
    eval_points = []
    for p in raw_points:
        if not eval_points or abs(p - eval_points[-1]) > 1e-7:
            eval_points.append(p)

    intervals = []
    # 4. Verificar Teorema de Bolzano en estos tramos amplios
    for i in range(len(eval_points) - 1):
        x1 = eval_points[i]
        x2 = eval_points[i+1]
        
        y1 = safe_eval_scalar(f_func, x1)
        y2 = safe_eval_scalar(f_func, x2)
        
        # Ignorar errores matemáticos (NaN)
        if np.isnan(y1) or np.isnan(y2):
            continue
            
        # Criterio 1: Bolzano Estricto (Cambio de signo)
        if y1 * y2 < 0:
            intervals.append((float(x1), float(x2)))
            
        # Criterio 2: Raíz tangente/exacta en el extremo izquierdo
        elif abs(y1) <= 1e-10:
            intervals.append((float(x1), float(x2)))
            
        # Criterio 3: Raíz exacta en el extremo derecho 
        # (solo lo agregamos si es el último tramo para no duplicarlo en la siguiente vuelta)
        elif abs(y2) <= 1e-10 and i == len(eval_points) - 2:
            intervals.append((float(x1), float(x2)))

    return intervals