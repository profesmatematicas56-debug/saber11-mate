/**
 * Recibe los resultados de la app "Saber 11 · Inglés" y los guarda en esta hoja.
 * Instalación (una sola vez, gratis):
 *  1. Crea una hoja de Google nueva. Menú Extensiones → Apps Script.
 *  2. Borra lo que haya, pega este código y guarda.
 *  3. Implementar → Nueva implementación → tipo "Aplicación web".
 *     Ejecutar como: Yo.  Quién tiene acceso: Cualquier persona.
 *  4. Autoriza con tu cuenta y copia la URL que termina en /exec.
 *  5. Pega esa URL en config.js (hojaURL) y vuelve a publicar la app.
 * La columna "detalle" trae el texto de los exámenes escritos y lo que la app reconoció en los orales.
 * Solo llegan resultados de estudiantes que marcaron la casilla de envío en "Mis datos".
 */
const COLUMNAS = ['fecha', 'nombre', 'curso', 'tipo', 'preguntas', 'correctas', 'porcentaje', 'sin_responder', 'minutos',
  'parte1', 'parte2', 'parte3', 'parte4', 'parte5', 'parte6', 'parte7', 'nivel_estimado', 'dispositivo', 'version_banco', 'detalle'];

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const d = JSON.parse(e.postData.contents);
    const hoja = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Resultados') ||
                 SpreadsheetApp.getActiveSpreadsheet().insertSheet('Resultados');
    if (hoja.getLastRow() === 0) { hoja.appendRow(COLUMNAS); hoja.setFrozenRows(1); }
    // Se limpia cada valor: texto corto y sin fórmulas (un "=" al inicio se convertiría en fórmula).
    const fila = COLUMNAS.map(c => {
      let v = d[c] === undefined ? '' : d[c];
      if (c === 'fecha') return new Date(v);
      if (typeof v === 'string') { v = v.slice(0, c === 'detalle' ? 3000 : 300); if (/^[=+\-@]/.test(v)) v = "'" + v; }
      return v;
    });
    hoja.appendRow(fila);
    return ContentService.createTextOutput('ok');
  } finally {
    lock.releaseLock();
  }
}

function doGet() {
  return ContentService.createTextOutput('La hoja de resultados está activa.');
}
