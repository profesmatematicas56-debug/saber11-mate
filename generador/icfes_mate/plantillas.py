"""Plantillas de preguntas de Matemáticas.

Regla de oro: los números los sortea y los calcula Python. Cada opción incorrecta
sale de un error concreto que cometen los estudiantes, y su justificación lo nombra.
Cada plantilla recibe un generador aleatorio y devuelve una Pregunta validada.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction

from . import figuras as F
from .modelo import Opcion, Pregunta, num, pct, pesos

from .base import (CIUDADES, LETRAS_FIG, NIVEL, NOMBRES, PLANTILLAS, generar, numf, plantilla, situacion)  # noqa: F401
from .base import distintos as _distintos
from .base import elegir_distractores as _elegir_distractores


# =============================================================== ESTADÍSTICA
@plantilla
def mediana_datos_desordenados(rng: random.Random) -> Pregunta:
    while True:
        n = rng.choice([7, 9])
        datos = [rng.randint(18, 45) for _ in range(n)]
        orden = sorted(datos)
        mediana = orden[n // 2]
        sin_ordenar = datos[n // 2]
        media = Fraction(sum(datos), n)
        rango_mitad = Fraction(orden[0] + orden[-1], 2)
        if media.denominator == 1 and _distintos(mediana, sin_ordenar, int(media), rango_mitad) and rango_mitad.denominator == 1:
            break
    nombre = rng.choice(NOMBRES)
    ciudad = rng.choice(CIUDADES)
    tabla = [["Día"] + [str(d) for d in range(1, n + 1)], ["Empanadas"] + [str(v) for v in datos]]
    return Pregunta(
        plantilla="mediana_datos_desordenados", competencia="FE", evidencia="FE3", contenido="Estadística",
        generico=False, contexto="Laboral u ocupacional",
        enunciado=(f"{nombre} vende empanadas en un puesto de {ciudad} y anotó cuántas vendió cada día "
                   f"durante {n} días:"), tabla=tabla,
        pregunta="¿Cuál es la mediana de las ventas diarias?",
        opciones=[
            Opcion(str(mediana), f"Correcta. Al ordenar los datos de menor a mayor ({', '.join(map(str, orden))}) "
                                 f"el dato central, el número {n // 2 + 1} de {n}, es {mediana}.", True),
            Opcion(str(sin_ordenar), "Es el dato que queda en la mitad de la lista sin ordenar. La mediana exige "
                                     "ordenar primero los datos."),
            Opcion(str(int(media)), f"Es la media aritmética: {sum(datos)} ÷ {n} = {int(media)}. "
                                    f"La pregunta pide la mediana, que es el dato central de los datos ordenados."),
            Opcion(str(int(rango_mitad)), f"Es el promedio entre el menor y el mayor valor "
                                          f"(({orden[0]} + {orden[-1]}) ÷ 2). Ese valor no es la mediana."),
        ],
        datos={"v": datos},
    )


@plantilla
def lectura_grafica_barras(rng: random.Random) -> Pregunta:
    meses = ["Ene", "Feb", "Mar", "Abr", "May"]
    nombres_mes = ["enero", "febrero", "marzo", "abril", "mayo"]
    texto, eje, cosa = situacion(rng, [
        ("La gráfica muestra el número de libros que prestó la biblioteca municipal durante los primeros cinco meses del año.",
         "Libros prestados", "libros prestados"),
        ("La gráfica muestra los kilos de material reciclable que recogió un colegio durante los primeros cinco meses del año.",
         "Kilos recogidos", "kilos recogidos"),
        ("La gráfica muestra el número de visitantes de un museo durante los primeros cinco meses del año.",
         "Visitantes", "visitantes"),
    ])
    while True:
        vals = [rng.randrange(120, 400, 10) for _ in meses]
        i, j = sorted(rng.sample(range(5), 2))
        base, nuevo = vals[i], vals[j]
        cambio = Fraction(nuevo - base, base) * 100
        if cambio.denominator == 1 and 10 <= abs(cambio) <= 80:
            break
    cambio = int(cambio)
    mal_base = Fraction(nuevo - base, nuevo) * 100
    dif = abs(nuevo - base)
    sube = cambio > 0
    verbo = "aumentó" if sube else "disminuyó"
    otro = "disminuyó" if sube else "aumentó"
    mb = num(float(abs(mal_base)), 1) if mal_base.denominator != 1 else num(abs(int(mal_base)))
    return Pregunta(
        plantilla="lectura_grafica_barras", competencia="IR", evidencia="IR1", contenido="Estadística",
        generico=True, contexto="Comunitario o social",
        enunciado=texto,
        pregunta=f"Entre {nombres_mes[i]} y {nombres_mes[j]}, el número de {cosa}",
        figura=F.barras(meses, vals, eje),
        opciones=[
            Opcion(f"{verbo} un {pct(abs(cambio))}.", f"Correcta. La variación es {nuevo} − {base} = {nuevo - base}, y respecto al valor inicial "
                                                      f"({base}) equivale a ({nuevo - base} ÷ {base}) × 100 = {cambio} %.", True),
            Opcion(f"{verbo} un {mb} %.", f"Calcula el porcentaje sobre el valor final ({nuevo}) y no sobre el inicial ({base}). "
                                          f"El cambio porcentual se mide respecto al punto de partida."),
            Opcion(f"{verbo} un {pct(dif)}.", f"Toma la diferencia ({dif}) como si fuera un porcentaje, "
                                              f"sin dividir entre el valor inicial."),
            Opcion(f"{otro} un {pct(abs(cambio))}.", f"El porcentaje es correcto, pero la dirección no: la barra de {nombres_mes[j]} "
                                                     f"es {'más alta' if sube else 'más baja'} que la de {nombres_mes[i]}."),
        ],
        datos={"v": vals, "i": i, "j": j},
    )


@plantilla
def probabilidad_tabla_doble(rng: random.Random) -> Pregunta:
    while True:
        a = [rng.randint(5, 25) for _ in range(4)]  # [M-si, M-no, F-si, F-no]
        tot = sum(a)
        hombres = a[0] + a[1]
        p_ok = Fraction(a[0], hombres)
        p_total = Fraction(a[0], tot)
        p_cond_inv = Fraction(a[0], a[0] + a[2])
        p_no = Fraction(a[1], hombres)
        if _distintos(p_ok, p_total, p_cond_inv, p_no):
            break
    # (pregunta del encuestador, encabezado, subjuntivo, plural)
    actividad = situacion(rng, [
        ("practican fútbol", "Practica fútbol", "practique fútbol", "practican fútbol"),
        ("practican baloncesto", "Practica baloncesto", "practique baloncesto", "practican baloncesto"),
        ("montan en bicicleta", "Monta en bicicleta", "monte en bicicleta", "montan en bicicleta"),
        ("saben nadar", "Sabe nadar", "sepa nadar", "saben nadar"),
    ])
    pregunta_enc, encabezado, subj, plural = actividad

    def fr(f):
        return f"{f.numerator}/{f.denominator}"
    tabla = [["", f"{encabezado}: sí", f"{encabezado}: no"], ["Hombres", str(a[0]), str(a[1])], ["Mujeres", str(a[2]), str(a[3])]]
    return Pregunta(
        plantilla="probabilidad_tabla_doble", competencia="FE", evidencia="FE3", contenido="Estadística",
        generico=True, contexto="Comunitario o social",
        enunciado=f"En un colegio se preguntó a {tot} estudiantes de grado 11 si {pregunta_enc}. Los resultados fueron:", tabla=tabla,
        pregunta=f"Si se escoge al azar un hombre de este grupo, ¿cuál es la probabilidad de que {subj}?",
        opciones=[
            Opcion(fr(p_ok), f"Correcta. Ya se sabe que es hombre, así que los casos posibles son los {hombres} hombres; "
                             f"de ellos, {a[0]} {plural}. Probabilidad: {a[0]}/{hombres}.", True),
            Opcion(fr(p_total), f"Divide entre el total de estudiantes ({tot}). Como se escoge entre los hombres, "
                                f"los casos posibles son solo {hombres}."),
            Opcion(fr(p_cond_inv), f"Divide entre todos los que {plural} ({a[0] + a[2]}). Esa sería la probabilidad de "
                                   f"que, entre quienes {plural}, se escoja un hombre, que es otra pregunta."),
            Opcion(fr(p_no), f"Es la probabilidad de que el hombre escogido no {subj}: {a[1]}/{hombres}."),
        ],
        datos={"a": a, "d": pregunta_enc},
    )


@plantilla
def argumentar_promedios(rng: random.Random) -> Pregunta:
    while True:
        g1 = [rng.randint(2, 10) for _ in range(5)]
        g2 = [rng.randint(2, 10) for _ in range(5)]
        m1, m2 = Fraction(sum(g1), 5), Fraction(sum(g2), 5)
        r1, r2 = max(g1) - min(g1), max(g2) - min(g2)
        if m1 != m2 and r1 != r2 and max(g1) != max(g2) and (m1 > m2) != (r1 > r2):
            break
    cursos = rng.sample(["11-1", "11-2", "11-3", "11-A", "11-B"], 2)
    mejor = cursos[0] if m1 > m2 else cursos[1]
    peor = cursos[1] if m1 > m2 else cursos[0]
    mas_disperso = cursos[0] if r1 > r2 else cursos[1]
    menos_disperso = cursos[1] if r1 > r2 else cursos[0]
    tiene_max = cursos[0] if max(g1) > max(g2) else cursos[1]
    mm = num(float(max(m1, m2)), 1)
    mn = num(float(min(m1, m2)), 1)
    return Pregunta(
        plantilla="argumentar_promedios", competencia="AR", evidencia="AR1", contenido="Estadística",
        generico=True, contexto="Comunitario o social",
        enunciado="Cinco estudiantes de cada curso presentaron una prueba calificada de 0 a 10. Las notas fueron:",
        tabla=[["Curso", "E1", "E2", "E3", "E4", "E5"], [cursos[0], *map(str, g1)], [cursos[1], *map(str, g2)]],
        pregunta="¿Cuál de las siguientes afirmaciones es correcta?",
        opciones=[
            Opcion(f"El curso {mejor} tuvo mejor promedio y, además, sus notas son menos dispersas que las del {peor}."
                   if mejor == menos_disperso else
                   f"El curso {mejor} tuvo mejor promedio, aunque sus notas están más dispersas que las del {peor}.",
                   f"Correcta. Promedios: {mm} frente a {mn}. Rangos (mayor − menor): {r1 if cursos[0] == mejor else r2} en el {mejor} "
                   f"y {r2 if cursos[0] == mejor else r1} en el {peor}.", True),
            Opcion(f"El curso {peor} tuvo mejor promedio porque sus notas están más dispersas."
                   if peor == mas_disperso else f"El curso {peor} tuvo mejor promedio porque sus notas son más parejas.",
                   f"El promedio del {peor} es {mn}, menor que el del {mejor} ({mm}). Ni la dispersión ni una nota alta "
                   f"definen el promedio."),
            Opcion("Ambos cursos tienen el mismo promedio porque los dos presentaron cinco estudiantes.",
                   f"Tener la misma cantidad de estudiantes no implica el mismo promedio: las sumas son {sum(g1)} y {sum(g2)}."),
            Opcion(f"El curso con mejor promedio es el {tiene_max}, porque tiene la nota más alta."
                   if tiene_max != mejor else
                   "Los dos cursos tienen la misma dispersión, porque todas sus notas están entre 2 y 10.",
                   "Una sola nota no determina el promedio; hay que sumar todas y dividir entre 5."
                   if tiene_max != mejor else
                   f"Estar en el mismo intervalo no implica la misma dispersión: los rangos son {r1} y {r2}."),
        ],
        datos={"g1": g1, "g2": g2, "c": cursos},
    )


@plantilla
def tabla_a_grafica(rng: random.Random) -> Pregunta:
    cats, intro, encab = situacion(rng, [
        (["Bus", "Moto", "Bici", "A pie"], "En una encuesta se preguntó a los estudiantes de un colegio cómo llegan a clase. Resultados:", "Medio de transporte"),
        (["Fútbol", "Voleibol", "Ajedrez", "Atletismo"], "Se preguntó a los estudiantes de grado 10 en qué deporte quieren participar en los intercursos. Resultados:", "Deporte"),
        (["Perro", "Gato", "Peces", "Aves"], "Se preguntó a varias familias de una vereda qué mascota tienen. Resultados:", "Mascota"),
        (["Mango", "Banano", "Piña", "Papaya"], "Una tienda escolar registró cuántas porciones de fruta vendió en una semana. Resultados:", "Fruta"),
    ])
    while True:
        vals = [rng.randrange(10, 60, 5) for _ in cats]
        if len(set(vals)) == 4:
            break
    # distractores: dos valores intercambiados, valores en orden, una barra mal
    i, j = rng.sample(range(4), 2)
    inter = vals[:]
    inter[i], inter[j] = inter[j], inter[i]
    ordenada = sorted(vals, reverse=True)
    if ordenada == vals or ordenada == inter:
        ordenada = sorted(vals)
    k = rng.randrange(4)
    mal = vals[:]
    mal[k] = mal[k] + rng.choice([-10, 10, 15]) if mal[k] > 15 else mal[k] + 10
    series = [vals, inter, ordenada, mal]
    if len({tuple(s) for s in series}) < 4:
        return tabla_a_grafica(rng)
    orden = list(range(4))
    rng.shuffle(orden)
    letras = "ABCD"
    pos = {orden[p]: letras[p] for p in range(4)}  # índice de serie -> letra en la figura
    figura = F.opciones_barras(cats, [series[orden[p]] for p in range(4)], "Cantidad")
    tabla = [[encab, *cats], ["Cantidad", *map(str, vals)]]
    ops = [
        Opcion(f"Gráfica {pos[0]}", "Correcta. Cada barra coincide con el valor de la tabla.", True),
        Opcion(f"Gráfica {pos[1]}", f"Intercambia los valores de {cats[i]} y {cats[j]}."),
        Opcion(f"Gráfica {pos[2]}", "Ordena los valores de mayor a menor (o al revés) y los separa de su categoría."),
        Opcion(f"Gráfica {pos[3]}", f"La barra de {cats[k]} no corresponde: en la tabla es {vals[k]} y en la gráfica es {mal[k]}."),
    ]
    ops.sort(key=lambda o: o.texto)  # A, B, C, D en orden, como en el examen
    p = Pregunta(
        plantilla="tabla_a_grafica", competencia="IR", evidencia="IR2", contenido="Estadística",
        generico=True, contexto="Comunitario o social",
        enunciado=intro, tabla=tabla,
        pregunta="¿Cuál de las siguientes gráficas representa correctamente los datos de la tabla?",
        figura=figura, opciones=ops, datos={"v": vals, "i": i, "j": j, "k": k, "o": orden},
    )
    p.fijas = True  # el orden de opciones lo fija la figura
    return p


@plantilla
def conteo_combinaciones(rng: random.Random) -> Pregunta:
    n = rng.randint(6, 12)
    k = rng.choice([3, 4])
    comb, perm = math.comb(n, k), math.perm(n, k)
    variante = n * k
    mal_div = Fraction(perm, k)
    if not _distintos(comb, perm, variante, mal_div) or mal_div.denominator != 1:
        return conteo_combinaciones(rng)
    enun, preg = situacion(rng, [
        (f"El consejo estudiantil tiene {n} integrantes y debe escoger un comité de {k} personas para organizar la feria de la "
         "ciencia. Todos los integrantes del comité tienen la misma función.", "¿Cuántos comités distintos se pueden formar?"),
        (f"Una heladería ofrece {n} sabores. Una copa lleva {k} sabores distintos y no importa en qué orden se sirvan.",
         "¿Cuántas copas distintas se pueden armar?"),
        (f"Para el plan lector, cada estudiante debe escoger {k} libros de una lista de {n} y puede leerlos en cualquier orden.",
         "¿De cuántas maneras distintas puede escoger sus libros?"),
    ])
    return Pregunta(
        plantilla="conteo_combinaciones", competencia="FE", evidencia="FE1", contenido="Estadística",
        generico=False, contexto="Comunitario o social",
        enunciado=enun,
        pregunta=preg,
        opciones=[
            Opcion(num(comb), f"Correcta. El orden no importa, así que son combinaciones: C({n},{k}) = {n}! ÷ ({k}! · {n - k}!) = {comb}.", True),
            Opcion(num(perm), f"Son permutaciones ({n}·{'·'.join(str(n - t) for t in range(1, k))} = {perm}): contaría como distintos "
                              f"los mismos {k} elementos en otro orden, y aquí el orden no importa."),
            Opcion(num(variante), f"Multiplica {n} × {k}, que no corresponde a ninguna forma de contar grupos."),
            Opcion(num(mal_div), f"Divide las permutaciones ({perm}) entre {k}, pero cada grupo de {k} personas se puede "
                                 f"ordenar de {k}! = {math.factorial(k)} maneras: hay que dividir entre {math.factorial(k)}."),
        ],
        datos={"n": n, "k": k},
    )


# ============================================================ ÁLGEBRA Y CÁLCULO
@plantilla
def descuentos_sucesivos(rng: random.Random) -> Pregunta:
    while True:
        precio = rng.randrange(80_000, 400_000, 10_000)
        d1, d2 = rng.sample([10, 15, 20, 25, 30], 2)
        final = Fraction(precio) * (100 - d1) / 100 * (100 - d2) / 100
        sumado = Fraction(precio) * (100 - d1 - d2) / 100
        solo_uno = Fraction(precio) * (100 - max(d1, d2)) / 100
        total_desc = 100 - Fraction((100 - d1) * (100 - d2), 100)
        if final.denominator == 1 and _distintos(final, sumado, solo_uno, Fraction(precio) - final):
            break
    producto, plural = rng.choice([("unos tenis", True), ("un celular", False), ("una chaqueta", False),
                                   ("una licuadora", False), ("un morral", False), ("unos audífonos", True)])
    cuesta, tiene = ("cuestan", "tienen") if plural else ("cuesta", "tiene")
    return Pregunta(
        plantilla="descuentos_sucesivos", competencia="FE", evidencia="FE3", contenido="Álgebra y cálculo",
        generico=True, contexto="Familiar o personal",
        enunciado=(f"En una tienda, {producto} {cuesta} {pesos(precio)}. Por temporada {tiene} un descuento del {d1} %, "
                   f"y al pagar en efectivo se aplica otro descuento del {d2} % sobre el precio ya rebajado."),
        pregunta="¿Cuánto se paga en efectivo?",
        opciones=[
            Opcion(pesos(final), f"Correcta. Primero {pesos(precio)} × {num((100 - d1) / 100, 2)} = {pesos(Fraction(precio) * (100 - d1) / 100)}; "
                                 f"luego × {num((100 - d2) / 100, 2)} = {pesos(final)}. El descuento total es {num(float(total_desc), 1)} %, no {d1 + d2} %.", True),
            Opcion(pesos(sumado), f"Suma los descuentos ({d1} % + {d2} % = {d1 + d2} %) y los aplica al precio original. "
                                  f"El segundo descuento se calcula sobre el precio ya rebajado."),
            Opcion(pesos(solo_uno), f"Aplica solo el descuento del {max(d1, d2)} % y olvida el otro."),
            Opcion(pesos(Fraction(precio) - final), "Es el valor total que se descuenta, no lo que se paga."),
        ],
        datos={"p": precio, "d": [d1, d2], "x": producto},
    )


@plantilla
def funcion_lineal_tarifa(rng: random.Random) -> Pregunta:
    servicio, modo = situacion(rng, [(s, m) for s in ("Un servicio de mototaxi", "Una empresa de taxis", "Una plataforma de domicilios")
                                     for m in ("costo", "distancia")])
    fijo = rng.randrange(3_000, 8_000, 500)
    por_km = rng.randrange(1_000, 2_600, 100)
    xs = [2, 4, 6, 8]
    ys = [fijo + por_km * x for x in xs]
    km = rng.choice([12, 15, 18, 20])
    costo = fijo + por_km * km
    enun = (f"{servicio} cobra una tarifa que depende de la distancia recorrida. La gráfica muestra el costo de algunos recorridos.")
    expl_base = (f"Cada 2 km el costo sube {pesos(2 * por_km)}, es decir, {pesos(por_km)} por km, y hay un cargo fijo de "
                 f"{pesos(ys[0])} − 2 × {pesos(por_km)} = {pesos(fijo)}.")
    if modo == "costo":
        proporcional = Fraction(ys[0], xs[0]) * km
        cand = [(proporcional, f"Supone que el costo es proporcional a la distancia (regla de tres con {xs[0]} km → {pesos(ys[0])}); la recta no pasa por el origen."),
                (por_km * km, f"Usa bien el valor por kilómetro pero olvida el cargo fijo de {pesos(fijo)}."),
                (fijo * km + por_km, "Intercambia el cargo fijo y el valor por kilómetro.")]
        ops = [Opcion(pesos(costo), "Correcta. " + expl_base + f" Costo = {pesos(fijo)} + {pesos(por_km)} × {km} = {pesos(costo)}.", True)]
        for v, j in cand:
            if Fraction(v).denominator != 1 or pesos(v) in {o.texto for o in ops}:
                raise ValueError
            ops.append(Opcion(pesos(v), j))
        preg = f"Si la tarifa mantiene el mismo comportamiento, ¿cuánto cuesta un recorrido de {km} km?"
    else:
        cand = [(Fraction(costo, por_km), "Divide todo el dinero entre el valor por kilómetro, sin descontar el cargo fijo."),
                (Fraction(costo * xs[0], ys[0]), "Supone que la distancia es proporcional al costo; hay un cargo fijo."),
                (Fraction(costo - fijo, fijo), "Divide entre el cargo fijo en lugar del valor por kilómetro.")]
        ops = [Opcion(f"{km} km", "Correcta. " + expl_base + f" Entonces {pesos(costo)} − {pesos(fijo)} = {pesos(costo - fijo)} y "
                                  f"{pesos(costo - fijo)} ÷ {pesos(por_km)} = {km} km.", True)]
        for v, j in cand:
            t = f"{numf(v)} km"
            if t in {o.texto for o in ops} or (v * 10).denominator != 1:
                raise ValueError
            ops.append(Opcion(t, j))
        preg = f"Si la tarifa mantiene el mismo comportamiento, ¿cuántos kilómetros se pueden recorrer con {pesos(costo)}?"
    return Pregunta(
        plantilla="funcion_lineal_tarifa", competencia="IR", evidencia="IR2", contenido="Álgebra y cálculo",
        generico=True, contexto="Familiar o personal", enunciado=enun, pregunta=preg,
        figura=F.recta_tarifa(xs, ys, "Distancia (km)", "Costo (pesos)"), opciones=ops,
        datos={"f": fijo, "k": por_km, "km": km, "m": modo},
    )


@plantilla
def proporcionalidad_inversa(rng: random.Random) -> Pregunta:
    obra, modo = situacion(rng, [(o, m) for o in ("pintar la fachada del colegio", "cosechar un cultivo de café", "instalar el piso de un salón")
                                 for m in ("dias", "trabajadores")])
    while True:
        t1 = rng.randint(3, 8)
        d1 = rng.randint(6, 20)
        t2 = rng.choice([t for t in range(2, 13) if t != t1])
        dias = Fraction(t1 * d1, t2)
        if dias.denominator == 1:
            break
    d2 = int(dias)
    if modo == "dias":
        ok = d2
        directa = Fraction(d1 * t2, t1)
        cand = [(directa, f"Usa una regla de tres directa ({d1} × {t2} ÷ {t1}), como si más trabajadores tardaran más."),
                (d1 - (t2 - t1), f"Supone que cada trabajador de más quita un día; la relación es inversa y multiplicativa."),
                (t1 * d1, "Es el trabajo total en días-trabajador; falta dividir entre el número de trabajadores.")]
        preg = f"¿Cuántos días tardarían {t2} trabajadores con el mismo ritmo?"
        expl = f"El trabajo total es {t1} × {d1} = {t1 * d1} días-trabajador; con {t2} trabajadores: {t1 * d1} ÷ {t2} = {d2} días."
    else:
        ok = t2
        cand = [(Fraction(t1 * d2, d1), f"Usa una regla de tres directa ({t1} × {d2} ÷ {d1})."),
                (t1 + (d1 - d2), "Supone que por cada día menos se necesita un trabajador más; la relación es multiplicativa."),
                (t1 * d1, "Es el trabajo total en días-trabajador; falta dividir entre los días.")]
        preg = f"¿Cuántos trabajadores, con el mismo ritmo, se necesitan para terminar en {d2} días?"
        expl = f"El trabajo total es {t1} × {d1} = {t1 * d1} días-trabajador; en {d2} días: {t1 * d1} ÷ {d2} = {t2} trabajadores."
    cand = [(int(v), j) for v, j in cand if Fraction(v).denominator == 1]
    return Pregunta(
        plantilla="proporcionalidad_inversa", competencia="FE", evidencia="FE1", contenido="Álgebra y cálculo",
        generico=True, contexto="Laboral u ocupacional",
        enunciado=f"{t1} trabajadores tardan {d1} días en {obra}, trabajando todos al mismo ritmo.",
        pregunta=preg,
        opciones=[Opcion(num(ok), "Correcta. A más trabajadores, menos días: la relación es inversa. " + expl, True),
                  *_elegir_distractores(ok, cand)],
        datos={"t1": t1, "d1": d1, "t2": t2, "o": obra, "m": modo},
    )


@plantilla
def validar_procedimiento_porcentaje(rng: random.Random) -> Pregunta:
    while True:
        antes = rng.randrange(800_000, 2_000_000, 50_000)
        sube = rng.choice([5, 8, 10, 12, 20])
        nuevo = Fraction(antes) * (100 + sube) / 100
        calc_malo = nuevo * (100 - sube) / 100
        if nuevo.denominator == 1 and calc_malo.denominator == 1:
            break
    nombre = rng.choice(NOMBRES)
    f = num((100 + sube) / 100, 2)
    resto = nuevo - calc_malo
    sumado = nuevo + resto
    recupera = calc_malo * (100 + sube) / 100
    if recupera.denominator != 1:
        raise ValueError
    cosa = rng.choice(["El arriendo de un apartamento", "La matrícula de un curso", "La cuota del gimnasio"])
    return Pregunta(
        plantilla="validar_procedimiento_porcentaje", competencia="AR", evidencia="AR2", contenido="Álgebra y cálculo",
        generico=True, contexto="Familiar o personal",
        enunciado=(f"{cosa} subió {sube} % y ahora cuesta {pesos(nuevo)}. Para saber cuánto costaba antes, "
                   f"{nombre} calculó el {sube} % de {pesos(nuevo)} y se lo restó, y obtuvo {pesos(calc_malo)}."),
        pregunta=f"¿Es correcto el procedimiento de {nombre}?",
        opciones=[
            Opcion(f"No, porque el valor anterior es {pesos(nuevo)} ÷ {f} = {pesos(antes)}, y no {pesos(calc_malo)}.",
                   f"Correcta. Si P es el valor anterior, P × {f} = {pesos(nuevo)}, así que P = {pesos(nuevo)} ÷ {f} = {pesos(antes)}. "
                   f"El {sube} % se calcula sobre el valor anterior, no sobre el nuevo.", True),
            Opcion(f"Sí, porque {pesos(nuevo)} − {pesos(calc_malo)} = {pesos(resto)}, que es el {sube} % de {pesos(nuevo)}.",
                   f"La resta es cierta, pero el aumento fue el {sube} % del valor anterior, no del nuevo; por eso el resultado no es el valor anterior."),
            Opcion(f"No, porque debió sumar el {sube} %: {pesos(nuevo)} + {pesos(resto)} = {pesos(sumado)}.",
                   "Sumar aumentaría todavía más el valor. El error no está en restar, sino en la base del porcentaje."),
            Opcion(f"Sí, porque al aumentar {pesos(calc_malo)} en un {sube} % se obtiene otra vez {pesos(nuevo)}.",
                   f"Es falso: {pesos(calc_malo)} × {f} = {pesos(recupera)}, que no es {pesos(nuevo)}."),
        ],
        datos={"a": antes, "s": sube, "n": nombre, "c": cosa},
    )


# ================================================================== GEOMETRÍA
TERNAS = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (12, 16, 20), (7, 24, 25),
          (20, 21, 29), (15, 20, 25), (10, 24, 26), (12, 35, 37), (9, 40, 41), (18, 24, 30), (21, 28, 35)]


@plantilla
def pitagoras_escalera(rng: random.Random) -> Pregunta:
    while True:
        a, b, c = rng.choice(TERNAS)
        escala = rng.choice([Fraction(1, 10), Fraction(1, 5), Fraction(1, 4), Fraction(1, 2), Fraction(1, 1)])
        if 2 <= c * escala <= 12 and (b * escala * 100).denominator == 1 and (a * escala * 100).denominator == 1:
            break
    base, alto, largo = a * escala, b * escala, c * escala
    if alto < base:
        base, alto = alto, base

    def m(x):
        return num(float(x), 0 if x.denominator == 1 else (1 if (x * 10).denominator == 1 else 2)) + " m"
    resta = largo - base
    sin_raiz = largo ** 2 - base ** 2
    sumando = math.sqrt(largo ** 2 + base ** 2)
    opciones = [
        Opcion(m(alto), f"Correcta. La escalera, el muro y el piso forman un triángulo rectángulo: "
                        f"h² = {m(largo)[:-2]}² − {m(base)[:-2]}² = {num(float(sin_raiz), 2).rstrip('0').rstrip(',')}, "
                        f"así que h = {m(alto)}.", True),
        Opcion(m(resta), f"Resta las longitudes ({m(largo)} − {m(base)}). El teorema de Pitágoras relaciona los cuadrados, no las longitudes."),
        Opcion(m(largo), "Supone que la escalera llega a una altura igual a su largo; eso solo pasaría si estuviera pegada al muro."),
        Opcion(num(sumando, 2).rstrip("0").rstrip(",") + " m",
               "Suma los cuadrados como si la escalera fuera uno de los catetos; la escalera es la hipotenusa."),
    ]
    if len({o.texto for o in opciones}) < 4:
        return pitagoras_escalera(rng)
    oficio = rng.choice(["Un pintor", "Un electricista", "Un bombero", "Una obrera"])
    return Pregunta(
        plantilla="pitagoras_escalera", competencia="FE", evidencia="FE3", contenido="Geometría",
        generico=False, contexto="Laboral u ocupacional",
        enunciado=(f"{oficio} apoya una escalera de {m(largo)} contra un muro vertical. "
                   f"La base de la escalera queda a {m(base)} del muro, como muestra la figura."),
        pregunta="¿A qué altura del muro llega la escalera?",
        figura=F.escalera(float(base), float(alto), m(base), "h", m(largo)),
        opciones=opciones,
        datos={"t": [a, b, c], "e": str(escala), "o": oficio},
    )


@plantilla
def area_figura_compuesta(rng: random.Random) -> Pregunta:
    largo = rng.randrange(4, 13)
    ancho = rng.choice([2, 4, 6])
    r = ancho / 2
    rect = largo * ancho
    vals = [rect + 3.14 * r ** 2 / 2, rect + 3.14 * r ** 2, rect + 3.14 * ancho ** 2 / 2, rect]
    if len({round(v, 1) for v in vals}) < 4 or largo <= ancho:  # el semicírculo va en el lado corto
        return area_figura_compuesta(rng)

    def m2(v):
        return num(v, 1).replace(",0", "") + " m²" if num(v, 1).endswith(",0") else num(v, 1) + " m²"
    objeto = rng.choice(["un jardín", "una piscina", "un salón comunal", "una terraza"])
    return Pregunta(
        plantilla="area_figura_compuesta", competencia="FE", evidencia="FE3", contenido="Geometría",
        generico=True, contexto="Comunitario o social",
        enunciado=(f"El plano de {objeto} tiene forma de rectángulo de {largo} m por {ancho} m, con un semicírculo "
                   f"en uno de sus lados cortos, como muestra la figura. Use π ≈ 3,14."),
        pregunta="¿Cuál es el área aproximada?",
        figura=F.rectangulo_semicirculo(largo, ancho, f"{largo} m", f"{ancho} m"),
        opciones=[
            Opcion(m2(vals[0]), f"Correcta. Rectángulo: {largo} × {ancho} = {rect} m². Semicírculo de radio {num(r)} m: "
                                f"3,14 × {num(r)}² ÷ 2 = {num(3.14 * r ** 2 / 2, 2)} m². Total: {num(vals[0], 2)} m².", True),
            Opcion(m2(vals[1]), "Suma el área de un círculo completo; la figura solo tiene medio círculo."),
            Opcion(m2(vals[2]), f"Usa {ancho} m como radio; esa medida es el diámetro, el radio es {num(r)} m."),
            Opcion(m2(vals[3]), "Calcula solo el área del rectángulo y olvida sumar el semicírculo."),
        ],
        datos={"l": largo, "a": ancho, "o": objeto},
    )


@plantilla
def semejanza_sombras(rng: random.Random) -> Pregunta:
    while True:
        poste = rng.choice([2, 3, 4, 5])
        sombra_p = rng.choice([1, 2, 3, 4, 5, 6])
        sombra_e = rng.randrange(6, 31)
        h = Fraction(poste * sombra_e, sombra_p)
        invertida = Fraction(sombra_p * sombra_e, poste)
        suma = poste + sombra_e - sombra_p
        if h.denominator == 1 and poste != sombra_p and invertida.denominator == 1 and _distintos(h, invertida, suma, sombra_e):
            break
    return Pregunta(
        plantilla="semejanza_sombras", competencia="FE", evidencia="FE1", contenido="Geometría",
        generico=False, contexto="Matemático o científico",
        enunciado=(f"A la misma hora de la tarde, un poste de {poste} m proyecta una sombra de {sombra_p} m y un edificio "
                   f"proyecta una sombra de {sombra_e} m. Los rayos del sol llegan con el mismo ángulo a los dos."),
        pregunta="¿Cuál es la altura h del edificio?",
        figura=F.sombras(poste, sombra_p, float(h), sombra_e, f"{poste} m", f"{sombra_p} m", f"{sombra_e} m"),
        opciones=[
            Opcion(f"{num(h)} m", f"Correcta. Los triángulos son semejantes (tienen los mismos ángulos): "
                                  f"h ÷ {sombra_e} = {poste} ÷ {sombra_p}, entonces h = {sombra_e} × {poste} ÷ {sombra_p} = {num(h)} m.", True),
            Opcion(f"{num(invertida)} m", "Invierte la razón (sombra ÷ altura en lugar de altura ÷ sombra)."),
            Opcion(f"{num(suma)} m", "Suma la diferencia entre altura y sombra del poste. En triángulos semejantes, "
                                     "las medidas son proporcionales, no se diferencian en una cantidad fija."),
            Opcion(f"{num(sombra_e)} m", "Supone que la altura es igual a la sombra, lo que solo pasa si los rayos llegan a 45°."),
        ],
        datos={"p": poste, "sp": sombra_p, "se": sombra_e},
    )


@plantilla
def argumentar_volumenes(rng: random.Random) -> Pregunta:
    while True:
        r = rng.choice([3, 4, 5, 6])
        hc = rng.choice([6, 8, 10, 12])
        lado = rng.choice([5, 6, 7, 8, 9, 10])
        hb = rng.choice([6, 8, 10, 12])
        vc = 3.14 * r * r * hc
        vb = lado * lado * hb
        if abs(vc - vb) / max(vc, vb) > 0.08:
            break
    mayor = "1" if vc > vb else "2"
    afirmado = rng.choice(["1", "2"])

    def dice(v1, v2):
        return "Sí" if (v1 > v2) == (afirmado == "1") else "No"

    def frase(v1, v2):
        return f"{dice(v1, v2)}, porque el tanque 1 guarda {num(v1, 0)} litros y el tanque 2 guarda {num(v2, 0)} litros."
    sin_cuadrado = 3.14 * r * hc
    diametro = 3.14 * (2 * r) ** 2 * hc
    caja_mal = 4 * lado * hb
    textos = [frase(vc, vb), frase(sin_cuadrado, vb), frase(diametro, vb), frase(vc, caja_mal)]
    if len(set(textos)) < 4:
        return argumentar_volumenes(rng)
    return Pregunta(
        plantilla="argumentar_volumenes", competencia="AR", evidencia="AR3", contenido="Geometría",
        generico=True, contexto="Comunitario o social",
        enunciado=(f"Una vereda debe escoger entre dos tanques para almacenar agua lluvia. El tanque 1 es un cilindro de radio {r} dm "
                   f"y altura {hc} dm; el tanque 2 es una caja de base cuadrada de {lado} dm de lado y {hb} dm de altura. "
                   "Use π ≈ 3,14 (1 dm³ = 1 litro)."),
        pregunta=f"Un líder de la vereda afirma que el tanque {afirmado} guarda más agua. ¿Es correcta su afirmación?",
        figura=F.tanques(f"r = {r} dm", f"{hc} dm", f"{lado} dm", f"{hb} dm"),
        opciones=[
            Opcion(textos[0], f"Correcta. Cilindro: 3,14 × {r}² × {hc} = {num(vc, 1)} dm³. Caja: {lado}² × {hb} = {num(vb)} dm³. "
                              f"El que más guarda es el tanque {mayor}.", True),
            Opcion(textos[1], f"Calcula el cilindro como 3,14 × {r} × {hc}, sin elevar el radio al cuadrado."),
            Opcion(textos[2], f"Usa el diámetro ({2 * r} dm) en lugar del radio ({r} dm)."),
            Opcion(textos[3], f"Calcula la caja como 4 × {lado} × {hb}, que es el área de las paredes, no el volumen."),
        ],
        datos={"r": r, "hc": hc, "l": lado, "hb": hb, "af": afirmado},
    )


# ======================================================= MÁS PLANTILLAS (IR y AR)
@plantilla
def tabla_precios_ciudades(rng: random.Random) -> Pregunta:
    while True:
        ciudades = rng.sample(CIUDADES, 4)
        p1 = [rng.randrange(2_000, 6_000, 100) for _ in ciudades]   # año 1
        p2 = [x + rng.randrange(100, 1_500, 100) for x in p1]          # año 2 (todo sube)
        dif = [b - a for a, b in zip(p1, p2)]
        if len(set(dif)) == 4 and len(set(p2)) == 4 and dif.index(max(dif)) != p2.index(max(p2)) \
                and dif.index(max(dif)) != p1.index(min(p1)):
            break
    producto = rng.choice(["el kilo de papa", "la libra de arroz", "el litro de leche", "la libra de fríjol"])
    k_ok = dif.index(max(dif))
    k_caro = p2.index(max(p2))
    k_barato = p1.index(min(p1))
    k_min = dif.index(min(dif))
    return Pregunta(
        plantilla="tabla_precios_ciudades", competencia="IR", evidencia="IR1", contenido="Estadística",
        generico=True, contexto="Familiar o personal",
        enunciado=f"La tabla muestra el precio promedio {('del ' + producto[3:]) if producto.startswith('el ') else ('de ' + producto)} en cuatro ciudades durante dos años seguidos.",
        tabla=[["Ciudad", *ciudades], ["Año 1", *map(pesos, p1)], ["Año 2", *map(pesos, p2)]],
        pregunta="¿En cuál ciudad aumentó más el precio de un año al otro?",
        opciones=[
            Opcion(ciudades[k_ok], "Correcta. Los aumentos son: " + ", ".join(f"{c} {pesos(d)}" for c, d in zip(ciudades, dif))
                   + f". El mayor es el de {ciudades[k_ok]}.", True),
            Opcion(ciudades[k_caro], f"Es la ciudad con el precio más alto en el año 2 ({pesos(p2[k_caro])}), pero su aumento fue de {pesos(dif[k_caro])}."),
            Opcion(ciudades[k_barato] if k_barato not in (k_ok, k_caro) else ciudades[k_min],
                   f"Su aumento fue de {pesos(dif[k_barato if k_barato not in (k_ok, k_caro) else k_min])}, menor que el de {ciudades[k_ok]}."),
            Opcion(next(ciudades[t] for t in range(4) if t not in (k_ok, k_caro, k_barato if k_barato not in (k_ok, k_caro) else k_min)),
                   "Su aumento no es el mayor: hay que restar el precio del año 1 al del año 2 en cada ciudad y comparar."),
        ],
        datos={"c": ciudades, "p1": p1, "p2": p2, "x": producto},
    )


@plantilla
def grafica_lineas_mayor_aumento(rng: random.Random) -> Pregunta:
    horas = [6, 8, 10, 12, 14, 16]
    while True:
        t = [rng.randint(10, 16)]
        for _ in range(5):
            t.append(t[-1] + rng.randint(-2, 6))
        saltos = [t[k + 1] - t[k] for k in range(5)]
        k = saltos.index(max(saltos))
        if saltos.count(max(saltos)) == 1 and t.index(max(t)) != k + 1 and max(saltos) > 0:
            break
    ciudad = rng.choice(CIUDADES)
    tramo = lambda q: f"Entre las {horas[q]}:00 y las {horas[q + 1]}:00"
    k_max = t.index(max(t))
    otros = [q for q in range(5) if q != k and q != max(k_max - 1, 0)]
    q_alto = max(k_max - 1, 0) if max(k_max - 1, 0) != k else otros.pop(0)
    q_menor = min((q for q in otros if q != q_alto), key=lambda q: saltos[q])
    q_otro = next(q for q in range(5) if q not in (k, q_alto, q_menor))
    return Pregunta(
        plantilla="grafica_lineas_mayor_aumento", competencia="IR", evidencia="IR1", contenido="Estadística",
        generico=True, contexto="Matemático o científico",
        enunciado=f"La gráfica muestra la temperatura registrada en {ciudad} a lo largo de un día.",
        figura=F.lineas(horas, t, "Hora del día", "Temperatura (°C)"),
        pregunta="¿En qué intervalo de tiempo aumentó más la temperatura?",
        opciones=[
            Opcion(tramo(k), f"Correcta. La temperatura pasó de {t[k]} °C a {t[k + 1]} °C, un aumento de {saltos[k]} °C, "
                             f"el mayor entre dos mediciones seguidas.", True),
            Opcion(tramo(q_alto), f"En ese intervalo la temperatura cambió {saltos[q_alto]:+d} °C. "
                                  f"Que la temperatura llegue a su valor más alto no significa que ahí aumente más."),
            Opcion(tramo(q_menor), f"En ese intervalo la temperatura cambió {saltos[q_menor]:+d} °C."),
            Opcion(tramo(q_otro), f"En ese intervalo la temperatura cambió {saltos[q_otro]:+d} °C, menos que entre las "
                                  f"{horas[k]}:00 y las {horas[k + 1]}:00."),
        ],
        datos={"t": t, "c": ciudad},
    )


@plantilla
def torta_a_cantidad(rng: random.Random) -> Pregunta:
    (tema, opciones), modo = situacion(rng, [(c, m) for c in (
        ("su pasatiempo favorito", ["Fútbol", "Música", "Videojuegos", "Lectura"]),
        ("el medio de transporte que usan para llegar al colegio", ["Bus", "Moto", "Bicicleta", "A pie"]),
        ("su sabor de jugo favorito", ["Mora", "Lulo", "Maracuyá", "Mango"])) for m in ("cantidad", "diferencia")])
    while True:
        cortes = sorted(rng.sample(range(5, 100, 5), 3))
        pcts = [cortes[0], cortes[1] - cortes[0], cortes[2] - cortes[1], 100 - cortes[2]]
        total = rng.choice([200, 240, 300, 400, 500, 600, 800])
        if min(pcts) >= 10 and len(set(pcts)) == 4 and all((total * p) % 100 == 0 for p in pcts):
            break
    i, j = rng.sample(range(4), 2)
    if pcts[i] < pcts[j]:
        i, j = j, i
    ci, cj = total * pcts[i] // 100, total * pcts[j] // 100
    if modo == "cantidad":
        ok = ci
        preg = f"¿Cuántos estudiantes eligieron {opciones[i].lower()}?"
        expl = f"El {pcts[i]} % de {total} es {total} × {pcts[i]} ÷ 100 = {ok}."
        cand = [(pcts[i], f"Es el porcentaje ({pcts[i]} %), no la cantidad de estudiantes."),
                (total - ok, f"Es la cantidad que NO eligió {opciones[i].lower()}."),
                (cj, f"Corresponde a {opciones[j].lower()} ({pcts[j]} %), otra opción de la gráfica."),
                (total // 4, f"Reparte el total en partes iguales ({total} ÷ 4); la gráfica muestra que no son iguales.")]
    else:
        ok = ci - cj
        preg = f"¿Cuántos estudiantes más eligieron {opciones[i].lower()} que {opciones[j].lower()}?"
        expl = f"{opciones[i]}: {ci}; {opciones[j]}: {cj}. Diferencia: {ok}."
        cand = [(pcts[i] - pcts[j], "Es la diferencia de porcentajes, no de estudiantes."),
                (ci + cj, "Suma las dos cantidades en lugar de restarlas."),
                (ci, f"Es solo la cantidad de {opciones[i].lower()}."),
                (total * (pcts[i] + pcts[j]) // 100 - cj, "Mezcla la suma y la resta de las dos opciones.")]
    return Pregunta(
        plantilla="torta_a_cantidad", competencia="IR", evidencia="IR2", contenido="Estadística",
        generico=True, contexto="Comunitario o social",
        enunciado=f"Se preguntó a {total} estudiantes de un colegio por {tema}. La gráfica muestra los resultados.",
        figura=F.torta(opciones, pcts), pregunta=preg,
        opciones=[Opcion(num(ok), "Correcta. " + expl, True)] + _elegir_distractores(ok, cand),
        datos={"p": pcts, "t": total, "i": i, "j": j, "m": modo},
    )


@plantilla
def argumentar_probabilidad_bolsas(rng: random.Random) -> Pregunta:
    while True:
        ra, aa = rng.randint(2, 9), rng.randint(2, 9)
        rb, ab = rng.randint(2, 9), rng.randint(2, 9)
        pa, pb = Fraction(ra, ra + aa), Fraction(rb, rb + ab)
        if pa != pb and (ra > rb) != (pa > pb):  # la bolsa con más rojas NO es la más probable
            break
    nombre = rng.choice(NOMBRES)
    mas_rojas = "A" if ra > rb else "B"
    otra = "B" if mas_rojas == "A" else "A"
    rmas, rmen = max(ra, rb), min(ra, rb)
    T = ra + aa + rb + ab

    def fr(x, y):
        return f"{x}/{y}"

    def frase(qa, qb, txt_a, txt_b):
        # la conclusión que se desprende de los números que cita cada opción
        dice = "Sí" if (qa > qb) == (mas_rojas == "A") else "No"
        return f"{dice}, porque en la bolsa A la probabilidad es {txt_a} y en la bolsa B es {txt_b}."
    ok = frase(pa, pb, fr(ra, ra + aa), fr(rb, rb + ab))
    total_ambas = frase(Fraction(ra, T), Fraction(rb, T), fr(ra, T), fr(rb, T))
    azules = frase(Fraction(aa, ra + aa), Fraction(ab, rb + ab), fr(aa, ra + aa), fr(ab, rb + ab))
    textos = [ok, total_ambas, azules, f"Sí, porque la bolsa {mas_rojas} tiene {rmas} balotas rojas y la bolsa {otra} solo {rmen}."]
    if len(set(textos)) < 4:
        raise ValueError
    return Pregunta(
        plantilla="argumentar_probabilidad_bolsas", competencia="AR", evidencia="AR1", contenido="Estadística",
        generico=True, contexto="Matemático o científico",
        enunciado=(f"La bolsa A tiene {ra} balotas rojas y {aa} azules. La bolsa B tiene {rb} balotas rojas y {ab} azules. "
                   f"{nombre} afirma que es más probable sacar una balota roja de la bolsa {mas_rojas}, porque tiene más balotas rojas."),
        pregunta=f"¿Es correcta la afirmación de {nombre}?",
        opciones=[
            Opcion(textos[0], f"Correcta. Bolsa A: {ra}/{ra + aa} ≈ {num(float(pa), 2)}; bolsa B: {rb}/{rb + ab} ≈ {num(float(pb), 2)}. "
                              f"Es más probable en la bolsa {otra}, aunque tenga menos rojas.", True),
            Opcion(textos[1], f"Divide entre el total de las dos bolsas ({T}); cada bolsa se analiza con su propio total."),
            Opcion(textos[2], "Esas fracciones son la probabilidad de sacar una balota azul, no roja."),
            Opcion(textos[3], "Contar solo las rojas ignora cuántas balotas hay en total en cada bolsa."),
        ],
        datos={"a": [ra, aa], "b": [rb, ab], "n": nombre},
    )


@plantilla
def validar_ecuacion(rng: random.Random) -> Pregunta:
    while True:
        a = rng.randint(2, 6)
        x = rng.randint(2, 9)
        b = rng.randint(3, 20)
        c = a * x + b
        mal = Fraction(c + b, a)           # error: pasa b sumando
        if mal.denominator == 1 and mal != x:
            break
    nombre = rng.choice(NOMBRES)
    pasos = [f"Paso 1: {a}x + {b} = {c}", f"Paso 2: {a}x = {c} + {b}", f"Paso 3: {a}x = {c + b}", f"Paso 4: x = {int(mal)}"]
    return Pregunta(
        plantilla="validar_ecuacion", competencia="AR", evidencia="AR2", contenido="Álgebra y cálculo",
        generico=False, contexto="Matemático o científico",
        enunciado=f"{nombre} resolvió la ecuación {a}x + {b} = {c} así:\n\n" + "\n".join(pasos),
        pregunta=f"¿Es correcta la solución de {nombre}?",
        opciones=[
            Opcion(f"No. En el paso 2 debía restar {b} en ambos lados; la solución es x = {x}.",
                   f"Correcta. Para despejar se resta {b}: {a}x = {c} − {b} = {a * x}, y x = {a * x} ÷ {a} = {x}. "
                   f"Comprobación: {a}·{x} + {b} = {c}.", True),
            Opcion(f"Sí, porque {a} × {int(mal)} = {a * int(mal)}.",
                   f"Esa multiplicación es correcta, pero no comprueba la ecuación original: {a}·{int(mal)} + {b} = {a * int(mal) + b}, no {c}."),
            Opcion(f"No. En el paso 4 debía multiplicar por {a}; la solución es x = {a * (c + b)}.",
                   f"El paso 4 sí está bien hecho (dividir entre {a}); el error está en el paso 2."),
            Opcion(f"No. En el paso 3 la suma está mal; {c} + {b} no es {c + b}.",
                   f"La suma {c} + {b} = {c + b} es correcta; el error está antes, en el paso 2."),
        ],
        datos={"a": a, "x": x, "b": b, "n": nombre},
    )


@plantilla
def argumentar_media_nuevo_dato(rng: random.Random) -> Pregunta:
    while True:
        n = rng.randint(4, 6)
        datos = [rng.randint(30, 60) for _ in range(n)]
        media = Fraction(sum(datos), n)
        nuevo = rng.choice([rng.randint(5, 25), rng.randint(80, 120)])
        media2 = Fraction(sum(datos) + nuevo, n + 1)
        mal = Fraction(sum(datos) + nuevo, n)
        if media.denominator == 1 and media2.denominator == 1 and (mal * 100).denominator == 1:
            break
    sube = media2 > media
    nombre = rng.choice(NOMBRES)
    return Pregunta(
        plantilla="argumentar_media_nuevo_dato", competencia="AR", evidencia="AR3", contenido="Estadística",
        generico=True, contexto="Laboral u ocupacional",
        enunciado=(f"En una tienda, las ventas de {n} días fueron (en miles de pesos): {', '.join(map(str, datos))}. "
                   f"El promedio es {num(media)}. Al día siguiente se vendieron {nuevo} mil pesos. "
                   f"{nombre} dice que el promedio de los {n + 1} días sigue siendo {num(media)}, porque un solo día no cambia el promedio."),
        pregunta=f"¿Tiene razón {nombre}?",
        opciones=[
            Opcion(f"No, el nuevo promedio es {num(media2)}, porque el dato {nuevo} está {'por encima' if sube else 'por debajo'} del promedio anterior.",
                   f"Correcta. ({sum(datos)} + {nuevo}) ÷ {n + 1} = {sum(datos) + nuevo} ÷ {n + 1} = {num(media2)}.", True),
            Opcion("Sí, porque un solo dato no puede cambiar el promedio.",
                   "Cualquier dato distinto del promedio lo cambia, porque entra en la suma y en el número de datos."),
            Opcion(f"No, el nuevo promedio es {numf(Fraction(int(media) + nuevo, 2))}, el promedio entre {num(media)} y {nuevo}.",
                   f"Promediar el promedio viejo con el dato nuevo le da al nuevo dato el mismo peso que a los {n} días anteriores juntos.")
            if Fraction(int(media) + nuevo, 2) != media2 else
            Opcion(f"No, el nuevo promedio es {num(media2 + 1)}.", "Revise la suma: el total de los días dividido entre el número de días."),
            Opcion(f"No, el nuevo promedio es {numf(Fraction(sum(datos) + nuevo, n))}, porque se suma el nuevo dato y se divide entre {n}.",
                   f"Se divide entre {n}, pero ahora hay {n + 1} días."),
        ],
        datos={"v": datos, "x": nuevo, "n": nombre},
    )


# =============================================================== AMPLIACIÓN: más variedad por competencia
@plantilla
def escala_plano(rng: random.Random) -> Pregunta:
    escala = rng.choice([50, 100, 200, 250])
    while True:
        largo = rng.randrange(6, 21)
        ancho = rng.randrange(4, largo)
        real_cm = largo * escala
        if real_cm % 10 == 0 and 3 <= real_cm / 100 <= 40:
            break
    ok = Fraction(real_cm, 100)
    con_ancho = Fraction(ancho * escala, 100)
    vals = [ok, Fraction(real_cm, 1000), con_ancho, Fraction(largo)]
    if len(set(vals)) < 4:
        return escala_plano(rng)

    def m(v):
        return f"{numf(v)} m"
    lugar = rng.choice(["un salón comunal", "una biblioteca", "un aula", "una cancha cubierta"])
    return Pregunta(
        plantilla="escala_plano", competencia="IR", evidencia="IR2", contenido="Geometría",
        generico=True, contexto="Comunitario o social",
        enunciado=(f"La figura muestra el plano de {lugar} dibujado a escala 1:{escala}; "
                   f"es decir, 1 cm en el plano representa {escala} cm en la realidad."),
        pregunta="¿Cuál es el largo real?",
        figura=F.plano_escala(largo, ancho, f"Escala 1:{escala}", f"{largo} cm", f"{ancho} cm"),
        opciones=[
            Opcion(m(ok), f"Correcta. {largo} cm × {escala} = {num(real_cm)} cm en la realidad, y como 1 m = 100 cm, "
                          f"{num(real_cm)} cm ÷ 100 = {numf(ok)} m.", True),
            Opcion(m(vals[1]), f"Multiplica bien por la escala ({num(real_cm)} cm), pero divide entre 1.000 "
                               "para pasar a metros; 1 m tiene 100 cm, no 1.000."),
            Opcion(m(con_ancho), f"Usa el ancho del plano ({ancho} cm) en lugar del largo ({largo} cm)."),
            Opcion(m(vals[3]), f"Lee la medida del plano ({largo} cm) como si fuera la real en metros, sin usar la escala."),
        ],
        datos={"l": largo, "a": ancho, "e": escala, "x": lugar},
    )


@plantilla
def coordenadas_plano(rng: random.Random) -> Pregunta:
    entorno, modo = situacion(rng, [(e, m) for e in ("barrio", "finca") for m in ("coordenadas", "lugar")])
    lugares = (["Colegio", "Parque", "Tienda", "Iglesia", "Cancha", "Puesto de salud"] if entorno == "barrio"
               else ["Establo", "Huerta", "Pozo", "Casa", "Galpón", "Corral"])
    rng.shuffle(lugares)
    usados, puntos = set(), []
    while len(puntos) < 4:
        x, y = rng.choice([-1, 1]) * rng.randint(1, 5), rng.choice([-1, 1]) * rng.randint(1, 5)
        lejos = all(abs(x - a) + abs(y - b) >= 4 for a, b in usados)
        if abs(x) != abs(y) and abs(x) >= 2 and (y, x) not in usados and lejos:
            usados.add((x, y))
            puntos.append((x, y, lugares[len(puntos)]))
    x, y, lugar = puntos[0]

    def par(a, b):
        return f"({num(a)}, {num(b)})".replace("-", "−")
    enun = (f"En el plano cartesiano se ubicaron algunos lugares de {'un barrio' if entorno == 'barrio' else 'una finca'}. "
            "Cada cuadro de la cuadrícula mide una unidad.")
    if modo == "coordenadas":
        preg = f"¿Cuáles son las coordenadas del lugar marcado como «{lugar}»?"
        ops = [Opcion(par(x, y), f"Correcta. Desde el origen se avanzan {num(abs(x))} unidades hacia la {'derecha' if x > 0 else 'izquierda'} "
                                 f"(x = {num(x)}) y {num(abs(y))} hacia {'arriba' if y > 0 else 'abajo'} (y = {num(y)}). "
                                 "Primero se escribe x y luego y.".replace("-", "−"), True),
               Opcion(par(y, x), "Escribe primero la coordenada y y luego la x; en un par ordenado va primero x."),
               Opcion(par(-x, y), "Se equivoca en el signo de x (a la izquierda del eje y, x es negativa)."),
               Opcion(par(x, -y), "Se equivoca en el signo de y (debajo del eje x, y es negativa).")]
    else:
        preg = f"¿Qué lugar está en el punto {par(x, y)}?"
        ops = [Opcion(lugar, f"Correcta. Se avanza primero en x ({num(x)}) y luego en y ({num(y)}).".replace("-", "−"), True)]
        for qx, qy, nom in puntos[1:]:
            ops.append(Opcion(nom, f"Ese lugar está en {par(qx, qy)}."))
    return Pregunta(
        plantilla="coordenadas_plano", competencia="IR", evidencia="IR1", contenido="Geometría",
        generico=True, contexto="Comunitario o social", enunciado=enun, pregunta=preg,
        figura=F.plano_cartesiano(puntos), opciones=ops,
        datos={"x": x, "y": y, "puntos": [list(q) for q in puntos], "m": modo},
    )


@plantilla
def tabla_a_expresion(rng: random.Random) -> Pregunta:
    m = rng.randint(2, 6)
    b = rng.randint(2, 9)  # con b = 1 una opción se escribiría "1x"
    if m == b:
        return tabla_a_expresion(rng)
    xs = [1, 2, 3, 4]
    ys = [m * x + b for x in xs]
    contexto = rng.choice([
        (("En un salón se organizan mesas en fila para una reunión. La tabla muestra cuántas sillas caben "
          "según el número de mesas."), "Mesas (x)", "Sillas (y)", "Comunitario o social"),
        (("Una plataforma de música cobra una inscripción y un valor fijo por cada mes. La tabla muestra el "
          "costo total, en miles de pesos, según los meses de uso."), "Meses (x)", "Costo en miles (y)", "Familiar o personal"),
        ("Un vivero registra la altura de una planta, en centímetros, desde que la sembró.",
         "Semanas (x)", "Altura en cm (y)", "Matemático o científico"),
    ])
    texto, cx, cy, ctx = contexto
    return Pregunta(
        plantilla="tabla_a_expresion", competencia="IR", evidencia="IR2", contenido="Álgebra y cálculo",
        generico=True, contexto=ctx, enunciado=texto,
        tabla=[[cx] + [str(x) for x in xs], [cy] + [num(v) for v in ys]],
        pregunta="¿Cuál expresión permite calcular y a partir de x?",
        opciones=[
            Opcion(f"y = {m}x + {b}", f"Correcta. Cada vez que x aumenta 1, y aumenta {m}; por eso el coeficiente de x es {m}. "
                                      f"Con x = 1: {m} + {b} = {ys[0]}, y con x = 4: {m} × 4 + {b} = {ys[3]}. Cumple todos los datos.", True),
            Opcion(f"y = {m + b}x", f"Solo cumple el primer dato ({m + b} × 1 = {ys[0]}); con x = 2 da {2 * (m + b)} y la tabla dice {ys[1]}."),
            Opcion(f"y = {b}x + {m}", f"Intercambia el aumento por cada unidad y el valor inicial; con x = 2 da "
                                      f"{2 * b + m} y la tabla dice {ys[1]}."),
            Opcion(f"y = x + {ys[0] - 1}", f"Ajusta el primer dato pero supone que y aumenta 1 cada vez; con x = 2 da "
                                           f"{ys[0] + 1} y la tabla dice {ys[1]}."),
        ],
        datos={"m": m, "b": b, "c": cx},
    )


@plantilla
def argumentar_escala_area(rng: random.Random) -> Pregunta:
    a = rng.randint(4, 15)
    b = rng.randint(3, 12)
    if a <= b:
        return argumentar_escala_area(rng)
    k, palabra = rng.choice([(2, "el doble"), (3, "el triple")])
    area = a * b
    nueva = (k * a) * (k * b)
    per = 2 * (a + b)
    nombre = rng.choice(NOMBRES)
    return Pregunta(
        plantilla="argumentar_escala_area", competencia="AR", evidencia="AR1", contenido="Geometría",
        generico=True, contexto="Laboral u ocupacional",
        enunciado=(f"Una huerta rectangular mide {a} m de largo y {b} m de ancho. Se va a construir otra huerta "
                   f"cuyo largo y cuyo ancho sean {palabra} de los de la primera. {nombre} afirma que el área "
                   f"de la nueva huerta también será {palabra} del área de la primera."),
        pregunta=f"¿Es correcta la afirmación de {nombre}?",
        opciones=[
            Opcion(f"No, porque el área pasa de {num(area)} m² a {num(nueva)} m², es decir, se multiplica por {k * k}.",
                   f"Correcta. Nueva área: {k * a} × {k * b} = {num(nueva)} m². Al multiplicar cada lado por {k}, "
                   f"el área se multiplica por {k} × {k} = {k * k}.", True),
            Opcion(f"Sí, porque el área pasa de {num(area)} m² a {num(k * area)} m², es decir, se multiplica por {k}.",
                   f"Multiplica el área por {k}, como si solo cambiara un lado. Si cambian los dos lados, "
                   f"el área se multiplica por {k * k}."),
            Opcion(f"Sí, porque el perímetro pasa de {num(per)} m a {num(k * per)} m, es decir, se multiplica por {k}.",
                   f"Lo que dice del perímetro es cierto, pero la afirmación es sobre el área, que se multiplica por {k * k}."),
            Opcion(f"No, porque el área pasa de {num(area)} m² a {num(k ** 3 * area)} m², es decir, se multiplica por {k ** 3}.",
                   f"Multiplica por {k}³ como si fuera un volumen; en un área hay dos dimensiones, así que el factor es {k}²."),
        ],
        datos={"a": a, "b": b, "k": k},
    )


@plantilla
def argumentar_planes(rng: random.Random) -> Pregunta:
    while True:
        fa = rng.randrange(20_000, 60_001, 5_000)
        cb = rng.randrange(6_000, 12_001, 1_000)
        dif_c = rng.randrange(1_000, 4_001, 500)
        cruce = rng.randint(4, 10)
        ca = cb + dif_c
        fb = fa + dif_c * cruce
        n = cruce + rng.randint(2, 5)
        m = rng.randint(2, cruce - 1)
        if fb <= 150_000:
            break
    costo_a, costo_b = fa + ca * n, fb + cb * n
    nombre = rng.choice(NOMBRES)
    lugar = rng.choice(["Un gimnasio", "Una academia de baile", "Una escuela de natación"])
    return Pregunta(
        plantilla="argumentar_planes", competencia="AR", evidencia="AR1", contenido="Álgebra y cálculo",
        generico=True, contexto="Familiar o personal",
        enunciado=(f"{lugar} ofrece dos planes mensuales. {nombre} afirma que el plan A siempre es "
                   "más económico, sin importar cuántas clases se tomen."),
        tabla=[["Plan", "Inscripción mensual", "Valor por clase"], ["A", pesos(fa), pesos(ca)], ["B", pesos(fb), pesos(cb)]],
        pregunta=f"¿Es correcta la afirmación de {nombre}?",
        opciones=[
            Opcion(f"No, porque con {n} clases el plan A cuesta {pesos(costo_a)} y el plan B cuesta {pesos(costo_b)}.",
                   f"Correcta. Plan A: {pesos(fa)} + {pesos(ca)} × {n} = {pesos(costo_a)}. Plan B: {pesos(fb)} + "
                   f"{pesos(cb)} × {n} = {pesos(costo_b)}. Los planes cuestan lo mismo con {cruce} clases; "
                   "con más clases, el B es más barato.", True),
            Opcion(f"Sí, porque la inscripción del plan A ({pesos(fa)}) es menor que la del plan B ({pesos(fb)}).",
                   "Solo mira el valor fijo. Como cada clase del A cuesta más, con muchas clases la diferencia se invierte."),
            Opcion(f"Sí, porque con 1 clase el plan A cuesta {pesos(fa + ca)} y el plan B cuesta {pesos(fb + cb)}.",
                   "El cálculo es correcto, pero un solo caso no prueba que algo pase «siempre»; con más clases el B es más barato."),
            Opcion(f"No, porque con {m} clases el plan A cuesta {pesos(fa + ca * m)} y el plan B cuesta {pesos(fb + cb * m)}.",
                   f"Los valores son correctos, pero con {m} clases el A es más barato: ese caso apoya la afirmación, no la refuta."),
        ],
        datos={"fa": fa, "ca": ca, "fb": fb, "cb": cb, "n": n, "m": m},
    )


@plantilla
def sistema_boletas(rng: random.Random) -> Pregunta:
    ctx, pide = situacion(rng, [(c, k) for c in ("teatro", "partido", "almuerzo") for k in ("caro", "barato")])
    evento, total_txt, txt_precios, preg_caro, preg_barato = {
        "teatro": ("una obra de teatro del colegio", "boletas", "las de adulto a {pa} y las de niño a {pn}",
                   "¿Cuántas boletas de adulto se vendieron?", "¿Cuántas boletas de niño se vendieron?"),
        "partido": ("un partido del torneo municipal", "boletas", "las de tribuna preferencial a {pa} y las de general a {pn}",
                    "¿Cuántas boletas de tribuna preferencial se vendieron?", "¿Cuántas boletas de general se vendieron?"),
        "almuerzo": ("un almuerzo de integración", "almuerzos", "los almuerzos con carne a {pa} y los vegetarianos a {pn}",
                     "¿Cuántos almuerzos con carne se vendieron?", "¿Cuántos almuerzos vegetarianos se vendieron?")}[ctx]
    pn = rng.randrange(3_000, 8_001, 1_000)
    pa = pn + rng.randrange(2_000, 6_001, 1_000)
    adultos = rng.randint(40, 160)
    ninos = rng.randint(40, 160)
    if adultos == ninos:
        raise ValueError
    total = adultos + ninos
    recaudo = adultos * pa + ninos * pn
    pedido, otro = (adultos, ninos) if pide == "caro" else (ninos, adultos)
    cand = [(otro, "Es la cantidad del otro tipo, no la que se pregunta."),
            (Fraction(total, 2), "Reparte por mitades; eso solo sirve si se vendió la misma cantidad de cada tipo."),
            (Fraction(recaudo, pa if pide == "caro" else pn), "Divide todo el recaudo entre un solo precio, como si solo hubiera un tipo."),
            (Fraction(recaudo - total * pn, pn), "Plantea bien la resta, pero divide entre el precio menor y no entre la diferencia de precios."),
            (Fraction(recaudo, pa + pn), "Divide el recaudo entre la suma de los precios.")]
    cand = [(int(v), j) for v, j in cand if Fraction(v).denominator == 1]
    return Pregunta(
        plantilla="sistema_boletas", competencia="FE", evidencia="FE3", contenido="Álgebra y cálculo",
        generico=True, contexto="Comunitario o social",
        enunciado=(f"Para {evento} se vendieron {num(total)} {total_txt}: " + txt_precios.format(pa=pesos(pa), pn=pesos(pn))
                   + f". En total se recogieron {pesos(recaudo)}."),
        pregunta=preg_caro if pide == "caro" else preg_barato,
        opciones=[
            Opcion(num(pedido), f"Correcta. Si todos fueran del precio menor se recogerían {pesos(total * pn)}. Sobran "
                                f"{pesos(recaudo - total * pn)}, y cada uno del precio mayor aporta {pesos(pa - pn)} más: "
                                f"{pesos(recaudo - total * pn)} ÷ {pesos(pa - pn)} = {num(adultos)} del precio mayor y "
                                f"{num(total)} − {num(adultos)} = {num(ninos)} del precio menor.", True),
            *_elegir_distractores(pedido, cand),
        ],
        datos={"pa": pa, "pn": pn, "a": adultos, "n": ninos, "k": pide},
    )


# =============================================================== AMPLIACIÓN 2: formatos frecuentes en exámenes reales 2024-2025
def _raiz3(c) -> str:
    """c·√3 con c racional, escrito como en el examen: 2√3, √3/2, 5√3/3."""
    c = Fraction(c)
    k = "" if c.numerator == 1 else str(c.numerator)
    return f"{k}√3" if c.denominator == 1 else f"{k}√3/{c.denominator}"


@plantilla
def ordenar_negativos(rng: random.Random) -> Pregunta:
    entero = rng.randint(3, 9)
    decs = rng.sample(["1", "2", "3", "4", "5", "6", "7", "8", "9", "05", "09", "15", "25", "35", "45", "53", "62", "75", "84"], 4)
    vals = [-(entero + int(d) / 10 ** len(d)) for d in decs]
    if len({round(v, 4) for v in vals}) < 4:
        raise ValueError
    nombres = rng.sample(["Santiago", "Ximena", "Mariana", "Orlando", "Lucía", "Tomás", "Paula", "Esteban"], 4)
    txt = {n: f"−{entero},{d}" for n, d in zip(nombres, decs)}
    val = dict(zip(nombres, vals))
    dec_int = dict(zip(nombres, (int(d) for d in decs)))
    ok = sorted(nombres, key=lambda n: val[n])
    al_reves = ok[::-1]
    por_cifras = sorted(nombres, key=lambda n: dec_int[n])
    por_cifras_inv = por_cifras[::-1]
    ordenes = [ok, al_reves, por_cifras, por_cifras_inv]
    if len({tuple(o) for o in ordenes}) < 4:
        raise ValueError
    enunciado, encabezado = situacion(rng, [
        ("Un médico midió la presión pleural de cuatro pacientes. Los valores fueron:", "Presión pleural (cmH₂O)"),
        ("Durante una noche de helada, cuatro personas midieron la temperatura mínima en su finca. Los valores fueron:",
         "Temperatura (°C)"),
    ])
    return Pregunta(
        plantilla="ordenar_negativos", competencia="IR", evidencia="IR1", contenido="Álgebra y cálculo",
        generico=True, contexto="Matemático o científico",
        enunciado=enunciado,
        tabla=[["Persona", *nombres], [encabezado, *(txt[n] for n in nombres)]],
        pregunta="Al ordenar los valores de menor a mayor, ¿en qué orden quedan las personas?",
        opciones=[
            Opcion(", ".join(ok), "Correcta. Entre números negativos, es menor el que está más lejos del cero: "
                                   + " < ".join(txt[n] for n in ok) + ".", True),
            Opcion(", ".join(al_reves), "Ordena como si fueran positivos (por su valor absoluto); con negativos el orden se invierte."),
            Opcion(", ".join(por_cifras), "Compara las cifras decimales como si fueran números enteros (por ejemplo, 09 como 9 y 6 como 6) "
                                          "y además ignora el signo. Hay que comparar décimas con décimas: 0,6 = 0,60."),
            Opcion(", ".join(por_cifras_inv), "Compara las cifras decimales como enteros (no iguala la cantidad de decimales); "
                                              "0,6 es lo mismo que 0,60, no menos que 0,09."),
        ],
        datos={"n": nombres, "d": decs, "e": entero},
    )


@plantilla
def venn_transporte(rng: random.Random) -> Pregunta:
    (a, b, tema, verbo_a, verbo_b), q = situacion(rng, [(c, q) for c in (
        ("Bicicleta", "Bus", "el medio de transporte que usan para ir al trabajo", "usan bicicleta", "usan bus"),
        ("Fútbol", "Baloncesto", "el deporte que practican", "practican fútbol", "practican baloncesto"),
        ("Inglés", "Francés", "el idioma que estudian", "estudian inglés", "estudian francés"))
        for q in ("en_a", "solo_a", "exactamente_una", "al_menos_una")])
    solo_a, ambos, solo_b, ninguno = (rng.randint(5, 40) for _ in range(4))
    total = solo_a + ambos + solo_b + ninguno
    if q == "en_a":
        preg = f"¿Cuántas personas {verbo_a}?"
        ok = solo_a + ambos
        expl = f"Se suman las dos regiones del círculo «{a}»: {solo_a} + {ambos} = {ok}."
        cand = [(solo_a, f"Cuenta solo la parte exclusiva; faltan los {ambos} de la intersección."),
                (solo_a + ambos + solo_b, "Suma los dos círculos completos (la unión)."),
                (solo_a + ambos + ninguno, "Suma también a quienes están por fuera de los círculos."),
                (total - solo_a, "Resta del total a quienes justamente debían contarse.")]
    elif q == "solo_a":
        preg = f"¿Cuántas personas {verbo_a}, pero no {verbo_b.split(' ', 1)[1] if ' ' in verbo_b else verbo_b}?"
        preg = f"¿Cuántas personas {verbo_a} y no {verbo_b}?"
        ok = solo_a
        expl = f"Es la parte del círculo «{a}» que no toca al otro círculo: {solo_a}."
        cand = [(solo_a + ambos, "Incluye la intersección; esas personas también eligieron la otra opción."),
                (solo_a + solo_b, "Cuenta a quienes eligieron solo una opción, sea cual sea."),
                (ambos, "Es la intersección: quienes eligieron las dos opciones."),
                (total - solo_b, "Resta solo la parte exclusiva del otro círculo.")]
    elif q == "exactamente_una":
        preg = "¿Cuántas personas eligieron exactamente una de las dos opciones?"
        ok = solo_a + solo_b
        expl = f"Se suman las partes de los círculos que no se cruzan: {solo_a} + {solo_b} = {ok}."
        cand = [(solo_a + ambos + solo_b, "Incluye la intersección; esas personas eligieron las dos."),
                (ambos, "Es la intersección: eligieron las dos opciones, no una sola."),
                (total - ambos, "Resta la intersección del total, pero deja a quienes no eligieron ninguna."),
                (solo_a, "Cuenta solo un círculo.")]
    else:
        preg = "¿Cuántas personas eligieron al menos una de las dos opciones?"
        ok = total - ninguno
        expl = f"Son todas las regiones de los círculos: {solo_a} + {ambos} + {solo_b} = {ok}, o {total} − {ninguno}."
        cand = [(solo_a + solo_b, "Deja por fuera a quienes eligieron las dos."),
                (solo_a + 2 * ambos + solo_b, "Cuenta dos veces la intersección."),
                (total, "Incluye a quienes no eligieron ninguna."),
                (ninguno, "Es el número de quienes no eligieron ninguna.")]
    return Pregunta(
        plantilla="venn_transporte", competencia="FE", evidencia="FE1", contenido="Estadística",
        generico=True, contexto="Comunitario o social",
        enunciado=(f"Se preguntó a {total} personas por {tema}. El diagrama muestra los resultados; "
                   "el número de afuera corresponde a quienes no eligieron ninguna de las dos opciones."),
        figura=F.venn2(a, b, solo_a, ambos, solo_b, ninguno),
        pregunta=preg,
        opciones=[Opcion(num(ok), "Correcta. " + expl, True), *_elegir_distractores(ok, cand)],
        datos={"r": [solo_a, ambos, solo_b, ninguno], "q": q},
    )


@plantilla
def trigonometria_rampa(rng: random.Random) -> Pregunta:
    h = rng.choice([2, 4, 6, 8, 10, 12])
    ang = rng.choice([30, 60])
    mitad = Fraction(h, 2)
    if ang == 30:
        ok, sen, tan = _raiz3(mitad), numf(mitad), _raiz3(Fraction(h, 3))
    else:
        ok, sen, tan = numf(mitad), _raiz3(mitad), _raiz3(h)
    objeto = rng.choice(["Un camión despliega una rampa", "Para subir sillas de ruedas a una tarima se instala una rampa"])
    return Pregunta(
        plantilla="trigonometria_rampa", competencia="FE", evidencia="FE1", contenido="Geometría",
        generico=False, contexto="Laboral u ocupacional",
        enunciado=(f"{objeto} de {h} metros de largo que forma un ángulo de {ang}° con el suelo, como muestra la figura. "
                   "La tabla muestra algunos valores de seno y coseno."),
        tabla=[["x", "30°", "60°"], ["sen(x)", "1/2", "√3/2"], ["cos(x)", "√3/2", "1/2"]],
        figura=F.rampa(ang, f"{h} m", f"{ang}°"),
        pregunta="¿Cuál es la distancia horizontal L, en metros, que ocupa la rampa?",
        opciones=[
            Opcion(f"{ok} m", f"Correcta. L es el cateto adyacente al ángulo de {ang}° y la rampa es la hipotenusa: "
                              f"L = {h} × cos({ang}°) = {ok} m.", True),
            Opcion(f"{sen} m", f"Usa el seno: {h} × sen({ang}°) da la altura (cateto opuesto), no la distancia horizontal."),
            Opcion(f"{tan} m", "Usa la tangente con la hipotenusa; la tangente relaciona los dos catetos, no la hipotenusa."),
            Opcion(f"{h} m", "Supone que la distancia horizontal es igual al largo de la rampa; eso solo pasaría si la rampa fuera plana."),
        ],
        datos={"h": h, "a": ang},
    )


@plantilla
def traslacion_plano(rng: random.Random) -> Pregunta:
    while True:
        verts = [(rng.randint(-5, 5), rng.randint(-5, 5)) for _ in range(3)]
        area2 = abs((verts[1][0] - verts[0][0]) * (verts[2][1] - verts[0][1]) - (verts[2][0] - verts[0][0]) * (verts[1][1] - verts[0][1]))
        if area2 >= 12 and len(set(verts)) == 3 and all(v[0] != 0 and v[1] != 0 for v in verts):
            break
    hx = rng.choice([-4, -3, -2, 2, 3, 4])
    ky = rng.choice([-4, -3, -2, 2, 3, 4])
    if abs(hx) == abs(ky):
        raise ValueError
    x, y = verts[1]

    def par(a, b):
        return f"({a}, {b})".replace("-", "−")
    cand = [par(x + hx, y + ky), par(x - hx, y - ky), par(x + ky, y + hx), par(x + hx, y)]
    if len(set(cand)) < 4:
        raise ValueError
    dir_x = f"{abs(hx)} unidades a la {'derecha' if hx > 0 else 'izquierda'}"
    dir_y = f"{abs(ky)} unidades hacia {'arriba' if ky > 0 else 'abajo'}"
    return Pregunta(
        plantilla="traslacion_plano", competencia="IR", evidencia="IR2", contenido="Geometría",
        generico=True, contexto="Matemático o científico",
        enunciado=f"El triángulo ABC se traslada {dir_x} y {dir_y}.",
        figura=F.poligono_plano([(*verts[0], "A"), (*verts[1], "B"), (*verts[2], "C")]),
        pregunta="¿Cuáles son las coordenadas del vértice B después de la traslación?",
        opciones=[
            Opcion(cand[0], f"Correcta. B = {par(x, y)}. A la x se le suma {hx} y a la y se le suma {ky}: "
                            f"{par(x + hx, y + ky)}.".replace("suma -", "suma −"), True),
            Opcion(cand[1], "Mueve el punto en las direcciones contrarias a las indicadas."),
            Opcion(cand[2], "Intercambia los movimientos: aplica a x el desplazamiento vertical y a y el horizontal."),
            Opcion(cand[3], "Solo aplica el desplazamiento horizontal y olvida el vertical."),
        ],
        datos={"v": [list(v) for v in verts], "h": hx, "k": ky},
    )


@plantilla
def mediana_sin_extremos(rng: random.Random) -> Pregunta:
    while True:
        datos = sorted(rng.sample(range(8, 60), 7))
        media7 = Fraction(sum(datos), 7)
        media5 = Fraction(sum(datos[1:-1]), 5)
        if media7 != media5:
            break
    med = datos[3]
    return Pregunta(
        plantilla="mediana_sin_extremos", competencia="AR", evidencia="AR1", contenido="Estadística",
        generico=True, contexto="Familiar o personal",
        enunciado=("Una persona registró durante siete días el tiempo, en minutos, que tardó en llegar a su trabajo. "
                   "La tabla 1 muestra los tiempos ordenados de menor a mayor. Luego eliminó el menor y el mayor "
                   "tiempo y así obtuvo una segunda tabla."),
        tabla=[["Tiempo (minutos)", *map(str, datos)]],
        pregunta="¿Cuál de las siguientes afirmaciones sobre los tiempos de la segunda tabla es verdadera?",
        opciones=[
            Opcion("La mediana es igual a la mediana de los tiempos de la tabla 1.",
                   f"Correcta. Al quitar un dato de cada extremo, el dato del centro sigue siendo el mismo: {med} minutos.", True),
            Opcion("La mediana es mayor que la mediana de los tiempos de la tabla 1.",
                   f"Las dos medianas valen {med}; quitar el mayor y el menor no mueve el dato central."),
            Opcion("La mediana es menor que la mediana de los tiempos de la tabla 1.",
                   f"Las dos medianas valen {med}; quitar el mayor y el menor no mueve el dato central."),
            Opcion("El promedio es igual al promedio de los tiempos de la tabla 1.",
                   f"El promedio sí cambia: con 7 datos es {numf(media7)} y con 5 datos es {numf(media5)}."),
        ],
        datos={"t": datos},
    )


@plantilla
def porcentaje_a_grafica(rng: random.Random) -> Pregunta:
    generos, tema = situacion(rng, [(["Salsa", "Vallenato", "Pop", "Reguetón"], "su género musical favorito"),
                                    (["Fútbol", "Natación", "Ciclismo", "Patinaje"], "el deporte que más les gusta ver"),
                                    (["Arepa", "Empanada", "Buñuelo", "Pandebono"], "lo que prefieren comprar en el descanso")])
    n = rng.choice([40, 60, 80, 120, 200, 300])
    while True:
        p = [rng.randrange(5, 60, 5) for _ in range(3)]
        p.append(100 - sum(p))
        if p[3] >= 5 and len(set(p)) == 4 and all(n * x % 100 == 0 for x in p):
            break
    ok = [n * x // 100 for x in p]
    i, j = rng.sample(range(4), 2)
    cambiada = ok[:]
    cambiada[i], cambiada[j] = cambiada[j], cambiada[i]
    g = rng.randrange(4)
    no_les = ok[:]
    no_les[g] = n - ok[g]
    series = [ok, p[:], cambiada, no_les]
    if len({tuple(s) for s in series}) < 4:
        raise ValueError
    orden = list(range(4))
    rng.shuffle(orden)
    pos = {orden[k]: LETRAS_FIG[k] for k in range(4)}
    figura = F.opciones_barras(generos, [series[orden[k]] for k in range(4)], "Estudiantes")
    ops = [
        Opcion(f"Gráfica {pos[0]}", "Correcta. Cada barra es el porcentaje por el total: "
               + "; ".join(f"{generos[t]}: {n} × {p[t]} ÷ 100 = {ok[t]}" for t in range(4)) + ".", True),
        Opcion(f"Gráfica {pos[1]}", "Dibuja los porcentajes como si fueran la cantidad de estudiantes."),
        Opcion(f"Gráfica {pos[2]}", f"Intercambia los valores de {generos[i]} y {generos[j]}."),
        Opcion(f"Gráfica {pos[3]}", f"En {generos[g]} dibuja a quienes NO eligieron esa opción: {n} − {ok[g]} = {n - ok[g]}."),
    ]
    ops.sort(key=lambda o: o.texto)
    lista = "; ".join(f"{generos[t]}, {p[t]} %" for t in range(4))
    q = Pregunta(
        plantilla="porcentaje_a_grafica", competencia="IR", evidencia="IR2", contenido="Estadística",
        generico=True, contexto="Comunitario o social",
        enunciado=(f"Se preguntó a {n} estudiantes por {tema} y cada uno eligió una sola opción. "
                   f"Los resultados, en porcentaje, fueron: {lista}."),
        pregunta="¿Cuál de las siguientes gráficas representa correctamente la cantidad de estudiantes que eligió cada opción?",
        figura=figura, opciones=ops, datos={"n": n, "p": p, "o": orden, "s": series},
    )
    q.fijas = True
    return q


@plantilla
def principio_multiplicativo(rng: random.Random) -> Pregunta:
    a, b, c = rng.randint(2, 6), rng.randint(2, 5), rng.randint(2, 4)
    ok = a * b * c
    enun, preg, tercero = situacion(rng, [
        (f"Para el uniforme de un equipo de fútbol hay {a} colores posibles para la camiseta, {b} para la pantaloneta y {c} para las medias.",
         "¿Cuántos uniformes diferentes se pueden formar?", "las medias"),
        (f"En un restaurante, el almuerzo trae una sopa a escoger entre {a}, un plato fuerte entre {b} y un jugo entre {c}.",
         "¿Cuántos almuerzos diferentes se pueden pedir?", "los jugos"),
        (f"Para ir de un pueblo a otro hay {a} caminos hasta la vereda, {b} caminos de la vereda al río y {c} formas de cruzar el río.",
         "¿Cuántas rutas diferentes hay para ir del pueblo hasta el otro lado del río?", "las formas de cruzar el río"),
    ])
    cand = [(a + b + c, "Suma las opciones; como se escoge una de cada grupo al mismo tiempo, se multiplican."),
            (a * b + c, "Multiplica solo dos grupos y al final suma el tercero."),
            (a * b, f"Olvida contar {tercero}."),
            (a * c + b, "Multiplica solo dos grupos y al final suma el tercero.")]
    return Pregunta(
        plantilla="principio_multiplicativo", competencia="FE", evidencia="FE3", contenido="Estadística",
        generico=True, contexto="Comunitario o social",
        enunciado=enun,
        pregunta=preg,
        opciones=[Opcion(num(ok), f"Correcta. Por cada opción del primer grupo hay {b} del segundo, y por cada combinación hay {c} del tercero: "
                                  f"{a} × {b} × {c} = {ok}.", True),
                  *_elegir_distractores(ok, cand)],
        datos={"a": a, "b": b, "c": c},
    )


# Los módulos con las plantillas nuevas se registran al importarse
from . import plantillas_alg, plantillas_arg, plantillas_est, plantillas_fe, plantillas_geo  # noqa: E402, F401

# Nivel de dificultad de las plantillas de este archivo (1 = lectura o un paso, 2 = dos pasos,
# 3 = varios pasos o argumentación exigente). Las de los otros módulos lo declaran en @plantilla.
for _n in ("lectura_grafica_barras", "tabla_a_grafica", "tabla_precios_ciudades", "grafica_lineas_mayor_aumento",
           "coordenadas_plano", "ordenar_negativos", "traslacion_plano", "mediana_datos_desordenados",
           "torta_a_cantidad"):
    NIVEL[_n] = 1
for _n in ("sistema_boletas", "trigonometria_rampa", "argumentar_escala_area", "argumentar_planes",
           "venn_transporte", "argumentar_probabilidad_bolsas", "conteo_combinaciones"):
    NIVEL[_n] = 3
