'use strict';
/* Saber 11 · Matemáticas — app de práctica (PWA).
   Las preguntas NO se escriben aquí: salen del generador auditado (banco/banco.json)
   y del banco oficial del ICFES (oficial/oficial.json). Esta app solo las muestra,
   califica y guarda el progreso en el celular. */

const CFG = window.ICFES_CONFIG || {};
const LET = 'ABCD';
const CLAVE_LS = 'saber11_mate_v1';
const CACHE_IMG = 'saber11-img-v1';
const NOMBRE_COMP = { IR: 'Interpretación y representación', FE: 'Formulación y ejecución', AR: 'Argumentación' };
const CORTO_COMP = { IR: 'Interpretación', FE: 'Formulación', AR: 'Argumentación' };
const CONTENIDOS = ['Estadística', 'Álgebra y cálculo', 'Geometría'];
const ANCHAS = new Set(['tabla_a_grafica', 'porcentaje_a_grafica']); // figuras con 4 gráficas: a todo el ancho

let BANCO = null, OFICIAL = null, PORID = {}, OFPORN = {};
const $ = (s, r = document) => r.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const pct = (b, t) => t ? Math.round(100 * b / t) : 0;
const barajar = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

/* ---------------------------------------------------------------- estado local */
function estadoBase() {
  return { perfil: null, resp: {}, oficial: {}, dias: [], historial: [], cola: [], sesion: null,
           disp: Math.random().toString(36).slice(2, 10), imgsListas: false };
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
function totales() {
  let a = 0, n = 0; for (const r of Object.values(E.resp)) { a += r.a; n += r.n; }
  for (const r of Object.values(E.oficial)) { a += r.a; n += r.n; }
  return { a, n };
}

/* ---------------------------------------------------------------- selección de preguntas */
// Primero las que nunca ha visto, luego las que falló, luego las que acertó hace más tiempo.
function prioridad(q) {
  const r = E.resp[q.id];
  if (!r) return Math.random();
  if (r.u === 0) return 1 + Math.random();
  const dias = r.f ? (Date.now() - Date.parse(r.f)) / 864e5 : 30;
  return 2 + 1 / (1 + dias) + Math.random() * 0.5; // acertada hace poco: más atrás en la fila
}
function cupos(n, pesos) {
  const cs = Object.keys(pesos), base = {}; let usados = 0;
  for (const c of cs) { base[c] = Math.floor(n * pesos[c]); usados += base[c]; }
  cs.sort((x, y) => (n * pesos[y] - base[y]) - (n * pesos[x] - base[x]));
  for (let i = 0; i < n - usados; i++) base[cs[i % cs.length]]++;
  return base;
}
function tomar(pool, n, usadas) {
  const orden = pool.map(q => [prioridad(q), q]).sort((a, b) => a[0] - b[0]).map(x => x[1]);
  const tope = Math.max(1, Math.ceil(n / Math.max(1, new Set(pool.map(q => q.plantilla)).size)));
  const elegidas = [];
  for (let pasada = 0; pasada < 3 && elegidas.length < n; pasada++) {
    for (const q of orden) {
      if (elegidas.length >= n) break;
      if (elegidas.includes(q) || usadas.has(q.id)) continue;
      const k = elegidas.filter(e => e.plantilla === q.plantilla).length;
      if (k < tope + pasada) elegidas.push(q);
    }
  }
  elegidas.forEach(q => usadas.add(q.id));
  return elegidas;
}
function elegir(pool, n, conPesos) {
  const usadas = new Set();
  if (!conPesos) return barajar(tomar(pool, n, usadas));
  const c = cupos(n, BANCO.pesos || { IR: .34, FE: .43, AR: .23 });
  let out = [];
  for (const comp of Object.keys(c)) out = out.concat(tomar(pool.filter(q => q.comp === comp), c[comp], usadas));
  if (out.length < n) out = out.concat(tomar(pool, n - out.length, usadas));
  return barajar(out);
}

/* ---------------------------------------------------------------- puntos, niveles y logros */
// Recompensas por esfuerzo y por acierto, nunca castigos: perder la racha no quita nada.
const NIVELES = [
  ['🌱', 'Semilla'], ['✏️', 'Aprendiz'], ['🧮', 'Calculador'], ['📐', 'Geómetra'], ['📊', 'Analista'],
  ['🧠', 'Estratega'], ['🚀', 'Imparable'], ['💎', 'Experto'], ['🏆', 'Leyenda ICFES'], ['👑', 'Genio 500'],
];
const xpNivel = n => 50 * n * (n + 1); // XP acumulado para llegar al nivel n+1 (0, 100, 300, 600, ...)
function nivel(xp = E.xp || 0) {
  let n = 0; while (n < NIVELES.length - 1 && xp >= xpNivel(n + 1)) n++;
  const desde = xpNivel(n), hasta = xpNivel(n + 1);
  return { n, em: NIVELES[n][0], nombre: NIVELES[n][1], desde, hasta, avance: Math.min(100, Math.round(100 * (xp - desde) / (hasta - desde))) };
}
const LOGROS = [
  { id: 'primera', em: '🎯', t: 'Primer paso', d: 'Terminaste tu primera práctica', ok: () => E.historial.length >= 1 },
  { id: 'r3', em: '🔥', t: 'En llamas', d: '3 días seguidos', ok: () => racha() >= 3 },
  { id: 'r7', em: '⚡', t: 'Semana perfecta', d: '7 días seguidos', ok: () => racha() >= 7 },
  { id: 'r30', em: '🌋', t: 'Volcán', d: '30 días seguidos', ok: () => racha() >= 30 },
  { id: 'c50', em: '💪', t: 'Calentando', d: '50 preguntas respondidas', ok: () => totales().n >= 50 },
  { id: 'c200', em: '🏋️', t: 'Atleta mental', d: '200 preguntas respondidas', ok: () => totales().n >= 200 },
  { id: 'c500', em: '🦾', t: 'Máquina', d: '500 preguntas respondidas', ok: () => totales().n >= 500 },
  { id: 'perfecta', em: '💯', t: 'Perfecta', d: 'Todas bien en una práctica', ok: () => E.historial.some(h => h.n >= 10 && h.b === h.n) },
  { id: 'veinte', em: '🧗', t: 'Va con todo', d: 'Terminaste una práctica de 20', ok: () => E.historial.some(h => h.n >= 20) },
  { id: 'oficial', em: '🏛️', t: 'Como en el examen', d: 'Practicaste con preguntas oficiales', ok: () => Object.keys(E.oficial).length >= 10 },
  { id: 'veloz', em: '⏱️', t: 'Contrarreloj', d: '10 bien en menos de 15 min', ok: () => E.historial.some(h => h.b >= 10 && h.min && h.min < 15) },
  { id: 'nivel5', em: '🚀', t: 'Despegue', d: 'Llegaste al nivel 5', ok: () => nivel().n >= 4 },
];
function revisarLogros() {
  E.logros = E.logros || [];
  const nuevos = LOGROS.filter(l => !E.logros.includes(l.id) && l.ok());
  nuevos.forEach(l => E.logros.push(l.id));
  return nuevos.map(l => l.id);
}

/* ---------------------------------------------------------------- sesiones */
// Reglas del docente: máximo 20 preguntas por sesión (10, 15 o 20), 2,5 minutos por pregunta,
// respuestas y procedimiento solo al final, y nunca una pregunta que el estudiante ya vio.
const TAMANOS = [10, 15, 20];
const SEG_POR_PREGUNTA = 150;
let filtro = { campo: null, valor: null, et: 'Todas las preguntas' };
function irNueva(campo, valor) {
  const et = !campo ? 'Todas las preguntas' : campo === 'oficial' ? 'Preguntas oficiales ICFES' : campo === 'comp' ? NOMBRE_COMP[valor] : valor;
  filtro = { campo, valor, et }; ir('nueva');
}
function disponibles(f = filtro) {
  if (f.campo === 'oficial') return OFICIAL.preguntas.filter(q => !E.oficial[q.n]);
  return BANCO.preguntas.filter(q => !E.resp[q.id] && (!f.campo || q[f.campo] === f.valor));
}
function empezar(n) {
  const pool = disponibles();
  if (!pool.length) return avisar('Ya viste todas las preguntas de esta parte. Cada lunes llegan nuevas.');
  n = Math.min(n, pool.length);
  const ids = filtro.campo === 'oficial' ? barajar(pool).slice(0, n).map(q => String(q.n))
                                         : elegir(pool, n, !filtro.campo).map(q => q.id);
  E.sesion = { tipo: filtro.campo === 'oficial' ? 'oficial' : 'practica', titulo: `${filtro.et} · ${ids.length} preguntas`,
               ids, resp: ids.map(() => null), i: 0, inmediata: false, inicio: Date.now(),
               limite: ids.length * SEG_POR_PREGUNTA * 1000, fin: null };
  guardar(); ir('sesion');
}
const esOficial = S => S.tipo === 'oficial';
const preguntaDe = (S, k) => esOficial(S) ? OFPORN[S.ids[k]] : PORID[S.ids[k]];
const correcta = (S, k) => preguntaDe(S, k).clave;

function responder(k, letra) {
  const S = E.sesion; if (!S || S.fin) return;
  if (S.inmediata) {
    if (S.resp[k] !== null) return;
    S.resp[k] = letra;
    const ok = letra === correcta(S, k);
    if (esOficial(S)) { const r = E.oficial[S.ids[k]] || { a: 0, n: 0 }; r.n++; if (ok) r.a++; r.u = ok ? 1 : 0; r.f = hoy(); E.oficial[S.ids[k]] = r; marcarDia(); }
    else registrar(S.ids[k], ok);
  } else S.resp[k] = S.resp[k] === letra ? null : letra;
  guardar(); pintarSesion();
}
function terminar() {
  const S = E.sesion; if (!S) return;
  S.fin = S.limite ? Math.min(Date.now(), S.inicio + S.limite) : Date.now();
  if (!S.inmediata) S.ids.forEach((id, k) => {
    const ok = S.resp[k] === correcta(S, k);
    if (esOficial(S)) { const r = E.oficial[id] || { a: 0, n: 0 }; r.n++; if (ok) r.a++; r.u = ok ? 1 : 0; r.f = hoy(); E.oficial[id] = r; marcarDia(); }
    else registrar(id, ok);
  });
  const r = resumen(S);
  E.historial.unshift({ tipo: S.tipo, titulo: S.titulo, fecha: new Date().toISOString(), n: r.n, b: r.b, comp: r.comp, min: r.min });
  const nivelAntes = nivel().n;
  S.xp = r.b * 10 + (r.n - r.b - r.sin) * 2 + 20 + (r.b === r.n ? 30 : 0); // acertar, intentar, terminar, perfecta
  E.xp = (E.xp || 0) + S.xp;
  S.subio = nivel().n > nivelAntes;
  S.nuevos = revisarLogros();
  E.historial = E.historial.slice(0, 60);
  encolar(S, r); guardar(); ir('resultado');
}
function resumen(S) {
  const comp = {}, cont = {}, temasMal = {}; let b = 0, sin = 0;
  S.ids.forEach((id, k) => {
    const q = preguntaDe(S, k), ok = S.resp[k] === q.clave;
    if (S.resp[k] === null) sin++;
    if (ok) b++;
    if (esOficial(S)) return;
    (comp[q.comp] ??= [0, 0])[1]++; (cont[q.contenido] ??= [0, 0])[1]++;
    if (ok) { comp[q.comp][0]++; cont[q.contenido][0]++; } else temasMal[q.tema] = (temasMal[q.tema] || 0) + 1;
  });
  return { n: S.ids.length, b, sin, comp, cont, temasMal, min: Math.max(1, Math.round(((S.fin || Date.now()) - S.inicio) / 60000)) };
}

/* ---------------------------------------------------------------- envío al docente (Google Sheets) */
function encolar(S, r) {
  if (!CFG.hojaURL || !E.perfil) return;
  const f = c => r.comp[c] ? `${r.comp[c][0]}/${r.comp[c][1]}` : '';
  const g = c => r.cont[c] ? `${r.cont[c][0]}/${r.cont[c][1]}` : '';
  E.cola.push({
    fecha: new Date().toISOString(), nombre: E.perfil.nombre, curso: E.perfil.curso, dispositivo: E.disp,
    tipo: S.titulo, preguntas: r.n, correctas: r.b, porcentaje: pct(r.b, r.n), sin_responder: r.sin, minutos: r.min,
    interpretacion: f('IR'), formulacion: f('FE'), argumentacion: f('AR'),
    estadistica: g('Estadística'), algebra: g('Álgebra y cálculo'), geometria: g('Geometría'),
    temas_fallados: Object.entries(r.temasMal).sort((a, b) => b[1] - a[1]).map(([t, k]) => `${t} (${k})`).join('; '),
    version_banco: BANCO.version,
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
      // text/plain evita la consulta previa (CORS) que Apps Script no responde; la respuesta es opaca.
      await fetch(CFG.hojaURL, { method: 'POST', mode: 'no-cors', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(E.cola[0]) });
      E.cola.shift(); guardar();
    }
    const n = $('#envio'); if (n) n.textContent = 'Resultado enviado a tu docente.';
  } catch { const n = $('#envio'); if (n) n.textContent = 'Sin internet: tu resultado se enviará a tu docente cuando vuelva la señal.'; }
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
  if (!VISTAS[v]) v = 'inicio';
  $('#atras').hidden = v === 'inicio' || (v === 'perfil' && !E.perfil);
  $('#pie')?.remove(); clearInterval(reloj);
  VISTAS[v]();
  if (v !== 'sesion') scrollTo(0, 0);
}
$('#atras').onclick = () => ir(location.hash === '#revision' ? 'resultado' : 'inicio');
function titulo(t) { $('#titulo').textContent = t; document.title = t === 'Saber 11 · Matemáticas' ? t : `${t} · Saber 11`; }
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
  const p = E.perfil || { nombre: '', curso: '' };
  vista(`
  <div class="tarjeta">
    <h2 style="margin-top:4px">${E.perfil ? 'Mis datos' : 'Practica Matemáticas para el Saber 11'}</h2>
    <p class="sub">${E.perfil ? '' : 'Preguntas tipo ICFES con explicación de cada opción. Funciona sin internet después de abrirla la primera vez.'}</p>
    <label class="campo" for="nom">Nombre y apellido</label>
    <input type="text" id="nom" autocomplete="name" maxlength="60" value="${esc(p.nombre)}" placeholder="Ej.: Laura Gómez">
    <label class="campo" for="cur">Curso</label>
    <input type="text" id="cur" maxlength="12" value="${esc(p.curso)}" placeholder="Ej.: 11-2">
    <p class="nota">${CFG.hojaURL ? `Tu nombre, curso y el puntaje de cada práctica le llegan a tu docente${CFG.docente ? ' (' + esc(CFG.docente) + ')' : ''}. Nada más sale del celular.` : 'Tus datos y tu progreso se quedan solo en este celular.'}</p>
    <button class="btn" id="ok">${E.perfil ? 'Guardar' : 'Empezar'}</button>
  </div>`);
  $('#ok').onclick = () => {
    const nombre = $('#nom').value.trim().replace(/\s+/g, ' '), curso = $('#cur').value.trim().toUpperCase();
    if (nombre.length < 3) return avisar('Escribe tu nombre completo.');
    if (!curso) return avisar('Escribe tu curso, por ejemplo 11-2.');
    E.perfil = { nombre, curso }; guardar();
    navigator.storage?.persist?.(); // pide que el navegador no borre el progreso
    ir('inicio');
  };
};

