'use strict';
// =====================================================================================
//  AGVC – LẮP RÁP HỆ THỐNG LẠNH : giao diện kéo thả, nối ống, kiểm tra, vận hành
//  Hình thiết bị, màu ống, dải trắng chạy theo kiểu sơ đồ của các ứng dụng AGVC
// =====================================================================================
const W = 1500, H = 880, STUB = 16, NS = 'http://www.w3.org/2000/svg';
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));

// ---------------- Trạng thái môi chất (màu như chú giải của các ứng dụng AGVC) ----------------
const ST = {
  hg: ['Hơi cao áp (hơi quá nhiệt đầu đẩy)', '#e53935', 1.7],
  hl: ['Lỏng cao áp', '#f2b01e', 0.7],
  sc: ['Lỏng quá lạnh', '#e09a00', 0.7],
  lm: ['Hơi ẩm – đang sôi (sau tiết lưu)', '#1e88e5', 1.0],
  lv: ['Hơi hạ áp (hơi hút)', '#16a06a', 1.6],
  mv: ['Hơi trung áp (quá nhiệt)', '#d6336c', 1.5],
  ms: ['Hơi trung áp (bão hòa)', '#c2185b', 1.4],
  mm: ['Hơi ẩm áp trung gian', '#7e57c2', 1.0],
  hgl: ['Gas nóng xả sang phía hạ áp', '#ff7a6b', 1.5],
  oil: ['Dầu hồi về máy nén', '#8d6e63', 0.45],
  cw1: ['Nước giải nhiệt cấp (CWS)', '#9f86f0', 0.9],
  cw2: ['Nước giải nhiệt hồi (CWR)', '#5b3fd1', 0.9],
  chw1: ['Nước lạnh cấp (CHWS)', '#1f5fa8', 0.9],
  chw2: ['Nước lạnh hồi (CHWR)', '#64b5f6', 0.9],
  av: ['Hơi môi chất (hơi nước)', '#e53935', 1.6],
  al: ['Nước môi chất lỏng', '#f2b01e', 0.7],
  am: ['Nước sau ống chữ U (lỏng – hơi)', '#1e88e5', 1.0],
  avl: ['Hơi nước áp thấp (về bình hấp thụ)', '#16a06a', 1.6],
  dl: ['Dung dịch loãng', '#f4d35e', 0.6],
  dm: ['Dung dịch trung gian', '#f39c12', 0.6],
  dd: ['Dung dịch đặc', '#e8590c', 0.6],
};
const WATER = /^(cw|chw)/;

// ---------------- Hình học các kiểu thiết bị (chưa xoay, chưa lật) ----------------
const inl = (w, h, a = 'Cửa vào', b = 'Cửa ra') => ({w, h, p: {i: [-w / 2, 0, 'W', a], o: [w / 2, 0, 'E', b]}});
const T = {
  mn: {w: 96, h: 96, p: {s: [-48, 8, 'W', 'Cửa hút'], d: [0, -48, 'N', 'Cửa đẩy']}},
  mnd: {w: 96, h: 96, p: {s: [-48, 0, 'W', 'Cửa hút'], d: [48, 0, 'E', 'Cửa đẩy'], o: [0, 48, 'S', 'Cửa hồi dầu']}},
  mnr: {w: 130, h: 100, p: {s: [-40, -50, 'N', 'Cửa hút (vào bình tách lỏng)'], d: [25, -50, 'N', 'Cửa đẩy']}},
  mnk: {w: 90, h: 100, p: {s: [0, 50, 'S', 'Cửa hút'], d: [0, -50, 'N', 'Cửa đẩy']}},
  mnlt: {w: 150, h: 90, p: {s: [30, -45, 'N', 'Cửa hút'], d: [30, 45, 'S', 'Cửa đẩy']}},
  dn: {w: 300, h: 60, p: {i: [-150, -16, 'W', 'Cửa vào (hơi nén)'], o: [150, 16, 'E', 'Cửa ra (lỏng)']}},
  dnv: {w: 240, h: 250, p: {i: [80, -125, 'N', 'Cửa vào (hơi nén)'], o: [0, 125, 'S', 'Cửa ra (lỏng)']}},
  dbh: {w: 280, h: 60, p: {i: [140, 14, 'E', 'Cửa vào (sau tiết lưu)'], o: [-140, -14, 'W', 'Cửa ra (hơi)']}},
  dbk: {w: 280, h: 70, p: {i: [-140, -16, 'W', 'Cửa vào (sau tiết lưu)'], o: [-140, 16, 'W', 'Cửa ra (hơi)']}},
  dbe: {w: 340, h: 220, p: {i: [-140, 110, 'S', 'Cửa vào (sau van tiết lưu)'], o: [90, 110, 'S', 'Cửa ra (hơi)']}},
  bc: {w: 54, h: 110, p: {i: [0, -55, 'N', 'Cửa vào lỏng'], o: [0, 55, 'S', 'Cửa ra lỏng']}},
  btl: {w: 44, h: 84, p: {i: [0, -42, 'N', 'Cửa vào'], o: [0, 42, 'S', 'Cửa ra (về máy nén)']}},
  td: {w: 50, h: 100, p: {i: [0, 50, 'S', 'Hơi nén vào'], o: [0, -50, 'N', 'Hơi ra']}},
  tdr: {w: 50, h: 100, p: {i: [-25, 0, 'W', 'Hơi nén vào'], o: [0, -50, 'N', 'Hơi ra'], r: [0, 50, 'S', 'Dầu hồi']}},
  bgn: {w: 50, h: 86, p: {p: [0, 43, 'S', 'Cửa nối']}},
  pl: inl(56, 24), kxl: inl(32, 32), sv: inl(44, 48), txv: inl(50, 50), om: inl(70, 40), eev: inl(50, 56),
  vmc: inl(44, 30), v2: inl(40, 30), v3: inl(40, 30), kv: inl(46, 50), os: inl(80, 28), tln: inl(50, 44),
  bom: inl(52, 52, 'Cửa hút', 'Cửa đẩy'), lk: inl(50, 24), kx: inl(80, 26),
  hn: {w: 190, h: 26, p: {vi: [95, 0, 'E', 'Hơi hút vào'], vo: [-95, 0, 'W', 'Hơi hút ra'], li: [70, 13, 'S', 'Lỏng vào'], lo: [-70, -13, 'N', 'Lỏng ra']}},
  hnv: {w: 40, h: 160, p: {li: [-10, 80, 'S', 'Lỏng vào'], lo: [-10, -80, 'N', 'Lỏng ra'], vi: [10, -80, 'N', 'Hơi hút vào'], vo: [10, 80, 'S', 'Hơi hút ra']}},
  omh: {w: 40, h: 200, p: {ci: [-10, 100, 'S', 'Đầu vào ống mao'], co: [-10, -100, 'N', 'Đầu ra ống mao'], si: [10, -100, 'N', 'Ống hút vào'], so: [10, 100, 'S', 'Ống hút ra']}},
  tbnb: {w: 160, h: 200, p: {li: [-40, -100, 'N', 'Tầng thấp – hơi nén vào'], lo: [-40, 100, 'S', 'Tầng thấp – lỏng ra'], ho: [40, -100, 'N', 'Tầng cao – hơi ra'], hi: [40, 100, 'S', 'Tầng cao – vào (sau tiết lưu)']}},
  btg: {w: 100, h: 200, p: {hi: [-50, 50, 'W', 'Hơi từ máy nén hạ áp'], ho: [20, -100, 'N', 'Hơi ra máy nén cao áp'], li: [50, -50, 'E', 'Lỏng tiết lưu vào'], ci: [50, 20, 'E', 'Ống xoắn – lỏng vào'], co: [50, 60, 'E', 'Ống xoắn – lỏng ra']}},
  eev3: {w: 50, h: 50, p: {i: [0, 25, 'S', 'Cửa vào lỏng'], f: [-25, 0, 'W', 'Cửa ra F – ngăn đông'], r: [0, -25, 'N', 'Cửa ra R – ngăn mát']}},
  ogh: {w: 560, h: 22, p: {i: [280, 0, 'E', 'Đầu vào hơi hút'], c: [0, -11, 'N', 'Nối cửa hút các máy nén', 520]}},
  ogd: {w: 320, h: 22, p: {o: [-160, 0, 'W', 'Đầu ra hơi nén'], c: [0, 11, 'S', 'Nối cửa đẩy các máy nén', 280]}},
  ogc: {w: 380, h: 20, p: {i: [-190, 0, 'W', 'Nước lạnh cấp vào'], c: [0, 10, 'S', 'Nối các FCU, AHU', 360]}},
  ogr: {w: 380, h: 20, p: {o: [190, 0, 'E', 'Nước lạnh hồi ra'], c: [0, -10, 'N', 'Nối các FCU, AHU', 360]}},
  bng: {w: 360, h: 80, p: {ri: [40, -40, 'N', 'Môi chất vào (hơi nén)'], ro: [-90, 40, 'S', 'Môi chất ra (lỏng)'], wi: [-180, 20, 'W', 'Nước giải nhiệt vào (CWS)'], wo: [-180, -20, 'W', 'Nước giải nhiệt ra (CWR)']}},
  bbh: {w: 360, h: 80, p: {ri: [-80, -40, 'N', 'Môi chất vào'], ro: [140, -40, 'N', 'Hơi môi chất ra'], wo: [180, -16, 'E', 'Nước lạnh cấp ra (CHWS)'], wi: [180, 16, 'E', 'Nước lạnh hồi vào (CHWR)']}},
  tgn: {w: 160, h: 150, p: {i: [80, -30, 'E', 'Nước nóng vào (CWR) – giàn phun'], o: [-40, 55, 'S', 'Nước mát ra từ bể (CWS)']}},
  ahu: {w: 120, h: 90, p: {i: [-20, -45, 'N', 'Nước lạnh vào'], o: [20, 45, 'S', 'Nước lạnh ra']}},
  fcu: {w: 100, h: 44, p: {i: [-20, -22, 'N', 'Nước lạnh vào'], o: [20, 22, 'S', 'Nước lạnh ra']}},
  htg: {w: 220, h: 100, p: {vo: [-60, -50, 'N', 'Hơi môi chất ra'], dli: [-50, 50, 'S', 'Dung dịch loãng vào'], dto: [50, 50, 'S', 'Dung dịch trung gian ra']},
    ext: {si: [110, -10, 'E', 'Hơi cấp 8 bar', 1, '#ef5350'], so: [110, 30, 'E', 'Nước ngưng → bẫy hơi', -1, '#ffb74d']}},
  bng2: {w: 200, h: 120, p: {vi: [100, -30, 'E', 'Hơi từ LTG vào'], li: [100, 30, 'E', 'Nước ngưng từ ống LTG vào'], lo: [-60, 60, 'S', 'Nước ngưng ra'], wi: [-70, -60, 'N', 'Nước giải nhiệt vào'], wo: [-30, -60, 'N', 'Nước giải nhiệt ra']}},
  ltg: {w: 200, h: 120, p: {vo: [-100, -30, 'W', 'Hơi môi chất ra'], ho: [-100, 30, 'W', 'Nước ngưng trong ống ra'], hi: [50, -60, 'N', 'Hơi từ HTG vào ống'], dti: [100, -20, 'E', 'Dung dịch trung gian vào'], ddo: [40, 60, 'S', 'Dung dịch đặc ra']}},
  bbh2: {w: 200, h: 120, p: {li: [-60, -60, 'N', 'Nước môi chất vào'], lo: [-40, 60, 'S', 'Nước môi chất ra (về bơm)'], sp: [40, 60, 'S', 'Vào giàn phun'], vo: [100, 0, 'E', 'Hơi nước ra'], wi: [-100, 30, 'W', 'Nước lạnh hồi vào'], wo: [-100, -30, 'W', 'Nước lạnh cấp ra']}},
  bht: {w: 200, h: 120, p: {vi: [-100, 0, 'W', 'Hơi nước vào'], ddi: [40, -60, 'N', 'Dung dịch đặc vào'], dlo: [-40, 60, 'S', 'Dung dịch loãng ra'], wi: [60, 60, 'S', 'Nước giải nhiệt vào'], wo: [100, -30, 'E', 'Nước giải nhiệt ra']}},
  hthx: {w: 160, h: 40, p: {li: [-80, -10, 'W', 'Dung dịch loãng vào'], lo: [80, -10, 'E', 'Dung dịch loãng ra'], ti: [80, 10, 'E', 'Dung dịch trung gian vào'], to: [-80, 10, 'W', 'Dung dịch trung gian ra']}},
  lthx: {w: 160, h: 40, p: {li: [-80, -10, 'W', 'Dung dịch loãng vào'], lo: [80, -10, 'E', 'Dung dịch loãng ra'], di: [80, 10, 'E', 'Dung dịch đặc vào'], do: [-80, 10, 'W', 'Dung dịch đặc ra']}},
  tn: {w: 140, h: 150, p: {i: [70, -20, 'E', 'Nước lạnh cấp vào'], o: [30, 75, 'S', 'Nước lạnh hồi ra']}},
};
// Hệ số phóng to mặc định của thiết bị chính (đặt riêng từng thiết bị bằng {z: …} trong systems.js)
const TZ = {dn: 1.2, dbh: 1.2, dbk: 1.2, bng: 1.15, bbh: 1.15, tgn: 1.35, bng2: 1.2, bbh2: 1.2, bht: 1.2, htg: 1.2, ltg: 1.2,
  tbnb: 1.15, btg: 1.15, ahu: 1.2, tn: 1.15, mn: 1.15, mnd: 1.15, mnk: 1.15, mnr: 1.1, mnlt: 1.15};
