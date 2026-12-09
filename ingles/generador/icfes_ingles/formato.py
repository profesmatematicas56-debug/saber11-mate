"""Lee los archivos de contenido (contenido/parteN.txt) y arma bloques y preguntas.

Los archivos están en texto plano para que un docente los pueda revisar y corregir sin programar.
Ver el encabezado de cada archivo para su formato.
"""
import hashlib
import random
import re
from pathlib import Path

CONTENIDO = Path(__file__).resolve().parent / 'contenido'

PARTES = {
    1: dict(nombre='Parte 1 · Vocabulario', corto='Vocabulario',
            instruccion='Lea las descripciones. ¿Qué palabra (A–G) concuerda con cada descripción? La H es el ejemplo. Sobran dos palabras.',
            opciones=7, evalua='Conocimiento léxico'),
    2: dict(nombre='Parte 2 · Avisos', corto='Avisos',
            instruccion='¿Dónde puede ver este aviso? Marque A, B o C.',
            opciones=3, evalua='Conocimiento pragmático'),
    3: dict(nombre='Parte 3 · Conversaciones', corto='Conversaciones',
            instruccion='Complete la conversación. Marque A, B o C.',
            opciones=3, evalua='Conocimiento comunicativo'),
    4: dict(nombre='Parte 4 · Gramática en texto', corto='Gramática',
            instruccion='Lea el texto y elija la palabra gramaticalmente correcta para cada espacio. Marque A, B o C.',
            opciones=3, evalua='Conocimiento gramatical'),
    5: dict(nombre='Parte 5 · Lectura literal', corto='Lectura literal',
            instruccion='Lea el texto y responda las preguntas. Marque A, B o C.',
            opciones=3, evalua='Comprensión lectora literal'),
    6: dict(nombre='Parte 6 · Lectura inferencial', corto='Lectura inferencial',
            instruccion='Lea el texto y responda las preguntas. Marque A, B, C o D.',
            opciones=4, evalua='Comprensión lectora inferencial'),
    7: dict(nombre='Parte 7 · Vocabulario y gramática en texto', corto='Léxico y gramática',
            instruccion='Lea el texto y elija la palabra correcta para cada espacio. Marque A, B, C o D.',
            opciones=4, evalua='Conocimiento gramatical y léxico'),
}
# Peso de cada parte en el examen (guía de orientación Saber 11, 2026-2, tabla 32) y preguntas por parte
# en un simulacro de 55 (cálculo propio a partir de esos porcentajes; el ICFES no publica la cifra exacta).
PESOS = {1: .11, 2: .11, 3: .11, 4: .18, 5: .16, 6: .11, 7: .22}
SIMULACRO_55 = {1: 5, 2: 7, 3: 6, 4: 10, 5: 9, 6: 6, 7: 12}

LET = 'ABCDEFGH'


class ErrorFormato(Exception):
    pass


def huella(*partes):
    return hashlib.sha1('|'.join(partes).encode('utf-8')).hexdigest()[:8]


def lineas(n):
    for k, l in enumerate((CONTENIDO / f'parte{n}.txt').read_text(encoding='utf-8').splitlines(), 1):
        yield k, l.rstrip()


def opciones_linea(txt, donde):
    """'a | *b | c :: explicación' -> (enunciado, [opciones], índice_correcta, explicación)"""
    if '::' not in txt:
        raise ErrorFormato(f'{donde}: falta la explicación (::)')
    cuerpo, expl = txt.split('::', 1)
    trozos = [t.strip() for t in cuerpo.split('|')]
    enun, ops = trozos[0], trozos[1:]
    marcadas = [i for i, o in enumerate(ops) if o.startswith('*')]
    if len(marcadas) != 1:
        raise ErrorFormato(f'{donde}: debe haber exactamente una opción con * (hay {len(marcadas)})')
    ops = [o.lstrip('*').strip() for o in ops]
    return enun, ops, marcadas[0], expl.strip()


