'use strict';
/* Saber 11 · Inglés — app de práctica (PWA).
   Las preguntas NO se escriben aquí: salen del banco auditado (banco/banco.json), generado desde
   los archivos de contenido del generador. Esta app solo las muestra, califica y guarda el progreso
   en el celular. */

const CFG = window.ICFES_CONFIG || {};
const LET = 'ABCDEFGH';
const CLAVE_LS = 'saber11_ingles_v1';
const NIVELES = ['A1', 'A2', 'B1'];

let BANCO = null, RUTA = null, PROD = null, PORID = {}, BLOQUE = {};
const $ = (s, r = document) => r.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const pct = (b, t) => t ? Math.round(100 * b / t) : 0;
const barajar = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const parte = n => BANCO.partes[String(n)];

/* ---------------------------------------------------------------- estado local */
function estadoBase() {
  return { perfil: null, resp: {}, dias: [], historial: [], cola: [], sesion: null, leccion: null, ruta: { lec: {}, quiz: {}, xp: {} },
           disp: Math.random().toString(36).slice(2, 10) };
}
const E = (() => { try { return Object.assign(estadoBase(), JSON.parse(localStorage.getItem(CLAVE_LS)) || {}); } catch { return estadoBase(); } })();
function guardar() { try { localStorage.setItem(CLAVE_LS, JSON.stringify(E)); } catch (e) { avisar('No se pudo guardar el progreso: el celular no tiene espacio.'); } }
function hoy(d = new Date()) { return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
function marcarDia() { const h = hoy(); if (!E.dias.includes(h)) { E.dias.push(h); E.dias = E.dias.slice(-400); } }
function racha() {
  const dias = new Set(E.dias); let n = 0; const d = new Date();
  if (!dias.has(hoy(d))) d.setDate(d.getDate() - 1); // la racha sigue viva si practicó ayer
  while (dias.has(hoy(d))) { n++; d.setDate(d.getDate() - 1); }
  return n;
}
function registrar(id, acierto) {
  const r = E.resp[id] || { a: 0, n: 0 };
  r.n++; if (acierto) r.a++; r.u = acierto ? 1 : 0; r.f = hoy();
  E.resp[id] = r; marcarDia();
}
function totales() { let a = 0, n = 0; for (const r of Object.values(E.resp)) { a += r.a; n += r.n; } return { a, n }; }

/* ---------------------------------------------------------------- selección de preguntas */
// Primero lo que nunca ha visto, luego lo que falló, luego lo que acertó hace más tiempo.
function prioridad(id) {
  const r = E.resp[id];
  if (!r) return Math.random();
  if (r.u === 0) return 1 + Math.random();
  const dias = r.f ? (Date.now() - Date.parse(r.f)) / 864e5 : 30;
  return 2 + 1 / (1 + dias) + Math.random() * 0.5;
}
const prioBloque = b => b.preguntas.reduce((s, id) => s + prioridad(id), 0) / b.preguntas.length;
function bloquesDe(n) { return BANCO.bloques.filter(b => b.parte === n); }
// Partes 2 y 3: preguntas sueltas. Las demás: un bloque (texto o grupo de palabras) completo.
function tomarParte(n, cuantas) {
  const bs = bloquesDe(n).map(b => [prioBloque(b), b]).sort((x, y) => x[0] - y[0]).map(x => x[1]);
  if (n === 2 || n === 3) return bs.slice(0, cuantas).flatMap(b => b.preguntas);
  return bs.length ? bs[0].preguntas.slice() : [];
}
function nuevaSesion(tipo, titulo, ids, inmediata) {
  if (!ids.length) return avisar('No hay preguntas para esta práctica.');
  E.sesion = { tipo, titulo, ids, resp: ids.map(() => null), i: 0, inmediata, inicio: Date.now(), fin: null };
  guardar(); ir('sesion');
}
function practicaRapida() {
  nuevaSesion('practica', 'Práctica rápida', [...tomarParte(1), ...tomarParte(2, 3), ...tomarParte(3, 3)], true);
}
function simulacro() {
  const ids = [];
  for (const [n, c] of Object.entries(BANCO.simulacro)) ids.push(...tomarParte(+n, c));
  nuevaSesion('simulacro', 'Simulacro completo', ids, false);
}
function porParte(n) { nuevaSesion('parte', parte(n).nombre, tomarParte(n, 10), true); }
function repasarErrores() {
  const ids = Object.entries(E.resp).filter(([id, r]) => r.u === 0 && PORID[id]).map(x => x[0]);
  if (!ids.length) return avisar('No tienes preguntas falladas pendientes. ¡Bien!');
  // se ordenan por parte para que las de un mismo texto queden juntas
  const elegidas = barajar(ids).slice(0, 12).sort((a, b) => PORID[a].parte - PORID[b].parte || PORID[a].bloque.localeCompare(PORID[b].bloque));
  nuevaSesion('errores', 'Repasar mis errores', elegidas, true);
}

const preguntaDe = (S, k) => PORID[S.ids[k]];
const correcta = (S, k) => LET.indexOf(preguntaDe(S, k).clave);

function responder(k, l) {
  const S = E.sesion; if (!S || S.fin) return;
  if (S.inmediata) {
    if (S.resp[k] !== null) return;
    S.resp[k] = l; registrar(S.ids[k], l === correcta(S, k));
  } else S.resp[k] = S.resp[k] === l ? null : l;
  guardar(); pintarSesion();
}
function terminar() {
  const S = E.sesion; if (!S) return;
  S.fin = Date.now();
  if (!S.inmediata) S.ids.forEach((id, k) => registrar(id, S.resp[k] === correcta(S, k)));
  const r = resumen(S);
  E.historial.unshift({ tipo: S.tipo, titulo: S.titulo, fecha: new Date().toISOString(), n: r.n, b: r.b });
  E.historial = E.historial.slice(0, 60);
  encolar(S, r); guardar(); ir('resultado');
}
function resumen(S) {
  const partes = {}, niveles = {}; let b = 0, sin = 0;
  S.ids.forEach((id, k) => {
    const q = preguntaDe(S, k), ok = S.resp[k] === correcta(S, k);
    if (S.resp[k] === null) sin++;
    if (ok) b++;
    (partes[q.parte] ??= [0, 0])[1]++; (niveles[q.nivel] ??= [0, 0])[1]++;
    if (ok) { partes[q.parte][0]++; niveles[q.nivel][0]++; }
  });
  return { n: S.ids.length, b, sin, partes, niveles, min: Math.max(1, Math.round(((S.fin || Date.now()) - S.inicio) / 60000)) };
}
// Estimación orientativa del nivel MCER: el nivel más alto en el que acierta al menos el 70 %,
// siempre que también lo logre en los niveles de abajo y tenga al menos 8 respuestas en cada uno.
function nivelEstimado(niveles) {
  let est = 'Pre A1';
  for (const nv of NIVELES) {
    const x = niveles[nv]; if (!x || x[1] < 8 || x[0] / x[1] < .7) break;
    est = nv;
  }
  return est;
}
function nivelesHistoricos() {
  const nv = {};
  for (const [id, r] of Object.entries(E.resp)) { const q = PORID[id]; if (!q) continue; const x = (nv[q.nivel] ??= [0, 0]); x[0] += r.a; x[1] += r.n; }
  return nv;
}

/* ---------------------------------------------------------------- envío al docente (Google Sheets) */
function encolar(S, r) {
  if (!CFG.hojaURL || !E.perfil || !E.perfil.enviar) return;
  const f = n => r.partes[n] ? `${r.partes[n][0]}/${r.partes[n][1]}` : '';
  E.cola.push({
    fecha: new Date().toISOString(), nombre: E.perfil.nombre, curso: E.perfil.curso, dispositivo: E.disp,
    tipo: S.titulo, preguntas: r.n, correctas: r.b, porcentaje: pct(r.b, r.n), sin_responder: r.sin, minutos: r.min,
    parte1: f(1), parte2: f(2), parte3: f(3), parte4: f(4), parte5: f(5), parte6: f(6), parte7: f(7),
    nivel_estimado: nivelEstimado(r.niveles), version_banco: BANCO.version,
  });
  E.cola = E.cola.slice(-100);
  enviarCola();
}
let enviando = false;
async function enviarCola() {
  if (enviando || !CFG.hojaURL || !E.cola.length || !navigator.onLine) return;
  enviando = true;
  try {
    while (E.cola.length) {
      await fetch(CFG.hojaURL, { method: 'POST', mode: 'no-cors', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(E.cola[0]) });
      E.cola.shift(); guardar();
    }
  } catch { /* sin señal: se reintenta al volver internet */ }
  enviando = false;
}
addEventListener('online', () => { $('#estado-red').hidden = true; enviarCola(); });
addEventListener('offline', () => { $('#estado-red').hidden = false; });

/* ---------------------------------------------------------------- vistas */
const VISTAS = {};
function ir(v) { if (location.hash !== '#' + v) location.hash = v; else pintar(); }
addEventListener('hashchange', pintar);
function pintar() {
  if (!BANCO) return;
  let v = (location.hash || '#inicio').slice(1);
  if (!E.perfil) v = 'perfil';
  if ((v === 'sesion' || v === 'resultado') && !E.sesion) v = 'inicio';
  if (v === 'leccion' && !E.leccion) v = 'ruta';
  if (v === 'practica-oral' && !E.prodSes) v = 'habla';
  if (window.antesDePintar) antesDePintar(v);
  if (!VISTAS[v]) v = 'inicio';
  $('#atras').hidden = v === 'inicio' || (v === 'perfil' && !E.perfil);
  $('#pie')?.remove();
  VISTAS[v]();
  if (v !== 'sesion') scrollTo(0, 0);
}
$('#atras').onclick = () => ir(location.hash === '#leccion' ? 'ruta' : ['#practica-oral', '#chatbot'].includes(location.hash) ? 'habla' : 'inicio');
function titulo(t) { $('#titulo').textContent = t; document.title = t === 'Saber 11 · Inglés' ? t : `${t} · Saber 11 Inglés`; }
function vista(html) { $('#vista').innerHTML = html; }
function pie(html) { const d = document.createElement('div'); d.id = 'pie'; d.className = 'pie'; d.innerHTML = `<div class="dentro">${html}</div>`; document.body.appendChild(d); return d; }
let tAviso;
function avisar(t, accion) {
  const a = $('#aviso'); a.innerHTML = esc(t) + (accion ? ` <button>${esc(accion[0])}</button>` : ''); a.hidden = false;
  if (accion) a.querySelector('button').onclick = accion[1];
  clearTimeout(tAviso); if (!accion) tAviso = setTimeout(() => a.hidden = true, 3500);
}

VISTAS.perfil = () => {
  titulo(E.perfil ? 'Mis datos' : 'Bienvenido');
  const p = E.perfil || { nombre: '', curso: '', enviar: false };
  vista(`
  <div class="tarjeta">
    <h2 style="margin-top:4px">${E.perfil ? 'Mis datos' : 'Practica Inglés para el Saber 11'}</h2>
    <p class="sub">${E.perfil ? '' : 'Las 7 partes de la prueba, con explicación de cada respuesta. Funciona sin internet después de abrirla la primera vez.'}</p>
    <label class="campo" for="nom">Nombre o apodo</label>
    <input type="text" id="nom" autocomplete="nickname" maxlength="60" value="${esc(p.nombre)}" placeholder="Ej.: Laura G.">
    <label class="campo" for="cur">Curso</label>
    <input type="text" id="cur" maxlength="12" value="${esc(p.curso)}" placeholder="Ej.: 11-2">
    ${CFG.hojaURL ? `<label class="check"><input type="checkbox" id="env" ${p.enviar ? 'checked' : ''}> Enviar mi nombre, curso y puntajes a mi docente${CFG.docente ? ' (' + esc(CFG.docente) + ')' : ''}.</label>
    <p class="nota">Es opcional. Si eres menor de edad, marca esta casilla solo si tu colegio o tu acudiente lo autorizó. No se envía nada más: ni tu ubicación, ni tus contactos, ni tus respuestas una por una.</p>`
    : '<p class="nota">Tus datos y tu progreso se quedan solo en este celular.</p>'}
    <button class="btn" id="ok">${E.perfil ? 'Guardar' : 'Empezar'}</button>
  </div>`);
  $('#ok').onclick = () => {
    const nombre = $('#nom').value.trim().replace(/\s+/g, ' '), curso = $('#cur').value.trim().toUpperCase();
    if (nombre.length < 2) return avisar('Escribe tu nombre o un apodo.');
    if (!curso) return avisar('Escribe tu curso, por ejemplo 11-2.');
    E.perfil = { nombre, curso, enviar: !!($('#env') && $('#env').checked) }; guardar();
    navigator.storage?.persist?.();
    ir('inicio');
  };
};

VISTAS.inicio = () => {
  titulo('Saber 11 · Inglés');
  const t = totales(), S = E.sesion, pend = S && !S.fin;
  const fallas = Object.entries(E.resp).filter(([id, r]) => r.u === 0 && PORID[id]).length;
  const nv = nivelesHistoricos();
  vista(`
  <div class="tarjeta saludo">
    <b>Hi, ${esc(E.perfil.nombre.split(' ')[0])}!</b> <span class="sub">· ${esc(E.perfil.curso)}</span>
    <div class="cifras">
      <div class="cifra"><b>${racha()}</b><span>días seguidos</span></div>
      <div class="cifra"><b>${t.n}</b><span>respondidas</span></div>
      <div class="cifra"><b>${t.n >= 24 ? nivelEstimado(nv) : '–'}</b><span>nivel estimado</span></div>
    </div>
  </div>
  ${pend ? `<button class="opcion-menu grande" id="seguir"><span class="em">▶</span><div><b>Continuar: ${esc(S.titulo)}</b><br><span>Vas en la ${S.resp.filter(x => x !== null).length} de ${S.ids.length}</span></div></button>` : ''}
  <div class="menu" style="margin-top:10px">
    ${RUTA ? `<button class="opcion-menu grande ruta-btn" data-ir="ruta"><span class="em">🗺️</span><div><b>Ruta de inglés A1 → C1</b><br><span>${resumenRuta()}</span></div></button>` : ''}
    ${PROD ? `<button class="opcion-menu grande" data-ir="habla"><span class="em">🎤</span><div><b>Hablar y escribir</b><br><span>Speaking y writing con corrección, exámenes orales y escritos</span></div></button>` : ''}
    <button class="opcion-menu grande" id="rapida"><span class="em">⚡</span><div><b>Práctica rápida</b><br><span>11 preguntas cortas (partes 1 a 3), con explicación al responder</span></div></button>
    <button class="opcion-menu" data-ir="simulacro"><span class="em">📝</span><b>Simulacro</b><span>Las 7 partes, unas 55 preguntas</span></button>
    <button class="opcion-menu" data-ir="partes"><span class="em">🎯</span><b>Por parte</b><span>Vocabulario, avisos, lectura…</span></button>
    <button class="opcion-menu" id="errores"><span class="em">🔁</span><b>Mis errores</b><span>${fallas ? fallas + ' por repasar' : 'Nada pendiente'}</span></button>
    <button class="opcion-menu" data-ir="progreso"><span class="em">📈</span><b>Mi progreso</b><span>Partes y nivel MCER</span></button>
    <button class="opcion-menu" data-ir="acerca"><span class="em">ℹ️</span><b>Cómo funciona</b><span>Instalar, datos y fuentes</span></button>
  </div>
  ${CFG.docente ? `<p class="nota" style="text-align:center">${esc(CFG.docente)}</p>` : ''}`);
  $('#rapida').onclick = practicaRapida;
  $('#errores').onclick = repasarErrores;
  if (pend) $('#seguir').onclick = () => ir('sesion');
  document.querySelectorAll('[data-ir]').forEach(b => b.onclick = () => ir(b.dataset.ir));
};

VISTAS.simulacro = () => {
  titulo('Simulacro');
  const filas = Object.entries(BANCO.simulacro).map(([n, c]) => `<li><div class="crece">${esc(parte(n).nombre)}</div><small>${n === '2' || n === '3' ? c : '≈' + c}</small></li>`).join('');
  vista(`
  <div class="tarjeta">
    <h2 style="margin-top:4px">Simulacro tipo Saber 11</h2>
    <p class="sub">Las 7 partes en el orden del examen. Puedes cambiar tus respuestas hasta que termines; la calificación y las explicaciones salen al final.</p>
    <ul class="lista">${filas}</ul>
    <p class="nota">El ICFES publica el peso de cada parte, no el número exacto de preguntas. Aquí se reparten según esos pesos sobre 55 preguntas. En el examen real tienes unos 2 minutos por pregunta.</p>
    <button class="btn" id="go">Empezar simulacro</button>
  </div>`);
  $('#go').onclick = () => {
    if (E.sesion && !E.sesion.fin && !E.sesion._ok) { E.sesion._ok = true; return avisar('Tienes una práctica sin terminar. Toca otra vez para dejarla y empezar el simulacro.'); }
    simulacro();
  };
};

VISTAS.partes = () => {
  titulo('Practicar por parte');
  const st = {};
  for (const [id, r] of Object.entries(E.resp)) { const q = PORID[id]; if (q) { const x = (st[q.parte] ??= [0, 0]); x[0] += r.a; x[1] += r.n; } }
  vista(`<div class="tarjeta"><ul class="lista">${Object.keys(BANCO.partes).map(n => {
    const p = parte(n), x = st[n];
    return `<li><div class="crece"><b>${esc(p.nombre)}</b><br><small>${esc(p.evalua)} · ${x ? pct(x[0], x[1]) + ' % en ' + x[1] : 'sin practicar'}</small></div><button class="btn chico" data-p="${n}">Practicar</button></li>`;
  }).join('')}</ul></div>`);
  document.querySelectorAll('[data-p]').forEach(b => b.onclick = () => porParte(+b.dataset.p));
};

/* ---------- contexto de cada pregunta: palabras, aviso, conversación o texto */
function htmlTextoConEspacios(b, S, k) {
  const actual = preguntaDe(S, k).id;
  return esc(b.texto).replace(/\{\{(\d+)\}\}/g, (_, j) => {
    const id = b.preguntas[+j], q = PORID[id], pos = S.ids.indexOf(id), num = +j + 1;
    const r = pos >= 0 ? S.resp[pos] : null;
    const ver = pos >= 0 && r !== null && (S.fin || S.inmediata);
    const palabra = r !== null && pos >= 0 ? q.opciones[r] : '';
    const cls = id === actual ? 'hueco act' : ver ? (r === LET.indexOf(q.clave) ? 'hueco ok' : 'hueco mal') : 'hueco';
    return `<span class="${cls}" data-j="${pos}">(${num}) ${palabra ? esc(palabra) : '_____'}</span>`;
  }).replace(/\n\n/g, '</p><p>');
}
function htmlContexto(S, k) {
  const q = preguntaDe(S, k), b = BLOQUE[q.bloque];
  if (q.parte === 1) return `<div class="caja"><p class="mini">${esc(b.titulo)} · Ejemplo: <i>${esc(b.ejemplo.desc)}</i> → <b>H. ${esc(b.ejemplo.palabra)}</b></p>
      <div class="palabras">${b.palabras.map((w, i) => `<span><b>${LET[i]}.</b> ${esc(w)}</span>`).join('')}</div></div>`;
  if (q.parte === 2) return `<div class="letrero">${esc(q.enunciado).replace(/\n/g, '<br>')}</div>`;
  if (q.parte === 3) return `<div class="burbuja">${esc(q.enunciado)}</div><div class="burbuja resp">…</div>`;
  if (q.parte === 4 || q.parte === 7) return `<div class="caja texto"><h4>${esc(b.titulo)}</h4><p>${htmlTextoConEspacios(b, S, k)}</p></div>`;
  return `<details class="caja texto" open><summary>${esc(b.titulo)} <span class="mini">(toca para ocultar o mostrar)</span></summary><p>${esc(b.texto).replace(/\n\n/g, '</p><p>')}</p></details>`;
}
function htmlPregunta(S, k) {
  const q = preguntaDe(S, k), marcada = S.resp[k], ver = S.fin || (S.inmediata && marcada !== null), ok = LET.indexOf(q.clave);
  const clase = l => ver ? (l === ok ? 'ok' : (l === marcada ? 'mal' : '')) : (l === marcada ? 'marcada' : '');
  const p = parte(q.parte);
  const pregunta = q.parte === 1 ? `<p class="tarea">${esc(q.enunciado)}</p>`
    : q.parte === 2 ? '<p class="tarea">Where can you see this notice?</p>'
    : q.parte === 3 ? '<p class="tarea">Choose the best answer.</p>'
    : q.parte === 4 || q.parte === 7 ? `<p class="tarea">Espacio (${BLOQUE[q.bloque].preguntas.indexOf(q.id) + 1})</p>`
    : `<p class="tarea">${esc(q.enunciado)}</p>`;
  let fb = '';
  if (ver) {
    fb = `<div class="fb ${marcada === ok ? 'ok' : 'mal'}">` +
      (marcada === null ? '<p><b>Sin responder.</b></p>' : marcada === ok ? '<p><b>¡Correcto!</b></p>' : `<p><b>Marcaste ${LET[marcada]}.</b> La correcta es la <b>${q.clave}: ${esc(q.opciones[ok])}</b>.</p>`) +
      `<p>${esc(q.explicacion)}</p></div>`;
  }
  return `<div class="meta"><span class="chip">${esc(p.nombre)}</span><span class="chip">${esc(q.nivel)}</span></div>
    <p class="nota" style="margin-top:0">${esc(p.instruccion)}</p>
    ${htmlContexto(S, k)}${pregunta}
    ${q.opciones.map((o, l) => `<button class="op ${clase(l)}" data-l="${l}" ${ver ? 'disabled' : ''}><span class="l">${LET[l]}</span><span>${esc(o)}</span></button>`).join('')}${fb}`;
}

VISTAS.sesion = () => { pintarSesion(true); };
function pintarSesion(arriba) {
  const S = E.sesion; const k = S.i, n = S.ids.length, resp = S.resp.filter(x => x !== null).length;
  titulo(S.titulo);
  vista(`<div class="contador"><span>Pregunta ${k + 1} de ${n}</span><span>${S.inmediata ? `${S.ids.reduce((b, _, j) => b + (S.resp[j] !== null && S.resp[j] === correcta(S, j)), 0)} correctas` : `${resp} respondidas`}</span></div>
    <div class="progreso"><i style="width:${pct(S.fin ? n : resp, n)}%"></i></div>
    <div class="tarjeta" id="preg">${htmlPregunta(S, k)}</div>
    ${!S.inmediata && !S.fin ? `<h3>Ir a la pregunta</h3><div class="rejilla">${S.ids.map((_, j) => `<button data-j="${j}" class="${S.resp[j] !== null ? 'resp' : ''} ${j === k ? 'act' : ''}">${j + 1}</button>`).join('')}</div>
      <button class="btn sec" id="fin">Terminar y calificar</button>` : ''}
    ${S.fin ? `<div class="rejilla">${S.ids.map((_, j) => `<button data-j="${j}" class="${S.resp[j] === correcta(S, j) ? 'ok' : 'mal'} ${j === k ? 'act' : ''}">${j + 1}</button>`).join('')}</div>` : ''}`);
  document.querySelectorAll('#preg [data-l]').forEach(b => b.onclick = () => responder(k, +b.dataset.l));
  document.querySelectorAll('[data-j]').forEach(b => b.onclick = () => { const j = +b.dataset.j; if (j < 0 || (S.inmediata && !S.fin && j > k)) return; S.i = j; guardar(); pintarSesion(true); });
  const fin = $('#fin'); if (fin) fin.onclick = () => confirmarFin();
  $('#pie')?.remove();
  const ultima = k === n - 1, contestada = S.resp[k] !== null;
  let der;
  if (S.fin) der = `<button class="btn" id="sig">${ultima ? 'Ver resultado' : 'Siguiente ›'}</button>`;
  else if (S.inmediata) der = !contestada ? `<button class="btn" disabled>Elige una opción</button>` : `<button class="btn" id="sig">${ultima ? 'Ver resultado' : 'Siguiente ›'}</button>`;
  else der = `<button class="btn" id="sig">${ultima ? 'Terminar' : 'Siguiente ›'}</button>`;
  const izq = !S.inmediata || S.fin ? `<button class="btn sec" id="ant" ${k === 0 ? 'disabled' : ''}>‹ Anterior</button>` : '';
  pie(izq + der);
  $('#ant') && ($('#ant').onclick = () => { S.i--; guardar(); pintarSesion(true); });
  $('#sig') && ($('#sig').onclick = () => {
    if (ultima) { if (S.fin) return ir('resultado'); return S.inmediata ? terminar() : confirmarFin(); }
    S.i++; guardar(); pintarSesion(true);
  });
  // en los textos con espacios, se lleva el espacio actual a la vista
  // en los textos con espacios, la caja del texto se desplaza sola hasta el espacio actual
  const act = $('.hueco.act'), caja = $('.caja.texto');
  if (act && caja) caja.scrollTop = Math.max(0, act.offsetTop - caja.clientHeight / 3);
  if (arriba) scrollTo(0, 0);
  else if (S.inmediata && contestada) $('.fb')?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}
function confirmarFin() {
  const S = E.sesion, faltan = S.resp.filter(x => x === null).length;
  if (!faltan) return terminar();
  $('#pie')?.remove();
  const p = pie(`<div style="flex:1"><b>Te faltan ${faltan} sin responder.</b> Cuentan como incorrectas.
    <div class="fila" style="margin-top:8px"><button class="btn sec" id="volver">Seguir</button><button class="btn" id="si">Terminar</button></div></div>`);
  $('#si').onclick = () => { p.remove(); terminar(); };
  $('#volver').onclick = () => { S.i = S.resp.indexOf(null); guardar(); pintarSesion(true); };
}
function barra(et, b, t) {
  const p = pct(b, t), c = !t ? '' : p < 50 ? 'debil' : p < 75 ? 'media' : 'fuerte';
  return `<div class="barra-h ${c}"><div class="et"><span>${esc(et)}</span><b>${t ? `${b}/${t} · ${p} %` : '–'}</b></div><div class="pista"><i style="width:${p}%"></i></div></div>`;
}
const AVISO_NIVEL = 'El nivel es una estimación orientativa con las preguntas de esta app (acertar al menos el 70 % en un nivel y en los de abajo). No es el resultado del ICFES, que usa otro modelo estadístico.';
VISTAS.resultado = () => {
  const S = E.sesion; if (!S.fin) return ir('sesion');
  titulo('Resultado'); const r = resumen(S), p = pct(r.b, r.n);
  const msg = p >= 80 ? 'Excellent! Prueba el simulacro completo.' : p >= 60 ? 'Good job. Repasa las partes en rojo.' : 'Keep going! Lee la explicación de cada error: ahí está el truco.';
  const debiles = Object.entries(r.partes).filter(([, x]) => x[0] / x[1] < .6).map(([n]) => n);
  vista(`
  <div class="tarjeta puntaje"><span class="sub">${esc(S.titulo)}</span><b>${r.b} / ${r.n}</b><span>${p} % de aciertos · ${r.min} min</span><p class="sub">${msg}</p></div>
  <div class="tarjeta"><h3 style="margin-top:0">Por parte</h3>${Object.keys(BANCO.partes).filter(n => r.partes[n]).map(n => barra(parte(n).nombre, ...r.partes[n])).join('')}
  <h3>Por nivel MCER</h3>${NIVELES.filter(n => r.niveles[n]).map(n => barra(n, ...r.niveles[n])).join('')}
  ${S.tipo === 'simulacro' ? `<p><b>Nivel estimado: ${nivelEstimado(r.niveles)}</b></p><p class="nota">${AVISO_NIVEL}</p>` : ''}</div>
  ${debiles.length ? `<div class="tarjeta"><h3 style="margin-top:0">Para repasar</h3><ul class="lista">${debiles.map(n => `<li><div class="crece">${esc(parte(n).nombre)}</div><button class="btn chico" data-p="${n}">Practicar</button></li>`).join('')}</ul></div>` : ''}
  <button class="btn" id="rev">Revisar pregunta por pregunta</button>
  <button class="btn sec" id="ini">Volver al inicio</button>
  ${CFG.hojaURL && E.perfil.enviar ? `<p class="nota" style="text-align:center">${E.cola.length ? 'El resultado se enviará a tu docente cuando haya internet.' : 'Resultado enviado a tu docente.'}</p>` : ''}
  <p class="nota" style="text-align:center">El porcentaje es de esta práctica; no equivale al puntaje oficial del ICFES.</p>`);
  $('#rev').onclick = () => { S.i = 0; guardar(); ir('sesion'); };
  $('#ini').onclick = () => ir('inicio');
  document.querySelectorAll('[data-p]').forEach(b => b.onclick = () => porParte(+b.dataset.p));
};

VISTAS.progreso = () => {
  titulo('Mi progreso');
  const st = {}; const nv = nivelesHistoricos();
  for (const [id, r] of Object.entries(E.resp)) { const q = PORID[id]; if (!q) continue; const x = (st[q.parte] ??= [0, 0]); x[0] += r.a; x[1] += r.n; }
  const t = totales();
  vista(`
  <div class="tarjeta"><div class="cifras" style="color:var(--tinta)">
    <div class="cifra" style="background:var(--azul-claro)"><b>${racha()}</b><span style="color:var(--gris)">días seguidos</span></div>
    <div class="cifra" style="background:var(--azul-claro)"><b>${E.dias.length}</b><span style="color:var(--gris)">días practicados</span></div>
    <div class="cifra" style="background:var(--azul-claro)"><b>${t.n}</b><span style="color:var(--gris)">respuestas</span></div></div></div>
  ${!t.n ? '<p class="sub">Todavía no hay datos. Haz una práctica rápida y vuelve aquí.</p>' : `
  <div class="tarjeta"><h3 style="margin-top:0">Nivel estimado: ${nivelEstimado(nv)}</h3>${NIVELES.map(n => barra(n, ...(nv[n] || [0, 0]))).join('')}<p class="nota">${AVISO_NIVEL}</p></div>
  <div class="tarjeta"><h3 style="margin-top:0">Por parte</h3>${Object.keys(BANCO.partes).map(n => barra(parte(n).nombre, ...(st[n] || [0, 0]))).join('')}</div>
  ${E.historial.length ? `<div class="tarjeta"><h3 style="margin-top:0">Últimas prácticas</h3><ul class="lista">${E.historial.slice(0, 10).map(h => `<li><div class="crece">${esc(h.titulo)}<br><small>${new Date(h.fecha).toLocaleDateString('es-CO', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })}</small></div><b>${h.b}/${h.n}</b></li>`).join('')}</ul></div>` : ''}`}
  <button class="btn sec" id="datos">Cambiar mis datos</button>`);
  $('#datos').onclick = () => ir('perfil');
};

