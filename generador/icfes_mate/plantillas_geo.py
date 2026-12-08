"""Plantillas nuevas de Geometría (y medición).

Mismas reglas: Python sortea y calcula, cada distractor sale de un error real, y cada plantilla
trae su comprobación independiente (@comprueba).
"""
from __future__ import annotations

import math
import random
import re
from fractions import Fraction

from . import figuras as F
from .base import NOMBRES, a_numero, comprueba, correcta, numf, plantilla, situacion
from .modelo import Opcion, Pregunta, num

GEO = "Geometría"


def _q(nombre, comp, evid, enunciado, pregunta, opciones, datos, contexto="Comunitario o social",
       generico=True, figura=None, tabla=None, contenido=GEO):
    return Pregunta(plantilla=nombre, competencia=comp, evidencia=evid, contenido=contenido, generico=generico,
                    contexto=contexto, enunciado=enunciado, pregunta=pregunta, opciones=opciones, figura=figura,
                    tabla=tabla, datos=datos)


def _ok(texto, just):
    return Opcion(texto, "Correcta. " + just, True)


def _completar(ok_op, cands, fmt, minimo=0):
    ops, vistos = [ok_op], {ok_op.texto}
    for v, j in cands:
        t = fmt(v)
        if t not in vistos and v > minimo:
            vistos.add(t)
            ops.append(Opcion(t, j))
        if len(ops) == 4:
            return ops
    raise ValueError


def _m(u):
    return lambda v: f"{numf(v)} {u}"


def _par(x, y):
    return f"({x}, {y})".replace("-", "−")


# ================================================================ INTERPRETACIÓN Y REPRESENTACIÓN
@plantilla(nivel=1)
def reflexion_punto(rng: random.Random) -> Pregunta:
    eje = situacion(rng, ["eje_x", "eje_y", "origen"])
    while True:
        x, y = rng.randint(-6, 6), rng.randint(-6, 6)
        if x and y and abs(x) != abs(y):
            break
    lugar = rng.choice(["la tienda", "la cancha", "el puesto de salud", "la biblioteca"])
    img = {"eje_x": (x, -y), "eje_y": (-x, y), "origen": (-x, -y)}[eje]
    nombre_eje = {"eje_x": "el eje x", "eje_y": "el eje y", "origen": "el origen (0, 0)"}[eje]
    cands = [((-x, y) if eje != "eje_y" else (x, -y), "Refleja respecto al otro eje."),
             ((y, x), "Intercambia las coordenadas; una reflexión cambia el signo, no el orden."),
             ((-x, -y) if eje != "origen" else (y, -x), "Cambia el signo de las dos coordenadas." if eje != "origen" else "Gira 90° en lugar de reflejar.")]
    ops, vistos = [_ok(_par(*img), {"eje_x": "Al reflejar respecto al eje x se conserva x y cambia el signo de y.",
                                    "eje_y": "Al reflejar respecto al eje y se conserva y y cambia el signo de x.",
                                    "origen": "Al reflejar respecto al origen cambian de signo las dos coordenadas."}[eje])], {img}
    for v, j in cands:
        if v not in vistos:
            vistos.add(v)
            ops.append(Opcion(_par(*v), j))
    if len(ops) < 4:
        raise ValueError
    return _q("reflexion_punto", "IR", "IR2",
              f"En un plano cartesiano, {lugar} está en el punto {_par(x, y)}. Para un juego se dibuja su reflejo respecto a {nombre_eje}.",
              "¿Cuáles son las coordenadas del reflejo?", ops, {"x": x, "y": y, "e": eje}, contexto="Matemático o científico",
              figura=F.plano_cartesiano([(x, y, lugar.split()[-1].capitalize())]))


@comprueba("reflexion_punto")
def _c_rp(p):
    d = p.datos
    sx, sy = {"eje_x": (1, -1), "eje_y": (-1, 1), "origen": (-1, -1)}[d["e"]]
    return correcta(p).texto == _par(sx * d["x"], sy * d["y"])


@plantilla(nivel=2)
def distancia_mapa(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["vereda", "ruta", "ciudad"])
    escala = {"vereda": rng.choice([25_000, 50_000]), "ruta": rng.choice([100_000, 200_000]), "ciudad": rng.choice([5_000, 10_000])}[sit]
    cm = rng.choice([2, 3, 4, 5, 6, 7, 8, 9]) + rng.choice([0, Fraction(1, 2)])
    real_cm = cm * escala
    if sit == "ciudad":
        ok, u = real_cm / 100, "m"
        malos = [(real_cm / 1000, "Divide entre 1.000 para pasar de centímetros a metros; 1 m tiene 100 cm."),
                 (real_cm / 100000, "Pasa a kilómetros, pero la pregunta pide metros."), (Fraction(escala, 100) / cm, "Divide la escala entre la medida del mapa.")]
        enun = f"En un plano de una ciudad a escala 1:{num(escala)}, dos parques están separados {numf(cm)} cm."
        preg = "¿Cuál es la distancia real entre los parques, en metros?"
        expl = f"{numf(cm)} × {num(escala)} = {num(real_cm)} cm = {numf(ok)} m."
    else:
        ok, u = real_cm / 100000, "km"
        malos = [(real_cm / 1000, "Pasa de centímetros a kilómetros dividiendo entre 1.000; 1 km tiene 100.000 cm."),
                 (real_cm / 100, "Deja el resultado en metros y lo escribe como kilómetros."), (cm * escala / 10000, "Divide entre 10.000; 1 km tiene 100.000 cm.")]
        lugar = "dos escuelas de una vereda" if sit == "vereda" else "dos pueblos de una ruta ciclística"
        enun = f"En un mapa a escala 1:{num(escala)}, la distancia en línea recta entre {lugar} es de {numf(cm)} cm."
        preg = "¿Cuál es la distancia real, en kilómetros?"
        expl = f"{numf(cm)} × {num(escala)} = {num(real_cm)} cm; como 1 km = 100.000 cm, son {numf(ok)} km."
    malos = [(Fraction(v), j) for v, j in malos if (Fraction(v) * 100).denominator == 1]
    if (Fraction(ok) * 100).denominator != 1:
        raise ValueError
    return _q("distancia_mapa", "IR", "IR2", enun, preg, _completar(_ok(f"{numf(ok)} {u}", expl), malos, _m(u)),
              {"cm": str(cm), "e": escala, "s": sit})


@comprueba("distancia_mapa")
def _c_dm(p):
    d = p.datos
    real = float(Fraction(d["cm"])) * d["e"]
    return math.isclose(a_numero(correcta(p).texto), real / (100 if d["s"] == "ciudad" else 100000))


@plantilla(nivel=1)
def identificar_cuadrilatero(rng: random.Random) -> Pregunta:
    figura = situacion(rng, ["rombo", "rectangulo", "trapecio", "cuadrado", "paralelogramo"])
    desc = {"rombo": "tiene sus cuatro lados de la misma medida, pero ninguno de sus ángulos es recto",
            "rectangulo": "tiene sus cuatro ángulos rectos, pero sus lados no miden todos lo mismo",
            "trapecio": "tiene exactamente un par de lados paralelos",
            "cuadrado": "tiene sus cuatro lados de la misma medida y sus cuatro ángulos rectos",
            "paralelogramo": "tiene dos pares de lados paralelos, sus lados no miden todos lo mismo y ningún ángulo es recto"}
    nombres = {"rombo": "Rombo", "rectangulo": "Rectángulo", "trapecio": "Trapecio", "cuadrado": "Cuadrado", "paralelogramo": "Romboide"}
    objeto = rng.choice(["una baldosa", "la cara de una cometa", "una ventana", "un parque"])
    otros = [k for k in nombres if k != figura]
    rng.shuffle(otros)
    porque = {"rombo": "el rombo tiene lados iguales pero sus ángulos no son rectos",
              "rectangulo": "el rectángulo tiene cuatro ángulos rectos y lados opuestos iguales",
              "trapecio": "el trapecio tiene solo un par de lados paralelos",
              "cuadrado": "el cuadrado tiene lados iguales y ángulos rectos",
              "paralelogramo": "el romboide tiene lados opuestos paralelos, sin lados todos iguales ni ángulos rectos"}
    return _q("identificar_cuadrilatero", "IR", "IR1", f"La forma de {objeto} es un cuadrilátero que {desc[figura]}.",
              "¿Qué cuadrilátero es?", [_ok(nombres[figura], porque[figura].capitalize() + ".")]
              + [Opcion(nombres[o], f"No cumple la descripción: {porque[o]}.") for o in otros[:3]],
              {"f": figura}, contexto="Matemático o científico", generico=False)


