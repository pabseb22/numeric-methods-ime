import numpy as np

def is_finite_number(v) -> bool:
    return isinstance(v, (int, float, np.floating)) and np.isfinite(v)

def validate_interval(a: float, b: float) -> tuple[float, float]:
    if not is_finite_number(a) or not is_finite_number(b):
        raise ValueError("Error en 'Intervalo': a y b deben ser números válidos.")
    if a == b:
        raise ValueError("Error en 'Intervalo': El intervalo no puede ser cero (a no puede ser igual a b).")
    return (a, b) if a < b else (b, a)

def validate_tol_iter(tol: float, max_iter: int) -> None:
    if not is_finite_number(tol) or tol <= 0:
        # Mensaje específico para la caja de Tolerancia
        raise ValueError("Error en 'Tolerancia': Debe ingresar un número mayor a 0 (ej: 1e-6).")
    if not isinstance(max_iter, int) or max_iter <= 0:
        # Mensaje específico para la caja de Iteraciones
        raise ValueError("Error en 'Máx iteraciones': Debe ser un número entero mayor a 0.")