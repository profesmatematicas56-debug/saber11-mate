"""Genera simulacros de Matemáticas Saber 11 listos para entregar.

Uso:
    python -m icfes_mate.generar                      (2 versiones de 50 preguntas)
    python -m icfes_mate.generar --versiones 2 --preguntas 50 --salida simulacros

Por cada versión salen cuatro archivos: cuadernillo (PDF), solucionario (PDF, solo docente),
página web autocalificable (HTML) y los datos (JSON).

Seguridad: antes de exportar se audita cada plantilla y luego cada pregunta del simulacro.
Si algo falla, no se exporta nada. El historial (simulacros/historial.json) guarda qué situaciones
ya salieron, para que cada cuestionario nuevo no se parezca a los anteriores.
"""
from __future__ import annotations

import argparse
import datetime as dt
import random
import sys
import tempfile
from pathlib import Path

from .armador import Historial, armar_corrida, capacidad, resumen_distribucion, situaciones
from .auditoria import COMPROBAR, auditar, chk_general
from .salida import exportar


def auditar_pregunta(p, carpeta_tmp: Path) -> list[str]:
    errores = chk_general(p)
    if not COMPROBAR[p.plantilla](p):
        errores.append("la respuesta marcada no coincide con el cálculo independiente")
    if p.figura:
        try:
            p.figura(carpeta_tmp / f"{p.huella}.png")
        except Exception as e:  # noqa: BLE001 - cualquier fallo de dibujo bloquea la pregunta
            errores.append(f"figura: {e!r}")
    return errores


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Simulacros de Matemáticas Saber 11 auditados")
    ap.add_argument("--versiones", type=int, default=2, help="Cuántas versiones distintas (por defecto 2)")
    ap.add_argument("--preguntas", type=int, default=50, help="Preguntas por versión (por defecto 50)")
    ap.add_argument("--salida", default="simulacros", help="Carpeta de salida (por defecto 'simulacros')")
    ap.add_argument("--semilla", type=int, default=None, help="Para repetir exactamente un simulacro")
    ap.add_argument("--auditoria", type=int, default=300, help="Repeticiones por plantilla en la auditoría previa")
    a = ap.parse_args(argv)

    if not 10 <= a.preguntas <= 100:
        ap.error("--preguntas debe estar entre 10 y 100")
    salida = Path(a.salida)
    historial = Historial(salida / "historial.json")
    viejo = salida / "registro_preguntas_usadas.json"
    if viejo.exists() and not historial.huellas:
        historial.huellas = set(Historial(viejo).huellas)

    print(f"1/3 Auditando las plantillas ({a.auditoria} preguntas de prueba por plantilla)...")
    res = auditar(a.auditoria, semilla=random.randrange(10**9), dibujar=3)
    malas = {k: v for k, v in res.items() if v["fallos"]}
    if malas:
        print("ALTO: la auditoría encontró errores; no se generó nada.")
        for k, v in malas.items():
            print(f"  {k}: {v['fallos']} fallos. Ejemplo: {v['ejemplo_fallo']}")
        return 1
    print(f"    OK: {len(res)} plantillas y {len(situaciones())} situaciones sin errores.")

    semilla = a.semilla if a.semilla is not None else random.randrange(10**9)
    tmp = Path(tempfile.mkdtemp())
    print(f"2/3 Armando {a.versiones} versión(es) de {a.preguntas} preguntas...")
    lotes, repetidas = armar_corrida(a.preguntas, a.versiones, semilla=semilla, historial=historial)
    for v, preguntas in enumerate(lotes, 1):
        for k, p in enumerate(preguntas, 1):
            errores = auditar_pregunta(p, tmp)
            if errores:
                print(f"ALTO: la pregunta {k} de la versión {v} no pasó la auditoría: {errores}. No se exportó nada.")
                return 1

    print("3/3 Exportando...")
    ahora = dt.datetime.now()
    nombre = ahora.strftime("%Y-%m-%d_%H%M")
    carpeta = salida / nombre
    k = 2
    while carpeta.exists():
        carpeta = salida / f"{nombre}_{k}"
        k += 1
    for v, preguntas in enumerate(lotes, 1):
        base = f"Version{v}"
        titulo = f"Simulacro Matemáticas · {ahora.strftime('%d/%m/%Y')} · Versión {v}"
        exportar(preguntas, carpeta, titulo, base)
        d = resumen_distribucion(preguntas)
        comp = ", ".join(f"{c.split()[0]} {x}" for c, x in d["competencias"].items())
        print(f"    Versión {v}: {comp}")
    historial.registrar([p for lote in lotes for p in lote], carpeta.name)
    historial.guardar()
    print(f"Listo. Archivos en: {carpeta.resolve()}")
    if repetidas:
        print(f"AVISO: {repetidas} pregunta(s) repiten una situación de un cuestionario anterior (con otros números), "
              "porque el banco ya no tiene situaciones nuevas suficientes.")
    quedan = capacidad(historial, a.preguntas, a.versiones)
    print(f"Quedan situaciones para {quedan} tanda(s) más de {a.versiones} × {a.preguntas} preguntas sin parecerse a nada anterior.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
