"""Exporta el banco auditado a banco.json para la app.

Uso: python -m icfes_ingles.exportar_app --salida <carpeta> [--semilla N]
La semilla solo cambia el orden de las opciones y cómo se agrupan las palabras de la parte 1;
el contenido es el de los archivos de contenido/.
"""
import argparse
import datetime
import json
import sys
from pathlib import Path

from .auditoria import auditar
from .formato import PARTES, PESOS, SIMULACRO_55, leer_todo
from . import ruta as RUTA
from . import produccion as PROD


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--salida', required=True)
    ap.add_argument('--semilla', type=int, default=2026)
    a = ap.parse_args()
    banco = leer_todo(a.semilla)
    errores, _ = auditar(banco)
    if errores:
        sys.exit('No se exporta: la auditoría encontró errores.')
    preguntas = [{k: v for k, v in q.items() if not k.startswith('_') and k != 'otras'} for q in banco['preguntas']]
    hoy = datetime.date.today().isoformat()
    salida = dict(
        version=f'{hoy}-s{a.semilla}',
        fuente='Preguntas originales escritas con el formato de las 7 partes de la prueba de Inglés Saber 11 '
               '(guía de orientación ICFES 2026-2). No son preguntas del ICFES.',
        partes={str(n): p for n, p in PARTES.items()},
        pesos={str(n): p for n, p in PESOS.items()},
        simulacro={str(n): c for n, c in SIMULACRO_55.items()},
        bloques=banco['bloques'],
        preguntas=preguntas,
    )
    sal = Path(a.salida)
    sal.mkdir(parents=True, exist_ok=True)
    (sal / 'banco.json').write_text(json.dumps(salida, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('banco.json:', len(preguntas), 'preguntas,', len(banco['bloques']), 'bloques')
    niveles = RUTA.leer()
    e2, _ = RUTA.auditar(niveles)
    if e2:
        sys.exit('No se exporta: la auditoría de la ruta encontró errores.')
    prod = PROD.leer()
    if PROD.auditar(prod):
        sys.exit('No se exporta: la auditoría de speaking y writing encontró errores.')
    for d in prod.values():
        for t in d['P'] + d['W']:
            t.pop('linea', None)
    (sal / 'produccion.json').write_text(json.dumps(prod, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (sal / 'ruta.json').write_text(json.dumps(dict(version=salida['version'], niveles=niveles), ensure_ascii=False, separators=(',', ':')), encoding='utf-8')


if __name__ == '__main__':
    main()
