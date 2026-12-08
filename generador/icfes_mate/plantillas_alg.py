"""Plantillas nuevas de Álgebra y cálculo.

Igual que en los otros módulos: los números los calcula Python, cada distractor sale de un error
real y al lado de cada plantilla va su comprobación independiente (@comprueba).
"""
from __future__ import annotations

import math
import random
import re
from fractions import Fraction

from . import figuras as F
from .base import NOMBRES, a_numero, comprueba, correcta, distintos, fr, numf, plantilla, situacion
from .modelo import Opcion, Pregunta, num, pct, pesos

ALG = "Álgebra y cálculo"


def _q(nombre, comp, evid, enunciado, pregunta, opciones, datos, contexto="Familiar o personal",
       generico=True, figura=None, tabla=None, contenido=ALG):
    return Pregunta(plantilla=nombre, competencia=comp, evidencia=evid, contenido=contenido, generico=generico,
                    contexto=contexto, enunciado=enunciado, pregunta=pregunta, opciones=opciones, figura=figura,
                    tabla=tabla, datos=datos)


def _ok(texto, just):
    return Opcion(texto, "Correcta. " + just, True)


def _completar(ok_op, cands, fmt, minimo=0):
    """Agrega distractores (valor, justificación) distintos entre sí y de la correcta."""
    ops, vistos = [ok_op], {ok_op.texto}
    for v, j in cands:
        t = fmt(v)
        if t not in vistos and v > minimo:
            vistos.add(t)
            ops.append(Opcion(t, j))
        if len(ops) == 4:
            return ops
    raise ValueError


# ------------------------------------------------------------------ 1. de palabras a expresión
@plantilla(nivel=1)
def expresion_verbal(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["helado", "parqueadero", "taxi", "plan_celular"])
    if sit == "helado":
        a, b = rng.randrange(2_500, 5_001, 500), rng.randrange(500, 1_501, 500)
        enun = (f"En una heladería, un cono cuesta {pesos(a)} y cada adición (salsa, chispas o fruta) cuesta {pesos(b)} más.")
        var = "x el número de adiciones y P el precio total"
    elif sit == "parqueadero":
        a, b = rng.randrange(1_000, 3_001, 500), rng.randrange(1_500, 4_001, 500)
        enun = (f"Un parqueadero cobra {pesos(a)} al entrar y {pesos(b)} por cada hora completa que el carro se quede.")
        var = "x el número de horas y P lo que se paga"
    elif sit == "taxi":
        a, b = rng.randrange(4_000, 6_001, 500), rng.randrange(800, 1_501, 100)
        enun = (f"En una ciudad, el taxi cobra un banderazo de {pesos(a)} y {pesos(b)} por cada kilómetro recorrido.")
        var = "x los kilómetros recorridos y P el valor de la carrera"
    else:
        a, b = rng.randrange(20_000, 45_001, 5_000), rng.randrange(2_000, 6_001, 1_000)
        enun = (f"Un plan de celular cuesta {pesos(a)} al mes e incluye pocas gigas; cada giga adicional cuesta {pesos(b)}.")
        var = "x las gigas adicionales y P el valor de la factura del mes"
    if a == b:
        raise ValueError

    def e(m, c):
        return f"P = {num(m)}x + {num(c)}"
    return _q("expresion_verbal", "IR", "IR2", enun, f"Si {var}, ¿cuál expresión permite calcular P?", [
        _ok(e(b, a), f"El valor fijo ({pesos(a)}) se paga una vez y {pesos(b)} se multiplica por x: P = {num(b)}x + {num(a)}."),
        Opcion(e(a, b), "Intercambia el valor fijo y el valor que se multiplica por x."),
        Opcion(f"P = {num(a + b)}x", f"Suma los dos valores y los multiplica por x; el valor fijo de {pesos(a)} no depende de x."),
        Opcion(f"P = {num(b)}x", f"Olvida el valor fijo de {pesos(a)}."),
    ], {"a": a, "b": b, "s": sit})


@comprueba("expresion_verbal")
def _c_ev(p):
    a, b = p.datos["a"], p.datos["b"]
    for x in (0, 1, 7):
        m = re.fullmatch(r"P = ([\d.]+)x \+ ([\d.]+)", correcta(p).texto)
        if not m or int(m.group(1).replace(".", "")) * x + int(m.group(2).replace(".", "")) != a + b * x:
            return False
    return True


# ------------------------------------------------------------------ 2. qué representa un número de la fórmula
@plantilla(nivel=2)
def interpretar_parametro(rng: random.Random) -> Pregunta:
    sit, cual = situacion(rng, [(s, c) for s in ("arriendo_bici", "tanque", "vendedor", "gimnasio") for c in ("pendiente", "fijo")])
    if sit == "arriendo_bici":
        m, b = rng.randrange(2_000, 5_001, 500), rng.randrange(3_000, 8_001, 1_000)
        formula, x, y = f"C = {num(m)}h + {num(b)}", "h, las horas de uso", "C, el costo en pesos"
        sig = {"pendiente": "el valor que se cobra por cada hora de uso", "fijo": "un valor fijo que se paga sin importar las horas"}
        malos = ["el costo total de una hora de uso", "el número de horas que se puede usar la bicicleta",
                 "el costo máximo que se puede pagar", "el descuento que se hace por cada hora"]
        enun = f"El costo de alquilar una bicicleta se calcula con la fórmula {formula}, donde {x} y {y}."
    elif sit == "tanque":
        m, b = rng.randrange(5, 21, 5), rng.randrange(300, 801, 50)
        formula, x, y = f"A = {num(b)} − {num(m)}t", "t, los minutos", "A, los litros de agua en el tanque"
        sig = {"pendiente": "los litros que salen del tanque en cada minuto", "fijo": "los litros de agua que había al comenzar"}
        malos = ["los minutos que tarda en vaciarse el tanque", "los litros que quedan al final", "la capacidad máxima de otro tanque",
                 "los litros que entran al tanque en cada minuto"]
        enun = f"Un tanque se está desocupando. El agua que queda se calcula con {formula}, donde {x} y {y}."
    elif sit == "vendedor":
        m, b = rng.randrange(5_000, 20_001, 1_000), rng.randrange(900_000, 1_400_001, 100_000)
        formula, x, y = f"S = {num(b)} + {num(m)}v", "v, las ventas del mes", "S, el salario en pesos"
        sig = {"pendiente": "lo que gana por cada venta que hace", "fijo": "el salario básico, aunque no venda nada"}
        malos = ["el salario de un mes con muchas ventas", "el número de ventas que debe hacer en el mes",
                 "lo que le descuentan por cada venta", "el salario máximo que puede ganar"]
        enun = f"El salario mensual de un vendedor se calcula con {formula}, donde {x} y {y}."
    else:
        m, b = rng.randrange(6_000, 15_001, 1_000), rng.randrange(20_000, 60_001, 5_000)
        formula, x, y = f"T = {num(m)}c + {num(b)}", "c, las clases tomadas en el mes", "T, el total a pagar"
        sig = {"pendiente": "el valor de cada clase", "fijo": "la inscripción, que se paga sin tomar clases"}
        malos = ["el total que se paga por una clase", "el número máximo de clases del mes", "el descuento por cada clase",
                 "el valor de la inscripción de todo el año"]
        enun = f"Lo que se paga en un gimnasio se calcula con {formula}, donde {x} y {y}."
    if m == b:
        raise ValueError
    numero = m if cual == "pendiente" else b
    otro = "fijo" if cual == "pendiente" else "pendiente"
    rng.shuffle(malos)
    malos = sorted(malos[:3], key=len, reverse=True)
    ops = [_ok(sig[cual].capitalize() + ".", f"En la fórmula, {num(numero)} {'multiplica a la variable' if cual == 'pendiente' else 'no depende de la variable'}: "
                                             f"por eso representa {sig[cual]}."),
           Opcion(sig[otro].capitalize() + ".", "Ese es el significado del otro número de la fórmula."),
           Opcion(malos[0].capitalize() + ".", f"{num(numero)} no es un total ni un máximo; hay que ver si multiplica a la variable o está solo."),
           Opcion(malos[1].capitalize() + ".", f"{num(numero)} no es un total ni un máximo; hay que ver si multiplica a la variable o está solo.")]
    if len(ops[0].texto) > 1.25 * max(len(o.texto) for o in ops[1:]):
        raise ValueError
    return _q("interpretar_parametro", "IR", "IR1", enun, f"En la fórmula, ¿qué representa el número {num(numero)}?", ops,
              {"m": m, "b": b, "c": cual, "s": sit}, contexto="Laboral u ocupacional")


@comprueba("interpretar_parametro")
def _c_ip(p):
    n = re.search(r"el número ([\d.]+)\?", p.pregunta).group(1)
    formula = re.search(r"(\w = [^,]+), donde", p.enunciado).group(1)
    multiplica = re.search(re.escape(n) + r"[a-z]\b", formula) is not None
    return ("cada" in correcta(p).texto.lower()) == multiplica


