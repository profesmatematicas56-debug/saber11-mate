'use strict';
/* Hablar y escribir: speaking con el reconocimiento de voz del navegador y writing con reglas
   + LanguageTool (gratis). Sin IA dentro de la app: para conversar con IA, la app arma un
   ejercicio que el estudiante pega en su propio chatbot. Tareas en banco/produccion.json. */

const LT_URL = 'https://api.languagetool.org/v2/check';
const RECONOCEDOR = window.SpeechRecognition || window.webkitSpeechRecognition || null;
const ES_COMUNES = new Set(['que', 'de', 'el', 'la', 'los', 'las', 'es', 'y', 'pero', 'porque', 'yo', 'mi', 'tengo', 'muy', 'para', 'con', 'una', 'del', 'por', 'está', 'soy', 'también', 'cuando', 'hay', 'tiene', 'mis', 'nosotros', 'ellos', 'casa', 'colegio']);
const NIVELES_PROD = () => Object.keys(PROD);
function nivelProd() { const n = E.prodNivel || (RUTA ? nivelActual().codigo : 'A1.1'); return PROD[n] ? n : 'A1.1'; }
const palabrasDe = t => (String(t).match(/[A-Za-zÀ-ÿ']+/g) || []);

/* ---------------------------------------------------------------- reconocimiento de voz */
let escuchando = null;
function escuchar(alParcial) {
  return new Promise((ok, mal) => {
    if (!RECONOCEDOR) return mal('no-soportado');
    const r = new RECONOCEDOR(); escuchando = r;
    r.lang = 'en-US'; r.interimResults = true; r.maxAlternatives = 3; r.continuous = false;
    let final = null, alts = [];
    r.onresult = e => {
      const res = e.results[e.results.length - 1];
      alParcial?.(Array.from(e.results).map(x => x[0].transcript).join(' '));
      if (res.isFinal) { final = Array.from(e.results).map(x => x[0].transcript).join(' '); alts = Array.from(res).map(a => a.transcript); }
    };
    r.onerror = e => { escuchando = null; mal(e.error || 'error'); };
    r.onend = () => { escuchando = null; final !== null ? ok({ texto: final, alts }) : mal('no-speech'); };
    try { r.start(); } catch { mal('error'); }
  });
}
const MSJ_VOZ = {
  'no-soportado': 'Este navegador no reconoce voz. Usa Chrome en Android. En iPhone funciona solo en versiones recientes de Safari. Mientras tanto, puedes escribir tu respuesta.',
  'not-allowed': 'No diste permiso para usar el micrófono. Actívalo en la configuración del navegador para este sitio.',
  'no-speech': 'No te escuché. Toca el micrófono y habla cerca del celular.',
  'network': 'El reconocimiento de voz necesita internet. Revisa tu conexión.',
  'audio-capture': 'No se encontró micrófono.',
};

/* ---------------------------------------------------------------- calificar */
function alinear(objetivo, dicho) {
  // palabras del objetivo que aparecen en orden en lo dicho (subsecuencia común más larga)
  const a = normEN(objetivo).split(' '), b = normEN(dicho).split(' ').filter(Boolean);
  const d = Array.from({ length: a.length + 1 }, () => new Array(b.length + 1).fill(0));
  for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++)
    d[i][j] = a[i - 1] === b[j - 1] ? d[i - 1][j - 1] + 1 : Math.max(d[i - 1][j], d[i][j - 1]);
  const ok = new Array(a.length).fill(false);
  for (let i = a.length, j = b.length; i > 0 && j > 0;) {
    if (a[i - 1] === b[j - 1]) { ok[i - 1] = true; i--; j--; } else if (d[i - 1][j] >= d[i][j - 1]) i--; else j--;
  }
  return { palabras: a, ok, nota: Math.round(100 * ok.filter(Boolean).length / a.length) };
}
function mejorAlineacion(objetivo, res) { return [res.texto, ...(res.alts || [])].map(t => ({ t, ...alinear(objetivo, t) })).sort((x, y) => y.nota - x.nota)[0]; }
function espanol(t) { const ws = palabrasDe(t).map(w => w.toLowerCase()); return ws.filter(w => ES_COMUNES.has(w)).length; }
function calificarRespuesta(p, texto) {
  const n = palabrasDe(texto).length, rx = new RegExp(p.busca, 'i');
  const checks = [
    { ok: n >= p.min, txt: n >= p.min ? `Respuesta completa (${n} palabras).` : `Muy corta: ${n} ${n === 1 ? "palabra" : "palabras"}. Intenta al menos ${p.min}.` },
    { ok: rx.test(texto), txt: rx.test(texto) ? 'Usaste la estructura que pide la pregunta.' : `Falta la estructura de la pregunta. ${p.pista}` },
    { ok: espanol(texto) < 2, txt: espanol(texto) < 2 ? 'Todo en inglés.' : 'Se colaron palabras en español.' },
  ];
  return { checks, nota: Math.round(100 * checks.filter(c => c.ok).length / 3) };
}
async function revisarLT(texto) {
  const cuerpo = new URLSearchParams({ text: texto, language: 'en-US' });
  const r = await fetch(LT_URL, { method: 'POST', body: cuerpo });
  if (!r.ok) throw new Error('LT ' + r.status);
  return (await r.json()).matches || [];
}
function calificarEscrito(w, texto, errores) {
  const n = palabrasDe(texto).length, t = texto.toLowerCase();
  const halladas = w.busca.filter(b => new RegExp('\\b' + b.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'i').test(t));
  const oraciones = texto.split(/(?<=[.!?])\s+/).filter(s => s.trim());
  const mayus = oraciones.filter(s => /^[A-Z"'¡¿]/.test(s.trim())).length / Math.max(1, oraciones.length);
  const iMin = (texto.match(/(^|\s)i(\s|')/g) || []).length;
  const filas = [];
  const ext = n < w.min ? Math.round(25 * n / w.min) : n > w.max ? 20 : 25;
  filas.push({ et: 'Extensión', p: ext, de: 25, txt: n < w.min ? `${n} palabras; se piden al menos ${w.min}.` : n > w.max ? `${n} palabras; el máximo es ${w.max}.` : `${n} palabras: bien.` });
  const est = Math.min(25, Math.round(25 * halladas.length / Math.ceil(w.busca.length / 2)));
  filas.push({ et: 'Estructuras del nivel', p: est, de: 25, txt: `Usaste: ${halladas.join(', ') || 'ninguna'}. ${halladas.length < w.busca.length ? 'Podrías usar también: ' + w.busca.filter(b => !halladas.includes(b)).join(', ') + '.' : ''}` });
  const forma = Math.max(0, Math.round(15 * mayus) - Math.min(5, iMin * 2) - (espanol(texto) >= 2 ? 5 : 0) - (/[.!?]\s*$/.test(texto.trim()) ? 0 : 2));
  filas.push({ et: 'Forma', p: forma, de: 15, txt: `${Math.round(100 * mayus)} % de las oraciones empiezan con mayúscula.${iMin ? ' Escribe "I" (yo) siempre en mayúscula.' : ''}${espanol(texto) >= 2 ? ' Hay palabras en español.' : ''}` });
  if (errores) {
    const por100 = errores.length * 100 / Math.max(1, n);
    filas.push({ et: 'Gramática y ortografía', p: Math.max(0, Math.round(35 - 5 * por100)), de: 35, txt: `${errores.length} ${errores.length === 1 ? 'posible error' : 'posibles errores'} según LanguageTool.` });
  }
  const total = filas.reduce((s, f) => s + f.p, 0), max = filas.reduce((s, f) => s + f.de, 0);
  return { filas, nota: Math.round(100 * total / max), conLT: !!errores };
}

/* ---------------------------------------------------------------- sesiones */
function nuevaProd(tipo, nivel) {
  const d = PROD[nivel], frases = RUTA ? (RUTA.niveles.find(n => n.codigo === nivel)?.lecciones.flatMap(l => l.S) || []) : [];
  const rep = n => tomarN(frases.filter(s => palabrasDe(s.en[0]).length <= 12), n).map(s => ({ t: 'repite', s }));
  const preg = n => tomarN(d.P, n).map(p => ({ t: 'responde', p }));
  let items, titulo;
  if (tipo === 'repite') { items = rep(5); titulo = `Repetir frases · ${nivel}`; }
  else if (tipo === 'responde') { items = preg(4); titulo = `Responder preguntas · ${nivel}`; }
  else if (tipo === 'escribe') { items = [{ t: 'escribe', w: d.W[E.prodW = ((E.prodW || 0) + 1) % d.W.length] }]; titulo = `Escribir · ${nivel}`; }
  else if (tipo === 'oral') { items = [...rep(3), ...preg(2)]; titulo = `Examen oral ${nivel}`; }
  else { items = [{ t: 'escribe', w: tomarN(d.W, 1)[0] }]; titulo = `Examen escrito ${nivel}`; }
  E.prodSes = { tipo, nivel, titulo, items, i: 0, res: [], inicio: Date.now(), fin: null };
  guardar(); ir('practica-oral');
}

/* ---------------------------------------------------------------- vista: menú */
VISTAS.habla = () => {
  titulo('Hablar y escribir');
  const nv = nivelProd(), hist = (E.prodHist || []).slice(0, 8);
  vista(`
  <div class="tarjeta"><label class="campo" for="niv">Nivel</label>
    <select id="niv">${NIVELES_PROD().map(n => `<option ${n === nv ? 'selected' : ''}>${n}</option>`).join('')}</select>
    ${RECONOCEDOR ? '' : `<p class="nota">${MSJ_VOZ['no-soportado']}</p>`}</div>
  <h2>Practicar</h2>
  <div class="menu">
    <button class="opcion-menu" data-t="repite"><span class="em">🔁</span><b>Repetir frases</b><span>Escucha, repite y mira qué palabras te entendió</span></button>
    <button class="opcion-menu" data-t="responde"><span class="em">💬</span><b>Responder preguntas</b><span>Contesta en voz alta con la estructura del nivel</span></button>
    <button class="opcion-menu" data-t="escribe"><span class="em">✍️</span><b>Escribir</b><span>Un texto corto con revisión automática</span></button>
    <button class="opcion-menu" data-ir="chatbot"><span class="em">🤖</span><b>Practicar con IA</b><span>Un ejercicio para pegar en tu propio chatbot</span></button>
  </div>
  <h2>Exámenes</h2>
  <div class="menu">
    <button class="opcion-menu" data-t="oral"><span class="em">🎙️</span><b>Examen oral</b><span>3 frases para repetir y 2 preguntas</span></button>
    <button class="opcion-menu" data-t="escrito"><span class="em">📝</span><b>Examen escrito</b><span>Un texto calificado con rúbrica</span></button>
  </div>
  ${hist.length ? `<div class="tarjeta"><h3 style="margin-top:0">Tus últimos resultados</h3><ul class="lista">${hist.map(h => `<li><div class="crece">${esc(h.titulo)}<br><small>${new Date(h.fecha).toLocaleDateString('es-CO', { day: 'numeric', month: 'short' })}</small></div><b>${h.nota} %</b></li>`).join('')}</ul></div>` : ''}
  <div class="tarjeta"><h3 style="margin-top:0">Cómo se califica y qué datos salen</h3>
    <p class="nota">La voz la convierte en texto el navegador (en Chrome, con los servidores de Google). La app no graba ni guarda audio. Califica si te entendió cada palabra, no tu acento fonema por fonema.</p>
    <p class="nota">Los escritos se revisan con <a href="https://languagetool.org" target="_blank">LanguageTool</a>, un corrector gratuito: el texto se envía a su servidor para revisarlo. No escribas datos personales. Sin internet, se califica sin esa parte.</p>
    <p class="nota">Las notas son automáticas y orientativas; tu docente tiene la última palabra.</p></div>`);
  $('#niv').onchange = e => { E.prodNivel = e.target.value; guardar(); };
  document.querySelectorAll('[data-t]').forEach(b => b.onclick = () => nuevaProd(b.dataset.t, $('#niv').value));
  document.querySelectorAll('[data-ir]').forEach(b => b.onclick = () => ir(b.dataset.ir));
};

/* ---------------------------------------------------------------- vista: chatbot */
function promptChatbot(nivel, tema) {
  return `Act as my English tutor. My English level is ${nivel} (CEFR). I am a high school student in Colombia preparing for the Saber 11 English test.
Let's have a conversation about this topic: "${tema}".
Rules:
1. Ask me one question at a time and wait for my answer.
2. After each answer, correct at most two mistakes. Explain each correction in simple Spanish, then continue the conversation in English.
3. Use vocabulary and grammar of level ${nivel}.
4. Keep the conversation appropriate for a teenager.
5. Do not ask for personal information such as my full name, address, school or phone number.
6. After 8 questions, give me a short summary of my strengths and the three mistakes I should practise.`;
}
VISTAS.chatbot = () => {
  titulo('Practicar con IA');
  const nv = nivelProd(), d = PROD[nv];
  const temas = [...d.P.map(p => p.consigna), ...d.W.map(w => w.consigna)];
  const tema = E.prodTema && temas.includes(E.prodTema) ? E.prodTema : temas[0];
  vista(`<div class="tarjeta">
    <p>Copia este ejercicio y pégalo en el chatbot que ya usas (ChatGPT, Gemini, Copilot u otro). La app no se conecta a ninguna IA ni envía nada.</p>
    <p class="nota"><b>Antes de usarlo:</b> cada servicio tiene una edad mínima y sus propias reglas. Úsalo solo si las cumples y, si eres menor de edad, con permiso de tu acudiente. No compartas datos personales.</p>
    <label class="campo" for="tema">Tema (${esc(nv)})</label>
    <select id="tema">${temas.map(t => `<option ${t === tema ? 'selected' : ''}>${esc(t)}</option>`).join('')}</select>
    <textarea id="pr" rows="12" readonly>${esc(promptChatbot(nv, tema))}</textarea>
    <button class="btn" id="copiar">Copiar ejercicio</button></div>`);
  $('#tema').onchange = e => { E.prodTema = e.target.value; guardar(); VISTAS.chatbot(); };
  $('#copiar').onclick = async () => {
    try { await navigator.clipboard.writeText($('#pr').value); avisar('Copiado. Pégalo en tu chatbot.'); }
    catch { $('#pr').select(); avisar('Selecciona el texto y cópialo con el menú del celular.'); }
  };
};

/* ---------------------------------------------------------------- vista: práctica */
VISTAS['practica-oral'] = () => pintarProd();
function pintarProd() {
  const S = E.prodSes; if (S.fin) return pintarFinProd();
  const x = S.items[S.i], r = S.res[S.i];
  titulo(S.titulo); $('#pie')?.remove();
  let cuerpo = '';
  if (x.t === 'repite') {
    cuerpo = `<h3 class="consigna">Escucha y repite en voz alta</h3>
      <div class="burbuja">${r ? r.palabras.map((w, k) => `<span class="${r.ok[k] ? 'si' : 'no'}">${esc(w)}</span>`).join(' ') : esc(x.s.en[0])} ${btnVoz(x.s.en[0])}</div>
      <p class="nota">${esc(x.s.es)}</p>`;
  } else if (x.t === 'responde') {
    cuerpo = `<h3 class="consigna">Responde en voz alta</h3><div class="burbuja">${esc(x.p.consigna)} ${btnVoz(x.p.consigna)}</div>
      <details class="nota"><summary>Ayuda</summary>${esc(x.p.pista)}</details>`;
  } else {
    cuerpo = `<h3 class="consigna">${esc(x.w.consigna)}</h3><p class="nota">Entre ${x.w.min} y ${x.w.max} palabras. ${esc(x.w.pista)}</p>
      <textarea id="esc" rows="9" spellcheck="false" placeholder="Write here..." ${r ? 'disabled' : ''}>${esc(S.borrador || r?.texto || '')}</textarea>
      <p class="nota" id="cuenta">${palabrasDe(S.borrador || r?.texto || '').length} palabras</p>`;
  }
  let fb = '';
  if (r && x.t === 'repite') fb = `<div class="fb ${r.nota >= 80 ? 'ok' : 'mal'}"><p><b>${r.nota >= 80 ? 'Muy bien' : r.nota >= 60 ? 'Casi' : 'Otra vez'}: ${r.nota} %</b> de las palabras se entendieron.</p><p class="nota">Te entendió: "${esc(r.dicho)}"</p></div>`;
  if (r && x.t === 'responde') fb = `<div class="fb ${r.nota >= 67 ? 'ok' : 'mal'}"><p class="nota">Te entendió: "${esc(r.texto)}"</p>${r.checks.map(c => `<p>${c.ok ? '✅' : '⚠️'} ${esc(c.txt)}</p>`).join('')}<p class="nota"><b>Ejemplo:</b> ${esc(x.p.modelo)}</p></div>`;
  if (r && x.t === 'escribe') fb = `<div class="fb ${r.nota >= 70 ? 'ok' : 'mal'}"><p><b>Nota orientativa: ${r.nota} %</b>${r.conLT ? '' : ' (sin revisión de gramática: no había internet)'}</p>
      ${r.filas.map(f => `<p><b>${esc(f.et)} ${f.p}/${f.de}.</b> ${esc(f.txt)}</p>`).join('')}
      ${r.errores?.length ? `<h4>Revisa esto</h4><ul class="errores">${r.errores.slice(0, 12).map(m => `<li><b>"${esc(r.texto.substr(m.offset, m.length))}"</b>: ${esc(m.message)}${m.replacements?.length ? ` → <i>${esc(m.replacements.slice(0, 3).map(z => z.value).join(' / '))}</i>` : ''}</li>`).join('')}</ul><p class="nota">Revisión de <a href="https://languagetool.org" target="_blank">LanguageTool</a>.</p>` : ''}
      <details><summary>Texto modelo</summary><p>${esc(x.w.modelo)}</p></details></div>`;
  vista(`<div class="contador"><span>${S.i + 1} de ${S.items.length}</span><span>${esc(S.nivel)}</span></div>
    <div class="progreso"><i style="width:${pct(S.i, S.items.length)}%"></i></div>
    <div class="tarjeta" id="ej">${cuerpo}<div id="vivo" class="nota"></div>${fb}</div>
    ${x.t !== 'escribe' && !r && !RECONOCEDOR ? `<div class="tarjeta"><p class="nota">${MSJ_VOZ['no-soportado']}</p><textarea id="alt" rows="3" placeholder="Escribe aquí lo que dirías"></textarea><button class="btn sec" id="altok">Calificar lo escrito</button></div>` : ''}`);
  document.querySelectorAll('[data-voz]').forEach(b => b.onclick = () => decir(b.dataset.voz));
  document.querySelectorAll('[data-lento]').forEach(b => b.onclick = () => decir(b.dataset.lento, true));
  const ta = $('#esc'); if (ta) ta.oninput = () => { S.borrador = ta.value; $('#cuenta').textContent = palabrasDe(ta.value).length + ' palabras'; guardar(); };
  $('#altok') && ($('#altok').onclick = () => { const t = $('#alt').value.trim(); if (t) registrarOral({ texto: t, alts: [] }); });
  const sig = r ? `<button class="btn ${S.tipo === 'oral' || S.tipo === 'escrito' ? '' : 'sec'}" id="sig">${S.i === S.items.length - 1 ? 'Terminar' : 'Siguiente ›'}</button>` : '';
  if (x.t === 'escribe') pie(r ? (S.tipo === 'escribe' ? `<button class="btn sec" id="corr" style="flex:0 0 auto;width:auto">Corregir</button>` : '') + sig : `<button class="btn" id="rev">Revisar mi texto</button>`);
  else pie((r && S.tipo !== 'oral' ? `<button class="btn sec" id="otra" style="flex:0 0 auto;width:auto">Otra vez</button>` : '') + (r ? sig : `<button class="btn mic" id="mic" ${RECONOCEDOR ? '' : 'disabled'}>🎤 Toca y habla</button>`));
  $('#corr') && ($('#corr').onclick = () => { S.borrador = r.texto; S.res[S.i] = null; guardar(); pintarProd(); });
  $('#sig') && ($('#sig').onclick = () => { S.i++; S.borrador = ''; if (S.i >= S.items.length) terminarProd(); else { guardar(); pintarProd(); } });
  $('#otra') && ($('#otra').onclick = () => { S.res[S.i] = null; guardar(); pintarProd(); });
  $('#mic') && ($('#mic').onclick = async () => {
    if (escuchando) { escuchando.stop(); return; }
    window.speechSynthesis?.cancel();
    $('#mic').textContent = '⏺ Escuchando… toca para terminar'; $('#mic').classList.add('activo');
    try { registrarOral(await escuchar(t => { $('#vivo').textContent = t; })); }
    catch (e) { avisar(MSJ_VOZ[e] || 'No se pudo usar el micrófono.'); pintarProd(); }
  });
  $('#rev') && ($('#rev').onclick = async () => {
    const texto = ($('#esc').value || '').trim();
    if (palabrasDe(texto).length < 5) return avisar('Escribe un poco más antes de revisar.');
    $('#rev').disabled = true; $('#rev').textContent = 'Revisando…';
    let errores = null;
    if (navigator.onLine) { try { errores = await revisarLT(texto); } catch { errores = null; } }
    S.res[S.i] = { texto, errores, ...calificarEscrito(x.w, texto, errores) };
    guardar(); pintarProd();
  });
  scrollTo(0, 0);
}
function registrarOral(res) {
  const S = E.prodSes, x = S.items[S.i];
  if (x.t === 'repite') { const m = mejorAlineacion(x.s.en[0], res); S.res[S.i] = { dicho: m.t, palabras: m.palabras, ok: m.ok, nota: m.nota }; }
  else S.res[S.i] = { texto: res.texto, ...calificarRespuesta(x.p, res.texto) };
  guardar(); pintarProd();
}
function terminarProd() {
  const S = E.prodSes; S.fin = Date.now();
  const notas = S.res.map(r => r ? r.nota : 0); S.nota = Math.round(notas.reduce((a, b) => a + b, 0) / Math.max(1, notas.length));
  (E.prodHist ??= []).unshift({ titulo: S.titulo, fecha: new Date().toISOString(), nota: S.nota }); E.prodHist = E.prodHist.slice(0, 40);
  marcarDia();
  if ((S.tipo === 'oral' || S.tipo === 'escrito') && CFG.hojaURL && E.perfil?.enviar) {
    const detalle = S.items.map((x, k) => { const r = S.res[k]; if (!r) return ''; return x.t === 'escribe' ? `Texto: ${r.texto}` : x.t === 'repite' ? `Repetir "${x.s.en[0]}": ${r.nota}% (entendió "${r.dicho}")` : `"${x.p.consigna}": "${r.texto}" ${r.nota}%`; }).join(' || ');
    E.cola.push({ fecha: new Date().toISOString(), nombre: E.perfil.nombre, curso: E.perfil.curso, dispositivo: E.disp, tipo: S.titulo,
      preguntas: S.items.length, correctas: '', porcentaje: S.nota, sin_responder: S.res.filter(r => !r).length,
      minutos: Math.max(1, Math.round((S.fin - S.inicio) / 60000)), nivel_estimado: S.nivel, version_banco: BANCO.version, detalle });
    E.cola = E.cola.slice(-100); enviarCola();
  }
  guardar(); pintarProd();
}
function pintarFinProd() {
  const S = E.prodSes; titulo(S.titulo); $('#pie')?.remove();
  const examen = S.tipo === 'oral' || S.tipo === 'escrito';
  vista(`<div class="tarjeta puntaje"><span class="sub">${esc(S.titulo)}</span><b>${S.nota} %</b>
    <span>${S.nota >= 80 ? 'Excellent!' : S.nota >= 60 ? 'Good job!' : 'Keep practising!'}</span>
    <p class="sub">Nota automática y orientativa.${examen && CFG.hojaURL && E.perfil?.enviar ? ' Se envió a tu docente con lo que dijiste o escribiste.' : ''}</p></div>
    <button class="btn" id="otra">Hacer otra</button><button class="btn sec" id="vol">Volver</button>`);
  $('#otra').onclick = () => nuevaProd(S.tipo, S.nivel);
  $('#vol').onclick = () => { E.prodSes = null; guardar(); ir('habla'); };
}