const DIRS = ['N', 'E', 'S', 'W'], DV = {N: [0, -1], E: [1, 0], S: [0, 1], W: [-1, 0]};
const SWAP = {i: 'o', o: 'i', s: 'd', d: 's', ci: 'co', co: 'ci', si: 'so', so: 'si', li: 'lo', lo: 'li', vi: 'vo', vo: 'vi',
  ri: 'ro', ro: 'ri', wi: 'wo', wo: 'wi', di: 'do', do: 'di', hi: 'ho', ho: 'hi', dli: 'dto', ti: 'to', to: 'ti'};

// ---------------- Chuẩn hóa đặc tả ----------------
const SYS = {};
for (const s of SYSTEMS) {
  s.cmap = {};
  s.clist = [];
  for (const c of s.comps) {
    const o = {id: c[0], t: c[1], name: c[2], cat: c[3], x: c[4], y: c[5], r: c[6] || 0, f: 0, z: TZ[c[1]] || 1, ...(c[7] || {})};
    s.cmap[o.id] = o; s.clist.push(o);
  }
  s.modeIds = s.modes ? s.modes.map(m => m[0]) : ['_'];
  s.pl = s.pipes.map((p, i) => ({i, a: p[0], b: p[1], st: p[2], opt: p[3] || {}, key: pkey(p[0], p[1])}));
  s.keys = new Map(s.pl.map(p => [p.key, p]));
  SYS[s.id] = s;
}
function pkey(a, b) { return a < b ? a + '|' + b : b + '|' + a; }
function parseSt(sys, p, mode) {
  let s = typeof p.st === 'string' ? p.st : p.st[mode];
  if (!s || s === 'off') return {off: true};
  const rev = s[0] === '-'; if (rev) s = s.slice(1);
  const stat = s.endsWith('!'); if (stat) s = s.slice(0, -1);
  const [code, lv] = s.split('/');
  return {code, lv, rev, stat};
}

// ---------------- Trạng thái ứng dụng ----------------
let S = null;                 // hệ thống đang mở
let A = {placed: {}, pipes: [], seq: 1};   // bài lắp của sinh viên
let sel = null;               // {k:'c'|'p', id}
let res = null;               // kết quả kiểm tra
let run = false, mode = '_', speed = 1, stepIdx = -1, gas = null;
let undo = [];
let vb = {x: 0, y: 0, w: W, h: H};
const KEY = 'agvc_lr3_';
const done = loadDone();
const cv = $('#cv');

function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* bỏ qua */ } }
function loadDone() { try { return JSON.parse(lsGet('agvc_lr3_done') || '{}'); } catch (e) { return {}; } }

// ---------------- Hình học ----------------
function rot(x, y, r) { r = ((r % 4) + 4) % 4; return r === 0 ? [x, y] : r === 1 ? [-y, x] : r === 2 ? [-x, -y] : [y, -x]; }
function rdir(d, r) { return DIRS[(DIRS.indexOf(d) + r) % 4]; }
function fdir(d, f) { return f ? (d === 'E' ? 'W' : d === 'W' ? 'E' : d) : d; }
function local(q, pc, z = 1) { const [x, y] = rot((pc.f ? -q[0] : q[0]) * z, q[1] * z, pc.r); return [x, y, rdir(fdir(q[2], pc.f), pc.r)]; }
function cdef(id) { return S.cmap[id]; }
function tdef(id) { return T[cdef(id).t]; }
function size(id) { const t = tdef(id), r = A.placed[id].r, z = cdef(id).z; return r % 2 ? [t.h * z, t.w * z] : [t.w * z, t.h * z]; }
function portInfo(cid, pn) {
  const q = tdef(cid).p[pn], pc = A.placed[cid];
  const z = cdef(cid).z, [x, y, d] = local(q, pc, z);
  return {x: pc.x + x, y: pc.y + y, d, lab: q[3], span: (q[4] || 0) * z};
}
function attach(pi, other) {
  if (!pi.span) return [pi.x, pi.y];
  const h = pi.span / 2;
  if (pi.d === 'N' || pi.d === 'S') return [Math.max(pi.x - h, Math.min(pi.x + h, other[0])), pi.y];
  return [pi.x, Math.max(pi.y - h, Math.min(pi.y + h, other[1]))];
}
function stub(p, d) { const v = DV[d]; return [p[0] + v[0] * STUB, p[1] + v[1] * STUB]; }
const isH = d => d === 'E' || d === 'W';

