// Motor de «Videos IA» (estilo blanco y negro). Canvas 2D a 1080×1920, determinista: render(t) dibuja el cuadro del segundo t.
const W = 1080, H = 1920;
const c = document.getElementById('c'), ctx = c.getContext('2d');
const mk = (w, h) => { const k = document.createElement('canvas'); k.width = w; k.height = h; return k; };
const b1 = mk(W / 4, H / 4), x1 = b1.getContext('2d'), b2 = mk(W / 8, H / 8), x2 = b2.getContext('2d');

// ---- matemáticas ----
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const pr = (t, a, b) => clamp((t - a) / (b - a));
const eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const eo = x => 1 - Math.pow(1 - x, 3);
const ei = x => x * x * x;
const eoe = x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * x);
const back = x => { const k = 1.70158; return 1 + (k + 1) * Math.pow(x - 1, 3) + k * Math.pow(x - 1, 2); };
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const hash = (a, b, k = 0) => { let h = Math.imul(a * 73856093 ^ b * 19349663 ^ k * 83492791, 2654435761); h ^= h >>> 15; return (h >>> 0) / 4294967296; };

// ---- mundo: 0 = fondo negro (líneas blancas con brillo), 1 = fondo blanco (línea negra) ----
let INV = 0;
// acento dorado (opcional): se prende con "acento": "oro" en el guion o en los datos de la marca. Sin eso, oro() es fg() y todo sigue en blanco y negro.
let ORO = 0, _TINTE = 0, _AC = [255, 203, 108], _ACI = [150, 104, 20];   // color del acento en el mundo negro y, más oscuro, en el blanco
const _oro = a => { const c = INV ? _ACI : _AC; return `rgba(${c[0]},${c[1]},${c[2]},${clamp(a)})`; };
// "acento": "oro" = dorado; "acento": "#3FA9FF" = el color de la marca (seis cifras). Sin acento, blanco y negro puro.
function ponAcento(v) {
  _AC = [255, 203, 108]; _ACI = [150, 104, 20]; if (v === 'oro') return 1;
  const m = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(v || ''); if (!m) return 0;
  _AC = m.slice(1).map(h => parseInt(h, 16)); _ACI = _AC.map(c => Math.round(c * .55)); return 1;
}
const fg = (a = 1) => _TINTE ? _oro(a) : INV ? `rgba(14,14,14,${clamp(a)})` : `rgba(255,255,255,${clamp(a)})`;
const oro = (a = 1) => ORO ? _oro(a) : fg(a);
// dorado(() => aro(...)): lo que se dibuje adentro sale en dorado (líneas, textos, cajas: todo lo que use fg)
function dorado(fn) { if (!ORO) return fn(); const p = _TINTE; _TINTE = 1; try { return fn(); } finally { _TINTE = p; } }
const bg = (a = 1) => INV ? `rgba(255,255,255,${clamp(a)})` : `rgba(0,0,0,${clamp(a)})`;