VISTAS.inicio = () => {
  titulo('Saber 11 · Matemáticas');
  const t = totales(), S = E.sesion, pend = S && !S.fin, nv = nivel();
  const total = BANCO.preguntas.length + OFICIAL.preguntas.length;
  const sinVer = BANCO.preguntas.filter(q => !E.resp[q.id]).length + OFICIAL.preguntas.filter(q => !E.oficial[q.n]).length;
  vista(`
  <section class="hero">
    <p class="hola">Hola, ${esc(E.perfil.nombre.split(' ')[0])} 👋</p>
    <span class="curso">${esc(E.perfil.curso)}${CFG.docente ? ' · ' + esc(CFG.docente) : ''}</span>
    <div class="nivel"><div class="insig">${nv.em}</div><div style="flex:1"><b>Nivel ${nv.n + 1} · ${nv.nombre}</b>
      <div class="xp"><i style="width:${nv.avance}%"></i></div><small>${E.xp || 0} XP · faltan ${Math.max(0, nv.hasta - (E.xp || 0))} para subir</small></div></div>
    <div class="cifras">
      <div class="cifra"><b>${racha()}🔥</b><span>días seguidos</span></div>
      <div class="cifra"><b>${t.n}</b><span>respondidas</span></div>
      <div class="cifra"><b>${t.n ? pct(t.a, t.n) + '%' : '–'}</b><span>aciertos</span></div>
    </div>
  </section>
  <div class="banco"><span class="grande">${total.toLocaleString('es-CO')}</span><p><b>preguntas en tu banco</b> (${BANCO.preguntas.length.toLocaleString('es-CO')} de práctica + ${OFICIAL.preguntas.length} oficiales).<br>Te quedan <b>${sinVer.toLocaleString('es-CO')}</b> sin ver. Cada lunes llegan nuevas.</p></div>
  ${pend ? `<button class="cta" id="seguir"><span class="em">▶️</span><div><b>Continuar</b><span>${S.resp.filter(x => x !== null).length} de ${S.ids.length} respondidas · te quedan ${Math.max(0, Math.ceil(restante(S) / 60000))} min</span></div><span class="flecha">›</span></button>`
         : `<button class="cta" id="practicar"><span class="em">🚀</span><div><b>Practicar ahora</b><span>10, 15 o 20 preguntas nuevas · 2,5 min c/u</span></div><span class="flecha">›</span></button>`}
  <div class="menu">
    <button class="opcion-menu c1" data-ir="temas"><span class="em">🎯</span><b>Por tema</b><span>Estadística, álgebra, geometría</span></button>
    <button class="opcion-menu c2" id="ofi"><span class="em">🏛️</span><b>Oficiales ICFES</b><span>${OFICIAL.preguntas.length} reales, con procedimiento</span></button>
    <button class="opcion-menu c3" data-ir="progreso"><span class="em">📈</span><b>Mi progreso</b><span>Dónde fallas más</span></button>
    <button class="opcion-menu c4" data-ir="logros"><span class="em">🏅</span><b>Logros</b><span>${(E.logros || []).length} de ${LOGROS.length} desbloqueados</span></button>
    ${pend ? `<button class="opcion-menu c5 grande" id="practicar"><span class="em">📝</span><div><b>Empezar otra práctica</b><br><span>La que tienes sin terminar se pierde</span></div></button>` : ''}
    <button class="opcion-menu c5 grande" data-ir="acerca"><span class="em">ℹ️</span><div><b>Cómo funciona</b><br><span>Instalarla, tus datos y de dónde salen las preguntas</span></div></button>
  </div>
  <p class="descarga" id="descarga"></p>`);
  $('#practicar').onclick = () => irNueva(null);
  $('#ofi').onclick = () => irNueva('oficial');
  if (pend) $('#seguir').onclick = () => ir('sesion');
  document.querySelectorAll('[data-ir]').forEach(b => b.onclick = () => ir(b.dataset.ir));
  pintarDescarga();
};