// Định tuyến ống vuông góc. Trả về {pts, axis} (axis: trục của đoạn kéo được)
function route(p1, d1, p2, d2, m, pts) {
  const s1 = stub(p1, d1), s2 = stub(p2, d2);
  if (pts && pts.length) return {pts: [p1, s1, ...pts, s2, p2], axis: null};
  let mid, axis = null;
  if (isH(d1) && isH(d2)) {
    const facing = (d1 === 'E' && d2 === 'W' && s2[0] >= s1[0]) || (d1 === 'W' && d2 === 'E' && s2[0] <= s1[0]);
    if (facing) { const x = m ?? (s1[0] + s2[0]) / 2; mid = [[x, s1[1]], [x, s2[1]]]; axis = 'x'; }
    else if (d1 === d2) { const x = m ?? (d1 === 'E' ? Math.max(s1[0], s2[0]) : Math.min(s1[0], s2[0])); mid = [[x, s1[1]], [x, s2[1]]]; axis = 'x'; }
    else { const y = m ?? (s1[1] + s2[1]) / 2; mid = [[s1[0], y], [s2[0], y]]; axis = 'y'; }
  } else if (!isH(d1) && !isH(d2)) {
    const facing = (d1 === 'S' && d2 === 'N' && s2[1] >= s1[1]) || (d1 === 'N' && d2 === 'S' && s2[1] <= s1[1]);
    if (facing) { const y = m ?? (s1[1] + s2[1]) / 2; mid = [[s1[0], y], [s2[0], y]]; axis = 'y'; }
    else if (d1 === d2) { const y = m ?? (d1 === 'S' ? Math.max(s1[1], s2[1]) : Math.min(s1[1], s2[1])); mid = [[s1[0], y], [s2[0], y]]; axis = 'y'; }
    else { const x = m ?? (s1[0] + s2[0]) / 2; mid = [[x, s1[1]], [x, s2[1]]]; axis = 'x'; }
  } else if (isH(d1)) {
    const c = [s2[0], s1[1]];
    const f1 = (c[0] - s1[0]) * DV[d1][0] >= 0, f2 = (c[1] - s2[1]) * DV[d2][1] >= 0;
    mid = f1 && f2 ? [c] : [[s1[0], s2[1]]];
  } else {
    const c = [s1[0], s2[1]];
    const f1 = (c[1] - s1[1]) * DV[d1][1] >= 0, f2 = (c[0] - s2[0]) * DV[d2][0] >= 0;
    mid = f1 && f2 ? [c] : [[s2[0], s1[1]]];
  }
  return {pts: [p1, s1, ...mid, s2, p2], axis};
}
function pipeGeom(p) {
  const [ca, pa] = p.a.split(':'), [cb, pb] = p.b.split(':');
  const ia = portInfo(ca, pa), ib = portInfo(cb, pb);
  const a = attach(ia, [ib.x, ib.y]), b = attach(ib, a);
  return route(a, ia.d, b, ib.d, p.m, p.pts);
}
const pstr = pts => 'M' + pts.map(p => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join('L');

// ---------------- Biểu tượng thiết bị (theo kiểu sơ đồ AGVC) ----------------
const SK = '#455a64';
function fan(cx, cy, r, cls = 'fan') {
  const b = [0, 120, 240].map(a => `<path d="M0,0C${r * .25},${-r * .2} ${r * .55},${-r * .55} ${r * .2},${-r * .85}C${-r * .15},${-r * .6} ${-r * .1},${-r * .2} 0,0Z" fill="#78909c" transform="rotate(${a})"/>`).join('');
  return `<g transform="translate(${cx},${cy})"><circle r="${r}" fill="#f5f7f9" stroke="${SK}" stroke-width="2"/><g class="${cls}">${b}</g><circle r="${Math.max(3, r * .14)}" fill="#37474f"/></g>`;
}
function blades(r) { return `<g class="rot">${[0, 120, 240].map(a => `<path d="M0,0Q${r * .45},${-r * .1} ${r * .9},${-r * .35}" stroke="#37474f" stroke-width="${Math.max(3, r * .16)}" stroke-linecap="round" fill="none" transform="rotate(${a})"/>`).join('')}<circle r="${r * .22}" fill="#546e7a"/></g>`; }
const arrowsUp = (xs, y) => `<g class="heat">${xs.map(x => `<path d="M${x},${y}v-16m-5,5l5,-5l5,5" stroke="#90a4ae" stroke-width="2" fill="none"/>`).join('')}</g>`;
const arrowsDown = (xs, y, col = '#42a5f5') => `<g class="cold">${xs.map(x => `<path d="M${x},${y}v16m-5,-5l5,5l5,-5" stroke="${col}" stroke-width="2" fill="none"/>`).join('')}</g>`;
const bowtie = (fill = '#fff') => `<path d="M-18,-11L0,0L-18,11Z M18,-11L0,0L18,11Z" fill="${fill}" stroke="${SK}" stroke-width="2" stroke-linejoin="round"/>`;
const stubs = w => `<path d="M${-w / 2},0H-18M18,0H${w / 2}" stroke="${SK}" stroke-width="2.5"/>`;
// ống xoắn đi liền một đường: bắt đầu tại (xs, y0) – chạy về xb rồi uốn qua lại giữa xa và xb, n hàng cách nhau dy; hàng cuối dừng ở xe
function coil(xs, xa, xb, y0, n, dy, col, w = 4, xe) {
  let d = `M${xs},${y0}`, dir = Math.sign(xb - xs) || 1;
  for (let i = 0; i < n; i++) {
    const tgt = i === n - 1 && xe !== undefined ? xe : (dir > 0 ? Math.max(xa, xb) : Math.min(xa, xb));
    d += `H${tgt}`;
    if (i < n - 1) { d += `a${Math.abs(dy) / 2},${Math.abs(dy) / 2} 0 0 ${(dir > 0) === (dy > 0) ? 1 : 0} 0,${dy}`; dir = -dir; }
  }
  return `<path d="${d}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
}
function shell(w, h, fill, rx = 40) { return `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" stroke="${SK}" stroke-width="2.5"/>`; }
function tubes(x0, x1, y0, rows, cols, col) { let s = ''; for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) s += `<circle cx="${x0 + (x1 - x0) * c / (cols - 1)}" cy="${y0 + r * 11}" r="4" fill="none" stroke="${col}" stroke-width="1.8"/>`; return s; }

function sym(t, k) {
  switch (t) {
    case 'mn': case 'mnd':
      if (k === 'nk') return sym('mnk') + `<path d="M-48,${t === 'mnd' ? 0 : 8}H-42" stroke="${SK}" stroke-width="3"/>` + (t === 'mnd' ? `<path d="M44,0H48M0,44V48" stroke="${SK}" stroke-width="3"/>` : '');
      if (k === 'roto' || k === 'inv') return `<rect x="-32" y="-44" width="64" height="88" rx="26" fill="#37474f" stroke="#263238" stroke-width="2"/><rect x="-22" y="-36" width="44" height="26" rx="6" fill="#b07d3a"/>` +
        [-16, -8, 0, 8, 16].map(x => `<path d="M${x},-34v22" stroke="#7a5426" stroke-width="2"/>`).join('') +
        `<g transform="translate(0,16)"><circle r="20" fill="#eceff1" stroke="#90a4ae" stroke-width="2"/>${blades(16)}</g>${k === 'inv' ? '<text y="-40" text-anchor="middle" font-size="10" font-weight="700" fill="#fff">INV</text>' : ''}`;
      if (k === 'tl') return `<path d="M-42,46V4A42,42 0 0 1 42,4V46Z" fill="#f5f7f9" stroke="${SK}" stroke-width="2.5"/><g transform="translate(0,12)">${blades(22)}</g>`;
      return `<circle r="44" fill="#e8edf2" stroke="${SK}" stroke-width="2.5"/>${blades(34)}<circle cx="34" cy="-34" r="6" fill="#2e7d32"/>`;
    case 'mnr':
      return `<rect x="-55" y="-42" width="30" height="80" rx="14" fill="#f5f7f9" stroke="${SK}" stroke-width="2.5"/><path d="M-53,22H-27V24A13,12 0 0 1 -53,24Z" fill="#a5d6a7" opacity=".7"/>` +
        `<path d="M-40,-50V-42M-40,38V44H-12V30H-7" stroke="${SK}" stroke-width="3" fill="none"/>` +
        `<rect x="-7" y="-44" width="64" height="88" rx="26" fill="#37474f" stroke="#263238" stroke-width="2"/><rect x="3" y="-36" width="44" height="26" rx="6" fill="#b07d3a"/>` +
        [9, 17, 25, 33, 41].map(x => `<path d="M${x},-34v22" stroke="#7a5426" stroke-width="2"/>`).join('') +
        `<path d="M25,-50V-44" stroke="${SK}" stroke-width="3"/><g transform="translate(25,16)"><circle r="20" fill="#eceff1" stroke="#90a4ae" stroke-width="2"/>${blades(16)}</g>` +
        (k === 'inv' ? '<text x="25" y="-40" text-anchor="middle" font-size="10" font-weight="700" fill="#fff">INV</text>' : '');
    case 'mnk':
      return `<rect x="-42" y="-46" width="58" height="80" rx="8" fill="#cfd8dc" stroke="${SK}" stroke-width="2.5"/>` + [-34, -24, -14, -4, 6].map(x => `<path d="M${x},-40v68" stroke="#90a4ae" stroke-width="2"/>`).join('') +
        `<rect x="10" y="-30" width="34" height="58" rx="6" fill="#eceff1" stroke="${SK}" stroke-width="2.5"/><g transform="translate(27,-2)"><circle r="13" fill="#fff" stroke="${SK}" stroke-width="1.5"/>${blades(11)}</g>` +
        `<rect x="-46" y="34" width="92" height="10" rx="3" fill="#90a4ae"/><circle cx="36" cy="20" r="4" fill="#fb8c00"/>`;
    case 'mnlt':
      return `<rect x="-75" y="-24" width="62" height="48" rx="8" fill="#eceff1" stroke="${SK}" stroke-width="2.5"/><text x="-44" y="4" text-anchor="middle" font-size="10" font-weight="700" fill="#37474f">ĐỘNG CƠ</text>` +
        `<path d="M-13,0H0" stroke="${SK}" stroke-width="5"/><g transform="translate(30,0)"><circle r="40" fill="#f5f7f9" stroke="${SK}" stroke-width="2.5"/>${[0, 45, 90, 135, 180, 225, 270, 315].map(a => `<path d="M0,0L30,0" stroke="#37474f" stroke-width="3" transform="rotate(${a})"/>`).join('').replace(/^/, '<g class="rot">') + '</g>'}<circle r="6" fill="#37474f"/></g>`;
    case 'dn': {
      const body = k === 'nat' ? '' : `<rect x="-150" y="-30" width="300" height="60" rx="6" fill="#fff6f0" stroke="#90a4ae" stroke-width="2"/>` + [...Array(28)].map((_, i) => `<path d="M${-142 + i * 10.5},-26v52" stroke="#e0e5ea" stroke-width="1.5"/>`).join('');
      const fans = k === 'nat' ? '' : fan(-70, -64, 26) + fan(70, -64, 26);   // mỗi dàn ngưng 2 quạt
      return body + `<path d="M-150,-16H-140" stroke="#e53935" stroke-width="4"/>` + coil(-140, -138, 138, -16, 3, 16, '#f0892c') + `<path d="M138,16H150" stroke="#f2b01e" stroke-width="4"/>` + fans + (k === 'nat' ? '' : arrowsUp([-110, -30, 30, 110], 46));
    }
    case 'dnv':
      return `<rect x="-120" y="-125" width="240" height="250" rx="6" fill="#eef6fb" stroke="#90a4ae" stroke-width="2"/>${fan(0, 0, 90, 'fan')}` +
        `<path d="M80,-125V-100" stroke="#e53935" stroke-width="9"/><g opacity=".9">${coil(80, 95, -95, -100, 8, 26, '#f0892c', 9, 0)}</g><path d="M0,82V125" stroke="#f2b01e" stroke-width="9"/>`;
    case 'dbh': {
      const DBHST = `<path d="M-140,-14H-130" stroke="#16a06a" stroke-width="4"/>`, FANS2 = fan(-70, -58, 24) + fan(70, -58, 24);   // mỗi dàn lạnh 2 quạt
      if (k === 'indoor') return `<rect x="-140" y="-30" width="280" height="60" rx="8" fill="#f2f8fd" stroke="#90a4ae" stroke-width="2"/>` + coil(130, 130, -130, 14, 3, -14, '#1e88e5') + DBHST + FANS2 +
        `<path d="M-120,40H120" stroke="#90a4ae" stroke-width="3"/>` + [-90, -45, 0, 45, 90].map(x => `<path d="M${x - 8},52l16,14" stroke="#78909c" stroke-width="5" stroke-linecap="round"/>`).join('') + arrowsDown([-110, -55, 0, 55, 110], 70);
      if (k === 'khay') return `<rect x="-140" y="-30" width="280" height="60" rx="4" fill="#e3f2fd" stroke="#90a4ae" stroke-width="2"/>` +
        [...Array(9)].map((_, i) => `<path d="M${-120 + i * 30},-26v52" stroke="#1e88e5" stroke-width="4"/>`).join('') +
        `<path d="M140,14H-120" stroke="#1e88e5" stroke-width="4"/><path d="M-140,-14H120" stroke="#16a06a" stroke-width="4"/>` +
        `<g class="ice">${[...Array(16)].map((_, i) => `<rect x="${-133 + (i % 8) * 33}" y="${-24 + Math.floor(i / 8) * 26}" width="20" height="18" rx="3" fill="#e1f5fe" stroke="#81d4fa"/>`).join('')}</g>`;
      if (k === 'tu') return `<rect x="-140" y="-30" width="280" height="60" rx="4" fill="none" stroke="#90a4ae" stroke-width="1.5" stroke-dasharray="4 4"/>` + coil(130, 130, -130, 14, 3, -14, '#1e88e5') + DBHST + fan(-70, -52, 20) + fan(70, -52, 20);
      const fans = k === 'kho' ? fan(-60, 62, 22) + fan(60, 62, 22) : FANS2;
      return `<rect x="-140" y="-30" width="280" height="60" rx="6" fill="#eaf3fb" stroke="#90a4ae" stroke-width="2"/>` + [...Array(26)].map((_, i) => `<path d="M${-132 + i * 10.5},-26v52" stroke="#d9e4ee" stroke-width="1.5"/>`).join('') +
        coil(130, 130, -130, 14, 3, -14, '#1e88e5') + DBHST + fans + (k === 'kho' ? '' : arrowsDown([-100, -35, 35, 100], 36));
    }
    case 'dbk':
      return `<rect x="-140" y="-35" width="280" height="70" rx="6" fill="#eaf3fb" stroke="#90a4ae" stroke-width="2"/>` + coil(-140, -132, 50, -16, 4, 32 / 3, '#1e88e5') + `<path d="M-140,16H-132" stroke="#16a06a" stroke-width="4"/>` +
        `<rect x="66" y="-31" width="70" height="62" rx="4" fill="#fff" stroke="#90a4ae"/>${fan(101, -13, 13)}${fan(101, 15, 13)}`;
    case 'dbe': {  // dàn bay hơi trong buồng – ống xoắn đi từ dưới lên, ra ở trên rồi xuống cửa ra (như sơ đồ ET 422)
      const R = 'a15,15 0 0 0 0,-30', Lb = 'a15,15 0 0 1 0,-30';
      const d = `M-140,110V60H50${R}H-110${Lb}H50${R}H-110${Lb}H90V110`;
      return `<rect x="-170" y="-110" width="340" height="220" rx="8" fill="#e8f2fb" stroke="${SK}" stroke-width="2"/>` +
        `<path d="${d}" stroke="#90a4ae" stroke-width="11" fill="none" opacity=".55"/><path d="${d}" stroke="#1e88e5" stroke-width="7" fill="none"/>` +
        `<path d="M90,-60V110" stroke="#16a06a" stroke-width="7" fill="none"/>${fan(132, -10, 30)}` +
        (k === 'heat' ? `<path d="M-110,88l8,-10l8,10l8,-10l8,10l8,-10l8,10l8,-10l8,10l8,-10l8,10l8,-10l8,10l8,-10l8,10" stroke="#e57373" stroke-width="2.5" fill="none"/><text x="10" y="92" font-size="9" fill="#c62828">điện trở xả đá</text>` : '');
    }
    case 'bc': return `<rect x="-27" y="-55" width="54" height="110" rx="27" fill="#f5f7f9" stroke="${SK}" stroke-width="2.5"/><path d="M-25,0H25V28A25,25 0 0 1 -25,28Z" fill="#f2c46d" opacity=".9"/>`;
    case 'btl': return `<rect x="-22" y="-42" width="44" height="84" rx="20" fill="#f5f7f9" stroke="${SK}" stroke-width="2.5"/><path d="M-20,24H20V22A20,18 0 0 1 -20,22Z" fill="#a5d6a7" opacity=".7"/><path d="M-8,-30V24M8,-30V24" stroke="#90a4ae" stroke-width="1.5"/>`;
    case 'td': case 'tdr': return `<rect x="-25" y="-50" width="50" height="100" rx="22" fill="#eceff1" stroke="${SK}" stroke-width="2.5"/><path d="M-23,22H23V28A22,20 0 0 1 -23,28Z" fill="#a1887f"/>`;
    case 'bgn': return `<rect x="-25" y="-43" width="50" height="86" rx="23" fill="#f5f7f9" stroke="${SK}" stroke-width="2.5"/>`;
    case 'pl': return `<path d="M-28,0H28" stroke="${SK}" stroke-width="2.5"/><rect x="-20" y="-11" width="40" height="22" rx="11" fill="#b0bec5" stroke="${SK}" stroke-width="2"/><path d="M-8,0H8M3,-4L8,0L3,4" stroke="#37474f" stroke-width="1.8" fill="none"/>`;
    case 'kxl': return `<path d="M-16,0H16" stroke="${SK}" stroke-width="2.5"/><circle r="12" fill="#ffca28" stroke="#c69200" stroke-width="2.5"/><circle r="5" fill="#fff8e1"/>`;
    case 'sv': return stubs(44) + bowtie() + `<path d="M0,0V-10" stroke="${SK}" stroke-width="2"/><rect x="-10" y="-24" width="20" height="15" rx="2" fill="${k === 'gas' ? '#b0bec5' : '#2e7d32'}" stroke="${SK}"/><text y="-16.5" dominant-baseline="central" text-anchor="middle" font-size="8" font-weight="700" fill="#fff">${k === 'gas' ? 'HG' : 'SV'}</text>`;
    case 'txv': return stubs(50) + bowtie('#4caf50') + `<path d="M0,0V-8" stroke="${SK}" stroke-width="2"/><path d="M-11,-8A11,10 0 0 1 11,-8Z" fill="#fff" stroke="${SK}" stroke-width="2"/><path d="M11,-12Q24,-16 24,-4V14" stroke="#8d6e63" stroke-width="1.6" fill="none" stroke-dasharray="3 2"/><rect x="19" y="14" width="10" height="9" rx="2" fill="#8d6e63"/>`;
    case 'om': return `<path d="M-35,0H-26${[...Array(6)].map(() => 'a5,14 0 1 1 9,0').join('')}H35" stroke="#e0a100" stroke-width="3" fill="none"/>`;
    case 'eev': return stubs(50) + bowtie() + `<path d="M0,0V-12" stroke="${SK}" stroke-width="2"/><rect x="-14" y="-28" width="28" height="18" rx="3" fill="#8d6e63" stroke="#5d4037"/><text y="-19" dominant-baseline="central" text-anchor="middle" font-size="9" fill="#fff" font-weight="700">EEV</text>`;
    case 'eev3': return `<circle r="22" fill="#e0f2f1" stroke="${SK}" stroke-width="2.5"/><path d="M0,0L-14,-6" stroke="#37474f" stroke-width="3"/><circle cx="-16" cy="0" r="5" fill="#1e88e5"/><circle cx="0" cy="-16" r="5" fill="#b0bec5"/><text x="-12" y="14" font-size="9" font-weight="700" fill="#1565c0">F</text><text x="5" y="-6" font-size="9" font-weight="700" fill="#455a64">R</text>`;
    case 'vmc': return `<path d="M-22,0H22" stroke="${SK}" stroke-width="2.5"/><path d="M-10,-11L10,0L-10,11Z" fill="#fff" stroke="${SK}" stroke-width="2"/><path d="M12,-12V12" stroke="${SK}" stroke-width="3"/>`;
    case 'v2': case 'v3': return `<path d="M-20,0H20" stroke="${SK}" stroke-width="2.5"/><rect x="-13" y="-11" width="26" height="22" rx="3" fill="#eceff1" stroke="${SK}" stroke-width="2"/><rect x="-6" y="-17" width="12" height="6" fill="#90a4ae"/>` + (t === 'v3' ? `<circle cx="10" cy="12" r="4" fill="#42a5f5"/>` : '');
    case 'kv': return stubs(46) + bowtie(k === 'EPR' ? '#ef9a9a' : k === 'ΔP' ? '#bbdefb' : '#c8e6c9') + `<path d="M0,0V-8" stroke="${SK}" stroke-width="2"/><path d="M-11,-8A11,10 0 0 1 11,-8Z" fill="#fff" stroke="${SK}" stroke-width="2"/><text y="24" text-anchor="middle" font-size="9.5" font-weight="700" fill="#0b4f8a">${k || ''}</text>`;
    case 'os': return `<path d="M-40,0H-32q5,-12 10,0t10,0t10,0t10,0t10,0t10,0H40" stroke="#e53935" stroke-width="3.5" fill="none"/>`;
    case 'kx': return `<path d="M-34,-8L-26,10H26L34,-8Z" fill="#e3f2fd" stroke="${SK}" stroke-width="2"/><path d="M-40,0H40" stroke="#e53935" stroke-width="3"/>`;
    case 'lk': return `<path d="M-25,0H25" stroke="${SK}" stroke-width="2.5"/><rect x="-16" y="-8" width="32" height="16" rx="3" fill="#e3f2fd" stroke="${SK}" stroke-width="2"/><path d="M-2,-5L4,0L-2,5Z" fill="#e53935"/>`;
    case 'tln': return `<path d="M-25,0H-10V16A10,10 0 0 0 10,16V0H25" stroke="${SK}" stroke-width="5" fill="none"/>`;
    case 'bom': return `<path d="M-26,0H-20M20,0H26" stroke="${SK}" stroke-width="2.5"/><circle r="20" fill="#f5f7f9" stroke="${SK}" stroke-width="2.5"/>${blades(15)}<path d="M-10,20H10" stroke="#90a4ae" stroke-width="4"/>`;
    case 'hn': return `<rect x="-95" y="-13" width="190" height="26" rx="13" fill="#b39ddb" stroke="${SK}" stroke-width="2"/><path d="M-80,0H80" stroke="#7e57c2" stroke-width="2"/>`;
    case 'hnv': return `<rect x="-20" y="-80" width="40" height="160" rx="6" fill="none" stroke="#78909c" stroke-width="1.5" stroke-dasharray="5 4"/><path d="M-10,-80V80" stroke="#f2b01e" stroke-width="3"/><path d="M10,-80V80" stroke="#16a06a" stroke-width="3"/>`;
    case 'omh': return `<path d="M10,-100V100" stroke="#16a06a" stroke-width="5"/><path d="M-10,100V72${[...Array(16)].map(() => 'a14,5 0 1 1 0,-9').join('')}V-100" stroke="#e0a100" stroke-width="3" fill="none"/>`;
    case 'tbnb': return `<rect x="-80" y="-100" width="160" height="200" rx="12" fill="#eef2f7" stroke="${SK}" stroke-width="2.5"/><rect x="-66" y="-80" width="56" height="160" rx="6" fill="#fbe9e7" stroke="#90a4ae"/><rect x="10" y="-80" width="56" height="160" rx="6" fill="#e3f2fd" stroke="#90a4ae"/>` +
      [-56, -46, -36, -26, -16].map(x => `<path d="M${x},-76V76" stroke="#e57373" stroke-width="2"/>`).join('') + [20, 30, 40, 50, 60].map(x => `<path d="M${x},-76V76" stroke="#64b5f6" stroke-width="2"/>`).join('') +
      `<path d="M-6,-20h12m-4,-4l4,4l-4,4M-6,20h12m-4,-4l4,4l-4,4" stroke="#fb8c00" stroke-width="2" fill="none"/>`;
    case 'btg': return `<rect x="-50" y="-100" width="100" height="200" rx="40" fill="#f5f7f9" stroke="${SK}" stroke-width="2.5"/><path d="M-48,-10H48V60A48,40 0 0 1 -48,60Z" fill="#f2c46d" opacity=".85"/>` +
      `<path d="M50,20H-30L30,30L-30,40L30,50L-30,60H50" stroke="#f0892c" stroke-width="3" fill="none"/><path d="M-50,50H-20V70" stroke="#d6336c" stroke-width="3" fill="none"/>`;
    case 'ogh': case 'ogd': case 'ogc': case 'ogr': {
      const w = T[t].w, lab = {ogh: 'ỐNG GÓP HÚT', ogd: 'ỐNG GÓP ĐẨY', ogc: 'ỐNG GÓP NƯỚC CẤP', ogr: 'ỐNG GÓP NƯỚC HỒI'}[t];
      return `<rect x="${-w / 2}" y="-9" width="${w}" height="18" rx="9" fill="#cfd8dc" stroke="${SK}" stroke-width="2"/><text y="4" text-anchor="middle" font-size="10.5" font-weight="700" fill="#37474f">${lab}</text>`;
    }
    case 'bng': case 'bbh': {
      const b = t === 'bng';
      return `<rect x="-165" y="-38" width="330" height="76" rx="12" fill="#f3f5f8" stroke="${SK}" stroke-width="2.5"/><rect x="-180" y="-34" width="18" height="68" rx="5" fill="#dfe4ea" stroke="${SK}" stroke-width="2"/><rect x="162" y="-34" width="18" height="68" rx="5" fill="#dfe4ea" stroke="${SK}" stroke-width="2"/>` +
        [-20, -8, 4, 16].map(y => `<path d="M-160,${y}H160" stroke="${b ? '#7e57c2' : '#1e88e5'}" stroke-width="2.5" ${b ? '' : 'stroke-dasharray="10 4"'}/>`).join('') +
        (b ? `<path d="M-160,24H160V30A6,6 0 0 1 154,36H-154A6,6 0 0 1 -160,30Z" fill="#f2b01e"/>` : `<path d="M-160,-34H160" stroke="#1e88e5" stroke-width="2"/>`);
    }
    case 'tgn': return `<rect x="-80" y="-55" width="160" height="110" rx="4" fill="#eef2f7" stroke="${SK}" stroke-width="2.5"/><path d="M-70,-45H70V5H-70Z" fill="none" stroke="#90a4ae"/>` +
      [...Array(14)].map((_, i) => `<path d="M${-66 + i * 10},-43l8,46" stroke="#cfd8dc"/>`).join('') + `<rect x="-78" y="20" width="156" height="33" fill="#b39ddb" opacity=".6"/>` +
      `<path d="M-40,-55L-26,-75H26L40,-55Z" fill="#dfe4ea" stroke="${SK}" stroke-width="2"/>${fan(0, -64, 12)}` + arrowsUp([-15, 0, 15], -82);
    case 'ahu': return shell(120, 90, '#f1f8e9', 8) + `<rect x="-10" y="-34" width="36" height="68" fill="#e3f2fd" stroke="#90a4ae"/>` + [...Array(6)].map((_, i) => `<path d="M${-6 + i * 6},-32V32" stroke="#64b5f6"/>`).join('') + fan(-34, 0, 20) + `<text x="40" y="-30" text-anchor="middle" font-size="10" font-weight="700" fill="#33691e">AHU</text>`;
    case 'fcu': return shell(100, 44, '#f1f8e9', 8) + fan(-28, 0, 15) + `<rect x="-4" y="-16" width="44" height="32" fill="#e3f2fd" stroke="#90a4ae"/>` + [...Array(7)].map((_, i) => `<path d="M${i * 6},-14V14" stroke="#64b5f6"/>`).join('') + arrowsDown([-10, 20], 24);
    case 'htg': return shell(220, 100, '#fdf3f2') + tubes(-80, 80, -28, 2, 12, '#e57373') + `<path d="M-100,10H100V20A40,30 0 0 1 60,48H-60A40,30 0 0 1 -100,20Z" fill="#f39c12" opacity=".75"/><text y="-36" text-anchor="middle" font-size="11" font-weight="700" fill="#455a64">HTG</text>`;
    case 'bng2': return shell(200, 120, '#f3f5f8') + tubes(-70, 70, -20, 3, 9, '#16a06a') + `<path d="M-90,38H90V40A40,20 0 0 1 50,58H-50A40,20 0 0 1 -90,40Z" fill="#64b5f6" opacity=".7"/><text y="-42" text-anchor="middle" font-size="11" font-weight="700" fill="#455a64">BÌNH NGƯNG</text>`;
    case 'ltg': return shell(200, 120, '#f3f5f8') + tubes(-70, 70, -20, 3, 9, '#ef9a9a') + `<path d="M-90,22H90V40A40,20 0 0 1 50,58H-50A40,20 0 0 1 -90,40Z" fill="#f39c12" opacity=".7"/><text y="-42" text-anchor="middle" font-size="11" font-weight="700" fill="#455a64">LTG</text>`;
    case 'bbh2': return shell(200, 120, '#f3f5f8') + `<path d="M-80,-34H80" stroke="#64b5f6" stroke-width="4"/>` + tubes(-70, 70, -22, 3, 9, '#1e88e5') + `<path d="M-90,36H90V40A40,20 0 0 1 50,58H-50A40,20 0 0 1 -90,40Z" fill="#90caf9"/><text y="-42" text-anchor="middle" font-size="11" font-weight="700" fill="#455a64">BÌNH BAY HƠI</text>`;
    case 'bht': return shell(200, 120, '#f3f5f8') + `<path d="M-80,-34H80" stroke="#e8590c" stroke-width="4"/>` + tubes(-70, 70, -22, 3, 9, '#16a06a') + `<path d="M-90,30H90V40A40,20 0 0 1 50,58H-50A40,20 0 0 1 -90,40Z" fill="#f4d35e"/><text y="-42" text-anchor="middle" font-size="11" font-weight="700" fill="#455a64">BÌNH HẤP THỤ</text>`;
    case 'hthx': case 'lthx': return `<rect x="-80" y="-20" width="160" height="40" rx="8" fill="#eceff1" stroke="${SK}" stroke-width="2.5"/>` + [-40, 0, 40].map(x => `<path d="M${x},-18V18" stroke="#90a4ae"/>`).join('') + `<text y="5" text-anchor="middle" font-size="12" font-weight="700" fill="#37474f">${t === 'hthx' ? 'HTHX' : 'LTHX'}</text>`;
    case 'tn': return `<rect x="-70" y="-75" width="140" height="150" rx="6" fill="#eceff1" stroke="${SK}" stroke-width="2.5"/>` + [...Array(12)].map((_, i) => `<rect x="${-52 + (i % 3) * 38}" y="${-64 + Math.floor(i / 3) * 22}" width="26" height="12" rx="2" fill="#b0bec5"/>`).join('') + `<text y="34" text-anchor="middle" font-size="12" font-weight="700" fill="#37474f">TÒA NHÀ</text><text y="50" text-anchor="middle" font-size="10" fill="#546e7a">AHU / FCU</text>`;
  }
  return `<rect x="-30" y="-20" width="60" height="40" fill="#eee" stroke="${SK}"/>`;
}

// khoảng lùi nhãn khi biểu tượng có quạt / mũi tên gió phía dưới
const LBLX = {'dbh:': 26, 'dbh:kho': 52, 'dbh:indoor': 62, 'fcu:': 18, 'dn:': 24, 'dn:ac': 30, 'dn:tl': 30};

// ---------------- Kết xuất ----------------
function svgEl(tag, attrs, html) { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (html) e.innerHTML = html; return e; }
const L = {};
function initSvg() {
  cv.innerHTML = `<defs><pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20,0H0V20" fill="none" stroke="#edf1f6" stroke-width="1"/></pattern></defs>`;
  cv.appendChild(svgEl('rect', {x: -3000, y: -3000, width: 7500, height: 7000, fill: 'url(#grid)', id: 'bg'}));
  for (const k of ['zones', 'pipes', 'comps', 'ports', 'badges', 'temp']) L[k] = cv.appendChild(svgEl('g', {id: 'L_' + k}));
}
function wrap(s, n) {
  if (s.length <= n) return [s];
  const w = s.split(' '); let best = null;
  for (let i = 1; i < w.length; i++) { const a = w.slice(0, i).join(' '), b = w.slice(i).join(' '); const sc = Math.max(a.length, b.length); if (!best || sc < best[0]) best = [sc, a, b]; }
  return best ? [best[1], best[2]] : [s];
}
// chữ trong biểu tượng luôn đứng thẳng, không bị lật
function unrot(svg, r, f) {
  if (!r && !f) return svg;
  return svg.replace(/<text([^>]*)>/g, (m, a) => {
    const x = +(a.match(/\bx="([-\d.]+)"/) || [0, 0])[1], y = +(a.match(/\by="([-\d.]+)"/) || [0, 0])[1];
    return `<text${a} transform="translate(${x} ${y}) scale(${f ? -1 : 1} 1) rotate(${-r * 90}) translate(${-x} ${-y})">`;
  });
}
function usedPorts() { const s = new Set(); for (const p of A.pipes) { s.add(p.a); s.add(p.b); } return s; }
function render() {
  if (!S) return;
  L.zones.innerHTML = (S.zones || []).map(z => `<g class="zone"><rect x="${z[0]}" y="${z[1]}" width="${z[2]}" height="${z[3]}" rx="14"/>` + (z[5] === 'tl' ? `<text x="${z[0] + 10}" y="${z[1] + 18}">${esc(z[4])}</text>` : `<text x="${z[0] + z[2] - 10}" y="${z[1] + z[3] - 10}" text-anchor="end">${esc(z[4])}</text>`) + '</g>').join('');
  let hc = '', hp = '';
  const foc = stepFocus(), used = usedPorts();
  for (const id in A.placed) {
    const c = cdef(id), pc = A.placed[id], t = T[c.t], [w, h] = size(id);
    const cls = ['comp'];
    if (sel && sel.k === 'c' && sel.id === id) cls.push('sel');
    if (run && !(c.off || []).includes(mode)) cls.push('on');
    if (foc.comps.has(id)) cls.push('focus');
    const dimA = foc.comps.size && !foc.comps.has(id) ? ' opacity="0.3"' : '';
    hc += `<g class="${cls.join(' ')}" data-c="${id}"${dimA}>` +
      `<rect class="frame" x="${pc.x - w / 2 - 6}" y="${pc.y - h / 2 - 6}" width="${w + 12}" height="${h + 12}" rx="8"/>` +
      `<rect x="${pc.x - w / 2}" y="${pc.y - h / 2}" width="${w}" height="${h}" fill="transparent"/>` +
      `<g transform="translate(${pc.x},${pc.y}) rotate(${pc.r * 90}) scale(${(pc.f ? -1 : 1) * c.z},${c.z})">${unrot(sym(c.t, c.k), pc.r, pc.f)}</g></g>`;
    // nhãn
    const side = (pc.r % 2 === 1 && w <= 80) || c.lp;
    const lines = wrap(c.name, side ? 26 : 24);
    if (/^og/.test(c.t)) { /* ống góp: tên đã ghi trên thân */ } else if (side) {
      const lw = Math.max(...lines.map(l => l.length)) * 6.6, left = c.lp === 'l' || (c.lp !== 'r' && pc.x + w / 2 + 10 + lw > W);
      const lx = left ? pc.x - w / 2 - 10 : pc.x + w / 2 + 10;
      hc += `<text class="lbl" x="${lx}" y="${pc.y + 4 - (lines.length - 1) * 7}" text-anchor="${left ? 'end' : 'start'}"${dimA}>${lines.map((l, i) => `<tspan x="${lx}" dy="${i ? 14 : 0}">${esc(l)}</tspan>`).join('')}</text>`;
    } else hc += `<text class="lbl" x="${pc.x}" y="${pc.y + h / 2 + 15 + (pc.r === 0 ? (LBLX[c.t + ':' + (c.k || '')] || 0) * c.z : 0)}" text-anchor="middle"${dimA}>${lines.map((l, i) => `<tspan x="${pc.x}" dy="${i ? 14 : 0}">${esc(l)}</tspan>`).join('')}</text>`;
    // cửa ngoài (đầu ống nối ra ngoài hệ thống)
    for (const en in (t.ext || {})) {
      const q = t.ext[en], [ex, ey, d] = local(q, pc, c.z), v = DV[d];
      const x0 = pc.x + ex, y0 = pc.y + ey, x1 = x0 + v[0] * 34, y1 = y0 + v[1] * 34;
      const [ax, ay] = q[4] > 0 ? [x0 + v[0] * 6, y0 + v[1] * 6] : [x1, y1];
      const ang = Math.atan2(v[1], v[0]) * 180 / Math.PI + (q[4] > 0 ? 180 : 0);
      const anc = d === 'W' ? 'end' : d === 'E' ? 'start' : 'middle';
      const tx = x1 + v[0] * 4, ty = y1 + v[1] * 12 + (isH(d) ? 4 : 0);
      hc += `<g class="ext"><path d="M${x0},${y0}L${x1},${y1}" stroke="#37474f" stroke-width="8"/><path d="M${x0},${y0}L${x1},${y1}" stroke="${q[5]}" stroke-width="5"/><path d="M0,0L-9,-6L-9,6Z" fill="${q[5]}" transform="translate(${ax},${ay}) rotate(${ang})"/><text x="${tx}" y="${ty}" text-anchor="${anc}">${esc(q[3])}</text></g>`;
    }
    // cửa nối
    for (const pn in t.p) {
      const pi = portInfo(id, pn), ref = id + ':' + pn;
      const hint = res && res.hint && res.hint.includes(ref) ? ' hint' : '';
      const u = used.has(ref) ? ' used' : '';
      if (pi.span) {
        const hz = pi.d === 'N' || pi.d === 'S';
        hp += `<rect class="portw${hint}" data-c="${id}" data-p="${pn}" x="${hz ? pi.x - pi.span / 2 : pi.x - 4}" y="${hz ? pi.y - 4 : pi.y - pi.span / 2}" width="${hz ? pi.span : 8}" height="${hz ? 8 : pi.span}" rx="4"/>`;
      } else hp += `<circle class="port${u}${hint}" data-c="${id}" data-p="${pn}" cx="${pi.x}" cy="${pi.y}" r="6.5"/>`;
    }
  }
  L.comps.innerHTML = hc; L.ports.innerHTML = hp;
  // ống: viền tối – lõi màu theo trạng thái – dải trắng chạy theo chiều dòng
  let hpipe = '';
  const fl = flows();
  for (const p of A.pipes) {
    const g = pipeGeom(p); p._g = g;
    const f = fl[p.id], cls = ['pipe'];
    if (sel && sel.k === 'p' && sel.id === p.id) cls.push('sel');
    if (res && res.wrong.has(p.id)) cls.push('wrong');
    if (foc.pipes.has(p.id)) cls.push('focus');
    let col = '#cfd8dc', extra = '';
    if (f && f.off) cls.push('off');
    else if (f) {
      col = ST[f.code][1];
      if (f.stat) cls.push('stat');
      else {
        let pts = g.pts; if (!f.fwd) pts = pts.slice().reverse();
        extra = `<path class="flow" d="${pstr(pts)}" data-v="${ST[f.code][2]}"/>`;
      }
    }
    const wide = f && !f.off && WATER.test(f.code) ? ' wide' : '';
    const d = pstr(g.pts);
    hpipe += `<g class="${cls.join(' ')}${wide}" data-p="${p.id}"${foc.comps.size && !foc.pipes.has(p.id) ? ' opacity="0.3"' : ''}><path class="hit" d="${d}"/><path class="ol" d="${d}"/><path class="bd" d="${d}" style="stroke:${col}"/>${extra}</g>`;
  }
  L.pipes.innerHTML = hpipe;
  // điểm trạng thái (số thứ tự) khi vận hành
  let hb = '';
  for (const pt of statePoints(fl)) {
    const p = A.pipes.find(q => q.id === pt.pid), g = p && p._g; if (!g) continue;
    const [x, y] = midLong(g.pts);
    hb += `<g class="badge" data-n="${pt.n}" transform="translate(${x},${y})"${foc.comps.size && !foc.pipes.has(pt.pid) ? ' opacity="0.3"' : ''}><circle r="10.5" fill="#fff" stroke="${ST[pt.code][1]}" stroke-width="3"/><text dominant-baseline="central" text-anchor="middle">${pt.n}</text></g>`;
  }
  L.badges.innerHTML = hb;
  renderParams(fl);
  flowEls = [...L.pipes.querySelectorAll('.flow')].map(e => ({e, v: +e.dataset.v}));
  $('#cvWrap').classList.toggle('running', run);
  renderPalette();
}

// ---------------- Danh sách thiết bị ----------------
function full(id) { const u = usedPorts(); return A.placed[id] && Object.keys(T[cdef(id).t].p).every(pn => u.has(id + ':' + pn)); }
function renderPalette() {
  const grp = {chinh: 'Thiết bị chính', phu: 'Thiết bị phụ'};
  let h = `<h3>Thiết bị – ${esc(S.name)}</h3><div class="k" style="font-size:12px;color:#5f6f81">Các thiết bị đã có sẵn trên sơ đồ: kéo để sắp xếp, xoay (R), lật (F), rồi nối ống. Nhấp tên để tìm thiết bị. Dấu ✓: thiết bị đã nối đủ các cửa.</div>`;
  for (const g in grp) {
    const items = S.clist.filter(c => c.cat === g);
    if (!items.length) continue;
    h += `<div class="pg">${grp[g]} (${items.length})</div>`;
    for (const c of items) {
      const t = T[c.t], sc = Math.min(44 / (t.w + 20), 32 / (t.h + 40), 0.6);
      h += `<div class="pi${full(c.id) ? ' used' : ''}${sel && sel.k === 'c' && sel.id === c.id ? ' on' : ''}" data-c="${c.id}" title="${esc(FUNC[c.t] || c.name)}"><svg viewBox="-23 -17 46 34"><g transform="scale(${sc.toFixed(3)})">${sym(c.t, c.k)}</g></svg><span class="nm">${esc(c.name)}</span></div>`;
    }
  }
  $('#palette').innerHTML = h;
}

// ---------------- Khung thông tin ----------------
function showInfo() {
  let h = '<h3>Thông tin</h3>';
  if (!sel) {
    h += `<p class="k">Chọn một thiết bị hoặc một đoạn ống để xem chức năng, các cửa nối và trạng thái môi chất.</p>`;
    if (run) h += `<p>Hệ thống đang vận hành – rà chuột hoặc nhấp vào đoạn ống, số thứ tự điểm để xem trạng thái môi chất, áp suất, nhiệt độ. Bảng thông số ở dưới sơ đồ.</p>`;
    else h += `<p class="k">Rà chuột lên thiết bị để xem chức năng; lên cửa nối để xem tên cửa.</p>`;
  } else if (sel.k === 'c') {
    const c = cdef(sel.id), t = T[c.t];
    h += `<p><b>${esc(c.name)}</b></p><p>${esc(FUNC[c.t] || '')}</p><table>`;
    const used = usedPorts();
    for (const pn in t.p) h += `<tr><td>${esc(t.p[pn][3])}</td><td>${used.has(sel.id + ':' + pn) ? '✔ đã nối' : '○ chưa nối'}</td></tr>`;
    h += '</table>';
  } else {
    const p = A.pipes.find(q => q.id === sel.id);
    if (p) {
      h += `<p><b>Đoạn ống</b></p><p>${esc(portName(p.a))}<br>↔ ${esc(portName(p.b))}</p>`;
      const f = flows()[p.id];
      if (f && !f.off) {
        const v = lvVal(f.lv);
        h += `<p>${stateHtml(f, f.stat ? null : stVal(f))}${f.stat ? ' – <i>không lưu động</i>' : ''}</p>`;
        if (v) h += `<p class="k">Mức áp suất – ${v}</p>`;
      } else if (f && f.off) h += `<p class="k">Ở chế độ này không có môi chất lưu động.</p>`;
      h += `<p class="k">Nhấp đúp vào ống hoặc nhấn Delete để xóa; kéo đoạn giữa để chỉnh đường ống.</p>`;
    }
  }
  $('#info').innerHTML = h;
}
function portName(ref) { const [c, p] = ref.split(':'); const cd = cdef(c); return cd ? cd.name + ' – ' + T[cd.t].p[p][3] : ref; }
function gd() { return DATA[S.id].d[gas]; }
function gname(g) { const x = DATA[S.id].gases.find(q => q[0] === g); return x ? x[1] : g; }
const bar = p => (p - 1.01325).toFixed(2).replace('-0.00', '0.00');
const num = (v, n = 1) => (+v).toFixed(n).replace('.', ',');
function pText(d) {
  if (d.kpa != null) return `${num(d.kpa, 2)} kPa tđ`;
  if (d.pg != null) return `${num(d.pg)} bar dư`;
  const pg = d.p - 1.01325;
  return pg < 0 ? `${num(d.p, 2)} bar tđ (chân không ${num(-pg * 100, 0)} kPa)` : `${num(pg, 2)} bar dư`;
}
function lvVal(lv) {
  const d = gd().lv[lv]; if (!d) return null;
  if (d.u === 'r') { const pg = d.p - 1.01325; return `${d.f}: P = ${pText(d)} (${(pg * 14.5038).toFixed(0)} psig) – nhiệt độ bão hòa ${num(d.t)} °C`; }
  if (d.u === 'w') return `Áp suất nước ≈ ${num(d.pg)} bar dư`;
  if (d.u === 'vac') return `Nước: P = ${num(d.kpa, 2)} kPa tuyệt đối – nhiệt độ bão hòa ${num(d.t)} °C`;
  return null;
}
function stKey(f) { return f.code + '/' + f.lv + (f.s ? '.' + f.s : ''); }
function stVal(f) { const st = gd().st, k = stKey(f); return st[mode + '|' + k] || st[k] || st[f.code + '/' + f.lv] || null; }
// các điểm trạng thái: mỗi trạng thái một số, đặt trên đoạn ống đầu tiên (theo thứ tự sơ đồ) mang trạng thái đó
function statePoints(fl) {
  if (!run) return [];
  const seen = new Map();
  const arr = Object.entries(fl).filter(([, f]) => !f.off && !f.stat).sort((a, b) => a[1].si - b[1].si);
  for (const [pid, f] of arr) { const k = stKey(f); if (!seen.has(k)) seen.set(k, {pid, code: f.code, f, k}); }
  let o = [...seen.values()];
  // đánh số như đồ thị lgP-h: điểm 1 là hơi hút về máy nén
  let li = -1; o.forEach((x, i) => { if (x.code === 'lv') li = i; });
  if (li > 0) o = o.slice(li).concat(o.slice(0, li));
  o.forEach((x, i) => x.n = i + 1);
  return o;
}
function midLong(pts) {
  let best = 0, m = pts[0];
  for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l > best) { best = l; m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; } }
  return m;
}
function stateHtml(f, v) {
  let h = `<span class="sw" style="background:${ST[f.code][1]}"></span><b>${esc(ST[f.code][0])}</b>`;
  if (!v) return h;
  h += `<br>P = ${pText(v)}${v.ts != null && v.p != null ? ` · t<sub>bh</sub> = ${num(v.ts)} °C` : ''}<br>t = ${num(v.t)} °C${v.x != null ? ` · x = ${num(v.x, 2)}` : ''}`;
  if (v.n) h += `<br><i>${esc(v.n)}</i>`;
  return h;
}
function renderParams(fl) {
  const el = $('#params'); if (!el) return;
  if (!run) { el.hidden = true; el.innerHTML = ''; return; }
  const pts = statePoints(fl), d = gd();
  let h = `<h3>Thông số môi chất khi vận hành – ${esc(gname(gas))}${S.modes ? ' – ' + esc(S.modes.find(m => m[0] === mode)[1]) : ''}</h3>`;
  const stg = (d.stg || []).filter(x => !x.m || x.m === mode);
  if (stg.length) {
    h += '<div class="kpi">';
    for (const x of stg) {
      const lo = d.lv[x.lo], hi = d.lv[x.hi];
      h += `<div><b>${esc(x.n)}</b> (${esc(lo.f)}): P<sub>0</sub> = ${pText(lo)}, t<sub>0</sub> = ${num(lo.t)} °C · P<sub>k</sub> = ${pText(hi)}, t<sub>k</sub> = ${num(hi.t)} °C · tỉ số nén π = P<sub>k</sub>/P<sub>0</sub> = ${num(x.pi, 2)}</div>`;
    }
    h += '</div>';
  }
  h += '<table class="pt"><tr><th>Điểm</th><th>Trạng thái môi chất</th><th>Áp suất P</th><th>Nhiệt độ t (°C)</th><th>t bão hòa (°C)</th><th>Ghi chú</th></tr>';
  for (const pt of pts) {
    const v = stVal(pt.f);
    h += `<tr data-n="${pt.n}"><td><span class="bn" style="border-color:${ST[pt.code][1]}">${pt.n}</span></td><td><span class="sw" style="background:${ST[pt.code][1]}"></span>${esc(ST[pt.code][0])}</td>` +
      (v ? `<td>${pText(v)}</td><td><b>${num(v.t)}</b></td><td>${v.ts != null ? num(v.ts) : '–'}</td><td>${esc(v.n || '')}</td>` : '<td colspan="4">–</td>') + '</tr>';
  }
  h += '</table><p class="k">Số liệu tính bằng CoolProp với t<sub>0</sub>, t<sub>k</sub> của hệ thống, độ quá nhiệt hơi hút ' + (S.id === 'hap_thu' ? '– (máy hấp thụ: số liệu tham khảo của chiller hấp thụ hai cấp)' : '5 – 8 K, nén đoạn nhiệt hiệu suất 0,7, tiết lưu đẳng entanpi') + '. Áp suất dư = áp suất tuyệt đối − 1,013 bar. Rà chuột lên ống hoặc số thứ tự để xem nhanh.</p>';
  el.innerHTML = h; el.hidden = false;
}
// ---------------- Chú thích nhanh khi rà chuột ----------------
function tipFor(t) {
  if (!S || !t || !t.closest) return null;
  const bd = t.closest('.badge');
  if (bd) { const pt = statePoints(flows()).find(q => q.n === +bd.dataset.n); if (pt) return `<b>Điểm ${pt.n}</b><br>` + stateHtml(pt.f, stVal(pt.f)); }
  const port = t.closest('.port,.portw');
  if (port) { const c = cdef(port.dataset.c); return `<b>${esc(c.name)}</b><br>${esc(T[c.t].p[port.dataset.p][3])}`; }
  const comp = t.closest('.comp');
  if (comp) { const c = cdef(comp.dataset.c); return `<b>${esc(c.name)}</b><br>${esc(FUNC[c.t] || '')}`; }
  const pipe = t.closest('.pipe');
  if (pipe) {
    const p = A.pipes.find(q => q.id === pipe.dataset.p); if (!p) return null;
    const f = flows()[p.id];
    let h = `<b>Đoạn ống</b><br><small>${esc(portName(p.a))} ↔ ${esc(portName(p.b))}</small>`;
    if (f && f.off) h += '<br><i>Ở chế độ này không có môi chất lưu động</i>';
    else if (f) h += '<br>' + stateHtml(f, stVal(f)) + (f.stat ? '<br><i>Môi chất đứng yên (nhánh không hoạt động)</i>' : '');
    return h;
  }
  return null;
}
function showTip(e) {
  const tip = $('#tip'); if (!tip) return;
  const h = drag || e.pointerType !== 'mouse' ? null : tipFor(e.target);
  if (!h) { tip.style.display = 'none'; return; }
  tip.innerHTML = h; tip.style.display = 'block';
  const wr = $('#cvWrap').getBoundingClientRect(), tw = tip.offsetWidth, th = tip.offsetHeight;
  let x = e.clientX - wr.left + 16, y = e.clientY - wr.top + 16;
  if (x + tw > wr.width - 4) x = e.clientX - wr.left - tw - 12;
  if (y + th > wr.height - 4) y = Math.max(4, e.clientY - wr.top - th - 12);
  tip.style.left = x + 'px'; tip.style.top = y + 'px';
}
// ---------------- Gas lạnh ----------------
function subText() {
  const def = DATA[S.id].gases[0][0];
  let s = S.sub;
  if (gas === def) return s;
  const [dh, dl] = def.split('/'), [nh, nl] = gas.split('/');
  if (dl) return s.split(dl).join('\u0001').split(dh).join(gname(nh)).split('\u0001').join(nl);
  s = s.split(dh).join(gname(gas));
  if (dh === 'R717') s = s.replace(' (NH3)', '');
  return s;
}
function setGas(g, quiet) {
  gas = DATA[S.id].d[g] ? g : DATA[S.id].gases[0][0];
  lsSet(KEY + 'gas_' + S.id, gas);
  $('#gasSel').value = gas;
  $('#sysSub').textContent = subText();
  if (!quiet) { render(); showInfo(); toast('Môi chất: ' + gname(gas) + (run ? ' – thông số vận hành đã cập nhật' : '')); }
}

