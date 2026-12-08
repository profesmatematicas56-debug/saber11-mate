"""Exporta un banco de preguntas auditadas para la app de práctica (PWA).

Uso:
    python -m icfes_mate.exportar_app --por-plantilla 30 --salida ../app/banco

No duplica lógica: usa las mismas plantillas, el mismo auditor y las mismas figuras
que los cuadernillos. Cada pregunta pasa chk_general + el cálculo independiente; si una
falla, se descarta y se reporta. Escribe banco.json y una imagen WebP por figura.
"""
from __future__ import annotations

import argparse
import io
import json
import random
import sys
import tempfile
from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt
from PIL import Image

from .auditoria import COMPROBAR, chk_general
from .modelo import COMPETENCIAS, EVIDENCIAS, LETRAS, PESO_COMPETENCIA
from .plantillas import PLANTILLAS, generar

ANCHO_MAX = 900
# Nombre que ve el estudiante. Las plantillas nuevas que no estén aquí usan su nombre interno legible.
TEMAS = {
    "mediana_datos_desordenados": "Mediana", "lectura_grafica_barras": "Gráficas de barras",
    "probabilidad_tabla_doble": "Probabilidad en tablas", "argumentar_promedios": "Promedio y dispersión",
    "tabla_a_grafica": "De tabla a gráfica", "conteo_combinaciones": "Combinaciones",
    "descuentos_sucesivos": "Descuentos sucesivos", "funcion_lineal_tarifa": "Función lineal (tarifas)",
    "proporcionalidad_inversa": "Proporcionalidad inversa", "validar_procedimiento_porcentaje": "Porcentajes",
    "pitagoras_escalera": "Teorema de Pitágoras", "area_figura_compuesta": "Áreas compuestas",
    "semejanza_sombras": "Semejanza", "argumentar_volumenes": "Volúmenes",
    "tabla_precios_ciudades": "Lectura de tablas", "grafica_lineas_mayor_aumento": "Gráficas de líneas",
    "torta_a_cantidad": "Diagrama circular", "argumentar_probabilidad_bolsas": "Comparar probabilidades",
    "validar_ecuacion": "Ecuaciones", "argumentar_media_nuevo_dato": "Media con un dato nuevo",
    "escala_plano": "Escalas", "coordenadas_plano": "Plano cartesiano",
    "tabla_a_expresion": "De tabla a expresión algebraica", "argumentar_escala_area": "Área al ampliar figuras",
    "argumentar_planes": "Comparar planes lineales", "sistema_boletas": "Sistemas de ecuaciones",
    "ordenar_negativos": "Números negativos y decimales", "venn_transporte": "Diagramas de Venn",
    "trigonometria_rampa": "Trigonometría", "traslacion_plano": "Traslaciones en el plano",
    "mediana_sin_extremos": "Mediana sin extremos", "porcentaje_a_grafica": "De porcentajes a gráfica",
    "principio_multiplicativo": "Principio multiplicativo",
    "ejecutar_procedimiento": "Ejecutar un procedimiento dado",
    "ahorro_duplicado": "Ahorro que se duplica",
    "angulo_reloj": "Ángulos en el reloj",
    "angulos_triangulo": "Ángulos de un triángulo",
    "area_poligono_regular": "Área de polígonos regulares",
    "baldosas_piso": "Baldosas y áreas",
    "barras_dobles_comparar": "Gráficas de barras dobles",
    "caja_medidas": "Medidas de una caja",
    "clasificar_triangulo": "Clasificar triángulos",
    "conteo_restriccion": "Conteo con condiciones",
    "conversion_area": "Conversión de áreas",
    "conversion_moneda": "Conversión de moneda",
    "conversion_rapidez": "Conversión de rapidez",
    "correlacion_causa": "Correlación y causalidad",
    "crecimiento_duplica": "Crecimiento que se duplica",
    "cuadrado_puntos_medios": "Cuadrado y puntos medios",
    "cuadratica_altura": "Función cuadrática (altura)",
    "cuarto_de_circulo": "Cuarto de círculo",
    "desigualdad_triangular": "Desigualdad triangular",
    "distancia_mapa": "Distancias en un mapa",
    "distancia_puntos": "Distancia entre puntos",
    "distancia_tiempo": "Distancia y tiempo",
    "ecuacion_edades": "Ecuaciones de edades",
    "expresion_verbal": "Del lenguaje verbal al algebraico",
    "falacia_jugador": "Falacia del jugador",
    "figura_desde_puntos": "Figuras desde puntos",
    "fracciones_de_total": "Fracciones de un total",
    "frecuencia_vs_probabilidad": "Frecuencia y probabilidad",
    "giros_orientacion": "Giros y orientación",
    "grafica_enganosa": "Gráficas engañosas",
    "grafica_tramos": "Gráficas por tramos",
    "identificar_cuadrilatero": "Identificar cuadriláteros",
    "interes_compuesto": "Interés compuesto",
    "interes_simple": "Interés simple",
    "interpretar_parametro": "Interpretar parámetros",
    "lineal_vs_exponencial": "Lineal o exponencial",
    "media_mediana_atipico": "Media, mediana y datos atípicos",
    "mismo_perimetro_area": "Perímetro y área",
    "muestra_representativa": "Muestras representativas",
    "nota_necesaria": "Nota necesaria",
    "notacion_cientifica": "Notación científica",
    "orden_importa_conteo": "¿Importa el orden? (conteo)",
    "perimetro_circulo": "Perímetro del círculo",
    "permutaciones_fila": "Permutaciones",
    "pintura_paredes": "Pintura y áreas",
    "pitagoras_aplicable": "¿Aplica Pitágoras?",
    "poligono_regular_lados": "Polígonos regulares",
    "porcentaje_de_porcentaje": "Porcentaje de un porcentaje",
    "precio_con_iva": "Precio con IVA",
    "probabilidad_al_menos_uno": "Probabilidad de al menos uno",
    "probabilidad_dos_eventos": "Probabilidad de dos eventos",
    "probabilidad_evento": "Probabilidad de un evento",
    "promedio_ponderado": "Promedio ponderado",
    "proporcion_directa": "Proporcionalidad directa",
    "punto_equilibrio": "Punto de equilibrio",
    "que_crece_linealmente": "¿Qué crece linealmente?",
    "que_se_puede_determinar": "¿Qué se puede determinar?",
    "rapidez_imposible": "Rapidez imposible",
    "recorrido_coordenadas": "Recorridos en coordenadas",
    "reflexion_punto": "Reflexiones",
    "regla_tres_inversa": "Regla de tres inversa",
    "semejanza_areas": "Semejanza y áreas",
    "sube_baja_porcentaje": "Subir y bajar un porcentaje",
    "suma_angulos_poligono": "Suma de ángulos de un polígono",
    "tabla_a_lineas": "De tabla a gráfica de líneas",
    "tabla_afirmacion_correcta": "Afirmaciones sobre una tabla",
    "tabla_frecuencias_medidas": "Tablas de frecuencias",
    "tabla_intervalos": "Datos en intervalos",
    "tasa_vs_cantidad": "Tasa o cantidad",
    "tiempo_llenado": "Tiempo de llenado",
    "unidades_sin_convertir": "Unidades sin convertir",
    "validar_calculo_porcentaje": "Validar cálculos con porcentajes",
    "validar_despeje": "Validar un despeje",
    "validar_formula_porcentaje": "Validar fórmulas de porcentaje",
    "validar_fracciones": "Validar operaciones con fracciones",
}