VISTAS.logros = () => {
  titulo('Logros');
  const nv = nivel(), tengo = E.logros || [];
  vista(`
  <section class="hero"><div class="nivel" style="margin-top:0"><div class="insig">${nv.em}</div><div style="flex:1"><b>Nivel ${nv.n + 1} · ${nv.nombre}</b>
    <div class="xp"><i style="width:${nv.avance}%"></i></div><small>${E.xp || 0} XP</small></div></div></section>
  <h2>Insignias</h2>
  <div class="logros">${LOGROS.map(l => `<div class="logro ${tengo.includes(l.id) ? 'si' : ''}"><span class="em">${l.em}</span><b>${esc(l.t)}</b><small>${esc(l.d)}</small></div>`).join('')}</div>
  <h2>Niveles</h2>
  <div class="tarjeta"><ul class="lista">${NIVELES.map(([em, nom], k) => `<li><span style="font-size:1.4rem">${em}</span><div class="crece"><b>Nivel ${k + 1} · ${nom}</b><br><small>${xpNivel(k)} XP</small></div>${k <= nv.n ? '✅' : ''}</li>`).join('')}</ul></div>
  <p class="nota">Ganas 10 XP por respuesta correcta, 2 por intentarlo, 20 por terminar y 30 extra si te salen todas bien.</p>`);
};