// ---------------- Kiểm tra lắp ráp ----------------
function perms(arr) { if (arr.length <= 1) return [arr.slice()]; const o = []; arr.forEach((x, i) => perms(arr.filter((_, j) => j !== i)).forEach(r => o.push([x, ...r]))); return o; }
function mappings() {
  let maps = [{}];
  for (const g of S.eq || []) {
    const ps = perms(g), nm = [];
    for (const m of maps) for (const p of ps) { const o = {...m}; g.forEach((id, i) => o[id] = p[i]); nm.push(o); }
    maps = nm;
  }
  return maps;
}
const mp = (m, ref) => { const [c, p] = ref.split(':'); return (m[c] || c) + ':' + p; };
function evaluate() {
  const r = {wrong: new Set(), msgs: [], missPipe: [], match: {}, map: {}, ok: false};
  let best = null;
  for (const m of mappings()) {
    let good = 0; const match = {}, wrong = [];
    for (const p of A.pipes) {
      const k = pkey(mp(m, p.a), mp(m, p.b)), sp = S.keys.get(k);
      if (sp && match[sp.i] === undefined) { match[sp.i] = p.id; good++; } else wrong.push(p);
    }
    const sc = good - wrong.length;
    if (!best || sc > best.sc) best = {sc, m, match, wrong};
  }
  r.map = best.m; r.match = best.match;
  for (const p of best.wrong) {
    r.wrong.add(p.id);
    const a = mp(r.map, p.a), b = mp(r.map, p.b);
    let why = '';
    if (S.keys.get(pkey(a, b))) why = ' (trùng – đã có ống này)';
    else {
      for (const [x, y] of [[a, b], [b, a]]) {
        const [c, pn] = x.split(':');
        if (SWAP[pn] && S.keys.has(pkey(c + ':' + SWAP[pn], y))) { why = ` – có thể lắp ngược chiều «${cdef(c).name}»`; break; }
      }
    }
    r.msgs.push(`Nối sai: ${portName(p.a)} ↔ ${portName(p.b)}${why}`);
  }
  r.missPipe = S.pl.filter(p => r.match[p.i] === undefined);
  r.total = S.pl.length;
  r.good = Object.keys(r.match).length;
  r.ok = !r.wrong.size && !r.missPipe.length;
  return r;
}
function doCheck(silent) {
  res = evaluate();
  const exam = $('#exam').checked;
  let h = '';
  if (res.ok) {
    h = `<div class="card"><span class="ok">✔ Lắp ráp ĐÚNG nguyên lý – ${res.total}/${res.total} mối nối.</span> Bấm <b>▶ Vận hành</b> để xem môi chất tuần hoàn trong hệ thống.${exam ? `<div class="score">Điểm: 10/10</div>` : ''}</div>`;
    if (!done[S.id]) { done[S.id] = 1; lsSet('agvc_lr3_done', JSON.stringify(done)); renderMenu(); }
  } else {
    const score = Math.max(0, 10 * (res.good - res.wrong.size) / res.total);
    h = `<div class="card"><span class="err"><b>Chưa đúng.</b></span> Đúng ${res.good}/${res.total} mối nối; ${res.wrong.size} ống nối sai; còn thiếu ${res.missPipe.length} mối nối.${exam ? `<div class="score">Điểm: ${score.toFixed(1)}/10</div>` : ''}<ul>`;
    for (const m of res.msgs) h += `<li class="err">${esc(m)}</li>`;
    if (res.missPipe.length && !exam) h += `<li>Còn ${res.missPipe.length} mối nối chưa có – bấm 💡 Gợi ý để xem từng mối nối.</li>`;
    h += '</ul></div>';
  }
  $('#result').innerHTML = h;
  render(); showInfo();
  if (!silent) toast(res.ok ? 'Lắp ráp đúng!' : 'Chưa đúng – xem danh sách lỗi bên dưới sơ đồ');
}
function doHint() {
  res = evaluate();
  let msg = '';
  if (res.wrong.size) { const id = [...res.wrong][0]; sel = {k: 'p', id}; msg = res.msgs[0] + ' – hãy xóa ống này.'; res.hint = []; }
  else if (res.missPipe.length) {
    const inv = {}; for (const k in res.map) inv[res.map[k]] = k;
    const sp = res.missPipe[0];
    const a = mp(inv, sp.a), b = mp(inv, sp.b);
    res.hint = [a, b]; msg = `Nối: ${portName(a)} → ${portName(b)}`;
  } else msg = 'Đã lắp đúng – bấm Kiểm tra rồi Vận hành.';
  render(); showInfo(); toast('💡 ' + msg, 4500);
}

