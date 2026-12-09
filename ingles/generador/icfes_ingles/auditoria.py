"""Auditoría automática del banco de inglés. Uso: python -m icfes_ingles.auditoria

ERRORES (bloquean la publicación):
  - número de opciones distinto al de la parte, opciones vacías o repetidas, sin explicación
  - en la parte 1: la palabra aparece dentro de su propia descripción, descripciones repetidas, menos de 8 palabras
  - en las partes 5 y 6: la cita textual de la explicación ("...") no aparece en el texto
  - bloques con menos preguntas de las que pide el simulacro de 55
  - ids repetidos
ADVERTENCIAS (no bloquean, se revisan a mano):
  - la opción correcta es la más larga en más del 40 % de las preguntas de una parte (pista involuntaria)
  - la clave queda en la misma letra muchas veces
  - palabras que no reconoce el corrector ortográfico (si está instalado pyspellchecker)
"""
import collections
import re
import sys

from .formato import PARTES, SIMULACRO_55, leer_todo

MIN_BLOQUE = {1: 5, 4: SIMULACRO_55[4], 5: SIMULACRO_55[5], 6: SIMULACRO_55[6], 7: SIMULACRO_55[7]}


def norm(s):
    return re.sub(r'\s+', ' ', re.sub(r'[“”"’\']', "'", s)).strip().lower()


def auditar(banco, verboso=True):
    errores, avisos = [], []
    P = banco['preguntas']
    ids = collections.Counter(q['id'] for q in P)
    errores += [f'id repetido: {i}' for i, c in ids.items() if c > 1]
    bloques = {b['id']: b for b in banco['bloques']}

    for q in P:
        d = f'[parte {q["parte"]} · {q["tema"]} · {q["enunciado"][:40]}]'
        ops = q['opciones']
        if len(ops) != PARTES[q['parte']]['opciones']:
            errores.append(f'{d} tiene {len(ops)} opciones; la parte {q["parte"]} usa {PARTES[q["parte"]]["opciones"]}')
        if any(not o.strip() for o in ops):
            errores.append(f'{d} tiene una opción vacía')
        if len({norm(o) for o in ops}) != len(ops):
            errores.append(f'{d} tiene opciones repetidas: {ops}')
        if len(q['explicacion']) < 8:
            errores.append(f'{d} no tiene explicación')
        if q['parte'] in (5, 6):
            texto = norm(bloques[q['bloque']]['texto'])
            for cita in re.findall(r'"([^"]+)"', q['explicacion']):
                for trozo in [t.strip(' .,') for t in cita.split('...') if len(t.strip(' .,')) > 12]:
                    if norm(trozo) not in texto:
                        errores.append(f'{d} cita algo que no está en el texto: "{trozo}"')

    for t in banco['temas_p1']:
        if len(t['pares']) < 10:
            errores.append(f'parte 1 · {t["titulo"]}: tiene {len(t["pares"])} palabras; se necesitan 10 para dos bloques')
        descs = collections.Counter(norm(p['desc']) for p in t['pares'])
        errores += [f'parte 1 · {t["titulo"]}: descripción repetida "{x}"' for x, c in descs.items() if c > 1]
        for p in t['pares']:
            if re.search(r'\b' + re.escape(p['palabra'].lower()) + r'\b', p['desc'].lower()):
                errores.append(f'parte 1 · {t["titulo"]}: "{p["palabra"]}" aparece en su propia descripción')

    for b in banco['bloques']:
        m = MIN_BLOQUE.get(b['parte'])
        if m and len(b['preguntas']) < m:
            errores.append(f'parte {b["parte"]} · {b["titulo"]}: {len(b["preguntas"])} preguntas; el simulacro necesita {m}')

    # pistas involuntarias
    for n in PARTES:
        qs = [q for q in P if q['parte'] == n and n != 1]
        if not qs:
            continue
        larga = sum(1 for q in qs if (lambda ls, k: ls[k] == max(ls) and ls.count(max(ls)) == 1)(
            [len(o) for o in q['opciones']], 'ABCDEFGH'.index(q['clave'])))
        if larga / len(qs) > .40:
            avisos.append(f'parte {n}: la correcta es la opción más larga en {larga}/{len(qs)} preguntas ({round(100 * larga / len(qs))} %)')
        letras = collections.Counter(q['clave'] for q in qs)
        esperado = len(qs) / PARTES[n]['opciones']
        for l, c in letras.items():
            if c > 1.6 * esperado and len(qs) >= 12:
                avisos.append(f'parte {n}: la clave {l} sale {c} veces de {len(qs)}')

    # ortografía (opcional)
    try:
        from spellchecker import SpellChecker
        sp = SpellChecker()
        sp.word_frequency.load_words(['café', 'colombia', 'cali', 'medellín', 'bogotá', 'popayán', 'barranquilla', 'quindío',
                                       'leticia', 'bucaramanga', 'antioquia', 'cartagena', 'yuca', 'sancocho', 'pajón',
                                       'mariana', 'mejía', 'lucía', 'ortiz', 'gómez', 'ramírez', 'díaz', 'simón', 'julio',
                                       'rosa', 'nkotb', 'bmx', 'cv', 'colour', 'favourite', 'flavour', 'neighbourhood',
                                       'organise', 'organised', 'practise', 'centre', 'criticized', 'realising',
                                       'counsellors', 'travelled', 'litres', 'metres', 'mr', 'mrs', 'pancho', 'laura'])
        texto = ' '.join([b.get('texto', '') for b in banco['bloques']] +
                         [q['enunciado'] + ' ' + ' '.join(q['opciones']) for q in P if q['parte'] != 1])
        palabras = {w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ]+", texto) if len(w) > 2}
        raras = sorted(sp.unknown(palabras))
        if raras:
            avisos.append('corrector ortográfico, revisar (pueden ser distractores a propósito): ' + ', '.join(raras))
    except ImportError:
        avisos.append('pyspellchecker no está instalado: no se revisó la ortografía')

    if verboso:
        cuenta = collections.Counter(q['parte'] for q in P)
        bl = collections.Counter(b['parte'] for b in banco['bloques'])
        print('Banco:', len(P), 'preguntas ·', ', '.join(f'parte {n}: {cuenta[n]} ({bl[n]} bloques)' for n in sorted(cuenta)))
        for a in avisos:
            print('ADVERTENCIA:', a)
        for e in errores:
            print('ERROR:', e)
        print('Auditoría:', 'APROBADA' if not errores else f'RECHAZADA ({len(errores)} errores)')
    return errores, avisos


if __name__ == '__main__':
    e, _ = auditar(leer_todo())
    sys.exit(1 if e else 0)
