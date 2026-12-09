'use strict';
/* Ruta MCER tipo Duolingo (A1.1 → B1.2). Usa las funciones y el estado de app.js.
   Las oraciones salen de banco/ruta.json (generador/icfes_ingles/ruta/*.txt, auditado).
   La voz es la del propio celular (speechSynthesis): gratis y sin enviar nada a internet. */

const META_XP = 30, APRUEBA = 0.8;
function R() { return (E.ruta ??= { lec: {}, quiz: {}, xp: {} }); }
const xpHoy = () => R().xp[hoy()] || 0;
function sumarXP(n) { R().xp[hoy()] = xpHoy() + n; const ks = Object.keys(R().xp).sort(); while (ks.length > 120) delete R().xp[ks.shift()]; marcarDia(); }
const todasLec = () => RUTA.niveles.flatMap(n => n.lecciones);
function nivelAbierto(k) { return k === 0 || !!R().quiz[RUTA.niveles[k - 1].codigo]?.aprobado; }
function leccionAbierta(k, j) { return nivelAbierto(k) && (j === 0 || !!R().lec[RUTA.niveles[k].lecciones[j - 1].id]); }
function nivelActual() { let k = 0; while (k + 1 < RUTA.niveles.length && nivelAbierto(k + 1)) k++; return RUTA.niveles[k]; }
function resumenRuta() {
  const hechas = todasLec().filter(l => R().lec[l.id]).length;
  return `Nivel ${nivelActual().codigo} · ${hechas}/${todasLec().length} lecciones · hoy ${xpHoy()}/${META_XP} XP`;
}

/* ---------------------------------------------------------------- voz del celular */
let VOZ = null;
function cargarVoz() {
  if (!('speechSynthesis' in window)) return;
  const vs = speechSynthesis.getVoices().filter(v => /^en[-_]/i.test(v.lang));
  VOZ = vs.find(v => /en[-_]US/i.test(v.lang) && v.localService) || vs.find(v => /en[-_](US|GB)/i.test(v.lang)) || vs[0] || null;
}
if ('speechSynthesis' in window) { cargarVoz(); speechSynthesis.onvoiceschanged = cargarVoz; }
const hayVoz = () => !!VOZ;
function decir(texto, lento) {
  if (!hayVoz()) return;
  try {
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(texto);
    u.voice = VOZ; u.lang = VOZ.lang; u.rate = lento ? 0.6 : 0.9;
    speechSynthesis.speak(u);
  } catch { /* algunos navegadores bloquean la voz sin un toque previo */ }
}

/* ---------------------------------------------------------------- comparar respuestas escritas */
const CONTR = { "i'm": 'i am', "you're": 'you are', "he's": 'he is', "she's": 'she is', "it's": 'it is', "we're": 'we are', "they're": 'they are',
  "isn't": 'is not', "aren't": 'are not', "wasn't": 'was not', "weren't": 'were not', "don't": 'do not', "doesn't": 'does not', "didn't": 'did not',
  "can't": 'cannot', "won't": 'will not', "wouldn't": 'would not', "shouldn't": 'should not', "haven't": 'have not', "hasn't": 'has not',
  "i'll": 'i will', "you'll": 'you will', "we'll": 'we will', "i've": 'i have', "let's": 'let us', "what's": 'what is', "there's": 'there is' };