# ------------------------------------------------------------------ 3. qué crece linealmente
@plantilla(nivel=2)
def que_crece_linealmente(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["negocio", "planta", "carrera"])
    xs = [1, 2, 3, 4, 5]
    m = rng.randint(2, 9)
    b = rng.randint(1, 20)
    lineal = [m * x + b for x in xs]
    cuad = [x * x + rng.randint(1, 5) for x in xs]
    base = rng.randint(1, 3)
    dobla = [base * 2 ** x for x in xs]
    irregular = [lineal[0] + d for d in (0, m, 2 * m + 2, 3 * m + 1, 4 * m + 4)]
    nombres = {"negocio": ("Semana", ["Ventas", "Clientes", "Ganancia", "Pedidos"]),
               "planta": ("Semana", ["Altura", "Hojas", "Raíz", "Flores"]),
               "carrera": ("Minuto", ["Distancia A", "Distancia B", "Distancia C", "Distancia D"])}[sit]
    cols = [lineal, cuad, dobla, irregular]
    orden = list(range(4))
    rng.shuffle(orden)
    etiquetas = nombres[1]
    tabla = [[nombres[0], *map(str, xs)]] + [[etiquetas[k], *map(str, cols[orden[k]])] for k in range(4)]
    pos = {orden[k]: etiquetas[k] for k in range(4)}
    difs = [b2 - a2 for a2, b2 in zip(lineal, lineal[1:])]
    contexto_txt = {"negocio": "La tabla muestra cuatro registros de un negocio durante cinco semanas.",
                    "planta": "La tabla muestra cuatro medidas de una planta durante cinco semanas.",
                    "carrera": "La tabla muestra la distancia recorrida, en metros, por cuatro corredores cada minuto."}[sit]
    return _q("que_crece_linealmente", "IR", "IR1", contexto_txt,
              "¿Cuál de las cantidades aumenta siempre lo mismo de un dato al siguiente (crece de manera lineal)?", [
                  _ok(pos[0], f"Sus diferencias son siempre iguales: {', '.join(map(str, difs))}."),
                  Opcion(pos[1], "Sus aumentos son cada vez mayores (3, 5, 7, …): crece como un cuadrado, no de forma lineal."),
                  Opcion(pos[2], "Se duplica en cada paso: los aumentos son cada vez más grandes. Es crecimiento exponencial."),
                  Opcion(pos[3], "Aumenta casi lo mismo, pero no exactamente: sus diferencias no son iguales."),
              ], {"t": [c[1:] for c in tabla[1:]], "e": etiquetas, "s": sit}, tabla=tabla, contexto="Matemático o científico")


@comprueba("que_crece_linealmente")
def _c_cl(p):
    for fila in p.tabla[1:]:
        v = [int(x) for x in fila[1:]]
        d = {b - a for a, b in zip(v, v[1:])}
        if (len(d) == 1) != (fila[0] == correcta(p).texto):
            return False
    return True


# ------------------------------------------------------------------ 4. gráfica por tramos
@plantilla(nivel=2)
def grafica_tramos(rng: random.Random) -> Pregunta:
    sit, modo = situacion(rng, [(s, m) for s in ("bus", "ciclista", "caminante") for m in ("detenido", "mas_rapido")])
    while True:
        dur = [rng.choice([1, 2]) for _ in range(4)]
        quieto = rng.randrange(4)
        vel = [rng.choice([2, 4, 6, 8, 10]) for _ in range(4)]
        vel[quieto] = 0
        movs = [v for v in vel if v]
        if len(set(movs)) == len(movs) and len(movs) == 3:
            break
    xs, ys = [0], [0]
    for d, v in zip(dur, vel):
        xs.append(xs[-1] + d)
        ys.append(ys[-1] + v * d)
    unidad = {"bus": ("Tiempo (horas)", "Distancia (km)", "un bus intermunicipal", 10),
              "ciclista": ("Tiempo (horas)", "Distancia (km)", "una ciclista en una ruta", 2),
              "caminante": ("Tiempo (horas)", "Distancia (km)", "un grupo de caminantes", 1)}[sit]
    k = unidad[3]
    ys = [y * k for y in ys]
    tramos = [f"Entre {xs[t]} h y {xs[t + 1]} h" for t in range(4)]
    vel_real = [(ys[t + 1] - ys[t]) / (xs[t + 1] - xs[t]) for t in range(4)]
    dist = [ys[t + 1] - ys[t] for t in range(4)]
    if modo == "detenido":
        preg = "¿En qué intervalo de tiempo estuvo detenido?"
        k_ok = quieto
        expl = "Es el tramo horizontal: pasa el tiempo pero la distancia no cambia."
        just = "En ese tramo la distancia sí aumenta, así que estaba en movimiento."
    else:
        preg = "¿En qué intervalo de tiempo avanzó más rápido?"
        k_ok = vel_real.index(max(vel_real))
        if dist.index(max(dist)) == k_ok and len(set(dur)) > 1:
            pass
        expl = (f"La rapidez es distancia ÷ tiempo en cada tramo: " + ", ".join(f"{num(v)} km/h" for v in vel_real)
                + ". El tramo más inclinado es el más rápido.")
        just = "En ese tramo avanzó menos kilómetros por hora; hay que comparar la inclinación, no solo la distancia."
    ops = [_ok(tramos[k_ok], expl)] + [Opcion(tramos[t], just) for t in range(4) if t != k_ok]
    if modo == "mas_rapido" and vel_real.count(max(vel_real)) > 1:
        raise ValueError
    return _q("grafica_tramos", "IR", "IR1", f"La gráfica muestra la distancia recorrida por {unidad[2]} a lo largo del tiempo.",
              preg, ops, {"x": xs, "y": ys, "m": modo, "s": sit}, figura=F.tramos(xs, ys, unidad[0], unidad[1]),
              contexto="Comunitario o social")


@comprueba("grafica_tramos")
def _c_gt(p):
    xs, ys = p.datos["x"], p.datos["y"]
    pend = [(ys[t + 1] - ys[t]) / (xs[t + 1] - xs[t]) for t in range(len(xs) - 1)]
    k = pend.index(0) if p.datos["m"] == "detenido" else pend.index(max(pend))
    return correcta(p).texto == f"Entre {xs[k]} h y {xs[k + 1]} h"


# ------------------------------------------------------------------ 5. notación científica
@plantilla(nivel=1)
def notacion_cientifica(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["sol", "bacteria", "celulas", "virus"])
    a = rng.choice([Fraction(15, 10), Fraction(2), Fraction(25, 10), Fraction(34, 10), Fraction(48, 10), Fraction(6), Fraction(72, 10)])
    if sit == "sol":
        e = rng.choice([7, 8])
        enun = "La distancia promedio entre dos cuerpos del sistema solar es de {x} kilómetros."
    elif sit == "celulas":
        e = rng.choice([9, 10, 11])
        enun = "Se calcula que un órgano del cuerpo humano tiene {x} células."
    elif sit == "bacteria":
        e = rng.choice([-6, -7])
        enun = "Una bacteria mide aproximadamente {x} metros de largo."
    else:
        e = rng.choice([-8, -9])
        enun = "Un virus mide aproximadamente {x} metros de diámetro."
    valor = a * Fraction(10) ** e
    if e > 0:
        txt = num(int(valor))
    else:
        cifras = str(int(a * 10)) if a.denominator != 1 else str(int(a))
        txt = "0," + "0" * (-e - 1) + cifras

    def nc(m, k):
        return f"{numf(m)} × 10^{k}".replace("^-", "^−")
    return _q("notacion_cientifica", "IR", "IR2", enun.format(x=txt), "¿Cuál es este número escrito en notación científica?", [
        _ok(nc(a, e), f"Se corre la coma hasta dejar una sola cifra distinta de cero a la izquierda: {numf(a)}. "
                      f"La coma se movió {abs(e)} lugares, así que el exponente es {e}."),
        Opcion(nc(a, e + 1 if e > 0 else e - 1), "Cuenta un lugar de más al correr la coma."),
        Opcion(nc(a, -e), "El exponente tiene el signo contrario: los números grandes llevan exponente positivo "
                          "y los menores que 1, exponente negativo."),
        Opcion(nc(a * 10, e - 1),
               "Deja dos cifras antes de la coma; en notación científica debe quedar un número entre 1 y 10."),
    ], {"a": str(a), "e": e, "s": sit}, contexto="Matemático o científico", generico=False)


@comprueba("notacion_cientifica")
def _c_nc(p):
    m = re.fullmatch(r"([\d,]+) × 10\^(−?\d+)", correcta(p).texto)
    mant = Fraction(m.group(1).replace(",", "."))
    exp = int(m.group(2).replace("−", "-"))
    enun_num = re.search(r"de ([\d.,]+) (kilómetros|células|metros)", p.enunciado) or re.search(r"tiene ([\d.,]+) células", p.enunciado) \
        or re.search(r"aproximadamente ([\d,]+) metros", p.enunciado)
    valor = Fraction(enun_num.group(1).replace(".", "").replace(",", "."))
    return 1 <= mant < 10 and mant * Fraction(10) ** exp == valor


