from typing import Any, Callable
import numpy as np

def safe_eval_scalar(f: Callable[[Any], Any], x: float) -> float:
    try:
        y = f(x)
        y = float(np.array(y).astype(float))
    except Exception as e:
        raise ValueError(f"No se pudo evaluar la función en x={x}: {e}")
    if not np.isfinite(y):
        raise ValueError(f"f({x}) es NaN/Inf (posible problema de dominio).")
    return y

def safe_eval_vector(f: Callable[[Any], Any], xs: np.ndarray) -> np.ndarray:
    try:
        ys = f(xs)
        ys = np.array(ys, dtype=float)
    except Exception:
        ys = np.full_like(xs, np.nan, dtype=float)
    ys[~np.isfinite(ys)] = np.nan
    return ys