def barajar_con_clave(ops, ok, rnd):
    orden = list(range(len(ops)))
    rnd.shuffle(orden)
    return [ops[i] for i in orden], LET[orden.index(ok)]


def leer_parte1(rnd):
    temas, actual = [], None
    for k, l in lineas(1):
        if l.startswith('# TEMA:'):
            titulo, nivel = [x.strip() for x in l[7:].split('|')]
            actual = dict(titulo=titulo, nivel=nivel, pares=[], linea=k)
            temas.append(actual)
        elif l and not l.startswith('#'):
            m = re.match(r'^(.+?)\s*\((.+?)\)\s*=\s*(.+)$', l)
            if not m or actual is None:
                raise ErrorFormato(f'parte1.txt línea {k}: formato "palabra (traducción) = descripción"')
            actual['pares'].append(dict(palabra=m[1].strip(), trad=m[2].strip(), desc=m[3].strip()))
    bloques, preguntas = [], []
    for t in temas:
        pares = t['pares'][:]
        rnd.shuffle(pares)
        n = len(pares)
        # dos bloques por tema: las 5 preguntas de un bloque son las 5 "sobrantes" del otro
        for b in range(2):
            pregs = pares[5 * b:5 * b + 5]
            resto = [p for p in pares if p not in pregs]
            sobran, ejemplo = resto[:2], resto[2]
            palabras = pregs + sobran
            rnd.shuffle(palabras)
            bid = 'p1-' + huella(t['titulo'], str(b))
            ids = []
            for p in pregs:
                qid = 'p1-' + huella(t['titulo'], p['palabra'])
                ids.append(qid)
                preguntas.append(dict(
                    id=qid, parte=1, bloque=bid, nivel=t['nivel'], tema=t['titulo'],
                    enunciado=p['desc'], opciones=[w['palabra'] for w in palabras],
                    clave=LET[palabras.index(p)],
                    explicacion=f'{p["palabra"]} ({p["trad"]}): {p["desc"]}',
                    otras={w['palabra']: f'{w["palabra"]} = {w["trad"]}' for w in palabras}))
            bloques.append(dict(id=bid, parte=1, nivel=t['nivel'], titulo=t['titulo'], preguntas=ids,
                                ejemplo=dict(desc=ejemplo['desc'], palabra=ejemplo['palabra']),
                                palabras=[w['palabra'] for w in palabras]))
        del n
    return bloques, preguntas, temas


def leer_sueltas(n, rnd):
    """Partes 2 y 3: una pregunta por línea; cada una es su propio bloque."""
    bloques, preguntas = [], []
    for k, l in lineas(n):
        if not l or l.startswith('#'):
            continue
        nivel = 'A1'
        m = re.match(r'^\[(A1|A2|B1)\]\s*', l)
        if m:
            nivel, l = m[1], l[m.end():]
        enun, ops, ok, expl = opciones_linea(l, f'parte{n}.txt línea {k}')
        enun = enun.replace(' / ', '\n')
        ops2, clave = barajar_con_clave(ops, ok, rnd)
        qid = f'p{n}-' + huella(enun)
        preguntas.append(dict(id=qid, parte=n, bloque=qid, nivel=nivel, tema=PARTES[n]['corto'],
                              enunciado=enun, opciones=ops2, clave=clave, explicacion=expl,
                              _ok_original=ops[ok], _linea=k))
        bloques.append(dict(id=qid, parte=n, nivel=nivel, titulo=PARTES[n]['corto'], preguntas=[qid]))
    return bloques, preguntas


def textos(n):
    """Divide el archivo en textos que empiezan con '# TÍTULO | nivel' (comentarios: '# ' sin '|')."""
    actual = None
    for k, l in lineas(n):
        if re.match(r'^# [^#|]+\|\s*(A1|A2|B1|B2)\s*$', l):
            if actual:
                yield actual
            titulo, nivel = [x.strip() for x in l[2:].split('|')]
            actual = dict(titulo=titulo, nivel=nivel, lineas=[], linea=k)
        elif actual is not None:
            actual['lineas'].append((k, l))
    if actual:
        yield actual