// ---------------- Vận hành ----------------
function flows() {
  const o = {};
  if (!run || !res || !res.ok) return o;
  for (const sp of S.pl) {
    const pid = res.match[sp.i]; if (!pid) continue;
    const p = A.pipes.find(q => q.id === pid); if (!p) continue;
    const f = parseSt(S, sp, mode);
    if (f.off) { o[pid] = {off: true}; continue; }
    const sameDir = mp(res.map, p.a) === sp.a;   // ống sinh viên có thể vẽ ngược chiều đặc tả
    o[pid] = {...f, fwd: sameDir !== f.rev, s: sp.opt.s || '', si: sp.i};
  }
  return o;
}
let flowEls = [], tPrev = 0, phase = 0;
function frame(ts) {
  const dt = Math.min(0.1, (ts - tPrev) / 1000 || 0); tPrev = ts;
  if (run) {
    phase += dt * 45 * speed;
    for (const f of flowEls) f.e.style.strokeDashoffset = (-phase * f.v).toFixed(1);
  }
  requestAnimationFrame(frame);
}

// ---------------- Từng bước nguyên lý ----------------
function stepList() { if (!S || !S.steps) return []; return Array.isArray(S.steps) ? S.steps : (S.steps[mode] || []); }
function stepFocus() {
  const o = {comps: new Set(), pipes: new Set()};
  if (stepIdx < 0 || !S) return o;
  const st = stepList()[stepIdx]; if (!st) return o;
  const inv = {}; if (res) for (const k in res.map) inv[res.map[k]] = k;
  const cid = inv[st[0]] || st[0];
  if (!A.placed[cid]) return o;
  o.comps.add(cid);
  for (const p of A.pipes) if (p.a.startsWith(cid + ':') || p.b.startsWith(cid + ':')) o.pipes.add(p.id);
  return o;
}
function renderSteps() {
  const L2 = stepList();
  let h = `<h3>Nguyên lý hoạt động từng bước${S.modes ? ' – ' + esc(S.modes.find(m => m[0] === mode)?.[1] || '') : ''}</h3>`;
  if (!res || !res.ok) h += `<div class="st">Lắp ráp đúng và bấm <b>Vận hành</b> để xem nguyên lý từng bước: thiết bị được tô sáng cùng giải thích quá trình môi chất đi qua.</div>`;
  else {
    const cur = L2[stepIdx];
    h += `<div class="st">${cur ? `<b>Bước ${stepIdx + 1}/${L2.length} – ${esc(cdef(cur[0]).name)}:</b> ${esc(cur[1])}` : 'Bấm <b>Bước tiếp ▶</b> để đi theo dòng môi chất qua từng thiết bị.'}</div>`;
    h += `<div class="nav"><button class="tb" id="sPrev">◀ Bước trước</button><button class="tb pri" id="sNext">Bước tiếp ▶</button><button class="tb" id="sOff">Tắt tô sáng</button></div>`;
    h += '<ol>' + L2.map((s, i) => `<li data-i="${i}" class="${i === stepIdx ? 'on' : ''}">${esc(cdef(s[0]).name)}</li>`).join('') + '</ol>';
  }
  $('#steps').innerHTML = h;
  const n = L2.length;
  $('#sPrev') && ($('#sPrev').onclick = () => { stepIdx = stepIdx <= 0 ? n - 1 : stepIdx - 1; renderSteps(); render(); });
  $('#sNext') && ($('#sNext').onclick = () => { stepIdx = (stepIdx + 1) % n; renderSteps(); render(); });
  $('#sOff') && ($('#sOff').onclick = () => { stepIdx = -1; renderSteps(); render(); });
  document.querySelectorAll('#steps li').forEach(li => li.onclick = () => { stepIdx = +li.dataset.i; renderSteps(); render(); });
}
function renderLegend() {
  if (!run) { $('#legend').innerHTML = `<span><i style="background:#cfd8dc;outline:2px solid #37474f"></i>Ống chưa có môi chất</span><span style="color:#5f6f81">Màu theo trạng thái môi chất hiện khi vận hành.</span>`; return; }
  const codes = new Set(); for (const sp of S.pl) { const f = parseSt(S, sp, mode); if (!f.off) codes.add(f.code); }
  let h = [...codes].map(c => `<span><i style="background:${ST[c][1]}"></i>${esc(ST[c][0])}</span>`).join('');
  if (S.pl.some(sp => parseSt(S, sp, mode).stat)) h += `<span><i style="background:#90a4ae;opacity:.55"></i>Mờ: có môi chất nhưng không lưu động</span>`;
  if (S.pl.some(sp => parseSt(S, sp, mode).off)) h += `<span><i style="background:#cfd8dc"></i>Nhánh không có dòng</span>`;
  $('#legend').innerHTML = h + `<span>Dải trắng chạy trên ống: chiều và tốc độ dòng</span>`;
}

