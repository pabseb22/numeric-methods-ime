import sympy as sp
from sympy.parsing.sympy_parser import standard_transformations, implicit_multiplication_application

APP_TITLE = "Métodos Numéricos - Proyecto Final"
AUTHOR_LINE = "Elaborado por: Miguel Guerra, Angie Torres"

X = sp.symbols("x")
TRANSFORMS = standard_transformations + (implicit_multiplication_application,)
