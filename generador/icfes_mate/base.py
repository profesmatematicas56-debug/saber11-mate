"""Registro de plantillas y utilidades comunes.

Cada plantilla es una función que recibe un generador aleatorio y devuelve una Pregunta.
Una plantilla tiene varias «situaciones» (variantes): historias o preguntas distintas sobre la
misma habilidad. El armador lleva la cuenta de qué situaciones ya salieron para no repetirlas.
"""
from __future__ import annotations

import random
import re
from fractions import Fraction

from .modelo import Opcion, Pregunta, num

PLANTILLAS = {}      # nombre -> función
NIVEL = {}           # nombre -> 1 (directa), 2 (dos pasos) o 3 (varios pasos o argumentación exigente)
VARIANTES = {}       # nombre -> cuántas situaciones tiene (se descubre al generar)
COMPROBAR_EXTRA = {}  # nombre -> comprobación independiente (plantillas de los módulos nuevos)
LETRAS_FIG = "ABCD"
_SIT = {"forzada": None, "n": None, "i": None}


def plantilla(func=None, *, nivel=2):
    """Uso: @plantilla  o  @plantilla(nivel=3)"""
    def registrar(f):
        PLANTILLAS[f.__name__] = f
        NIVEL[f.__name__] = nivel
        return f
    return registrar(func) if func is not None else registrar


def comprueba(nombre):
    def registrar(f):
        COMPROBAR_EXTRA[nombre] = f
        return f
    return registrar


def situacion(rng: random.Random, opciones: list):
    """Elige la situación de la pregunta. Si el armador pidió una en particular, usa esa."""
    n = len(opciones)
    i = _SIT["forzada"] % n if _SIT["forzada"] is not None else rng.randrange(n)
    _SIT["n"], _SIT["i"] = n, i
    return opciones[i]


def generar(nombre: str, rng: random.Random, variante: int | None = None) -> Pregunta:
    for _ in range(400):  # si un sorteo no da distractores distintos, se sortea de nuevo
        _SIT.update(forzada=variante, n=None, i=None)
        try:
            p = PLANTILLAS[nombre](rng)
            break
        except ValueError:
            continue
    else:
        raise RuntimeError(f"{nombre}: no se logró generar una pregunta válida")
    VARIANTES[nombre] = _SIT["n"] or 1
    p.variante = _SIT["i"] or 0
    if not getattr(p, "fijas", False):
        p.barajar(rng)
    p.validar()
    return p


# ---------------------------------------------------------------- utilidades de las plantillas
def numf(x) -> str:
    """Fracción o decimal mostrado sin redondeos engañosos: entero, o con 1-2 decimales exactos."""
    x = Fraction(x)
    if x.denominator == 1:
        return num(int(x))
    for d in (1, 2):
        if (x * 10 ** d).denominator == 1:
            return num(float(x), d)
    return num(float(x), 2)


def elegir_distractores(correcta, candidatos, formato=None):
    """Toma los 3 primeros candidatos (valor, justificación) con valores distintos entre sí y de la correcta."""
    formato = formato or num
    vistos, salida = {correcta}, []
    for valor, just in candidatos:
        if valor not in vistos and valor > 0:
            vistos.add(valor)
            salida.append(Opcion(formato(valor), just))
        if len(salida) == 3:
            return salida
    raise ValueError("no hay suficientes distractores distintos")


def distintos(*vals):
    return len(set(vals)) == len(vals)


def fr(f) -> str:
    f = Fraction(f)
    return f"{f.numerator}/{f.denominator}"


def correcta(p):
    return next(o for o in p.opciones if o.correcta)


def a_numero(texto: str):
    """'$1.234.500' -> 1234500 ; '33,3 %' -> 33.3 ; '2/3' -> 0.666 ; '16 m' -> 16 ; '4,5 litros' -> 4.5"""
    t = texto.replace("$", "").replace("−", "-").strip().rstrip(".")
    t = re.sub(r"\s*(%|m²|m³|cm²|cm³|dm³|km/h|m/s|km|cm|mm|m|kg|g|litros|L|días|horas|minutos|segundos|años|dólares|gramos|bultos|cubos|baldosas|piezas|tapetes|cuadras|unidades|hectáreas|°C|°)$", "", t)
    if re.fullmatch(r"-?\d+/\d+", t):
        a, b = t.split("/")
        return int(a) / int(b)
    t = t.replace(".", "").replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


CIUDADES = ["Pasto", "Popayán", "Neiva", "Tunja", "Montería", "Ibagué", "Sincelejo", "Florencia",
            "Armenia", "Riohacha", "Yopal", "Quibdó", "Villavicencio", "Valledupar", "Manizales"]
NOMBRES = ["Camila", "Andrés", "Valentina", "Julián", "Daniela", "Santiago", "Mariana", "Felipe",
           "Laura", "Mateo", "Sara", "Juan Esteban", "Luisa", "Kevin", "Natalia", "Brayan"]