@comprueba("identificar_cuadrilatero")
def _c_iq(p):
    # propiedades: (lados iguales, ángulos rectos, pares de lados paralelos)
    prop = {"Rombo": (True, False, 2), "Rectángulo": (False, True, 2), "Trapecio": (False, False, 1),
            "Cuadrado": (True, True, 2), "Romboide": (False, False, 2)}
    t = p.enunciado
    pedido = (("cuatro lados de la misma medida" in t), ("cuatro ángulos rectos" in t), 1 if "exactamente un par" in t else 2)
    return prop[correcta(p).texto] == pedido


@plantilla(nivel=1)
def clasificar_triangulo(rng: random.Random) -> Pregunta:
    modo = situacion(rng, ["lados", "angulos"])
    if modo == "lados":
        tipo = rng.choice(["equilátero", "isósceles", "escaleno"])
        if tipo == "equilátero":
            a = rng.randint(3, 12)
            l = [a, a, a]
        elif tipo == "isósceles":
            a, b = rng.sample(range(4, 13), 2)
            if 2 * a <= b:
                a, b = b, a
            l = [a, a, b]
        else:
            while True:
                l = sorted(rng.sample(range(3, 15), 3))
                if l[0] + l[1] > l[2]:
                    break
        rng.shuffle(l)
        enun = f"Un triángulo tiene lados de {l[0]} cm, {l[1]} cm y {l[2]} cm."
        preg = "Según sus lados, ¿cómo se clasifica?"
        opciones = ["Equilátero", "Isósceles", "Escaleno", "Rectángulo"]
        ok = tipo.capitalize()
        datos = {"m": modo, "l": l}
    else:
        tipo = rng.choice(["acutángulo", "rectángulo", "obtusángulo"])
        while True:
            a, b = rng.randint(20, 80), rng.randint(20, 80)
            c = 180 - a - b
            cls = "rectángulo" if c == 90 else "obtusángulo" if max(a, b, c) > 90 else "acutángulo"
            if tipo == "rectángulo":
                a = rng.randint(20, 70)
                b, c = 90 - a, 90
                cls = "rectángulo"
            if cls == tipo and c > 0 and len({a, b, c}) == 3:
                break
        ang = [a, b, c]
        rng.shuffle(ang)
        enun = f"Los ángulos interiores de un triángulo miden {ang[0]}°, {ang[1]}° y {ang[2]}°."
        preg = "Según sus ángulos, ¿cómo se clasifica?"
        opciones = ["Acutángulo", "Rectángulo", "Obtusángulo", "Equilátero"]
        ok = tipo.capitalize()
        datos = {"m": modo, "a": ang}
    just = {"Equilátero": "tiene los tres lados iguales", "Isósceles": "tiene exactamente dos lados iguales",
            "Escaleno": "tiene los tres lados distintos", "Rectángulo": "tiene un ángulo de 90°",
            "Acutángulo": "tiene sus tres ángulos menores de 90°", "Obtusángulo": "tiene un ángulo mayor de 90°"}
    return _q("clasificar_triangulo", "IR", "IR1", enun, preg,
              [_ok(ok, f"Un triángulo {ok.lower()} {just[ok]}.")] +
              [Opcion(o, f"Un triángulo {o.lower()} {just[o]}; este no." if o in just else "No corresponde.") for o in opciones if o != ok],
              datos, contexto="Matemático o científico", generico=False)


@comprueba("clasificar_triangulo")
def _c_ct(p):
    d = p.datos
    if d["m"] == "lados":
        distintos_ = len(set(d["l"]))
        esperado = {1: "Equilátero", 2: "Isósceles", 3: "Escaleno"}[distintos_]
    else:
        assert sum(d["a"]) == 180
        m = max(d["a"])
        esperado = "Rectángulo" if m == 90 else "Obtusángulo" if m > 90 else "Acutángulo"
    return correcta(p).texto == esperado


@plantilla(nivel=2)
def poligono_regular_lados(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["perimetro", "angulo_central", "suma_angulos"])
    n = rng.choice([5, 6, 8, 10, 12])
    nombre = {5: "Pentágono", 6: "Hexágono", 8: "Octágono", 10: "Decágono", 12: "Dodecágono"}
    if sit == "perimetro":
        lado = rng.randint(3, 9)
        enun = f"Una mesa tiene forma de polígono regular. Cada lado mide {lado} dm y su perímetro es {n * lado} dm."
        expl = f"El número de lados es {n * lado} ÷ {lado} = {n}."
    elif sit == "angulo_central":
        enun = f"Un reloj tiene forma de polígono regular. Al unir el centro con dos vértices seguidos se forma un ángulo de {numf(Fraction(360, n))}°."
        expl = f"Los ángulos centrales suman 360°: 360 ÷ {numf(Fraction(360, n))} = {n} lados."
    else:
        enun = f"Los ángulos interiores de una baldosa con forma de polígono regular suman {180 * (n - 2)}°."
        expl = f"La suma de los ángulos interiores es 180 × (n − 2): 180 × (n − 2) = {180 * (n - 2)}, así que n = {n}."
    otros = [k for k in nombre if k != n]
    rng.shuffle(otros)
    return _q("poligono_regular_lados", "IR", "IR1", enun, "¿Qué polígono es?",
              [_ok(nombre[n], expl)] + [Opcion(nombre[o], f"Ese polígono tiene {o} lados, y los datos dan {n}.") for o in otros[:3]],
              {"n": n, "s": sit}, contexto="Matemático o científico", generico=False)


@comprueba("poligono_regular_lados")
def _c_prl(p):
    lados = {"Pentágono": 5, "Hexágono": 6, "Octágono": 8, "Decágono": 10, "Dodecágono": 12}[correcta(p).texto]
    t = p.enunciado
    if p.datos["s"] == "perimetro":
        lado, per = [int(x) for x in re.findall(r"(\d+) dm", t)]
        return lado * lados == per
    if p.datos["s"] == "angulo_central":
        return math.isclose(360 / lados, a_numero(re.search(r"ángulo de ([\d,]+)°", t).group(1)), abs_tol=0.01)
    return 180 * (lados - 2) == int(re.search(r"suman (\d+)°", t).group(1))


@plantilla(nivel=2)
def figura_desde_puntos(rng: random.Random) -> Pregunta:
    forma = situacion(rng, ["cuadrado", "rectangulo", "triangulo_rectangulo", "trapecio"])
    x0, y0 = rng.randint(-5, 0), rng.randint(-5, 0)
    a = rng.randint(2, 5)
    b = a + rng.randint(1, 3)
    if forma == "cuadrado":
        pts = [(x0, y0), (x0 + a, y0), (x0 + a, y0 + a), (x0, y0 + a)]
    elif forma == "rectangulo":
        pts = [(x0, y0), (x0 + b, y0), (x0 + b, y0 + a), (x0, y0 + a)]
    elif forma == "triangulo_rectangulo":
        pts = [(x0, y0), (x0 + b, y0), (x0, y0 + a)]
    else:
        pts = [(x0, y0), (x0 + b + 1, y0), (x0 + b, y0 + a), (x0 + 1, y0 + a)]
    letras = "PQRS"
    tabla = [["Punto", *letras[:len(pts)]], ["Coordenadas", *(_par(*q) for q in pts)]]
    nombres = {"cuadrado": "Un cuadrado", "rectangulo": "Un rectángulo (que no es cuadrado)",
               "triangulo_rectangulo": "Un triángulo rectángulo", "trapecio": "Un trapecio"}
    otros = [k for k in nombres if k != forma]
    rng.shuffle(otros)
    porque = {"cuadrado": f"Los cuatro lados miden {a} y los ángulos son rectos.",
              "rectangulo": f"Los lados miden {b} y {a}, y los ángulos son rectos.",
              "triangulo_rectangulo": f"Son tres puntos y los catetos ({b} y {a}) están sobre una línea horizontal y una vertical.",
              "trapecio": f"Solo los lados horizontales son paralelos; miden {b + 1} y {b - 1}."}
    return _q("figura_desde_puntos", "IR", "IR2",
              "Se ubican los siguientes puntos en un plano cartesiano y se unen en orden, volviendo al primero.",
              "¿Qué figura se forma?", [_ok(nombres[forma], porque[forma])]
              + [Opcion(nombres[o], "Al ubicar los puntos, las medidas y los ángulos no corresponden a esa figura.") for o in otros[:3]],
              {"p": pts, "f": forma}, tabla=tabla, contexto="Matemático o científico", generico=False)


