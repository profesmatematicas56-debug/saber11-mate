"""Plantillas nuevas de Argumentación (validar razonamientos y procedimientos).

Cada una plantea el razonamiento de alguien y pide juzgarlo. Las opciones incorrectas salen de
errores típicos documentados (falacia del jugador, sumar probabilidades, regla de tres directa
en casos inversos, no convertir unidades, confundir cantidad con proporción, etc.).
Cada plantilla trae su comprobación independiente (@comprueba).
"""
from __future__ import annotations

import random
from fractions import Fraction

from .base import NOMBRES, comprueba, correcta, fr, numf, plantilla, situacion
from .modelo import Opcion, Pregunta, num

EST, ALG, GEO = "Estadística", "Álgebra y cálculo", "Geometría"


def _q(nombre, evid, enunciado, pregunta, opciones, datos, contenido, contexto="Comunitario o social", generico=False):
    return Pregunta(plantilla=nombre, competencia="AR", evidencia=evid, contenido=contenido, generico=generico,
                    contexto=contexto, enunciado=enunciado, pregunta=pregunta, opciones=opciones, figura=None,
                    tabla=None, datos=datos)


def _dec(x) -> str:
    """Decimal exacto hasta 3 cifras (0,075 y no 0,07); si no es exacto, error para volver a sortear."""
    x = Fraction(x)
    for d in range(4):
        if (x * 10 ** d).denominator == 1:
            return num(x, d)
    raise ValueError("decimal no exacto")


def _fr(x) -> str:
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else fr(x)


def _ok(texto, just):
    return Opcion(texto, "Correcta. " + just, True)


# ------------------------------------------------------------------ 1. falacia del jugador
_FJ = {"moneda": Fraction(1, 2), "dado": Fraction(1, 6), "ruleta": Fraction(1, 5)}


@plantilla(nivel=2)
def falacia_jugador(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["moneda", "dado", "ruleta", "bolsa"])
    nombre = rng.choice(NOMBRES)
    if sit == "moneda":
        k = rng.randint(4, 7)
        p = _FJ[sit]
        enun = (f"{nombre} lanzó una moneda normal {k} veces y en todas salió cara. Afirma que en el siguiente "
                "lanzamiento es más probable que salga sello, porque «ya le toca».")
        intento, evento = "lanzamiento", "sello"
    elif sit == "dado":
        k = rng.randint(8, 15)
        p = _FJ[sit]
        enun = (f"En los últimos {k} lanzamientos de un dado normal no ha salido el 6. {nombre} afirma que en el "
                "próximo lanzamiento es más probable que salga 6, porque «ya le toca».")
        intento, evento = "lanzamiento", "el 6"
    elif sit == "ruleta":
        k = rng.randint(6, 12)
        p = _FJ[sit]
        enun = (f"Una ruleta tiene 5 sectores iguales, uno de ellos azul. En las últimas {k} vueltas no ha salido el "
                f"azul. {nombre} afirma que en la próxima vuelta es más probable que salga azul.")
        intento, evento = "giro", "el azul"
    else:
        r, b = rng.choice([(3, 2), (4, 1), (5, 3), (3, 1), (5, 2)])
        k = rng.randint(4, 6)
        p = Fraction(b, r + b)
        enun = (f"Una bolsa tiene {r} bolas rojas y {b} azules. Se saca una bola, se anota su color y se devuelve a la "
                f"bolsa. Salió roja {k} veces seguidas. {nombre} afirma que en la próxima extracción es más "
                "probable que salga azul.")
        intento, evento = "extracción", "azul"
    sube = Fraction(k, k + 1)
    if len({p, sube, p / 2}) < 3:
        raise ValueError
    ops = [
        _ok(f"No, porque cada {intento} es independiente: la probabilidad sigue siendo {fr(p)}.",
            f"Lo que salió antes no cambia las condiciones: la probabilidad de {evento} sigue siendo {fr(p)}. "
            "Creer que «ya le toca» es la llamada falacia del jugador."),
        Opcion(f"Sí, porque tras {k} intentos sin {evento} el azar se compensa: sube a {fr(sube)}.",
               "El azar no tiene memoria: los resultados anteriores no se compensan."),
        Opcion(f"No, porque lo más probable es que se repita lo de antes: baja a {fr(p / 2)}.",
               "Tampoco se vuelve menos probable; cada intento tiene la misma probabilidad."),
        Opcion(f"No, porque si no salió en {k} intentos ya no saldrá: la probabilidad es 0.",
               f"{evento[0].upper() + evento[1:]} sigue siendo posible; su probabilidad no es 0."),
    ]
    return _q("falacia_jugador", "AR1", enun, f"¿Es correcta la afirmación de {nombre}?", ops,
              {"s": sit, "k": k, "p": str(p)}, EST, contexto="Matemático o científico")