VISTAS.acerca = () => {
  titulo('Cómo funciona');
  vista(`
  <div class="tarjeta"><h3 style="margin-top:0">Instalarla en el celular</h3>
    <p><b>Android (Chrome):</b> menú ⋮ → <i>Agregar a la pantalla principal</i> o <i>Instalar app</i>.</p>
    <p><b>iPhone (Safari):</b> botón Compartir → <i>Agregar a inicio</i>.</p>
    <p>Después de abrirla una vez con internet funciona sin datos.</p>
    <button class="btn sec" id="inst" hidden>Instalar ahora</button></div>
  <div class="tarjeta"><h3 style="margin-top:0">La prueba de Inglés del Saber 11</h3>
    <p>Tiene 7 partes y evalúa lectura, gramática y vocabulario. No evalúa escucha, habla ni escritura. Los niveles que reporta el ICFES llegan hasta B1.</p>
    <ul class="lista">${Object.entries(BANCO.partes).map(([n, p]) => `<li><div class="crece"><b>${esc(p.nombre)}</b><br><small>${esc(p.evalua)} · ${Math.round(100 * BANCO.pesos[n])} % del examen</small></div></li>`).join('')}</ul></div>
  <div class="tarjeta"><h3 style="margin-top:0">La ruta de inglés</h3>
    <p>Lecciones cortas de A1.1 a C1.2, organizadas por los subniveles del Marco Común Europeo (MCER). Cada lección mezcla emparejar palabras, ordenar oraciones, traducir, escuchar y escribir lo que oyes. Lo que fallas vuelve a salir al final. La prueba de cada subnivel se aprueba con 80 % y abre el siguiente.</p>
    <p class="nota">La voz es la del celular: no gasta datos ni envía nada. Si tu celular no tiene voz en inglés, los ejercicios de escuchar se cambian por lectura.</p></div>
  <div class="tarjeta"><h3 style="margin-top:0">De dónde salen las preguntas</h3>
    <p>${esc(BANCO.fuente)} Hay ${BANCO.preguntas.length} preguntas. Un programa revisa cada una antes de publicarla (opciones repetidas, una sola respuesta marcada, que las citas de las explicaciones estén en el texto, entre otras cosas) y el docente las revisa a mano.</p>
    <p class="nota">Banco ${esc(BANCO.version)}.</p></div>
  <div class="tarjeta"><h3 style="margin-top:0">Tus datos</h3>
    <p>${CFG.hojaURL && E.perfil.enviar ? 'Tu progreso se guarda en este celular. A tu docente le llegan tu nombre, curso y el puntaje de cada práctica.' : 'Tu progreso se guarda solo en este celular. No se envía a ninguna parte.'} Si borras los datos del navegador, se pierde el progreso.</p>
    <button class="btn sec" id="borrar">Borrar mi progreso</button></div>`);
  if (instalador) { $('#inst').hidden = false; $('#inst').onclick = () => instalador.prompt(); }
  $('#borrar').onclick = () => {
    if (!$('#borrar').dataset.ok) { $('#borrar').dataset.ok = 1; $('#borrar').textContent = 'Toca otra vez para borrar todo'; return; }
    const perfil = E.perfil, disp = E.disp; Object.assign(E, estadoBase(), { perfil, disp }); guardar(); avisar('Progreso borrado.'); ir('inicio');
  };
};