@comprueba("figura_desde_puntos")
def _c_fdp(p):
    pts = p.datos["p"]
    n = len(pts)
    lados = [math.dist(pts[i], pts[(i + 1) % n]) for i in range(n)]

    def recto(i):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        return (a[0] - b[0]) * (c[0] - b[0]) + (a[1] - b[1]) * (c[1] - b[1]) == 0
    rectos = sum(recto(i) for i in range(n))
    if n == 3:
        esperado = "Un triángulo rectángulo" if rectos == 1 else "?"
    elif rectos == 4:
        esperado = "Un cuadrado" if len({round(x, 6) for x in lados}) == 1 else "Un rectángulo (que no es cuadrado)"
    else:
        esperado = "Un trapecio"
    return correcta(p).texto == esperado


@plantilla(nivel=1)
def angulo_reloj(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["en_punto", "media"])
    h = rng.randint(1, 11)
    if sit == "en_punto":
        ang = min(30 * h, 360 - 30 * h)
        hora = f"las {h}:00" if h != 1 else "la 1:00"
        cands = [(6 * h, "Usa 6° por número, que es lo que avanza el minutero en un minuto; entre dos números hay 30°."),
                 (360 - ang if 360 - ang != ang else ang + 30, "Mide el ángulo mayor (el de afuera), no el menor."),
                 (Fraction(360, h), "Divide 360° entre la hora.")]
        expl = f"Entre dos números seguidos hay 360° ÷ 12 = 30°. A {hora} las agujas están a {min(h, 12 - h)} números: {ang}°."
    else:
        ang = abs(30 * h + 15 - 180)
        ang = min(ang, 360 - ang)
        hora = f"las {h}:30" if h != 1 else "la 1:30"
        cands = [(abs(30 * h - 180) if abs(30 * h - 180) <= 180 else 360 - abs(30 * h - 180),
                  "Supone que el horario se queda en el número de la hora; a la media ya avanzó la mitad hacia el siguiente."),
                 (360 - ang, "Mide el ángulo mayor, no el menor."), (6 * abs(h - 6) + 3, "Usa 6° por número; entre dos números hay 30°.")]
        expl = (f"El minutero está en el 6 (180°) y el horario avanzó la mitad entre el {h} y el {h + 1} ({30 * h + 15}°). "
                f"El ángulo menor es {ang}°.")
    fmt = _m("°").__call__ if False else (lambda v: f"{numf(v)}°")
    return _q("angulo_reloj", "IR", "IR1", f"Un reloj de agujas marca {hora}.", "¿Cuánto mide el ángulo menor que forman las dos agujas?",
              _completar(_ok(fmt(ang), expl), [(Fraction(c), j) for c, j in cands if (Fraction(c) * 10).denominator == 1], fmt),
              {"h": h, "s": sit}, contexto="Familiar o personal")


@comprueba("angulo_reloj")
def _c_ar(p):
    h = p.datos["h"]
    minuto = 0 if p.datos["s"] == "en_punto" else 30
    horario = 30 * h + 0.5 * minuto
    minutero = 6 * minuto
    a = abs(horario - minutero) % 360
    return math.isclose(a_numero(correcta(p).texto), min(a, 360 - a))


@plantilla(nivel=2)
def recorrido_coordenadas(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["cuadras", "dron", "robot"])
    pasos = [(rng.choice(["norte", "sur"]), rng.randint(1, 5)), (rng.choice(["oriente", "occidente"]), rng.randint(1, 5)),
             (rng.choice(["norte", "sur"]), rng.randint(1, 4))]
    dx = {"oriente": 1, "occidente": -1}
    dy = {"norte": 1, "sur": -1}
    x = y = 0
    for d, k in pasos:
        x += dx.get(d, 0) * k
        y += dy.get(d, 0) * k
    if x == 0 or y == 0 or abs(x) == abs(y):
        raise ValueError
    quien = {"cuadras": "Desde el parque, que está en el origen (0, 0), una persona camina",
             "dron": "Un dron sale del origen (0, 0) y se desplaza",
             "robot": "En una competencia, un robot sale del origen (0, 0) y avanza"}[sit]
    unidad = {"cuadras": "cuadras", "dron": "metros", "robot": "casillas"}[sit]
    texto = ", luego ".join(f"{k} {unidad} al {d}" for d, k in pasos)
    enun = (f"En un plano, el norte es hacia arriba (eje y positivo) y el oriente hacia la derecha (eje x positivo). "
            f"{quien} {texto}.")
    cands = [((y, x), "Intercambia las coordenadas: la primera es la horizontal (oriente-occidente)."),
             ((-x, y), "Confunde oriente con occidente."),
             ((x, -y), "Confunde norte con sur."),
             ((abs(x), abs(y)), "Ignora los signos de las direcciones.")]
    ops, vistos = [_ok(_par(x, y), f"Horizontal: {x:+d}; vertical: {y:+d}. El punto final es {_par(x, y)}.")], {(x, y)}
    for v, j in cands:
        if v not in vistos:
            vistos.add(v)
            ops.append(Opcion(_par(*v), j))
        if len(ops) == 4:
            break
    if len(ops) < 4:
        raise ValueError
    return _q("recorrido_coordenadas", "IR", "IR2", enun, "¿En qué punto termina el recorrido?", ops, {"p": pasos, "s": sit})


@comprueba("recorrido_coordenadas")
def _c_rc(p):
    x = sum(k * (1 if d == "oriente" else -1) for d, k in p.datos["p"] if d in ("oriente", "occidente"))
    y = sum(k * (1 if d == "norte" else -1) for d, k in p.datos["p"] if d in ("norte", "sur"))
    return correcta(p).texto == _par(x, y)


