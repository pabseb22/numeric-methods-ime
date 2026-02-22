import sympy as sp
from sympy.parsing.sympy_parser import parse_expr
from core.constants import TRANSFORMS, X

def parse_expression(expr_str: str) -> sp.Expr:
    s = (expr_str or "").strip()
    if not s:
        raise ValueError("La expresión no puede estar vacía.")
    s = s.replace("^", "**")
    return parse_expr(s, transformations=TRANSFORMS)

def get_possible_g_expressions(f_expr: sp.Expr) -> list[sp.Expr]:
    """
    Genera candidatos g(x) manipulando algebraicamente f(x)=0.
    Usa una variable auxiliar 'u' para aislar términos específicos de x.
    """
    posibles_g = []
    
    # Usamos una variable auxiliar 'u' para "congelar" las otras ocurrencias de x
    u = sp.Symbol('u')
    f_u = f_expr.subs(X, u)

    # Estrategia 1: Despeje término a término (Algebraico Robusto)
    # Si la expresión es una suma (polinomio, etc.), iteramos sus partes
    if f_u.is_Add:
        args = f_u.args # Tupla de términos, ej: (u**2, -2*u, -3)
        
        for i, term_u in enumerate(args):
            # Si el término no tiene la variable, es constante, saltar
            if not term_u.has(u):
                continue

            # El resto de la ecuación se queda "congelado" con 'u'
            rest_u = sum(args[:i] + args[i+1:])
            
            # Convertimos SOLO el término actual de nuevo a 'x' (incógnita)
            term_x = term_u.subs(u, X)
            
            # Ecuación a resolver: term_x + rest_u = 0   (para X)
            try:
                # solve nos dará x en función de u
                solutions = sp.solve(term_x + rest_u, X)
                
                for sol in solutions:
                    # Ahora reemplazamos la 'u' auxiliar por 'x'
                    g_final = sol.subs(u, X)
                    posibles_g.append(g_final)
            except Exception:
                continue

    # Estrategia 2: Factorización común (si aplica)
    # Ej: x(x - 2) - 3 = 0 => x = 3/(x-2)
    try:
        # Intentamos factorizar x
        coeffs = f_expr.collect(X, evaluate=False)
        if X in coeffs and 1 in coeffs: # Si hay término lineal y término independiente
            # Esto es complejo de generalizar, nos basamos en la Estrategia 1 mayormente
            pass 
    except:
        pass

    # Estrategia 3: Método Trivial g(x) = f(x) + x
    # Lo añadimos al final como respaldo, aunque suele converger mal.
    posibles_g.append(f_expr + X)

    # --- FILTRADO Y LIMPIEZA ---
    unique_g = []
    seen = set()
    
    for g in posibles_g:
        try:
            # 1. Descartar si contiene números complejos (I)
            if g.has(sp.I):
                continue
            
            # 2. Descartar si el despeje es trivial x=x
            if g == X:
                continue

            # 3. Simplificar ligeramente para mejor visualización
            # (evitamos simplify full porque puede ser lento, pero cancelamos términos básicos)
            g_simp = sp.cancel(g) 
            
            s_str = str(g_simp)
            if s_str not in seen:
                unique_g.append(g_simp)
                seen.add(s_str)
        except Exception:
            pass
            
    return unique_g