@comprueba("falacia_jugador")
def _c_fj(p):
    pr = _FJ.get(p.datos["s"]) or Fraction(p.datos["p"])
    t = correcta(p).texto
    return t.startswith("No") and "independiente" in t and t.endswith(f"sigue siendo {fr(pr)}.")


# ------------------------------------------------------------------ 2. ¿importa el orden al contar?
_ORDEN = {"comite": True, "podio": True, "representantes": False, "helado": False}


@plantilla(nivel=3)
def orden_importa_conteo(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["comite", "representantes", "podio", "helado"])
    n = rng.randint(5, 12)
    enun = {
        "comite": f"De los {n} integrantes del consejo estudiantil se va a elegir un presidente y un tesorero. "
                  "Una misma persona no puede tener los dos cargos.",
        "representantes": f"De los {n} integrantes del consejo estudiantil se van a elegir dos representantes "
                          "para una reunión. Los dos tendrán exactamente la misma función.",
        "podio": f"En una carrera participan {n} atletas y se premia el primer y el segundo puesto. "
                 "No hay empates.",
        "helado": f"Una heladería ofrece {n} sabores. Una copa lleva dos bolas de sabores distintos, y da igual "
                  "cuál se sirve primero.",
    }[sit]
    orden = _ORDEN[sit]
    P = n * (n - 1)
    ops = [
        (P, f"{P} formas: {n} opciones para la primera elección por {n - 1} para la segunda.",
         "Sirve cuando el orden importa (cargos o puestos distintos)." if orden else
         "Cuenta cada pareja dos veces, como si el orden importara, y aquí no importa."),
        (P // 2, f"{P // 2} formas: {n} por {n - 1}, entre 2, pues cada pareja sale dos veces.",
         "Sirve cuando el orden no importa." if not orden else
         "Divide entre 2, pero aquí el orden sí importa: no es lo mismo quedar primero que segundo."),
        (n * n, f"{n * n} formas: {n} opciones para la primera elección y {n} para la segunda.",
         "Permite elegir dos veces lo mismo, y eso no se puede."),
        (2 * n - 1, f"{2 * n - 1} formas: {n} opciones para la primera elección más {n - 1} para la segunda.",
         "Las opciones de cada elección se multiplican, no se suman."),
    ]
    ok = P if orden else P // 2
    opciones = [(_ok(t, j) if v == ok else Opcion(t, j)) for v, t, j in ops]
    return _q("orden_importa_conteo", "AR2", enun + " Cuatro estudiantes explicaron cómo contar las formas de hacer la elección.",
              "¿Cuál explicación es correcta?", opciones, {"s": sit, "n": n}, EST, contexto="Comunitario o social")


@comprueba("orden_importa_conteo")
def _c_oi(p):
    n = p.datos["n"]
    from math import comb, perm
    ok = perm(n, 2) if _ORDEN[p.datos["s"]] else comb(n, 2)
    return correcta(p).texto.startswith(f"{ok} formas")