# ------------------------------------------------------------------ 6. crecimiento que se duplica
@plantilla(nivel=2)
def crecimiento_duplica(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["bacterias", "seguidores", "rumor", "algas"])
    n0 = rng.choice([50, 100, 200, 300, 500])
    h = rng.choice([2, 3, 4])
    k = rng.randint(3, 6)
    t = h * k
    info = {"bacterias": (f"En un laboratorio hay {num(n0)} bacterias y la cantidad se duplica cada {h} horas.",
                          f"¿Cuántas bacterias habrá dentro de {t} horas?", "horas"),
            "seguidores": (f"Una página de un emprendimiento tiene {num(n0)} seguidores y la cantidad se duplica cada {h} semanas.",
                           f"Si sigue así, ¿cuántos seguidores tendrá dentro de {t} semanas?", "semanas"),
            "rumor": (f"Un rumor lo conocen {num(n0)} personas y la cantidad se duplica cada {h} horas.",
                      f"¿Cuántas personas lo conocerán dentro de {t} horas?", "horas"),
            "algas": (f"En un estanque hay {num(n0)} m² cubiertos de algas y el área cubierta se duplica cada {h} días.",
                      f"¿Cuántos m² estarán cubiertos dentro de {t} días?", "días")}[sit]
    ok = n0 * 2 ** k
    cands = [(n0 * 2 * k, f"Multiplica por 2 una sola vez por cada periodo y suma: {num(n0)} × 2 × {k}; el crecimiento es multiplicativo."),
             (n0 * 2 ** t, f"Duplica cada unidad de tiempo ({t} veces); solo se duplica cada {h} {info[2]}, es decir, {k} veces."),
             (n0 + n0 * k, f"Suma {num(n0)} en cada periodo, como si aumentara siempre lo mismo."),
             (n0 * 2 ** (k - 1), f"Duplica {k - 1} veces; en {t} {info[2]} hay {k} periodos de {h}.")]
    fmt = (lambda v: f"{num(v)} m²") if sit == "algas" else num
    return _q("crecimiento_duplica", "FE", "FE3", info[0], info[1],
              _completar(_ok(fmt(ok), f"En {t} {info[2]} hay {t} ÷ {h} = {k} periodos; se multiplica {k} veces por 2: "
                                      f"{num(n0)} × 2^{k} = {num(ok)}."), cands, fmt),
              {"n0": n0, "h": h, "t": t, "s": sit}, contexto="Matemático o científico")


