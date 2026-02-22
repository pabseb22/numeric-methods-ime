from dataclasses import dataclass
from typing import Any, Dict, List, Tuple

@dataclass
class RootResult:
    method_name: str
    interval: Tuple[float, float]
    root: float
    table_columns: List[str]
    table_rows: List[List[Any]]
    iterations: int
    final_error: float
    residual: float
    extra: Dict[str, Any]