# ------------------------------------------------------------------ 3. regla de tres directa en un caso inverso
_INV = {
    "obreros": ("{a} obreros construyen un muro en {b} días, trabajando al mismo ritmo.", "obreros", "días", "el número de obreros"),
    "llaves": ("{a} llaves iguales llenan un tanque en {b} horas.", "llaves", "horas", "el número de llaves"),
    "maquinas": ("{a} máquinas iguales empacan un pedido en {b} horas.", "máquinas", "horas", "el número de máquinas"),
    "gallinas": ("Un bulto de concentrado alcanza para alimentar {a} gallinas durante {b} días.", "gallinas", "días", "el número de gallinas"),
}


@plantilla(nivel=2)
def regla_tres_inversa(rng: random.Random) -> Pregunta:
    sit = situacion(rng, list(_INV))
    texto, cosa, unidad, que = _INV[sit]
    a, c = rng.sample(range(2, 13) if sit != "gallinas" else range(10, 61, 5), 2)
    b = rng.randint(4, 30)
    inv, dire = Fraction(a * b, c), Fraction(b * c, a)
    suma = b + (a - c)
    if inv.denominator != 1 or dire.denominator != 1 or min(inv, dire) < 2 or a == b or inv == b or suma <= 0 or len({inv, dire, suma, b}) < 4:
        raise ValueError
    nombre = rng.choice(NOMBRES)
    cuantas = "cuántos días" if unidad == "días" else "cuántas horas"
    enun = texto.format(a=a, b=b) + f" {nombre} quiere saber {cuantas} se tardaría con {c} {cosa}"
    if sit == "gallinas":
        enun = texto.format(a=a, b=b) + f" {nombre} quiere saber para cuántos días alcanzaría con {c} gallinas"
    enun += f" y usó una regla de tres directa: {b} × {c} ÷ {a} = {dire} {unidad}."
    signo = "+" if a > c else "−"
    ops = [
        _ok(f"No, porque es una proporción inversa: {a} × {b} ÷ {c} = {inv} {unidad}.",
            f"Al aumentar {que} el tiempo disminuye en la misma proporción: el producto {a} × {b} se mantiene."),
        Opcion(f"Sí, porque es una proporción directa: {b} × {c} ÷ {a} = {dire} {unidad}.",
               f"Aquí al aumentar {que} el tiempo disminuye; una regla de tres directa no sirve."),
        Opcion(f"No, porque hay que ajustar la diferencia: {b} {signo} {abs(a - c)} = {suma} {unidad}.",
               "Sumar o restar la diferencia no respeta la proporción entre las cantidades."),
        Opcion(f"No, porque {que} no cambia el tiempo: siguen siendo {b} {unidad}.",
               f"Sí lo cambia: con otro valor de {que} el tiempo es distinto."),
    ]
    return _q("regla_tres_inversa", "AR3", enun, f"¿Es correcto el procedimiento de {nombre}?", ops,
              {"s": sit, "a": a, "b": b, "c": c}, ALG, contexto="Laboral u ocupacional")


@comprueba("regla_tres_inversa")
def _c_rti(p):
    d = p.datos
    t = correcta(p).texto
    return t.startswith("No") and t.endswith(f"= {num(Fraction(d['a'] * d['b'], d['c']))} {_INV[d['s']][2]}.")


