"""Plantillas nuevas de Estadística (incluye conteo y probabilidad).

Cada plantilla tiene varias situaciones (historia + lo que se pregunta). Los números los sortea y
calcula Python; cada opción incorrecta sale de un error concreto y su justificación lo nombra.
Al lado de cada plantilla va su comprobación independiente (@comprueba), que recalcula la
respuesta por otro camino a partir de los datos.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction

from . import figuras as F
from .base import (NOMBRES, a_numero, comprueba, correcta, distintos, fr, numf, plantilla, situacion)
from .modelo import Opcion, Pregunta, num, pct

EST = "Estadística"


def _q(nombre, comp, evid, enunciado, pregunta, opciones, datos, contexto="Comunitario o social",
       generico=True, figura=None, tabla=None, contenido=EST, fijas=False):
    p = Pregunta(plantilla=nombre, competencia=comp, evidencia=evid, contenido=contenido, generico=generico,
                 contexto=contexto, enunciado=enunciado, pregunta=pregunta, opciones=opciones, figura=figura,
                 tabla=tabla, datos=datos)
    if fijas:
        p.fijas = True
    return p


def _ok(texto, just):
    return Opcion(texto, "Correcta. " + just, True)


# ------------------------------------------------------------------ 1. promedio ponderado
@plantilla(nivel=2)
def promedio_ponderado(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["notas", "grupos", "cafe", "jurados"])
    if sit == "notas":
        w = [30, 30, 40]
        v = [Fraction(rng.randint(15, 50), 10) for _ in w]
        nombre = rng.choice(NOMBRES)
        enun = (f"En el colegio de {nombre}, la nota final de Matemáticas se calcula con tres cortes: el primero vale "
                f"30 %, el segundo 30 % y el tercero 40 %. {nombre} sacó {numf(v[0])}, {numf(v[1])} y {numf(v[2])}, "
                "en ese orden.")
        preg = f"¿Cuál es la nota final de {nombre}?"
        tabla = None
    elif sit == "grupos":
        w = [rng.randint(15, 40), rng.randint(15, 40)]
        v = [Fraction(rng.randint(28, 45), 10), Fraction(rng.randint(28, 45), 10)]
        enun = (f"En una prueba, los {w[0]} estudiantes del 11-1 obtuvieron un promedio de {numf(v[0])} y los {w[1]} "
                f"estudiantes del 11-2 un promedio de {numf(v[1])}.")
        preg = "¿Cuál es el promedio de los dos cursos juntos?"
        tabla = None
    elif sit == "cafe":
        w = rng.sample([10, 20, 30, 40, 50, 60], 3)
        w[2] = 100 - w[0] - w[1]
        if w[2] <= 0 or len(set(w)) < 3:
            raise ValueError
        v = [rng.randrange(14_100, 22_001, 300) for _ in w]
        enun = "Un comerciante mezcla tres lotes de café. La tabla muestra cuántos kilos compró de cada lote y a qué precio."
        tabla = [["Lote", "1", "2", "3"], ["Kilos", *map(str, w)], ["Precio por kilo", *(f"${num(x)}" for x in v)]]
        preg = "¿Cuál es el precio promedio de un kilo de la mezcla?"
    else:
        w = [50, 30, 20]
        v = [Fraction(rng.randint(50, 100), 10) for _ in w]
        enun = (f"En un concurso de baile, la nota del jurado principal vale 50 %, la del segundo jurado 30 % y la del "
                f"tercero 20 %. Una pareja recibió {numf(v[0])}, {numf(v[1])} y {numf(v[2])}, en ese orden.")
        preg = "¿Cuál es el puntaje final de la pareja?"
        tabla = None
    v = [Fraction(x) for x in v]
    ok = sum(a * b for a, b in zip(v, w)) / sum(w)
    simple = sum(v) / len(v)
    al_reves = sum(a * b for a, b in zip(v, w[::-1])) / sum(w)
    if len(v) == 3:
        rot = sum(a * b for a, b in zip(v, w[1:] + w[:1])) / sum(w)
        tercera = (rot, "Asigna los pesos a valores que no les corresponden (los corre un lugar).")
    else:
        g = 0 if w[0] > w[1] else 1
        tercera = (v[g], "Toma solo el promedio del grupo más grande; el otro grupo también cuenta, en proporción a su tamaño.")
    vals = [ok, simple, al_reves, tercera[0]]
    if any((x * (1 if sit == "cafe" else 100)).denominator != 1 for x in vals) or not distintos(*vals):
        raise ValueError
    fmt = (lambda x: f"${num(x)}") if sit == "cafe" else numf
    detalle = " + ".join(f"{fmt(a)} × {b}" for a, b in zip(v, w))
    return _q("promedio_ponderado", "FE", "FE3", enun, preg, [
        _ok(fmt(ok), f"Cada valor pesa según su peso: ({detalle}) ÷ {sum(w)} = {fmt(ok)}."),
        Opcion(fmt(simple), "Es el promedio simple; ignora que los valores no pesan lo mismo."),
        Opcion(fmt(al_reves), "Asigna los pesos al revés: el mayor peso al valor que tiene el menor."),
        Opcion(fmt(tercera[0]), tercera[1]),
    ], {"s": sit, "v": [str(x) for x in v], "w": w}, tabla=tabla,
        contexto="Laboral u ocupacional" if sit == "cafe" else "Familiar o personal")


@comprueba("promedio_ponderado")
def _c_pp(p):
    v = [Fraction(x) for x in p.datos["v"]]
    w = p.datos["w"]
    esperado = float(sum(a * b for a, b in zip(v, w))) / sum(w)
    return math.isclose(a_numero(correcta(p).texto), esperado, abs_tol=1e-9)


# ------------------------------------------------------------------ 2. nota necesaria
@plantilla(nivel=3)
def nota_necesaria(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["tres_iguales", "cuatro_iguales", "cortes", "ventas"])
    nombre = rng.choice(NOMBRES)
    if sit in ("tres_iguales", "cuatro_iguales"):
        k = 3 if sit == "tres_iguales" else 4
        meta = Fraction(rng.choice([30, 32, 35, 38, 40]), 10)
        prev = [Fraction(rng.randint(20, 48), 10) for _ in range(k - 1)]
        x = k * meta - sum(prev)
        if not (1 <= x <= 5) or (x * 10).denominator != 1:
            raise ValueError
        d2 = 2 * meta - sum(prev) / len(prev)
        d3 = sum(prev) / len(prev)
        enun = (f"Para ganar la materia, {nombre} necesita que el promedio de sus {k} notas sea por lo menos {numf(meta)}. "
                f"Todas las notas valen lo mismo y ya tiene " + ", ".join(numf(t) for t in prev) + ".")
        preg = f"¿Cuál es la nota mínima que necesita en la última evaluación?"
        ops = [(x, f"Sea x la última nota: ({' + '.join(numf(t) for t in prev)} + x) ÷ {k} = {numf(meta)}, "
                   f"así que x = {k} × {numf(meta)} − {numf(sum(prev))} = {numf(x)}."),
               (meta, "Supone que basta sacar en la última nota el promedio que se pide; eso solo sirve si las demás ya están en ese valor."),
               (d2, "Compensa solo contra el promedio de las notas anteriores, como si fueran dos notas; son "
                    f"{k - 1} notas anteriores que pesan lo mismo que la última."),
               (d3, "Es el promedio de las notas que ya tiene, no la nota que le falta.")]
        fmt = numf
    elif sit == "cortes":
        meta = Fraction(rng.choice([30, 32, 35]), 10)
        prev = [Fraction(rng.randint(20, 45), 10) for _ in range(2)]
        x = (meta - Fraction(3, 10) * sum(prev)) / Fraction(4, 10)
        if not (1 <= x <= 5) or (x * 100).denominator != 1:
            raise ValueError
        iguales = 3 * meta - sum(prev)
        sin_div = meta - Fraction(3, 10) * sum(prev)
        enun = (f"La nota final se calcula así: primer corte 30 %, segundo corte 30 % y tercer corte 40 %. {nombre} sacó "
                f"{numf(prev[0])} y {numf(prev[1])} en los dos primeros cortes y necesita una nota final de {numf(meta)}.")
        preg = "¿Qué nota necesita como mínimo en el tercer corte?"
        ops = [(x, f"0,3 × {numf(prev[0])} + 0,3 × {numf(prev[1])} + 0,4x = {numf(meta)}; "
                   f"0,4x = {numf(meta - Fraction(3, 10) * sum(prev))}; x = {numf(x)}."),
               (iguales, "Calcula como si los tres cortes valieran lo mismo (3 × meta − notas anteriores)."),
               (sin_div, "Despeja 0,4x pero olvida dividir entre 0,4."),
               (meta, "Supone que basta sacar en el último corte la nota que se pide como final.")]
        fmt = numf
    else:
        meta = rng.randrange(400, 900, 50)
        prev = [rng.randrange(300, 1000, 10) for _ in range(3)]
        x = 4 * meta - sum(prev)
        if not (100 <= x <= 1500):
            raise ValueError
        prev = [Fraction(t) for t in prev]
        meta = Fraction(meta)
        x = Fraction(x)
        enun = (f"Una tienda se propuso vender en promedio {num(meta)} empanadas por semana durante 4 semanas. En las "
                "tres primeras semanas vendió " + ", ".join(num(t) for t in prev) + " empanadas.")
        preg = "¿Cuántas empanadas debe vender como mínimo en la cuarta semana para cumplir la meta?"
        d2 = 2 * meta - sum(prev) / 3
        ops = [(x, f"Para un promedio de {num(meta)} en 4 semanas se necesitan 4 × {num(meta)} = {num(4 * meta)} empanadas; "
                   f"faltan {num(4 * meta)} − {num(sum(prev))} = {num(x)}."),
               (meta, "Supone que basta vender el promedio; eso solo sirve si las otras semanas también llegaron a la meta."),
               (d2, "Compensa solo contra el promedio de las semanas anteriores, como si fueran dos datos."),
               (3 * meta - sum(prev), "Calcula lo que faltaba para la meta de 3 semanas, no de 4.")]
        if (d2 * 1).denominator != 1:
            raise ValueError
        fmt = num
    vals = [o[0] for o in ops]
    if not distintos(*vals) or min(vals) <= 0:
        raise ValueError
    return _q("nota_necesaria", "FE", "FE1", enun, preg,
              [_ok(fmt(ops[0][0]), ops[0][1])] + [Opcion(fmt(v), j) for v, j in ops[1:]],
              {"s": sit, "m": str(meta), "p": [str(t) for t in prev]}, contexto="Familiar o personal")


@comprueba("nota_necesaria")
def _c_nn(p):
    d = p.datos
    meta, prev = Fraction(d["m"]), [Fraction(t) for t in d["p"]]
    if d["s"] == "cortes":
        x = (meta - Fraction(3, 10) * sum(prev)) / Fraction(4, 10)
        final = Fraction(3, 10) * sum(prev) + Fraction(4, 10) * x
    else:
        k = len(prev) + 1
        x = k * meta - sum(prev)
        final = (sum(prev) + x) / k
    return final == meta and math.isclose(a_numero(correcta(p).texto), float(x))


# ------------------------------------------------------------------ 3. tabla de frecuencias: media o mediana
@plantilla(nivel=2)
def tabla_frecuencias_medidas(rng: random.Random) -> Pregunta:
    contexto, medida = situacion(rng, [(c, m) for c in ("hermanos", "goles", "libros", "mascotas") for m in ("media", "mediana")])
    textos = {"hermanos": ("Se preguntó a un grupo de estudiantes cuántos hermanos tienen.", "Número de hermanos", "Estudiantes"),
              "goles": ("Un equipo anotó estos goles en los partidos del torneo.", "Goles en el partido", "Partidos"),
              "libros": ("Se preguntó a los socios de una biblioteca cuántos libros leyeron este año.", "Libros leídos", "Socios"),
              "mascotas": ("Se preguntó a varias familias de un barrio cuántas mascotas tienen.", "Mascotas", "Familias")}
    enun, col_x, col_f = textos[contexto]
    xs = list(range(0, 5))
    fs = [rng.randint(1, 12) for _ in xs]
    n = sum(fs)
    media = Fraction(sum(x * f for x, f in zip(xs, fs)), n)
    orden = [x for x, f in zip(xs, fs) for _ in range(f)]
    mediana = Fraction(orden[n // 2]) if n % 2 else Fraction(orden[n // 2 - 1] + orden[n // 2], 2)
    moda = xs[fs.index(max(fs))]
    media_x = Fraction(sum(xs), len(xs))
    media_f = Fraction(n, len(xs))
    if fs.count(max(fs)) > 1:
        raise ValueError
    if medida == "media":
        ok = media
        cands = [(media_x, f"Promedia solo los valores de la columna «{col_x}» sin tener en cuenta cuántas veces se repite cada uno."),
                 (mediana, "Es la mediana (el dato central), no la media."),
                 (Fraction(moda), "Es la moda (el valor que más se repite), no la media."),
                 (media_f, f"Promedia la columna «{col_f}»; esa columna dice cuántas veces aparece cada valor.")]
        preg = f"¿Cuál es el promedio (media) de {col_x.lower()}?"
        just = (f"Se multiplica cada valor por su frecuencia y se divide entre el total: "
                f"{' + '.join(f'{x}×{f}' for x, f in zip(xs, fs))} = {sum(x * f for x, f in zip(xs, fs))}; "
                f"{sum(x * f for x, f in zip(xs, fs))} ÷ {n} = {numf(media)}.")
    else:
        ok = mediana
        cands = [(Fraction(xs[2]), f"Toma el valor de la mitad de la columna «{col_x}», sin tener en cuenta las frecuencias."),
                 (media, "Es la media, no la mediana."),
                 (Fraction(moda), "Es la moda (el valor que más se repite), no la mediana."),
                 (media_f, f"Promedia la columna «{col_f}», que solo cuenta cuántas veces aparece cada valor.")]
        preg = f"¿Cuál es la mediana de {col_x.lower()}?"
        pos = f"el dato {n // 2 + 1}" if n % 2 else f"el promedio de los datos {n // 2} y {n // 2 + 1}"
        just = f"Hay {n} datos. Ordenados de menor a mayor, la mediana es {pos}, que vale {numf(mediana)}."
    if (ok * 100).denominator != 1 or ok == 0:
        raise ValueError
    vistos, ops = {ok}, [_ok(numf(ok), just)]
    for v, j in cands:
        if v not in vistos and v > 0 and (v * 100).denominator == 1 and numf(v) not in {o.texto for o in ops}:
            vistos.add(v)
            ops.append(Opcion(numf(v), j))
        if len(ops) == 4:
            break
    if len(ops) < 4:
        raise ValueError
    return _q("tabla_frecuencias_medidas", "FE", "FE3", enun + " Los resultados fueron:",
              preg, ops, {"x": xs, "f": fs, "m": medida, "c": contexto},
              tabla=[[col_x, *map(str, xs)], [col_f, *map(str, fs)]])


@comprueba("tabla_frecuencias_medidas")
def _c_tf(p):
    import statistics
    datos = [x for x, f in zip(p.datos["x"], p.datos["f"]) for _ in range(f)]
    esperado = statistics.mean(datos) if p.datos["m"] == "media" else statistics.median(datos)
    return math.isclose(a_numero(correcta(p).texto), round(esperado, 2), abs_tol=0.005)


# ------------------------------------------------------------------ 4. probabilidad de un evento
@plantilla(nivel=1)
def probabilidad_evento(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["dado_par", "dado_mayor", "ruleta_multiplo", "rifa"])
    if sit == "dado_par":
        total, fav = 6, 3
        enun = "Se lanza un dado normal de seis caras."
        preg = "¿Cuál es la probabilidad de obtener un número par?"
        expl = "Los pares son 2, 4 y 6: 3 casos favorables de 6 posibles."
        datos = {"s": sit}
    elif sit == "dado_mayor":
        k = rng.randint(2, 4)
        total, fav = 6, 6 - k
        enun = "Se lanza un dado normal de seis caras."
        preg = f"¿Cuál es la probabilidad de obtener un número mayor que {k}?"
        expl = f"Los números mayores que {k} son {', '.join(str(t) for t in range(k + 1, 7))}: {fav} casos de 6."
        datos = {"s": sit, "k": k}
    elif sit == "ruleta_multiplo":
        total = rng.choice([8, 10, 12, 15, 20])
        m = rng.choice([3, 4, 5])
        fav = total // m
        enun = f"Una ruleta tiene {total} sectores iguales numerados del 1 al {total}."
        preg = f"¿Cuál es la probabilidad de que la ruleta se detenga en un múltiplo de {m}?"
        expl = f"Los múltiplos de {m} entre 1 y {total} son {', '.join(str(t) for t in range(m, total + 1, m))}: {fav} de {total}."
        datos = {"s": sit, "t": total, "m": m}
    else:
        total = rng.choice([50, 80, 100, 120, 200])
        propias = rng.randint(2, 6)
        amigos = rng.randint(2, 8)
        fav = propias + amigos
        nombre = rng.choice(NOMBRES)
        enun = (f"En una rifa se vendieron las {total} boletas. {nombre} compró {propias} boletas y sus amigos compraron "
                f"{amigos}. Solo hay un ganador.")
        preg = f"¿Cuál es la probabilidad de que el ganador sea {nombre} o alguno de sus amigos?"
        expl = f"Los casos favorables son {propias} + {amigos} = {fav} boletas de {total}."
        datos = {"s": sit, "t": total, "p": propias, "a": amigos}
    ok = Fraction(fav, total)
    cands = [(Fraction(fav, total - fav), f"Divide los casos favorables entre los desfavorables ({fav} de {total - fav}); "
                                          "la probabilidad se calcula sobre el total de casos."),
             (Fraction(1, total), "Cuenta un solo caso favorable."),
             (Fraction(total - fav, total), "Es la probabilidad de que NO ocurra el evento."),
             (Fraction(fav, total + fav), "Suma los casos favorables al total; el total ya los incluye.")]
    ops = [_ok(fr(ok), expl + f" Probabilidad: {fr(ok)}.")]
    vistos = {ok}
    for v, j in cands:
        if v not in vistos and 0 < v:
            vistos.add(v)
            ops.append(Opcion(fr(v), j))
        if len(ops) == 4:
            break
    if len(ops) < 4 or fav <= 0:
        raise ValueError
    datos["fav"], datos["tot"] = fav, total
    return _q("probabilidad_evento", "FE", "FE3", enun, preg, ops, datos, contexto="Matemático o científico")


@comprueba("probabilidad_evento")
def _c_pe(p):
    d = p.datos
    s = d["s"]
    if s == "dado_par":
        casos = [c for c in range(1, 7) if c % 2 == 0]
        tot = 6
    elif s == "dado_mayor":
        casos = [c for c in range(1, 7) if c > d["k"]]
        tot = 6
    elif s == "ruleta_multiplo":
        casos = [c for c in range(1, d["t"] + 1) if c % d["m"] == 0]
        tot = d["t"]
    else:
        casos = list(range(d["p"] + d["a"]))
        tot = d["t"]
    return Fraction(correcta(p).texto) == Fraction(len(casos), tot)


# ------------------------------------------------------------------ 5. dos eventos
@plantilla(nivel=3)
def probabilidad_dos_eventos(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["monedas", "dado_moneda", "dos_dados", "con_reposicion"])
    if sit == "monedas":
        k = rng.choice([2, 3])
        espacio = [tuple(c) for c in __import__("itertools").product("CS", repeat=k)]
        fav = [c for c in espacio if all(x == "C" for x in c)]
        enun = f"Se lanzan {k} monedas al aire al mismo tiempo."
        preg = f"¿Cuál es la probabilidad de obtener cara en las {k} monedas?"
        ok = Fraction(len(fav), len(espacio))
        cands = [(Fraction(1, 2), "Toma la probabilidad de una sola moneda; para que todas salgan cara se multiplican las probabilidades."),
                 (Fraction(1, k + 1), f"Cuenta los resultados como «0, 1, …, {k} caras», pero esos casos no son igual de probables."),
                 (Fraction(k, 2 ** k), f"Cuenta {k} casos favorables; solo hay uno: todas cara.")]
        expl = f"Hay 2^{k} = {2 ** k} resultados igual de probables y solo uno tiene todas cara: {fr(ok)}."
        datos = {"s": sit, "k": k}
    elif sit == "dado_moneda":
        cond = rng.choice([("un número par", lambda c: c % 2 == 0), ("un número mayor que 4", lambda c: c > 4),
                           ("un 6", lambda c: c == 6), ("un número menor que 3", lambda c: c < 3)])
        fav_d = sum(1 for c in range(1, 7) if cond[1](c))
        ok = Fraction(fav_d, 12)
        enun = "Se lanza un dado normal y una moneda."
        preg = f"¿Cuál es la probabilidad de obtener {cond[0]} en el dado y cara en la moneda?"
        cands = [(Fraction(fav_d, 6) + Fraction(1, 2), "Suma las probabilidades; para que ocurran las dos cosas se multiplican."),
                 (Fraction(fav_d, 6), "Calcula solo la probabilidad del dado y olvida la moneda."),
                 (Fraction(fav_d, 8), "Suma los resultados posibles (6 + 2 = 8) en lugar de multiplicarlos (6 × 2 = 12).")]
        expl = f"P(dado) × P(cara) = {fav_d}/6 × 1/2 = {fr(ok)}."
        datos = {"s": sit, "c": cond[0], "f": fav_d}
    elif sit == "dos_dados":
        s = rng.choice([4, 5, 6, 8, 9, 10])
        pares = [(a, b) for a in range(1, 7) for b in range(1, 7) if a + b == s]
        ok = Fraction(len(pares), 36)
        no_ord = {tuple(sorted(t)) for t in pares}
        enun = "Se lanzan dos dados normales y se suman los puntos."
        preg = f"¿Cuál es la probabilidad de que la suma sea {s}?"
        cands = [(Fraction(1, 11), "Supone que las 11 sumas posibles (de 2 a 12) son igual de probables, y no lo son."),
                 (Fraction(len(no_ord), 21), "Cuenta 21 resultados sin orden; (1, 3) y (3, 1) son resultados distintos."),
                 (Fraction(len(pares), 12), "Divide entre 12 (6 + 6); los resultados posibles son 6 × 6 = 36.")]
        expl = (f"De los 36 resultados, suman {s}: " + ", ".join(f"({a}, {b})" for a, b in pares)
                + f". Son {len(pares)}: {fr(ok)}.")
        datos = {"s": sit, "suma": s}
    else:
        r, a = rng.randint(2, 7), rng.randint(2, 7)
        n = r + a
        ok = Fraction(r * r, n * n)
        enun = (f"Una bolsa tiene {r} balotas rojas y {a} azules. Se saca una balota, se mira el color, se devuelve a la "
                "bolsa y se saca otra.")
        preg = "¿Cuál es la probabilidad de que las dos balotas sean rojas?"
        cands = [(Fraction(r * (r - 1), n * (n - 1)), "Calcula como si la primera balota no se devolviera; aquí sí se devuelve."),
                 (Fraction(2 * r, n), "Suma las probabilidades de cada extracción; para que pasen las dos se multiplican."),
                 (Fraction(r, n), "Calcula solo la probabilidad de una extracción.")]
        expl = f"Como se devuelve, cada extracción tiene probabilidad {r}/{n}: {r}/{n} × {r}/{n} = {fr(ok)}."
        datos = {"s": sit, "r": r, "a": a}
    ops = [_ok(fr(ok), expl)]
    vistos = {ok}
    for v, j in cands:
        if v not in vistos and 0 < v <= 1:
            vistos.add(v)
            ops.append(Opcion(fr(v), j))
    if len(ops) < 4:
        raise ValueError
    return _q("probabilidad_dos_eventos", "FE", "FE3", enun, preg, ops[:4], datos, contexto="Matemático o científico",
              generico=False)


@comprueba("probabilidad_dos_eventos")
def _c_p2(p):
    import itertools
    d = p.datos
    s = d["s"]
    if s == "monedas":
        esp = list(itertools.product((0, 1), repeat=d["k"]))
        esperado = Fraction(sum(1 for e in esp if sum(e) == d["k"]), len(esp))
    elif s == "dado_moneda":
        esperado = Fraction(d["f"], 6) * Fraction(1, 2)
    elif s == "dos_dados":
        esperado = Fraction(sum(1 for a, b in itertools.product(range(1, 7), repeat=2) if a + b == d["suma"]), 36)
    else:
        esperado = Fraction(d["r"], d["r"] + d["a"]) ** 2
    return Fraction(correcta(p).texto) == esperado


# ------------------------------------------------------------------ 6. conteo con restricción
@plantilla(nivel=3)
def conteo_restriccion(rng: random.Random) -> Pregunta:
    contexto, tipo = situacion(rng, [(c, t) for c in ("comite", "jurado") for t in ("al_menos", "exactamente", "ninguna")])
    m, h = rng.randint(2, 6), rng.randint(3, 7)
    n, k = m + h, 3
    C = math.comb
    grupo = ("El grupo de convivencia de un colegio", "integrantes") if contexto == "comite" else \
            ("Un festival de música", "candidatos a jurado")
    enun = (f"{grupo[0]} tiene {n} {grupo[1]}: {m} mujeres y {h} hombres. Se va a escoger un equipo de {k} personas; "
            "el orden en que se escogen no importa.")
    if tipo == "al_menos":
        ok = C(n, k) - C(h, k)
        preg = "¿De cuántas maneras se puede escoger el equipo si debe tener al menos una mujer?"
        expl = f"Al total C({n},{k}) = {C(n, k)} se le restan los equipos sin mujeres, C({h},{k}) = {C(h, k)}: {ok}."
        cands = [(C(n, k), "Es el total de equipos posibles; incluye los equipos que no tienen ninguna mujer."),
                 (m * C(n - 1, k - 1), f"Escoge primero una mujer ({m}) y luego 2 de los {n - 1} restantes; así cuenta "
                                       "varias veces los equipos con más de una mujer."),
                 (m * C(h, k - 1), "Cuenta solo los equipos con exactamente una mujer.")]
    elif tipo == "exactamente":
        ok = m * C(h, k - 1)
        preg = "¿De cuántas maneras se puede escoger el equipo si debe tener exactamente una mujer?"
        expl = f"Se escoge 1 mujer de {m} y 2 hombres de {h}: {m} × C({h},2) = {m} × {C(h, 2)} = {ok}."
        cands = [(m * h * (h - 1), "Escoge los dos hombres teniendo en cuenta el orden; aquí el orden no importa."),
                 (C(n, k) - C(h, k), "Cuenta los equipos con al menos una mujer, no con exactamente una."),
                 (m + C(h, 2), "Suma las maneras de escoger la mujer y los hombres; como se escogen juntos, se multiplican.")]
    else:
        ok = C(h, k)
        preg = "¿De cuántas maneras se puede escoger el equipo si debe estar formado solo por hombres?"
        expl = f"Se escogen {k} de los {h} hombres: C({h},{k}) = {ok}."
        cands = [(math.perm(h, k), f"Cuenta el orden ({h} × {h - 1} × {h - 2}); aquí el orden no importa."),
                 (C(n, k) - C(m, k), "Resta a todos los equipos los que son solo de mujeres; así quedan también los mixtos."),
                 (h * k, f"Multiplica {h} × {k}, que no corresponde a ninguna forma de contar grupos.")]
    ops = [_ok(num(ok), expl)]
    vistos = {ok}
    for v, j in cands:
        if v not in vistos and v > 0:
            vistos.add(v)
            ops.append(Opcion(num(v), j))
    if len(ops) < 4:
        raise ValueError
    return _q("conteo_restriccion", "FE", "FE1", enun, preg, ops, {"m": m, "h": h, "t": tipo, "c": contexto})


@comprueba("conteo_restriccion")
def _c_cr(p):
    import itertools
    d = p.datos
    gente = ["M"] * d["m"] + ["H"] * d["h"]
    cuenta = 0
    for eq in itertools.combinations(range(len(gente)), 3):
        mujeres = sum(gente[i] == "M" for i in eq)
        cuenta += {"al_menos": mujeres >= 1, "exactamente": mujeres == 1, "ninguna": mujeres == 0}[d["t"]]
    return a_numero(correcta(p).texto) == cuenta


# ------------------------------------------------------------------ 7. permutaciones
@plantilla(nivel=1)
def permutaciones_fila(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["libros", "foto", "presentaciones", "foto_fijo"])
    n = rng.randint(4, 6)
    textos = {"libros": (f"Sara tiene {n} libros distintos y los va a poner en una repisa, uno al lado del otro.",
                         "¿De cuántas maneras distintas puede ordenarlos?"),
              "foto": (f"{n} amigos se van a tomar una foto parados en una sola fila.",
                       "¿De cuántas maneras distintas se pueden ubicar en la fila?"),
              "presentaciones": (f"En una izada de bandera se presentarán {n} grupos de danza, uno después del otro.",
                                 "¿De cuántas maneras distintas se puede organizar el orden de las presentaciones?")}
    if sit == "foto_fijo":
        enun = f"{n} amigos se van a tomar una foto parados en una sola fila. El más alto debe quedar en el extremo izquierdo."
        preg = "¿De cuántas maneras distintas se pueden ubicar?"
        ok = math.factorial(n - 1)
        expl = f"El primer puesto ya está ocupado; los otros {n - 1} se ordenan de {n - 1}! = {ok} maneras."
        cands = [(math.factorial(n), f"Es {n}!: no tiene en cuenta que el más alto tiene el puesto fijo."),
                 ((n - 1) ** 2, f"Calcula ({n - 1})²; los puestos se van llenando con una persona menos cada vez."),
                 ((n - 1) * (n - 2), "Solo cuenta las maneras de llenar dos puestos.")]
    else:
        enun, preg = textos[sit]
        ok = math.factorial(n)
        expl = f"El primer puesto tiene {n} opciones, el segundo {n - 1}, y así: {n}! = {ok}."
        cands = [(n * n, f"Calcula {n}²; en cada puesto hay una opción menos que en el anterior."),
                 (n * (n - 1), "Solo cuenta las maneras de llenar los dos primeros puestos."),
                 (math.factorial(n - 1), f"Calcula ({n - 1})!; le falta multiplicar por las {n} opciones del primer puesto.")]
    ops = [_ok(num(ok), expl)]
    vistos = {ok}
    for v, j in cands:
        if v not in vistos:
            vistos.add(v)
            ops.append(Opcion(num(v), j))
    if len(ops) < 4:
        raise ValueError
    return _q("permutaciones_fila", "FE", "FE3", enun, preg, ops, {"n": n, "s": sit}, contexto="Familiar o personal")


@comprueba("permutaciones_fila")
def _c_pf(p):
    import itertools
    n = p.datos["n"]
    filas = list(itertools.permutations(range(n)))
    if p.datos["s"] == "foto_fijo":
        filas = [f for f in filas if f[0] == 0]
    return a_numero(correcta(p).texto) == len(filas)


# ------------------------------------------------------------------ 8. muestra no representativa
@plantilla(nivel=2)
def muestra_representativa(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["alcaldia", "colegio", "tienda", "estadio"])
    n = rng.choice([150, 200, 300, 400, 500])
    pc = rng.choice([65, 70, 75, 80, 85])
    casos = {
        "alcaldia": (f"Para saber si los habitantes de un municipio quieren un nuevo parque, la alcaldía encuestó a {n} personas, "
                     f"todas del barrio donde se construiría el parque. El {pc} % dijo que sí.",
                     "todo el municipio", "vecinos del parque, los más beneficiados"),
        "colegio": (f"Para saber qué prefieren los estudiantes de un colegio para la salida pedagógica, se encuestó a {n} "
                    f"estudiantes, todos de grado 11. El {pc} % eligió un viaje a la playa.",
                    "todo el colegio", "de un solo grado, el 11"),
        "tienda": (f"Una tienda de ropa preguntó en su página de redes sociales si a la gente le gusta su nueva colección. "
                   f"Respondieron {n} seguidores y el {pc} % dijo que sí.",
                   "todos los compradores de la ciudad", "seguidores que ya prefieren la tienda"),
        "estadio": (f"Para saber cuál es el deporte favorito de los habitantes de una ciudad, se encuestó a {n} personas a la "
                    f"salida de un partido de fútbol. El {pc} % eligió el fútbol.",
                    "toda la ciudad", "hinchas que salían de un partido"),
    }
    enun, poblacion, sesgo = casos[sit]
    nombre = rng.choice(NOMBRES)
    return _q("muestra_representativa", "AR", "AR1",
              enun + f" {nombre} concluye que el {pc} % de {poblacion} piensa lo mismo.",
              f"¿Es válida la conclusión de {nombre}?", [
                  _ok(f"No, porque las {n} personas encuestadas son {sesgo}.",
                      "La muestra no representa a toda la población: todos los encuestados comparten una característica "
                      "que puede cambiar la respuesta. El tamaño de la muestra no corrige ese sesgo."),
                  Opcion(f"Sí, porque {n} personas es una muestra suficientemente grande para cualquier población.",
                         "Una muestra grande pero sesgada sigue siendo sesgada; importa a quién se le pregunta."),
                  Opcion(f"Sí, porque el {pc} % es mucho más de la mitad de las {n} personas encuestadas.",
                         "Que el porcentaje sea alto no dice nada sobre si los encuestados representan a toda la población."),
                  Opcion(f"No, porque para concluir algo habría que preguntarle al 100 % de {poblacion}.",
                         "No hace falta preguntar a todos: una muestra bien escogida (al azar y de toda la población) sí permite concluir."),
              ], {"s": sit, "n": n, "p": pc})


@comprueba("muestra_representativa")
def _c_mr(p):
    t = correcta(p).texto
    return t.startswith("No") and f"las {p.datos['n']} personas encuestadas son" in t


# ------------------------------------------------------------------ 9. gráfica engañosa (eje cortado)
@plantilla(nivel=2)
def grafica_enganosa(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["ventas", "votos", "visitantes", "leche"])
    a = rng.randrange(400, 900, 10)
    b = a + rng.randrange(30, 90, 10)
    r = rng.choice([2.6, 2.8, 3.0, 3.2])
    base = int((a - (b - a) / (r - 1)) // 10 * 10)
    textos = {"ventas": ("Una empresa publicó esta gráfica con los celulares vendidos por sus dos tiendas en un mes.",
                         ["Tienda A", "Tienda B"], "Celulares vendidos", "la tienda B vendió casi el triple que la tienda A"),
              "votos": ("Un periódico escolar publicó esta gráfica con los votos de los dos candidatos a personero.",
                        ["Candidato A", "Candidato B"], "Votos", "el candidato B sacó casi el triple de votos que el A"),
              "visitantes": ("Un museo publicó esta gráfica con los visitantes de dos meses.",
                             ["Marzo", "Abril"], "Visitantes", "en abril hubo casi el triple de visitantes que en marzo"),
              "leche": ("Una cooperativa publicó esta gráfica con los litros de leche que produjeron dos fincas en un día.",
                        ["Finca A", "Finca B"], "Litros", "la finca B produjo casi el triple que la finca A")}
    enun, cats, ylabel, claim = textos[sit]
    altura_a, altura_b = a - base, b - base
    if not (2.3 <= altura_b / altura_a <= 4):
        raise ValueError
    dif = b - a
    pct_real = Fraction(dif * 100, a)
    nombre = rng.choice(NOMBRES)
    return _q("grafica_enganosa", "AR", "AR1", enun + f" Al verla, {nombre} afirma que {claim}.",
              f"¿Es correcta la afirmación de {nombre}?", [
                  _ok(f"No, porque {cats[1].lower()} tiene {num(b)} y {cats[0].lower()} {num(a)}; la diferencia es de solo {num(dif)}.",
                      f"El eje vertical empieza en {num(base)}, no en 0; por eso la barra se ve casi tres veces más alta. "
                      f"En realidad la diferencia es {num(dif)}, cerca del {num(float(pct_real), 0)} %."),
                  Opcion(f"Sí, porque la barra de {cats[1].lower()} es casi tres veces más alta que la de {cats[0].lower()}.",
                         f"La altura de las barras engaña: el eje no empieza en 0 sino en {num(base)}."),
                  Opcion(f"Sí, porque {cats[1].lower()} tiene {num(dif)} más que {cats[0].lower()}, y {num(dif)} es mucho.",
                         f"{num(dif)} más no es el triple: el triple de {num(a)} sería {num(3 * a)}."),
                  Opcion(f"No, porque {cats[0].lower()} tiene {num(b)} y {cats[1].lower()} solo {num(a)}.",
                         "Lee los valores al revés; la barra más alta es la de " + cats[1].lower() + "."),
              ], {"a": a, "b": b, "base": base, "s": sit},
              figura=F.barras_eje(cats, [a, b], ylabel, base), contexto="Comunitario o social")


@comprueba("grafica_enganosa")
def _c_ge(p):
    d = p.datos
    return correcta(p).texto.startswith("No") and f"{num(d['b'] - d['a'])}." in correcta(p).texto and 3 * d["a"] > d["b"]


# ------------------------------------------------------------------ 10. media vs mediana con dato atípico
@plantilla(nivel=3)
def media_mediana_atipico(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["salarios", "casas", "tiempos", "edades"])
    if sit == "salarios":
        vals = sorted(rng.randrange(1_400, 2_400, 50) for _ in range(6)) + [rng.randrange(9_000, 15_000, 500)]
        enun = "Estos son los salarios mensuales, en miles de pesos, de las siete personas que trabajan en una pequeña empresa:"
        unidad, que = "mil pesos", "el salario típico de un trabajador de la empresa"
    elif sit == "casas":
        vals = sorted(rng.randrange(150, 260, 5) for _ in range(6)) + [rng.randrange(900, 1_500, 50)]
        enun = "Estos son los precios, en millones de pesos, de las siete casas que se venden en un barrio:"
        unidad, que = "millones", "el precio típico de una casa del barrio"
    elif sit == "tiempos":
        vals = sorted(rng.randrange(20, 35) for _ in range(6)) + [rng.randrange(90, 140, 5)]
        enun = ("Estos son los minutos que tardó un bus en hacer su recorrido durante siete días; uno de esos días se varó "
                "en la vía:")
        unidad, que = "minutos", "el tiempo típico del recorrido"
    else:
        vals = sorted(rng.randrange(14, 19) for _ in range(6)) + [rng.randrange(60, 80)]
        enun = "Estas son las edades de las siete personas de un grupo de danza, que incluye a la profesora:"
        unidad, que = "años", "la edad típica de los integrantes del grupo"
    paso = {"salarios": 50, "casas": 5, "tiempos": 1, "edades": 1}[sit]
    for _ in range(400):  # se ajusta el dato atípico hasta que la media sea entera
        if Fraction(sum(vals), 7).denominator == 1:
            break
        vals[-1] += paso
    rng.shuffle(vals)
    media = Fraction(sum(vals), 7)
    s = sorted(vals)
    mediana = s[3]
    if media.denominator != 1 or media <= mediana:
        raise ValueError
    media = int(media)
    return _q("media_mediana_atipico", "AR", "AR1", enun, f"¿Cuál medida representa mejor {que}?", [
        _ok(f"La mediana, {num(mediana)} {unidad}, porque el dato de {num(s[-1])} sube el promedio a {num(media)} {unidad}.",
            f"Un solo dato muy grande ({num(s[-1])}) jala la media hacia arriba ({num(media)}), y seis de los siete datos "
            f"quedan por debajo de ella. La mediana ({num(mediana)}) no se afecta por ese dato."),
        Opcion(f"La media, {num(media)} {unidad}, porque usa todos los datos y por eso siempre es la más representativa.",
               "Usar todos los datos hace que la media se afecte por el dato atípico; aquí no representa a la mayoría."),
        Opcion(f"La media, {num(media)} {unidad}, porque es mayor que la mediana, que es {num(mediana)} {unidad}.",
               "Ser mayor no la hace más representativa; al contrario, muestra que la jala el dato atípico."),
        Opcion(f"El dato mayor, {num(s[-1])} {unidad}, porque es el que más se diferencia de los demás.",
               "El dato que más se aleja es justamente el que no representa a la mayoría."),
    ], {"v": vals, "s": sit}, contexto="Laboral u ocupacional" if sit == "salarios" else "Comunitario o social")


@comprueba("media_mediana_atipico")
def _c_mm(p):
    import statistics
    v = p.datos["v"]
    return (correcta(p).texto.startswith(f"La mediana, {num(statistics.median(v))}")
            and statistics.mean(v) > statistics.median(v))


# ------------------------------------------------------------------ 11. qué se puede determinar
@plantilla(nivel=2)
def que_se_puede_determinar(rng: random.Random) -> Pregunta:
    tema, modo = situacion(rng, [(t, m) for t in ("colores", "deportes", "helados", "transporte") for m in ("si", "no")])
    cats = {"colores": ["azul", "rojo", "verde", "negro"], "deportes": ["fútbol", "baloncesto", "voleibol", "atletismo"],
            "helados": ["chocolate", "fresa", "vainilla", "mora"], "transporte": ["bus", "moto", "bicicleta", "a pie"]}[tema]
    que = {"colores": "su color favorito", "deportes": "su deporte favorito", "helados": "su sabor de helado favorito",
           "transporte": "cómo llegan al colegio"}[tema]
    while True:
        p = [rng.randrange(10, 50, 5) for _ in range(3)]
        p.append(100 - sum(p))
        if 5 <= p[3] and len(set(p)) == 4:
            break
    a, b = rng.sample(range(4), 2)
    enun = (f"Se preguntó a los estudiantes de un colegio por {que}; cada uno eligió una sola opción. Solo se publicaron "
            "los porcentajes: " + ", ".join(f"{c}, {x} %" for c, x in zip(cats, p)) + ". No se dijo cuántos estudiantes respondieron.")
    si = [f"El porcentaje de estudiantes que eligió {cats[a]} o {cats[b]}.",
          f"Si más estudiantes eligieron {cats[a]} que {cats[b]}."]
    no = [f"El número de estudiantes que eligió {cats[a]}.",
          f"Cuántos estudiantes más eligieron {cats[a]} que {cats[b]}.",
          "El número total de estudiantes que respondieron.",
          f"El número de estudiantes que no eligió {cats[b]}."]
    rng.shuffle(no)
    if modo == "si":
        preg = "Con esta información, ¿cuál de los siguientes datos SÍ se puede determinar?"
        ok_txt = rng.choice(si)
        ops = [_ok(ok_txt, "Se obtiene comparando o sumando porcentajes, sin necesidad de saber cuántos estudiantes respondieron.")]
        ops += [Opcion(t, "Para calcularlo se necesita el número total de estudiantes, que no se publicó.") for t in no[:3]]
    else:
        preg = "Con esta información, ¿cuál de los siguientes datos NO se puede determinar?"
        ok_txt = no[0]
        ops = [_ok(ok_txt, "Para pasar de porcentaje a número de estudiantes se necesita el total, que no se publicó.")]
        ops += [Opcion(si[0], f"Sí se puede: basta sumar {p[a]} % + {p[b]} % = {p[a] + p[b]} %."),
                Opcion(si[1], f"Sí se puede: basta comparar los porcentajes ({p[a]} % y {p[b]} %)."),
                Opcion(f"El porcentaje de estudiantes que no eligió {cats[b]}.", f"Sí se puede: 100 % − {p[b]} % = {100 - p[b]} %.")]
    if len(ops[0].texto) > 1.2 * max(len(o.texto) for o in ops[1:]):
        raise ValueError
    return _q("que_se_puede_determinar", "IR", "IR1", enun, preg, ops, {"p": p, "a": a, "b": b, "m": modo, "t": tema})


@comprueba("que_se_puede_determinar")
def _c_qd(p):
    t = correcta(p).texto
    necesita_total = t.startswith(("El número", "Cuántos"))
    return necesita_total == (p.datos["m"] == "no")


# ------------------------------------------------------------------ 12. afirmación verdadera a partir de una tabla
@plantilla(nivel=2)
def tabla_afirmacion_correcta(rng: random.Random) -> Pregunta:
    tema = situacion(rng, ["personero", "emisoras", "frutas", "jornadas"])
    info = {"personero": ("En la elección de personero de un colegio, los votos quedaron así:", "Candidato", "Votos",
                          ["Ana", "Luis", "Marta", "Pedro"]),
            "emisoras": ("Se preguntó a un grupo de taxistas qué emisora escuchan más. Resultados:", "Emisora", "Taxistas",
                         ["Radio A", "Radio B", "Radio C", "Radio D"]),
            "frutas": ("Una frutería registró las cajas vendidas de cada fruta en una semana:", "Fruta", "Cajas",
                       ["Mango", "Piña", "Papaya", "Guayaba"]),
            "jornadas": ("Se registró cuántos estudiantes de un colegio asisten a cada actividad extraescolar:", "Actividad",
                         "Estudiantes", ["Banda", "Teatro", "Ajedrez", "Pintura"])}[tema]
    enun, col1, col2, cats = info
    while True:
        total = rng.choice([200, 400, 500, 800])
        p = [rng.randrange(5, 60, 5) for _ in range(3)]
        p.append(100 - sum(p))
        if p[3] >= 5 and len(set(p)) == 4:
            break
    v = [total * x // 100 for x in p]
    i, j = rng.sample(range(4), 2)
    k = rng.choice([t for t in range(4) if t not in (i, j)])
    verdaderas = [f"{cats[i]} y {cats[j]} juntos suman el {p[i] + p[j]} % del total.",
                  f"{cats[k]} tiene el {p[k]} % del total."]
    falsas = [f"{cats[i]} y {cats[j]} juntos suman el {p[i] + p[j] + 10} % del total.",
              f"{cats[k]} tiene el {p[k] + 5} % del total." if p[k] + 5 != p[i] + p[j] else f"{cats[k]} tiene el {p[k] - 5 if p[k] > 5 else p[k] + 15} % del total.",
              f"{cats[i]} tiene el {v[i]} % del total."]
    if v[i] == p[i]:
        raise ValueError
    ok_txt = rng.choice(verdaderas)
    ops = [_ok(ok_txt, "El total es " + num(total) + "; los porcentajes son " + ", ".join(f"{c}: {x} ÷ {total} = {y} %" for c, x, y in zip(cats, v, p)) + ".")]
    ops += [Opcion(f, "Al calcular cada cantidad entre el total, el porcentaje no coincide.") for f in falsas]
    ops[3].justificacion = "Confunde la cantidad con el porcentaje; hay que dividir entre el total y multiplicar por 100."
    return _q("tabla_afirmacion_correcta", "IR", "IR1", enun, "¿Cuál de las siguientes afirmaciones es correcta?", ops,
              {"v": v, "c": cats}, tabla=[[col1, *cats], [col2, *map(num, v)]])


@comprueba("tabla_afirmacion_correcta")
def _c_ta(p):
    import re
    v, cats = p.datos["v"], p.datos["c"]
    tot = sum(v)
    pc = {c: Fraction(x * 100, tot) for c, x in zip(cats, v)}

    def cierta(t):
        m = re.fullmatch(r"(.+) y (.+) juntos suman el (\d+) % del total\.", t)
        if m:
            return pc[m.group(1)] + pc[m.group(2)] == int(m.group(3))
        m = re.fullmatch(r"(.+) tiene el (\d+) % del total\.", t)
        return pc[m.group(1)] == int(m.group(2))
    return all(cierta(o.texto) == o.correcta for o in p.opciones)


# ------------------------------------------------------------------ 13. tabla por intervalos
@plantilla(nivel=2)
def tabla_intervalos(rng: random.Random) -> Pregunta:
    tema, modo = situacion(rng, [(t, m) for t in ("papas", "estaturas", "tiempos") for m in ("menos", "porcentaje")])
    info = {"papas": ("Una cooperativa pesó los bultos de papa que recibió en un día.", "Peso (kg)", [40, 45, 50, 55, 60], "bultos", "pesan"),
            "estaturas": ("Se midió la estatura de los estudiantes de grado 11 de un colegio.", "Estatura (cm)", [150, 158, 166, 174, 182], "estudiantes", "miden"),
            "tiempos": ("Se registró el tiempo que tardaron los participantes de una carrera atlética.", "Tiempo (min)", [20, 30, 40, 50, 60], "participantes", "tardaron")}[tema]
    enun, col, cortes, quienes, verbo = info
    for _ in range(500):
        fs = [rng.randint(3, 20) for _ in range(4)]
        if modo == "menos" or sum(fs) in (20, 25, 40, 50):
            break
    n = sum(fs)
    filas = [[col, "Cantidad"]] + [[f"De {cortes[t]} a menos de {cortes[t + 1]}", str(fs[t])] for t in range(4)]
    for _ in range(50):
        c = rng.randint(1, 3)  # corte interior
        menos = sum(fs[:c])
        if (menos * 100) % n == 0 and (fs[c - 1] * 100) % n == 0:
            break
    if modo == "menos":
        preg = f"¿Cuántos {quienes} {verbo} menos de {cortes[c]}?"
        ok = menos
        cands = [(fs[c - 1], f"Toma solo el intervalo que termina en {cortes[c]}; también cuentan los intervalos anteriores."),
                 (menos + fs[c], f"Incluye el intervalo que empieza en {cortes[c]}; esos {quienes} no están por debajo de {cortes[c]}."),
                 (n - menos, f"Cuenta los que están en {cortes[c]} o más, que es lo contrario de lo que se pide.")]
        fmt = num
        expl = f"Se suman los intervalos que están por debajo de {cortes[c]}: {' + '.join(map(str, fs[:c]))} = {menos}."
    else:
        if (Fraction(menos * 100, n)).denominator != 1:
            raise ValueError
        ok = menos * 100 // n
        preg = f"¿Qué porcentaje de los {quienes} {verbo} menos de {cortes[c]}?"
        cands = [(menos, "Es la cantidad de " + quienes + ", no el porcentaje."),
                 (fs[c - 1] * 100 / n, f"Toma solo el intervalo que termina en {cortes[c]}."),
                 (100 - ok, f"Es el porcentaje de los que están en {cortes[c]} o más.")]
        fmt = pct
        expl = f"Por debajo de {cortes[c]} hay {menos} de {n}: {menos} ÷ {n} × 100 = {ok} %."
    ops = [_ok(fmt(ok), expl)]
    vistos = {ok}
    for v, j in cands:
        if v not in vistos and v > 0 and float(v) == int(v):
            vistos.add(v)
            ops.append(Opcion(fmt(int(v)), j))
    if len(ops) < 4:
        raise ValueError
    return _q("tabla_intervalos", "IR", "IR1", enun + " Los resultados fueron:", preg, ops,
              {"f": fs, "c": cortes, "k": c, "m": modo}, tabla=filas, contexto="Laboral u ocupacional")


@comprueba("tabla_intervalos")
def _c_ti(p):
    d = p.datos
    debajo = sum(f for t, f in enumerate(d["f"]) if d["c"][t + 1] <= d["c"][d["k"]])
    esperado = debajo if d["m"] == "menos" else debajo * 100 / sum(d["f"])
    return math.isclose(a_numero(correcta(p).texto), esperado)


# ------------------------------------------------------------------ 14. dos series en barras dobles
@plantilla(nivel=2)
def barras_dobles_comparar(rng: random.Random) -> Pregunta:
    tema, modo = situacion(rng, [(t, m) for t in ("tienda", "fincas", "sedes") for m in ("mayor_dif", "unica_vez")])
    info = {"tienda": ("La gráfica muestra los ingresos y los gastos de una tienda, en miles de pesos.", "Ingresos", "Gastos", "Miles de pesos"),
            "fincas": ("La gráfica muestra los kilos de café que recogieron dos fincas cada mes.", "Finca A", "Finca B", "Kilos"),
            "sedes": ("La gráfica muestra los estudiantes matriculados en dos sedes de un colegio en cinco años.", "Sede A", "Sede B", "Estudiantes")}[tema]
    enun, n1, n2, ylabel = info
    m1, m2 = n1[0].lower() + n1[1:], n2[0].lower() + n2[1:]  # "sede A", no "sede a"
    cats = ["Ene", "Feb", "Mar", "Abr", "May"] if tema != "sedes" else ["2021", "2022", "2023", "2024", "2025"]
    while True:
        s1 = [rng.randrange(300, 900, 20) for _ in cats]
        s2 = [x - rng.randrange(20, 200, 20) for x in s1]
        if modo == "unica_vez":
            u = rng.randrange(5)
            s2[u] = s1[u] + rng.randrange(20, 120, 20)
        dif = [a - b for a, b in zip(s1, s2)]
        if modo == "mayor_dif" and dif.count(max(dif)) == 1 and s1.index(max(s1)) != dif.index(max(dif)):
            break
        if modo == "unica_vez" and sum(d < 0 for d in dif) == 1 and len(set(dif)) == 5:
            break
    nombres = {"tienda": "mes", "fincas": "mes", "sedes": "año"}[tema]
    if modo == "mayor_dif":
        k = dif.index(max(dif))
        preg = f"¿En qué {nombres} fue mayor la diferencia entre {m1} y {m2}?"
        otros = [s1.index(max(s1)), s2.index(max(s2)), dif.index(min(dif))]
        justs = [f"Es donde {m1} es más alto, pero la diferencia ahí es {dif[otros[0]]}.",
                 f"Es donde {m2} es más alto; la diferencia ahí es {dif[otros[1]]}.",
                 f"Ahí la diferencia es la menor ({dif[otros[2]]})."]
        expl = "Diferencias: " + ", ".join(f"{c}: {d}" for c, d in zip(cats, dif)) + f". La mayor es en {cats[k]}."
    else:
        k = dif.index(min(dif))
        preg = f"¿En qué {nombres} {m2} superó a {m1}?"
        otros = [s2.index(max(s2)) if s2.index(max(s2)) != k else s1.index(max(s1)), dif.index(max(dif)),
                 s1.index(min(s1))]
        justs = [f"En ese {nombres} {m1} sigue siendo mayor ({s1[otros[0]]} contra {s2[otros[0]]}).",
                 f"Ahí la diferencia a favor de {m1} es la más grande.",
                 f"Ahí {m1} es el más bajo de todos, pero sigue por encima de {m2}."]
        expl = f"Solo en {cats[k]} la barra de {m2} ({s2[k]}) es más alta que la de {m1} ({s1[k]})."
    ops = [_ok(cats[k], expl)]
    vistos = {k}
    for o, j in zip(otros, justs):
        if o not in vistos:
            vistos.add(o)
            ops.append(Opcion(cats[o], j))
    for o in range(5):
        if len(ops) == 4:
            break
        if o not in vistos:
            vistos.add(o)
            ops.append(Opcion(cats[o], "Al restar las dos barras en ese punto, no se cumple lo que se pregunta."))
    return _q("barras_dobles_comparar", "IR", "IR1", enun, preg, ops,
              {"s1": s1, "s2": s2, "c": cats, "m": modo}, figura=F.barras_dobles(cats, s1, s2, n1, n2, ylabel))


@comprueba("barras_dobles_comparar")
def _c_bd(p):
    d = p.datos
    dif = [a - b for a, b in zip(d["s1"], d["s2"])]
    k = dif.index(max(dif)) if d["m"] == "mayor_dif" else [i for i, x in enumerate(dif) if x < 0][0]
    return correcta(p).texto == d["c"][k]


# ------------------------------------------------------------------ 15. tabla a gráfica de líneas
@plantilla(nivel=2)
def tabla_a_lineas(rng: random.Random) -> Pregunta:
    tema = situacion(rng, ["planta", "ahorro", "poblacion", "lluvia"])
    info = {"planta": ("Un vivero midió la altura de una planta cada semana.", "Semana", "Altura (cm)"),
            "ahorro": ("Una familia anotó cuánto dinero, en miles de pesos, tenía ahorrado al final de cada mes.", "Mes", "Ahorro (miles)"),
            "poblacion": ("La tabla muestra los habitantes, en miles, de un municipio en cinco censos.", "Censo", "Habitantes (miles)"),
            "lluvia": ("Una estación registró la lluvia, en milímetros, de cinco días seguidos.", "Día", "Lluvia (mm)")}[tema]
    enun, xl, yl = info
    xs = [1, 2, 3, 4, 5]
    while True:
        ys = [rng.randrange(10, 80, 5) for _ in xs]
        if len(set(ys)) == 5:
            break
    i, j = rng.sample(range(5), 2)
    inter = ys[:]
    inter[i], inter[j] = inter[j], inter[i]
    corrida = ys[1:] + ys[:1]
    k = rng.randrange(5)
    mal = ys[:]
    mal[k] += 15 if ys[k] < 70 else -15
    series = [ys, inter, corrida, mal]
    if len({tuple(s) for s in series}) < 4:
        raise ValueError
    orden = list(range(4))
    rng.shuffle(orden)
    pos = {orden[t]: "ABCD"[t] for t in range(4)}
    ops = [Opcion(f"Gráfica {pos[0]}", "Correcta. Cada punto coincide con el valor de la tabla.", True),
           Opcion(f"Gráfica {pos[1]}", f"Intercambia los valores de los puntos {xs[i]} y {xs[j]}."),
           Opcion(f"Gráfica {pos[2]}", "Corre todos los valores un lugar: cada valor queda en el punto equivocado."),
           Opcion(f"Gráfica {pos[3]}", f"El punto {xs[k]} no corresponde: en la tabla es {ys[k]} y en la gráfica es {mal[k]}.")]
    ops.sort(key=lambda o: o.texto)
    return _q("tabla_a_lineas", "IR", "IR2", enun, "¿Cuál de las siguientes gráficas representa los datos de la tabla?",
              ops, {"y": ys, "o": orden, "s": series}, tabla=[[xl, *map(str, xs)], [yl, *map(str, ys)]],
              figura=F.opciones_lineas(xs, [[series[orden[t]]] for t in range(4)], xl, yl), fijas=True,
              contexto="Matemático o científico")


@comprueba("tabla_a_lineas")
def _c_tl(p):
    d = p.datos
    letra = correcta(p).texto[-1]
    return d["s"][d["o"]["ABCD".index(letra)]] == [int(x) for x in p.tabla[1][1:]]


# ------------------------------------------------------------------ 16. porcentaje de un porcentaje
@plantilla(nivel=2)
def porcentaje_de_porcentaje(rng: random.Random) -> Pregunta:
    tema, modo = situacion(rng, [(t, m) for t in ("colegio", "empresa", "finca") for m in ("cantidad", "porcentaje")])
    info = {"colegio": ("estudiantes", "son mujeres", "de ellas, el {b} % juega fútbol", "mujeres que juegan fútbol"),
            "empresa": ("empleados", "trabajan en la planta", "de ellos, el {b} % trabaja en el turno de noche",
                        "empleados de la planta que trabajan de noche"),
            "finca": ("hectáreas", "están sembradas con café", "de esas, el {b} % es café orgánico", "hectáreas de café orgánico")}[tema]
    que, grupo, sub, objetivo = info
    n = rng.choice([200, 400, 500, 600, 800, 1000])
    a = rng.choice([40, 50, 60, 70, 75, 80])
    b = rng.choice([10, 20, 25, 30, 40])
    cant = Fraction(n * a * b, 10000)
    if cant.denominator != 1:
        raise ValueError
    sujeto = {"colegio": "un colegio", "empresa": "una empresa", "finca": "una finca"}[tema]
    enun = f"De los {num(n)} {que} de {sujeto}, el {a} % {grupo}; " + sub.format(b=b) + "."
    if modo == "cantidad":
        preg = f"¿Cuántas son las {objetivo}?" if tema != "empresa" else f"¿Cuántos son los {objetivo}?"
        ok = int(cant)
        cands = [(n * b // 100, f"Calcula el {b} % del total ({num(n)}); el {b} % es solo del grupo del {a} %."),
                 (n * (a + b) // 100, f"Suma los porcentajes ({a} % + {b} %); se aplican uno después del otro."),
                 (n * a // 100 - n * b // 100, "Resta los porcentajes calculados sobre el total.")]
        fmt = num
        expl = f"Primero {a} % de {num(n)} = {num(n * a // 100)}; luego {b} % de {num(n * a // 100)} = {num(ok)}."
    else:
        preg = f"¿Qué porcentaje del total corresponde a las {objetivo}?" if tema != "empresa" else \
            f"¿Qué porcentaje del total corresponde a los {objetivo}?"
        ok = Fraction(a * b, 100)
        if ok.denominator != 1:
            raise ValueError
        ok = int(ok)
        cands = [(b, f"Es el porcentaje dentro del grupo, no del total."),
                 (a + b, "Suma los porcentajes; se multiplican: un porcentaje de otro porcentaje."),
                 (abs(a - b), "Resta los porcentajes; se multiplican.")]
        fmt = pct
        expl = f"El {b} % del {a} % es 0,{b:02d} × {a} % = {ok} % del total."
    ops = [_ok(fmt(ok), expl)]
    vistos = {ok}
    for v, j in cands:
        if v not in vistos and v > 0:
            vistos.add(v)
            ops.append(Opcion(fmt(v), j))
    if len(ops) < 4:
        raise ValueError
    return _q("porcentaje_de_porcentaje", "FE", "FE3", enun, preg, ops, {"n": n, "a": a, "b": b, "m": modo},
              contexto="Laboral u ocupacional")


@comprueba("porcentaje_de_porcentaje")
def _c_ppc(p):
    d = p.datos
    grupo = d["n"] * d["a"] / 100
    sub = grupo * d["b"] / 100
    esperado = sub if d["m"] == "cantidad" else sub / d["n"] * 100
    return math.isclose(a_numero(correcta(p).texto), esperado)


# ------------------------------------------------------------------ 17. frecuencia relativa vs probabilidad
@plantilla(nivel=3)
def frecuencia_vs_probabilidad(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["dado", "moneda", "ruleta"])
    nombre = rng.choice(NOMBRES)
    if sit == "dado":
        n = rng.choice([30, 60, 120])
        cara = rng.randint(1, 6)
        veces = n // 6 + rng.choice([-6, -4, 4, 6, 8])
        teo = Fraction(1, 6)
        enun = f"{nombre} lanzó un dado normal {n} veces y el {cara} salió {veces} veces."
        evento = f"sacar {cara}"
        casos = "el dado tiene 6 caras igual de probables"
    elif sit == "moneda":
        n = rng.choice([20, 40, 50])
        veces = n // 2 + rng.choice([-6, -4, 4, 6])
        teo = Fraction(1, 2)
        enun = f"{nombre} lanzó una moneda {n} veces y salió cara {veces} veces."
        evento = "sacar cara"
        casos = "la moneda tiene 2 caras igual de probables"
    else:
        n = rng.choice([40, 80, 100])
        veces = n // 4 + rng.choice([-6, -5, 5, 7])
        teo = Fraction(1, 4)
        enun = f"{nombre} giró {n} veces una ruleta de 4 sectores iguales, y el sector rojo salió {veces} veces."
        evento = "que salga rojo"
        casos = "la ruleta tiene 4 sectores iguales"
    rel = Fraction(veces, n)
    if rel == teo:
        raise ValueError
    return _q("frecuencia_vs_probabilidad", "AR", "AR3",
              enun + f" Concluye que la probabilidad de {evento} es {fr(rel)}.",
              f"¿Es correcta la conclusión de {nombre}?", [
                  _ok(f"No, porque {fr(rel)} es solo lo que pasó en {n} intentos; la probabilidad es {fr(teo)}.",
                      f"Como {casos}, la probabilidad es {fr(teo)}. La frecuencia relativa ({veces}/{n}) cambia de un experimento a otro y se acerca a la probabilidad "
                      f"teórica ({fr(teo)}) cuando se repite muchas veces."),
                  Opcion(f"Sí, porque {veces} ÷ {n} = {fr(rel)}, y la probabilidad es casos favorables entre casos posibles.",
                         f"Los casos posibles son los resultados del dado, la moneda o la ruleta, no los {n} intentos."),
                  Opcion(f"No, porque la probabilidad sería {veces}/{n - veces}, comparando los éxitos con los fracasos.",
                         "Comparar éxitos con fracasos no da una probabilidad; además, la probabilidad no depende de los intentos."),
                  Opcion(f"Sí, porque con {n} intentos el resultado ya es exacto y no cambiaría al repetirlo.",
                         "Ningún número de intentos hace que la frecuencia sea exactamente la probabilidad; solo se acerca."),
              ], {"n": n, "v": veces, "s": sit}, contexto="Matemático o científico", generico=False)


@comprueba("frecuencia_vs_probabilidad")
def _c_fp(p):
    teo = {"dado": Fraction(1, 6), "moneda": Fraction(1, 2), "ruleta": Fraction(1, 4)}[p.datos["s"]]
    t = correcta(p).texto
    return t.startswith("No") and t.endswith(f"la probabilidad es {fr(teo)}.") and Fraction(p.datos["v"], p.datos["n"]) != teo


# ------------------------------------------------------------------ 18. validar un porcentaje calculado
@plantilla(nivel=2)
def validar_calculo_porcentaje(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["mascotas", "aprobados", "reciclaje", "asistencia"])
    info = {"mascotas": ("De los {n} estudiantes de un curso, {k} tienen perro.", "estudiantes que tienen perro"),
            "aprobados": ("De los {n} estudiantes que presentaron un examen, {k} lo aprobaron.", "estudiantes que aprobaron"),
            "reciclaje": ("De las {n} familias de una vereda, {k} separan la basura para reciclar.", "familias que reciclan"),
            "asistencia": ("A una reunión de padres estaban invitadas {n} familias y asistieron {k}.", "familias que asistieron")}[sit]
    while True:
        n = rng.choice([20, 25, 40, 50, 80])
        k = rng.randint(3, n - 2)
        if (Fraction(k * 100, n)).denominator == 1:
            break
    ok = k * 100 // n
    error = rng.choice(["sin100", "invertido", "resta"])
    nombre = rng.choice(NOMBRES)
    if error == "sin100":
        calc, malo = f"dividió {k} entre {n} y obtuvo {num(k / n, 2)}; concluyó que es el {num(k / n, 2)} %", Fraction(k, n)
        quien = f"No, porque {num(k / n, 2)} es la fracción; falta multiplicar por 100: el porcentaje es {ok} %."
    elif error == "invertido":
        malo = Fraction(n * 100, k)
        if (malo * 10).denominator != 1:
            raise ValueError
        calc = f"dividió {n} entre {k} y multiplicó por 100; concluyó que es el {numf(malo)} %"
        quien = f"No, porque debía dividir {k} entre {n} y no al revés: el porcentaje es {ok} %."
    else:
        malo = Fraction(n - k)
        calc = f"restó {n} − {k} = {n - k} y concluyó que es el {n - k} %"
        quien = f"No, porque {n - k} es la cantidad que falta, no un porcentaje: el porcentaje es {ok} %."
    if malo == ok:
        raise ValueError
    enun = info[0].format(n=n, k=k) + f" Para saber qué porcentaje son las {info[1]}, {nombre} {calc}."
    if sit in ("mascotas", "aprobados"):
        enun = enun.replace(f"porcentaje son las {info[1]}", f"porcentaje son los {info[1]}")
    cien = numf(Fraction(n * 100, k))
    otras = {
        "sin100": [f"No, porque {num(k / n, 2)} es la fracción; falta multiplicar por 100: el porcentaje es {ok} %.",
                   f"Sí, porque {k} ÷ {n} = {num(k / n, 2)}, y ese resultado ya es el porcentaje que se pide.",
                   f"No, porque debía dividir {n} entre {k} y multiplicar por 100: el porcentaje es {cien} %.",
                   f"No, porque debía restar {n} − {k} = {n - k}: el porcentaje es {n - k} %, el resto del grupo."],
        "invertido": [f"No, porque debía dividir {k} entre {n} y no al revés: el porcentaje es {ok} %.",
                      f"Sí, porque {n} ÷ {k} × 100 = {numf(malo)}, y ese resultado es el porcentaje que se pide.",
                      f"No, porque no debía multiplicar por 100: el porcentaje es {numf(Fraction(n, k))} %.",
                      f"No, porque debía restar {n} − {k} = {n - k}: el porcentaje es {n - k} %."],
        "resta": [f"No, porque {n - k} es la cantidad que falta, no un porcentaje: el porcentaje es {ok} %.",
                  f"Sí, porque {n} − {k} = {n - k}, y esa diferencia es el porcentaje que se pide.",
                  f"No, porque debía dividir {n} entre {k} y multiplicar por 100: el porcentaje es {cien} %.",
                  f"No, porque debía sumar {n} + {k} = {n + k}: el porcentaje es {n + k} %."],
    }[error]
    if len(set(otras)) < 4:
        raise ValueError
    return _q("validar_calculo_porcentaje", "AR", "AR2", enun, f"¿Es correcto el procedimiento de {nombre}?", [
        _ok(otras[0], f"El porcentaje es la parte entre el total por 100: {k} ÷ {n} × 100 = {ok} %."),
        Opcion(otras[1], "El procedimiento no da un porcentaje de la parte respecto al total."),
        Opcion(otras[2], "Esa operación tampoco da el porcentaje: es parte entre total por 100."),
        Opcion(otras[3], "Esa operación tampoco da el porcentaje: es parte entre total por 100."),
    ], {"n": n, "k": k, "e": error, "s": sit}, contexto="Comunitario o social")


@comprueba("validar_calculo_porcentaje")
def _c_vcp(p):
    d = p.datos
    return correcta(p).texto.startswith("No") and correcta(p).texto.endswith(f"es {num(d['k'] * 100 / d['n'])} %.")