function normEN(s) {
  return String(s).toLowerCase().replace(/[’`´]/g, "'").replace(/[.,!?¿¡;:"()]/g, ' ').split(/\s+/).filter(Boolean)
    .map(w => CONTR[w] || w).join(' ').replace(/\bcan not\b/g, 'cannot');
}
function distancia(a, b) {
  const d = Array.from({ length: a.length + 1 }, (_, i) => [i]);
  for (let j = 1; j <= b.length; j++) d[0][j] = j;
  for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++)
    d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
  return d[a.length][b.length];
}
// 'ok' | 'casi' (un error de ortografía pequeño) | 'mal'
function calificarTexto(escrito, validas) {
  const e = normEN(escrito); let mejor = 99;
  for (const v of validas) { const n = normEN(v); if (n === e) return 'ok'; mejor = Math.min(mejor, distancia(n, e)); }
  return mejor <= (e.length >= 20 ? 2 : 1) ? 'casi' : 'mal';
}
const fichas = en => en.replace(/[.,!?¿¡;:"]/g, '').split(/\s+/).filter(Boolean);

/* ---------------------------------------------------------------- armar ejercicios */
const tomarN = (a, n) => barajar(a.slice()).slice(0, n);
function opcionesDe(correcta, otras, n = 3) {
  const ops = barajar([correcta, ...tomarN(otras.filter(o => o !== correcta), n - 1)]);
  return { ops, clave: ops.indexOf(correcta) };
}
function ejBanco(s, todas) {
  const propias = fichas(s.en[0]);
  const ajenas = [...new Set(todas.flatMap(x => fichas(x.en[0])))].filter(w => !propias.map(p => p.toLowerCase()).includes(w.toLowerCase()));
  return { t: 'banco', s, fichas: barajar([...propias, ...tomarN(ajenas, 2)]) };
}
function ejTrad(s, todas) { const o = opcionesDe(s.es, todas.map(x => x.es)); return { t: 'trad', s, ...o }; }
function ejOir(s, todas) { const o = opcionesDe(s.es, todas.map(x => x.es)); return { t: hayVoz() ? 'oir' : 'trad', s, ...o }; }
function ejDict(s, todas) { return hayVoz() ? { t: 'dict', s } : ejBanco(s, todas); }
function ejGram(g) {
  const orden = barajar(g.opciones.map((_, i) => i));
  return { t: 'gram', g, ops: orden.map(i => g.opciones[i]), clave: orden.indexOf(g.clave) };
}
function armarLeccion(lec) {
  const S = barajar(lec.S.slice()), ex = [];
  ex.push(...S.slice(0, 3).map(s => ejBanco(s, lec.S)));
  ex.push(...S.slice(3, 5).map(s => ejTrad(s, lec.S)));
  ex.push(...S.slice(5, 7).map(s => ejOir(s, lec.S)));
  ex.push(ejDict(S[7], lec.S));
  ex.push(...tomarN(lec.G, 3).map(ejGram));
  const orden = barajar(ex);
  orden.splice(1, 0, { t: 'par', pares: tomarN(lec.V, 5) }); // el emparejar va de segundo, como calentamiento
  return orden;
}
function armarQuiz(nivel) {
  const S = nivel.lecciones.flatMap(l => l.S), G = nivel.lecciones.flatMap(l => l.G), s = barajar(S.slice());
  return barajar([
    ...s.slice(0, 4).map(x => ejBanco(x, S)), ...s.slice(4, 7).map(x => ejTrad(x, S)),
    ...s.slice(7, 9).map(x => ejOir(x, S)), ...s.slice(9, 11).map(x => ejDict(x, S)), ...tomarN(G, 4).map(ejGram)]);
}
function empezar(tipo, nivel, lec) {
  const ej = tipo === 'quiz' ? armarQuiz(nivel) : armarLeccion(lec);
  E.leccion = { tipo, nivel: nivel.codigo, lec: lec?.id || null, titulo: tipo === 'quiz' ? `Prueba ${nivel.codigo}` : lec.titulo,
                ej, i: 0, base: ej.length, ok: 0, mal: 0, falladas: [], estado: null, inicio: Date.now(), fin: null };
  guardar(); ir('leccion');
}

/* ---------------------------------------------------------------- vista: el camino */
VISTAS.ruta = () => {
  titulo('Ruta de inglés');
  const meta = Math.min(100, pct(xpHoy(), META_XP));
  let html = `<div class="tarjeta saludo"><b>Meta de hoy: ${xpHoy()}/${META_XP} XP</b>
    <div class="progreso claro"><i style="width:${meta}%"></i></div>
    <span class="sub">🔥 ${racha()} ${racha() === 1 ? 'día seguido' : 'días seguidos'} · ${todasLec().filter(l => R().lec[l.id]).length} de ${todasLec().length} lecciones</span></div>
    ${hayVoz() ? '' : '<div class="tarjeta"><b>Este celular no tiene voz en inglés.</b><p class="nota">Los ejercicios de escuchar se cambian por ejercicios de lectura. En Android: Ajustes → Idioma → Texto a voz → instala inglés. En iPhone: Ajustes → Accesibilidad → Contenido leído.</p></div>'}`;
  RUTA.niveles.forEach((n, k) => {
    const abierto = nivelAbierto(k), q = R().quiz[n.codigo];
    html += `<h2 class="nivel-t ${abierto ? '' : 'bloq'}">${esc(n.codigo)} · ${esc(n.titulo)} ${q?.aprobado ? '✅' : ''}</h2><div class="camino">`;
    n.lecciones.forEach((l, j) => {
      const hecha = R().lec[l.id], ab = leccionAbierta(k, j);
      const cls = hecha ? 'hecha' : ab ? 'actual' : 'bloq';
      html += `<button class="nodo ${cls}" data-k="${k}" data-j="${j}" ${ab ? '' : 'disabled'} style="--x:${[0, 22, 0, -22][j % 4]}px">
        <span class="bola">${hecha ? '★' : ab ? j + 1 : '🔒'}</span><span class="et"><b>${esc(l.titulo)}</b><small>${esc(l.gramatica)}${hecha ? ` · ${hecha.veces} ${hecha.veces > 1 ? 'veces' : 'vez'}` : ''}</small></span></button>`;
    });
    const todas = n.lecciones.every(l => R().lec[l.id]);
    html += `<button class="nodo quiz ${q?.aprobado ? 'hecha' : abierto ? 'actual' : 'bloq'}" data-q="${k}" ${abierto ? '' : 'disabled'}>
      <span class="bola">🏆</span><span class="et"><b>Prueba ${esc(n.codigo)}</b><small>${q ? `Mejor: ${q.mejor} %` : todas ? 'Aprueba con 80 % para abrir el siguiente nivel' : 'Si ya sabes este nivel, apruébala y salta al siguiente'}</small></span></button></div>`;
  });
  html += '<p class="nota">Las lecciones van de A1.1 a B1.2, el nivel más alto que mide el ICFES. Los niveles B2 a C2 vendrán después.</p>';
  vista(html);
  document.querySelectorAll('[data-j]').forEach(b => b.onclick = () => { const n = RUTA.niveles[+b.dataset.k]; empezar('leccion', n, n.lecciones[+b.dataset.j]); });
  document.querySelectorAll('[data-q]').forEach(b => b.onclick = () => empezar('quiz', RUTA.niveles[+b.dataset.q]));
};

/* ---------------------------------------------------------------- vista: la lección */
function btnVoz(texto) { return hayVoz() ? `<button class="voz" data-voz="${esc(texto)}" aria-label="Escuchar">🔊</button><button class="voz chica" data-lento="${esc(texto)}" aria-label="Escuchar despacio">🐢</button>` : ''; }
function htmlEjercicio(x, st) {
  const fin = st && st.listo;
  if (x.t === 'par') {
    const en = st.orden_en, es = st.orden_es;
    const b = (lado, i, txt) => { const ok = st.hechos.includes(lado === 'en' ? i : st.pares_es[i]); const sel = st.sel?.[lado] === i;
      return `<button class="pz ${ok ? 'ok' : sel ? 'marcada' : ''} ${st.malo === lado + i ? 'mal' : ''}" data-${lado}="${i}" ${ok ? 'disabled' : ''}>${esc(txt)}</button>`; };
    return `<h3 class="consigna">Empareja las palabras</h3><div class="pares"><div>${en.map(i => b('en', i, x.pares[i][0])).join('')}</div><div>${es.map(i => b('es', i, x.pares[i][1])).join('')}</div></div>`;
  }
  if (x.t === 'banco') return `<h3 class="consigna">Escribe esto en inglés</h3><div class="burbuja">${esc(x.s.es)}</div>
    <div class="respuesta">${st.elegidas.map((f, k) => `<button class="tok" data-quita="${k}" ${fin ? 'disabled' : ''}>${esc(x.fichas[f])}</button>`).join('') || '<span class="nota">Toca las palabras en orden</span>'}</div>
    <div class="fichas">${x.fichas.map((w, f) => `<button class="tok ${st.elegidas.includes(f) ? 'usada' : ''}" data-pon="${f}" ${st.elegidas.includes(f) || fin ? 'disabled' : ''}>${esc(w)}</button>`).join('')}</div>`;
  if (x.t === 'trad' || x.t === 'oir') return `<h3 class="consigna">${x.t === 'oir' ? 'Escucha y elige qué significa' : '¿Qué significa?'}</h3>
    ${x.t === 'oir' ? `<div class="centro">${btnVoz(x.s.en[0])}</div>` : `<div class="burbuja">${esc(x.s.en[0])} ${btnVoz(x.s.en[0])}</div>`}
    ${x.ops.map((o, l) => `<button class="op ${fin ? (l === x.clave ? 'ok' : l === st.r ? 'mal' : '') : st.r === l ? 'marcada' : ''}" data-l="${l}" ${fin ? 'disabled' : ''}><span class="l">${LET[l]}</span><span>${esc(o)}</span></button>`).join('')}`;
  if (x.t === 'dict') return `<h3 class="consigna">Escucha y escribe en inglés</h3><div class="centro">${btnVoz(x.s.en[0])}</div>
    <textarea id="dict" rows="2" autocomplete="off" autocapitalize="sentences" spellcheck="false" placeholder="Escribe lo que oyes" ${fin ? 'disabled' : ''}>${esc(st.txt || '')}</textarea>`;
  if (x.t === 'gram') return `<h3 class="consigna">Completa la oración</h3><div class="caja texto"><p>${esc(x.g.antes)}<span class="hueco act">${st.r != null ? esc(x.ops[st.r]) : '_____'}</span>${esc(x.g.despues)}</p></div>
    ${x.ops.map((o, l) => `<button class="op ${fin ? (l === x.clave ? 'ok' : l === st.r ? 'mal' : '') : st.r === l ? 'marcada' : ''}" data-l="${l}" ${fin ? 'disabled' : ''}><span class="l">${LET[l]}</span><span>${esc(o)}</span></button>`).join('')}`;
  return '';
}
function estadoInicial(x) {
  if (x.t === 'par') { const n = x.pares.length; return { orden_en: barajar([...Array(n).keys()]), orden_es: barajar([...Array(n).keys()]), pares_es: [...Array(n).keys()], hechos: [], sel: {}, errores: 0 }; }
  if (x.t === 'banco') return { elegidas: [] };
  return { r: null, txt: '' };
}
function listoParaComprobar(x, st) {
  if (x.t === 'banco') return st.elegidas.length > 0;
  if (x.t === 'dict') return (st.txt || '').trim().length > 0;
  if (x.t === 'par') return false;
  return st.r !== null;
}
function comprobar(x, st) {
  if (x.t === 'banco') return calificarTexto(st.elegidas.map(f => x.fichas[f]).join(' '), x.s.en) === 'ok' ? 'ok' : 'mal';
  if (x.t === 'dict') return calificarTexto(st.txt, x.s.en);
  return st.r === x.clave ? 'ok' : 'mal';
}
function explicacion(x, res) {
  if (x.t === 'par') return x.pares.map(p => `${esc(p[0])} = ${esc(p[1])}`).join(' · ');
  if (x.t === 'gram') return esc(x.g.exp);
  if (x.t === 'banco' || x.t === 'dict') return `${res === 'ok' ? '' : '<b>Respuesta:</b> '}${esc(x.s.en[0])}${x.s.en.length > 1 ? ` <span class="nota">(también: ${esc(x.s.en.slice(1).join(' / '))})</span>` : ''}<br><span class="nota">${esc(x.s.es)}</span>`;
  return `<b>${esc(x.s.en[0])}</b> = ${esc(x.s.es)}`;
}

VISTAS.leccion = () => pintarLeccion();
function pintarLeccion() {
  const L = E.leccion; if (L.fin) return pintarFinLeccion();
  const x = L.ej[L.i]; L.estado ??= estadoInicial(x); const st = L.estado;
  titulo(L.titulo);
  vista(`<div class="contador"><span>${L.tipo === 'quiz' ? 'Prueba' : 'Lección'} · ${esc(L.nivel)}</span><span>${L.ok} bien · ${L.mal} por corregir</span></div>
    <div class="progreso"><i style="width:${pct(Math.min(L.i, L.base), L.base)}%"></i></div>
    <div class="tarjeta" id="ej">${htmlEjercicio(x, st)}${st.listo ? `<div class="fb ${st.res === 'mal' ? 'mal' : 'ok'}"><p><b>${st.res === 'ok' ? '¡Bien hecho!' : st.res === 'casi' ? 'Casi perfecto: revisa la ortografía.' : 'Todavía no.'}</b></p><p>${explicacion(x, st.res)}</p>${st.res === 'mal' && L.tipo === 'leccion' ? '<p class="nota">Este ejercicio vuelve a salir al final.</p>' : ''}</div>` : ''}</div>`);
  // eventos
  document.querySelectorAll('[data-voz]').forEach(b => b.onclick = () => decir(b.dataset.voz));
  document.querySelectorAll('[data-lento]').forEach(b => b.onclick = () => decir(b.dataset.lento, true));
  document.querySelectorAll('#ej [data-l]').forEach(b => b.onclick = () => { if (st.listo) return; st.r = +b.dataset.l; guardar(); pintarLeccion(); });
  document.querySelectorAll('[data-pon]').forEach(b => b.onclick = () => { st.elegidas.push(+b.dataset.pon); guardar(); pintarLeccion(); });
  document.querySelectorAll('[data-quita]').forEach(b => b.onclick = () => { st.elegidas.splice(+b.dataset.quita, 1); guardar(); pintarLeccion(); });
  const ta = $('#dict'); if (ta) { ta.oninput = () => { st.txt = ta.value; $('#comp') && ($('#comp').disabled = !ta.value.trim()); }; }
  if (x.t === 'par') {
    const elegir = (lado, i) => {
      st.sel[lado] = i; st.malo = null;
      if (st.sel.en != null && st.sel.es != null) {
        if (st.sel.en === st.sel.es) { st.hechos.push(st.sel.en); decir(x.pares[st.sel.en][0]); }
        else { st.errores++; st.malo = 'es' + st.sel.es; }
        st.sel = {};
      }
      if (st.hechos.length === x.pares.length) { st.listo = true; st.res = st.errores ? 'casi' : 'ok'; }
      guardar(); pintarLeccion();
    };
    document.querySelectorAll('[data-en]').forEach(b => b.onclick = () => elegir('en', +b.dataset.en));
    document.querySelectorAll('[data-es]').forEach(b => b.onclick = () => elegir('es', +b.dataset.es));
  }
  // barra de abajo
  $('#pie')?.remove();
  pie(st.listo ? `<button class="btn ${st.res === 'mal' ? 'rojo' : 'verde'}" id="cont">Continuar</button>`
    : x.t === 'par' ? `<button class="btn" disabled>Toca una palabra y su traducción</button>`
    : `<button class="btn sec" id="saltar" style="flex:0 0 auto;width:auto">No sé</button><button class="btn" id="comp" ${listoParaComprobar(x, st) ? '' : 'disabled'}>Comprobar</button>`);
  $('#comp') && ($('#comp').onclick = () => {
    if (x.t === 'dict') st.txt = $('#dict').value;
    if (!listoParaComprobar(x, st)) return;
    resolver(comprobar(x, st));
  });
  $('#saltar') && ($('#saltar').onclick = () => resolver('mal'));
  $('#cont') && ($('#cont').onclick = siguiente);
  if (!st.listo && (x.t === 'oir' || x.t === 'dict') && !st.sonado) { st.sonado = true; setTimeout(() => decir(x.s.en[0]), 250); }
  if (st.listo) $('.fb')?.scrollIntoView({ behavior: 'smooth', block: 'nearest' }); else scrollTo(0, 0);
}
function resolver(res) {
  const L = E.leccion, x = L.ej[L.i], st = L.estado;
  st.listo = true; st.res = res;
  if (res === 'mal') { L.mal++; if (L.tipo === 'leccion') L.ej.push(x); L.falladas.push(x.t); }
  else if (L.i < L.base) L.ok++;
  if (res !== 'mal' && x.s && x.t !== 'oir' && x.t !== 'dict') decir(x.s.en[0]);
  guardar(); pintarLeccion();
}
function siguiente() {
  const L = E.leccion, x = L.ej[L.i];
  if (x.t === 'par' && L.i < L.base) L.ok++;
  L.i++; L.estado = null;
  if (L.i >= L.ej.length) return terminarLeccion();
  guardar(); pintarLeccion();
}
function terminarLeccion() {
  const L = E.leccion; L.fin = Date.now();
  if (L.tipo === 'leccion') {
    L.xp = 10 + (L.mal === 0 ? 5 : 0);
    const r = R().lec[L.lec] || { veces: 0 }; r.veces++; r.f = hoy(); R().lec[L.lec] = r;
  } else {
    L.nota = pct(L.ok, L.base); L.aprobado = L.nota >= APRUEBA * 100;
    const q = R().quiz[L.nivel] || { mejor: 0 }; q.mejor = Math.max(q.mejor, L.nota); q.aprobado = q.aprobado || L.aprobado; R().quiz[L.nivel] = q;
    L.xp = L.aprobado ? 20 : 5;
  }
  sumarXP(L.xp);
  E.historial.unshift({ tipo: L.tipo, titulo: L.titulo, fecha: new Date().toISOString(), n: L.base, b: L.ok });
  E.historial = E.historial.slice(0, 60);
  guardar(); pintarLeccion();
}
function pintarFinLeccion() {
  const L = E.leccion; titulo(L.titulo); $('#pie')?.remove();
  const quiz = L.tipo === 'quiz';
  vista(`<div class="tarjeta puntaje">
      <b>${quiz ? L.nota + ' %' : '+' + L.xp + ' XP'}</b>
      <span>${quiz ? (L.aprobado ? `¡Aprobaste! Se abrió el siguiente nivel. +${L.xp} XP` : `Necesitas 80 % para aprobar. +${L.xp} XP por intentarlo`) : L.mal === 0 ? 'Lección perfecta: +5 XP extra' : `Corregiste ${L.mal} ${L.mal === 1 ? 'error' : 'errores'} en el camino`}</span>
      <p class="sub">${L.ok} de ${L.base} bien a la primera · ${Math.max(1, Math.round((L.fin - L.inicio) / 60000))} min · meta de hoy ${xpHoy()}/${META_XP} XP</p></div>
    <button class="btn" id="vol">Volver a la ruta</button>
    ${quiz && !L.aprobado ? '<p class="nota" style="text-align:center">Repasa las lecciones del nivel y vuelve a intentarlo cuando quieras.</p>' : ''}`);
  $('#vol').onclick = () => { E.leccion = null; guardar(); ir('ruta'); };
}
