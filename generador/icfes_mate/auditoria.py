"""Auditoría automática de las plantillas.

Cada plantilla se genera miles de veces y cada pregunta se revisa con un cálculo
INDEPENDIENTE del que hizo la plantilla (otra forma de llegar al mismo resultado).
Si una sola pregunta falla, la plantilla no se usa.

Uso: python -m icfes_mate.auditoria [repeticiones]
"""
from __future__ import annotations

import math
import random
import re
import sys
import tempfile
from collections import Counter
from fractions import Fraction
from pathlib import Path

from .modelo import LETRAS, num, pesos
from .base import COMPROBAR_EXTRA, VARIANTES
from .plantillas import PLANTILLAS, generar


def _a_numero(texto: str) -> float | None:
    """'$1.234.500' -> 1234500 ; '33,3 %' -> 33.3 ; '2/3' -> 0.666 ; '16 m' -> 16"""
    t = texto.replace("$", "").replace("%", "").replace("m²", "").replace(" m", "").strip().rstrip(".")
    signo = -1 if t.startswith("disminuyó") else 1
    t = re.sub(r"^(aumentó|disminuyó) un ", "", t)
    if re.fullmatch(r"\d+/\d+", t):
        a, b = t.split("/")
        return int(a) / int(b)
    t = t.replace(".", "").replace(",", ".")
    try:
        return signo * float(t)
    except ValueError:
        return None


def _correcta(p):
    return next(o for o in p.opciones if o.correcta)


def _numeros(texto):
    return [float(x.replace(".", "").replace(",", ".")) for x in re.findall(r"\d[\d.]*(?:,\d+)?", texto)]