VISTAS.nueva = () => {
  titulo('Nueva práctica');
  const S = E.sesion, pend = S && !S.fin, quedan = disponibles().length;
  vista(`
  <div class="tarjeta">
    <h2 style="margin-top:4px">${esc(filtro.et)}</h2>
    <p class="sub">${quedan ? `Tienes <b>${quedan}</b> preguntas que nunca has visto aquí.` : 'Ya viste todas las preguntas de esta parte. Cada lunes llegan nuevas.'}</p>
    <p><b>¿Cuántas preguntas quieres responder?</b></p>
    <div class="tamanos">${TAMANOS.map(n => `<button class="tamano" data-n="${n}" ${quedan ? '' : 'disabled'}><b>${n}</b><div><strong>${n} preguntas</strong><br><span>⏱️ ${String(n * SEG_POR_PREGUNTA / 60).replace('.', ',')} minutos · hasta ${n * 10 + 20 + 30} XP</span></div></button>`).join('')}</div>
    <p class="nota">Tienes 2,5 minutos por pregunta. El tiempo corre aunque cierres la app y, si se acaba, la práctica se califica sola. Puedes cambiar tus respuestas hasta terminar; las respuestas correctas y el procedimiento se ven al final.</p>
    ${pend ? '<p class="nota"><b>Ojo:</b> tienes una práctica sin terminar. Si empiezas otra, esa se pierde.</p>' : ''}
  </div>`);
  document.querySelectorAll('[data-n]').forEach(b => b.onclick = () => empezar(+b.dataset.n));
};

