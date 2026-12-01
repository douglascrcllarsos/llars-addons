// Llars Pluviales — panel. Sin framework: pide api/estado cada segundo y pinta.
(() => {
'use strict';
const $ = id => document.getElementById(id);
const qa = (s, r = document) => [...r.querySelectorAll(s)];
const f = (v, d = 1) => v == null ? '—' : Number(v).toLocaleString('es-ES', { minimumFractionDigits: d, maximumFractionDigits: d });
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const hora = ts => new Date(ts * 1000).toLocaleString('es-ES', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' });

async function api(ruta, cuerpo) {
  const op = cuerpo === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(cuerpo) };
  const r = await fetch(ruta, op);
  const ct = r.headers.get('Content-Type') || '';
  const datos = ct.includes('json') ? await r.json() : await r.text();
  if (!r.ok) throw new Error((datos && datos.error) || `Error ${r.status}`);
  return datos;
}

let V = null;          // última vista

// ---------- pestañas ----------
let tab = 'tPanel';
qa('[data-tab]').forEach(b => b.onclick = () => {
  tab = b.dataset.tab;
  qa('[data-tab]').forEach(x => { x.setAttribute('aria-selected', x === b); $(x.dataset.tab).hidden = x !== b; });
  if (tab === 'tReg') pedirRegistro();
});

// ---------- tooltips «i» ----------
const tip = document.createElement('div'); tip.id = 'tip'; tip.setAttribute('role', 'tooltip'); tip.hidden = true; document.body.appendChild(tip);
let tipDe = null;
function verTip(b) {
  tipDe = b; tip.textContent = b.dataset.tip; tip.hidden = false; b.setAttribute('aria-expanded', 'true');
  const r = b.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight;
  const x = Math.min(Math.max(12, r.left + r.width / 2 - w / 2), innerWidth - w - 12);
  let y = r.bottom + 8; if (y + h > innerHeight - 8) y = r.top - h - 8;
  tip.style.left = x + 'px'; tip.style.top = y + 'px';
}
function ocultarTip() { if (tipDe) tipDe.setAttribute('aria-expanded', 'false'); tipDe = null; tip.hidden = true; }
document.addEventListener('mouseover', e => { const b = e.target.closest('.info'); if (b) verTip(b); });
document.addEventListener('mouseout', e => { if (e.target.closest('.info')) ocultarTip(); });
document.addEventListener('focusin', e => { const b = e.target.closest('.info'); if (b) verTip(b); });
document.addEventListener('focusout', e => { if (e.target.closest('.info')) ocultarTip(); });
document.addEventListener('click', e => { const b = e.target.closest('.info'); if (b) { e.preventDefault(); verTip(b); } else ocultarTip(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') ocultarTip(); });
addEventListener('scroll', () => { if (tipDe) tipDe.isConnected ? verTip(tipDe) : ocultarTip(); }, true);

// ---------- esquema ----------
let esqUltimo = '', esqPidiendo = false;
async function pedirEsquema() {
  if (esqPidiendo) return;
  esqPidiendo = true;
  const g = $('esq').clientWidth < 760 ? 'vertical' : 'ancho';
  try {
    const s = await api('api/esquema.svg?g=' + g);
    if (s !== esqUltimo) { $('esq').innerHTML = s; esqUltimo = s; $('esq').className = 'esq ' + g; }
  } catch (e) { /* el siguiente ciclo lo reintenta */ }
  esqPidiendo = false;
}

// ---------- ajustes (bloqueados tras «Editar», como Avanzado en FV) ----------
const AJ = [
  { k: 'presion_arranque', n: 'Presión de arranque', u: 'bar', st: 0.1, d: 1, tip: 'La bomba arranca cuando la presión baja de este valor.' },
  { k: 'presion_paro', n: 'Presión de paro', u: 'bar', st: 0.1, d: 1, tip: 'La bomba para cuando la presión se mantiene en este valor o más durante el retardo en la parada, si ya ha cumplido la marcha mínima. Tiene que ser mayor que el de arranque.' },
  { k: 'nivel_minimo', n: 'Nivel mínimo', u: 'cm', st: 5, d: 0, tip: 'Por debajo de este nivel la bomba para al momento, aunque la presión pida agua.' },
  { k: 'nivel_rearme', n: 'Nivel de rearme', u: 'cm', st: 5, d: 0, tip: 'Después de un nivel bajo, la bomba no vuelve a arrancar hasta que el agua llega aquí. Tiene que ser mayor que el mínimo.' },
  { k: 'marcha_min_s', n: 'Marcha mínima', u: 's', st: 1, d: 0, tip: 'Una vez arrancada, la bomba no para por presión antes de este tiempo. El nivel bajo y las averías la paran igual.' },
  { k: 'retardo_paro_s', n: 'Retardo en la parada', u: 's', st: 1, d: 0, tip: 'Tiempo seguido que la presión tiene que estar en la de paro o más para que la bomba pare. Si baja antes (por ejemplo, se abre un grifo), la cuenta vuelve a cero. No retrasa el paro por nivel bajo, avería o modo Apagado.' },
  { k: 'paro_min_s', n: 'Paro mínimo', u: 's', st: 1, d: 0, tip: 'Una vez parada, la bomba no vuelve a arrancar antes de este tiempo.' },
];
const pend = {};
let ajEdit = false;
function pintaAj() {
  if (!V) return;
  const A = V.ajustes;
  const html = AJ.map(a => {
    const v = a.k in pend ? pend[a.k] : A[a.k];
    const val = `<span class="num">${f(v, a.d)} ${a.u}</span>`;
    return `<div class="fila"><span class="k">${a.n}<button class="info" type="button" data-tip="${esc(a.tip)}" aria-label="Más información">i</button></span>
      ${ajEdit ? `<span class="numbox${a.k in pend ? ' cambio' : ''}"><button type="button" data-k="${a.k}" data-s="-1" aria-label="Bajar ${a.n}">−</button>${val}<button type="button" data-k="${a.k}" data-s="1" aria-label="Subir ${a.n}">+</button></span>`
               : `<span class="numbox bloq">${val}</span>`}</div>`;
  }).join('');
  // Solo se repinta si cambia: repintar cada segundo se comería los clics en − y +.
  if (html !== $('ajustes').dataset.html) { $('ajustes').innerHTML = html; $('ajustes').dataset.html = html; }
  const n = Object.keys(pend).length;
  const m = 'modo' in pend ? pend.modo : A.modo;
  qa('#modoSw button').forEach(b => { b.disabled = !ajEdit; b.setAttribute('aria-pressed', b.dataset.m === m); });
  $('modoSw').classList.toggle('cambio', 'modo' in pend);
  $('bAjEditar').hidden = ajEdit;
  $('aplicar').hidden = !ajEdit; $('aplicar').classList.toggle('sin', !n);
  $('aplTxt').textContent = !n ? 'Sin cambios' : n === 1 ? '1 cambio sin aplicar' : `${n} cambios sin aplicar`;
  $('bAplicar').disabled = !n;
}
$('bAjEditar').onclick = () => { ajEdit = true; pintaAj(); };
$('ajustes').addEventListener('click', e => {
  const b = e.target.closest('button[data-k]'); if (!b) return;
  const a = AJ.find(x => x.k === b.dataset.k), actual = V.ajustes[a.k];
  const cur = a.k in pend ? pend[a.k] : actual;
  const v = Math.max(0, Math.round((cur + a.st * +b.dataset.s) * 10) / 10);
  if (v === actual) delete pend[a.k]; else pend[a.k] = v;
  $('ajErr').hidden = true; pintaAj();
});
qa('#modoSw button').forEach(b => b.onclick = () => {
  if (!ajEdit) return;
  if (b.dataset.m === V.ajustes.modo) delete pend.modo; else pend.modo = b.dataset.m;
  $('ajErr').hidden = true; pintaAj();
});
$('bDescartar').onclick = () => { Object.keys(pend).forEach(k => delete pend[k]); $('ajErr').hidden = true; ajEdit = false; pintaAj(); };
$('bAplicar').onclick = async () => {
  try {
    await api('api/ajustes', { ...pend });
    Object.keys(pend).forEach(k => delete pend[k]); ajEdit = false; $('ajErr').hidden = true;
    await refrescar();
  } catch (e) { $('ajErr').textContent = e.message + ' No se ha aplicado nada.'; $('ajErr').hidden = false; }
};

// ---------- entradas y salidas ----------
function tablas() {
  const I = V.instalacion, nd = '<span class="mut">—</span>';
  const filas = [];
  for (let n = 1; n <= 4; n++) {
    const ma = V.ma ? V.ma[n - 1] : null;
    let sensor = '<span class="mut">Sin usar</span>', valor = nd, mA = ma == null ? nd : f(ma) + ' mA';
    if (n === I.ai_nivel || n === I.ai_presion) {
      const esNivel = n === I.ai_nivel, averia = esNivel ? V.averia_nivel : V.averia_presion;
      sensor = esNivel ? 'Nivel' : 'Presión';
      if (ma != null && averia) { mA = `<span class="tag danger">${f(ma)} mA</span>`; valor = '<span class="tag danger">Averiado</span>'; }
      else if (ma != null) valor = esNivel ? f(V.nivel, 0) + ' cm' : f(V.presion) + ' bar';
    }
    filas.push(`<tr><td><b>AI${n}</b></td><td>${sensor}</td><td class="r num">${mA}</td><td class="r num">${valor}</td></tr>`);
  }
  $('tbAI').innerHTML = filas.join('');
  const oo = v => v == null ? nd : `<span class="onoff ${v ? 'on' : 'off'}">${v ? 'ON' : 'OFF'}</span>`;
  $('tbDO').innerHTML = [1, 2, 3, 4].map(n => `<tr><td><b>DO${n}</b></td><td${n === I.rele ? '' : ' class="mut"'}>${n === I.rele ? 'Contactor de la bomba' : 'Sin usar'}</td><td class="r">${oo(V.reles ? V.reles[n - 1] : null)}</td></tr>`).join('');
}

// ---------- simulador ----------
let simTocando = 0;
function pintaSim() {
  const S = V.sim;
  $('simCard').hidden = !S; $('simBanner').hidden = !S;
  if (!S) return;
  if (Date.now() - simTocando > 1500) {
    $('sGrifos').value = S.grifos; $('sLluvia').value = S.lluvia;
  }
  $('oGrifos').textContent = $('sGrifos').value + ' %'; $('oLluvia').textContent = $('sLluvia').value + ' %';
  qa('#sVel button').forEach(b => b.setAttribute('aria-pressed', +b.dataset.v === S.velocidad));
  const vel = S.velocidad, mm = V.ajustes.marcha_min_s;
  $('velNota').hidden = vel === 1;
  $('velNota').textContent = vel === 1 ? '' : `A ×${vel} el tiempo va ${vel} veces más rápido: los tiempos del panel y del registro son del simulador. Una marcha mínima de ${mm} s dura unos ${f(mm / vel, mm % vel ? 1 : 0)} s de reloj.`;
  qa('[data-sim]').forEach(b => b.setAttribute('aria-pressed', !!S[b.dataset.sim]));
}
const simOrden = async d => { try { await api('api/simulador', d); await refrescar(); } catch (e) { /* se ve en el siguiente refresco */ } };
['sGrifos', 'sLluvia'].forEach(id => {
  $(id).addEventListener('input', () => { simTocando = Date.now(); $(id === 'sGrifos' ? 'oGrifos' : 'oLluvia').textContent = $(id).value + ' %'; });
  $(id).addEventListener('change', () => { simTocando = Date.now(); simOrden({ [id === 'sGrifos' ? 'grifos' : 'lluvia']: +$(id).value }); });
});
qa('#sVel button').forEach(b => b.onclick = () => simOrden({ velocidad: +b.dataset.v }));
qa('[data-sim]').forEach(b => b.onclick = () => simOrden({ [b.dataset.sim]: b.getAttribute('aria-pressed') !== 'true' }));
qa('[data-accion]').forEach(b => b.onclick = () => simOrden({ accion: b.dataset.accion }));

// ---------- avanzado ----------
let advEdit = false, advPrev = null;
const advCampos = () => qa('#advForm [name]');
function pintaAdv() {
  $('aModelo').textContent = V.modelo || (V.simulador ? 'Simulado (MA01-XACX0440)' : '—');
  $('aModelo').className = 'tag ' + (V.modelo && !V.error_config ? 'ok' : V.error_config ? 'danger' : 'mut');
  if (advEdit) return;
  advCampos().forEach(e => { e.value = V.instalacion[e.name]; e.disabled = true; });
}
$('bEditar').onclick = () => {
  advEdit = true; advPrev = advCampos().map(e => e.value);
  advCampos().forEach(e => e.disabled = false);
  $('bEditar').hidden = true; $('bGuardar').hidden = $('bCancelar').hidden = false; $('advErr').hidden = $('advOk').hidden = true;
};
const cerrarAdv = () => { advEdit = false; $('bEditar').hidden = false; $('bGuardar').hidden = $('bCancelar').hidden = true; pintaAdv(); };
$('bCancelar').onclick = () => { advCampos().forEach((e, i) => e.value = advPrev[i]); cerrarAdv(); };
$('bGuardar').onclick = async () => {
  const d = {}; advCampos().forEach(e => d[e.name] = e.value);
  try {
    await api('api/instalacion', d);
    $('advOk').textContent = 'Guardado.'; $('advOk').hidden = false; $('advErr').hidden = true;
    advEdit = false; await refrescar(); cerrarAdv();
  } catch (e) { $('advErr').textContent = e.message; $('advErr').hidden = false; }
};
$('bProbar').onclick = async () => {
  $('prueba').textContent = 'Probando…';
  const d = {}; ['host', 'puerto', 'direccion'].forEach(k => d[k] = document.querySelector(`#advForm [name=${k}]`).value);
  try { $('prueba').textContent = (await api('api/probar', d)).texto; } catch (e) { $('prueba').textContent = e.message; }
};

// ---------- registro ----------
let filtro = '';
const TAG = { bomba: ['ok', 'Bomba'], aviso: ['danger', 'Aviso'], ajuste: ['mut', 'Ajuste'], sim: ['warn', 'Simulador'] };
async function pedirRegistro() {
  try {
    const l = await api('api/registro?n=300' + (filtro ? '&tipo=' + filtro : ''));
    $('tbReg').innerHTML = l.map(e => { const t = TAG[e.tipo] || ['mut', e.tipo];
      return `<tr><td class="num mut">${hora(e.ts)}</td><td><span class="tag ${t[0]}">${t[1]}</span></td><td>${esc(e.texto)}</td></tr>`; }).join('')
      || '<tr><td colspan="3" class="mut">Todavía no hay nada.</td></tr>';
  } catch (e) { /* reintenta */ }
}
qa('[data-f]').forEach(b => b.onclick = () => { filtro = b.dataset.f; qa('[data-f]').forEach(x => x.setAttribute('aria-pressed', x === b)); pedirRegistro(); });

// ---------- ciclo ----------
function pinta() {
  const pc = $('pConn');
  pc.className = 'chip ' + (!V.conectado ? 'danger' : V.simulador ? 'warn' : 'ok');
  pc.textContent = !V.conectado ? 'Sin conexión' : V.simulador ? 'Simulado' : 'Conectado';
  $('cfgBanner').hidden = !V.error_config; $('cfgBanner').textContent = V.error_config || '';
  $('fT').textContent = V.frase.titulo; $('fP').textContent = V.frase.texto;
  pintaAj(); tablas(); pintaSim(); pintaAdv();
}
async function refrescar() {
  try { V = await api('api/estado'); pinta(); } catch (e) { $('pConn').className = 'chip danger'; $('pConn').textContent = 'Sin respuesta del complemento'; }
  if (tab === 'tPanel') pedirEsquema();
}
let nReg = 0;
setInterval(() => { refrescar(); if (tab === 'tReg' && ++nReg % 3 === 0) pedirRegistro(); }, 1000);
addEventListener('resize', () => { esqUltimo = ''; pedirEsquema(); });
refrescar();
})();
