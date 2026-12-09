/**
 * Saber 11 · Matemáticas — resultados de los estudiantes en Google Sheets e informes en Google Docs.
 *
 * Qué hace:
 *  - Cada práctica que termina un estudiante llega como una fila a la hoja "Resultados".
 *  - La hoja "Resumen" se actualiza sola: una fila por estudiante con prácticas, correctas,
 *    incorrectas, % de acierto, competencias, tendencia y temas más débiles.
 *  - Menú "Saber 11" → "Generar informe ahora" crea un Google Docs con el informe por curso.
 *    Con "Programar informe semanal" se genera solo cada lunes a las 6 a. m.
 *
 * Instalación (una sola vez, gratis):
 *  1. Crea una hoja de Google nueva. Menú Extensiones → Apps Script.
 *  2. Borra lo que haya, pega este código y guarda.
 *  3. Implementar → Nueva implementación → tipo "Aplicación web".
 *     Ejecutar como: Yo.  Quién tiene acceso: Cualquier persona.
 *  4. Autoriza con tu cuenta y copia la URL que termina en /exec.
 *  5. Esa URL va en config.js (hojaURL) de la app.
 */
const COLUMNAS = ['fecha', 'nombre', 'curso', 'tipo', 'preguntas', 'correctas', 'incorrectas', 'sin_responder', 'porcentaje', 'minutos',
  'interpretacion', 'formulacion', 'argumentacion', 'estadistica', 'algebra', 'geometria', 'temas_fallados', 'dispositivo', 'version_banco'];
const ENCABEZADOS = ['Fecha', 'Nombre', 'Curso', 'Práctica', 'Preguntas', 'Correctas', 'Incorrectas', 'Sin responder', '% acierto', 'Minutos',
  'Interpretación', 'Formulación', 'Argumentación', 'Estadística', 'Álgebra y cálculo', 'Geometría', 'Temas fallados', 'Dispositivo', 'Banco'];
const ZONA = 'America/Bogota';

/* ------------------------------------------------------------------ recibir resultados */
function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const d = JSON.parse(e.postData.contents);
    if (!d.nombre || !d.curso || !(Number(d.preguntas) > 0)) return ContentService.createTextOutput('ignorado');
    const hoja = hojaResultados_();
    d.incorrectas = Math.max(0, Number(d.preguntas) - Number(d.correctas) - Number(d.sin_responder || 0));
    const fila = COLUMNAS.map(c => {
      let v = d[c] === undefined ? '' : d[c];
      if (c === 'fecha') return new Date(v || Date.now());
      if (typeof v === 'string') { v = v.slice(0, 300); if (/^[=+\-@]/.test(v)) v = "'" + v; } // nunca fórmulas
      return v;
    });
    hoja.appendRow(fila);
    actualizarResumen();
    return ContentService.createTextOutput('ok');
  } finally {
    lock.releaseLock();
  }
}
function doGet() { return ContentService.createTextOutput('La hoja de resultados de Saber 11 está activa.'); }

function hojaResultados_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let h = ss.getSheetByName('Resultados');
  if (!h) h = ss.insertSheet('Resultados', 0);
  if (h.getLastRow() === 0) {
    h.appendRow(ENCABEZADOS); h.setFrozenRows(1);
    h.getRange(1, 1, 1, ENCABEZADOS.length).setFontWeight('bold').setBackground('#7c3aed').setFontColor('#ffffff');
  }
  return h;
}