// ---- dibujo ----
const F = { sans: 'Inter', serif: '"Instrument Serif"', mono: '"JetBrains Mono"' };
function fuente(o) { const { f = 'sans', z = 60, w = 700 } = o; return `${f === 'serif' ? 'italic 400' : w} ${z}px ${F[f]}`; }
function ancho(s, o = {}) { ctx.save(); ctx.font = fuente(o); ctx.letterSpacing = (o.ls || 0) + 'px'; const m = ctx.measureText(s).width; ctx.restore(); return m; }
function T(s, x, y, o = {}) {
  const a = o.a ?? 1; if (a <= 0.003) return 0;
  ctx.save(); ctx.font = fuente(o); ctx.letterSpacing = (o.ls || 0) + 'px'; ctx.textAlign = o.al || 'center'; ctx.textBaseline = 'middle';
  ctx.fillStyle = o.col || fg(a); ctx.fillText(s, x, y); const m = ctx.measureText(s).width; ctx.restore(); return m;
}
function rr(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, Math.min(r, w / 2, h / 2)); }
function linea(x0, y0, x1, y1, a = 1, lw = 2, dash) { if (a <= 0.003) return; ctx.save(); ctx.strokeStyle = fg(a); ctx.lineWidth = lw; ctx.lineCap = 'round'; if (dash) ctx.setLineDash(dash); ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke(); ctx.restore(); }
function disco(x, y, r, a = 1, col) { if (a <= 0.003 || r <= 0) return; ctx.fillStyle = col || fg(a); ctx.beginPath(); ctx.arc(x, y, r, 0, 6.2832); ctx.fill(); }
function aro(x, y, r, a = 1, lw = 2, a0 = 0, a1 = 6.2832, dash) { if (a <= 0.003 || r <= 0) return; ctx.save(); ctx.strokeStyle = fg(a); ctx.lineWidth = lw; ctx.lineCap = 'round'; if (dash) ctx.setLineDash(dash); ctx.beginPath(); ctx.arc(x, y, r, a0, a1); ctx.stroke(); ctx.restore(); }
// pastilla con texto (mensaje de chat o token). k = escala, relleno = sólida
function pastilla(s, x, y, o = {}) {
  const { a = 1, k = 1, z = 64, w = 600, lw = 3, relleno = 0, px = 44, alto = 124, f = 'sans', ls = 0, brillo = 0 } = o; if (a <= 0.003 || k <= 0.003) return 0;
  const tw = ancho(s, { f, z, w, ls }), pw = tw + px * 2;
  ctx.save(); ctx.translate(x, y); ctx.scale(k, k);
  if (brillo > 0) { ctx.shadowColor = fg(.9 * brillo); ctx.shadowBlur = 50 * brillo; }
  rr(-pw / 2, -alto / 2, pw, alto, alto / 2);
  if (relleno) { ctx.fillStyle = fg(a * relleno); ctx.fill(); } else { ctx.fillStyle = bg(a * .86); ctx.fill(); }
  ctx.shadowBlur = 0; ctx.strokeStyle = fg(a); ctx.lineWidth = lw; ctx.stroke();
  T(s, 0, 3, { f, z, w, ls, col: relleno > .5 ? bg(a) : fg(a) });
  ctx.restore(); return pw * k;
}
// chispa: destello de cuatro puntas (el brillo de una joya). r = largo de la punta, giro en radianes
function chispa(x, y, r, a = 1, giro = 0) {
  if (a <= 0.003 || r <= 0.5) return;
  ctx.save(); ctx.translate(x, y); ctx.rotate(giro);
  if (!INV) { ctx.shadowColor = oro(.9 * a); ctx.shadowBlur = r * .9; }
  ctx.fillStyle = oro(a); ctx.beginPath();
  for (let k = 0; k < 8; k++) { const an = k * Math.PI / 4, q = k % 2 ? r * .13 : (k % 4 ? r * .62 : r); k ? ctx.lineTo(Math.sin(an) * q, -Math.cos(an) * q) : ctx.moveTo(0, -q); }
  ctx.closePath(); ctx.fill(); ctx.shadowBlur = 0;
  ctx.fillStyle = INV ? oro(a) : `rgba(255,246,222,${clamp(a)})`; ctx.beginPath(); ctx.arc(0, 0, Math.max(1.2, r * .09), 0, 6.2832); ctx.fill();
  ctx.restore();
}
// chispas: destellos que titilan dentro de un rectángulo (x, y = centro). n cuántos, r tamaño, vel qué tan seguido titilan
function chispas(t, x, y, w, h, o = {}) {
  const { n = 9, r = 26, a = 1, semilla = 1, vel = 1 } = o; if (a <= 0.003) return;
  for (let i = 0; i < n; i++) {
    const ciclo = 1.1 + hash(i, semilla, 1) * 1.5, u = ((t * vel + hash(i, semilla, 2) * ciclo) % ciclo) / ciclo, vuelta = Math.floor((t * vel + hash(i, semilla, 2) * ciclo) / ciclo);
    const k = Math.sin(Math.PI * clamp(u * 2.4)); if (k <= 0.02) continue;   // titila rápido y descansa
    chispa(x + (hash(i, semilla + vuelta, 3) - .5) * w, y + (hash(i, semilla + vuelta, 4) - .5) * h, r * (.45 + hash(i, semilla, 5) * .75) * (.5 + .5 * k), a * k, u * .9);
  }
}
// etiqueta chica en mayúsculas (letra de máquina)
function etiqueta(s, x, y, o = {}) {
  const { a = 1, z = 30, solida = false, al = 'center', marco = true } = o; if (a <= 0.003) return 0;
  const tw = ancho(s, { f: 'mono', z, w: 600, ls: 4 }) - 4, pw = tw + 44, ph = z + 30, x0 = al === 'center' ? x - pw / 2 : al === 'left' ? x : x - pw;
  if (marco) { rr(x0, y - ph / 2, pw, ph, ph / 2); if (solida) { ctx.fillStyle = fg(a); ctx.fill(); } else { ctx.fillStyle = bg(a * .8); ctx.fill(); ctx.strokeStyle = fg(a * .8); ctx.lineWidth = 2; ctx.stroke(); } }
  T(s, x0 + pw / 2 + 2, y + 1, { f: 'mono', z, w: 600, ls: 4, col: solida ? bg(a) : fg(a) }); return pw;
}
// resplandor global (solo se nota en el mundo negro)
function resplandor(k) {
  if (k <= 0.01) return;
  x1.clearRect(0, 0, b1.width, b1.height); x1.filter = 'blur(5px)'; x1.drawImage(c, 0, 0, b1.width, b1.height);
  x2.clearRect(0, 0, b2.width, b2.height); x2.filter = 'blur(9px)'; x2.drawImage(c, 0, 0, b2.width, b2.height);
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = .55 * k; ctx.drawImage(b1, 0, 0, W, H); ctx.globalAlpha = .6 * k; ctx.drawImage(b2, 0, 0, W, H); ctx.restore();
}
// cámara 3D sencilla: gira (yaw, pitch) alrededor de un blanco y proyecta
function camara(o) {
  const { yaw = 0, pitch = 0, dist = 10, tx = 0, ty = 0, tz = 0, f = 1500, cx = 540, cy = 960 } = o;
  const cy_ = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
  return (x, y, z) => { x -= tx; y -= ty; z -= tz; const X = x * cy_ - z * sy, Z0 = x * sy + z * cy_, Y = y * cp - Z0 * sp, Z = y * sp + Z0 * cp + dist; if (Z < .2) return null; const s = f / Z; return { x: cx + X * s, y: cy - Y * s, z: Z, s }; };
}
// fondo con vida: puntos a distintas profundidades, los fuera de foco se ven como discos suaves
const _R = rng(11), POLVO = Array.from({ length: 150 }, (_, i) => ({ x: (_R() - .5) * 3400, y: (_R() - .5) * 5200, z: _R() * 1700, p: _R() * 6.28, i }));
function fondo(t, a = 1) {
  if (a <= 0.01) return;
  for (const s of POLVO) {
    const z = ((s.z - t * 26) % 1700 + 1700) % 1700 + 220, k = 760 / z, x = 540 + (s.x + Math.sin(t * .23 + s.p) * 60) * k, y = 960 + (s.y + Math.cos(t * .19 + s.p) * 40) * k;
    if (x < -80 || x > W + 80 || y < -80 || y > H + 80) continue;
    const foco = Math.abs(z - 980) / 980, r = (INV ? 1.5 : 2) * k * (1 + foco * 7), al = (INV ? .3 : .6) * a / (1 + foco * foco * 22) * clamp((1920 - z) / 300) * clamp((z - 220) / 160);
    if (ORO && s.i % 4 === 0) disco(x, y, r * 1.15, 1, oro(Math.min(1, al * 1.7))); else disco(x, y, r, al);   // con acento: una de cada cuatro motas es dorada
  }
}
const miles = n => Math.round(n).toLocaleString('en-US');

