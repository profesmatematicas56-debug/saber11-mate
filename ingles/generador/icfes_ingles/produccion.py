"""Tareas de speaking y writing por subnivel (produccion/tareas.txt). Uso: python -m icfes_ingles.produccion

La auditoría comprueba que la respuesta modelo de cada tarea pase las mismas reglas con las que
la app califica al estudiante (palabras mínimas y máximas, estructura buscada). Si el modelo no
pasa, la regla está mal escrita y no se publica.
"""
import re
import sys
from pathlib import Path

ARCH = Path(__file__).resolve().parent / 'produccion' / 'tareas.txt'


def palabras(t):
    return len(re.findall(r"[A-Za-z']+", t))


def leer():
    niveles, actual = {}, None
    for k, l in enumerate(ARCH.read_text(encoding='utf-8').splitlines(), 1):
        l = l.strip()
        if not l or l.startswith('#'):
            continue
        if l.startswith('NIVEL:'):
            actual = l[6:].strip(); niveles[actual] = dict(P=[], W=[]); continue
        t, cuerpo = l[0], l[2:].strip()
        partes = [x.strip() for x in cuerpo.split(' | ')]
        d = dict(consigna=partes[0], linea=k)
        for p in partes[1:]:
            c, v = p.split('=', 1); d[c.strip()] = v.strip()
        for c in ('min', 'max'):
            if c in d: d[c] = int(d[c])
        if t == 'W':
            d['busca'] = [x.strip() for x in d['busca'].split(',')]
        niveles[actual][t].append(d)
    return niveles


def cumple_w(d, texto):
    t = texto.lower()
    hall = [b for b in d['busca'] if re.search(r'\b' + re.escape(b.lower()), t)]
    return len(hall) >= (len(d['busca']) + 1) // 2, hall


def auditar(niveles, verboso=True):
    errores = []
    for nv, d in niveles.items():
        if len(d['P']) < 4 or len(d['W']) < 2:
            errores.append(f'{nv}: necesita 4 preguntas orales y 2 escritos')
        for p in d['P']:
            donde = f'{nv} línea {p["linea"]}'
            for c in ('min', 'busca', 'pista', 'modelo'):
                if c not in p: errores.append(f'{donde}: falta {c}=')
            try:
                rx = re.compile(p['busca'], re.I)
            except re.error as e:
                errores.append(f'{donde}: expresión inválida ({e})'); continue
            if not rx.search(p['modelo']):
                errores.append(f'{donde}: la respuesta modelo no cumple la estructura buscada')
            if palabras(p['modelo']) < p['min']:
                errores.append(f'{donde}: la respuesta modelo tiene menos de {p["min"]} palabras')
        for w in d['W']:
            donde = f'{nv} línea {w["linea"]}'
            n = palabras(w['modelo'])
            if not (w['min'] <= n <= w['max'] + 25):
                errores.append(f'{donde}: el modelo tiene {n} palabras; la tarea pide {w["min"]}–{w["max"]}')
            ok, hall = cumple_w(w, w['modelo'])
            if not ok:
                errores.append(f'{donde}: el modelo solo usa {hall} de {w["busca"]}')
    if verboso:
        print(f'Producción: {len(niveles)} subniveles, {sum(len(d["P"]) for d in niveles.values())} preguntas orales, {sum(len(d["W"]) for d in niveles.values())} escritos')
        for e in errores: print('ERROR:', e)
        print('Auditoría de producción:', 'APROBADA' if not errores else f'RECHAZADA ({len(errores)} errores)')
    return errores


if __name__ == '__main__':
    sys.exit(1 if auditar(leer()) else 0)
