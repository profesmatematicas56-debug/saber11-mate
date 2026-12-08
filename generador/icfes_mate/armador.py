"""Arma cuestionarios con la distribución oficial y sin repetir situaciones entre corridas.

Una «situación» es plantilla + variante (la historia y lo que se pregunta). Dos preguntas con la
misma situación se parecen aunque cambien los números, así que el historial cuenta situaciones,
no solo preguntas idénticas.
"""
from __future__ import annotations

import datetime as dt
import json
import random
from collections import Counter
from pathlib import Path

from .base import NIVEL, VARIANTES
from .modelo import COMPETENCIAS, PESO_COMPETENCIA, RANGO_CONTENIDO
from .plantillas import PLANTILLAS, generar


def _catalogo() -> dict[str, tuple[str, str]]:
    """plantilla -> (competencia, contenido). También descubre cuántas situaciones tiene cada una."""
    rng = random.Random(0)
    cat = {}
    for nombre in PLANTILLAS:
        p = generar(nombre, rng)
        cat[nombre] = (p.competencia, p.contenido)
    return cat


CATALOGO = _catalogo()
_MEDIOS = {c: (a + b) / 2 for c, (a, b) in RANGO_CONTENIDO.items()}
META_CONTENIDO = {c: v / sum(_MEDIOS.values()) for c, v in _MEDIOS.items()}
META_NIVEL = {1: 0.3, 2: 0.45, 3: 0.25}


def situaciones() -> list[str]:
    return [f"{t}:{v}" for t in PLANTILLAS for v in range(VARIANTES.get(t, 1))]


def cupos(n: int) -> dict[str, int]:
    """Reparte n preguntas según los pesos oficiales (método del mayor residuo)."""
    base = {c: int(n * w) for c, w in PESO_COMPETENCIA.items()}
    resto = n - sum(base.values())
    for c in sorted(PESO_COMPETENCIA, key=lambda c: n * PESO_COMPETENCIA[c] - base[c], reverse=True)[:resto]:
        base[c] += 1
    return base


class Historial:
    """Lo que ya se entregó: situaciones usadas (cuántas veces y en qué corrida) y huellas exactas."""

    def __init__(self, ruta: Path | None):
        self.ruta = ruta
        self.usos: Counter = Counter()
        self.ultima: dict[str, int] = {}
        self.huellas: set[str] = set()
        self.corridas: list[dict] = []
        if ruta and ruta.exists():
            d = json.loads(ruta.read_text(encoding="utf-8"))
            if isinstance(d, list):  # formato viejo: solo huellas
                self.huellas = set(d)
            else:
                self.usos = Counter(d.get("usos", {}))
                self.ultima = d.get("ultima", {})
                self.huellas = set(d.get("huellas", []))
                self.corridas = d.get("corridas", [])

    def registrar(self, preguntas, carpeta: str):
        k = len(self.corridas) + 1
        for p in preguntas:
            self.usos[p.clave] += 1
            self.ultima[p.clave] = k
            self.huellas.add(p.huella)
        self.corridas.append({"fecha": dt.datetime.now().isoformat(timespec="minutes"), "carpeta": carpeta,
                              "preguntas": len(preguntas)})

    def guardar(self):
        if self.ruta:
            self.ruta.parent.mkdir(parents=True, exist_ok=True)
            self.ruta.write_text(json.dumps({"usos": self.usos, "ultima": self.ultima, "huellas": sorted(self.huellas),
                                             "corridas": self.corridas}, ensure_ascii=False), encoding="utf-8")


# Compatibilidad con el nombre anterior
Registro = Historial


def _elegir_plantillas(n, rng, libres_por_plantilla, usadas_en_corrida: Counter):
    """Elige n plantillas distintas: cupos oficiales por competencia, contenidos y niveles cerca de la meta,
    y preferencia por las plantillas que aún tienen situaciones sin usar."""
    elegidas, cont, niv = [], Counter(), Counter()
    for comp in ("AR", "IR", "FE"):  # Formulación, la más flexible, al final
        for _ in range(cupos(n)[comp]):
            total = len(elegidas) + 1
            cand = [t for t, (c, _) in CATALOGO.items() if c == comp and t not in elegidas]
            if not cand:
                raise RuntimeError(f"No hay suficientes plantillas de {COMPETENCIAS[comp]} para {n} preguntas.")
            rng.shuffle(cand)

            def puntaje(t):
                contenido = CATALOGO[t][1]
                libres = libres_por_plantilla[t]
                return (100.0 * min(libres, 1)                          # que tenga situaciones nuevas
                        + 0.4 * min(libres, 6)                          # gastar primero las que tienen más
                        - 1.5 * usadas_en_corrida[t]                     # que no salga en la otra versión
                        + META_CONTENIDO[contenido] * total - cont[contenido]
                        + 0.7 * (META_NIVEL[NIVEL.get(t, 2)] * total - niv[NIVEL.get(t, 2)]))
            t = max(cand, key=puntaje)
            elegidas.append(t)
            cont[CATALOGO[t][1]] += 1
            niv[NIVEL.get(t, 2)] += 1
    return elegidas