/* ------------------------------------------------------------------ cálculo por estudiante */
const norm_ = s => String(s || '').trim().replace(/\s+/g, ' ');
const clave_ = s => norm_(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
const frac_ = s => { const m = String(s || '').match(/(\d+)\s*\/\s*(\d+)/); return m ? [Number(m[1]), Number(m[2])] : [0, 0]; };
const pct_ = (b, t) => t ? Math.round(100 * b / t) : null;

function leerResultados_() {
  const h = hojaResultados_();
  if (h.getLastRow() < 2) return [];
  const v = h.getRange(2, 1, h.getLastRow() - 1, COLUMNAS.length).getValues();
  return v.map(r => Object.fromEntries(COLUMNAS.map((c, i) => [c, r[i]]))).filter(r => r.nombre && r.curso);
}

function estudiantes_(filas) {
  const est = {};
  filas.sort((a, b) => new Date(a.fecha) - new Date(b.fecha));
  for (const r of filas) {
    const k = clave_(r.curso) + '|' + clave_(r.nombre);
    const e = est[k] = est[k] || { nombre: norm_(r.nombre), curso: norm_(r.curso).toUpperCase(), practicas: 0, preguntas: 0, correctas: 0, incorrectas: 0, sin: 0, minutos: 0,
      comp: { IR: [0, 0], FE: [0, 0], AR: [0, 0] }, cont: { E: [0, 0], A: [0, 0], G: [0, 0] }, temas: {}, pcts: [], primera: r.fecha, ultima: r.fecha };
    e.practicas++; e.preguntas += Number(r.preguntas) || 0; e.correctas += Number(r.correctas) || 0;
    e.incorrectas += Number(r.incorrectas) || 0; e.sin += Number(r.sin_responder) || 0; e.minutos += Number(r.minutos) || 0;
    [['IR', 'interpretacion'], ['FE', 'formulacion'], ['AR', 'argumentacion']].forEach(([k2, c]) => { const [b, t] = frac_(r[c]); e.comp[k2][0] += b; e.comp[k2][1] += t; });
    [['E', 'estadistica'], ['A', 'algebra'], ['G', 'geometria']].forEach(([k2, c]) => { const [b, t] = frac_(r[c]); e.cont[k2][0] += b; e.cont[k2][1] += t; });
    String(r.temas_fallados || '').split(';').forEach(t => { const m = t.trim().match(/^(.*)\((\d+)\)$/); if (m) e.temas[m[1].trim()] = (e.temas[m[1].trim()] || 0) + Number(m[2]); });
    e.pcts.push(pct_(Number(r.correctas), Number(r.preguntas)));
    e.ultima = r.fecha;
  }
  for (const e of Object.values(est)) {
    e.pct = pct_(e.correctas, e.preguntas);
    // tendencia: promedio de las 3 últimas prácticas menos el de las 3 primeras (si hay al menos 4)
    if (e.pcts.length >= 4) {
      const prom = a => a.reduce((x, y) => x + y, 0) / a.length;
      e.tendencia = Math.round(prom(e.pcts.slice(-3)) - prom(e.pcts.slice(0, 3)));
    } else e.tendencia = null;
    e.debiles = Object.entries(e.temas).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([t, n]) => `${t} (${n})`).join(', ');
  }
  return Object.values(est).sort((a, b) => a.curso.localeCompare(b.curso) || a.nombre.localeCompare(b.nombre));
}

function actualizarResumen() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let h = ss.getSheetByName('Resumen');
  if (!h) h = ss.insertSheet('Resumen', 1);
  h.clearContents();
  const enc = ['Curso', 'Nombre', 'Prácticas', 'Preguntas', 'Correctas', 'Incorrectas', 'Sin responder', '% acierto', 'Tendencia (puntos)',
    '% Interpretación', '% Formulación', '% Argumentación', '% Estadística', '% Álgebra', '% Geometría', 'Temas más fallados', 'Minutos totales', 'Primera práctica', 'Última práctica'];
  const filas = estudiantes_(leerResultados_()).map(e => [e.curso, e.nombre, e.practicas, e.preguntas, e.correctas, e.incorrectas, e.sin, e.pct,
    e.tendencia === null ? '' : e.tendencia, pct_(...e.comp.IR), pct_(...e.comp.FE), pct_(...e.comp.AR), pct_(...e.cont.E), pct_(...e.cont.A), pct_(...e.cont.G),
    e.debiles, e.minutos, e.primera, e.ultima].map(v => v === null ? '' : v));
  h.getRange(1, 1, 1, enc.length).setValues([enc]).setFontWeight('bold').setBackground('#7c3aed').setFontColor('#ffffff');
  h.setFrozenRows(1);
  if (filas.length) {
    h.getRange(2, 1, filas.length, enc.length).setValues(filas);
    // semáforo en % de acierto: rojo < 50, amarillo < 70, verde desde 70
    const r = h.getRange(2, 8, filas.length, 1);
    h.setConditionalFormatRules([
      SpreadsheetApp.newConditionalFormatRule().whenNumberLessThan(50).setBackground('#fde2e7').setRanges([r]).build(),
      SpreadsheetApp.newConditionalFormatRule().whenNumberBetween(50, 69.99).setBackground('#fef3c7').setRanges([r]).build(),
      SpreadsheetApp.newConditionalFormatRule().whenNumberGreaterThanOrEqualTo(70).setBackground('#dcfce7').setRanges([r]).build(),
    ]);
  }
}