# ------------------------------------------------------------------ 4. operar medidas sin convertir unidades
@plantilla(nivel=2)
def unidades_sin_convertir(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["longitud", "area", "perimetro", "volumen"])
    nombre = rng.choice(NOMBRES)
    if sit == "longitud":
        a, b = rng.randint(2, 6), rng.choice([35, 40, 45, 60, 75, 80])
        mal, factor = a + b, 100
        val = lambda f: Fraction(a) + Fraction(b, f)  # noqa: E731
        enun = (f"Para hacer un marco, {nombre} une una varilla de {a} m con otra de {b} cm y dice que la longitud "
                f"total es {a} + {b} = {mal} m.")
        medida, u, conv = "la longitud total correcta es", "m", lambda f: f"{b} cm son {_dec(Fraction(b, f))} m"
    elif sit == "area":
        a, b = rng.randint(4, 9), rng.choice([250, 300, 320, 350, 400, 450])
        mal = a * b
        val = lambda f: Fraction(a * b, f)  # noqa: E731
        enun = (f"Un salón rectangular mide {a} m de largo y {b} cm de ancho. {nombre} calcula el área así: "
                f"{a} × {b} = {num(mal)} m².")
        medida, u, conv = "el área correcta es", "m²", lambda f: f"{b} cm son {_dec(Fraction(b, f))} m"
    elif sit == "perimetro":
        a, b = rng.choice([60, 70, 80, 90, 120]), rng.randint(2, 4)
        mal = 2 * (a + b)
        val = lambda f: 2 * (a + b * f)  # noqa: E731
        enun = (f"Una mesa rectangular mide {a} cm de ancho y {b} m de largo. {nombre} calcula el perímetro así: "
                f"2 × ({a} + {b}) = {mal} cm.")
        medida, u, conv = "el perímetro correcto es", "cm", lambda f: f"{b} m son {num(b * f)} cm"
    else:
        a, b, c = rng.randint(2, 4), rng.randint(1, 3), rng.choice([40, 50, 60, 80])
        mal = a * b * c
        val = lambda f: Fraction(a * b * c, f)  # noqa: E731
        enun = (f"Un tanque en forma de caja mide {a} m de largo, {b} m de ancho y {c} cm de alto. {nombre} calcula "
                f"el volumen así: {a} × {b} × {c} = {mal} m³.")
        medida, u, conv = "el volumen correcto es", "m³", lambda f: f"{c} cm son {_dec(Fraction(c, f))} m"
    ok = val(100)
    vals = [ok, val(10), val(1000), Fraction(mal)]
    if len(set(vals)) < 4 or any((v * 1000).denominator != 1 for v in vals[:3]):
        raise ValueError
    ops = [
        _ok(f"No, porque {conv(100)}; {medida} {_dec(ok)} {u}.",
            "Antes de operar, todas las medidas deben estar en la misma unidad; 1 m = 100 cm."),
        Opcion(f"No, porque {conv(10)}; {medida} {_dec(val(10))} {u}.",
               "Usa 1 m = 10 cm; en realidad 1 m = 100 cm."),
        Opcion(f"No, porque {conv(1000)}; {medida} {_dec(val(1000))} {u}.",
               "Usa 1 m = 1.000 cm; en realidad 1 m = 100 cm (1.000 es para pasar de m a mm)."),
        Opcion(f"Sí, porque se pueden operar las medidas como están: da {num(mal)} {u}.",
               "Mezcla metros y centímetros sin convertir; el resultado no tiene sentido."),
    ]
    return _q("unidades_sin_convertir", "AR3", enun, f"¿Es correcto el cálculo de {nombre}?", ops,
              {"s": sit, "a": a, "b": b, "c": c if sit == "volumen" else 0}, GEO, contexto="Familiar o personal")


@comprueba("unidades_sin_convertir")
def _c_usc(p):
    d = p.datos
    a, b, c, s = d["a"], d["b"], d["c"], d["s"]
    ok = {"longitud": Fraction(a * 100 + b, 100), "area": Fraction(a * b, 100),
          "perimetro": Fraction(2 * (a + b * 100)), "volumen": Fraction(a * b * c, 100)}[s]
    u = {"longitud": "m", "area": "m²", "perimetro": "cm", "volumen": "m³"}[s]
    x = c if s == "volumen" else b
    conv = f"{b} m son {b * 100} cm" if s == "perimetro" else f"{x} cm son {_dec(Fraction(x, 100))} m"
    t = correcta(p).texto
    return t.startswith("No") and conv in t and t.endswith(f" {_dec(ok)} {u}.")