VISTAS.temas = () => {
  titulo('Practicar por tema');
  const temas = {};
  for (const q of BANCO.preguntas) (temas[q.tema] ??= { n: 0, cont: q.contenido, a: 0, t: 0 }).n++;
  for (const [id, r] of Object.entries(E.resp)) { const q = PORID[id]; if (q) { temas[q.tema].a += r.a; temas[q.tema].t += r.n; } }
  const fila = (campo, v, et, extra = '') => `<li><div class="crece"><b>${esc(et)}</b>${extra}</div><button class="btn chico" data-c="${campo}" data-v="${esc(v)}">Practicar</button></li>`;
  vista(`
  <h2>Por componente</h2>
  <div class="tarjeta"><ul class="lista">${CONTENIDOS.map(c => fila('contenido', c, c)).join('')}</ul></div>
  <h2>Por competencia</h2>
  <div class="tarjeta"><ul class="lista">${Object.keys(NOMBRE_COMP).map(c => fila('comp', c, NOMBRE_COMP[c])).join('')}</ul></div>
  <h2>Por tema</h2>
  ${CONTENIDOS.map(c => `<h3>${c}</h3><div class="tarjeta"><ul class="lista">${Object.entries(temas).filter(([, x]) => x.cont === c).sort((a, b) => a[0].localeCompare(b[0], 'es'))
    .map(([t, x]) => fila('tema', t, t, `<br><small>${x.t ? pct(x.a, x.t) + ' % de aciertos en ' + x.t : 'Sin practicar'}</small>`)).join('')}</ul></div>`).join('')}`);
  document.querySelectorAll('[data-c]').forEach(b => b.onclick = () => irNueva(b.dataset.c, b.dataset.v));
};

function htmlPregunta(S, k) {
  const q = preguntaDe(S, k), marcada = S.resp[k], ver = S.fin || (S.inmediata && marcada !== null);
  const clase = l => ver ? (l === q.clave ? 'ok' : (l === marcada ? 'mal' : '')) : (l === marcada ? 'marcada' : '');
  if (esOficial(S)) {
    const imgs = [...(q.contexto || []), ...q.imgs].map(i => `<img class="fig" src="oficial/${i.src}" width="${i.w}" height="${i.h}" alt="Pregunta oficial ${q.n}">`).join('');
    return `<div class="meta"><span class="chip">ICFES ${esc(q.fuente)} · pregunta ${q.num_original}</span></div>${imgs}
      <p class="tarea">Elige tu respuesta:</p>
      <div class="letras">${[0, 1, 2, 3].map(l => `<button class="op ${clase(l)}" data-l="${l}" ${ver ? 'disabled' : ''}>${LET[l]}</button>`).join('')}</div>
      ${ver ? `<div class="fb ${marcada === q.clave ? 'ok' : 'mal'}"><p><b>${marcada === q.clave ? '¡Correcto!' : marcada === null ? 'Sin responder.' : 'Incorrecto.'}</b> La respuesta correcta es la <b>${LET[q.clave]}</b>.</p>${q.explicacion ? `<p><b>Procedimiento:</b> ${esc(q.explicacion)}</p>` : ''}</div>` : ''}`;
  }
  const tabla = q.tabla ? `<div class="tw"><table>${q.tabla.map((f, i) => '<tr>' + f.map(c => i ? `<td>${esc(c)}</td>` : `<th>${esc(c)}</th>`).join('') + '</tr>').join('')}</table></div>` : '';
  const fig = q.figura ? `<img class="fig ${ANCHAS.has(q.plantilla) ? '' : 'limite'}" src="banco/${q.figura.src}" width="${q.figura.w}" height="${q.figura.h}" alt="Figura de la pregunta">` : '';
  let fb = '';
  if (ver) {
    const ok = marcada === q.clave;
    fb = `<div class="fb ${ok ? 'ok' : 'mal'}">` +
      (marcada === null ? '<p><b>Sin responder.</b></p>' : ok ? '' : `<p><b>Marcaste ${LET[marcada]}:</b> ${esc(q.justificaciones[marcada])}</p>`) +
      `<p><b>${ok ? '¡Correcto! ' : 'Respuesta correcta: ' + LET[q.clave] + '. '}</b>${esc(q.justificaciones[q.clave].replace(/^Correcta\.\s*/, ''))}</p></div>`;
  }
  return `<div class="meta"><span class="chip">${esc(CORTO_COMP[q.comp])}</span><span class="chip">${esc(q.contenido)}</span><span class="chip">${esc(q.tema)}</span></div>
    <p class="enun">${esc(q.enunciado)}</p>${tabla}${fig}<p class="tarea">${esc(q.pregunta)}</p>
    ${q.opciones.map((o, l) => `<button class="op ${clase(l)}" data-l="${l}" ${ver ? 'disabled' : ''}><span class="l">${LET[l]}</span><span>${esc(o)}</span></button>`).join('')}${fb}`;
}