def leer_cloze(n, rnd):
    """Partes 4 y 7: texto con espacios {*correcta|otra|otra :: explicación}."""
    bloques, preguntas = [], []
    for t in textos(n):
        crudo = '\n'.join(l for _, l in t['lineas']).strip()
        ids, partes_txt, pos = [], [], 0
        for m in re.finditer(r'\{([^{}]*)\}', crudo):
            partes_txt.append(crudo[pos:m.start()])
            _, ops, ok, expl = opciones_linea('|' + m[1], f'parte{n}.txt "{t["titulo"]}" espacio {len(ids) + 1}')
            ops2, clave = barajar_con_clave(ops, ok, rnd)
            antes = crudo[max(0, m.start() - 60):m.start()].split('}')[-1]
            qid = f'p{n}-' + huella(t['titulo'], str(len(ids)))
            preguntas.append(dict(id=qid, parte=n, bloque=None, nivel=t['nivel'], tema=t['titulo'],
                                  enunciado=f'Espacio {len(ids) + 1}', opciones=ops2, clave=clave,
                                  explicacion=expl, _ok_original=ops[ok], _contexto=antes))
            ids.append(qid)
            partes_txt.append(f'{{{{{len(ids) - 1}}}}}')
            pos = m.end()
        partes_txt.append(crudo[pos:])
        if '{' in partes_txt[-1] or '}' in partes_txt[-1]:
            raise ErrorFormato(f'parte{n}.txt "{t["titulo"]}": llave sin cerrar')
        bid = f'p{n}-' + huella(t['titulo'])
        for q in preguntas[-len(ids):]:
            q['bloque'] = bid
        texto = ''.join(partes_txt)
        bloques.append(dict(id=bid, parte=n, nivel=t['nivel'], titulo=t['titulo'], texto=texto, preguntas=ids))
    return bloques, preguntas


def leer_lectura(n, rnd):
    """Partes 5 y 6: texto, '---', preguntas."""
    bloques, preguntas = [], []
    for t in textos(n):
        cuerpo, pregs, despues = [], [], False
        for k, l in t['lineas']:
            if l.strip() == '---':
                despues = True
            elif despues:
                if l.strip():
                    pregs.append((k, l))
            else:
                cuerpo.append(l)
        texto = '\n'.join(cuerpo).strip()
        bid = f'p{n}-' + huella(t['titulo'])
        ids = []
        for k, l in pregs:
            enun, ops, ok, expl = opciones_linea(l, f'parte{n}.txt línea {k}')
            ops2, clave = barajar_con_clave(ops, ok, rnd)
            qid = f'p{n}-' + huella(t['titulo'], enun)
            ids.append(qid)
            preguntas.append(dict(id=qid, parte=n, bloque=bid, nivel=t['nivel'], tema=t['titulo'],
                                  enunciado=enun, opciones=ops2, clave=clave, explicacion=expl,
                                  _ok_original=ops[ok], _linea=k))
        bloques.append(dict(id=bid, parte=n, nivel=t['nivel'], titulo=t['titulo'], texto=texto, preguntas=ids))
    return bloques, preguntas


def leer_todo(semilla=2026):
    rnd = random.Random(semilla)
    b1, q1, temas = leer_parte1(rnd)
    bloques, preguntas = list(b1), list(q1)
    for n in (2, 3):
        b, q = leer_sueltas(n, rnd); bloques += b; preguntas += q
    for n in (4, 7):
        b, q = leer_cloze(n, rnd); bloques += b; preguntas += q
    for n in (5, 6):
        b, q = leer_lectura(n, rnd); bloques += b; preguntas += q
    return dict(bloques=bloques, preguntas=preguntas, temas_p1=temas)