/* ------------------------------------------------------------------ informe en Google Docs */
function generarInforme() {
  actualizarResumen();
  const est = estudiantes_(leerResultados_());
  const hoy = new Date();
  const fecha = Utilities.formatDate(hoy, ZONA, 'yyyy-MM-dd');
  const doc = DocumentApp.create(`Informe Saber 11 Matemáticas · ${fecha}`);
  const b = doc.getBody();
  const H = (t, n) => b.appendParagraph(t).setHeading(n);
  const P = t => b.appendParagraph(t);
  b.setMarginLeft(50).setMarginRight(50);
  H('Informe de práctica · Saber 11 Matemáticas', DocumentApp.ParagraphHeading.TITLE);
  P(`Generado el ${Utilities.formatDate(hoy, ZONA, "d 'de' MMMM 'de' yyyy, h:mm a")}. Datos de la app de práctica: cada fila es una práctica que el estudiante terminó.`)
    .setItalic(true);
  if (!est.length) { P('Todavía no hay prácticas registradas.'); doc.saveAndClose(); return registrarInforme_(doc); }

  const hace7 = new Date(hoy.getTime() - 7 * 864e5);
  const cursos = [...new Set(est.map(e => e.curso))].sort();
  H('Resumen general', DocumentApp.ParagraphHeading.HEADING1);
  const tg = [['Curso', 'Estudiantes', 'Activos 7 días', 'Prácticas', 'Preguntas', '% acierto', 'Interpretación', 'Formulación', 'Argumentación']];
  for (const c of cursos) {
    const es = est.filter(e => e.curso === c), s = f => es.reduce((x, e) => x + f(e), 0);
    const comp = k => pct_(s(e => e.comp[k][0]), s(e => e.comp[k][1]));
    tg.push([c, es.length, es.filter(e => new Date(e.ultima) >= hace7).length, s(e => e.practicas), s(e => e.preguntas),
      fmt_(pct_(s(e => e.correctas), s(e => e.preguntas))), fmt_(comp('IR')), fmt_(comp('FE')), fmt_(comp('AR'))].map(String));
  }
  tabla_(b, tg);

  for (const c of cursos) {
    const es = est.filter(e => e.curso === c).sort((x, y) => (y.pct || 0) - (x.pct || 0));
    H(`Curso ${c}`, DocumentApp.ParagraphHeading.HEADING1);
    const t = [['Estudiante', 'Prácticas', 'Correctas', 'Incorrectas', '% acierto', 'Tendencia', 'Temas más fallados']];
    es.forEach(e => t.push([e.nombre, e.practicas, e.correctas, e.incorrectas, fmt_(e.pct),
      e.tendencia === null ? '—' : (e.tendencia > 0 ? '▲ +' : e.tendencia < 0 ? '▼ ' : '= ') + e.tendencia, e.debiles || '—'].map(String)));
    tabla_(b, t);

    const temas = {};
    es.forEach(e => Object.entries(e.temas).forEach(([k, n]) => temas[k] = (temas[k] || 0) + n));
    const top = Object.entries(temas).sort((x, y) => y[1] - x[1]).slice(0, 5);
    if (top.length) {
      H('Temas que más fallan en el curso', DocumentApp.ParagraphHeading.HEADING2);
      top.forEach(([k, n]) => b.appendListItem(`${k}: ${n} errores`));
    }
    const alerta = es.filter(e => e.pct !== null && e.pct < 50 && e.preguntas >= 20);
    const quietos = es.filter(e => new Date(e.ultima) < hace7);
    if (alerta.length || quietos.length) {
      H('Para hacer seguimiento', DocumentApp.ParagraphHeading.HEADING2);
      if (alerta.length) b.appendListItem(`Menos de 50 % de acierto (con 20 o más preguntas): ${alerta.map(e => e.nombre).join(', ')}.`);
      if (quietos.length) b.appendListItem(`Sin practicar en los últimos 7 días: ${quietos.map(e => e.nombre).join(', ')}.`);
    }
  }
  H('Cómo leer este informe', DocumentApp.ParagraphHeading.HEADING2);
  P('Tendencia: promedio de las 3 últimas prácticas menos el de las 3 primeras, en puntos porcentuales; aparece cuando el estudiante tiene 4 o más prácticas. ' +
    'El % de acierto es de la práctica en la app y no equivale al puntaje del ICFES. El nombre lo escribe cada estudiante: si alguien lo escribió de dos formas, aparece dos veces.');
  doc.saveAndClose();
  return registrarInforme_(doc);
}
function fmt_(p) { return p === null ? '—' : p + ' %'; }
function tabla_(body, filas) {
  const t = body.appendTable(filas);
  t.setBorderColor('#d6d2ea');
  const enc = t.getRow(0);
  for (let i = 0; i < enc.getNumCells(); i++) enc.getCell(i).setBackgroundColor('#7c3aed').editAsText().setForegroundColor('#ffffff').setBold(true);
  for (let r = 0; r < t.getNumRows(); r++) for (let i = 0; i < t.getRow(r).getNumCells(); i++) t.getRow(r).getCell(i).editAsText().setFontSize(9);
  return t;
}
function registrarInforme_(doc) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let h = ss.getSheetByName('Informes');
  if (!h) { h = ss.insertSheet('Informes'); h.appendRow(['Fecha', 'Informe']); h.getRange(1, 1, 1, 2).setFontWeight('bold'); }
  h.appendRow([new Date(), doc.getUrl()]);
  return doc.getUrl();
}

