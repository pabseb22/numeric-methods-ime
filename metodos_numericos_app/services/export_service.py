from typing import List, Any
import pandas as pd
from matplotlib.figure import Figure

def export_table_to_csv(columns: List[str], rows: List[List[Any]], path: str) -> None:
    df = pd.DataFrame(rows, columns=columns)
    df.to_csv(path, index=False)

def save_figure_png(fig: Figure, path: str) -> None:
    fig.savefig(path, dpi=160, bbox_inches="tight")