@plantilla(nivel=1)
def giros_orientacion(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["caminante", "barco", "carro"])
    dirs = ["norte", "oriente", "sur", "occidente"]
    i = rng.randrange(4)
    giros = [(rng.choice(["derecha", "izquierda"]), rng.choice([90, 180, 270])) for _ in range(2)]
    k = i
    for lado, g in giros:
        k = (k + (g // 90) * (1 if lado == "derecha" else -1)) % 4
    quien = {"caminante": "Un caminante", "barco": "Un barco", "carro": "Un carro en un parqueadero"}[sit]
    txt = " y después ".join(f"gira {g}° a la {lado}" for lado, g in giros)
    k_contra = i
    for lado, g in giros:
        k_contra = (k_contra + (g // 90) * (-1 if lado == "derecha" else 1)) % 4
    cands = [(dirs[k_contra], "Gira al contrario: a la derecha mirando al norte se queda mirando al oriente."),
             (dirs[(i + giros[0][1] // 90 * (1 if giros[0][0] == "derecha" else -1)) % 4], "Solo tiene en cuenta el primer giro."),
             (dirs[(k + 2) % 4], "Queda mirando en la dirección opuesta a la correcta."), (dirs[i], "Supone que vuelve a la dirección inicial.")]
    ops, vistos = [_ok(dirs[k].capitalize(), "Cada 90° a la derecha avanza un punto en el orden norte, oriente, sur, occidente.")], {dirs[k]}
    for v, j in cands:
        if v not in vistos:
            vistos.add(v)
            ops.append(Opcion(v.capitalize(), j))
    if len(ops) < 4:
        raise ValueError
    return _q("giros_orientacion", "IR", "IR1", f"{quien} mira hacia el {dirs[i]}. Luego {txt}.",
              "¿Hacia dónde queda mirando?", ops[:4], {"i": i, "g": giros, "s": sit}, contexto="Familiar o personal")


@comprueba("giros_orientacion")
def _c_go(p):
    ang = 90 * p.datos["i"]
    for lado, g in p.datos["g"]:
        ang += g if lado == "derecha" else -g
    return correcta(p).texto.lower() == ["norte", "oriente", "sur", "occidente"][(ang // 90) % 4]


@plantilla(nivel=2)
def conversion_area(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["m2_cm2", "ha_m2", "cm2_m2", "km2_ha"])
    if sit == "m2_cm2":
        x = rng.choice([Fraction(3, 2), Fraction(2), Fraction(5, 2), Fraction(3), Fraction(4)])
        ok, u, base, ub = x * 10000, "cm²", x, "m²"
        malos = [(x * 100, "Multiplica por 100; un metro cuadrado tiene 100 × 100 = 10.000 cm²."), (x * 1000, "Multiplica por 1.000."),
                 (x * 10, "Multiplica por 10."),
                 (x / 10000, "Divide en lugar de multiplicar.")]
        enun = f"Una lámina de icopor tiene un área de {numf(x)} m²."
        preg = "¿Cuál es su área en centímetros cuadrados?"
        expl = "1 m² = 100 cm × 100 cm = 10.000 cm²."
    elif sit == "ha_m2":
        x = Fraction(rng.choice([2, 3, 5, 8, 12]))
        ok, u, base, ub = x * 10000, "m²", x, "hectáreas"
        malos = [(x * 100, "Usa 1 hectárea = 100 m²; una hectárea es un cuadrado de 100 m de lado: 10.000 m²."), (x * 1000, "Usa 1 hectárea = 1.000 m²."),
                 (x * 1000000, "Usa la equivalencia del kilómetro cuadrado.")]
        enun = f"Una finca cafetera tiene {numf(x)} hectáreas."
        preg = "¿Cuántos metros cuadrados son?"
        expl = "1 hectárea = 100 m × 100 m = 10.000 m²."
    elif sit == "cm2_m2":
        x = Fraction(rng.choice([2500, 5000, 7500, 12000, 30000]))
        ok, u, base, ub = x / 10000, "m²", x, "cm²"
        malos = [(x / 100, "Divide entre 100; 1 m² tiene 10.000 cm²."), (x / 1000, "Divide entre 1.000."), (x * 10000, "Multiplica en lugar de dividir.")]
        enun = f"Un afiche tiene un área de {num(x)} cm²."
        preg = "¿Cuál es su área en metros cuadrados?"
        expl = "1 m² = 10.000 cm², así que se divide entre 10.000."
    else:
        x = Fraction(rng.choice([2, 3, 5, 7]))
        ok, u, base, ub = x * 100, "hectáreas", x, "km²"
        malos = [(x * 10, "Usa 1 km² = 10 hectáreas."), (x * 1000, "Usa 1 km² = 1.000 hectáreas."), (x * 10000, "Usa la equivalencia de m² a hectáreas.")]
        enun = f"Un parque natural tiene {numf(x)} km²."
        preg = "¿Cuántas hectáreas son?"
        expl = "1 km² = 1.000 m × 1.000 m = 1.000.000 m² = 100 hectáreas."
    fmt = _m(u)
    return _q("conversion_area", "IR", "IR2", enun, preg,
              _completar(_ok(fmt(ok), expl + f" {numf(base)} {ub} = {numf(ok)} {u}."), [(Fraction(v), j) for v, j in malos if (Fraction(v) * 100).denominator == 1], fmt),
              {"x": str(base), "s": sit}, contexto="Laboral u ocupacional")


@comprueba("conversion_area")
def _c_ca2(p):
    x = float(Fraction(p.datos["x"]))
    f = {"m2_cm2": 100 * 100, "ha_m2": 100 * 100, "cm2_m2": 1 / (100 * 100), "km2_ha": (1000 * 1000) / (100 * 100)}[p.datos["s"]]
    return math.isclose(a_numero(correcta(p).texto), x * f)


# ================================================================ FORMULACIÓN Y EJECUCIÓN
@plantilla(nivel=2)
def perimetro_circulo(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["alambre", "pista", "rueda"])
    if sit == "alambre":
        r = rng.choice([5, 10, 15, 20, 25])
        k = rng.choice([2, 3, 4])
        ok = Fraction(314, 100) * 2 * r * k
        enun = f"Un corral circular tiene {r} m de radio. Se van a poner {k} vueltas de alambre alrededor. Use π ≈ 3,14."
        preg = "¿Cuántos metros de alambre se necesitan?"
        cands = [(Fraction(314, 100) * r * k, "Usa π × r; el perímetro de la circunferencia es 2 × π × r."),
                 (Fraction(314, 100) * r * r * k, "Calcula el área (π × r²) en lugar del perímetro."), (Fraction(314, 100) * 2 * r, "Calcula una sola vuelta.")]
        expl = f"Una vuelta: 2 × 3,14 × {r} = {numf(Fraction(314, 100) * 2 * r)} m; {k} vueltas: {numf(ok)} m."
        u = "m"
    elif sit == "pista":
        r = rng.choice([30, 40, 50])
        k = rng.choice([3, 4, 5])
        ok = Fraction(314, 100) * 2 * r * k
        enun = f"Una pista circular tiene {r} m de radio. Una atleta le da {k} vueltas. Use π ≈ 3,14."
        preg = "¿Qué distancia recorre?"
        cands = [(Fraction(314, 100) * r * k, "Usa π × r; el perímetro es 2 × π × r."), (Fraction(314, 100) * 2 * r, "Calcula una sola vuelta."),
                 (Fraction(314, 100) * (2 * r) ** 2 * k / 4 * 4, "Calcula un área con el diámetro.")]
        expl = f"Una vuelta: 2 × 3,14 × {r} = {numf(Fraction(314, 100) * 2 * r)} m; {k} vueltas: {numf(ok)} m."
        u = "m"
    else:
        d = rng.choice([50, 60, 70])
        k = rng.choice([100, 200, 500])
        ok = Fraction(314, 100) * d * k / 100
        enun = f"La rueda de una bicicleta mide {d} cm de diámetro. Una niña recorre un camino en el que la rueda da {k} vueltas. Use π ≈ 3,14."
        preg = "¿Cuántos metros recorre?"
        cands = [(Fraction(314, 100) * 2 * d * k / 100, "Usa el diámetro como si fuera el radio."),
                 (Fraction(314, 100) * d * k, "Deja el resultado en centímetros y lo escribe como metros."),
                 (Fraction(314, 100) * (d / 2) * k / 100, "Usa π × r, que es la mitad del perímetro.")]
        expl = f"Una vuelta: 3,14 × {d} = {numf(Fraction(314, 100) * d)} cm; {k} vueltas: {numf(Fraction(314, 100) * d * k)} cm = {numf(ok)} m."
        u = "m"
    fmt = _m(u)
    return _q("perimetro_circulo", "FE", "FE3", enun, preg,
              _completar(_ok(fmt(ok), expl), [(Fraction(v), j) for v, j in cands if (Fraction(v) * 100).denominator == 1], fmt),
              {"s": sit, "t": re.findall(r"\d+", enun)[:2]}, contexto="Laboral u ocupacional")


@comprueba("perimetro_circulo")
def _c_pc(p):
    a, b = [int(x) for x in p.datos["t"]]
    s = p.datos["s"]
    esperado = 3.14 * 2 * a * b if s in ("alambre", "pista") else 3.14 * a * b / 100
    return math.isclose(a_numero(correcta(p).texto), esperado)


@plantilla(nivel=2)
def cuadrado_puntos_medios(rng: random.Random) -> Pregunta:
    modo = situacion(rng, ["interior", "esquinas", "lado_interior"])
    L = rng.choice([4, 6, 8, 10, 12, 20])
    objeto = rng.choice(["una baldosa", "un mantel", "un jardín"])
    unidad = "cm" if objeto == "una baldosa" else "m"
    enun = (f"El diseño de {objeto} es un cuadrado de {L} {unidad} de lado. Se unen los puntos medios de sus lados y se forma "
            "otro cuadrado, sombreado en la figura.")
    if modo == "interior":
        ok = Fraction(L * L, 2)
        preg = "¿Cuál es el área del cuadrado sombreado?"
        cands = [(Fraction(L * L, 4), "Supone que el cuadrado interior es la cuarta parte; es la mitad."),
                 (Fraction(L * L), "Es el área del cuadrado grande."),
                 (Fraction(7 * L * L, 8), "Le resta al cuadrado grande una sola esquina; son cuatro.")]
        expl = f"Las cuatro esquinas son triángulos que juntos forman la mitad del cuadrado: {L}² ÷ 2 = {numf(ok)} {unidad}²."
    elif modo == "esquinas":
        ok = Fraction(L * L, 2)
        preg = "¿Cuál es el área total de las cuatro esquinas sin sombrear?"
        cands = [(Fraction(L * L, 8), "Calcula el área de una sola esquina."), (Fraction(L * L * 3, 4), "Supone que el interior es una cuarta parte."),
                 (Fraction(L * L), "Es el área del cuadrado grande.")]
        expl = f"Cada esquina es un triángulo de catetos {numf(Fraction(L, 2))}: área {numf(Fraction(L * L, 8))}; las cuatro suman {numf(ok)} {unidad}²."
    else:
        ok_float = L / math.sqrt(2)
        ok = Fraction(round(ok_float * 100), 100)
        preg = "¿Cuánto mide, aproximadamente, el lado del cuadrado sombreado?"
        cands = [(Fraction(L, 2), "Toma la mitad del lado; el lado interior es la hipotenusa de un triángulo de catetos L/2."),
                 (Fraction(L), "Supone que mide lo mismo que el lado grande."),
                 (Fraction(round(L * math.sqrt(2) * 100), 100), "Multiplica por √2; hay que dividir.")]
        expl = f"Es la hipotenusa de un triángulo de catetos {numf(Fraction(L, 2))}: √({numf(Fraction(L, 2))}² + {numf(Fraction(L, 2))}²) ≈ {numf(ok)} {unidad}."
    u = unidad if modo == "lado_interior" else unidad + "²"
    fmt = _m(u)
    return _q("cuadrado_puntos_medios", "FE", "FE3", enun, preg, _completar(_ok(fmt(ok), expl), cands, fmt),
              {"L": L, "m": modo}, figura=F.cuadrado_inscrito(f"{L} {unidad}"), contexto="Matemático o científico", generico=False)


@comprueba("cuadrado_puntos_medios")
def _c_cpm(p):
    L = p.datos["L"]
    lado = math.hypot(L / 2, L / 2)
    e = {"interior": lado ** 2, "esquinas": L * L - lado ** 2, "lado_interior": lado}[p.datos["m"]]
    return math.isclose(a_numero(correcta(p).texto), e, abs_tol=0.006)


@plantilla(nivel=3)
def tiempo_llenado(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["caja", "cilindro", "piscina"])
    if sit == "caja":
        a, b, c = rng.choice([4, 5, 6, 8]), rng.choice([5, 6, 8, 10]), rng.choice([5, 6, 10])
        vol = a * b * c
        enun = f"Un tanque en forma de caja mide {a} dm de largo, {b} dm de ancho y {c} dm de alto (1 dm³ = 1 litro)."
        vol_txt = f"{a} × {b} × {c} = {vol} litros"
        fig = F.prisma(f"{a} dm", f"{b} dm", f"{c} dm")
    elif sit == "cilindro":
        r, h = rng.choice([5, 10]), rng.choice([10, 20, 30])
        vol = Fraction(314, 100) * r * r * h
        enun = f"Un tanque cilíndrico tiene {r} dm de radio y {h} dm de altura (1 dm³ = 1 litro). Use π ≈ 3,14."
        vol_txt = f"3,14 × {r}² × {h} = {numf(vol)} litros"
        fig = None
    else:
        a, b, c = rng.choice([4, 5, 6]), rng.choice([2, 3]), 1
        vol = a * b * c * 1000
        enun = f"Una piscina pequeña mide {a} m de largo, {b} m de ancho y {c} m de profundidad (1 m³ = 1.000 litros)."
        vol_txt = f"{a} × {b} × {c} = {a * b * c} m³ = {num(vol)} litros"
        fig = F.prisma(f"{a} m", f"{b} m", f"{c} m")
    q = rng.choice([10, 20, 25, 40, 50])
    ok = Fraction(vol) / q
    if (ok * 10).denominator != 1:
        raise ValueError
    preg = f"Si una llave echa {q} litros por minuto, ¿cuántos minutos tarda en llenarse?"
    if sit == "caja":
        cands = [(Fraction(a + b + c, 1) * 10 / q * q / 10, "Suma las medidas en lugar de multiplicarlas."), (Fraction(vol * q), "Multiplica el volumen por el caudal."),
                 (Fraction(vol, q * 60), "Pasa el resultado a horas; la pregunta pide minutos.")]
    elif sit == "cilindro":
        cands = [(Fraction(314, 100) * r * h / q, "Calcula el volumen sin elevar el radio al cuadrado."),
                 (Fraction(314, 100) * (2 * r) ** 2 * h / q, "Usa el diámetro como radio."), (vol * q, "Multiplica el volumen por el caudal.")]
    else:
        cands = [(Fraction(a * b * c, q), "No pasa los m³ a litros."), (Fraction(a * b * c * 100, q), "Usa 1 m³ = 100 litros."),
                 (Fraction(vol, q * 60), "Pasa el resultado a horas; la pregunta pide minutos.")]
    fmt = _m("minutos")
    return _q("tiempo_llenado", "FE", "FE1", enun, preg,
              _completar(_ok(fmt(ok), f"Volumen: {vol_txt}. Tiempo: {numf(vol)} ÷ {q} = {numf(ok)} minutos."),
                         [(Fraction(v), j) for v, j in cands if (Fraction(v) * 10).denominator == 1], fmt),
              {"v": str(Fraction(vol)), "q": q, "s": sit, "t": re.findall(r"\d+", enun)[:3]}, figura=fig, contexto="Comunitario o social")


@comprueba("tiempo_llenado")
def _c_tll(p):
    a, b, c = [int(x) for x in p.datos["t"]]
    s = p.datos["s"]
    vol = a * b * c if s == "caja" else (3.14 * a * a * b if s == "cilindro" else a * b * c * 1000)
    return math.isclose(a_numero(correcta(p).texto), vol / p.datos["q"], abs_tol=0.01)


@plantilla(nivel=2)
def cuarto_de_circulo(rng: random.Random) -> Pregunta:
    modo = situacion(rng, ["area", "borde_curvo", "perimetro"])
    r = rng.choice([2, 4, 6, 8, 10])
    objeto = rng.choice(["Un jardín", "Una zona verde", "Una plazoleta"])
    enun = f"{objeto} tiene forma de cuarto de círculo de {r} m de radio, como muestra la figura. Use π ≈ 3,14."
    pi = Fraction(314, 100)
    if modo == "area":
        ok = pi * r * r / 4
        preg = "¿Cuál es su área?"
        cands = [(pi * r * r, "Calcula el área del círculo completo."), (pi * r * r / 2, "Calcula medio círculo."), (pi * 2 * r / 4, "Calcula la longitud del borde curvo.")]
        u, expl = "m²", f"3,14 × {r}² ÷ 4 = {numf(ok)} m²."
    elif modo == "borde_curvo":
        ok = pi * 2 * r / 4
        preg = "¿Cuántos metros de cerca se necesitan para el borde curvo?"
        cands = [(pi * 2 * r, "Calcula toda la circunferencia."), (pi * r / 4, "Usa π × r en lugar de 2 × π × r."), (pi * 2 * r / 4 + 2 * r, "Suma también los dos lados rectos.")]
        u, expl = "m", f"La cuarta parte de la circunferencia: 2 × 3,14 × {r} ÷ 4 = {numf(ok)} m."
    else:
        ok = pi * 2 * r / 4 + 2 * r
        preg = "¿Cuántos metros mide todo su contorno?"
        cands = [(pi * 2 * r / 4, "Cuenta solo el borde curvo; faltan los dos radios."), (pi * 2 * r / 4 + r, "Suma un solo radio; son dos lados rectos."),
                 (pi * 2 * r + 2 * r, "Usa la circunferencia completa.")]
        u, expl = "m", f"Borde curvo: 2 × 3,14 × {r} ÷ 4 = {numf(pi * 2 * r / 4)} m; más dos radios: {numf(ok)} m."
    fmt = _m(u)
    return _q("cuarto_de_circulo", "FE", "FE3", enun, preg,
              _completar(_ok(fmt(ok), expl), [(v, j) for v, j in cands if (v * 100).denominator == 1], fmt),
              {"r": r, "m": modo}, figura=F.cuarto_circulo(f"{r} m"))


@comprueba("cuarto_de_circulo")
def _c_cc(p):
    r = p.datos["r"]
    e = {"area": 3.14 * r * r / 4, "borde_curvo": 3.14 * r / 2, "perimetro": 3.14 * r / 2 + 2 * r}[p.datos["m"]]
    return math.isclose(a_numero(correcta(p).texto), e)


@plantilla(nivel=2)
def caja_medidas(rng: random.Random) -> Pregunta:
    modo = situacion(rng, ["cinta", "forrar", "volumen", "cubos"])
    a, b, c = rng.choice([20, 30, 40]), rng.choice([10, 15, 20, 25]), rng.choice([5, 10, 15])
    if len({a, b, c}) < 3:
        raise ValueError
    enun = f"Una caja de regalo tiene {a} cm de largo, {b} cm de ancho y {c} cm de alto, como muestra la figura."
    if modo == "cinta":
        ok = 4 * (a + b + c)
        preg = "¿Cuántos centímetros de cinta se necesitan para cubrir todas sus aristas?"
        cands = [(a + b + c, "Cuenta una sola arista de cada medida; hay 4 de cada una."), (2 * (a + b + c), "Cuenta solo 2 aristas de cada medida."),
                 (2 * (a * b + a * c + b * c), "Calcula el área de las caras, no la longitud de las aristas.")]
        u, expl = "cm", f"La caja tiene 12 aristas: 4 de {a}, 4 de {b} y 4 de {c}: 4 × ({a} + {b} + {c}) = {ok} cm."
    elif modo == "forrar":
        ok = 2 * (a * b + a * c + b * c)
        preg = "¿Cuántos centímetros cuadrados de papel se necesitan para forrarla completa?"
        cands = [(a * b + a * c + b * c, "Cuenta cada cara una sola vez; las caras opuestas son iguales y hay que contarlas dos veces."),
                 (a * b * c, "Calcula el volumen, no el área."), (4 * (a + b + c), "Suma las aristas.")]
        u, expl = "cm²", f"2 × ({a}×{b} + {a}×{c} + {b}×{c}) = {num(ok)} cm²."
    elif modo == "volumen":
        ok = a * b * c
        preg = "¿Cuál es su volumen?"
        cands = [(2 * (a * b + a * c + b * c), "Calcula el área de las caras."), (a * b, "Calcula solo el área de la base."), (a + b + c, "Suma las medidas.")]
        u, expl = "cm³", f"{a} × {b} × {c} = {num(ok)} cm³."
    else:
        k = 5
        if a % k or b % k or c % k:
            raise ValueError
        ok = (a // k) * (b // k) * (c // k)
        preg = f"¿Cuántos cubos de {k} cm de arista caben exactamente dentro de la caja?"
        cands = [(Fraction(a * b * c, k), "Divide el volumen entre la arista del cubo; hay que dividir entre el volumen del cubo."),
                 (a // k + b // k + c // k, "Suma los cubos de cada fila en lugar de multiplicarlos."), ((a // k) * (b // k), "Cuenta solo una capa de cubos.")]
        u, expl = "cubos", f"Caben {a // k} × {b // k} × {c // k} = {ok} cubos."
    fmt = _m(u)
    return _q("caja_medidas", "FE", "FE3", enun, preg, _completar(_ok(fmt(ok), expl), [(Fraction(v), j) for v, j in cands], fmt),
              {"a": a, "b": b, "c": c, "m": modo}, figura=F.prisma(f"{a} cm", f"{b} cm", f"{c} cm"), contexto="Familiar o personal")


@comprueba("caja_medidas")
def _c_cm2(p):
    d = p.datos
    a, b, c = d["a"], d["b"], d["c"]
    caras = [a * b, a * b, a * c, a * c, b * c, b * c]
    e = {"cinta": 4 * a + 4 * b + 4 * c, "forrar": sum(caras), "volumen": a * b * c, "cubos": (a * b * c) // 125}[d["m"]]
    return a_numero(correcta(p).texto) == e


@plantilla(nivel=1)
def angulos_triangulo(rng: random.Random) -> Pregunta:
    modo = situacion(rng, ["tercer_angulo", "isosceles", "exterior"])
    if modo == "tercer_angulo":
        a, b = rng.randint(25, 80), rng.randint(25, 80)
        ok = 180 - a - b
        enun = f"En un triángulo, dos ángulos miden {a}° y {b}°."
        preg = "¿Cuánto mide el tercer ángulo?"
        cands = [(360 - a - b, "Usa 360°; los ángulos interiores de un triángulo suman 180°."), (a + b, "Suma los dos ángulos dados."),
                 (90 - (a + b) // 2 if (a + b) % 2 == 0 else 90 - a, "Resta de 90° como si fuera un triángulo rectángulo.")]
        expl = f"180° − {a}° − {b}° = {ok}°."
    elif modo == "isosceles":
        v = rng.choice([30, 40, 50, 70, 80, 100, 120])
        ok = (180 - v) // 2
        enun = f"Un techo tiene forma de triángulo isósceles. El ángulo de arriba, entre los dos lados iguales, mide {v}°."
        preg = "¿Cuánto mide cada uno de los otros dos ángulos?"
        cands = [(180 - v, "Olvida repartir entre los dos ángulos iguales."), (v, "Supone que los tres ángulos son iguales a ese."),
                 ((360 - v) // 2, "Usa 360° en lugar de 180°.")]
        expl = f"Los otros dos son iguales: (180° − {v}°) ÷ 2 = {ok}°."
    else:
        a, b = rng.randint(30, 80), rng.randint(30, 80)
        ok = a + b
        enun = f"En un triángulo, dos ángulos interiores miden {a}° y {b}°. Se prolonga un lado y se forma un ángulo exterior junto al tercer ángulo."
        preg = "¿Cuánto mide ese ángulo exterior?"
        cands = [(180 - a - b, "Es el tercer ángulo interior, no el exterior."), (360 - a - b, "Resta de 360°."), (180 - a, "Usa solo uno de los ángulos.")]
        expl = f"El ángulo exterior es igual a la suma de los dos interiores no adyacentes: {a}° + {b}° = {ok}°."
    fmt = lambda v: f"{numf(v)}°"  # noqa: E731
    return _q("angulos_triangulo", "FE", "FE3", enun, preg, _completar(_ok(fmt(ok), expl), cands, fmt),
              {"m": modo, "n": [int(x) for x in re.findall(r"(\d+)°", enun)]}, contexto="Matemático o científico", generico=False)


@comprueba("angulos_triangulo")
def _c_at(p):
    n = p.datos["n"]
    e = {"tercer_angulo": lambda: 180 - sum(n), "isosceles": lambda: (180 - n[0]) / 2, "exterior": lambda: 180 - (180 - sum(n))}[p.datos["m"]]()
    return a_numero(correcta(p).texto) == e


@plantilla(nivel=2)
def area_poligono_regular(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["pentagono", "hexagono", "octagono"])
    n = {"pentagono": 5, "hexagono": 6, "octagono": 8}[sit]
    lado = rng.choice([4, 5, 6, 8, 10])
    apo = Fraction(rng.choice([30, 35, 40, 50, 55, 60, 70]), 10)
    P = n * lado
    ok = P * apo / 2
    nombre = {"pentagono": "pentágono", "hexagono": "hexágono", "octagono": "octágono"}[sit]
    cands = [(P * apo, "Olvida dividir entre 2."), (lado * apo / 2, "Usa un solo lado en lugar del perímetro; eso es el área de un triángulo."),
             (Fraction(P), "Es el perímetro, no el área.")]
    fmt = _m("cm²")
    return _q("area_poligono_regular", "FE", "FE3",
              f"Una baldosa tiene forma de {nombre} regular de {lado} cm de lado. Su apotema (distancia del centro a la mitad de un lado) mide {numf(apo)} cm.",
              "¿Cuál es el área de la baldosa?", _completar(_ok(fmt(ok), f"Perímetro: {n} × {lado} = {P} cm; área = perímetro × apotema ÷ 2 = {P} × {numf(apo)} ÷ 2 = {numf(ok)} cm²."),
                                                           [(v, j) for v, j in cands if (v * 100).denominator == 1], fmt),
              {"n": n, "l": lado, "a": str(apo)}, contexto="Laboral u ocupacional")


@comprueba("area_poligono_regular")
def _c_apr(p):
    d = p.datos
    a = float(Fraction(d["a"]))
    return math.isclose(a_numero(correcta(p).texto), d["n"] * (d["l"] * a / 2))


@plantilla(nivel=2)
def baldosas_piso(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["baldosas", "ladrillos", "cesped"])
    if sit == "baldosas":
        L, A = rng.choice([3, 4, 5, 6]), rng.choice([2, 3, 4])
        t = rng.choice([20, 25, 50])
        enun = f"El piso de un salón mide {L} m de largo y {A} m de ancho. Se va a cubrir con baldosas cuadradas de {t} cm de lado."
        preg = "¿Cuántas baldosas se necesitan, sin desperdiciar ninguna?"
        u = "baldosas"
    elif sit == "ladrillos":
        L, A = rng.choice([4, 5, 6]), rng.choice([2, 3])
        t = 20
        enun = f"Una pared mide {L} m de largo y {A} m de alto. Se va a enchapar con piezas cuadradas de {t} cm de lado."
        preg = "¿Cuántas piezas se necesitan?"
        u = "piezas"
    else:
        L, A = rng.choice([6, 8, 10]), rng.choice([4, 5])
        t = 50
        enun = f"Un patio mide {L} m por {A} m. Se va a cubrir con tapetes de césped cuadrados de {t} cm de lado."
        preg = "¿Cuántos tapetes se necesitan?"
        u = "tapetes"
    por_l, por_a = Fraction(L * 100, t), Fraction(A * 100, t)
    if por_l.denominator != 1 or por_a.denominator != 1:
        raise ValueError
    ok = int(por_l * por_a)
    cands = [(Fraction(L * A * 100, t), f"Pasa a centímetros solo una vez; hay que dividir el área del piso entre el área de una pieza ({t}² cm²)."),
             (Fraction(L * A, t * t) * 10000 / 100, "Usa 1 m² = 100 cm²; 1 m² tiene 10.000 cm²."),
             (por_l + por_a, "Suma las piezas del largo y del ancho en lugar de multiplicarlas."),
             (2 * (por_l + por_a), "Cuenta las piezas del borde, no las de toda la superficie.")]
    fmt = _m(u)
    return _q("baldosas_piso", "FE", "FE1", enun, preg,
              _completar(_ok(fmt(ok), f"Caben {L * 100} ÷ {t} = {por_l} en el largo y {A * 100} ÷ {t} = {por_a} en el ancho: {por_l} × {por_a} = {ok}."),
                         [(v, j) for v, j in cands if v.denominator == 1], fmt),
              {"L": L, "A": A, "t": t, "s": sit}, contexto="Laboral u ocupacional")


@comprueba("baldosas_piso")
def _c_bp(p):
    d = p.datos
    return a_numero(correcta(p).texto) == (d["L"] * 100 * d["A"] * 100) / (d["t"] * d["t"])


@plantilla(nivel=3)
def pintura_paredes(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["salon", "habitacion", "fachada"])
    largo, alto = rng.choice([4, 5, 6, 8]), rng.choice([2, 3])
    paredes = {"salon": 2, "habitacion": 4, "fachada": 1}[sit]
    hueco = rng.choice([2, 4])
    rendimiento = rng.choice([4, 5, 8, 10])
    area = paredes * largo * alto - hueco
    galones = Fraction(area, rendimiento)
    if (galones * 10).denominator != 1:
        raise ValueError
    que = {"salon": f"dos paredes de un salón, cada una de {largo} m de largo y {alto} m de alto",
           "habitacion": f"las cuatro paredes de una habitación, cada una de {largo} m de largo y {alto} m de alto",
           "fachada": f"la fachada de una casa, de {largo} m de largo y {alto} m de alto"}[sit]
    enun = (f"Se van a pintar {que}. Hay que descontar {hueco} m² de puertas y ventanas. Un litro de pintura alcanza para {rendimiento} m².")
    cands = [(Fraction(paredes * largo * alto, rendimiento), "No descuenta puertas y ventanas."),
             (Fraction(largo * alto - hueco, rendimiento), "Calcula una sola pared." if paredes > 1 else "Resta dos veces los huecos."),
             (Fraction(area * rendimiento), "Multiplica el área por el rendimiento en lugar de dividir."),
             (Fraction(paredes * (largo + alto) * 2 - hueco, rendimiento), "Usa el perímetro de las paredes en lugar de su área.")]
    fmt = _m("litros")
    return _q("pintura_paredes", "FE", "FE1", enun, "¿Cuántos litros de pintura se necesitan?",
              _completar(_ok(fmt(galones), f"Área a pintar: {paredes} × {largo} × {alto} − {hueco} = {area} m²; litros: {area} ÷ {rendimiento} = {numf(galones)}."),
                         [(v, j) for v, j in cands if (v * 10).denominator == 1 and v > 0], fmt),
              {"p": paredes, "l": largo, "h": alto, "x": hueco, "r": rendimiento}, contexto="Laboral u ocupacional")


@comprueba("pintura_paredes")
def _c_pp2(p):
    d = p.datos
    return math.isclose(a_numero(correcta(p).texto), (d["p"] * d["l"] * d["h"] - d["x"]) / d["r"])


@plantilla(nivel=2)
def distancia_puntos(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["casas", "antenas", "puntos"])
    a, b, c = rng.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 6, 10), (4, 3, 5), (12, 5, 13)])
    x1, y1 = rng.randint(-4, 2), rng.randint(-4, 2)
    sx, sy = rng.choice([1, -1]), rng.choice([1, -1])
    x2, y2 = x1 + sx * a, y1 + sy * b
    lugares = {"casas": ("la casa de Ana", "la casa de Luis", "cuadras"), "antenas": ("una antena", "otra antena", "km"),
               "puntos": ("el punto P", "el punto Q", "unidades")}[sit]
    u = lugares[2]
    enun = (f"En un plano cartesiano, {lugares[0]} está en {_par(x1, y1)} y {lugares[1]} en {_par(x2, y2)}. "
            f"Cada unidad del plano representa 1 {u[:-1] if u.endswith('s') else u}.")
    cands = [(a + b, "Suma las diferencias de x y de y; esa es la distancia caminando por las calles, no en línea recta."),
             (abs(a - b), "Resta las diferencias."), (a * a + b * b, "Olvida sacar la raíz cuadrada.")]
    fmt = _m(u)
    return _q("distancia_puntos", "FE", "FE3", enun, "¿Cuál es la distancia en línea recta entre los dos lugares?",
              _completar(_ok(fmt(c), f"Diferencia en x: {a}; en y: {b}. Por Pitágoras: √({a}² + {b}²) = √{a * a + b * b} = {c}."), cands, fmt),
              {"p": [x1, y1, x2, y2], "s": sit}, contexto="Matemático o científico")


@comprueba("distancia_puntos")
def _c_dp(p):
    x1, y1, x2, y2 = p.datos["p"]
    return math.isclose(a_numero(correcta(p).texto), math.dist((x1, y1), (x2, y2)))


# ================================================================ ARGUMENTACIÓN
@plantilla(nivel=3)
def mismo_perimetro_area(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["corrales", "huertas", "salones"])
    s = rng.choice([10, 12, 14, 16, 18, 20])
    a1 = rng.randint(1, s // 2 - 2)
    a2 = rng.randint(a1 + 1, s // 2 - 1)
    r1, r2 = (s - a1, a1), (s - a2, a2)
    A1, A2 = r1[0] * r1[1], r2[0] * r2[1]
    P = 2 * s
    if A1 == A2:
        raise ValueError
    nombre = rng.choice(NOMBRES)
    cosa = {"corrales": "dos corrales rectangulares", "huertas": "dos huertas rectangulares", "salones": "dos salones rectangulares"}[sit]
    enun = (f"Se diseñan {cosa}: uno de {r1[0]} m por {r1[1]} m y otro de {r2[0]} m por {r2[1]} m. {nombre} afirma que, como los dos "
            "tienen el mismo perímetro, también tienen la misma área.")
    return _q("mismo_perimetro_area", "AR", "AR1", enun, f"¿Es correcta la afirmación de {nombre}?", [
        _ok(f"No, porque los dos tienen {P} m de perímetro, pero sus áreas son {A1} m² y {A2} m².",
            "Con el mismo perímetro, el área cambia según la forma: es mayor mientras más parecido a un cuadrado sea el rectángulo."),
        Opcion(f"Sí, porque los dos tienen {P} m de perímetro y el área depende solo del perímetro.",
               "El área no depende solo del perímetro: hay que multiplicar largo por ancho."),
        Opcion(f"Sí, porque {r1[0]} + {r1[1]} = {r2[0]} + {r2[1]} = {s}, y por eso las áreas son iguales.",
               "La suma igual de los lados da el mismo perímetro, no la misma área."),
        Opcion(f"No, porque el primero tiene {P} m de perímetro y el segundo {P + 4} m.",
               "Es falso: los dos tienen el mismo perímetro."),
    ], {"r1": r1, "r2": r2, "s": sit})


@comprueba("mismo_perimetro_area")
def _c_mpa(p):
    (a, b), (c, d) = p.datos["r1"], p.datos["r2"]
    return 2 * (a + b) == 2 * (c + d) and a * b != c * d and correcta(p).texto.startswith("No") and f"{a * b} m²" in correcta(p).texto


@plantilla(nivel=3)
def pitagoras_aplicable(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["no_rectangulo", "rectangulo"])
    nombre = rng.choice(NOMBRES)
    a, b = rng.choice([(6, 8), (5, 12), (9, 12), (8, 15)])
    c_pit = math.hypot(a, b)
    if sit == "no_rectangulo":
        ang = rng.choice([60, 70, 75, 110, 120])
        c_real = math.sqrt(a * a + b * b - 2 * a * b * math.cos(math.radians(ang)))
        enun = (f"Dos lados de un terreno triangular miden {a} m y {b} m, y forman un ángulo de {ang}°. Para hallar el tercer lado, "
                f"{nombre} usó el teorema de Pitágoras y obtuvo {num(c_pit, 0)} m.")
        ops = [_ok(f"No, porque el ángulo entre esos lados mide {ang}° y no 90°; Pitágoras solo sirve en triángulos rectángulos.",
                   f"Con {ang}° habría que usar el teorema del coseno; el lado mide aproximadamente {num(c_real, 1)} m."),
               Opcion(f"Sí, porque {a}² + {b}² = {a * a + b * b} y su raíz es {num(c_pit, 0)}, así que la cuenta está bien hecha.",
                      "La cuenta está bien hecha, pero el teorema no aplica porque el triángulo no es rectángulo."),
               Opcion(f"Sí, porque el teorema de Pitágoras sirve para cualquier triángulo si se conocen dos de sus lados.",
                      "Solo sirve en triángulos rectángulos."),
               Opcion(f"No, porque debía restar los cuadrados: √({b}² − {a}²) = {num(math.sqrt(b * b - a * a), 1)} m.",
                      "Restar los cuadrados sirve para hallar un cateto en un triángulo rectángulo; aquí el triángulo no lo es.")]
        datos = {"a": a, "b": b, "g": ang, "s": sit}
    else:
        enun = (f"Los catetos de una rampa con forma de triángulo rectángulo miden {a} m y {b} m. {nombre} dice que, para hallar la "
                f"longitud de la rampa, no puede usar el teorema de Pitágoras porque no conoce ningún ángulo.")
        ops = [_ok(f"No es correcto, porque en un triángulo rectángulo basta conocer los catetos: la rampa mide √({a}² + {b}²) = {num(c_pit, 0)} m.",
                   "El ángulo recto ya se conoce; Pitágoras no necesita otros ángulos."),
               Opcion(f"Es correcto, porque con catetos de {a} m y {b} m Pitágoras solo sirve si se conocen los tres ángulos.",
                      "Pitágoras usa solo los lados; el único ángulo necesario es el recto, que ya se sabe."),
               Opcion(f"Es correcto, porque la rampa es la hipotenusa y no se puede hallar sin el seno de un ángulo, aunque se sepa que mide más de {b} m.",
                      "La hipotenusa sí se halla con Pitágoras a partir de los catetos."),
               Opcion(f"No es correcto, porque la rampa mide {a} + {b} = {a + b} m, sumando los dos catetos.",
                      "Sumar los catetos no da la hipotenusa: hay que sumar sus cuadrados y sacar la raíz.")]
        datos = {"a": a, "b": b, "s": sit}
    return _q("pitagoras_aplicable", "AR", "AR3", enun, f"¿Es válido lo que hizo o dijo {nombre}?", ops, datos,
              contexto="Laboral u ocupacional")


@comprueba("pitagoras_aplicable")
def _c_pa(p):
    d = p.datos
    t = correcta(p).texto
    if d["s"] == "no_rectangulo":
        return d["g"] != 90 and t.startswith("No") and "90°" in t
    return t.startswith("No es correcto") and num(math.hypot(d["a"], d["b"]), 0) + " m" in t


@plantilla(nivel=3)
def semejanza_areas(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["fotos", "triangulos", "planos"])
    k = rng.choice([2, 3])
    nombre = rng.choice(NOMBRES)
    a, b = rng.choice([(10, 15), (9, 13), (6, 9), (12, 18)])
    A1 = a * b
    info = {"fotos": f"Una foto de {a} cm por {b} cm se amplía de modo que cada lado queda {k} veces más largo.",
            "triangulos": f"Un triángulo rectángulo de catetos {a} cm y {b} cm se agranda de modo que cada lado queda {k} veces más largo.",
            "planos": f"Un plano rectangular de {a} cm por {b} cm se vuelve a dibujar con cada medida {k} veces más grande."}[sit]
    A1 = A1 if sit != "triangulos" else Fraction(a * b, 2)
    A2 = A1 * k * k
    if Fraction(A1).denominator != 1:
        raise ValueError
    return _q("semejanza_areas", "AR", "AR3", info + f" {nombre} afirma que el área también queda {k} veces más grande.",
              f"¿Es correcta la afirmación de {nombre}?", [
                  _ok(f"No, porque el área pasa de {numf(A1)} cm² a {numf(A2)} cm², que es {k * k} veces la original.",
                      f"Si cada lado se multiplica por {k}, el área se multiplica por {k}² = {k * k}."),
                  Opcion(f"Sí, porque el área pasa de {numf(A1)} cm² a {numf(A1 * k)} cm², que es {k} veces la original.",
                         f"Multiplica el área por {k}; como cambian las dos medidas, el factor es {k * k}."),
                  Opcion(f"Sí, porque el perímetro también queda {k} veces más grande, y el área cambia igual que el perímetro.",
                         f"El perímetro se multiplica por {k}, pero el área se multiplica por {k * k}."),
                  Opcion(f"No, porque el área queda {k ** 3} veces más grande, al cambiar las tres medidas.",
                         f"Una figura plana tiene dos medidas, no tres: el factor del área es {k}²."),
              ], {"a": a, "b": b, "k": k, "s": sit}, contexto="Familiar o personal")


@comprueba("semejanza_areas")
def _c_sa(p):
    d = p.datos
    A1 = Fraction(d["a"] * d["b"], 2 if d["s"] == "triangulos" else 1)
    return correcta(p).texto.startswith("No") and f"a {numf(A1 * d['k'] ** 2)} cm²" in correcta(p).texto


@plantilla(nivel=2)
def suma_angulos_poligono(rng: random.Random) -> Pregunta:
    n = situacion(rng, [4, 5, 6])
    nombre = rng.choice(NOMBRES)
    real = 180 * (n - 2)
    nombre_pol = {4: "cuadrilátero", 5: "pentágono", 6: "hexágono"}[n]
    error = rng.choice(["180", "360n"])
    malo = 180 if error == "180" else 90 * n if n != 4 else 180 * n
    if malo == real:
        raise ValueError
    enun = f"{nombre} afirma que los ángulos interiores de cualquier {nombre_pol} suman {malo}°."
    return _q("suma_angulos_poligono", "AR", "AR2", enun, f"¿Es correcta la afirmación de {nombre}?", [
        _ok(f"No, porque un {nombre_pol} se divide en {n - 2} triángulos desde un vértice, y suman {n - 2} × 180° = {real}°.",
            f"Desde un vértice salen {n - 3} diagonales que forman {n - 2} triángulos de 180° cada uno."),
        Opcion(f"Sí, porque al trazar sus diagonales desde un vértice se forman triángulos que suman {malo}°.",
               f"Esos triángulos suman {real}°, no {malo}°."),
        Opcion(f"No, porque los ángulos de cualquier polígono siempre suman 360°, sin importar sus lados.",
               "360° es la suma de los ángulos exteriores, no de los interiores."),
        Opcion(f"Sí, porque cada ángulo del {nombre_pol} regular mide {numf(Fraction(malo, n))}° y hay {n} ángulos.",
               f"Cada ángulo de un {nombre_pol} regular mide {numf(Fraction(real, n))}°."),
    ], {"n": n, "malo": malo}, contexto="Matemático o científico", generico=False)


@comprueba("suma_angulos_poligono")
def _c_sap(p):
    n = p.datos["n"]
    return correcta(p).texto.startswith("No") and correcta(p).texto.endswith(f"= {180 * (n - 2)}°.") and p.datos["malo"] != 180 * (n - 2)