# ---------------------------------------------------------------- comprobaciones independientes
def chk_mediana(p):
    v = p.datos["v"]
    s = sorted(v)
    esperado = (s[len(s) // 2 - 1] + s[len(s) // 2]) / 2 if len(s) % 2 == 0 else s[len(s) // 2]
    return float(_correcta(p).texto) == esperado


def chk_barras(p):
    v, i, j = p.datos["v"], p.datos["i"], p.datos["j"]
    cambio = (v[j] - v[i]) / v[i] * 100
    t = _correcta(p).texto
    direccion_ok = t.startswith("aumentó") == (cambio > 0)
    return direccion_ok and math.isclose(_a_numero(t), cambio, abs_tol=0.05)


def chk_probabilidad(p):
    a = p.datos["a"]
    return math.isclose(_a_numero(_correcta(p).texto), a[0] / (a[0] + a[1]))


def chk_promedios(p):
    g1, g2, c = p.datos["g1"], p.datos["g2"], p.datos["c"]
    mejor = c[0] if sum(g1) > sum(g2) else c[1]
    rango = {c[0]: max(g1) - min(g1), c[1]: max(g2) - min(g2)}
    otro = c[1] if mejor == c[0] else c[0]
    t = _correcta(p).texto
    afirma_menos = "menos dispersas" in t
    return t.startswith(f"El curso {mejor} tuvo mejor promedio") and afirma_menos == (rango[mejor] < rango[otro])


def chk_tabla_grafica(p):
    letra = _correcta(p).texto[-1]
    return p.datos["o"][LETRAS.index(letra)] == 0  # la serie 0 es la que copia la tabla


def chk_comb(p):
    n, k = p.datos["n"], p.datos["k"]
    return _a_numero(_correcta(p).texto) == math.factorial(n) / (math.factorial(k) * math.factorial(n - k))


def chk_desc(p):
    precio, (d1, d2) = p.datos["p"], p.datos["d"]
    return math.isclose(_a_numero(_correcta(p).texto), precio * (1 - d1 / 100) * (1 - d2 / 100))


def chk_tarifa(p):
    f, k, km = p.datos["f"], p.datos["k"], p.datos["km"]
    # independiente: recta por los puntos (2, y2) y (8, y8) del gráfico
    y2, y8 = f + 2 * k, f + 8 * k
    m = (y8 - y2) / 6
    costo = y2 + m * (km - 2)
    if p.datos.get("m", "costo") == "costo":
        return math.isclose(_a_numero(_correcta(p).texto), costo)
    return math.isclose(_a_numero(_correcta(p).texto.replace(" km", "")), 2 + (costo - y2) / m)


def chk_inversa(p):
    d = p.datos
    trabajo = d["t1"] * d["d1"]
    if d.get("m", "dias") == "dias":
        return math.isclose(_a_numero(_correcta(p).texto), trabajo / d["t2"])
    return math.isclose(_a_numero(_correcta(p).texto), trabajo / (trabajo / d["t2"]))


def chk_validar_pct(p):
    a, s = p.datos["a"], p.datos["s"]
    nuevo = a * (100 + s) / 100
    return pesos(nuevo) in p.enunciado and pesos(a) in _correcta(p).texto and _correcta(p).texto.startswith("No")


def chk_pitagoras(p):
    largo, base = _numeros(p.enunciado)[:2]
    return math.isclose(_a_numero(_correcta(p).texto), math.sqrt(largo ** 2 - base ** 2), abs_tol=0.01)


def chk_area(p):
    largo, ancho = p.datos["l"], p.datos["a"]
    return largo > ancho and math.isclose(_a_numero(_correcta(p).texto), largo * ancho + 3.14 * (ancho / 2) ** 2 / 2, abs_tol=0.051)


def chk_sombras(p):
    d = p.datos
    return math.isclose(_a_numero(_correcta(p).texto), d["se"] * Fraction(d["p"], d["sp"]))


def chk_volumen(p):
    d = p.datos
    v1, v2 = 3.14 * d["r"] ** 2 * d["hc"], d["l"] ** 2 * d["hb"]
    afirmado = "1" if "tanque 1 guarda" in p.pregunta else "2"
    real = "1" if v1 > v2 else "2"
    return _correcta(p).texto.startswith("Sí") == (afirmado == real) and num(max(v1, v2)) in _correcta(p).texto


def chk_precios(p):
    d = p.datos
    aumentos = [b - a for a, b in zip(d["p1"], d["p2"])]
    return _correcta(p).texto == d["c"][aumentos.index(max(aumentos))] and aumentos.count(max(aumentos)) == 1


def chk_lineas(p):
    t = p.datos["t"]
    horas = [6, 8, 10, 12, 14, 16]
    saltos = [t[k + 1] - t[k] for k in range(5)]
    k = saltos.index(max(saltos))
    # cada justificación de distractor debe reportar el cambio real de su tramo
    for o in p.opciones:
        h1 = int(re.search(r"las (\d+):00 y", o.texto).group(1))
        q = horas.index(h1)
        if not o.correcta and f"{saltos[q]:+d} °C" not in o.justificacion:
            return False
    return _correcta(p).texto == f"Entre las {horas[k]}:00 y las {horas[k + 1]}:00" and saltos.count(max(saltos)) == 1


def chk_torta(p):
    d = p.datos
    c = [d["t"] * x / 100 for x in d["p"]]
    e = c[d["i"]] if d.get("m", "cantidad") == "cantidad" else c[d["i"]] - c[d["j"]]
    return _a_numero(_correcta(p).texto) == e and sum(d["p"]) == 100


def chk_bolsas(p):
    (ra, aa), (rb, ab) = p.datos["a"], p.datos["b"]
    mejor = "A" if ra / (ra + aa) > rb / (rb + ab) else "B"
    tot = {"A": ra + aa, "B": rb + ab}
    for o in p.opciones:  # las afirmaciones sobre totales deben ser ciertas en sí mismas (solo la conclusión es falsa)
        m = re.search(r"bolsa (A|B) tiene (más|menos) balotas en total", o.texto)
        if m:
            otra = "B" if m.group(1) == "A" else "A"
            if (tot[m.group(1)] > tot[otra]) != (m.group(2) == "más"):
                return False
    t = _correcta(p).texto
    pa_txt, pb_txt = f"{ra}/{ra + aa}", f"{rb}/{rb + ab}"
    mas_rojas = "A" if ra > rb else "B"
    return mejor != mas_rojas and t.startswith("No") and f"bolsa A la probabilidad es {pa_txt} " in t and t.endswith(f"bolsa B es {pb_txt}.")


def chk_ecuacion(p):
    d = p.datos
    return f"x = {d['x']}" in _correcta(p).texto and d["a"] * d["x"] + d["b"] == int(re.search(r"= (\d+) así", p.enunciado).group(1))


def chk_media_nueva(p):
    v, x = p.datos["v"], p.datos["x"]
    nueva = Fraction(sum(v) + x, len(v) + 1)
    return f"es {num(int(nueva))}," in _correcta(p).texto and nueva.denominator == 1

def chk_escala(p):
    d = p.datos
    return math.isclose(_a_numero(_correcta(p).texto), d["l"] * d["e"] / 100)


def chk_coordenadas(p):
    x, y = p.datos["x"], p.datos["y"]
    if p.datos.get("m", "coordenadas") == "lugar":
        en = [q for q in p.datos["puntos"] if q[:2] == [x, y]]
        return len(en) == 1 and _correcta(p).texto == en[0][2]
    lugar = re.search(r"«(.+)»", p.pregunta).group(1)
    en_figura = [q for q in p.datos["puntos"] if q[2] == lugar]
    t = _correcta(p).texto.replace("−", "-")
    return len(en_figura) == 1 and en_figura[0][:2] == [x, y] and t == f"({x}, {y})"


def chk_expresion(p):
    filas = p.tabla
    xs = [int(v) for v in filas[0][1:]]
    ys = [int(v.replace(".", "")) for v in filas[1][1:]]
    for o in p.opciones:  # solo la correcta debe cumplir todos los datos de la tabla
        m = re.fullmatch(r"y = (\d*)x(?: \+ (\d+))?", o.texto)
        a, b = int(m.group(1) or 1), int(m.group(2) or 0)
        cumple = all(a * x + b == y for x, y in zip(xs, ys))
        if cumple != o.correcta:
            return False
    return True


def chk_escala_area(p):
    d = p.datos
    nueva = d["k"] * d["a"] * d["k"] * d["b"]
    return (_correcta(p).texto.startswith("No") and f"a {num(nueva)} m²" in _correcta(p).texto
            and _correcta(p).texto.endswith(f"por {d['k'] ** 2}."))


def chk_planes(p):
    d = p.datos
    n = d["n"]
    a, b = d["fa"] + d["ca"] * n, d["fb"] + d["cb"] * n
    # plan A más barato con 1 clase, más caro con n clases: la afirmación "siempre" es falsa
    return (d["fa"] + d["ca"] < d["fb"] + d["cb"] and a > b and _correcta(p).texto.startswith("No")
            and pesos(a) in _correcta(p).texto and pesos(b) in _correcta(p).texto)


def chk_boletas(p):
    d = p.datos
    total = int(re.search(r"vendieron ([\d.]+) (?:boletas|almuerzos)", p.enunciado).group(1).replace(".", ""))
    recaudo = int(re.search(r"recogieron \$([\d.]+)", p.enunciado).group(1).replace(".", ""))
    caros = Fraction(recaudo - total * d["pn"], d["pa"] - d["pn"])  # despeje independiente
    e = caros if d.get("k", "caro") == "caro" else total - caros
    return caros.denominator == 1 and _a_numero(_correcta(p).texto) == e
def _valor_raiz(t):
    """'2√3/3 m' -> 1,1547 ; '√3 m' -> 1,732 ; '4 m' -> 4"""
    t = t.replace(" m", "").strip()
    m = re.fullmatch(r"(\d*)√3(?:/(\d+))?", t)
    if m:
        return int(m.group(1) or 1) * math.sqrt(3) / int(m.group(2) or 1)
    return _a_numero(t)


def chk_negativos(p):
    d = p.datos
    val = {n: -(d["e"] + int(x) / 10 ** len(x)) for n, x in zip(d["n"], d["d"])}
    return _correcta(p).texto == ", ".join(sorted(d["n"], key=lambda n: val[n]))


def chk_venn(p):
    a, ab, b, n = p.datos["r"]
    e = {"en_a": a + ab, "solo_a": a, "exactamente_una": a + b, "al_menos_una": a + ab + b}[p.datos.get("q", "en_a")]
    return _a_numero(_correcta(p).texto) == e and str(a + ab + b + n) in p.enunciado


def chk_trig(p):
    h, a = p.datos["h"], p.datos["a"]
    real = h * math.cos(math.radians(a))
    otros = [_valor_raiz(o.texto) for o in p.opciones if not o.correcta]
    return math.isclose(_valor_raiz(_correcta(p).texto), real) and all(not math.isclose(v, real) for v in otros)


def chk_traslacion(p):
    x, y = p.datos["v"][1]
    return _correcta(p).texto.replace("−", "-") == f"({x + p.datos['h']}, {y + p.datos['k']})"


def chk_mediana_ext(p):
    t = p.datos["t"]
    s = sorted(t[1:-1])
    return (_correcta(p).texto.startswith("La mediana es igual") and s[2] == sorted(t)[3]
            and Fraction(sum(t), 7) != Fraction(sum(s), 5))


def chk_pct_grafica(p):
    d = p.datos
    letra = _correcta(p).texto[-1]
    serie = d["s"][d["o"][LETRAS.index(letra)]]
    return sum(d["p"]) == 100 and serie == [d["n"] * x / 100 for x in d["p"]] and sum(serie) == d["n"]


def chk_multiplicativo(p):
    d = p.datos
    return _a_numero(_correcta(p).texto) == d["a"] * d["b"] * d["c"]


COMPROBAR = {
    "mediana_datos_desordenados": chk_mediana, "lectura_grafica_barras": chk_barras,
    "probabilidad_tabla_doble": chk_probabilidad, "argumentar_promedios": chk_promedios,
    "tabla_a_grafica": chk_tabla_grafica, "conteo_combinaciones": chk_comb,
    "descuentos_sucesivos": chk_desc, "funcion_lineal_tarifa": chk_tarifa,
    "proporcionalidad_inversa": chk_inversa, "validar_procedimiento_porcentaje": chk_validar_pct,
    "pitagoras_escalera": chk_pitagoras, "area_figura_compuesta": chk_area,
    "semejanza_sombras": chk_sombras, "argumentar_volumenes": chk_volumen,
    "tabla_precios_ciudades": chk_precios, "grafica_lineas_mayor_aumento": chk_lineas,
    "torta_a_cantidad": chk_torta, "argumentar_probabilidad_bolsas": chk_bolsas,
    "validar_ecuacion": chk_ecuacion, "argumentar_media_nuevo_dato": chk_media_nueva,
    "escala_plano": chk_escala, "coordenadas_plano": chk_coordenadas, "tabla_a_expresion": chk_expresion,
    "argumentar_escala_area": chk_escala_area, "argumentar_planes": chk_planes, "sistema_boletas": chk_boletas,
    "ordenar_negativos": chk_negativos, "venn_transporte": chk_venn, "trigonometria_rampa": chk_trig,
    "traslacion_plano": chk_traslacion, "mediana_sin_extremos": chk_mediana_ext,
    "porcentaje_a_grafica": chk_pct_grafica, "principio_multiplicativo": chk_multiplicativo,
}


_UNIDAD = re.compile(r"(?:\s(%|m²|m³|cm²|cm³|dm³|km/h|m/s|km|cm|mm|m|kg|g|litros|días|horas|minutos|segundos|años|dólares|gramos|bultos|cubos|baldosas|piezas|tapetes|cuadras|unidades|hectáreas|°C|°|personas|estudiantes))\.?$")
_MALA_REDACCION = [r"\bel salsa\b", r"\bsi nada\b", r"\bunos? \w+s cuesta\b", r"\bunas \w+ cuesta\b", r"\bla \w+o cuesta\b",
                   r"registrada en su casa", r"\b(\w+) \1\b"]


def _pistas(p):
    """Defectos que delatan la respuesta sin hacer cuentas, o que suenan mal."""
    errores = []
    ops = [o.texto for o in p.opciones]
    ok = _correcta(p).texto
    otras = [o.texto for o in p.opciones if not o.correcta]
    # 1. unidades: si una opción trae unidad, todas deben traer la misma
    unidades = [(_UNIDAD.search(t).group(1) if _UNIDAD.search(t) else None) for t in ops]
    numericas = [_a_numero(t) is not None for t in ops]
    if all(numericas) and len(set(unidades)) > 1:
        errores.append(f"unidades distintas entre opciones: {ops}")
    # 2. en opciones que son frases, la correcta no puede ser claramente la más larga ni la única con números
    if min(len(t) for t in ops) >= 25:
        if len(ok) > 1.25 * max(len(t) for t in otras):
            errores.append("la opción correcta es mucho más larga que las demás")
        if re.search(r"\d", ok) and sum(bool(re.search(r"\d", t)) for t in otras) < 2:
            errores.append("la opción correcta es de las pocas con números")
    # 3. redacción
    textos = [p.enunciado, p.pregunta] + ops
    for patron in _MALA_REDACCION:
        if any(re.search(patron, t, re.I) for t in textos):
            errores.append(f"redacción: {patron}")
    return errores


COMPROBAR.update(COMPROBAR_EXTRA)


def chk_general(p):
    """Reglas para todas las preguntas."""
    errores = []
    try:
        p.validar()
    except AssertionError as e:
        errores.append(str(e))
    textos = [p.enunciado, p.pregunta] + [o.texto for o in p.opciones] + [o.justificacion for o in p.opciones]
    if any(re.search(r"[{}]|\bNone\b|\bnan\b|\binf\b", t) for t in textos):
        errores.append("texto con restos de código")
    if any(re.search(r"(?<![\d,.])1x\b|[+−-] 0\b(?![,.])|\b1√", t) for t in textos):
        errores.append("expresión mal escrita (1x, + 0 o 1√)")
    vals = [_a_numero(o.texto) for o in p.opciones]
    if all(v is not None for v in vals):
        if len({round(v, 6) for v in vals}) < 4:
            errores.append(f"dos opciones con el mismo valor: {[o.texto for o in p.opciones]}")
        if any(v == 0 for v in vals):
            errores.append("opción con valor no positivo")
    errores += _pistas(p)
    if not _correcta(p).justificacion.startswith("Correcta"):
        errores.append("la justificación de la correcta no lo dice")
    return errores


def auditar(repeticiones=2000, semilla=2026, dibujar=25):
    resultados = {}
    tmp = Path(tempfile.mkdtemp())
    for nombre in PLANTILLAS:
        rng = random.Random(semilla)
        fallos, huellas, letras = [], set(), Counter()
        for k in range(repeticiones):
            try:
                # se recorren todas las situaciones de la plantilla, una tras otra
                p = generar(nombre, rng, variante=k % VARIANTES[nombre] if nombre in VARIANTES else None)
            except Exception as e:  # noqa: BLE001 - una plantilla que revienta también es un fallo
                fallos.append(f"excepción: {e!r}")
                continue
            errs = chk_general(p)
            if not COMPROBAR[nombre](p):
                errs.append("la respuesta marcada no coincide con el cálculo independiente")
            if k < dibujar and p.figura:
                try:
                    p.figura(tmp / f"{nombre}_{k}.png")
                except Exception as e:  # noqa: BLE001
                    errs.append(f"figura: {e!r}")
            if errs:
                fallos.append((errs, p.resumen()))
            huellas.add(p.huella)
            letras[p.letra_correcta] += 1
        resultados[nombre] = {"generadas": repeticiones, "fallos": len(fallos), "distintas": len(huellas),
                              "letras": dict(sorted(letras.items())), "ejemplo_fallo": fallos[:1]}
    return resultados


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    res = auditar(n)
    ok = True
    for nombre, r in res.items():
        estado = "OK " if r["fallos"] == 0 else "FALLA"
        ok &= r["fallos"] == 0
        print(f"{estado} {nombre:36s} fallos={r['fallos']:4d}  variantes distintas={r['distintas']:5d}  letras={r['letras']}")
        if r["fallos"]:
            print("      ", r["ejemplo_fallo"])
    sys.exit(0 if ok else 1)