/* ---------------------------------------------------------------- sin internet */
let instalador = null;
addEventListener('beforeinstallprompt', e => { e.preventDefault(); instalador = e; });
function registrarSW() {
  if (!('serviceWorker' in navigator)) return;
  navigator.serviceWorker.register('sw.js').then(reg => {
    reg.addEventListener('updatefound', () => {
      const nuevo = reg.installing;
      nuevo?.addEventListener('statechange', () => {
        if (nuevo.state === 'installed' && navigator.serviceWorker.controller)
          avisar('Hay una versión nueva de la app.', ['Actualizar', () => nuevo.postMessage('activar')]);
      });
    });
  }).catch(() => {});
  let recargando = false;
  navigator.serviceWorker.addEventListener('controllerchange', () => { if (!recargando) { recargando = true; location.reload(); } });
}

/* ---------------------------------------------------------------- arranque */
async function iniciar() {
  $('#estado-red').hidden = navigator.onLine;
  try {
    BANCO = await fetch('banco/banco.json').then(r => r.json());
    RUTA = await fetch('banco/ruta.json').then(r => r.json()).catch(() => null);
    PROD = await fetch('banco/produccion.json').then(r => r.json()).catch(() => null);
  }
  catch (e) {
    vista('<div class="tarjeta"><b>No se pudieron cargar las preguntas.</b><p>Ábrela una vez con internet para guardarlas en el celular.</p></div>');
    return;
  }
  for (const q of BANCO.preguntas) PORID[q.id] = q;
  for (const b of BANCO.bloques) BLOQUE[b.id] = b;
  if (E.sesion && E.sesion.ids.some((_, k) => !preguntaDe(E.sesion, k))) { E.sesion = null; guardar(); }
  pintar();
  registrarSW();
  enviarCola();
}
iniciar();