# ------------------------------------------------------------------ 5. correlación no es causalidad
_CC = {
    "helados": ("En una ciudad costera se registró, mes a mes durante un año, cuántos helados se vendieron y cuántas "
                "personas tuvieron que ser rescatadas en el mar. En los meses con más ventas de helado hubo más rescates.",
                "comer helado causa los accidentes en el mar", "el calor",
                "los rescates son los que hacen vender más helados"),
    "bomberos": ("En los registros de un cuerpo de bomberos, los incendios a los que llegaron más bomberos fueron "
                 "también los que dejaron más daños.",
                 "los bomberos causan los daños", "el tamaño del incendio",
                 "los daños son los que hacen que lleguen más bomberos"),
    "zapatos": ("En una escuela se midió la talla de zapato y la velocidad de lectura de estudiantes de 1.° a 5.°. "
                "Los de talla más grande leen más rápido.",
                "tener el pie grande hace leer más rápido", "la edad",
                "leer más rápido hace crecer los pies"),
    "parqueaderos": ("Al comparar varios municipios, los que tienen más parqueaderos también tienen más robos de "
                     "celulares.",
                     "los parqueaderos causan los robos", "el número de habitantes del municipio",
                     "los robos son los que hacen construir más parqueaderos"),
}


@plantilla(nivel=2)
def correlacion_causa(rng: random.Random) -> Pregunta:
    sit = situacion(rng, list(_CC))
    hecho, concl, tercera, reves = _CC[sit]
    de_t = "del " + tercera[3:] if tercera.startswith("el ") else "de " + tercera
    nombre = rng.choice(NOMBRES)
    ops = [
        _ok(f"No, porque las dos dependen {de_t}; que cambien juntas no prueba la causa.",
            f"Una tercera variable, {tercera}, explica que las dos aumenten a la vez."),
        Opcion("Sí, porque cuando dos cantidades aumentan al mismo tiempo, una es siempre la causa de la otra.",
               "Que dos cantidades cambien juntas (correlación) no demuestra que una cause la otra."),
        Opcion("Sí, porque los datos se tomaron con cuidado y muestran la relación sin ninguna excepción.",
               "Aunque los datos sean exactos, una relación entre dos variables no prueba causalidad."),
        Opcion(f"No, porque la relación es al revés: {reves}.",
               "Invertir la causa comete el mismo error: los datos no muestran qué causa qué."),
    ]
    return _q("correlacion_causa", "AR1", hecho + f" {nombre} concluye que {concl}.",
              f"¿Es válida la conclusión de {nombre}?", ops, {"s": sit}, EST)


@comprueba("correlacion_causa")
def _c_cc(p):
    t = correcta(p).texto
    ter = _CC[p.datos["s"]][2]
    return t.startswith("No") and ter.replace("el ", "", 1) in t and "no prueba" in t


# ------------------------------------------------------------------ 6. sube y baja el mismo porcentaje
_SB = {
    "celular": ("El precio de un celular era {V}. Primero subió el {p} % y después bajó el {p} %.", True, "$"),
    "arriendo": ("El arriendo de un local era {V} al mes. Un año subió el {p} % y al siguiente bajó el {p} %.", True, "$"),
    "cosecha": ("Una finca produjo {V} de café. Al año siguiente la producción bajó el {p} % y luego subió el {p} %.", False, "kg"),
    "suscriptores": ("Un canal de videos tenía {V}. En un mes perdió el {p} % y al mes siguiente ganó el {p} %.", False, "suscriptores"),
}


def _fmt_sb(x, u):
    return f"${num(x)}" if u == "$" else f"{num(x)} {u}"