VISTAS.sesion = () => { pintarSesion(true); };
function pintarSesion(arriba) {
  const S = E.sesion; const k = S.i, n = S.ids.length, resp = S.resp.filter(x => x !== null).length;
  titulo(S.titulo);
  const resueltas = S.inmediata ? resp : (S.fin ? n : resp);
  vista(`<div class="contador"><span>Pregunta ${k + 1} de ${n} · ${resp} respondidas</span>${S.fin ? '' : '<b id="reloj" class="reloj"></b>'}</div>
    <div class="progreso"><i style="width:${pct(resueltas, n)}%"></i></div>
    <div class="tarjeta" id="preg">${htmlPregunta(S, k)}</div>
    ${!S.inmediata && !S.fin ? `<h3>Ir a la pregunta</h3><div class="rejilla">${S.ids.map((_, j) => `<button data-j="${j}" class="${S.resp[j] !== null ? 'resp' : ''} ${j === k ? 'act' : ''}">${j + 1}</button>`).join('')}</div>
      <button class="btn sec" id="fin">Terminar y calificar</button>` : ''}
    ${S.fin ? `<div class="rejilla">${S.ids.map((_, j) => `<button data-j="${j}" class="${S.resp[j] === correcta(S, j) ? 'ok' : 'mal'} ${j === k ? 'act' : ''}">${j + 1}</button>`).join('')}</div>` : ''}`);
  document.querySelectorAll('#preg [data-l]').forEach(b => b.onclick = () => responder(k, +b.dataset.l));
  document.querySelectorAll('[data-j]').forEach(b => b.onclick = () => { S.i = +b.dataset.j; guardar(); pintarSesion(true); });
  const fin = $('#fin'); if (fin) fin.onclick = () => confirmarFin();
  $('#pie')?.remove();
  const ultima = k === n - 1, contestada = S.resp[k] !== null;
  let der;
  if (S.fin) der = ultima ? `<button class="btn" id="sig">Ver resultado</button>` : `<button class="btn" id="sig">Siguiente ›</button>`;
  else if (S.inmediata) der = !contestada ? `<button class="btn" disabled>Elige una opción</button>` : ultima ? `<button class="btn" id="sig">Ver resultado</button>` : `<button class="btn" id="sig">Siguiente ›</button>`;
  else der = ultima ? `<button class="btn" id="sig">Terminar</button>` : `<button class="btn" id="sig">Siguiente ›</button>`;
  const izq = !S.inmediata || S.fin ? `<button class="btn sec" id="ant" ${k === 0 ? 'disabled' : ''}>‹ Anterior</button>` : '';
  pie(izq + der);
  $('#ant') && ($('#ant').onclick = () => { S.i--; guardar(); pintarSesion(true); });
  $('#sig') && ($('#sig').onclick = () => {
    if (ultima) { if (S.fin) return ir('resultado'); return S.inmediata ? terminar() : confirmarFin(); }
    S.i++; guardar(); pintarSesion(true);
  });
  arrancarReloj();
  if (arriba) scrollTo(0, 0);
  else if (S.inmediata && contestada) $('.fb')?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}
