"""Formulación y ejecución, evidencia 2.2: ejecutar un plan de solución que ya está dado.

El enunciado describe un procedimiento paso a paso y se pide el resultado de aplicarlo a un caso.
Los distractores salen de saltarse un paso, hacer los pasos en otro orden o detenerse antes.
"""
from __future__ import annotations

import random
from fractions import Fraction

from .base import NOMBRES, a_numero, comprueba, correcta, numf, plantilla, situacion
from .modelo import Opcion, Pregunta, num


def _ok(texto, just):
    return Opcion(texto, "Correcta. " + just, True)


@plantilla(nivel=2)
def ejecutar_procedimiento(rng: random.Random) -> Pregunta:
    sit = situacion(rng, ["porcentaje", "temperatura", "nota", "propina"])
    nombre = rng.choice(NOMBRES)
    if sit == "porcentaje":
        V = rng.randrange(40_000, 400_001, 2_000)
        diez, cinco = Fraction(V, 10), Fraction(V, 20)
        ok = diez + cinco
        enun = (f"Para calcular mentalmente el 15 % de una cantidad, {nombre} hace esto: primero calcula el 10 % "
                "(divide entre 10), después calcula la mitad de ese resultado y al final suma los dos resultados.")
        preg = f"Si aplica ese procedimiento a ${num(V)}, ¿qué resultado obtiene?"
        fmt = lambda x: f"${num(x)}"  # noqa: E731
        cands = [(diez, "Se queda en el primer paso: eso es solo el 10 %."),
                 (cinco, "Es la mitad del 10 %, es decir, el 5 %; falta sumar los dos resultados."),
                 (Fraction(V, 2) + diez, "Calcula la mitad de la cantidad completa en lugar de la mitad del 10 %.")]
        expl = f"10 % de ${num(V)} = ${num(diez)}; la mitad es ${num(cinco)}; ${num(diez)} + ${num(cinco)} = ${num(ok)}."
        datos = {"V": V}
    elif sit == "temperatura":
        C = rng.choice(range(5, 41, 5))
        ok = Fraction(C * 9, 5) + 32
        enun = ("Para pasar una temperatura de grados Celsius a grados Fahrenheit se multiplica por 9, el resultado se "
                "divide entre 5 y, al final, se le suman 32.")
        preg = f"Un termómetro marca {C} °C. ¿Cuántos grados Fahrenheit son?"
        fmt = lambda x: f"{numf(x)} °F"  # noqa: E731
        cands = [(Fraction(C * 9, 5), "Olvida el último paso: falta sumar 32."),
                 (Fraction((C + 32) * 9, 5), "Suma 32 al principio; el orden de los pasos cambia el resultado."),
                 (Fraction(C + 32), "Solo hace el último paso: se salta la multiplicación y la división.")]
        expl = f"{C} × 9 = {C * 9}; {C * 9} ÷ 5 = {numf(Fraction(C * 9, 5))}; {numf(Fraction(C * 9, 5))} + 32 = {numf(ok)}."
        datos = {"C": C}
    elif sit == "nota":
        t = [Fraction(rng.randint(25, 50), 10) for _ in range(3)]
        ex = Fraction(rng.randint(20, 50), 10)
        prom = sum(t) / 3
        ok = prom * Fraction(6, 10) + ex * Fraction(4, 10)
        if (prom * 10).denominator != 1 or (ok * 100).denominator != 1:
            raise ValueError
        enun = (f"En el colegio de {nombre}, la nota del periodo se calcula así: se promedian las notas de los tres "
                "talleres, ese promedio se multiplica por 0,6, la nota del examen se multiplica por 0,4 y se suman "
                f"los dos resultados. {nombre} sacó {numf(t[0])}, {numf(t[1])} y {numf(t[2])} en los talleres y "
                f"{numf(ex)} en el examen.")
        preg = f"¿Cuál es la nota del periodo de {nombre}?"
        fmt = numf
        cands = [((sum(t) + ex) / 4, "Promedia las cuatro notas como si valieran lo mismo; no aplica los pesos 0,6 y 0,4."),
                 (prom, "Se queda en el primer paso: es solo el promedio de los talleres."),
                 (prom * Fraction(4, 10) + ex * Fraction(6, 10), "Cambia los pesos: el 0,6 es para los talleres y el 0,4 para el examen."),
                 (sum(t) * Fraction(6, 10) + ex * Fraction(4, 10), "No promedia los talleres: multiplica su suma por 0,6.")]
        expl = (f"Promedio de talleres: {numf(prom)}; {numf(prom)} × 0,6 = {numf(prom * Fraction(6, 10))}; "
                f"{numf(ex)} × 0,4 = {numf(ex * Fraction(4, 10))}; suma: {numf(ok)}.")
        datos = {"t": [str(x) for x in t], "ex": str(ex)}
    else:
        cuenta = rng.randrange(60_000, 300_001, 1_000)
        personas = rng.choice([3, 4, 5])
        total = Fraction(cuenta * 110, 100)
        ok = total / personas
        if ok.denominator != 1:
            raise ValueError
        enun = (f"{personas} amigos almuerzan en un restaurante y la cuenta es de ${num(cuenta)}. Para pagar, hacen esto: "
                "a la cuenta le suman el 10 % de propina y el total lo dividen en partes iguales entre todos.")
        preg = "¿Cuánto paga cada uno?"
        fmt = lambda x: f"${num(x)}"  # noqa: E731
        cands = [(Fraction(cuenta, personas), "Olvida sumar la propina antes de dividir."),
                 (total, "Se queda en el primer paso: es lo que pagan entre todos."),
                 (Fraction(cuenta, personas) + Fraction(cuenta, 10), "Cada uno paga su parte más la propina completa; la propina también se divide."),
                 (Fraction(cuenta, personas) + 10, "Suma 10 pesos en lugar del 10 %.")]
        expl = f"10 % de ${num(cuenta)} = ${num(Fraction(cuenta, 10))}; total ${num(total)}; ${num(total)} ÷ {personas} = ${num(ok)}."
        datos = {"cuenta": cuenta, "n": personas}
    vistos, ops = {ok}, [_ok(fmt(ok), expl)]
    for v, j in cands:
        if v not in vistos and v > 0 and (Fraction(v) * 100).denominator == 1:
            vistos.add(v)
            ops.append(Opcion(fmt(v), j))
        if len(ops) == 4:
            break
    if len(ops) < 4 or len({o.texto for o in ops}) < 4:
        raise ValueError
    datos["s"] = sit
    return Pregunta(plantilla="ejecutar_procedimiento", competencia="FE", evidencia="FE2", contenido="Álgebra y cálculo",
                    generico=True, contexto="Familiar o personal", enunciado=enun, pregunta=preg, opciones=ops,
                    figura=None, tabla=None, datos=datos)


@comprueba("ejecutar_procedimiento")
def _c_ep(p):
    d = p.datos
    s = d["s"]
    if s == "porcentaje":
        esp = d["V"] * 0.15
    elif s == "temperatura":
        esp = d["C"] * 1.8 + 32
    elif s == "nota":
        t = [float(Fraction(x)) for x in d["t"]]
        esp = 0.6 * sum(t) / 3 + 0.4 * float(Fraction(d["ex"]))
    else:
        esp = d["cuenta"] * 1.1 / d["n"]
    return abs(a_numero(correcta(p).texto.replace(" °F", "")) - esp) < 0.006