// ---- piezas 3D ----
// caja con caras rellenas (las de adelante tapan a las de atrás). w y d son medios anchos; h es el alto completo.
function caja(P, x, y, z, w, h, d, o = {}) {
  const { a = 1, lw = 2, tono = 0, borde = .85 } = o; if (a <= 0.003 || h <= 0.001) return null;
  const v = [[-w, 0, -d], [w, 0, -d], [w, 0, d], [-w, 0, d], [-w, h, -d], [w, h, -d], [w, h, d], [-w, h, d]].map(([i, j, k]) => P(x + i, y + j, z + k));
  if (v.some(p => !p)) return null;
  const caras = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]].map(f => ({ f, z: f.reduce((s, i) => s + v[i].z, 0) })).sort((p, q) => q.z - p.z);
  const g = Math.round(INV ? 255 - tono * 60 : tono * 60);
  ctx.save(); ctx.lineWidth = lw; ctx.lineJoin = 'round';
  for (const { f } of caras) { ctx.beginPath(); f.forEach((i, n) => n ? ctx.lineTo(v[i].x, v[i].y) : ctx.moveTo(v[i].x, v[i].y)); ctx.closePath(); ctx.fillStyle = `rgba(${g},${g},${g},${a})`; ctx.fill(); ctx.strokeStyle = fg(a * borde); ctx.stroke(); }
  ctx.restore(); return v;
}
// línea y polígono en 3D
function linea3(P, a0, b0, al = 1, lw = 2) { const p = P(...a0), q = P(...b0); if (p && q) linea(p.x, p.y, q.x, q.y, al, lw); }
function poli3(P, pts, o = {}) { const v = pts.map(p => P(...p)); if (v.some(p => !p)) return; ctx.save(); ctx.beginPath(); v.forEach((p, n) => n ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y)); if (o.cerrado !== false) ctx.closePath(); if (o.relleno) { ctx.fillStyle = o.relleno; ctx.fill(); } if (o.a !== 0) { ctx.strokeStyle = fg(o.a ?? 1); ctx.lineWidth = o.lw || 2; ctx.lineJoin = 'round'; ctx.stroke(); } ctx.restore(); }
function aro3(P, x, y, z, r, al = 1, lw = 2, n = 40) { ctx.save(); ctx.strokeStyle = fg(al); ctx.lineWidth = lw; ctx.beginPath(); for (let k = 0; k <= n; k++) { const an = k / n * 6.2832, p = P(x + Math.cos(an) * r, y, z + Math.sin(an) * r); if (!p) continue; k ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y); } ctx.stroke(); ctx.restore(); }
// puntos repartidos en una esfera
const ESFERA = Array.from({ length: 760 }, (_, i) => { const y = 1 - (i / 759) * 2, r = Math.sqrt(1 - y * y), an = i * 2.39996323; return [Math.cos(an) * r, y, Math.sin(an) * r]; });