let reloj = null;
const restante = S => S.inicio + S.limite - Date.now();
function vencida(S) { return S && !S.fin && S.limite && restante(S) <= 0; }
function arrancarReloj() {
  clearInterval(reloj);
  const S = E.sesion; if (!S || S.fin || !S.limite) return;
  const tic = () => {
    const el = $('#reloj'), ms = restante(S);
    if (ms <= 0) { clearInterval(reloj); avisar('Se acabó el tiempo. Tu práctica se calificó con lo que alcanzaste a responder.'); return terminar(); }
    if (!el) return clearInterval(reloj);
    const t = Math.ceil(ms / 1000);
    el.textContent = '⏱ ' + Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0');
    el.classList.toggle('poco', ms < 60000);
  };
  tic(); reloj = setInterval(tic, 1000);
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
VISTAS.resultado = () => {
  const S = E.sesion; if (!S.fin) return ir('sesion');
  titulo('Resultado'); const r = resumen(S);
  const msg = pct(r.b, r.n) >= 80 ? 'Excelente. Prueba con 20 preguntas o con un tema difícil.' : pct(r.b, r.n) >= 60 ? 'Vas bien. Repasa los temas en rojo.' : 'Hay que reforzar. Mira la explicación de cada error: ahí está el truco.';
  const temas = Object.entries(r.temasMal).sort((a, b) => b[1] - a[1]);
  vista(`
  <div class="tarjeta puntaje"><span class="sub">${esc(S.titulo)}</span>
    <div class="anillo" id="anillo"><div><b>${r.b}/${r.n}</b><span>${pct(r.b, r.n)} %</span></div></div>
    <span class="nota">${r.min} min</span><br>${S.xp ? `<span class="ganado">+${S.xp} XP</span>` : ''}
    <p class="sub">${msg}</p>
    ${S.subio ? `<div class="nuevo-logro"><span class="em">${nivel().em}</span><div><b>¡Subiste al nivel ${nivel().n + 1}!</b><br><small>${nivel().nombre}</small></div></div>` : ''}
    ${(S.nuevos || []).map(id => LOGROS.find(l => l.id === id)).filter(Boolean).map(l => `<div class="nuevo-logro"><span class="em">${l.em}</span><div style="text-align:left"><b>Nueva insignia: ${esc(l.t)}</b><br><small>${esc(l.d)}</small></div></div>`).join('')}
  </div>
  ${esOficial(S) ? '' : `<div class="tarjeta"><h3 style="margin-top:0">Por competencia</h3>${Object.keys(NOMBRE_COMP).filter(c => r.comp[c]).map(c => barra(NOMBRE_COMP[c], ...r.comp[c])).join('')}
  <h3>Por componente</h3>${CONTENIDOS.filter(c => r.cont[c]).map(c => barra(c, ...r.cont[c])).join('')}</div>`}
  ${temas.length ? `<div class="tarjeta"><h3 style="margin-top:0">Temas para repasar</h3>${temas.length > 8 ? `<p class="sub">Los 8 con más errores de ${temas.length}.</p>` : ''}<ul class="lista">${temas.slice(0, 8).map(([t, k]) => `<li><div class="crece">${esc(t)}<br><small>${k} ${k > 1 ? 'errores' : 'error'}</small></div><button class="btn chico" data-t="${esc(t)}">Practicar</button></li>`).join('')}</ul></div>` : ''}
  <button class="btn" id="rev">Revisar pregunta por pregunta</button>
  <button class="btn sec" id="ini">Volver al inicio</button>
  ${CFG.hojaURL ? `<p class="nota" id="envio" style="text-align:center">${E.cola.length ? 'Enviando tu resultado a tu docente…' : 'Resultado enviado a tu docente.'}</p>` : ''}
  <p class="nota" style="text-align:center">El porcentaje es de esta práctica; no equivale al puntaje oficial del ICFES, que se calcula con otro modelo.</p>`);
  $('#rev').onclick = () => { S.i = 0; guardar(); ir('sesion'); };
  requestAnimationFrame(() => animarAnillo(pct(r.b, r.n)));
  if (!S.celebrado && (pct(r.b, r.n) >= 70 || S.subio || (S.nuevos || []).length)) { S.celebrado = true; guardar(); confeti(); }
  $('#ini').onclick = () => ir('inicio');
  document.querySelectorAll('[data-t]').forEach(b => b.onclick = () => irNueva('tema', b.dataset.t));
};

VISTAS.progreso = () => {
  titulo('Mi progreso');
  const comp = {}, cont = {}, tema = {};
  for (const [id, r] of Object.entries(E.resp)) {
    const q = PORID[id]; if (!q) continue;
    for (const [m, k] of [[comp, q.comp], [cont, q.contenido], [tema, q.tema]]) { const x = (m[k] ??= [0, 0]); x[0] += r.a; x[1] += r.n; }
  }
  const temas = Object.entries(tema).filter(([, x]) => x[1] >= 2).sort((a, b) => a[1][0] / a[1][1] - b[1][0] / b[1][1]);
  const t = totales();
  vista(`
  <div class="tarjeta"><div class="cifras" style="color:var(--tinta)">
    <div class="cifra" style="background:var(--azul-claro)"><b>${racha()}</b><span style="color:var(--gris)">días seguidos</span></div>
    <div class="cifra" style="background:var(--azul-claro)"><b>${E.dias.length}</b><span style="color:var(--gris)">días practicados</span></div>
    <div class="cifra" style="background:var(--azul-claro)"><b>${t.n}</b><span style="color:var(--gris)">respuestas</span></div></div></div>
  ${!t.n ? '<p class="sub">Todavía no hay datos. Haz una práctica rápida y vuelve aquí.</p>' : `
  <div class="tarjeta"><h3 style="margin-top:0">Por competencia</h3>${Object.keys(NOMBRE_COMP).map(c => barra(NOMBRE_COMP[c], ...(comp[c] || [0, 0]))).join('')}
  <h3>Por componente</h3>${CONTENIDOS.map(c => barra(c, ...(cont[c] || [0, 0]))).join('')}</div>
  ${temas.length ? `<div class="tarjeta"><h3 style="margin-top:0">Tus temas más débiles</h3><ul class="lista">${temas.slice(0, 6).map(([k, x]) => `<li><div class="crece">${esc(k)}<br><small>${x[0]}/${x[1]} · ${pct(x[0], x[1])} %</small></div><button class="btn chico" data-t="${esc(k)}">Practicar</button></li>`).join('')}</ul></div>` : ''}
  ${E.historial.length ? `<div class="tarjeta"><h3 style="margin-top:0">Últimas prácticas</h3><ul class="lista">${E.historial.slice(0, 10).map(h => `<li><div class="crece">${esc(h.titulo)}<br><small>${new Date(h.fecha).toLocaleDateString('es-CO', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })}</small></div><b>${h.b}/${h.n}</b></li>`).join('')}</ul></div>` : ''}`}
  <button class="btn sec" id="datos">Cambiar mi nombre o curso</button>`);
  document.querySelectorAll('[data-t]').forEach(b => b.onclick = () => irNueva('tema', b.dataset.t));
  $('#datos').onclick = () => ir('perfil');
};

VISTAS.acerca = () => {
  titulo('Cómo funciona');
  vista(`
  <div class="tarjeta"><h3 style="margin-top:0">Instalarla en el celular</h3>
    <p><b>Android (Chrome):</b> menú ⋮ → <i>Agregar a la pantalla principal</i> o <i>Instalar app</i>.</p>
    <p><b>iPhone (Safari):</b> botón Compartir → <i>Agregar a inicio</i>.</p>
    <p>Después de abrirla una vez con internet funciona sin datos. Cuando tu docente agrega preguntas, se actualiza sola la próxima vez que tengas señal.</p>
    <button class="btn sec" id="inst" hidden>Instalar ahora</button></div>
  <div class="tarjeta"><h3 style="margin-top:0">De dónde salen las preguntas</h3>
    <p>${esc(BANCO.fuente)} Hay ${BANCO.preguntas.length} preguntas. Cada una la revisó un programa que recalcula la respuesta por otro camino, y cada opción incorrecta explica qué error comete quien la marca.</p>
    <p>${esc(OFICIAL.aviso)}</p>
    <p>Cada semana llega un banco nuevo de preguntas. La app nunca te repite una pregunta que ya viste.</p>
    <p class="nota">Banco ${esc(BANCO.version)}.</p></div>
  <div class="tarjeta"><h3 style="margin-top:0">Tus datos</h3>
    <p>${CFG.hojaURL ? 'Tu progreso se guarda en este celular. A tu docente le llegan tu nombre, curso y el resultado de cada práctica.' : 'Tu progreso se guarda solo en este celular. No se envía a ninguna parte.'} Si borras los datos del navegador, se pierde el progreso.</p>
    <button class="btn sec" id="borrar">Borrar mi progreso</button></div>`);
  if (instalador) { $('#inst').hidden = false; $('#inst').onclick = () => instalador.prompt(); }
  $('#borrar').onclick = () => {
    if (!$('#borrar').dataset.ok) { $('#borrar').dataset.ok = 1; $('#borrar').textContent = 'Toca otra vez para borrar todo'; return; }
    const perfil = E.perfil, disp = E.disp; Object.assign(E, estadoBase(), { perfil, disp, imgsListas: E.imgsListas }); guardar(); avisar('Progreso borrado.'); ir('inicio');
  };
};