// ---------------- Thao tác ----------------
function snapshot() { undo.push(JSON.stringify({placed: A.placed, pipes: A.pipes.map(stripG), seq: A.seq})); if (undo.length > 80) undo.shift(); }
function stripG(p) { const {_g, ...o} = p; return o; }
function save() { lsSet(KEY + S.id, JSON.stringify({placed: A.placed, pipes: A.pipes.map(stripG), seq: A.seq})); }
function changed() {
  res = null; if (run) stopRun(true);
  stepIdx = -1; save();
  $('#result').innerHTML = '';
  render(); showInfo(); renderSteps();
}
// bày sẵn các thiết bị trên sơ đồ (thứ tự xáo trộn, không theo đáp án)
function arrange() {
  let seed = [...S.id].reduce((a, ch) => (a * 31 + ch.charCodeAt(0)) >>> 0, 7);
  const rnd = () => (seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296;
  const eqp = S.clist.slice();
  for (let i = eqp.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [eqp[i], eqp[j]] = [eqp[j], eqp[i]]; }
  const rows = [[]]; let wsum = 0;
  for (const c of eqp) {
    const w = T[c.t].w * c.z + 70;
    if (wsum + w > W - 120 && rows[rows.length - 1].length) { rows.push([]); wsum = 0; }
    rows[rows.length - 1].push(c); wsum += w;
  }
  if (rows.length < 3 && eqp.length > 6) { const all = rows.flat(), k = Math.ceil(all.length / 3); rows.length = 0; for (let i = 0; i < all.length; i += k) rows.push(all.slice(i, i + k)); }
  const placed = {}, n = rows.length, top = 60, bot = H - 30;
  rows.forEach((row, ri) => {
    const yc = top + (ri + 0.5) * (bot - top) / n;
    const tw = row.reduce((a, c) => a + T[c.t].w * c.z, 0), gap = (W - 100 - tw) / (row.length + 1);
    let x = 50 + gap;
    for (const c of row) { const w = T[c.t].w * c.z; placed[c.id] = {x: Math.round((x + w / 2) / 10) * 10, y: Math.round(yc / 10) * 10, r: 0, f: 0}; x += w + gap; }
  });
  return placed;
}
function removePipe(id) { snapshot(); A.pipes = A.pipes.filter(p => p.id !== id); sel = null; changed(); }
function addPipe(a, b) {
  if (a === b) return;
  if (a.split(':')[0] === b.split(':')[0]) { toast('Không nối hai cửa của cùng một thiết bị'); return; }
  if (A.pipes.some(p => pkey(p.a, p.b) === pkey(a, b))) { toast('Hai cửa này đã được nối'); return; }
  snapshot();
  A.pipes.push({id: 'p' + (A.seq++), a, b});
  changed();
}
function resetPipesOf(id) { for (const p of A.pipes) if (p.a.startsWith(id + ':') || p.b.startsWith(id + ':')) { delete p.m; delete p.pts; } }
function rotateSel() { if (sel && sel.k === 'c') { snapshot(); const pc = A.placed[sel.id]; pc.r = (pc.r + 1) % 4; resetPipesOf(sel.id); changed(); } }
function flipSel() { if (sel && sel.k === 'c') { snapshot(); const pc = A.placed[sel.id]; pc.f = pc.f ? 0 : 1; resetPipesOf(sel.id); changed(); } }
function deleteSel() { if (!sel) return; if (sel.k === 'c') { toast('Thiết bị có sẵn trong bài lắp – chỉ xóa được ống nối'); return; } removePipe(sel.id); }
function solve() {
  snapshot();
  A.placed = {}; A.pipes = []; A.seq = 1;
  for (const c of S.clist) A.placed[c.id] = {x: c.x, y: c.y, r: c.r, f: c.f ? 1 : 0};
  for (const sp of S.pl) A.pipes.push({id: 'p' + (A.seq++), a: sp.a, b: sp.b, m: sp.opt.m, pts: sp.opt.pts});
  sel = null; changed(); doCheck(true); fit();
}
function clearAll() { snapshot(); A = {placed: arrange(), pipes: [], seq: 1}; sel = null; changed(); fit(); }
function startRun() {
  if (!res || !res.ok) doCheck(true);
  if (!res.ok) { toast('Hệ thống chưa lắp đúng – không thể vận hành. Xem danh sách lỗi.', 3500); return; }
  run = true; $('#btnRun').textContent = '■ Dừng'; $('#btnRun').className = 'tb stop';
  $('#modes').hidden = !S.modes; stepIdx = -1;
  render(); renderLegend(); renderSteps(); showInfo();
  toast('Hệ thống đang vận hành – màu ống theo trạng thái môi chất, dải trắng chạy theo chiều dòng');
}
function stopRun(quiet) {
  run = false; $('#btnRun').textContent = '▶ Vận hành'; $('#btnRun').className = 'tb go';
  stepIdx = -1; renderLegend(); if (!quiet) { render(); renderSteps(); showInfo(); }
}
function setMode(m) { mode = m; stepIdx = -1; document.querySelectorAll('#modes button').forEach(b => b.classList.toggle('on', b.dataset.m === m)); render(); renderLegend(); renderSteps(); showInfo(); }

// ---------------- Mở hệ thống ----------------
function openSys(id) {
  if (run) stopRun(true);
  S = SYS[id]; mode = S.modeIds[0]; res = null; sel = null; stepIdx = -1; undo = [];
  try { A = JSON.parse(lsGet(KEY + id) || 'null') || {placed: {}, pipes: [], seq: 1}; } catch (e) { A = {placed: {}, pipes: [], seq: 1}; }
  for (const k in A.placed) if (!S.cmap[k]) delete A.placed[k];
  if (S.clist.some(c => !A.placed[c.id])) { const fresh = arrange(); for (const c of S.clist) if (!A.placed[c.id]) A.placed[c.id] = fresh[c.id]; }
  A.pipes = A.pipes.filter(p => {
    const [ca, pa] = p.a.split(':'), [cb, pb] = p.b.split(':');
    return S.cmap[ca] && S.cmap[cb] && T[S.cmap[ca].t].p[pa] && T[S.cmap[cb].t].p[pb];
  });
  $('#home').hidden = true; $('#work').hidden = false;
  $('#gasSel').innerHTML = DATA[S.id].gases.map(g => `<option value="${esc(g[0])}">${esc(g[1])}</option>`).join('');
  $('#gasSel').disabled = DATA[S.id].gases.length < 2;
  setGas(lsGet(KEY + 'gas_' + id) || DATA[S.id].gases[0][0], true);
  $('#sysName').textContent = S.name; $('#sysSrc').textContent = 'Sơ đồ theo: ' + S.src;
  $('#principle').innerHTML = `<h3>Nguyên lý – ${esc(S.name)}</h3><p>${esc(S.desc)}</p>`;
  $('#modes').innerHTML = S.modes ? '<b style="font-size:12px">Chế độ:</b>' + S.modes.map(m => `<button data-m="${m[0]}" class="${m[0] === mode ? 'on' : ''}">${esc(m[1])}</button>`).join('') : '';
  $('#modes').hidden = !S.modes;
  document.querySelectorAll('#modes button').forEach(b => b.onclick = () => setMode(b.dataset.m));
  $('#result').innerHTML = '';
  try { history.replaceState(null, '', '#' + id); } catch (e) { /* trang nhúng */ }
  renderMenu(); fit(); render(); showInfo(); renderSteps(); renderLegend(); applyExam();
}
function renderMenu() {
  let h = '', g = '';
  for (const s of SYSTEMS) {
    if (s.grp !== g) { g = s.grp; h += `<div class="g">${esc(g)}</div>`; }
    h += `<button class="it${S && S.id === s.id ? ' on' : ''}" data-s="${s.id}">${done[s.id] ? '<span class="ok">✔</span>' : ''}${esc(s.name)}<small>${esc(s.sub.split('–')[0])}</small></button>`;
  }
  $('#menu').innerHTML = h;
  document.querySelectorAll('#menu .it').forEach(b => b.onclick = () => openSys(b.dataset.s));
}
function showHome() {
  if (run) stopRun(true);
  S = null; try { history.replaceState(null, '', location.pathname + location.search); } catch (e) { /* trang nhúng */ }
  $('#work').hidden = true; $('#home').hidden = false;
  let h = `<h2>Tổng hợp các hệ thống lạnh trong bộ phần mềm AGVC</h2><p>Chọn một hệ thống ở menu bên trái hoặc nhấp vào thẻ. Thiết bị và sơ đồ lấy theo ứng dụng mô phỏng tương ứng trên GitHub; các thiết bị có sẵn trên sơ đồ – kéo để sắp xếp, nối các cửa bằng ống, bấm <b>Kiểm tra</b> rồi <b>Vận hành</b> để xem môi chất tuần hoàn và nguyên lý từng bước.</p><div class="cards">`;
  for (const s of SYSTEMS) {
    const n = c => s.clist.filter(x => x.cat === c).length;
    h += `<div class="sc" data-s="${s.id}"><h3>${done[s.id] ? '✔ ' : ''}${esc(s.name)}</h3><div class="s">${esc(s.sub)}</div><div class="n">🔧 ${n('chinh')} thiết bị chính · ${n('phu')} thiết bị phụ · ${s.pl.length} mối nối${s.modes ? ' · ' + s.modes.length + ' chế độ' : ''}</div><div class="src">${esc(s.src)}</div></div>`;
  }
  h += `</div><h2 style="margin-top:14px">Bảng tổng hợp thiết bị</h2><table class="sum"><tr><th>Hệ thống</th><th>Thiết bị chính</th><th>Thiết bị phụ</th><th>Ứng dụng gốc</th></tr>`;
  for (const s of SYSTEMS) {
    const l = c => s.clist.filter(x => x.cat === c).map(x => esc(x.name)).join(', ');
    h += `<tr><td><b>${esc(s.name)}</b><br><small>${esc(s.sub)}</small></td><td>${l('chinh')}</td><td>${l('phu')}</td><td><small>${esc(s.src)}</small></td></tr>`;
  }
  h += '</table>';
  $('#home').innerHTML = h;
  document.querySelectorAll('#home .sc').forEach(c => c.onclick = () => openSys(c.dataset.s));
  $('#palette').innerHTML = '<h3>Thiết bị</h3><p style="color:#5f6f81">Chọn một hệ thống – các thiết bị chính, thiết bị phụ có sẵn trên sơ đồ.</p>';
  $('#info').innerHTML = '<h3>Cách dùng</h3><p>1. Chọn hệ thống – thiết bị có sẵn trên sơ đồ.<br>2. Kéo thiết bị sắp xếp đúng vị trí, xoay (R), lật (F) cho phù hợp.<br>3. Kéo từ cửa ○ đến cửa ○ để nối ống.<br>4. ✔ Kiểm tra → sửa lỗi → ▶ Vận hành.<br>5. Xem nguyên lý từng bước, đổi chế độ (nếu có).</p>';
  renderMenu();
}
function applyExam() {
  const ex = $('#exam').checked;
  $('#btnHint').style.display = ex ? 'none' : '';
  $('#btnSol').style.display = ex ? 'none' : '';
}

// ---------------- Toạ độ, thu phóng ----------------
function setVB() { cv.setAttribute('viewBox', `${vb.x} ${vb.y} ${vb.w} ${vb.h}`); }
function fit() { vb = {x: 0, y: 0, w: W, h: H}; setVB(); }
function zoom(f, cx, cy) {
  cx = cx ?? vb.x + vb.w / 2; cy = cy ?? vb.y + vb.h / 2;
  const nw = Math.max(400, Math.min(3000, vb.w * f)), k = nw / vb.w;
  vb = {x: cx - (cx - vb.x) * k, y: cy - (cy - vb.y) * k, w: nw, h: vb.h * k}; setVB();
}
function svgPt(e) { const p = cv.createSVGPoint(); p.x = e.clientX; p.y = e.clientY; return p.matrixTransform(cv.getScreenCTM().inverse()); }
let toastT = 0;
function toast(m, ms = 2500) { const t = $('#toast'); t.textContent = m; t.classList.add('show'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('show'), ms); }

// ---------------- Sự kiện chuột / cảm ứng ----------------
let drag = null;
cv.addEventListener('pointerdown', e => {
  if (!S || e.button > 0) return;
  const pt = svgPt(e);
  const port = e.target.closest('.port,.portw');
  if (port) {
    drag = {k: 'wire', from: port.dataset.c + ':' + port.dataset.p};
    drag.start = attach(portInfo(port.dataset.c, port.dataset.p), [pt.x, pt.y]);
    cv.setPointerCapture(e.pointerId); return;
  }
  const comp = e.target.closest('.comp');
  if (comp) {
    const id = comp.dataset.c; sel = {k: 'c', id};
    drag = {k: 'move', id, dx: pt.x - A.placed[id].x, dy: pt.y - A.placed[id].y, moved: false};
    cv.setPointerCapture(e.pointerId); render(); showInfo(); return;
  }
  const pipe = e.target.closest('.pipe');
  if (pipe) {
    const p = A.pipes.find(q => q.id === pipe.dataset.p);
    sel = {k: 'p', id: p.id};
    if (p._g) drag = {k: 'pipe', p, moved: false, axis: p._g.axis};
    cv.setPointerCapture(e.pointerId); render(); showInfo(); return;
  }
  sel = null; render(); showInfo();
  drag = {k: 'pan', cx: e.clientX, cy: e.clientY, vb0: {...vb}};
  cv.setPointerCapture(e.pointerId);
});
cv.addEventListener('pointermove', e => {
  if (!drag) return;
  const pt = svgPt(e);
  if (drag.k === 'move') {
    if (!drag.moved) { snapshot(); drag.moved = true; }
    const pc = A.placed[drag.id];
    pc.x = Math.max(20, Math.min(W - 20, Math.round((pt.x - drag.dx) / 10) * 10));
    pc.y = Math.max(20, Math.min(H - 20, Math.round((pt.y - drag.dy) / 10) * 10));
    for (const p of A.pipes) if (p.pts && (p.a.startsWith(drag.id + ':') || p.b.startsWith(drag.id + ':'))) delete p.pts;
    render();
  } else if (drag.k === 'wire') {
    L.temp.innerHTML = `<path d="M${drag.start[0]},${drag.start[1]}L${pt.x},${pt.y}" stroke="#1e88e5" stroke-width="4" stroke-dasharray="8 5" fill="none"/>`;
    document.querySelectorAll('.port.hov').forEach(x => x.classList.remove('hov'));
    const el = document.elementFromPoint(e.clientX, e.clientY);
    const tp = el && el.closest && el.closest('.port'); if (tp) tp.classList.add('hov');
  } else if (drag.k === 'pipe') {
    const p = drag.p;
    if (!drag.moved) { snapshot(); drag.moved = true; if (p.pts) { delete p.pts; p._g = pipeGeom(p); drag.axis = p._g.axis; } }
    if (!drag.axis) return;
    p.m = Math.round((drag.axis === 'x' ? pt.x : pt.y) / 5) * 5;
    render();
  } else if (drag.k === 'pan') {
    const r = cv.getBoundingClientRect(), k = vb.w / r.width;
    vb.x = drag.vb0.x - (e.clientX - drag.cx) * k; vb.y = drag.vb0.y - (e.clientY - drag.cy) * k; setVB();
  }
});
cv.addEventListener('pointerup', e => {
  if (!drag) return;
  if (drag.k === 'wire') {
    L.temp.innerHTML = '';
    const el = document.elementFromPoint(e.clientX, e.clientY);
    const tp = el && el.closest && el.closest('.port,.portw');
    if (tp) addPipe(drag.from, tp.dataset.c + ':' + tp.dataset.p);
  } else if ((drag.k === 'move' || drag.k === 'pipe') && drag.moved) changed();
  drag = null;
});
cv.addEventListener('dblclick', e => {
  const pipe = e.target.closest('.pipe'); if (pipe) { removePipe(pipe.dataset.p); return; }
  const comp = e.target.closest('.comp'); if (comp) { sel = {k: 'c', id: comp.dataset.c}; rotateSel(); }
});
cv.addEventListener('wheel', e => { if (!(e.ctrlKey || e.metaKey)) return; e.preventDefault(); const p = svgPt(e); zoom(e.deltaY > 0 ? 1.12 : 1 / 1.12, p.x, p.y); }, {passive: false});
document.addEventListener('keydown', e => {
  if (!S || /INPUT|TEXTAREA/.test(document.activeElement.tagName)) return;
  if (e.key === 'Delete' || e.key === 'Backspace') { e.preventDefault(); deleteSel(); }
  else if (e.key === 'r' || e.key === 'R') rotateSel();
  else if (e.key === 'f' || e.key === 'F') flipSel();
  else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') { e.preventDefault(); doUndo(); }
  else if (e.key === 'Escape') { sel = null; render(); showInfo(); }
});
function doUndo() { const s = undo.pop(); if (!s) { toast('Không còn thao tác để hoàn tác'); return; } A = JSON.parse(s); sel = null; res = null; if (run) stopRun(true); save(); $('#result').innerHTML = ''; render(); showInfo(); renderSteps(); }
// danh sách thiết bị: nhấp để chọn và làm nổi thiết bị trên sơ đồ
$('#palette').addEventListener('click', e => {
  const it = e.target.closest('.pi'); if (!it || !S || !A.placed[it.dataset.c]) return;
  sel = {k: 'c', id: it.dataset.c}; render(); showInfo();
});

// ---------------- Nút lệnh ----------------
$('#btnCheck').onclick = () => doCheck();
$('#btnHint').onclick = doHint;
$('#btnRun').onclick = () => run ? stopRun() : startRun();
$('#btnRot').onclick = rotateSel;
$('#btnFlip').onclick = flipSel;
$('#btnDel').onclick = deleteSel;
$('#btnUndo').onclick = doUndo;
$('#btnClear').onclick = clearAll;
$('#btnSol').onclick = solve;
$('#zIn').onclick = () => zoom(1 / 1.2); $('#zOut').onclick = () => zoom(1.2); $('#zFit').onclick = fit;
$('#spd').oninput = e => speed = +e.target.value;
$('#gasSel').onchange = e => setGas(e.target.value);
cv.addEventListener('pointermove', showTip);
cv.addEventListener('pointerleave', () => { $('#tip').style.display = 'none'; });
cv.addEventListener('pointerdown', () => { $('#tip').style.display = 'none'; }, true);
$('#btnHome').onclick = showHome;
$('#exam').onchange = () => { applyExam(); if (res) doCheck(true); };

// ---------------- Khởi động ----------------
initSvg();
const h0 = location.hash.slice(1);
if (SYS[h0]) openSys(h0); else showHome();
requestAnimationFrame(frame);