def tema(nombre: str) -> str:
    return TEMAS.get(nombre) or nombre.replace("_", " ").capitalize()


def _variantes(nombre: str) -> list:
    """El generador nuevo admite generar(nombre, rng, variante=k). Con el viejo, una sola."""
    try:
        from . import base  # versión con varias situaciones por plantilla
    except ImportError:
        return [None]
    generar(nombre, random.Random(0))  # llena base.VARIANTES[nombre]
    n = getattr(base, "VARIANTES", {}).get(nombre, 1) or 1
    return list(range(n)) if n > 1 else [None]  # px: suficiente para un celular, liviano para guardar sin internet


def _figura_webp(p, tmp: Path, destino: Path) -> tuple[int, int]:
    png = tmp / "f.png"
    p.figura(png)
    with Image.open(png) as im:
        im = im.convert("RGB")
        if im.width > ANCHO_MAX:
            im = im.resize((ANCHO_MAX, round(im.height * ANCHO_MAX / im.width)), Image.LANCZOS)
        im.save(destino, "WEBP", quality=70, method=6)
        return im.size


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--por-plantilla", type=int, default=12)
    ap.add_argument("--salida", default="banco_app")
    ap.add_argument("--semilla", type=int, default=2026)
    a = ap.parse_args(argv)

    plt.rcParams["savefig.dpi"] = 150
    salida = Path(a.salida)
    (salida / "img").mkdir(parents=True, exist_ok=True)
    rng = random.Random(a.semilla)
    preguntas, huellas, descartes = [], set(), []
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        for nombre in PLANTILLAS:
            hechas, intentos = 0, 0
            variantes = _variantes(nombre)
            while hechas < a.por_plantilla and intentos < a.por_plantilla * 6:
                intentos += 1
                v = variantes[intentos % len(variantes)]
                p = generar(nombre, rng) if v is None else generar(nombre, rng, variante=v)
                if p.huella in huellas:
                    continue
                errores = chk_general(p)
                if not COMPROBAR[p.plantilla](p):
                    errores.append("la clave no coincide con el cálculo independiente")
                if errores:
                    descartes.append((nombre, errores))
                    continue
                d = {
                    "id": p.huella, "plantilla": p.plantilla, "tema": tema(p.plantilla), "comp": p.competencia,
                    "evidencia": p.evidencia, "contenido": p.contenido, "contexto": p.contexto,
                    "enunciado": p.enunciado, "pregunta": p.pregunta, "tabla": p.tabla,
                    "opciones": [o.texto for o in p.opciones],
                    "justificaciones": [o.justificacion for o in p.opciones],
                    "clave": LETRAS.index(p.letra_correcta),
                }
                if p.figura:
                    try:
                        w, h = _figura_webp(p, tmp, salida / "img" / f"{p.huella}.webp")
                    except Exception as e:  # noqa: BLE001 - una figura rota bloquea la pregunta
                        descartes.append((nombre, [f"figura: {e!r}"]))
                        continue
                    d["figura"] = {"src": f"img/{p.huella}.webp", "w": w, "h": h}
                huellas.add(p.huella)
                preguntas.append(d)
                hechas += 1
            print(f"  {nombre}: {hechas}")
    banco = {
        "version": date.today().isoformat() + f"-{len(preguntas)}",
        "fuente": "Preguntas originales de práctica construidas sobre el marco de referencia del ICFES (Saber 11, Matemáticas). No son preguntas del examen real.",
        "competencias": COMPETENCIAS, "evidencias": EVIDENCIAS, "pesos": PESO_COMPETENCIA,
        "preguntas": preguntas,
    }
    (salida / "banco.json").write_text(json.dumps(banco, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Listo: {len(preguntas)} preguntas, {len(descartes)} descartadas por la auditoría.")
    for n, e in descartes[:20]:
        print("  descartada:", n, e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
