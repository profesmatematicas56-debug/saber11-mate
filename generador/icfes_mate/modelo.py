"""Estructura de una pregunta, alineada con el marco de referencia de Matemáticas
Saber 11 (ICFES, 2019): competencia → afirmación → evidencia → tarea."""
from __future__ import annotations

import hashlib
import json
import random
from dataclasses import asdict, dataclass, field
from fractions import Fraction

COMPETENCIAS = {
    "IR": "Interpretación y representación",
    "FE": "Formulación y ejecución",
    "AR": "Argumentación",
}
# Porcentaje de preguntas por competencia (guía de orientación 2026-2 y marco 2019)
PESO_COMPETENCIA = {"IR": 0.34, "FE": 0.43, "AR": 0.23}

AFIRMACIONES = {
    "IR": "Comprende y transforma la información cuantitativa y esquemática presentada en distintos formatos.",
    "FE": "Frente a un problema que involucre información cuantitativa, plantea e implementa estrategias que lleven a soluciones adecuadas.",
    "AR": "Valida procedimientos y estrategias matemáticas utilizadas para dar solución a problemas.",
}
EVIDENCIAS = {
    "IR1": "Da cuenta de las características básicas de la información presentada en diferentes formatos como series, gráficas, tablas y esquemas.",
    "IR2": "Transforma la representación de una o más piezas de información.",
    "FE1": "Diseña planes para la solución de problemas que involucran información cuantitativa o esquemática.",
    "FE2": "Ejecuta un plan de solución para un problema que involucra información cuantitativa o esquemática.",
    "FE3": "Resuelve un problema que involucra información cuantitativa o esquemática.",  # evidencia 2.3, guía Saber 11 2026
    "AR1": "Plantea afirmaciones que sustentan o refutan una interpretación dada a la información disponible.",
    "AR2": "Argumenta a favor o en contra de un procedimiento para resolver un problema a la luz de criterios presentados o establecidos.",
    "AR3": "Establece la validez o pertinencia de una solución propuesta a un problema dado.",
}
CONTENIDOS = ("Estadística", "Álgebra y cálculo", "Geometría")
# Rangos de la distribución de contenidos del marco de referencia
RANGO_CONTENIDO = {"Estadística": (0.35, 0.40), "Álgebra y cálculo": (0.35, 0.40), "Geometría": (0.20, 0.35)}
CONTEXTOS = ("Familiar o personal", "Laboral u ocupacional", "Comunitario o social", "Matemático o científico")
LETRAS = "ABCD"


@dataclass
class Opcion:
    texto: str
    justificacion: str
    correcta: bool = False
    figura: str | None = None  # opciones que son gráficas


@dataclass
class Pregunta:
    plantilla: str
    competencia: str           # IR, FE, AR
    evidencia: str             # IR1, FE2, ...
    contenido: str             # Estadística, Álgebra y cálculo, Geometría
    generico: bool             # contenido genérico (ciudadano) o no genérico (escolar)
    contexto: str
    enunciado: str
    pregunta: str              # la tarea: lo que se pide
    opciones: list[Opcion]
    figura: object = None      # función que dibuja (recibe ruta) o None
    tabla: list | None = None  # filas de una tabla; la primera es el encabezado
    datos: dict = field(default_factory=dict)  # los valores sorteados: definen la huella
    variante: int = 0          # situación de la plantilla (la pone base.generar)

    # ---- derivados ----
    @property
    def huella(self) -> str:
        base = json.dumps({"p": self.plantilla, "d": self.datos}, sort_keys=True, ensure_ascii=False)
        return hashlib.sha1(base.encode()).hexdigest()[:12]

    @property
    def clave(self) -> str:
        """Plantilla + situación: dos preguntas con la misma clave se parecen aunque cambien los números."""
        return f"{self.plantilla}:{self.variante}"

    @property
    def letra_correcta(self) -> str:
        return LETRAS[[o.correcta for o in self.opciones].index(True)]

    def validar(self) -> None:
        """Una pregunta mal construida no debe llegar nunca a un estudiante."""
        assert len(self.opciones) == 4, f"{self.plantilla}: debe tener 4 opciones"
        assert sum(o.correcta for o in self.opciones) == 1, f"{self.plantilla}: debe haber una sola correcta"
        textos = [o.texto.strip().lower() for o in self.opciones]
        assert len(set(textos)) == 4, f"{self.plantilla}: opciones repetidas {textos}"
        assert all(o.justificacion for o in self.opciones), f"{self.plantilla}: falta justificación"
        assert self.competencia in COMPETENCIAS and self.evidencia in EVIDENCIAS
        assert self.contenido in CONTENIDOS and self.contexto in CONTEXTOS

    def barajar(self, rng: random.Random) -> Pregunta:
        rng.shuffle(self.opciones)
        return self

    def resumen(self) -> dict:
        d = asdict(self)
        d.pop("figura")
        d["huella"] = self.huella
        d["correcta"] = self.letra_correcta
        return d


# ---------------------------------------------------------------- formato
def num(x, dec=0) -> str:
    """Número con convención colombiana: punto de miles y coma decimal."""
    if isinstance(x, (Fraction, int)):
        # Redondeo exacto (mitad al par, igual que Python 3.12+) sin depender
        # de Fraction.__format__, que no existe antes de Python 3.12.
        n = round(Fraction(x) * 10**dec)
        signo = "-" if n < 0 else ""
        ent, frac = divmod(abs(n), 10**dec)
        s = signo + f"{ent:,}" + (("." + str(frac).zfill(dec)) if dec else "")
    else:
        s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def pesos(x) -> str:
    return "$" + num(x)


def pct(x, dec=0) -> str:
    return num(x, dec) + " %"
