"""Salidas: cuadernillo PDF (sin respuestas), solucionario PDF y página web autocalificable."""
from __future__ import annotations

import base64
import html
import json
import os
import tempfile
from pathlib import Path

from fpdf import FPDF

from .modelo import AFIRMACIONES, COMPETENCIAS, EVIDENCIAS, LETRAS

_FUENTES = [
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/ariali.ttf"),
    ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
     "/System/Library/Fonts/Supplemental/Arial Italic.ttf"),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"),
]
try:  # respaldo seguro: matplotlib siempre trae DejaVu Sans
    import matplotlib as _mpl
    _ttf = Path(_mpl.get_data_path()) / "fonts" / "ttf"
    _FUENTES.append((str(_ttf / "DejaVuSans.ttf"), str(_ttf / "DejaVuSans-Bold.ttf"), str(_ttf / "DejaVuSans-Oblique.ttf")))
except ImportError:
    pass


def _fuentes():
    for r, b, i in _FUENTES:
        if os.path.exists(r):
            return r, (b if os.path.exists(b) else r), (i if os.path.exists(i) else r)
    raise FileNotFoundError("No encontré Arial ni DejaVu Sans. Instala una de las dos.")


class _PDF(FPDF):
    def __init__(self, titulo, pie):
        super().__init__(format="Letter")
        r, b, i = _fuentes()
        self.add_font("F", "", r)
        self.add_font("F", "B", b)
        self.add_font("F", "I", i)
        self.titulo, self.pie = titulo, pie
        self.set_margins(18, 16, 18)
        self.set_auto_page_break(True, 16)

    def header(self):
        self.set_font("F", "B", 8.5)
        self.set_text_color(90, 90, 90)
        self.cell(0, 5, self.titulo, align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(160, 160, 160)
        self.line(18, self.get_y() + 1, self.w - 18, self.get_y() + 1)
        self.ln(5)
        self.set_text_color(20, 20, 20)

    def footer(self):
        self.set_y(-12)
        self.set_font("F", "I", 7.5)
        self.set_text_color(120, 120, 120)
        self.cell(0, 5, f"{self.pie}  ·  Página {self.page_no()}", align="C")


def _tabla(pdf: _PDF, filas):
    ancho = pdf.w - 36
    cols = len(filas[0])
    w0 = min(42, ancho * 0.3) if cols > 3 else ancho / cols
    resto = (ancho - w0) / (cols - 1)
    pdf.set_font("F", "", 8.5)
    for k, fila in enumerate(filas):
        pdf.set_font("F", "B" if k == 0 else "", 8.5)
        pdf.set_fill_color(230, 230, 230)
        for j, celda in enumerate(fila):
            w = w0 if j == 0 else resto
            pdf.cell(w, 6, str(celda), border=1, align="L" if j == 0 else "C", fill=(k == 0))
        pdf.ln()
    pdf.ln(2)


def _cabeza_pregunta(pdf: _PDF, num_p: int):
    # evita que el número quede solo al final de una página
    if pdf.get_y() > pdf.h - 60:
        pdf.add_page()
    pdf.set_font("F", "B", 10)
    pdf.cell(0, 6, f"Pregunta {num_p}", new_x="LMARGIN", new_y="NEXT")


def _imagen(pdf: _PDF, ruta: Path, ancho_mm=105, alto_max=75):
    from PIL import Image
    with Image.open(ruta) as im:
        alto_mm = ancho_mm * im.height / im.width
    if alto_mm > alto_max:  # figuras altas (escaleras) no deben ocupar media página
        ancho_mm, alto_mm = ancho_mm * alto_max / alto_mm, alto_max
    if pdf.get_y() + alto_mm > pdf.h - 18:
        pdf.add_page()
    pdf.image(str(ruta), x=(pdf.w - ancho_mm) / 2, w=ancho_mm)
    pdf.ln(2)


def _dibujar_figuras(preguntas, carpeta: Path):
    rutas = {}
    for k, p in enumerate(preguntas, 1):
        if p.figura:
            ruta = carpeta / f"fig_{k:02d}.png"
            p.figura(ruta)
            rutas[k] = ruta
    return rutas


def cuadernillo_pdf(preguntas, ruta: Path, titulo: str, figuras: dict):
    pdf = _PDF(titulo, "Cuadernillo · preguntas tipo Saber 11 generadas para práctica")
    pdf.add_page()
    pdf.set_font("F", "B", 15)
    pdf.cell(0, 9, titulo, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("F", "", 9.5)
    pdf.multi_cell(0, 5, "Nombre: ____________________________________   Curso: ________   Fecha: ____________")
    pdf.ln(2)
    pdf.set_font("F", "I", 8.5)
    pdf.multi_cell(0, 4.5, f"{len(preguntas)} preguntas de selección múltiple con única respuesta. Marque una sola opción por "
                           "pregunta. Preguntas originales construidas sobre el marco de referencia de Matemáticas "
                           "Saber 11 del ICFES; no son preguntas del examen real.")
    pdf.ln(3)
    def una(k, p):
        _cabeza_pregunta(pdf, k)
        pdf.set_font("F", "", 9.5)
        pdf.multi_cell(0, 5, p.enunciado)
        pdf.ln(1)
        if p.tabla:
            _tabla(pdf, p.tabla)
        if k in figuras:
            _imagen(pdf, figuras[k], 120 if p.plantilla == "tabla_a_grafica" else 95)
        pdf.set_font("F", "B", 9.5)
        pdf.multi_cell(0, 5, p.pregunta)
        pdf.set_font("F", "", 9.5)
        for letra, o in zip(LETRAS, p.opciones):
            pdf.set_x(24)
            pdf.multi_cell(0, 5, f"{letra}.  {o.texto}")
        pdf.ln(4)

    for k, p in enumerate(preguntas, 1):
        # cada pregunta completa en una sola página: si no cabe, pasa entera a la siguiente
        with pdf.offset_rendering() as prueba:
            una(k, p)
        if prueba.page_break_triggered:
            pdf.add_page()
        una(k, p)
    # hoja de respuestas
    pdf.add_page()
    pdf.set_font("F", "B", 12)
    pdf.cell(0, 8, "Hoja de respuestas", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("F", "", 9)
    for k in range(1, len(preguntas) + 1):
        pdf.cell(32, 6.5, f"{k:>2}.  A   B   C   D", border=0)
        if k % 5 == 0:
            pdf.ln()
    pdf.output(str(ruta))


def solucionario_pdf(preguntas, ruta: Path, titulo: str):
    pdf = _PDF(titulo + " · Solucionario", "Solucionario · para el docente")
    pdf.add_page()
    pdf.set_font("F", "B", 14)
    pdf.cell(0, 9, "Solucionario", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("F", "B", 9)
    pdf.cell(0, 6, "Clave de respuestas", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("F", "", 9)
    for k, p in enumerate(preguntas, 1):
        pdf.cell(21, 6, f"{k}. {p.letra_correcta}", border=1, align="C")
        if k % 8 == 0:
            pdf.ln()
    pdf.ln(10)
    for k, p in enumerate(preguntas, 1):
        if pdf.get_y() > pdf.h - 55:
            pdf.add_page()
        pdf.set_font("F", "B", 10)
        pdf.cell(0, 6, f"Pregunta {k}  ·  Respuesta {p.letra_correcta}", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("F", "I", 8)
        pdf.set_text_color(80, 80, 80)
        pdf.multi_cell(0, 4.2, f"{COMPETENCIAS[p.competencia]} · {p.contenido} ({'genérico' if p.generico else 'no genérico'}) · "
                               f"Contexto {p.contexto.lower()}\nAfirmación: {AFIRMACIONES[p.competencia]}\n"
                               f"Evidencia: {EVIDENCIAS[p.evidencia]}")
        pdf.set_text_color(20, 20, 20)
        pdf.ln(1)
        for letra, o in zip(LETRAS, p.opciones):
            pdf.set_font("F", "B" if o.correcta else "", 9)
            pdf.set_x(22)
            pdf.multi_cell(0, 4.8, f"{letra}. {o.texto}")
            pdf.set_font("F", "", 8.5)
            pdf.set_x(28)
            pdf.multi_cell(0, 4.4, o.justificacion)
            pdf.ln(0.8)
        pdf.ln(3)
    pdf.output(str(ruta))


def pagina_html(preguntas, ruta: Path, titulo: str, figuras: dict):
    """Una sola página, sin internet ni servidor: se abre en el celular, se responde y se califica."""
    items = []
    for k, p in enumerate(preguntas, 1):
        img = ""
        if k in figuras:
            b64 = base64.b64encode(Path(figuras[k]).read_bytes()).decode()
            clase = "ancha" if p.plantilla == "tabla_a_grafica" else "fig"
            img = f'<img class="{clase}" src="data:image/png;base64,{b64}" alt="Figura de la pregunta {k}">'
        tabla = ""
        if p.tabla:
            filas = "".join("<tr>" + "".join(f"<{'th' if i == 0 else 'td'}>{html.escape(str(c))}</{'th' if i == 0 else 'td'}>"
                                              for c in fila) + "</tr>" for i, fila in enumerate(p.tabla))
            tabla = f'<div class="tw"><table>{filas}</table></div>'
        ops = "".join(
            f'<label class="op"><input type="radio" name="p{k}" value="{l}"> <b>{l}.</b> {html.escape(o.texto)}</label>'
            for l, o in zip(LETRAS, p.opciones))
        enun = html.escape(p.enunciado).replace("\n", "<br>")
        items.append(f'<section class="q" id="q{k}"><h2>Pregunta {k}</h2><p>{enun}</p>{tabla}{img}'
                     f'<p class="tarea">{html.escape(p.pregunta)}</p>{ops}<div class="fb"></div></section>')
    clave = [{"c": p.letra_correcta, "j": {l: o.justificacion for l, o in zip(LETRAS, p.opciones)},
              "comp": COMPETENCIAS[p.competencia]} for p in preguntas]
    # la clave va codificada para que no se lea a simple vista en el código de la página
    clave_b64 = base64.b64encode(json.dumps(clave, ensure_ascii=False).encode()).decode()
    pagina = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(titulo)}</title>
<style>
body{{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;max-width:760px;margin:0 auto;padding:16px;color:#1a1a1a;line-height:1.5;background:#fafafa}}
h1{{font-size:1.35rem;margin:.2rem 0}} .sub{{color:#555;font-size:.9rem}}
.q{{background:#fff;border:1px solid #ddd;border-radius:8px;padding:14px 16px;margin:14px 0}}
.q h2{{font-size:1rem;margin:0 0 .4rem}} .tarea{{font-weight:600}}
img{{width:100%;height:auto;display:block;margin:8px auto}}img.fig{{max-width:440px;max-height:320px;object-fit:contain}}img.ancha{{max-width:640px}}
.tw{{overflow-x:auto}} table{{border-collapse:collapse;margin:6px 0;font-size:.9rem}} th,td{{border:1px solid #bbb;padding:4px 8px;text-align:center}} th{{background:#eee}}
.op{{display:block;padding:9px 10px;margin:6px 0;border:1px solid #ddd;border-radius:6px;cursor:pointer}}
.op input{{margin-right:6px}} .ok{{border-color:#1a7f37;background:#e9f7ee}} .mal{{border-color:#b42318;background:#fdecea}}
.fb{{font-size:.9rem;margin-top:6px}} .fb p{{margin:.3rem 0}}
button{{font-size:1rem;padding:12px 18px;border:0;border-radius:8px;background:#1f4e79;color:#fff;width:100%;margin:10px 0}}
#res{{position:sticky;bottom:0;background:#fff;border-top:2px solid #1f4e79;padding:10px;font-weight:600;display:none}}
</style></head><body>
<h1>{html.escape(titulo)}</h1>
<p class="sub">Escribe tu nombre, responde todas las preguntas y presiona <b>Calificar</b> al final. Preguntas originales de práctica construidas sobre el marco de referencia del ICFES.</p>
<input id="nombre" placeholder="Nombre y curso" style="width:100%;padding:10px;font-size:1rem;border:1px solid #bbb;border-radius:6px;box-sizing:border-box">
{''.join(items)}
<button onclick="calificar()">Calificar</button>
<div id="res"></div>
<script>
const CLAVE = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob("{clave_b64}"), c => c.charCodeAt(0))));
function calificar() {{
  let buenas = 0, sin = 0; const porComp = {{}};
  CLAVE.forEach((q, i) => {{
    const k = i + 1, marcada = document.querySelector(`input[name=p${{k}}]:checked`);
    const sec = document.getElementById('q' + k), fb = sec.querySelector('.fb');
    porComp[q.comp] = porComp[q.comp] || [0, 0]; porComp[q.comp][1]++;
    sec.querySelectorAll('.op').forEach(l => {{
      const v = l.querySelector('input').value; l.classList.remove('ok', 'mal');
      if (v === q.c) l.classList.add('ok'); else if (marcada && marcada.value === v) l.classList.add('mal');
      l.querySelector('input').disabled = true;
    }});
    if (!marcada) sin++;
    if (marcada && marcada.value === q.c) {{ buenas++; porComp[q.comp][0]++; }}
    let t = `<p><b>Respuesta correcta: ${{q.c}}.</b> ${{q.j[q.c]}}</p>`;
    if (marcada && marcada.value !== q.c) t = `<p><b>Marcaste ${{marcada.value}}:</b> ${{q.j[marcada.value]}}</p>` + t;
    fb.innerHTML = t;
  }});
  const r = document.getElementById('res'), n = CLAVE.length;
  const detalle = Object.entries(porComp).map(([c, [b, t]]) => `${{c}}: ${{b}}/${{t}}`).join(' · ');
  const nombre = document.getElementById('nombre').value || 'Sin nombre';
  r.innerHTML = `${{nombre}} — ${{buenas}} de ${{n}} correctas (${{Math.round(100 * buenas / n)}} %)` + (sin ? ` · ${{sin}} sin responder` : '') + `<br><small>${{detalle}}</small>`;
  r.style.display = 'block'; window.scrollTo(0, 0);
}}
</script></body></html>"""
    ruta.write_text(pagina, encoding="utf-8")


def exportar(preguntas, carpeta: Path, titulo: str, base: str):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        figuras = _dibujar_figuras(preguntas, Path(tmp))
        cuadernillo_pdf(preguntas, carpeta / f"{base}_cuadernillo.pdf", titulo, figuras)
        solucionario_pdf(preguntas, carpeta / f"{base}_solucionario.pdf", titulo)
        pagina_html(preguntas, carpeta / f"{base}_web.html", titulo, figuras)
    (carpeta / f"{base}_datos.json").write_text(
        json.dumps([p.resumen() for p in preguntas], ensure_ascii=False, indent=1), encoding="utf-8")