@plantilla(nivel=2)
def sube_baja_porcentaje(rng: random.Random) -> Pregunta:
    sit = situacion(rng, list(_SB))
    texto, _, u = _SB[sit]
    p = rng.choice([10, 20, 25, 30, 40, 50])
    V = rng.randint(2, 9) * (100_000 if u == "$" else 1_000 if sit == "cosecha" else 10_000)
    pf = Fraction(p, 100)
    fin = V * (1 + pf) * (1 - pf)
    medio = V * (1 + pf) if _SB[sit][1] else V * (1 - pf)
    if fin.denominator != 1 or medio.denominator != 1:
        raise ValueError
    nombre = rng.choice(NOMBRES)
    enun = texto.format(V=_fmt_sb(V, u), p=p) + f" {nombre} afirma que al final quedó igual que al principio."
    ops = [
        _ok(f"No, porque el segundo {p} % se calcula sobre {_fmt_sb(medio, u)}; queda en {_fmt_sb(fin, u)}.",
            f"Después del primer cambio hay {_fmt_sb(medio, u)}, y el {p} % de esa cantidad no es el {p} % inicial."),
        Opcion(f"Sí, porque sube y baja el mismo {p} %; queda en {_fmt_sb(V, u)}.",
               "Los dos porcentajes se calculan sobre cantidades distintas, así que no se cancelan."),
        Opcion(f"No, porque se pierde todo el {p} % del valor inicial; queda en {_fmt_sb(V * (1 - pf), u)}.",
               f"Solo se pierde el {p} % de {p} %, no el {p} % completo."),
        Opcion(f"No, porque el aumento pesa más que la rebaja; queda en {_fmt_sb(V * (1 + pf * pf), u)}.",
               "Al final queda menos que al principio, no más."),
    ]
    return _q("sube_baja_porcentaje", "AR3", enun, f"¿Es correcta la afirmación de {nombre}?", ops,
              {"s": sit, "V": V, "p": p}, ALG, contexto="Familiar o personal" if u == "$" else "Laboral u ocupacional")


@comprueba("sube_baja_porcentaje")
def _c_sb(p):
    d = p.datos
    fin = d["V"] * (100 + d["p"]) * (100 - d["p"]) // 10_000
    return correcta(p).texto.endswith(f"queda en {_fmt_sb(fin, _SB[d['s']][2])}.")


# ------------------------------------------------------------------ 7. desigualdad triangular
_DT = {
    "palitos": ("{n} tiene tres palitos de {a} cm, {b} cm y {c} cm, y quiere formar un triángulo uniéndolos por las puntas.",
                "se puede formar el triángulo"),
    "cerca": ("Para cercar un corral triangular, {n} compró tres tramos de malla de {a} m, {b} m y {c} m, y quiere usar cada tramo completo como un lado.",
              "se puede formar el corral"),
    "pueblos": ("Por carretera recta, del pueblo A al B hay {a} km y del B al C hay {b} km. {n} dice que entre A y C, en línea recta, hay {c} km, y que los tres pueblos no están alineados.",
                "es posible lo que dice"),
    "varillas": ("Un soldador tiene tres varillas de {a} cm, {b} cm y {c} cm para hacer el marco triangular de una ventana, sin cortarlas.",
                 "se puede hacer el marco"),
}


@plantilla(nivel=2)
def desigualdad_triangular(rng: random.Random) -> Pregunta:
    sit = situacion(rng, list(_DT))
    texto, que = _DT[sit]
    a, b = sorted(rng.sample(range(3, 25), 2))
    if rng.random() < 0.5:
        c = rng.randint(b + 1, a + b - 1) if a + b - 1 > b else None
    else:
        c = a + b + rng.choice([0, 1, 2, 3, 5])
    if c is None or c <= b:
        raise ValueError
    posible = a + b > c
    nombre = rng.choice(NOMBRES)
    s = a + b
    ops = [
        (posible, f"Sí, porque {a} + {b} = {s}, que es mayor que {c}, el lado más largo.",
         "Correcta. El lado más largo es menor que la suma de los otros dos, así que los lados alcanzan a cerrarse." if posible
         else "La cuenta está mal planteada: la suma de los dos lados cortos no supera al más largo."),
        (not posible, f"No, porque {a} + {b} = {s}, que no es mayor que {c}, el lado más largo.",
         "Correcta. Si los dos lados cortos suman lo mismo o menos que el largo, no alcanzan a cerrarse." if not posible
         else f"La afirmación es falsa: {s} sí es mayor que {c}."),
        (False, f"Sí, porque {a} + {b} + {c} = {a + b + c}, y basta con que el perímetro sea positivo.",
         "Cualquier perímetro es positivo; lo que importa es que cada lado sea menor que la suma de los otros dos."),
        (False, f"No, porque para formarlo al menos dos de los lados de {a}, {b} y {c} deben ser iguales.",
         "Hay triángulos con los tres lados distintos (escalenos)."),
    ]
    opciones = [Opcion(t, j, bool(v)) for v, t, j in ops]
    pregunta = f"¿Es cierto que {que}?" if sit != "pueblos" else f"¿Es posible lo que dice {nombre}?"
    return _q("desigualdad_triangular", "AR3", texto.format(n=nombre, a=a, b=b, c=c), pregunta, opciones,
              {"a": a, "b": b, "c": c}, GEO, contexto="Laboral u ocupacional" if sit in ("cerca", "varillas") else "Familiar o personal")


