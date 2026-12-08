"""Arma la carpeta lista para publicar la app.

Uso:  python construir_app.py --generador <carpeta del generador> --oficial <carpeta banco_oficial> --salida publicar
1. Exporta el banco con el generador auditado (icfes_mate.exportar_app).
2. Saca las imágenes del banco oficial.
3. Copia la app y le pone número de versión al service worker (así los celulares se actualizan solos).
"""
import argparse, hashlib, json, shutil, subprocess, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument('--generador', required=True); ap.add_argument('--oficial', required=True)
ap.add_argument('--salida', default='publicar'); ap.add_argument('--semilla', type=int, default=None); ap.add_argument('--por-plantilla', type=int, default=12)
a = ap.parse_args()
sal = Path(a.salida).resolve()
if sal.exists(): shutil.rmtree(sal)
shutil.copytree(AQUI / 'fuente', sal, ignore=shutil.ignore_patterns('*.gs'))
subprocess.run([sys.executable, '-m', 'icfes_mate.exportar_app', '--por-plantilla', str(a.por_plantilla), '--salida', str(sal / 'banco')] + (['--semilla', str(a.semilla)] if a.semilla is not None else []),
               cwd=a.generador, check=True)
subprocess.run([sys.executable, '-I', str(AQUI / 'extraer_oficial.py'), a.oficial, str(sal / 'oficial')], check=True)
h = hashlib.sha1()
for f in sorted(sal.rglob('*')):
    if f.is_file() and f.name != 'sw.js': h.update(f.read_bytes())
ver = json.loads((sal / 'banco' / 'banco.json').read_text(encoding='utf-8'))['version'] + '-' + h.hexdigest()[:8]
sw = sal / 'sw.js'; sw.write_text(sw.read_text(encoding='utf-8').replace('__VERSION__', ver), encoding='utf-8')
(sal / '.nojekyll').write_text('')
print('Listo:', sal, 'versión', ver)