@comprueba("crecimiento_duplica")
def _c_cd(p):
    d = p.datos
    v = d["n0"]
    for _ in range(d["t"] // d["h"]):
        v *= 2
    return a_numero(correcta(p).texto) == v


# ------------------------------------------------------------------ 7. ahorro que se duplica (suma de potencias)
@plantilla(nivel=3)
def ahorro_duplicado(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["alcancia", "granos", "flexiones"])
    n = rng.randint(5, 9)
    a = rng.choice([100, 200, 500, 1000]) if sit == "alcancia" else rng.choice([1, 2, 3])
    nombre = rng.choice(NOMBRES)
    info = {"alcancia": (f"{nombre} decide ahorrar: el primer día guarda {pesos(a)} en una alcancía y cada día siguiente guarda el doble "
                         "de lo que guardó el día anterior.", f"¿Cuánto dinero habrá en la alcancía al terminar el día {n}?", pesos),
            "granos": (f"Un agricultor siembra {a} semillas el primer día y cada día siguiente siembra el doble que el día anterior.",
                       f"¿Cuántas semillas habrá sembrado en total al terminar el día {n}?", num),
            "flexiones": (f"{nombre} hace {a} flexiones el primer día de entrenamiento y cada día siguiente hace el doble que el anterior.",
                          f"¿Cuántas flexiones habrá hecho en total al terminar el día {n}?", num)}[sit]
    enun, preg, fmt = info
    ok = a * (2 ** n - 1)
    cands = [(a * 2 ** (n - 1), f"Es solo lo del día {n}, no el total acumulado."),
             (a * 2 ** n, f"Calcula {fmt(a)} × 2^{n}; el total es {fmt(a)} × (2^{n} − 1), porque el primer día no se duplica."),
             (a * 2 * n, "Suma el doble de lo inicial cada día, como si aumentara siempre lo mismo."),
             (a * n, "Supone que cada día se guarda lo mismo que el primero.")]
    serie = " + ".join(fmt(a * 2 ** k) for k in range(n)) if n <= 6 else " + ".join(fmt(a * 2 ** k) for k in range(3)) + " + … + " + fmt(a * 2 ** (n - 1))
    return _q("ahorro_duplicado", "FE", "FE1", enun, preg,
              _completar(_ok(fmt(ok), f"Se suman todos los días: {serie} = {fmt(ok)}."), cands, fmt),
              {"a": a, "n": n, "s": sit})


@comprueba("ahorro_duplicado")
def _c_ad(p):
    d = p.datos
    return a_numero(correcta(p).texto) == sum(d["a"] * 2 ** k for k in range(d["n"]))


# ------------------------------------------------------------------ 8. interés simple y compuesto
@plantilla(nivel=2)
def interes_simple(rng: random.Random) -> Pregunta:
    sit, modo = situacion(rng, [(s, m) for s in ("cdt", "prestamo", "cooperativa") for m in ("interes", "total")])
    c = rng.randrange(1_000_000, 5_000_001, 500_000)
    r = rng.choice([1, 2, 3])
    t = rng.randint(4, 12)
    i = c * r * t // 100
    info = {"cdt": f"Una persona invierte {pesos(c)} en un ahorro que paga un interés simple del {r} % mensual durante {t} meses.",
            "prestamo": f"Una tienda presta {pesos(c)} con un interés simple del {r} % mensual, para pagar en {t} meses.",
            "cooperativa": f"Una cooperativa paga un interés simple del {r} % mensual. Un socio ahorra {pesos(c)} durante {t} meses."}[sit]
    if modo == "interes":
        preg = "¿Cuánto dinero se genera solo por intereses al final del plazo?"
        ok = i
        cands = [(c * r // 100, "Es el interés de un solo mes."), (c + i, "Es el total (capital más intereses), no solo los intereses."),
                 (c * r * t // 10, f"Usa {r * 10} % en lugar de {r} % (corre la coma un lugar).")]
        expl = f"Interés = {pesos(c)} × {r}/100 × {t} = {pesos(i)}."
    else:
        preg = "¿Cuánto dinero habrá en total al final del plazo (capital más intereses)?"
        ok = c + i
        cands = [(i, "Son solo los intereses; falta sumar el capital."),
                 (c + c * r // 100, "Suma el interés de un solo mes."),
                 (round(c * (1 + r / 100) ** t), "Calcula interés compuesto; aquí el interés es simple (siempre sobre el capital inicial).")]
        expl = f"Interés = {pesos(c)} × {r}/100 × {t} = {pesos(i)}; total = {pesos(c)} + {pesos(i)} = {pesos(ok)}."
    return _q("interes_simple", "FE", "FE3", info, preg, _completar(_ok(pesos(ok), expl), cands, pesos),
              {"c": c, "r": r, "t": t, "m": modo, "s": sit})


@comprueba("interes_simple")
def _c_is(p):
    d = p.datos
    interes = sum(d["c"] * d["r"] / 100 for _ in range(d["t"]))
    return math.isclose(a_numero(correcta(p).texto), interes if d["m"] == "interes" else d["c"] + interes)


@plantilla(nivel=3)
def interes_compuesto(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["ahorro", "deuda", "poblacion"])
    c = rng.choice([1_000_000, 2_000_000, 4_000_000, 5_000_000]) if sit != "poblacion" else rng.choice([10_000, 20_000, 40_000])
    r = rng.choice([5, 10, 20])
    t = rng.choice([2, 3])
    ok = Fraction(c) * Fraction(100 + r, 100) ** t
    simple = c + c * r * t // 100
    if ok.denominator != 1:
        raise ValueError
    fmt = num if sit == "poblacion" else pesos
    info = {"ahorro": (f"Un banco paga un interés compuesto del {r} % anual. Una persona deposita {pesos(c)} y no retira nada.",
                       f"¿Cuánto dinero tendrá al cabo de {t} años?"),
            "deuda": (f"Una deuda de {pesos(c)} crece con un interés compuesto del {r} % anual y no se hace ningún pago.",
                      f"¿A cuánto llegará la deuda al cabo de {t} años?"),
            "poblacion": (f"Un municipio tiene {num(c)} habitantes y su población crece un {r} % cada año sobre la del año anterior.",
                          f"¿Cuántos habitantes tendrá dentro de {t} años?")}[sit]
    cands = [(simple, f"Calcula el {r} % siempre sobre el valor inicial (interés simple); aquí cada año se calcula sobre el valor del año anterior."),
             (c * (100 + r * t) // 100 + c * r // 100, "Suma un año de más de intereses simples."),
             (int(Fraction(c) * Fraction(100 + r, 100) ** (t - 1)), f"Aplica el aumento solo {t - 1} veces."),
             (int(Fraction(c) * Fraction(100 + r * t, 100) ** t), "Multiplica por el porcentaje total en cada año.")]
    pasos = " × ".join([fmt(c)] + [num((100 + r) / 100, 2)] * t)
    return _q("interes_compuesto", "FE", "FE3", info[0], info[1],
              _completar(_ok(fmt(ok), f"Cada año se multiplica por {num((100 + r) / 100, 2)}: {pasos} = {fmt(ok)}."), cands, fmt),
              {"c": c, "r": r, "t": t, "s": sit})


@comprueba("interes_compuesto")
def _c_ic(p):
    d = p.datos
    v = d["c"]
    for _ in range(d["t"]):
        v = v + v * d["r"] / 100
    return math.isclose(a_numero(correcta(p).texto), v)


# ------------------------------------------------------------------ 9. conversión de unidades de rapidez y caudal
@plantilla(nivel=2)
def conversion_rapidez(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["kmh_ms", "ms_kmh", "descarga", "caudal"])
    if sit == "kmh_ms":
        v = rng.choice([18, 36, 54, 72, 90, 108])
        ok = Fraction(v * 1000, 3600)
        enun = f"Un bus viaja por la carretera a {v} km/h."
        preg = "¿A cuántos metros por segundo equivale esa rapidez?"
        cands = [(Fraction(v * 3600, 1000), "Multiplica por 3.600 y divide entre 1.000: invierte la conversión."),
                 (Fraction(v * 1000, 60), "Divide entre 60; una hora tiene 3.600 segundos, no 60."),
                 (Fraction(v, 3600), "Divide entre 3.600 pero olvida pasar los kilómetros a metros."),
                 (Fraction(v, 36), "Divide entre 36; el factor de conversión es 3,6.")]
        fmt = lambda x: f"{numf(x)} m/s"  # noqa: E731
        expl = f"{v} km/h = {v} × 1.000 m ÷ 3.600 s = {numf(ok)} m/s."
        datos = {"s": sit, "v": v}
    elif sit == "ms_kmh":
        v = rng.choice([5, 10, 15, 20, 25, 30])
        ok = Fraction(v * 3600, 1000)
        enun = f"Una atleta de velocidad corre a {v} m/s en su mejor momento." if v <= 10 else f"Un carro avanza a {v} m/s."
        preg = "¿A cuántos kilómetros por hora equivale esa rapidez?"
        cands = [(Fraction(v * 1000, 3600), "Divide entre 3,6; para pasar de m/s a km/h se multiplica por 3,6."),
                 (Fraction(v * 60, 1000), "Multiplica por 60; una hora tiene 3.600 segundos."),
                 (Fraction(v * 3600), "Pasa los segundos a horas pero olvida pasar los metros a kilómetros."),
                 (Fraction(v * 36), "Multiplica por 36; el factor de conversión es 3,6.")]
        fmt = lambda x: f"{numf(x)} km/h"  # noqa: E731
        expl = f"{v} m/s = {v} × 3.600 ÷ 1.000 = {numf(ok)} km/h."
        datos = {"s": sit, "v": v}
    elif sit == "descarga":
        mb = rng.choice([150, 300, 450, 600, 900])
        vel = rng.choice([500, 750, 1000, 1500])
        ok = Fraction(mb * 1000, vel)
        if ok.denominator != 1:
            raise ValueError
        enun = f"Un archivo pesa {mb} MB y se descarga a una velocidad de {vel} KB por segundo (1 MB = 1.000 KB)."
        preg = "¿Cuántos segundos tarda la descarga?"
        cands = [(Fraction(mb, vel), "Divide sin pasar los MB a KB."),
                 (Fraction(mb * 1000, vel * 60), "Convierte a minutos; la pregunta pide segundos."),
                 (Fraction(mb * 1024, vel), "Usa 1 MB = 1.024 KB; el enunciado dice que 1 MB = 1.000 KB."),
                 (Fraction(mb * 100, vel), "Usa 1 MB = 100 KB; el enunciado dice que 1 MB = 1.000 KB.")]
        fmt = lambda x: f"{numf(x)} segundos"  # noqa: E731
        expl = f"{mb} MB = {num(mb * 1000)} KB; {num(mb * 1000)} ÷ {vel} = {numf(ok)} segundos."
        datos = {"s": sit, "mb": mb, "vel": vel}
    else:
        q = rng.choice([12, 15, 20, 25, 30])
        ok = Fraction(q * 60)
        enun = f"Por una manguera salen {q} litros de agua por minuto."
        preg = "¿Cuántos litros salen en una hora?"
        cands = [(Fraction(q * 100), "Multiplica por 100; una hora tiene 60 minutos."),
                 (Fraction(q, 60), "Divide entre 60 en lugar de multiplicar."),
                 (Fraction(q * 3600), "Multiplica por 3.600 (segundos de una hora); el caudal está por minuto.")]
        fmt = lambda x: f"{numf(x)} litros"  # noqa: E731
        expl = f"En una hora hay 60 minutos: {q} × 60 = {numf(ok)} litros."
        datos = {"s": sit, "q": q}
    return _q("conversion_rapidez", "FE", "FE3", enun, preg,
              _completar(_ok(fmt(ok), expl), [(c, j) for c, j in cands if (c * 100).denominator == 1], fmt),
              datos, contexto="Matemático o científico")


@comprueba("conversion_rapidez")
def _c_cr2(p):
    d = p.datos
    esperado = {"kmh_ms": lambda: d.get("v", 0) / 3.6, "ms_kmh": lambda: d.get("v", 0) * 3.6,
                "descarga": lambda: d.get("mb", 0) * 1000 / max(d.get("vel", 1), 1), "caudal": lambda: d.get("q", 0) * 60}[d["s"]]()
    return math.isclose(a_numero(correcta(p).texto), esperado, abs_tol=0.006)


# ------------------------------------------------------------------ 10. conversión de monedas
@plantilla(nivel=2)
def conversion_moneda(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["dolares_pesos", "euros_dolares", "pesos_dolares"])
    tasa_usd = rng.randrange(3_800, 4_401, 100)
    if sit == "dolares_pesos":
        x = rng.choice([50, 80, 120, 150, 200, 250])
        ok = x * tasa_usd
        enun = f"Un turista quiere cambiar {x} dólares. En una casa de cambio, 1 dólar se paga a {pesos(tasa_usd)}."
        preg = "¿Cuántos pesos recibe?"
        cands = [(Fraction(x, tasa_usd) * 1000, "Divide en lugar de multiplicar."), (tasa_usd + x, "Suma la tasa y la cantidad de dólares."),
                 (x * (tasa_usd - 100), "Usa una tasa equivocada, 100 pesos menos.")]
        fmt = pesos
        expl = f"{x} × {pesos(tasa_usd)} = {pesos(ok)}."
        datos = {"s": sit, "x": x, "t": tasa_usd}
    elif sit == "euros_dolares":
        tasa_eur = tasa_usd + rng.randrange(300, 801, 100)
        x = rng.choice([100, 200, 300, 400])
        ok = Fraction(x * tasa_eur, tasa_usd)
        if (ok * 100).denominator != 1:
            raise ValueError
        enun = (f"En una casa de cambio, 1 euro se paga a {pesos(tasa_eur)} y 1 dólar a {pesos(tasa_usd)}. Una persona cambia {x} euros "
                "a pesos y luego todos esos pesos a dólares.")
        preg = "¿Cuántos dólares recibe?"
        cands = [(Fraction(x * tasa_usd, tasa_eur), "Invierte la razón: multiplica por la tasa del dólar y divide entre la del euro."),
                 (Fraction(x), "Supone que un euro vale lo mismo que un dólar."),
                 (Fraction(x * tasa_eur), "Se queda en pesos; falta dividir entre la tasa del dólar.")]
        fmt = lambda v: f"{numf(v)} dólares"  # noqa: E731
        expl = f"{x} euros = {x} × {pesos(tasa_eur)} = {pesos(x * tasa_eur)}; ÷ {pesos(tasa_usd)} = {numf(ok)} dólares."
        datos = {"s": sit, "x": x, "te": tasa_eur, "tu": tasa_usd}
    else:
        x = tasa_usd * rng.choice([20, 30, 40, 60, 75])
        ok = Fraction(x, tasa_usd)
        enun = f"Una persona tiene {pesos(x)} para comprar dólares. Cada dólar cuesta {pesos(tasa_usd)}."
        preg = "¿Cuántos dólares puede comprar?"
        cands = [(Fraction(x * tasa_usd), "Multiplica en lugar de dividir."), (Fraction(x, 1000), "Divide entre 1.000; hay que dividir entre el precio del dólar."),
                 (ok * 10, "Corre la coma un lugar al dividir.")]
        fmt = lambda v: f"{numf(v)} dólares"  # noqa: E731
        expl = f"{pesos(x)} ÷ {pesos(tasa_usd)} = {numf(ok)} dólares."
        datos = {"s": sit, "x": x, "t": tasa_usd}
    return _q("conversion_moneda", "FE", "FE3", enun, preg,
              _completar(_ok(fmt(ok), expl), [(Fraction(c), j) for c, j in cands], fmt), datos)


@comprueba("conversion_moneda")
def _c_cm(p):
    d = p.datos
    if d["s"] == "dolares_pesos":
        e = d["x"] * d["t"]
    elif d["s"] == "euros_dolares":
        e = d["x"] * d["te"] / d["tu"]
    else:
        e = d["x"] / d["t"]
    return math.isclose(a_numero(correcta(p).texto), e, abs_tol=0.006)


# ------------------------------------------------------------------ 11. proporcionalidad directa (receta)
@plantilla(nivel=1)
def proporcion_directa(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["arepas", "cemento", "abono", "pintura"])
    n1 = rng.choice([4, 5, 6, 8])
    n2 = rng.choice([t for t in (10, 12, 15, 18, 20, 24, 30) if t != n1])
    q1 = rng.randrange(2, 13) * 50 if sit in ("arepas", "abono") else rng.randrange(2, 13)
    ok = Fraction(q1 * n2, n1)
    if (ok * 10).denominator != 1:
        raise ValueError
    info = {"arepas": (f"Para hacer arepas para {n1} personas se necesitan {q1} gramos de harina.",
                       f"¿Cuántos gramos de harina se necesitan para {n2} personas?", "gramos"),
            "cemento": (f"Para pegar {n1} metros cuadrados de baldosa se usan {q1} bultos de pegante.",
                        f"¿Cuántos bultos se necesitan para {n2} metros cuadrados?", "bultos"),
            "abono": (f"Para abonar {n1} árboles de mango se usan {q1} gramos de abono.",
                      f"¿Cuántos gramos se necesitan para {n2} árboles?", "gramos"),
            "pintura": (f"Para pintar {n1} sillas se gastan {q1} litros de pintura.",
                        f"¿Cuántos litros se necesitan para pintar {n2} sillas?", "litros")}[sit]
    u = info[2]
    fmt = lambda v: f"{numf(v)} {u}"  # noqa: E731
    cands = [(Fraction(q1 * n1, n2), f"Plantea la regla de tres al revés ({q1} × {n1} ÷ {n2})."),
             (Fraction(q1 + n2 - n1), f"Suma la diferencia ({n2} − {n1}) a la cantidad; la relación es multiplicativa."),
             (Fraction(q1 * n2), f"Multiplica por {n2} pero olvida dividir entre {n1}.")]
    return _q("proporcion_directa", "FE", "FE3", info[0], info[1],
              _completar(_ok(fmt(ok), f"Por cada unidad se necesitan {q1} ÷ {n1}; para {n2}: {q1} × {n2} ÷ {n1} = {numf(ok)} {u}."),
                         [(c, j) for c, j in cands if (c * 10).denominator == 1], fmt),
              {"n1": n1, "n2": n2, "q1": q1, "s": sit}, contexto="Laboral u ocupacional")


@comprueba("proporcion_directa")
def _c_pd(p):
    d = p.datos
    return math.isclose(a_numero(correcta(p).texto), d["q1"] / d["n1"] * d["n2"])


# ------------------------------------------------------------------ 12. ecuación con edades
@plantilla(nivel=3)
def ecuacion_edades(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["triple_futuro", "doble_suma", "diferencia"])
    nombre1, nombre2 = rng.sample(NOMBRES, 2)
    if sit == "triple_futuro":
        hijo = rng.randint(4, 12)
        k = 3
        madre = k * hijo
        t = rng.randint(3, 10)
        enun = (f"La edad de la mamá de {nombre1} es el triple de la edad de {nombre1}. Dentro de {t} años, la suma de sus edades será "
                f"{madre + hijo + 2 * t}.")
        preg = f"¿Cuántos años tiene {nombre1} hoy?"
        ok = hijo
        s = madre + hijo + 2 * t
        cands = [(Fraction(s, 4), "Divide la suma entre 4 sin restar los años que cada uno cumple en ese tiempo."),
                 (Fraction(s - t, 4), "Resta los años futuros una sola vez; hay que restarlos por cada persona."),
                 (Fraction(s - 2 * t, 3), "Divide entre 3; la suma de x y 3x es 4x.")]
        expl = f"x + 3x + 2 × {t} = {s}; 4x = {s - 2 * t}; x = {hijo}."
        datos = {"s": sit, "h": hijo, "t": t, "S": s}
    elif sit == "doble_suma":
        b = rng.randint(8, 20)
        a = 2 * b
        s = a + b
        enun = f"{nombre1} tiene el doble de la edad de {nombre2}, y entre los dos suman {s} años."
        preg = f"¿Cuántos años tiene {nombre1}?"
        ok = a
        cands = [(b, f"Es la edad de {nombre2}, no la de {nombre1}."), (Fraction(s, 2), "Reparte la suma en partes iguales."),
                 (Fraction(2 * s, 2) - 2, "Plantea 2x = suma, olvidando la edad de la otra persona.")]
        expl = f"Si {nombre2} tiene x años, x + 2x = {s}, así que x = {b} y {nombre1} tiene {a}."
        datos = {"s": sit, "a": a, "b": b, "S": s}
    else:
        b = rng.randint(10, 25)
        d = rng.randint(3, 9)
        a = b + d
        s = a + b
        enun = f"{nombre1} es {d} años mayor que {nombre2}, y entre los dos suman {s} años."
        preg = f"¿Cuántos años tiene {nombre2}?"
        ok = b
        cands = [(a, f"Es la edad de {nombre1}, no la de {nombre2}."), (Fraction(s, 2), "Reparte la suma en partes iguales e ignora la diferencia."),
                 (s - d, f"Resta la diferencia pero no divide entre 2.")]
        expl = f"x + (x + {d}) = {s}; 2x = {s - d}; x = {b}."
        datos = {"s": sit, "a": a, "b": b, "S": s, "d": d}
    fmt = lambda v: f"{numf(v)} años"  # noqa: E731
    return _q("ecuacion_edades", "FE", "FE1", enun, preg,
              _completar(_ok(fmt(ok), expl), [(c, j) for c, j in cands if (Fraction(c) * 10).denominator == 1], fmt), datos)


@comprueba("ecuacion_edades")
def _c_ee(p):
    d = p.datos
    x = a_numero(correcta(p).texto)
    if d["s"] == "triple_futuro":
        return x + 3 * x + 2 * d["t"] == d["S"]
    if d["s"] == "doble_suma":
        return x / 2 + x == d["S"]
    return x + x + d["d"] == d["S"]


# ------------------------------------------------------------------ 13. punto de equilibrio
@plantilla(nivel=3)
def punto_equilibrio(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["empanadas", "camisetas", "manillas"])
    p_unit = {"empanadas": rng.randrange(2_000, 3_501, 500), "camisetas": rng.randrange(25_000, 40_001, 5_000),
              "manillas": rng.randrange(5_000, 12_001, 1_000)}[sit]
    c_unit = p_unit - {"empanadas": rng.choice([500, 1_000]), "camisetas": rng.choice([5_000, 10_000]),
                       "manillas": rng.choice([2_000, 3_000, 4_000])}[sit]
    ganancia = p_unit - c_unit
    x = rng.randint(20, 120)
    fijo = ganancia * x
    info = {"empanadas": "un puesto de empanadas", "camisetas": "un taller que estampa camisetas", "manillas": "un emprendimiento de manillas"}[sit]
    enun = (f"En {info}, los gastos fijos del mes son {pesos(fijo)}. Producir cada unidad cuesta {pesos(c_unit)} y se vende a "
            f"{pesos(p_unit)}.")
    cands = [(Fraction(fijo, p_unit), "Divide los gastos fijos entre el precio de venta; cada unidad solo deja la diferencia "
                                      f"{pesos(p_unit)} − {pesos(c_unit)}."),
             (Fraction(fijo, c_unit), "Divide entre el costo de producir cada unidad."),
             (Fraction(fijo, p_unit + c_unit), "Suma el precio y el costo; hay que restarlos.")]
    return _q("punto_equilibrio", "FE", "FE3", enun, "¿Cuántas unidades debe vender en el mes para no perder ni ganar dinero?",
              _completar(_ok(num(x), f"Cada unidad deja {pesos(p_unit)} − {pesos(c_unit)} = {pesos(ganancia)} para cubrir los gastos fijos: "
                                     f"{pesos(fijo)} ÷ {pesos(ganancia)} = {x}."),
                         [(math.ceil(c), j + " (Redondea hacia arriba.)") for c, j in cands], num),
              {"f": fijo, "p": p_unit, "c": c_unit, "s": sit}, contexto="Laboral u ocupacional")


@comprueba("punto_equilibrio")
def _c_pe2(p):
    d = p.datos
    x = a_numero(correcta(p).texto)
    return x * d["p"] - (d["f"] + x * d["c"]) == 0


# ------------------------------------------------------------------ 14. fracciones de un total
@plantilla(nivel=2)
def fracciones_de_total(rng: random.Random) -> Pregunta:
    sit, modo = situacion(rng, [(s, m) for s in ("pintura", "terreno", "sueldo") for m in ("queda_fraccion", "queda_cantidad")])
    a, b = rng.sample([Fraction(1, 2), Fraction(1, 3), Fraction(1, 4), Fraction(1, 5), Fraction(1, 6), Fraction(2, 5)], 2)
    if a + b >= 1:
        raise ValueError
    total = {"pintura": rng.choice([12, 24, 30, 60]), "terreno": rng.choice([600, 1200, 1800, 2400]),
             "sueldo": rng.choice([1_200_000, 1_800_000, 2_400_000, 3_000_000])}[sit]
    queda = 1 - a - b
    if (total * queda).denominator != 1 or (total * a).denominator != 1 or (total * b).denominator != 1:
        raise ValueError
    info = {"pintura": (f"Un pintor compró {total} litros de pintura. Usó {fr(a)} de la pintura en la fachada y {fr(b)} en las rejas.", "litros"),
            "terreno": (f"Una finca tiene {num(total)} m². Se sembró {fr(a)} del terreno con plátano y {fr(b)} con yuca.", "m²"),
            "sueldo": (f"Una persona gana {pesos(total)} al mes. Gasta {fr(a)} en arriendo y {fr(b)} en mercado.", "pesos")}[sit]
    enun, u = info
    if modo == "queda_fraccion":
        preg = "¿Qué fracción del total queda?"
        ok = queda
        cands = [(Fraction(1) - Fraction(a.numerator + b.numerator, a.denominator + b.denominator),
                  "Suma las fracciones sumando numeradores y denominadores; hay que buscar un denominador común."),
                 (a + b, "Es lo que se usó, no lo que queda."), (1 - a * b, "Multiplica las fracciones en lugar de sumarlas.")]
        fmt = fr
        expl = f"Se usó {fr(a)} + {fr(b)} = {fr(a + b)}; queda 1 − {fr(a + b)} = {fr(queda)}."
    else:
        preg = {"pintura": "¿Cuántos litros de pintura quedan?", "terreno": "¿Cuántos m² quedan sin sembrar?",
                "sueldo": "¿Cuánto dinero le queda?"}[sit]
        ok = total * queda
        cands = [(total * (a + b), "Es lo que se usó, no lo que queda."),
                 (total * (1 - Fraction(a.numerator + b.numerator, a.denominator + b.denominator)),
                  "Suma las fracciones sumando numeradores y denominadores."),
                 (total * (1 - a) * (1 - b), "Calcula la segunda fracción sobre lo que quedaba, pero las dos son del total.")]
        fmt = pesos if sit == "sueldo" else (lambda v: f"{numf(v)} {u}")
        expl = f"Queda 1 − {fr(a)} − {fr(b)} = {fr(queda)} del total: {fr(queda)} × {num(total)} = {numf(ok)}."
    cands = [(c, j) for c, j in cands if c > 0 and (modo == "queda_fraccion" or (Fraction(c) * 100).denominator == 1)]
    return _q("fracciones_de_total", "FE", "FE3", enun, preg, _completar(_ok(fmt(ok), expl), cands, fmt),
              {"a": str(a), "b": str(b), "t": total, "m": modo, "s": sit})


@comprueba("fracciones_de_total")
def _c_ft(p):
    d = p.datos
    queda = 1 - Fraction(d["a"]) - Fraction(d["b"])
    if d["m"] == "queda_fraccion":
        return Fraction(correcta(p).texto) == queda
    return math.isclose(a_numero(correcta(p).texto), float(d["t"] * queda))


# ------------------------------------------------------------------ 15. lanzamiento vertical (cuadrática)
@plantilla(nivel=3)
def cuadratica_altura(rng: random.Random) -> Pregunta:
    sit, modo = situacion(rng, [(s, m) for s in ("balon", "cohete") for m in ("maxima", "vuelve")])
    v = rng.choice([10, 20, 30, 40])
    formula = f"h = {v}t − 5t²"
    cosa = "un balón lanzado hacia arriba" if sit == "balon" else "un cohete de agua lanzado en una feria de la ciencia"
    enun = f"La altura, en metros, de {cosa} se calcula con {formula}, donde t son los segundos desde el lanzamiento."
    tmax = Fraction(v, 10)
    hmax = v * tmax - 5 * tmax ** 2
    if modo == "maxima":
        preg = "¿Cuál es la altura máxima que alcanza?"
        ok = hmax
        cands = [(Fraction(v), "Toma el coeficiente de t como si fuera la altura máxima."),
                 (v * Fraction(v, 5) - 5 * Fraction(v, 5) ** 2 + 1 if False else Fraction(v * v, 10), "Calcula v²/10 en lugar de v²/20; olvida restar el término 5t²."),
                 (tmax, "Es el tiempo en que alcanza la altura máxima, no la altura.")]
        fmt = lambda x: f"{numf(x)} m"  # noqa: E731
        expl = f"La altura máxima ocurre en t = {v} ÷ 10 = {numf(tmax)} s; h = {v} × {numf(tmax)} − 5 × {numf(tmax)}² = {numf(hmax)} m."
    else:
        preg = "¿Cuántos segundos después del lanzamiento vuelve al suelo?"
        ok = Fraction(v, 5)
        cands = [(tmax, "Es el tiempo en que llega a la altura máxima; tarda lo mismo en bajar."),
                 (Fraction(v), "Iguala v a cero en lugar de h."), (hmax, "Es la altura máxima, no el tiempo.")]
        fmt = lambda x: f"{numf(x)} segundos"  # noqa: E731
        expl = f"Vuelve al suelo cuando h = 0: t({v} − 5t) = 0, así que t = 0 o t = {v} ÷ 5 = {numf(ok)} s."
    return _q("cuadratica_altura", "FE", "FE3", enun, preg, _completar(_ok(fmt(ok), expl), cands, fmt),
              {"v": v, "m": modo, "s": sit}, contexto="Matemático o científico", generico=False)


@comprueba("cuadratica_altura")
def _c_ca(p):
    v = p.datos["v"]
    ts = [Fraction(k, 100) for k in range(0, 100 * v + 1)]
    hs = [v * t - 5 * t * t for t in ts]
    if p.datos["m"] == "maxima":
        return math.isclose(a_numero(correcta(p).texto), float(max(hs)))
    regreso = next(t for t, h in zip(ts[1:], hs[1:]) if h <= 0)
    return math.isclose(a_numero(correcta(p).texto), float(regreso))


# ------------------------------------------------------------------ 16. distancia, rapidez y tiempo
@plantilla(nivel=2)
def distancia_tiempo(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["distancia", "tiempo", "rapidez"])
    v = rng.choice([40, 50, 60, 70, 80, 90])
    minutos = rng.choice([30, 45, 90, 105, 150])
    d = Fraction(v * minutos, 60)
    if d.denominator != 1:
        raise ValueError
    d = int(d)
    if sit == "distancia":
        enun = f"Un bus viaja a una rapidez constante de {v} km/h durante {minutos} minutos."
        preg = "¿Qué distancia recorre?"
        ok = Fraction(d)
        cands = [(Fraction(v * minutos), "Multiplica los km/h por los minutos sin pasar los minutos a horas."),
                 (Fraction(v * minutos, 100), "Divide los minutos entre 100; una hora tiene 60 minutos."),
                 (Fraction(v, minutos) * 60, "Divide la rapidez entre el tiempo.")]
        fmt = lambda x: f"{numf(x)} km"  # noqa: E731
        expl = f"{minutos} minutos = {numf(Fraction(minutos, 60))} h; distancia = {v} × {numf(Fraction(minutos, 60))} = {d} km."
    elif sit == "tiempo":
        enun = f"Un bus debe recorrer {d} km a una rapidez constante de {v} km/h."
        preg = "¿Cuántos minutos tarda?"
        ok = Fraction(minutos)
        cands = [(Fraction(d, v) * 100, "Pasa las horas a minutos multiplicando por 100; se multiplica por 60."),
                 (Fraction(d * v), "Multiplica la distancia por la rapidez."), (Fraction(v, d) * 60, "Divide la rapidez entre la distancia.")]
        fmt = lambda x: f"{numf(x)} minutos"  # noqa: E731
        expl = f"Tiempo = {d} ÷ {v} = {numf(Fraction(d, v))} h = {numf(Fraction(d, v))} × 60 = {minutos} minutos."
    else:
        enun = f"Un bus recorrió {d} km en {minutos} minutos con rapidez constante."
        preg = "¿Cuál fue su rapidez en km/h?"
        ok = Fraction(v)
        cands = [(Fraction(d, minutos), "Divide entre los minutos; la rapidez se pide en km por hora."),
                 (Fraction(d * 100, minutos), "Pasa los minutos a horas dividiendo entre 100."),
                 (Fraction(d * minutos, 60), "Multiplica la distancia por el tiempo.")]
        fmt = lambda x: f"{numf(x)} km/h"  # noqa: E731
        expl = f"{minutos} minutos = {numf(Fraction(minutos, 60))} h; rapidez = {d} ÷ {numf(Fraction(minutos, 60))} = {v} km/h."
    return _q("distancia_tiempo", "FE", "FE3", enun, preg,
              _completar(_ok(fmt(ok), expl), [(c, j) for c, j in cands if (c * 100).denominator == 1], fmt),
              {"v": v, "min": minutos, "d": d, "s": sit}, contexto="Comunitario o social")


@comprueba("distancia_tiempo")
def _c_dt(p):
    d = p.datos
    esperado = {"distancia": d["v"] * d["min"] / 60, "tiempo": d["d"] / d["v"] * 60, "rapidez": d["d"] / (d["min"] / 60)}[d["s"]]
    return math.isclose(a_numero(correcta(p).texto), esperado)


# ------------------------------------------------------------------ 17. IVA
@plantilla(nivel=2)
def precio_con_iva(rng: random.Random) -> Pregunta:
    sit, modo = situacion(rng, [(s, m) for s in ("computador", "nevera", "bicicleta") for m in ("sin_iva", "valor_iva")])
    base = rng.randrange(400_000, 3_000_001, 100_000)
    total = base * 119 // 100
    if base * 119 % 100:
        raise ValueError
    obj = {"computador": "Un computador", "nevera": "Una nevera", "bicicleta": "Una bicicleta"}[sit]
    enun = f"{obj} cuesta {pesos(total)} con IVA incluido. El IVA es del 19 % sobre el precio sin IVA."
    if modo == "sin_iva":
        preg = "¿Cuál es el precio sin IVA?"
        ok = base
        cands = [(total * 81 // 100, "Le quita el 19 % al precio con IVA; el 19 % se calculó sobre el precio sin IVA."),
                 (total - 19_000, "Resta 19.000 pesos, como si el IVA fuera un valor fijo."),
                 (total * 100 // 119 + total * 19 // 100, "Divide bien entre 1,19 pero luego le suma el 19 %.")]
        expl = f"Precio sin IVA × 1,19 = {pesos(total)}, así que el precio sin IVA es {pesos(total)} ÷ 1,19 = {pesos(base)}."
    else:
        preg = "¿Cuánto dinero corresponde al IVA?"
        ok = total - base
        cands = [(total * 19 // 100, "Calcula el 19 % del precio con IVA; el IVA es el 19 % del precio sin IVA."),
                 (base, "Es el precio sin IVA, no el impuesto."), (Fraction(total, 19) * 1, "Divide el precio entre 19.")]
        expl = f"Precio sin IVA = {pesos(total)} ÷ 1,19 = {pesos(base)}; IVA = {pesos(total)} − {pesos(base)} = {pesos(ok)}."
    return _q("precio_con_iva", "FE", "FE3", enun, preg,
              _completar(_ok(pesos(ok), expl), [(Fraction(c), j) for c, j in cands if Fraction(c).denominator == 1], pesos),
              {"t": total, "m": modo, "s": sit})


@comprueba("precio_con_iva")
def _c_iva(p):
    t = p.datos["t"]
    base = round(t / 1.19)
    return a_numero(correcta(p).texto) == (base if p.datos["m"] == "sin_iva" else t - base) and round(base * 1.19) == t


# ------------------------------------------------------------------ 18. validar una fórmula con impuesto
@plantilla(nivel=3)
def validar_formula_porcentaje(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["tiquete", "propina", "comision"])
    r = {"tiquete": rng.choice([12, 19]), "propina": 10, "comision": rng.choice([5, 8, 15])}[sit]
    nombre = rng.choice(NOMBRES)
    p_ej = rng.randrange(100_000, 400_001, 50_000)
    if sit == "tiquete":
        enun = f"El valor final de un tiquete aéreo es el precio base más un impuesto del {r} % sobre ese precio."
        cosa = "el valor final"
    elif sit == "propina":
        enun = "En un restaurante, la cuenta final es el consumo más una propina del 10 % del consumo."
        cosa = "la cuenta final"
    else:
        enun = f"Un vendedor recibe por cada venta una comisión del {r} % del valor de la venta, que se suma a un pago fijo de $0."
        cosa = "la comisión más el valor vendido"
    mal = f"P + 0,{r:02d}"
    bien = f"P × 1,{r:02d}"
    v_bien = p_ej * (100 + r) // 100
    v_mal = Fraction(p_ej) + Fraction(r, 100)
    return _q("validar_formula_porcentaje", "AR", "AR2",
              enun + f" {nombre} propone calcular {cosa} con la expresión {mal}, donde P es el precio.",
              f"¿Es correcta la expresión de {nombre}?", [
                  _ok(f"No, porque con P = {pesos(p_ej)} da {pesos(v_mal)}; la expresión correcta es {bien}, que da {pesos(v_bien)}.",
                      f"Sumar 0,{r:02d} agrega solo {num(r)} centavos. El {r} % de P es 0,{r:02d} × P, así que P + 0,{r:02d}P = {bien}."),
                  Opcion(f"Sí, porque el {r} % se escribe 0,{r:02d} y por eso P + 0,{r:02d} suma el impuesto a P.",
                         f"0,{r:02d} es el {r} % de 1, no de P; hay que multiplicar por P."),
                  Opcion(f"No, porque la expresión correcta es P + {r}, que con P = {pesos(p_ej)} da {pesos(p_ej + r)}.",
                         "Sumar el número del porcentaje tampoco calcula el porcentaje del precio."),
                  Opcion(f"No, porque la expresión correcta es P × 0,{r:02d}, que con P = {pesos(p_ej)} da {pesos(p_ej * r // 100)}.",
                         "Eso es solo el impuesto; falta sumarle el precio P."),
              ], {"r": r, "p": p_ej, "s": sit})


@comprueba("validar_formula_porcentaje")
def _c_vfp(p):
    d = p.datos
    return correcta(p).texto.startswith("No") and pesos(d["p"] + d["p"] * d["r"] // 100) in correcta(p).texto


# ------------------------------------------------------------------ 19. lineal contra exponencial
@plantilla(nivel=3)
def lineal_vs_exponencial(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["ahorros", "seguidores", "arboles"])
    a0 = rng.choice([100, 200, 400])
    k = rng.choice([200, 300, 500, 800])
    b0 = rng.choice([10, 20, 25, 50])
    meses = list(range(0, 13))
    A = [a0 + k * m for m in meses]
    B = [b0 * 2 ** m for m in meses]
    cruce = next((m for m in meses if B[m] > A[m]), None)
    if cruce is None or cruce < 3 or cruce > 10:
        raise ValueError
    n_ver = cruce + rng.randint(0, 2)
    info = {"ahorros": ("dos alcancías", "pesos", "La alcancía A empieza con {a0} y cada mes se le agregan {k}. La B empieza con {b0} y cada mes se duplica."),
            "seguidores": ("dos cuentas", "seguidores", "La cuenta A empieza con {a0} y gana {k} cada mes. La B empieza con {b0} y cada mes se duplican sus seguidores."),
            "arboles": ("dos viveros", "plántulas", "El vivero A empieza con {a0} y produce {k} cada mes. El B empieza con {b0} y cada mes duplica las que tiene.")}[sit]
    enun = info[2].format(a0=num(a0), k=num(k), b0=num(b0)) + " Una persona afirma que A siempre tendrá más que B, porque empieza con más."
    u = info[1]
    return _q("lineal_vs_exponencial", "AR", "AR1", f"Se comparan {info[0]}. " + enun, "¿Es correcta la afirmación?", [
        _ok(f"No, porque en el mes {n_ver} A tiene {num(A[n_ver])} {u} y B tiene {num(B[n_ver])} {u}.",
            f"A crece sumando {num(k)} cada mes; B se multiplica por 2. A partir del mes {cruce}, B supera a A."),
        Opcion(f"Sí, porque en el mes 2 A tiene {num(A[2])} {u} y B tiene solo {num(B[2])} {u}.",
               "Un caso al comienzo no prueba que pase siempre; al duplicarse, B termina superando a A."),
        Opcion(f"Sí, porque A aumenta {num(k)} {u} cada mes y B empieza apenas con {num(b0)} {u}.",
               "Que A aumente más al comienzo no significa que siempre lo haga: B se duplica."),
        Opcion(f"No, porque desde el mes 1 B tiene más que A: {num(B[1])} contra {num(A[1])} {u}.",
               f"Es falso: en el mes 1 A tiene más. B solo lo supera desde el mes {cruce}."),
    ], {"a0": a0, "k": k, "b0": b0, "n": n_ver, "s": sit}, contexto="Familiar o personal")


@comprueba("lineal_vs_exponencial")
def _c_le(p):
    d = p.datos
    n = d["n"]
    A, B = d["a0"] + d["k"] * n, d["b0"] * 2 ** n
    return B > A and correcta(p).texto.startswith("No") and num(B) in correcta(p).texto and d["b0"] * 2 < d["a0"] + d["k"]


# ------------------------------------------------------------------ 20. validar operación con fracciones
@plantilla(nivel=2)
def validar_fracciones(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["suma", "resta", "receta"])
    nombre = rng.choice(NOMBRES)
    a, b = rng.sample([Fraction(1, 2), Fraction(1, 3), Fraction(1, 4), Fraction(2, 3), Fraction(3, 4), Fraction(1, 5), Fraction(2, 5)], 2)
    if sit == "resta" and a <= b:
        a, b = b, a
    op = "−" if sit == "resta" else "+"
    real = a - b if sit == "resta" else a + b
    malo = Fraction(a.numerator - b.numerator, a.denominator - b.denominator) if sit == "resta" and a.denominator != b.denominator \
        else Fraction(a.numerator + b.numerator, a.denominator + b.denominator)
    if malo == real or (sit == "resta" and a.denominator == b.denominator):
        raise ValueError
    malo_txt = f"{a.numerator} {op} {b.numerator} sobre {a.denominator} {op} {b.denominator}"
    if sit == "receta":
        enun = (f"Para una receta, {nombre} echó {fr(a)} de taza de leche y luego {fr(b)} de taza más. Calculó el total sumando los "
                f"numeradores y los denominadores ({malo_txt}) y obtuvo {fr(malo)} de taza.")
    else:
        enun = (f"{nombre} calculó {fr(a)} {op} {fr(b)} así: {'restó' if sit == 'resta' else 'sumó'} los numeradores y los denominadores "
                f"({malo_txt}) y obtuvo {fr(malo)}.")
    mcm = a.denominator * b.denominator // math.gcd(a.denominator, b.denominator)
    return _q("validar_fracciones", "AR", "AR2", enun, f"¿Es correcto el procedimiento de {nombre}?", [
        _ok(f"No, porque hay que llevar las fracciones a denominador {mcm}; el resultado es {fr(real)}.",
            f"{fr(a)} = {a.numerator * mcm // a.denominator}/{mcm} y {fr(b)} = {b.numerator * mcm // b.denominator}/{mcm}; "
            f"{'restando' if sit == 'resta' else 'sumando'} queda {fr(real)}."),
        Opcion(f"Sí, porque al {'restar' if sit == 'resta' else 'sumar'} fracciones se opera numerador con numerador y "
               "denominador con denominador.", "Eso solo funciona para multiplicar fracciones, no para sumar o restar."),
        Opcion(f"No, porque debía multiplicar las dos fracciones; el resultado es {fr(a * b)}.",
               "Multiplicar no responde la pregunta: se pide una " + ("resta." if sit == "resta" else "suma.")),
        Opcion(f"Sí, porque {fr(malo)} está entre {fr(min(a, b))} y {fr(max(a, b))}, así que el resultado es razonable."
               if min(a, b) < malo < max(a, b) else
               f"No, porque el resultado correcto es {fr(Fraction(a.numerator, b.denominator))}, cruzando numerador y denominador.",
               "Ese razonamiento no comprueba la operación." if min(a, b) < malo < max(a, b) else "Cruzar términos no es una regla válida."),
    ], {"a": str(a), "b": str(b), "s": sit}, contexto="Familiar o personal" if sit == "receta" else "Matemático o científico")


@comprueba("validar_fracciones")
def _c_vf(p):
    a, b = Fraction(p.datos["a"]), Fraction(p.datos["b"])
    real = a - b if p.datos["s"] == "resta" else a + b
    return correcta(p).texto.startswith("No") and correcta(p).texto.endswith(f"el resultado es {fr(real)}.")


# ------------------------------------------------------------------ 21. ¿es posible esa rapidez?
@plantilla(nivel=2)
def rapidez_imposible(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["caminar", "nadar", "bicicleta"])
    info = {"caminar": ("caminó", rng.choice([180, 200, 250]), 10, 5, "una persona camina en promedio unos 5 km/h"),
            "nadar": ("nadó", rng.choice([100, 120, 150]), 10, 4, "un nadador entrenado avanza unos 4 km/h"),
            "bicicleta": ("recorrió en bicicleta", rng.choice([500, 600, 700]), 8, 25, "un ciclista aficionado va a unos 25 km/h")}[sit]
    verbo, d, h, tip, ref = info
    v = Fraction(d, h)
    nombre = rng.choice(NOMBRES)
    return _q("rapidez_imposible", "AR", "AR1",
              f"Una noticia dice que {nombre} {verbo} {d} km en {h} horas, sin parar. Se sabe que {ref}.",
              "¿Es creíble la noticia?", [
                  _ok(f"No, porque tendría que ir a {numf(v)} km/h durante las {h} horas, mucho más que {tip} km/h.",
                      f"Rapidez = {d} ÷ {h} = {numf(v)} km/h, que es {numf(v / tip)} veces la rapidez de referencia."),
                  Opcion(f"Sí, porque {d} km en {h} horas equivale a {numf(Fraction(d, h * 60))} km por minuto, que es poco.",
                         "Pasar a km por minuto no cambia la rapidez; hay que compararla con la de referencia en las mismas unidades."),
                  Opcion(f"Sí, porque {h} horas es tiempo suficiente para recorrer {d} km si no se para.",
                         "El tiempo no basta: a la rapidez de referencia solo alcanzaría " + f"{num(tip * h)} km."),
                  Opcion(f"No, porque {d} km es una distancia que nadie puede recorrer, sin importar el tiempo.",
                         "Con suficiente tiempo sí se puede; el problema es hacerlo en solo " + f"{h} horas."),
              ], {"d": d, "h": h, "t": tip, "s": sit}, contexto="Comunitario o social")


@comprueba("rapidez_imposible")
def _c_ri(p):
    d = p.datos
    return d["d"] / d["h"] > 2 * d["t"] and correcta(p).texto.startswith("No") and numf(Fraction(d["d"], d["h"])) in correcta(p).texto


# ------------------------------------------------------------------ 22. validar un despeje
@plantilla(nivel=2)
def validar_despeje(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["velocidad", "triangulo", "perimetro"])
    nombre = rng.choice(NOMBRES)
    if sit == "velocidad":
        d, t = rng.choice([120, 150, 180, 240]), rng.choice([2, 3, 4])
        if d % t:
            raise ValueError
        enun = f"La fórmula d = v × t relaciona distancia, rapidez y tiempo. Para hallar el tiempo, {nombre} despejó t = v ÷ d."
        bien, ejemplo = "t = d ÷ v", f"con d = {d} km y v = {d // t} km/h, t = {d} ÷ {d // t} = {t} h"
        mal_val = f"{fr(Fraction(d // t, d))} h"
        prueba = f"con d = {d} km y v = {d // t} km/h su fórmula da {mal_val}"
        datos = {"s": sit, "d": d, "t": t}
    elif sit == "triangulo":
        b, h = rng.choice([6, 8, 10, 12]), rng.choice([4, 5, 6, 9])
        A = b * h // 2
        if b * h % 2:
            raise ValueError
        enun = f"El área de un triángulo es A = b × h ÷ 2. Para hallar la altura, {nombre} despejó h = A ÷ (2 × b)."
        bien, ejemplo = "h = 2 × A ÷ b", f"con A = {A} y b = {b}, h = 2 × {A} ÷ {b} = {h}"
        prueba = f"con A = {A} y b = {b} su fórmula da {numf(Fraction(A, 2 * b))}"
        datos = {"s": sit, "A": A, "b": b, "h": h}
    else:
        a, b = rng.randint(3, 12), rng.randint(2, 9)
        P = 2 * (a + b)
        enun = f"El perímetro de un rectángulo es P = 2 × (a + b). Para hallar a, {nombre} despejó a = P − 2 − b."
        bien, ejemplo = "a = P ÷ 2 − b", f"con P = {P} y b = {b}, a = {P} ÷ 2 − {b} = {a}"
        prueba = f"con P = {P} y b = {b} su fórmula da {P - 2 - b}"
        datos = {"s": sit, "P": P, "b": b, "a": a}
        if P - 2 - b == a:
            raise ValueError
    return _q("validar_despeje", "AR", "AR2", enun, f"¿Es correcto el despeje de {nombre}?", [
        _ok(f"No, porque {prueba}; lo correcto es {bien}.", f"Al despejar se hace la operación inversa en los dos lados: {ejemplo}."),
        Opcion(f"Sí, porque en un despeje las letras se pueden cambiar de lugar sin alterar la fórmula.",
               "Cambiar letras de lugar sin aplicar operaciones inversas cambia la fórmula."),
        Opcion(f"Sí, porque {prueba.split(' su fórmula')[0]} su fórmula da un número positivo.",
               "Que el resultado sea positivo no prueba que el despeje sea correcto."),
        Opcion(f"No, porque {prueba}; lo correcto es dejar la fórmula como estaba y no despejar.",
               "Sí se debe despejar; el error está en la forma de hacerlo."),
    ], datos, contexto="Matemático o científico")


@comprueba("validar_despeje")
def _c_vd(p):
    d = p.datos
    t = correcta(p).texto
    if d["s"] == "velocidad":
        ok = d["d"] / (d["d"] / d["t"]) == d["t"]
    elif d["s"] == "triangulo":
        ok = 2 * d["A"] / d["b"] == d["h"]
    else:
        ok = d["P"] / 2 - d["b"] == d["a"]
    return ok and t.startswith("No") and "lo correcto es" in t and "dejar la fórmula" not in t