@comprueba("desigualdad_triangular")
def _c_dt(p):
    d = p.datos
    lados = sorted([d["a"], d["b"], d["c"]])
    posible = lados[0] + lados[1] > lados[2]
    return correcta(p).texto.startswith(("Sí, porque " if posible else "No, porque ") + f"{lados[0]} + {lados[1]} =")


# ------------------------------------------------------------------ 8. "al menos una vez" no es sumar
@plantilla(nivel=3)
def probabilidad_al_menos_uno(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["dados", "monedas", "lluvia", "tiros"])
    nombre = rng.choice(NOMBRES)
    pc = False
    if sit == "dados":
        p1 = p2 = Fraction(1, 6)
        enun = f"Se lanzan dos dados normales. {nombre} quiere saber la probabilidad de que salga al menos un 6."
    elif sit == "monedas":
        p1 = p2 = Fraction(1, 2)
        enun = f"Se lanzan dos monedas normales. {nombre} quiere saber la probabilidad de que salga al menos una cara."
    elif sit == "lluvia":
        x, y = rng.sample([20, 30, 40, 50, 60], 2)
        p1, p2 = Fraction(x, 100), Fraction(y, 100)
        pc = True
        enun = (f"El pronóstico da {x} % de probabilidad de lluvia el sábado y {y} % el domingo, y lo que pase un día "
                f"no influye en el otro. {nombre} quiere saber la probabilidad de que llueva al menos uno de los dos días.")
    else:
        p1 = p2 = rng.choice([Fraction(1, 3), Fraction(1, 4), Fraction(2, 5), Fraction(1, 5)])
        enun = (f"{nombre} acierta al blanco con probabilidad {fr(p1)} en cada tiro, y un tiro no influye en el otro. "
                "Quiere saber la probabilidad de acertar al menos una vez en dos tiros.")
    f = (lambda x: f"{num(x * 100)} %") if pc else _fr  # noqa: E731
    g = (lambda x: num(x, 1)) if pc else _fr  # noqa: E731
    ok = 1 - (1 - p1) * (1 - p2)
    vals = [ok, p1 + p2, p1 * p2, (p1 + p2) / 2]
    if len(set(vals)) < 4 or (pc and any((v * 100).denominator != 1 for v in vals)):
        raise ValueError
    enun += f" Para eso suma: {f(p1)} + {f(p2)} = {f(p1 + p2)}."
    ops = [
        _ok(f"No; se calcula 1 − {g(1 - p1)} × {g(1 - p2)}, quitando el caso de ninguno: {f(ok)}.",
            "Sumar cuenta dos veces el caso en que ocurre las dos veces. Es más fácil restar de 1 la probabilidad de que no ocurra ninguna vez."),
        Opcion(f"Sí; para «al menos uno» se suman las probabilidades: {f(p1)} + {f(p2)} = {f(p1 + p2)}.",
               "Al sumar se cuenta dos veces el caso en que ocurren ambas cosas."),
        Opcion(f"No; se deben multiplicar: {f(p1)} × {f(p2)} = {f(p1 * p2)}.",
               "Multiplicar da la probabilidad de que ocurra las dos veces, no al menos una."),
        Opcion(f"No; es el promedio de las dos: ({f(p1)} + {f(p2)}) ÷ 2 = {f((p1 + p2) / 2)}.",
               "El promedio no tiene que ver con «al menos una vez»."),
    ]
    return _q("probabilidad_al_menos_uno", "AR2", enun, f"¿Es correcto el procedimiento de {nombre}?", ops,
              {"s": sit, "p1": str(p1), "p2": str(p2)}, EST, contexto="Matemático o científico")


