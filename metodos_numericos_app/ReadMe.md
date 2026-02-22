METODOS NUMERICOS – Proyecto Final

Elaborado por: 
- Miguel Guerra
- Angie Torres

Aplicación de escritorio desarrollada en Python para la resolución de ecuaciones no lineales mediante distintos métodos numéricos.
El sistema permite detectar múltiples raíces, visualizar tablas de iteraciones, generar gráficas y exportar resultados de forma estructurada.

El proyecto está diseñado con una arquitectura modular y sostenible, separando claramente la interfaz gráfica, la lógica matemática y los servicios auxiliares, facilitando el mantenimiento, la lectura del código y futuras ampliaciones.

================================================================
REQUISITOS DEL SISTEMA
================================================================

- Python 3.10 o superior
- pip actualizado

Librerías utilizadas:
- numpy
- sympy
- matplotlib
- pandas
- tkinter (incluido en Python)

================================================================
INSTALACION Y EJECUCION
================================================================

1) ESTRUCTURA DEL PROYECTO

El proyecto debe mantener la siguiente estructura de carpetas y archivos:

metodos_numericos_app
|
|-- app.py
|-- requirements.txt
|
|-- core
|   |-- constants.py
|   |-- models.py
|   |-- parsing.py
|   |-- validation.py
|   |-- safe_eval.py
|   |-- intervals.py
|
|-- methods
|   |-- bisection.py
|   |-- newton.py
|   |-- secant.py
|   |-- secant_modified.py
|   |-- fixed_point.py
|   |-- aitken.py
|   |-- steffensen.py
|   |-- newton_modified.py
|   |-- lagrange.py
|
|-- services
|   |-- solver_service.py
|   |-- export_service.py
|
|-- ui
|   |-- main_window.py

================================================================
PASOS PARA EJECUTAR EL PROYECTO
================================================================

1) Crear un entorno virtual (recomendado)

Windows:
python -m venv .venv
.venv\Scripts\activate

macOS / Linux:
python3 -m venv .venv
source .venv/bin/activate

2) Instalar dependencias
pip install -r requirements.txt

3) Ejecutar la aplicación
python app.py

================================================================
FUNCIONAMIENTO GENERAL DE LA APLICACION
================================================================

1) El usuario selecciona un método numérico desde la interfaz gráfica.
2) Ingresa la función f(x) y, cuando corresponde, la función g(x).
3) Define intervalo de búsqueda, tolerancia y número máximo de iteraciones.
4) Puede buscar automáticamente subintervalos con cambio de signo.
5) El sistema resuelve una o varias raíces según el método seleccionado.
6) Se muestran:
   - Tabla de iteraciones
   - Gráfica de la función y la raíz encontrada
7) Los resultados pueden exportarse a archivos externos.

================================================================
METODOS NUMERICOS IMPLEMENTADOS
================================================================

- Método de Bisección
- Método de Newton–Raphson
- Método de la Secante
- Método de la Secante Modificada
- Método de Punto Fijo
- Método de Aitken Delta Cuadrado
- Método de Steffensen
- Método de Newton–Raphson Modificado
- Interpolación de Lagrange

================================================================
DESCRIPCION DE LA ESTRUCTURA DEL PROYECTO
================================================================

------------------------------------------------------------
ARCHIVO PRINCIPAL
------------------------------------------------------------

app.py
Archivo de entrada del sistema.
Inicializa la aplicación y lanza la ventana principal de la interfaz gráfica.
No contiene lógica matemática ni lógica de negocio.

------------------------------------------------------------
CARPETA core
------------------------------------------------------------

Contiene utilidades generales reutilizadas por todo el sistema.
Aquí no se implementan métodos numéricos ni interfaz gráfica.

constants.py
Define constantes globales del proyecto, como símbolos matemáticos y configuraciones comunes.

models.py
Define estructuras de datos estándar para almacenar resultados de los métodos numéricos, como tablas de iteraciones y valores finales.

parsing.py
Maneja el parseo seguro de expresiones matemáticas ingresadas por el usuario.
Permite expresiones como 2x, x^2, sin(x), etc.

validation.py
Contiene validaciones generales para entradas del usuario:
- Intervalos válidos
- Tolerancias correctas
- Número de iteraciones

safe_eval.py
Evalúa funciones matemáticas de forma segura.
Evita errores por valores no definidos, NaN o infinito.

intervals.py
Detecta subintervalos con cambio de signo para identificar posibles raíces.
Se utiliza para la búsqueda de múltiples soluciones.

------------------------------------------------------------
CARPETA methods
------------------------------------------------------------

Implementa la lógica matemática de cada método numérico.
Cada archivo contiene exclusivamente el algoritmo del método correspondiente.
No contiene código de interfaz gráfica.

bisection.py
Implementación del método de Bisección.

newton.py
Implementación del método de Newton–Raphson.

secant.py
Implementación del método de la Secante.

secant_modified.py
Implementación del método de la Secante Modificada.

fixed_point.py
Implementación del método de Punto Fijo.

aitken.py
Implementación del método de Aitken Delta Cuadrado.

steffensen.py
Implementación del método de Steffensen.

newton_modified.py
Implementación del método de Newton–Raphson Modificado.

lagrange.py
Implementación de la interpolación polinómica de Lagrange.

------------------------------------------------------------
CARPETA services
------------------------------------------------------------

Capa intermedia entre la interfaz gráfica y los métodos numéricos.

solver_service.py
Servicio principal de resolución.
Coordina:
- Selección del método
- Detección de intervalos
- Resolución de una o múltiples raíces
- Normalización de resultados

export_service.py
Maneja la exportación de resultados:
- Tablas de iteraciones en CSV
- Gráficas en formato PNG

------------------------------------------------------------
CARPETA ui
------------------------------------------------------------

Contiene la interfaz gráfica desarrollada con Tkinter.

main_window.py
Define la ventana principal de la aplicación.
Incluye formularios, selección de métodos, tablas de resultados y gráficas.
No contiene lógica matemática.

================================================================
NOTAS IMPORTANTES
================================================================

- La detección de múltiples raíces se basa en cambios de signo; raíces de multiplicidad par pueden no detectarse automáticamente.
- Algunos métodos requieren una elección adecuada de la función g(x) para garantizar convergencia.
- Si un método no converge, se recomienda probar otro método o modificar el intervalo inicial.



