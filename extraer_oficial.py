"""Saca las imágenes del banco oficial (ya recortado por el otro hilo) para la app."""
import re, sys, json, base64, io
from pathlib import Path
from PIL import Image
src = Path(sys.argv[1]); out = Path(sys.argv[2]); (out/"img").mkdir(parents=True, exist_ok=True)
lista = json.loads((src/"banco_oficial_datos.json").read_text(encoding="utf-8"))["preguntas"]
def guardar(b64, nombre):
    im = Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGB")
    if im.width > 1000: im = im.resize((1000, round(im.height*1000/im.width)), Image.LANCZOS)
    im.save(out/"img"/nombre, "WEBP", quality=72, method=6); return {"src": "img/"+nombre, "w": im.width, "h": im.height}
items, ctx_actual, ctx_img = [], None, {}
exp_f = src/"explicaciones_oficiales.json"
EXPL = json.loads(exp_f.read_text(encoding="utf-8")) if exp_f.exists() else {}
for f in sorted(src.glob("banco_oficial_web_parte*.html")):
    h = f.read_text(encoding="utf-8")
    for m in re.finditer(r'<section class="(q|ctx)"(?: id="q(\d+)")?>(.*?)</section>', h, re.S):
        imgs = re.findall(r'data:image/(?:jpeg|png);base64,([A-Za-z0-9+/=]+)', m.group(3))
        if m.group(1) == "ctx":
            ctx_actual = imgs; continue
        n = int(m.group(2)); d = lista[n-1]
        q = {"n": n, "num_original": d["numero"], "fuente": d["fuente"], "cita": d["cita"], "clave": "ABCD".index(d["clave"]),
             "imgs": [guardar(b, f"of_{n:02d}_{i}.webp") for i, b in enumerate(imgs)]}
        if d.get("contexto"):
            c = d["contexto"]
            if c not in ctx_img: ctx_img[c] = [guardar(b, f"ctx_{c[:-4]}_{i}.webp") for i, b in enumerate(ctx_actual)]
            q["contexto"] = ctx_img[c]
        if d.get("tambien_en"): q["tambien_en"] = d["tambien_en"]
        if str(n) in EXPL: q["explicacion"] = EXPL[str(n)]
        items.append(q)
items.sort(key=lambda q: q["n"])
(out/"oficial.json").write_text(json.dumps({"aviso": "Preguntas publicadas por el ICFES, reproducidas sin modificaciones. Uso académico sin fines de lucro. © ICFES.", "preguntas": items}, ensure_ascii=False, separators=(",",":")), encoding="utf-8")
print(len(items), "preguntas;", len(ctx_img), "contextos;", sum(len(q["imgs"]) for q in items), "imgs")