/* ------------------------------------------------------------------ menú y programación */
function onOpen() {
  SpreadsheetApp.getUi().createMenu('Saber 11')
    .addItem('Generar informe ahora', 'generarInformeMenu')
    .addItem('Actualizar resumen', 'actualizarResumen')
    .addItem('Programar informe semanal (lunes 6 a. m.)', 'programarInformeSemanal')
    .addToUi();
}
function generarInformeMenu() {
  const url = generarInforme();
  SpreadsheetApp.getUi().alert('Informe listo. También quedó el enlace en la hoja "Informes":\n' + url);
}
function programarInformeSemanal() {
  ScriptApp.getProjectTriggers().filter(t => t.getHandlerFunction() === 'generarInforme').forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('generarInforme').timeBased().onWeekDay(ScriptApp.WeekDay.MONDAY).atHour(6).inTimezone(ZONA).create();
  try { SpreadsheetApp.getUi().alert('Listo: cada lunes a las 6 a. m. se crea un informe nuevo en tu Google Drive.'); } catch (e) { /* sin interfaz */ }
}

/* ------------------------------------------------------------------ prueba */
// Ejecuta esta función una vez desde el editor para ver cómo queda todo con datos de ejemplo.
function probarConDatosDeEjemplo() {
  const ej = (n, c, b, t, d) => ({ fecha: new Date(Date.now() - d * 864e5).toISOString(), nombre: n, curso: c, tipo: 'Prueba', preguntas: t, correctas: b, sin_responder: 0, porcentaje: Math.round(100 * b / t), minutos: 20,
    interpretacion: `${Math.round(b * .34)}/${Math.round(t * .34)}`, formulacion: `${Math.round(b * .43)}/${Math.round(t * .43)}`, argumentacion: `${b - Math.round(b * .34) - Math.round(b * .43)}/${t - Math.round(t * .34) - Math.round(t * .43)}`,
    estadistica: '', algebra: '', geometria: '', temas_fallados: 'Mediana (2); Porcentajes (1)', dispositivo: 'prueba', version_banco: 'prueba' });
  [ej('Estudiante de Prueba', '11-1', 5, 10, 9), ej('Estudiante de Prueba', '11-1', 6, 10, 6), ej('Estudiante de Prueba', '11-1', 8, 10, 3), ej('Estudiante de Prueba', '11-1', 9, 10, 1)]
    .forEach(d => doPost({ postData: { contents: JSON.stringify(d) } }));
  Logger.log(generarInforme());
}
