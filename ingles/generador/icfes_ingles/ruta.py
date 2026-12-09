"""Ruta MCER tipo Duolingo: lee ruta/*.txt (formato al inicio de ruta/A1_1.txt), audita y exporta.

Uso: python -m icfes_ingles.ruta            (solo auditoría)
"""
import collections
import hashlib
import re
import sys
from pathlib import Path

RUTA = Path(__file__).resolve().parent / 'ruta'
MIN = dict(V=6, S=8, G=3)
MAX_PALABRAS = 14


class ErrorRuta(Exception):
    pass


def hid(*p):
    return hashlib.sha1('|'.join(p).encode('utf-8')).hexdigest()[:8]


def leer():
    niveles = []
    for f in sorted(RUTA.glob('*.txt')):
        nivel, lec = None, None
        for k, l in enumerate(f.read_text(encoding='utf-8').splitlines(), 1):
            l = l.strip()
            donde = f'{f.name} línea {k}'
            if not l or l.startswith('#'):
                continue
            if l.startswith('NIVEL:'):
                cod, tit = [x.strip() for x in l[6:].split('|')]
                nivel = dict(codigo=cod, titulo=tit, lecciones=[])
                niveles.append(nivel)
            elif l.startswith('LECCIÓN:'):
                tit, gram, voc = [x.strip() for x in l[8:].split('|')]
                lec = dict(id='L' + hid(nivel['codigo'], tit), titulo=tit, gramatica=gram, tema=voc, V=[], S=[], G=[])
                nivel['lecciones'].append(lec)
            elif l[:2] in ('V:', 'S:', 'G:'):
                if lec is None:
                    raise ErrorRuta(f'{donde}: falta "LECCIÓN:" antes')
                t, cuerpo = l[0], l[2:].strip()
                if t in 'VS':
                    if ' = ' not in cuerpo:
                        raise ErrorRuta(f'{donde}: falta " = " entre inglés y español')
                    en, es = cuerpo.split(' = ', 1)
                    if t == 'V':
                        lec['V'].append([en.strip(), es.strip()])
                    else:
                        lec['S'].append(dict(en=[x.strip() for x in en.split('||')], es=es.strip()))
                else:
                    m = re.fullmatch(r'(.*)\{([^{}]*)\}(.*)', cuerpo)
                    if not m or '::' not in m[2]:
                        raise ErrorRuta(f'{donde}: la gramática necesita un {{*correcta|otra|otra :: explicación}}')
                    ops, exp = m[2].split('::', 1)
                    ops = [o.strip() for o in ops.split('|')]
                    if sum(o.startswith('*') for o in ops) != 1:
                        raise ErrorRuta(f'{donde}: debe haber exactamente una opción con *')
                    clave = next(i for i, o in enumerate(ops) if o.startswith('*'))
                    lec['G'].append(dict(antes=m[1], despues=m[3], opciones=[o.lstrip('*').strip() for o in ops],
                                         clave=clave, exp=exp.strip()))
            else:
                raise ErrorRuta(f'{donde}: línea que no entiendo: {l[:40]}')
    return niveles


def norm(s):
    return re.sub(r'[^a-z0-9\' ]', '', s.lower().replace('’', "'")).strip()


def auditar(niveles, verboso=True):
    errores, avisos = [], []
    ids = collections.Counter(l['id'] for n in niveles for l in n['lecciones'])
    errores += [f'lección repetida {i}' for i, c in ids.items() if c > 1]
    vistas = collections.Counter()
    for n in niveles:
        for l in n['lecciones']:
            d = f'{n["codigo"]} · {l["titulo"]}'
            for t, m in MIN.items():
                if len(l[t]) < m:
                    errores.append(f'{d}: tiene {len(l[t])} {"palabras" if t == "V" else "oraciones" if t == "S" else "preguntas de gramática"}; mínimo {m}')
            for s in l['S']:
                vistas[norm(s['en'][0])] += 1
                for en in s['en']:
                    if len(en.split()) > MAX_PALABRAS:
                        errores.append(f'{d}: oración demasiado larga para ordenar palabras: "{en}"')
                if not s['es']:
                    errores.append(f'{d}: oración sin traducción: "{s["en"][0]}"')
            if len({norm(s['es']) for s in l['S']}) != len(l['S']):
                errores.append(f'{d}: dos oraciones con la misma traducción (el ejercicio de traducir quedaría ambiguo)')
            if len({v[0].lower() for v in l['V']}) != len(l['V']) or len({v[1].lower() for v in l['V']}) != len(l['V']):
                errores.append(f'{d}: vocabulario repetido (el ejercicio de emparejar quedaría ambiguo)')
            for g in l['G']:
                if len({o.lower() for o in g['opciones']}) != len(g['opciones']):
                    errores.append(f'{d}: opciones repetidas en "{g["antes"]}…"')
                if len(g['opciones']) < 3:
                    errores.append(f'{d}: la gramática necesita 3 opciones: "{g["antes"]}…"')
    avisos += [f'oración repetida en varias lecciones: "{s}"' for s, c in vistas.items() if c > 1]
    try:
        from spellchecker import SpellChecker
        sp = SpellChecker()
        texto = ' '.join(en for n in niveles for l in n['lecciones'] for s in l['S'] for en in s['en'])
        texto += ' ' + ' '.join(v[0] for n in niveles for l in n['lecciones'] for v in l['V'])
        pal = {w.lower() for w in re.findall(r"[A-Za-z]+", texto) if len(w) > 2 and not w[0].isupper()}
        raras = sorted(sp.unknown(pal))
        if raras:
            avisos.append('corrector ortográfico, revisar: ' + ', '.join(raras))
    except ImportError:
        avisos.append('pyspellchecker no está instalado: no se revisó la ortografía')
    if verboso:
        nl = sum(len(n['lecciones']) for n in niveles)
        ns = sum(len(l['S']) for n in niveles for l in n['lecciones'])
        print(f'Ruta: {len(niveles)} subniveles, {nl} lecciones, {ns} oraciones')
        for a in avisos:
            print('ADVERTENCIA:', a)
        for e in errores:
            print('ERROR:', e)
        print('Auditoría de la ruta:', 'APROBADA' if not errores else f'RECHAZADA ({len(errores)} errores)')
    return errores, avisos


if __name__ == '__main__':
    e, _ = auditar(leer())
    sys.exit(1 if e else 0)
