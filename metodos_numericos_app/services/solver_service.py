from typing import List, Optional, Tuple
import sympy as sp

from core.models import RootResult
from core.validation import validate_interval, validate_tol_iter
from core.intervals import find_intervals_sign_change
from core.constants import X

from methods.bisection import run_bisection
from methods.newton import run_newton
from methods.secant import run_secant
from methods.secant_modified import run_secant_modified
from methods.fixed_point import run_fixed_point
from methods.aitken import run_aitken
from methods.steffensen import run_steffensen
from methods.newton_modified import run_newton_modified


class SolverService:
    """
    Servicio central: la UI NO hace matemáticas.
    Solo llama a este servicio.
    """

    def __init__(self):
        self._registry = {
            "Bisección": self._solve_bisection,
            "Newton-Raphson": self._solve_newton,
            "Secante": self._solve_secant,
            "Secante Modificada": self._solve_secant_modified,
            "Punto Fijo": self._solve_fixed_point,
            "Aitken Δ²": self._solve_aitken,
            "Steffensen": self._solve_steffensen,
            "Newton Modificado": self._solve_newton_modified,
        }

    def supported_methods(self) -> List[str]:
        return list(self._registry.keys()) + ["Interpolación Lagrange"]

    def find_intervals(self, f_expr: sp.Expr, a: float, b: float) -> List[Tuple[float, float]]:
        # Validamos el intervalo
        a2, b2 = validate_interval(a, b)
        # Pasamos la expresión simbólica (f_expr) directamente para que 
        # find_intervals_sign_change pueda derivarla y hallar puntos críticos
        return find_intervals_sign_change(f_expr, a2, b2, n=1200)

    def solve_one(
        self,
        method: str,
        f_expr: sp.Expr,
        interval: Tuple[float, float],
        tol: float,
        max_iter: int,
        g_expr: Optional[sp.Expr] = None,
        delta: Optional[float] = None,
        x0: Optional[float] = None  # Soporte para Punto de Arranque
    ) -> RootResult:
        validate_tol_iter(tol, max_iter)
        if method not in self._registry:
            raise ValueError("Método no soportado en el servicio.")
        
        # Pasamos todos los parámetros, incluyendo x0, a las funciones internas
        return self._registry[method](f_expr, interval, tol, max_iter, g_expr, delta, x0)

    def solve_all(
        self,
        method: str,
        f_expr: sp.Expr,
        a: float,
        b: float,
        tol: float,
        max_iter: int,
        g_expr: Optional[sp.Expr] = None,
        delta: Optional[float] = None,
    ) -> List[RootResult]:
        validate_tol_iter(tol, max_iter)
        
        # Busca los intervalos basándose en los puntos críticos de la derivada
        intervals = self.find_intervals(f_expr, a, b)
        if not intervals:
            raise ValueError("No se detectaron intervalos válidos en [a,b].")

        results: List[RootResult] = []
        for itv in intervals:
            try:
                # Al resolver automáticamente múltiples raíces, dejamos x0 como None
                # para que cada método inicie en el centro de su respectivo subintervalo
                res = self.solve_one(method, f_expr, itv, tol, max_iter, g_expr=g_expr, delta=delta, x0=None)
                
                # Evitar agregar raíces duplicadas (si dos intervalos convergen a la misma raíz)
                if not any(abs(res.root - r.root) < 1e-6 for r in results):
                    results.append(res)
            except Exception:
                continue

        if not results:
            raise ValueError("No se pudo converger en ninguno de los intervalos detectados.")

        # Ordenar los resultados por la magnitud del error residual
        results.sort(key=lambda r: r.residual)
        return results

    # -------- handlers internos (firma común actualizada para aceptar x0) --------

    def _solve_bisection(self, f_expr, interval, tol, max_iter, g_expr, delta, x0):
        return run_bisection(f_expr, interval, tol, max_iter)

    def _solve_newton(self, f_expr, interval, tol, max_iter, g_expr, delta, x0):
        return run_newton(f_expr, interval, tol, max_iter)

    def _solve_secant(self, f_expr, interval, tol, max_iter, g_expr, delta, x0):
        return run_secant(f_expr, interval, tol, max_iter)

    def _solve_secant_modified(self, f_expr, interval, tol, max_iter, g_expr, delta, x0):
        if delta is None:
            raise ValueError("Secante Modificada requiere delta.")
        return run_secant_modified(f_expr, interval, tol, max_iter, float(delta))

    def _solve_fixed_point(self, f_expr, interval, tol, max_iter, g_expr, delta, x0):
        if g_expr is None:
            raise ValueError("Punto Fijo requiere g(x).")
        # El método de Punto Fijo es el que recibe activamente el valor x0 para arrancar
        return run_fixed_point(f_expr, g_expr, interval, tol, max_iter, x0=x0)

    def _solve_aitken(self, f_expr, interval, tol, max_iter, g_expr, delta, x0):
        if g_expr is None:
            raise ValueError("Aitken requiere g(x).")
        return run_aitken(f_expr, g_expr, interval, tol, max_iter)

    def _solve_steffensen(self, f_expr, interval, tol, max_iter, g_expr, delta, x0):
        return run_steffensen(f_expr, interval, tol, max_iter)

    def _solve_newton_modified(self, f_expr, interval, tol, max_iter, g_expr, delta, x0):
        return run_newton_modified(f_expr, interval, tol, max_iter)