def _planear(n: int, versiones: int, rng: random.Random, usos: Counter):
    """Decide qué situación (plantilla, variante) va en cada versión, sin generar las preguntas.
    Devuelve la lista de planes y cuántas situaciones se repiten (0 mientras el banco alcance)."""
    usadas_corrida: set[str] = set()
    plantillas_corrida: Counter = Counter()
    planes, repetidas = [], 0
    for _ in range(versiones):
        libres = Counter()
        for t in PLANTILLAS:
            libres[t] = sum(1 for v in range(VARIANTES.get(t, 1))
                            if usos[f"{t}:{v}"] == 0 and f"{t}:{v}" not in usadas_corrida)
        elegidas = _elegir_plantillas(n, rng, libres, plantillas_corrida)
        plan = []
        for t in elegidas:
            vs = list(range(VARIANTES.get(t, 1)))
            rng.shuffle(vs)
            # primero las nunca usadas; luego las de uso más antiguo; nunca una ya usada en esta corrida
            vs.sort(key=lambda v: (f"{t}:{v}" in usadas_corrida, usos[f"{t}:{v}"]))
            v = vs[0]
            if usos[f"{t}:{v}"] > 0 or f"{t}:{v}" in usadas_corrida:
                repetidas += 1
            usadas_corrida.add(f"{t}:{v}")
            plantillas_corrida[t] += 1
            plan.append((t, v))
        planes.append(plan)
    return planes, repetidas


def armar_corrida(n: int = 50, versiones: int = 2, semilla: int | None = None, historial: Historial | None = None):
    """Devuelve una lista de versiones (cada una, lista de preguntas) y cuántas preguntas repiten una situación
    ya usada en corridas anteriores (0 mientras el banco alcance)."""
    rng = random.Random(semilla)
    historial = historial or Historial(None)
    planes, repetidas = _planear(n, versiones, rng, historial.usos)
    huellas_corrida: set[str] = set()
    lotes = []
    for plan in planes:
        preguntas = []
        for t, v in plan:
            for _ in range(200):
                p = generar(t, rng, variante=v)
                if p.huella not in historial.huellas and p.huella not in huellas_corrida:
                    break
            huellas_corrida.add(p.huella)
            preguntas.append(p)
        rng.shuffle(preguntas)
        _balancear_claves(preguntas, rng)
        lotes.append(preguntas)
    return lotes, repetidas


def armar(n: int = 25, semilla: int | None = None, registro: Historial | None = None):
    """Una sola versión (se usa en las pruebas)."""
    lotes, _ = armar_corrida(n, 1, semilla, registro)
    return lotes[0]


def capacidad(historial: Historial, n: int = 50, versiones: int = 2) -> int:
    """Cuántas corridas completas más salen sin repetir ninguna situación. Se simula el mismo armador
    (sin generar preguntas) sobre una copia del historial, así que el número es el que de verdad se obtiene."""
    usos = Counter(historial.usos)
    rng = random.Random(12345)
    k = 0
    while k < 100:
        planes, repetidas = _planear(n, versiones, rng, usos)
        if repetidas:
            return k
        for plan in planes:
            for t, v in plan:
                usos[f"{t}:{v}"] += 1
        k += 1
    return k


def _balancear_claves(preguntas, rng: random.Random):
    """Reparte la letra correcta casi por igual entre A, B, C y D.
    Las preguntas con opciones fijas (gráficas A-D) conservan su letra; en las demás se intercambia
    la opción correcta con la que ocupa la letra asignada."""
    from .modelo import LETRAS
    fijas = [p for p in preguntas if getattr(p, "fijas", False)]
    libres = [p for p in preguntas if not getattr(p, "fijas", False)]
    cuenta = Counter(p.letra_correcta for p in fijas)
    meta = {L: len(preguntas) // 4 for L in LETRAS}
    for L in rng.sample(LETRAS, len(preguntas) % 4):
        meta[L] += 1
    bolsa = []
    for L in LETRAS:
        bolsa += [L] * max(0, meta[L] - cuenta[L])
    while len(bolsa) < len(libres):
        bolsa.append(rng.choice(LETRAS))
    rng.shuffle(bolsa)
    for p, L in zip(libres, bolsa):
        i, j = LETRAS.index(p.letra_correcta), LETRAS.index(L)
        p.opciones[i], p.opciones[j] = p.opciones[j], p.opciones[i]
        p.validar()


def resumen_distribucion(preguntas) -> dict:
    n = len(preguntas)
    comp = Counter(p.competencia for p in preguntas)
    cont = Counter(p.contenido for p in preguntas)
    niv = Counter(NIVEL.get(p.plantilla, 2) for p in preguntas)
    return {
        "preguntas": n,
        "competencias": {COMPETENCIAS[c]: f"{comp[c]} ({comp[c] / n:.0%})" for c in COMPETENCIAS},
        "contenidos": {c: f"{v} ({v / n:.0%})" for c, v in cont.most_common()},
        "niveles": {k: niv[k] for k in (1, 2, 3)},
        "letra_correcta": dict(sorted(Counter(p.letra_correcta for p in preguntas).items())),
    }