function animarAnillo(meta) {
  const el = $('#anillo'); if (!el) return;
  const t0 = performance.now();
  const paso = t => { const p = Math.min(1, (t - t0) / 900), e = 1 - Math.pow(1 - p, 3); el.style.setProperty('--p', (meta * e).toFixed(1)); if (p < 1) requestAnimationFrame(paso); };
  requestAnimationFrame(paso);
}
function confeti() {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const c = document.createElement('canvas'); c.id = 'confeti'; document.body.appendChild(c);
  const x = c.getContext('2d'), W = c.width = innerWidth * devicePixelRatio, H = c.height = innerHeight * devicePixelRatio;
  const col = ['#a3e635', '#22d3ee', '#ec4899', '#f97316', '#fbbf24', '#8b5cf6'];
  const ps = Array.from({ length: 140 }, () => ({ x: W / 2 + (Math.random() - .5) * W * .3, y: H * .35, vx: (Math.random() - .5) * 18 * devicePixelRatio, vy: (-Math.random() * 16 - 6) * devicePixelRatio,
    r: (4 + Math.random() * 5) * devicePixelRatio, c: col[Math.floor(Math.random() * col.length)], g: Math.random() * Math.PI }));
  const t0 = performance.now();
  const paso = t => {
    x.clearRect(0, 0, W, H);
    for (const p of ps) { p.vy += .55 * devicePixelRatio; p.x += p.vx; p.y += p.vy; p.vx *= .99; p.g += .2;
      x.save(); x.translate(p.x, p.y); x.rotate(p.g); x.fillStyle = p.c; x.fillRect(-p.r, -p.r / 2, p.r * 2, p.r); x.restore(); }
    if (t - t0 < 2600) requestAnimationFrame(paso); else c.remove();
  };
  requestAnimationFrame(paso);
}

/* ---------------------------------------------------------------- sin internet */
let instalador = null;
addEventListener('beforeinstallprompt', e => { e.preventDefault(); instalador = e; });

async function descargarImagenes() {
  if (!('caches' in window) || !navigator.onLine) return;
  const urls = [...BANCO.preguntas.filter(q => q.figura).map(q => 'banco/' + q.figura.src),
                ...OFICIAL.preguntas.flatMap(q => [...(q.contexto || []), ...q.imgs].map(i => 'oficial/' + i.src))];
  const unicas = [...new Set(urls)].map(u => new URL(u, location.href).href);
  const cache = await caches.open(CACHE_IMG);
  const ya = new Set((await cache.keys()).map(r => r.url));
  const faltan = unicas.filter(u => !ya.has(u));
  let hechas = unicas.length - faltan.length;
  const mostrar = () => { descarga = { hechas, total: unicas.length }; pintarDescarga(); };
  mostrar();
  const trabajador = async () => {
    while (faltan.length) {
      const u = faltan.pop();
      try { const r = await fetch(u); if (r.ok) await cache.put(u, r); hechas++; } catch { return; }
      if (hechas % 25 === 0) mostrar();
    }
  };
  await Promise.all(Array.from({ length: 6 }, trabajador));
  // borra del celular las figuras de bancos anteriores (cada semana llega un banco nuevo)
  const vigentes = new Set(unicas);
  for (const r of await cache.keys()) if (!vigentes.has(r.url)) await cache.delete(r);
  mostrar();
  E.imgsListas = hechas >= unicas.length; guardar();
}
let descarga = null;
function pintarDescarga() {
  const el = $('#descarga'); if (!el || !descarga) return;
  el.textContent = descarga.hechas >= descarga.total ? '✓ Todas las preguntas están guardadas para usar sin internet.'
    : `Guardando preguntas para usar sin internet: ${pct(descarga.hechas, descarga.total)} %`;
}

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
  // Solo recarga cuando una versión nueva reemplaza a otra; en la primera visita no hay nada que recargar.
  const habia = !!navigator.serviceWorker.controller;
  let recargando = false;
  navigator.serviceWorker.addEventListener('controllerchange', () => { if (habia && !recargando) { recargando = true; location.reload(); } });
}

/* ---------------------------------------------------------------- arranque */
async function iniciar() {
  $('#estado-red').hidden = navigator.onLine;
  try {
    const [b, o] = await Promise.all([fetch('banco/banco.json').then(r => r.json()), fetch('oficial/oficial.json').then(r => r.json())]);
    BANCO = b; OFICIAL = o;
  } catch (e) {
    vista('<div class="tarjeta"><b>No se pudieron cargar las preguntas.</b><p>Ábrela una vez con internet para guardarlas en el celular.</p></div>');
    return;
  }
  for (const q of BANCO.preguntas) PORID[q.id] = q;
  for (const q of OFICIAL.preguntas) OFPORN[String(q.n)] = q;
  // si el docente cambió el banco y una sesión guardada apunta a preguntas que ya no existen, se descarta
  if (E.sesion && E.sesion.ids.some((_, k) => !preguntaDe(E.sesion, k))) { E.sesion = null; guardar(); }
  if (vencida(E.sesion)) { terminar(); avisar('Se acabó el tiempo de tu última práctica: ya quedó calificada.'); }
  pintar();
  registrarSW();
  enviarCola();
  setTimeout(descargarImagenes, 1500);
}
iniciar();