@comprueba("probabilidad_al_menos_uno")
def _c_alu(p):
    p1, p2 = Fraction(p.datos["p1"]), Fraction(p.datos["p2"])
    ok = 1 - (1 - p1) * (1 - p2)
    txt = f"{num(ok * 100)} %" if p.datos["s"] == "lluvia" else fr(ok)
    return correcta(p).texto.endswith(f": {txt}.")


# ------------------------------------------------------------------ 9. cantidad frente a proporción
_TC = {
    "accidentes": ("En el municipio {A} hay {na} motos y en el año hubo {ca} accidentes de moto; en el municipio {B} hay {nb} "
                   "motos y hubo {cb} accidentes.", "motos", "el municipio", "es más peligroso para andar en moto"),
    "reclamos": ("La tienda {A} vendió {na} productos en un mes y recibió {ca} reclamos; la tienda {B} vendió {nb} productos y "
                 "recibió {cb} reclamos.", "productos vendidos", "la tienda", "tiene peor servicio"),
    "gripe": ("En la vereda {A} viven {na} personas y {ca} tuvieron gripe este mes; en la vereda {B} viven {nb} personas y "
              "{cb} tuvieron gripe.", "habitantes", "la vereda", "tiene el problema de gripe más grave"),
    "perdidas": ("En el colegio {A} estudian {na} jóvenes y {ca} perdieron el año; en el colegio {B} estudian {nb} y "
                 "{cb} perdieron el año.", "estudiantes", "el colegio", "tiene peores resultados"),
}
_LUGARES = {"accidentes": ("El Retiro", "La Unión"), "reclamos": ("Norte", "Sur"),
            "gripe": ("La Palma", "El Cedro"), "perdidas": ("San José", "Santa Ana")}


@plantilla(nivel=2)
def tasa_vs_cantidad(rng: random.Random) -> Pregunta:
    sit = situacion(rng, list(_TC))
    texto, pob, art, concl = _TC[sit]
    A, B = _LUGARES[sit]
    na = rng.choice([2000, 2500, 4000, 5000])
    nb = rng.choice([400, 500, 800, 1000])
    ra = rng.randint(2, 5)
    rb = ra + rng.randint(2, 6)
    ca, cb = na * ra // 100, nb * rb // 100
    if ca <= cb or na * ra % 100 or nb * rb % 100:
        raise ValueError
    nombre = rng.choice(NOMBRES)
    enun = texto.format(A=A, B=B, na=num(na), nb=num(nb), ca=ca, cb=cb) + f" {nombre} concluye que {art} {A} {concl}."
    ops = [
        _ok(f"No, porque en proporción a sus {pob}, {B} tiene {rb} % y {A} solo {ra} %.",
            f"Hay que comparar en proporción: {ca} de {num(na)} es {ra} % y {cb} de {num(nb)} es {rb} %."),
        Opcion(f"Sí, porque {ca} casos son más que {cb}, y eso basta para comparar.",
               "Comparar cantidades sin tener en cuenta el tamaño de cada grupo lleva a una conclusión errada."),
        Opcion(f"Sí, porque {A} tiene {num(na)} {pob}, más que los {num(nb)} de {B}.",
               "Tener un grupo más grande no indica, por sí solo, una situación peor."),
        Opcion(f"No se puede saber, porque no tienen el mismo número de {pob}.",
               "Sí se puede comparar: basta calcular el porcentaje en cada uno."),
    ]
    return _q("tasa_vs_cantidad", "AR1", enun, f"¿Es válida la conclusión de {nombre}?", ops,
              {"s": sit, "na": na, "nb": nb, "ca": ca, "cb": cb}, EST)


@comprueba("tasa_vs_cantidad")
def _c_tc(p):
    d = p.datos
    ra, rb = Fraction(d["ca"] * 100, d["na"]), Fraction(d["cb"] * 100, d["nb"])
    t = correcta(p).texto
    return rb > ra and t.startswith("No, porque") and f"{num(rb)} %" in t and f"solo {num(ra)} %" in t
