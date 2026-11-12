'use strict';
// =====================================================================================
//  AGVC – LẮP RÁP HỆ THỐNG LẠNH : giao diện kéo thả, nối ống, kiểm tra, vận hành
// =====================================================================================
const W = 1500, H = 880, STUB = 16, NS = 'http://www.w3.org/2000/svg';
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));

// ---------------- Trạng thái môi chất ----------------
const ST = {
  hg: ['Hơi quá nhiệt cao áp (đầu đẩy)', '#e53935', 1.7],
  hl: ['Lỏng cao áp', '#fb8c00', 0.7],
  sc: ['Lỏng quá lạnh cao áp', '#f9a825', 0.7],
  lm: ['Hỗn hợp lỏng – hơi hạ áp (sau tiết lưu)', '#4fc3f7', 1.0],
  lv: ['Hơi hạ áp (hơi hút)', '#1e5bd6', 1.6],
  mv: ['Hơi quá nhiệt áp trung gian', '#d81b60', 1.5],
  ms: ['Hơi bão hòa áp trung gian', '#8e24aa', 1.4],
  mm: ['Hỗn hợp lỏng – hơi áp trung gian', '#ba68c8', 1.0],
  hgl: ['Hơi nóng xả sang phía hạ áp', '#ff8a80', 1.5],
  oil: ['Dầu bôi trơn hồi về', '#795548', 0.45],
  cw1: ['Nước giải nhiệt vào (≈ 30 °C)', '#26a69a', 0.9],
  cw2: ['Nước giải nhiệt ra (≈ 35 °C)', '#ec6f9b', 0.9],
  chw1: ['Nước lạnh cấp (7 °C)', '#00acc1', 0.9],
  chw2: ['Nước lạnh hồi (12 °C)', '#7fb3c8', 0.9],
  av: ['Hơi nước từ bình sinh hơi (phía cao áp)', '#e53935', 1.6],
  al: ['Nước ngưng (lỏng)', '#fb8c00', 0.7],
  am: ['Nước sau tiết lưu (lỏng – hơi)', '#4fc3f7', 1.0],
  avl: ['Hơi nước áp thấp (từ bình bay hơi)', '#1e5bd6', 1.6],
  dl: ['Dung dịch LiBr loãng', '#a1887f', 0.6],
  dd: ['Dung dịch LiBr đặc', '#5d4037', 0.6],
};
const GK = { // kiểu đồng hồ: màu, nhãn
  LP: ['#1565c0', 'LP'], HP: ['#c62828', 'HP'], MP: ['#8e24aa', 'MP'], CP: ['#1565c0', 'LP/HP'],
  W: ['#37474f', 'NƯỚC'], V: ['#00695c', 'kPa abs'],
};

// ---------------- Hình học các kiểu thiết bị (chưa xoay) ----------------
const inl = (w, h, a = 'Cửa vào', b = 'Cửa ra') => ({w, h, p: {i: [-w / 2, 0, 'W', a], o: [w / 2, 0, 'E', b]}});
const T = {
  mn: {w: 96, h: 96, p: {s: [-48, 24, 'W', 'Cửa hút'], d: [0, -48, 'N', 'Cửa đẩy']}},
  mnp: {w: 96, h: 96, p: {s: [-48, 24, 'W', 'Cửa hút'], d: [0, -48, 'N', 'Cửa đẩy'], p: [-48, -20, 'W', 'Ống nạp (phía hút)']}, svc: {p: 's'}},
  mnk: {w: 84, h: 96, p: {s: [0, 48, 'S', 'Cửa hút'], d: [0, -48, 'N', 'Cửa đẩy']}},
  mnlt: {w: 120, h: 84, p: {s: [-60, 10, 'W', 'Cửa hút'], d: [0, -42, 'N', 'Cửa đẩy']}},
  dn: {w: 150, h: 84, p: {i: [75, -26, 'E', 'Cửa vào (hơi nén)'], o: [-75, 26, 'W', 'Cửa ra (lỏng)']}},
  dbh: {w: 150, h: 84, p: {i: [-75, 26, 'W', 'Cửa vào (sau tiết lưu)'], o: [75, -26, 'E', 'Cửa ra (hơi)']}},
  bc: {w: 120, h: 54, p: {i: [-60, -10, 'W', 'Cửa vào lỏng'], o: [60, 10, 'E', 'Cửa ra lỏng']}},
  btl: {w: 56, h: 96, p: {i: [-28, -28, 'W', 'Cửa vào'], o: [28, -28, 'E', 'Cửa ra (về máy nén)']}},
  td: {w: 56, h: 96, p: {i: [-28, -20, 'W', 'Hơi nén vào'], o: [0, -48, 'N', 'Hơi ra'], r: [0, 48, 'S', 'Dầu hồi']}},
  bgn: {w: 56, h: 84, p: {p: [0, 42, 'S', 'Cửa nối']}},
  pl: inl(76, 30), kxl: inl(46, 40), sv: inl(54, 54), txv: inl(64, 60), om: inl(80, 36), eev: inl(56, 60),
  vmc: inl(54, 34), v2: inl(56, 44), kv: inl(56, 60), os: inl(90, 34), tln: inl(60, 44),
  bom: inl(64, 56, 'Cửa hút', 'Cửa đẩy'),
  v3: {w: 60, h: 48, p: {i: [-30, 0, 'W', 'Cửa nối ống dàn lạnh'], o: [30, 0, 'E', 'Cửa nối dàn nóng'], p: [0, 24, 'S', 'Cửa nạp gas']}, svc: {p: 'i'}},
  v4: {w: 96, h: 76, p: {D: [0, -38, 'N', 'D – từ máy nén'], S: [0, 38, 'S', 'S – về máy nén'], E: [-48, 10, 'W', 'E – phía dàn lạnh'], C: [48, 10, 'E', 'C – phía dàn nóng']}},
  hn: {w: 120, h: 70, p: {li: [-60, -18, 'W', 'Lỏng vào'], lo: [60, -18, 'E', 'Lỏng ra'], vi: [60, 18, 'E', 'Hơi hút vào'], vo: [-60, 18, 'W', 'Hơi hút ra']}},
  omh: {w: 120, h: 70, p: {ci: [-60, -18, 'W', 'Đầu vào ống mao'], co: [60, -18, 'E', 'Đầu ra ống mao'], si: [60, 18, 'E', 'Ống hút vào'], so: [-60, 18, 'W', 'Ống hút ra']}},
  tdn: {w: 120, h: 70, p: {li: [-60, -18, 'W', 'Dung dịch loãng vào'], lo: [60, -18, 'E', 'Dung dịch loãng ra'], di: [60, 18, 'E', 'Dung dịch đặc vào'], do: [-60, 18, 'W', 'Dung dịch đặc ra']}},
  tbnb: {w: 130, h: 96, p: {hi: [-40, -48, 'N', 'Tầng cao – vào (sau tiết lưu)'], ho: [40, -48, 'N', 'Tầng cao – hơi ra'], li: [40, 48, 'S', 'Tầng thấp – hơi nén vào'], lo: [-40, 48, 'S', 'Tầng thấp – lỏng ra']}},
  btg: {w: 100, h: 150, p: {hi: [50, 45, 'E', 'Hơi từ máy nén hạ áp'], ho: [25, -75, 'N', 'Hơi ra máy nén cao áp'], li: [-25, -75, 'N', 'Lỏng tiết lưu vào'], ci: [-50, -35, 'W', 'Ống xoắn – lỏng vào'], co: [-50, 5, 'W', 'Ống xoắn – lỏng ra']}},
  eev3: {w: 72, h: 64, p: {i: [-36, 0, 'W', 'Cửa vào lỏng'], f: [36, -18, 'E', 'Cửa ra F – ngăn đông'], r: [36, 18, 'E', 'Cửa ra R – ngăn mát']}},
  ogh: {w: 320, h: 26, p: {i: [-160, 0, 'W', 'Đầu vào hơi hút'], r: [160, 0, 'E', 'Cửa dầu hồi'], c: [0, -13, 'N', 'Nối cửa hút các máy nén', 260]}},
  ogd: {w: 320, h: 26, p: {o: [160, 0, 'E', 'Đầu ra hơi nén'], c: [0, 13, 'S', 'Nối cửa đẩy các máy nén', 260]}},
  refnet: {w: 60, h: 50, p: {m: [-30, 0, 'W', 'Ống chính'], b: [30, 0, 'E', 'Các ống nhánh', 40]}},
  bng: {w: 180, h: 76, p: {ri: [60, -38, 'N', 'Môi chất vào (hơi nén)'], ro: [-60, 38, 'S', 'Môi chất ra (lỏng)'], wi: [-90, 16, 'W', 'Nước giải nhiệt vào'], wo: [-90, -16, 'W', 'Nước giải nhiệt ra']}},
  bbh: {w: 180, h: 76, p: {ri: [-60, -38, 'N', 'Môi chất vào'], ro: [60, -38, 'N', 'Hơi môi chất ra'], wi: [-90, 16, 'W', 'Nước lạnh hồi vào'], wo: [-90, -16, 'W', 'Nước lạnh cấp ra']}},
  tgn: {w: 110, h: 120, p: {i: [55, -34, 'E', 'Nước nóng vào'], o: [55, 42, 'E', 'Nước mát ra']}},
  ahu: {w: 120, h: 76, p: {i: [-60, 0, 'W', 'Nước lạnh vào'], o: [60, 0, 'E', 'Nước lạnh ra']}},
  fcu: {w: 96, h: 56, p: {i: [-48, 0, 'W', 'Nước lạnh vào'], o: [48, 0, 'E', 'Nước lạnh ra']}},
  bsh: {w: 170, h: 84, p: {vo: [85, -20, 'E', 'Hơi nước ra'], dli: [-40, 42, 'S', 'Dung dịch loãng vào'], ddo: [40, 42, 'S', 'Dung dịch đặc ra']},
    ext: {si: [-85, -20, 'W', 'Hơi gia nhiệt vào', 1, '#9e9e9e'], so: [-85, 20, 'W', 'Nước ngưng ra', -1, '#bdbdbd']}},
  bng2: {w: 170, h: 84, p: {vi: [-85, -20, 'W', 'Hơi nước vào'], lo: [0, 42, 'S', 'Nước ngưng ra'], wi: [85, 20, 'E', 'Nước giải nhiệt vào']},
    ext: {wo: [85, -20, 'E', 'Nước giải nhiệt ra', -1, '#ec6f9b']}},
  bbh2: {w: 170, h: 84, p: {li: [0, -42, 'N', 'Nước (môi chất) vào'], vo: [-85, -20, 'W', 'Hơi nước ra']},
    ext: {wi: [85, 20, 'E', 'Nước lạnh hồi 12 °C', 1, '#7fb3c8'], wo: [85, -20, 'E', 'Nước lạnh cấp 7 °C', -1, '#00acc1']}},
  bht: {w: 170, h: 84, p: {vi: [85, -20, 'E', 'Hơi nước vào'], ddi: [40, -42, 'N', 'Dung dịch đặc vào'], dlo: [0, 42, 'S', 'Dung dịch loãng ra'], wo: [85, 22, 'E', 'Nước giải nhiệt ra']},
    ext: {wi: [-60, 42, 'S', 'Nước giải nhiệt vào', 1, '#26a69a']}},
  dh: {w: 76, h: 76, p: {g: [0, 38, 'S', 'Ống nối đồng hồ']}},
};
const DIRS = ['N', 'E', 'S', 'W'], DV = {N: [0, -1], E: [1, 0], S: [0, 1], W: [-1, 0]};
const SWAP = {i: 'o', o: 'i', s: 'd', d: 's', ci: 'co', co: 'ci', si: 'so', so: 'si', li: 'lo', lo: 'li', vi: 'vo', vo: 'vi',
  ri: 'ro', ro: 'ri', wi: 'wo', wo: 'wi', di: 'do', do: 'di', hi: 'ho', ho: 'hi', dli: 'ddo', ddo: 'dli'};

// ---------------- Chuẩn hóa đặc tả ----------------
const SYS = {};
for (const s of SYSTEMS) {
  s.cmap = {};
  s.clist = [];
  for (const c of s.comps) {
    const o = {id: c[0], t: c[1], name: c[2], cat: c[3], x: c[4], y: c[5], r: c[6] || 0, ...(c[7] || {})};
    s.cmap[o.id] = o; s.clist.push(o);
  }
  for (const g of s.gauges || []) {
    const o = {id: g[0], t: 'dh', kind: g[1], name: g[2], acc: g[3], x: g[4], y: g[5], r: 0, sol: g[6], at: g[7], cat: 'dh'};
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
let run = false, mode = '_', speed = 1, stepIdx = -1;
let undo = [];
let vb = {x: 0, y: 0, w: W, h: H};
const done = loadDone();
const cv = $('#cv');

function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* bỏ qua */ } }
function loadDone() { try { return JSON.parse(lsGet('agvc_lr_done') || '{}'); } catch (e) { return {}; } }

// ---------------- Hình học ----------------
function rot(x, y, r) { r = ((r % 4) + 4) % 4; return r === 0 ? [x, y] : r === 1 ? [-y, x] : r === 2 ? [-x, -y] : [y, -x]; }
function rdir(d, r) { return DIRS[(DIRS.indexOf(d) + r) % 4]; }
function cdef(id) { return S.cmap[id]; }
function tdef(id) { return T[cdef(id).t]; }
function size(id) { const t = tdef(id), r = A.placed[id].r; return r % 2 ? [t.h, t.w] : [t.w, t.h]; }
function portInfo(cid, pn) {
  const t = tdef(cid), q = t.p[pn], pc = A.placed[cid];
  const [x, y] = rot(q[0], q[1], pc.r);
  return {x: pc.x + x, y: pc.y + y, d: rdir(q[2], pc.r), lab: q[3], span: q[4] || 0};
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
function hosePath(p) {
  const [ca, pa] = p.a.split(':'), [cb, pb] = p.b.split(':');
  const ia = portInfo(ca, pa), ib = portInfo(cb, pb);
  const b = attach(ib, [ia.x, ia.y]);
  const va = DV[ia.d], vb2 = DV[ib.d], k = 70;
  return `M${ia.x},${ia.y} C${ia.x + va[0] * k},${ia.y + va[1] * k} ${b[0] + vb2[0] * k},${b[1] + vb2[1] * k} ${b[0]},${b[1]}`;
}
const pstr = pts => 'M' + pts.map(p => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join('L');
const isGauge = id => cdef(id)?.t === 'dh';
const isHose = p => isGauge(p.a.split(':')[0]) || isGauge(p.b.split(':')[0]);

// ---------------- Biểu tượng thiết bị ----------------
function valve(extra = '') {
  return `<path class="bd" d="M-22,-13L0,0L-22,13Z M22,-13L0,0L22,13Z"/>` + extra;
}
function sym(t, k, cid) {
  const fanG = (cx, cy, r) => `<g transform="translate(${cx},${cy})"><circle r="${r}" class="bd" style="fill:#fff"/><g class="fan"><path class="ln" style="stroke-width:3" d="M0,-${r - 4}Q6,-6 0,0Q-6,6 0,${r - 4}M-${r - 4},0Q-6,-6 0,0Q6,6 ${r - 4},0"/></g><circle r="3" fill="#37474f"/></g>`;
  const heat = (w) => `<g class="heat">${[-1, 0, 1].map(i => `<path d="M${i * w / 3 - 6},-${0}q4,-6 0,-12q-4,-6 0,-12" stroke="#ef5350" stroke-width="2" fill="none" transform="translate(0,-48)"/>`).join('')}</g>`;
  const cold = (w) => `<g class="cold">${[-1, 0, 1].map(i => `<text x="${i * w / 3}" y="-46" font-size="14" text-anchor="middle" fill="#29b6f6">❄</text>`).join('')}</g>`;
  switch (t) {
    case 'mn': case 'mnp':
      return `<circle r="46" class="bd" style="fill:#dfe6ec"/><circle r="38" class="thin"/>` +
        `<g class="rot"><circle r="24" fill="#cfd8dc" stroke="#455a64" stroke-width="2"/><path class="ln" d="M-24,0H24M0,-24V24"/></g>` +
        `<text y="-28" text-anchor="middle" font-size="11" font-weight="700" fill="#37474f">${k === 'inv' ? 'INV' : k === 'roto' ? 'RÔTO' : ''}</text>` +
        (t === 'mnp' ? `<path class="ln" d="M-48,-20H-38"/>` : '');
    case 'mnk':
      return `<rect x="-40" y="-46" width="80" height="92" rx="12" class="bd" style="fill:#dfe6ec"/>` +
        [-30, -20, -10].map(y => `<path class="thin" d="M-36,${y}H36"/>`).join('') +
        `<g transform="translate(0,16)"><g class="rot"><circle r="18" fill="#cfd8dc" stroke="#455a64" stroke-width="2"/><path class="ln" d="M-18,0H18M0,-18V18"/></g></g>`;
    case 'mnlt':
      return `<path class="bd" style="fill:#dfe6ec" d="M-58,30A42,42 0 1 1 30,30L58,30L58,-6L40,-6A42,42 0 0 0 -58,30Z"/>` +
        `<g transform="translate(-8,6)"><g class="rot"><circle r="26" fill="#cfd8dc" stroke="#455a64" stroke-width="2"/>${[0, 60, 120, 180, 240, 300].map(a => `<path class="ln" d="M0,0L22,0" transform="rotate(${a})"/>`).join('')}</g></g>`;
    case 'dn': {
      const nat = k === 'tn';
      let coil = 'M-62,-26'; for (let i = 0; i < 6; i++) coil += `H${i % 2 ? -62 : 20}v10`;
      return `<rect x="-75" y="-42" width="150" height="84" rx="6" class="bd" style="fill:#fff3e0"/>` +
        [...Array(14)].map((_, i) => `<path class="thin" d="M${-66 + i * 6.5},-38V38"/>`).join('') +
        `<path class="ln" style="stroke:#d84315;stroke-width:2.5" d="M62,-26H-62V-14H50V-2H-62V10H50V22H-62V26"/>` +
        (nat ? '' : fanG(48, 0, 22)) + heat(150);
    }
    case 'dbh': {
      if (k === 'indoor') return `<rect x="-75" y="-42" width="150" height="84" rx="16" class="bd" style="fill:#fafafa"/>` +
        `<path class="ln" style="stroke:#1565c0;stroke-width:2.5" d="M-62,26H-40V-26H-20V20H0V-26H20V20H40V-26H62"/>` +
        `<g transform="translate(0,30)"><rect x="-48" y="-6" width="96" height="12" rx="6" fill="#b0bec5"/></g>` +
        `<path class="thin" d="M-60,38H60M-56,34H56"/>` + cold(150);
      if (k === 'khay') return `<rect x="-75" y="-42" width="150" height="84" rx="4" class="bd" style="fill:#e3f2fd"/>` +
        [...Array(5)].map((_, i) => `<path class="thin" d="M${-60 + i * 30},-38V38"/>`).join('') + [...Array(3)].map((_, i) => `<path class="thin" d="M-72,${-22 + i * 22}H72"/>`).join('') +
        `<g class="ice">${[...Array(10)].map((_, i) => `<rect x="${-68 + (i % 5) * 28}" y="${-34 + Math.floor(i / 5) * 36}" width="20" height="18" rx="3" fill="#e1f5fe" stroke="#81d4fa"/>`).join('')}</g>` +
        `<path class="ln" style="stroke:#1565c0;stroke-width:2.5" d="M-75,26H66V-26H75"/>`;
      if (k === 'tu') return `<rect x="-75" y="-42" width="150" height="84" rx="4" class="bd" style="fill:#e3f2fd"/>` +
        `<path class="ln" style="stroke:#1565c0;stroke-width:2.5" d="M-66,26H62V10H-62V-6H62V-22H66"/>` + cold(150);
      let fins = [...Array(15)].map((_, i) => `<path class="thin" d="M${-70 + i * 6.5},-38V38"/>`).join('');
      return `<rect x="-75" y="-42" width="150" height="84" rx="6" class="bd" style="fill:#e8f4fd"/>` + fins +
        `<path class="ln" style="stroke:#1565c0;stroke-width:2.5" d="M-62,26H40V14H-62V2H40V-10H-62V-22H40V-26H62"/>` + fanG(50, 4, 20) + cold(150);
    }
    case 'bc': return `<rect x="-58" y="-25" width="116" height="50" rx="25" class="bd" style="fill:#e9eef3"/><path class="liq" d="M-50,8H50A25,25 0 0 1 30,24H-30A25,25 0 0 1 -50,8Z" opacity=".85"/><path class="thin" d="M-40,-25V25M40,-25V25"/>`;
    case 'btl': return `<rect x="-24" y="-46" width="48" height="92" rx="20" class="bd" style="fill:#e9eef3"/><path class="liq" d="M-22,26H22V30A20,16 0 0 1 -22,30Z" opacity=".6"/><path class="thin" d="M-24,-28H-8V30M24,-28H8V30"/>`;
    case 'td': return `<rect x="-24" y="-46" width="48" height="92" rx="18" class="bd" style="fill:#eceff1"/><path d="M-22,30H22V32A20,14 0 0 1 -22,32Z" fill="#8d6e63" opacity=".8"/><text y="4" text-anchor="middle" font-size="12" font-weight="700" fill="#455a64">TD</text>`;
    case 'bgn': return `<rect x="-24" y="-40" width="48" height="80" rx="18" class="bd" style="fill:#eceff1"/><text y="5" text-anchor="middle" font-size="11" font-weight="700" fill="#455a64">BGN</text>`;
    case 'pl': return `<rect x="-30" y="-13" width="60" height="26" rx="12" class="bd" style="fill:#e0e0e0"/><path class="ln" d="M-38,0H-30M30,0H38"/><path d="M-12,0H10M4,-6L12,0L4,6" stroke="#37474f" stroke-width="2" fill="none"/>`;
    case 'kxl': return `<path class="ln" d="M-23,0H-14M14,0H23"/><circle r="15" class="bd"/><circle r="9" fill="#bbdefb" stroke="#1565c0" stroke-width="1.5"/><circle r="3" fill="#43a047"/>`;
    case 'sv': return valve(`<path class="ln" d="M0,0V-14"/><rect x="-13" y="-27" width="26" height="15" rx="2" fill="#455a64"/><text y="-19.5" dominant-baseline="central" text-anchor="middle" font-size="9" fill="#fff" font-weight="700">${k === 'gas' ? 'HG' : 'SV'}</text>`);
    case 'txv': return valve(`<path class="ln" d="M0,0V-14"/><path class="bd" d="M-13,-14A13,11 0 0 1 13,-14Z"/><path d="M13,-18Q28,-22 28,-8V18" stroke="#8d6e63" stroke-width="1.6" fill="none"/><rect x="23" y="18" width="10" height="10" rx="2" fill="#8d6e63"/>`);
    case 'om': return `<path class="ln" style="stroke:#b87333" d="M-40,0H-30${[...Array(6)].map((_, i) => `a5,13 0 1 1 ${10},0`).join('')}H40"/>`;
    case 'eev': return valve(`<path class="ln" d="M0,0V-14"/><rect x="-14" y="-30" width="28" height="18" rx="3" fill="#455a64"/><text y="-21" dominant-baseline="central" text-anchor="middle" font-size="10" fill="#fff" font-weight="700">M</text>`);
    case 'eev3': return `<rect x="-26" y="-22" width="52" height="44" rx="6" class="bd"/><rect x="-14" y="-32" width="28" height="14" rx="3" fill="#455a64"/><text y="-25" dominant-baseline="central" text-anchor="middle" font-size="9" fill="#fff" font-weight="700">M</text><path class="ln" d="M-36,0H-26M26,-18H36M26,18H36"/><text x="18" y="-12" font-size="10" text-anchor="middle" font-weight="700" fill="#1565c0">F</text><text x="18" y="24" font-size="10" text-anchor="middle" font-weight="700" fill="#2e7d32">R</text>`;
    case 'vmc': return `<path class="ln" d="M-27,0H27"/><path class="bd" d="M-12,-12L10,0L-12,12Z"/><path class="ln" style="stroke-width:3" d="M12,-13V13"/>`;
    case 'v2': return valve(`<path class="ln" d="M0,0V-12"/><rect x="-9" y="-22" width="18" height="10" fill="#78909c"/>`);
    case 'v3': return valve(`<path class="ln" d="M0,0V-12"/><rect x="-9" y="-22" width="18" height="10" fill="#78909c"/><path class="ln" d="M0,0V24"/><rect x="-5" y="12" width="10" height="8" fill="#ffb300"/>`);
    case 'kv': return valve(`<path class="ln" d="M0,0V-10"/><path class="ln" style="stroke-width:1.5" d="M-8,-10L8,-14L-8,-18L8,-22L-8,-26"/><rect x="-11" y="-30" width="22" height="5" fill="#455a64"/><text y="27" text-anchor="middle" font-size="10" font-weight="700" fill="#0b4f8a">${k || ''}</text>`);
    case 'os': return `<path class="ln" style="stroke:#d84315" d="M-45,0H-36q6,-14 12,0t12,0t12,0t12,0t12,0t12,0H45"/>`;
    case 'tln': return `<path class="ln" style="stroke-width:3" d="M-30,0H-12V16A12,12 0 0 0 12,16V0H30"/>`;
    case 'bom': return `<path class="ln" d="M-32,0H-24M24,0H32"/><circle r="22" class="bd" style="fill:#e3f2fd"/><g class="rot"><path class="bd" style="fill:#90caf9" d="M-12,-10L14,0L-12,10Z"/></g><rect x="-26" y="18" width="52" height="8" fill="#78909c"/>`;
    case 'v4': return `<rect x="-40" y="-26" width="80" height="44" rx="8" class="bd"/><rect x="-24" y="-10" width="48" height="14" rx="4" fill="#b0bec5"/><path class="ln" d="M0,-26V-38M0,18V38M-40,10H-48M40,10H48"/><rect x="18" y="-36" width="22" height="12" fill="#455a64"/>` +
      `<text x="8" y="-30" font-size="10" font-weight="700" fill="#c62828">D</text><text x="6" y="32" font-size="10" font-weight="700" fill="#1565c0">S</text><text x="-36" y="2" font-size="10" font-weight="700">E</text><text x="28" y="2" font-size="10" font-weight="700">C</text>`;
    case 'hn': case 'omh': case 'tdn':
      return `<rect x="-58" y="-30" width="116" height="60" rx="10" class="bd" style="fill:${t === 'tdn' ? '#efebe9' : '#eef2f6'}"/>` +
        `<path class="ln" style="stroke:#fb8c00" d="M-60,-18H60"/><path class="ln" style="stroke:#1e5bd6" d="M60,18H-60"/>` +
        (t === 'omh' ? `<path class="thin" d="M-50,-18${[...Array(10)].map(() => 'l5,36l5,-36').join('')}"/>` : `<path class="thin" d="M-48,-8H48M-48,0H48M-48,8H48"/>`);
    case 'tbnb': return `<rect x="-62" y="-40" width="124" height="80" rx="14" class="bd" style="fill:#ede7f6"/>` +
      `<path class="ln" style="stroke:#e53935" d="M40,48V24H-40V10H40V-4H-40V-18H40"/><path class="ln" style="stroke:#e53935" d="M-40,-18V-10"/><path class="ln" style="stroke:#1565c0" d="M-40,-48V-30M40,-48V-30"/>` +
      `<path class="ln" d="M-40,48V30"/><text y="4" text-anchor="middle" font-size="9" fill="#5e35b1"></text>`;
    case 'btg': return `<rect x="-46" y="-70" width="92" height="140" rx="30" class="bd" style="fill:#f3e5f5"/><path class="liq" d="M-45,-44H45V40A30,28 0 0 1 14,68H-14A30,28 0 0 1 -45,40Z" opacity=".6"/>` +
      `<path class="ln" style="stroke:#e65100" d="M-50,-35H-30L30,-30L-30,-25L30,-20L-30,-15L30,-10L-30,-5L30,0L-30,5H-50"/>` +
      `<path class="ln" style="stroke:#d81b60" d="M50,45H20V58"/>`;
    case 'ogh': case 'ogd': return `<rect x="-160" y="-11" width="320" height="22" rx="11" class="bd" style="fill:#cfd8dc"/><text y="4" text-anchor="middle" font-size="11" font-weight="700" fill="#37474f">${t === 'ogh' ? 'ỐNG GÓP HÚT' : 'ỐNG GÓP ĐẨY'}</text>`;
    case 'refnet': return `<path class="ln" style="stroke-width:5;stroke:#b87333" d="M-30,0H-6L24,-18H30M-6,0L24,18H30"/><circle r="6" fill="#455a64"/><path class="thin" d="M24,-20V20"/>`;
    case 'bng': case 'bbh': return `<rect x="-86" y="-30" width="172" height="60" rx="14" class="bd" style="fill:${t === 'bng' ? '#fff3e0' : '#e1f5fe'}"/><path class="thin" d="M-70,-30V30M70,-30V30"/>` +
      [...Array(6)].map((_, i) => `<path d="M-70,${-20 + i * 8}H70" stroke="${t === 'bng' ? '#26a69a' : '#00acc1'}" stroke-width="1.5"/>`).join('') + (t === 'bng' ? heat(150) : cold(150));
    case 'tgn': return `<path class="bd" style="fill:#e0f2f1" d="M-40,-44H40L52,56H-52Z"/>${fanG(0, -50, 16)}` + [...Array(5)].map((_, i) => `<path d="M${-30 + i * 15},-20v8M${-26 + i * 15},4v8M${-34 + i * 15},28v8" stroke="#4db6ac" stroke-width="2"/>`).join('');
    case 'ahu': case 'fcu': { const w = t === 'ahu' ? 60 : 48, h = t === 'ahu' ? 38 : 28;
      return `<rect x="-${w}" y="-${h}" width="${2 * w}" height="${2 * h}" rx="6" class="bd" style="fill:#f1f8e9"/>` + [...Array(8)].map((_, i) => `<path class="thin" d="M${-w + 10 + i * 6},-${h - 6}V${h - 6}"/>`).join('') + fanG(w - 26, 0, h - 12) + `<text x="${-w + 6}" y="${-h + 13}" font-size="11" font-weight="700" fill="#33691e">${t.toUpperCase()}</text>` + cold(w * 2); }
    case 'bsh': case 'bng2': case 'bbh2': case 'bht': {
      const col = {bsh: '#ffebee', bng2: '#fff3e0', bbh2: '#e1f5fe', bht: '#efebe9'}[t];
      const lab = {bsh: 'SINH HƠI', bng2: 'NGƯNG TỤ', bbh2: 'BAY HƠI', bht: 'HẤP THỤ'}[t];
      return `<rect x="-85" y="-40" width="170" height="80" rx="16" class="bd" style="fill:${col}"/>` +
        `<path d="M-60,-6H60M-60,2H60M-60,10H60" stroke="#90a4ae" stroke-width="1.5"/>` +
        (t === 'bsh' || t === 'bht' ? `<path d="M-80,22H80V26A14,12 0 0 1 66,38H-66A14,12 0 0 1 -80,26Z" fill="${t === 'bsh' ? '#5d4037' : '#a1887f'}" opacity=".8"/>` : '') +
        `<text y="-18" text-anchor="middle" font-size="12" font-weight="700" fill="#455a64">${lab}</text>` + (t === 'bbh2' ? cold(170) : t === 'bng2' ? heat(170) : '');
    }
    case 'dh': return gaugeSym(cid);
  }
  return `<rect x="-30" y="-20" width="60" height="40" class="bd"/>`;
}
function gaugeSym(cid) {
  const g = S.cmap[cid], col = GK[g.kind][0];
  let ticks = '';
  for (let i = 0; i <= 10; i++) { const a = (-135 + i * 27) * Math.PI / 180; ticks += `<path d="M${(Math.sin(a) * 27).toFixed(1)},${(-Math.cos(a) * 27).toFixed(1)}L${(Math.sin(a) * 32).toFixed(1)},${(-Math.cos(a) * 32).toFixed(1)}" stroke="#37474f" stroke-width="${i % 5 ? 1 : 2}"/>`; }
  return `<rect x="-5" y="30" width="10" height="8" fill="#9e9e9e"/><circle r="37" fill="${col}"/><circle r="33" fill="#fff"/>${ticks}` +
    `<text y="-12" text-anchor="middle" font-size="8.5" font-weight="700" fill="${col}">${GK[g.kind][1]}</text>` +
    `<text id="gv_${cid}" y="14" text-anchor="middle" font-size="11" font-weight="700" fill="#263238">0.0</text>` +
    `<text id="gu_${cid}" y="22" text-anchor="middle" font-size="6.8" fill="#546e7a">bar</text>` +
    `<text id="gt_${cid}" y="29.5" text-anchor="middle" font-size="6.8" font-weight="700" fill="${col}"></text>` +
    `<g id="gn_${cid}" transform="rotate(-135)"><path d="M0,4L-2,0L0,-28L2,0Z" fill="#d32f2f"/></g><circle r="3.5" fill="#263238"/>`;
}

// ---------------- Kết xuất ----------------
function svgEl(tag, attrs, html) { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (html) e.innerHTML = html; return e; }
const L = {};
function initSvg() {
  cv.innerHTML = `<defs><pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20,0H0V20" fill="none" stroke="#e8eef5" stroke-width="1"/></pattern></defs>`;
  cv.appendChild(svgEl('rect', {x: -3000, y: -3000, width: 7500, height: 7000, fill: 'url(#grid)', id: 'bg'}));
  for (const k of ['zones', 'pipes', 'hoses', 'comps', 'ports', 'dots', 'temp']) L[k] = cv.appendChild(svgEl('g', {id: 'L_' + k}));
}
function render() {
  if (!S) return;
  // vùng
  L.zones.innerHTML = (S.zones || []).map(z => `<g class="zone"><rect x="${z[0]}" y="${z[1]}" width="${z[2]}" height="${z[3]}" rx="14"/><text x="${z[0] + z[2] - 10}" y="${z[1] + 18}" text-anchor="end">${esc(z[4])}</text></g>`).join('');
  // thiết bị
  let hc = '', hp = '';
  const foc0 = stepFocus();
  for (const id in A.placed) {
    const c = cdef(id), pc = A.placed[id], t = T[c.t], [w, h] = size(id);
    const cls = ['comp'];
    if (sel && sel.k === 'c' && sel.id === id) cls.push('sel');
    if (run && !(c.off || []).includes(mode)) cls.push('on');
    if (foc0.comps.has(id)) cls.push('focus');
    const dimA = foc0.comps.size && !foc0.comps.has(id) ? ' opacity="0.3"' : '';
    hc += `<g class="${cls.join(' ')}" data-c="${id}"${dimA}><title>${esc(c.name)}</title>` +
      `<rect class="frame" x="${pc.x - w / 2 - 6}" y="${pc.y - h / 2 - 6}" width="${w + 12}" height="${h + 12}" rx="8"/>` +
      `<rect x="${pc.x - w / 2}" y="${pc.y - h / 2}" width="${w}" height="${h}" fill="transparent"/>` +
      `<g transform="translate(${pc.x},${pc.y}) rotate(${pc.r * 90})">${unrot(sym(c.t, c.k, id), pc.r)}</g></g>`;
    // nhãn
    const side = pc.r % 2 === 1 && w <= 80 && c.t !== 'dh';
    const lines = wrap(c.name, side ? 26 : 24);
    if (side) {
      const lw = Math.max(...lines.map(l => l.length)) * 6.6, left = pc.x + w / 2 + 10 + lw > W;
      const lx = left ? pc.x - w / 2 - 10 : pc.x + w / 2 + 10;
      hc += `<text class="lbl" x="${lx}" y="${pc.y + 4 - (lines.length - 1) * 7}" text-anchor="${left ? 'end' : 'start'}">${lines.map((l, i) => `<tspan x="${lx}" dy="${i ? 14 : 0}">${esc(l)}</tspan>`).join('')}</text>`;
    }
    else { const y0 = c.t === 'dh' ? pc.y - h / 2 - 6 - (lines.length - 1) * 14 : pc.y + h / 2 + 15;
      hc += `<text class="lbl" x="${pc.x}" y="${y0}" text-anchor="middle">${lines.map((l, i) => `<tspan x="${pc.x}" dy="${i ? 14 : 0}">${esc(l)}</tspan>`).join('')}</text>`; }
    // cửa ngoài (ext)
    for (const en in (t.ext || {})) {
      const q = t.ext[en], [ex, ey] = rot(q[0], q[1], pc.r), d = rdir(q[2], pc.r), v = DV[d];
      const x0 = pc.x + ex, y0 = pc.y + ey, x1 = x0 + v[0] * 34, y1 = y0 + v[1] * 34;
      const [ax, ay] = q[4] > 0 ? [x0 + v[0] * 6, y0 + v[1] * 6] : [x1, y1];
      const ang = Math.atan2(v[1], v[0]) * 180 / Math.PI + (q[4] > 0 ? 180 : 0);
      const anc = d === 'W' ? 'end' : d === 'E' ? 'start' : 'middle';
      const tx = x1 + v[0] * 4, ty = y1 + v[1] * 12 + (isH(d) ? 4 : 0);
      hc += `<g class="ext"><path d="M${x0},${y0}L${x1},${y1}" stroke="${q[5]}" stroke-width="5"/><path d="M0,0L-9,-6L-9,6Z" fill="${q[5]}" transform="translate(${ax},${ay}) rotate(${ang})"/><text x="${tx}" y="${ty}" text-anchor="${anc}">${esc(q[3])}</text></g>`;
    }
    // cửa nối
    const used = usedPorts();
    for (const pn in t.p) {
      const pi = portInfo(id, pn), ref = id + ':' + pn;
      const hint = res && res.hint && res.hint.includes(ref) ? ' hint' : '';
      const u = used.has(ref) ? ' used' : '';
      if (pi.span) {
        const hz = pi.d === 'N' || pi.d === 'S';
        hp += `<rect class="portw${hint}" data-c="${id}" data-p="${pn}" x="${hz ? pi.x - pi.span / 2 : pi.x - 4}" y="${hz ? pi.y - 4 : pi.y - pi.span / 2}" width="${hz ? pi.span : 8}" height="${hz ? 8 : pi.span}" rx="4"><title>${esc(c.name + ' – ' + pi.lab)}</title></rect>`;
      } else hp += `<circle class="port${u}${hint}" data-c="${id}" data-p="${pn}" cx="${pi.x}" cy="${pi.y}" r="6.5"><title>${esc(c.name + ' – ' + pi.lab)}</title></circle>`;
    }
  }
  L.comps.innerHTML = hc; L.ports.innerHTML = hp;
  // ống
  let hpipe = '', hhose = '';
  const fl = flows();
  const foc = stepFocus();
  for (const p of A.pipes) {
    if (isHose(p)) {
      const gid = isGauge(p.a.split(':')[0]) ? p.a.split(':')[0] : p.b.split(':')[0];
      const col = GK[cdef(gid).kind][0];
      const cls = ['hose'];
      if (sel && sel.k === 'p' && sel.id === p.id) cls.push('sel');
      if (res && res.wrongHose && res.wrongHose.has(p.id)) cls.push('wrong');
      hhose += `<g class="pipe" data-p="${p.id}"><path class="hit" d="${hosePath(p)}"/><path class="${cls.join(' ')}" stroke="${col}" d="${hosePath(p)}"/></g>`;
      continue;
    }
    const g = pipeGeom(p); p._g = g;
    const cls = ['pipe'];
    let style = '';
    const f = fl[p.id];
    if (sel && sel.k === 'p' && sel.id === p.id) cls.push('sel');
    if (res && res.wrong.has(p.id)) cls.push('wrong');
    if (foc.pipes.has(p.id)) cls.push('focus');
    if (f) {
      if (f.off) cls.push('off');
      else { style = `stroke:${ST[f.code][1]}`; if (f.stat) cls.push('stat'); }
    }
    const isW = f && !f.off && /^(cw|chw|dl|dd)/.test(f.code);
    hpipe += `<g class="${cls.join(' ')}" data-p="${p.id}"${foc.comps.size && !foc.pipes.has(p.id) ? ' opacity="0.3"' : ''}><path class="hit" d="${pstr(g.pts)}"/><path class="bd" d="${pstr(g.pts)}" style="${style}${isW ? ';stroke-width:8' : ''}"/>${f ? '' : `<path class="core" d="${pstr(g.pts)}"/>`}</g>`;
  }
  L.pipes.innerHTML = hpipe; L.hoses.innerHTML = hhose;
  $('#cvWrap').classList.toggle('running', run);
  buildDots(fl);
  renderPalette();
  updateGauges(true);
}
function wrap(s, n) {
  if (s.length <= n) return [s];
  const w = s.split(' '); let best = null;
  for (let i = 1; i < w.length; i++) { const a = w.slice(0, i).join(' '), b = w.slice(i).join(' '); const sc = Math.max(a.length, b.length); if (!best || sc < best[0]) best = [sc, a, b]; }
  return best ? [best[1], best[2]] : [s];
}
function unrot(svg, r) {
  if (!r) return svg;
  return svg.replace(/<text([^>]*)>/g, (m, a) => {
    const x = +(a.match(/\bx="([-\d.]+)"/) || [0, 0])[1], y = +(a.match(/\by="([-\d.]+)"/) || [0, 0])[1];
    return `<text${a} transform="rotate(${-r * 90} ${x} ${y})">`;
  });
}
function usedPorts() { const s = new Set(); for (const p of A.pipes) { s.add(p.a); s.add(p.b); } return s; }

// ---------------- Bảng thiết bị ----------------
function renderPalette() {
  const grp = {chinh: 'Thiết bị chính', phu: 'Thiết bị phụ', dh: 'Đồng hồ đo áp suất'};
  let h = `<h3>Thiết bị – ${esc(S.name)}</h3><div class="k" style="font-size:12px;color:#5f6f81">Các thiết bị đã có sẵn trên sơ đồ: kéo để sắp xếp, xoay, rồi nối ống. Nhấp tên để tìm thiết bị. Dấu ✓: thiết bị đã nối đủ các cửa.</div>`;
  for (const g in grp) {
    const items = S.clist.filter(c => c.cat === g);
    if (!items.length) continue;
    h += `<div class="pg">${grp[g]} (${items.length})</div>`;
    for (const c of items) {
      const t = T[c.t], sc = Math.min(40 / t.w, 30 / t.h, 0.6);
      h += `<div class="pi${full(c.id) ? ' used' : ''}${sel && sel.k === 'c' && sel.id === c.id ? ' on' : ''}" data-c="${c.id}"><svg viewBox="-23 -17 46 34"><g transform="scale(${sc.toFixed(3)})">${c.t === 'dh' ? miniGauge(c) : sym(c.t, c.k, c.id).replace(/id="g[vun]_[^"]*"/g, '')}</g></svg><span class="nm">${esc(c.name)}</span></div>`;
    }
  }
  $('#palette').innerHTML = h;
}
function full(id) { const u = usedPorts(); return A.placed[id] && Object.keys(T[cdef(id).t].p).every(pn => u.has(id + ':' + pn)); }
function miniGauge(c) { const col = GK[c.kind][0]; return `<circle r="37" fill="${col}"/><circle r="31" fill="#fff"/><text y="5" text-anchor="middle" font-size="16" font-weight="700" fill="${col}">${GK[c.kind][1].split('/')[0]}</text><path d="M0,0L-18,-18" stroke="#d32f2f" stroke-width="3"/>`; }

// ---------------- Khung thông tin ----------------
function showInfo() {
  let h = '<h3>Thông tin</h3>';
  if (!sel) {
    h += `<p class="k">Chọn một thiết bị hoặc một đoạn ống để xem chức năng, các cửa nối và trạng thái môi chất.</p>`;
    if (run) h += `<p>Hệ thống đang vận hành – nhấp vào đoạn ống để xem trạng thái môi chất, áp suất và nhiệt độ bão hòa.</p>`;
  } else if (sel.k === 'c') {
    const c = cdef(sel.id), t = T[c.t];
    h += `<p><b>${esc(c.name)}</b></p><p>${esc(FUNC[c.t] || '')}</p>`;
    if (c.t === 'dh') h += `<p class="k">Lắp phía: ${c.acc.map(lvName).join(', ')}${c.at ? ' – tại ' + c.at.map(portName).join(', ') : ''}.</p>`;
    h += '<table>';
    const used = usedPorts();
    for (const pn in t.p) h += `<tr><td>${esc(t.p[pn][3])}</td><td>${used.has(sel.id + ':' + pn) ? '✔ đã nối' : '○ chưa nối'}</td></tr>`;
    h += '</table>';
  } else {
    const p = A.pipes.find(q => q.id === sel.id);
    if (p) {
      h += `<p><b>${isHose(p) ? 'Ống mềm đồng hồ' : 'Đoạn ống'}</b></p><p>${esc(portName(p.a))}<br>↔ ${esc(portName(p.b))}</p>`;
      const f = flows()[p.id];
      if (f && !f.off) {
        const v = lvVal(f.lv);
        h += `<p><span style="display:inline-block;width:22px;height:8px;border-radius:4px;background:${ST[f.code][1]}"></span> <b>${esc(ST[f.code][0])}</b>${f.stat ? ' – <i>không lưu động</i>' : ''}</p>`;
        if (v) h += `<p class="k">${v.txt}</p>`;
      } else if (f && f.off) h += `<p class="k">Ở chế độ này không có môi chất lưu động.</p>`;
      h += `<p class="k">Nhấp đúp vào ống hoặc nhấn Delete để xóa; kéo đoạn giữa để chỉnh đường ống.</p>`;
    }
  }
  $('#info').innerHTML = h;
}
function portName(ref) { const [c, p] = ref.split(':'); const cd = cdef(c); return cd ? cd.name + ' – ' + T[cd.t].p[p][3] : ref; }
function lvName(lv) {
  const d = DATA.lv[S.id]?.[lv]; if (!d) return lv;
  const names = {H: 'cao áp', L: 'hạ áp', L2: 'hạ áp dàn 2', M: 'áp trung gian', HH: 'cao áp tầng cao', HL: 'hạ áp tầng cao', LH: 'cao áp tầng thấp', LL: 'hạ áp tầng thấp',
    Hs: 'cao áp (sưởi)', Ls: 'hạ áp (sưởi)', Hr: 'cao áp (ra đá)', Lr: 'hạ áp (ra đá)', LF: 'hạ áp ngăn đông', LR: 'hạ áp ngăn mát', W1: 'nước giải nhiệt', W2: 'nước lạnh', AH: 'phía cao áp', AL: 'phía thấp áp'};
  return names[lv] || lv;
}
function lvVal(lv) {
  const d = DATA.lv[S.id]?.[lv]; if (!d) return null;
  if (d.u === 'r') { const pg = d.p - 1.01325; return {pg, psi: pg * 14.5038, t: d.t, txt: `${d.f}: P = ${pg.toFixed(2)} bar dư (${(pg * 14.5038).toFixed(0)} psig) – nhiệt độ bão hòa ${d.t} °C`}; }
  if (d.u === 'w') return {pg: d.pg, txt: `Áp suất nước ≈ ${d.pg} bar dư`};
  if (d.u === 'vac') return {kpa: d.kpa, t: d.t, txt: `Nước: P = ${d.kpa.toFixed(2)} kPa tuyệt đối – nhiệt độ bão hòa ${d.t} °C`};
  return null;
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
  const r = {wrong: new Set(), wrongHose: new Set(), msgs: [], missComp: [], missPipe: [], gauge: [], match: {}, map: {}, ok: false};
  r.missComp = S.clist.filter(c => !A.placed[c.id]).map(c => c.id);
  const pipes = A.pipes.filter(p => !isHose(p)), hoses = A.pipes.filter(isHose);
  let best = null;
  for (const m of mappings()) {
    let good = 0; const match = {}, wrong = [];
    for (const p of pipes) {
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
    const sp = S.keys.get(pkey(a, b));
    if (sp) why = ' (trùng – đã có ống này)';
    else {
      for (const [x, y] of [[a, b], [b, a]]) {
        const [c, pn] = x.split(':');
        if (SWAP[pn] && S.keys.has(pkey(c + ':' + SWAP[pn], y))) { why = ` – có thể lắp ngược chiều «${cdef(c).name}»`; break; }
      }
    }
    r.msgs.push(`Nối sai: ${portName(p.a)} ↔ ${portName(p.b)}${why}`);
  }
  r.missPipe = S.pl.filter(p => r.match[p.i] === undefined);
  // đồng hồ
  for (const g of S.clist.filter(c => c.t === 'dh')) {
    if (!A.placed[g.id]) continue;
    const hs = hoses.filter(h => h.a.startsWith(g.id + ':') || h.b.startsWith(g.id + ':'));
    if (!hs.length) { r.gauge.push({id: g.id, ok: false, msg: `${g.name}: chưa nối ống mềm vào điểm đo`}); continue; }
    if (hs.length > 1) { hs.forEach(h => r.wrongHose.add(h.id)); r.gauge.push({id: g.id, ok: false, msg: `${g.name}: chỉ nối một ống mềm`}); continue; }
    const h = hs[0], other = h.a.startsWith(g.id + ':') ? h.b : h.a;
    if (isGauge(other.split(':')[0])) { r.wrongHose.add(h.id); r.gauge.push({id: g.id, ok: false, msg: `${g.name}: không nối đồng hồ với đồng hồ`}); continue; }
    const sref = mp(r.map, other);
    let ok = true, why = '';
    if (g.at && !g.at.includes(sref)) { ok = false; why = `phải lắp tại ${g.at.map(portName).join(' hoặc ')}`; }
    else {
      for (const md of S.modeIds) { const lv = levelAt(sref, md); if (!g.acc.includes(lv)) { ok = false; why = `điểm đo ở phía ${lv ? lvName(lv) : 'không xác định'} – đồng hồ này phải lắp phía ${g.acc.map(lvName).join(' / ')}`; break; } }
    }
    if (!ok) r.wrongHose.add(h.id);
    r.gauge.push({id: g.id, ok, msg: ok ? '' : `${g.name}: ${why}`});
  }
  r.total = S.pl.length + S.clist.filter(c => c.t === 'dh').length;
  r.good = Object.keys(r.match).length + r.gauge.filter(x => x.ok).length;
  r.ok = !r.missComp.length && !r.wrong.size && !r.missPipe.length && r.gauge.every(x => x.ok) && r.gauge.length === S.clist.filter(c => c.t === 'dh').length;
  return r;
}
function levelAt(sref, md) {
  let [c, p] = sref.split(':');
  const cd = S.cmap[c]; if (!cd) return null;
  const svc = T[cd.t].svc; if (svc && svc[p]) p = svc[p];
  const ref = c + ':' + p;
  let any = null;
  for (const sp of S.pl) {
    if (sp.a !== ref && sp.b !== ref) continue;
    const f = parseSt(S, sp, md);
    if (!f.off) return f.lv;
  }
  for (const sp of S.pl) { if (sp.a !== ref && sp.b !== ref) continue; for (const m2 of S.modeIds) { const f = parseSt(S, sp, m2); if (!f.off) any = any || f.lv; } }
  return any;
}
function doCheck(silent) {
  res = evaluate();
  const exam = $('#exam').checked;
  let h = '';
  if (res.ok) {
    h = `<div class="card"><span class="ok">✔ Lắp ráp ĐÚNG nguyên lý – ${res.total}/${res.total} mối nối và đồng hồ.</span> Bấm <b>▶ Vận hành</b> để xem môi chất tuần hoàn trong hệ thống.${exam ? `<div class="score">Điểm: 10/10</div>` : ''}</div>`;
    if (!done[S.id]) { done[S.id] = 1; lsSet('agvc_lr_done', JSON.stringify(done)); renderMenu(); }
  } else {
    const nWrong = res.wrong.size + res.gauge.filter(x => !x.ok).length;
    const score = Math.max(0, 10 * (res.good - res.wrong.size) / res.total);
    h = `<div class="card"><span class="err"><b>Chưa đúng.</b></span> Đúng ${res.good}/${res.total} mối nối – đồng hồ; ${res.wrong.size} ống nối sai; còn thiếu ${res.missPipe.length} mối nối.${exam ? `<div class="score">Điểm: ${score.toFixed(1)}/10</div>` : ''}<ul>`;
    if (res.missComp.length) h += `<li class="err">Chưa đặt thiết bị: ${res.missComp.map(id => esc(cdef(id).name)).join(', ')}</li>`;
    for (const m of res.msgs) h += `<li class="err">${esc(m)}</li>`;
    for (const g of res.gauge) if (!g.ok) h += `<li class="err">${esc(g.msg)}</li>`;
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
  else if (res.missComp.length) { const c = cdef(res.missComp[0]); msg = `Đặt thêm thiết bị: ${c.name}`; res.hint = []; }
  else if (res.missPipe.length) {
    const inv = {}; for (const k in res.map) inv[res.map[k]] = k;
    const sp = res.missPipe[0];
    const a = mp(inv, sp.a), b = mp(inv, sp.b);
    res.hint = [a, b]; msg = `Nối: ${portName(a)} → ${portName(b)}`;
  } else {
    const g = res.gauge.find(x => !x.ok);
    if (g) { msg = g.msg; const gd = cdef(g.id); res.hint = [g.id + ':g', ...(gd.at || [gd.sol])]; }
    else msg = 'Đã lắp đúng – bấm Kiểm tra rồi Vận hành.';
  }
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
    // chiều: đặc tả a → b (đảo nếu '-'); ống sinh viên có thể vẽ ngược
    const sameDir = mp(res.map, p.a) === sp.a;
    o[pid] = {...f, fwd: sameDir !== f.rev};
  }
  return o;
}
let dots = [];
function buildDots(fl) {
  L.dots.innerHTML = ''; dots = [];
  for (const p of A.pipes) {
    const f = fl[p.id]; if (!f || f.off || f.stat || !p._g) continue;
    let pts = p._g.pts.slice(); if (!f.fwd) pts = pts.reverse();
    const seg = []; let len = 0;
    for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(l); len += l; }
    const gap = /^(lm|am)/.test(f.code) ? 16 : 22;
    const n = Math.max(1, Math.floor(len / gap));
    const els = [];
    for (let k = 0; k < n; k++) {
      const e = svgEl('circle', {r: f.code === 'lm' || f.code === 'am' ? (k % 2 ? 2.2 : 3.2) : 2.6, class: 'dot'});
      if (/^(hl|sc|al)$/.test(f.code)) e.setAttribute('fill', '#fff8e1');
      L.dots.appendChild(e); els.push(e);
    }
    dots.push({pts, seg, len, els, gap: len / n, v: ST[f.code][2]});
  }
}
let tPrev = 0, phase = 0;
function frame(ts) {
  const dt = Math.min(0.1, (ts - tPrev) / 1000 || 0); tPrev = ts;
  if (run) {
    phase += dt * 40 * speed;
    for (const d of dots) {
      for (let k = 0; k < d.els.length; k++) {
        let s = ((phase * d.v + k * d.gap) % d.len + d.len) % d.len, i = 0;
        while (i < d.seg.length - 1 && s > d.seg[i]) { s -= d.seg[i]; i++; }
        const a = d.pts[i], b = d.pts[i + 1], u = d.seg[i] ? s / d.seg[i] : 0;
        d.els[k].setAttribute('cx', (a[0] + (b[0] - a[0]) * u).toFixed(1));
        d.els[k].setAttribute('cy', (a[1] + (b[1] - a[1]) * u).toFixed(1));
      }
    }
  }
  updateGauges(false, dt);
  requestAnimationFrame(frame);
}
// đồng hồ
const gstate = {};
function gaugeRange(g) {
  if (g.kind === 'W') return [0, 10];
  if (g.kind === 'V') return [0, 10];
  let mx = 0;
  for (const lv of g.acc) { const v = lvVal(lv); if (v && v.pg !== undefined) mx = Math.max(mx, v.pg); }
  const f = DATA.lv[S.id][g.acc[0]]?.f; const eq = DATA.eq[f]; if (eq && eq.p) mx = Math.max(mx, eq.p - 1.01325);
  const steps = [2, 4, 5, 6, 8, 10, 15, 20, 25, 30, 35, 40, 50, 60];
  const top = steps.find(s => s >= mx * 1.15) || 60;
  return [g.kind === 'HP' ? 0 : -1, top];
}
function gaugeTarget(g) {
  const hose = A.pipes.find(h => isHose(h) && (h.a.startsWith(g.id + ':') || h.b.startsWith(g.id + ':')));
  const d0 = DATA.lv[S.id][g.acc[0]];
  if (!hose) return {v: g.kind === 'V' ? 101.3 : 0, ts: null};
  const other = hose.a.startsWith(g.id + ':') ? hose.b : hose.a;
  if (run && res && res.ok) {
    const lv = levelAt(mp(res.map, other), mode), d = DATA.lv[S.id][lv];
    if (d) {
      if (d.u === 'r') return {v: d.p - 1.01325, ts: d.t};
      if (d.u === 'w') return {v: d.pg, ts: null};
      if (d.u === 'vac') return {v: d.kpa, ts: d.t};
    }
  }
  // máy dừng: áp suất cân bằng
  if (!d0) return {v: 0, ts: null};
  if (d0.u === 'w') return {v: 0.8, ts: null};
  if (d0.u === 'vac') return {v: DATA.eq.H2O.kpa, ts: DATA.eq.H2O.t};
  const eq = DATA.eq[d0.f]; return {v: eq.p - 1.01325, ts: eq.t};
}
function updateGauges(force, dt = 0) {
  if (!S) return;
  for (const g of S.clist) {
    if (g.t !== 'dh' || !A.placed[g.id]) continue;
    const st = gstate[g.id] || (gstate[g.id] = {v: 0, rg: null});
    if (force || !st.rg) st.rg = gaugeRange(g);
    const tg = gaugeTarget(g);
    st.v += (tg.v - st.v) * Math.min(1, dt * 2.5 + (force ? 0 : 0));
    const [lo, hi] = g.kind === 'V' ? [0, tg.v > 12 || st.v > 12 ? 110 : 10] : st.rg;
    const vv = Math.max(lo, Math.min(hi, st.v));
    const ang = -135 + 270 * (vv - lo) / (hi - lo);
    const n = document.getElementById('gn_' + g.id); if (n) n.setAttribute('transform', `rotate(${ang.toFixed(1)})`);
    const tv = document.getElementById('gv_' + g.id), tu = document.getElementById('gu_' + g.id);
    const tt = document.getElementById('gt_' + g.id);
    if (tv) {
      const near = Math.abs(st.v - tg.v) < Math.max(0.05, Math.abs(tg.v) * 0.03);
      if (g.kind === 'V') { tv.textContent = st.v.toFixed(st.v < 20 ? 2 : 1); tu.textContent = 'kPa tuyệt đối'; }
      else if (g.kind === 'W') { tv.textContent = st.v.toFixed(1); tu.textContent = 'bar'; }
      else { tv.textContent = st.v.toFixed(1); tu.textContent = `bar | ${(st.v * 14.5038).toFixed(0)} psi`; }
      tt.textContent = tg.ts != null && near ? `ts = ${tg.ts} °C` : '';
    }
  }
}

// ---------------- Từng bước nguyên lý ----------------
function stepList() { if (!S || !S.steps) return []; return Array.isArray(S.steps) ? S.steps : (S.steps[mode] || []); }
function stepFocus() {
  const o = {comps: new Set(), pipes: new Set()};
  if (stepIdx < 0 || !S) return o;
  const st = stepList()[stepIdx]; if (!st) return o;
  const sid = st[0];
  const inv = {}; if (res) for (const k in res.map) inv[res.map[k]] = k;
  const cid = inv[sid] || sid;
  if (!A.placed[cid]) return o;
  o.comps.add(cid);
  for (const p of A.pipes) if (!isHose(p) && (p.a.startsWith(cid + ':') || p.b.startsWith(cid + ':'))) o.pipes.add(p.id);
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
  if (!run) { $('#legend').innerHTML = `<span><i style="background:#b87333"></i>Ống đồng (chưa vận hành)</span><span style="color:#5f6f81">Màu theo trạng thái môi chất hiện khi vận hành.</span>`; return; }
  const codes = new Set(); for (const sp of S.pl) { const f = parseSt(S, sp, mode); if (!f.off) codes.add(f.code); }
  let h = [...codes].map(c => `<span><i style="background:${ST[c][1]}"></i>${esc(ST[c][0])}</span>`).join('');
  if (S.pl.some(sp => parseSt(S, sp, mode).stat)) h += `<span><i style="background:#90a4ae;opacity:.5"></i>Mờ: có môi chất nhưng không lưu động</span>`;
  if (S.pl.some(sp => parseSt(S, sp, mode).off)) h += `<span><i style="background:repeating-linear-gradient(90deg,#cfd8dc 0 4px,transparent 4px 8px)"></i>Không có dòng</span>`;
  $('#legend').innerHTML = h + `<span>● chấm trắng: chiều và tốc độ dòng</span>`;
}

// ---------------- Thao tác ----------------
function snapshot() { undo.push(JSON.stringify({placed: A.placed, pipes: A.pipes.map(stripG), seq: A.seq})); if (undo.length > 80) undo.shift(); }
function stripG(p) { const {_g, ...o} = p; return o; }
function changed() {
  res = null; if (run) stopRun(true);
  stepIdx = -1;
  lsSet('agvc_lr2_' + S.id, JSON.stringify({placed: A.placed, pipes: A.pipes.map(stripG), seq: A.seq}));
  $('#result').innerHTML = '';
  render(); showInfo(); renderSteps();
}
function place(id, x, y) {
  snapshot();
  A.placed[id] = {x: Math.round(x / 10) * 10, y: Math.round(y / 10) * 10, r: 0};
  sel = {k: 'c', id}; changed();
}
// bày sẵn các thiết bị trên sơ đồ (thứ tự xáo trộn, không theo đáp án)
function arrange() {
  let seed = [...S.id].reduce((a, ch) => (a * 31 + ch.charCodeAt(0)) >>> 0, 7);
  const rnd = () => (seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296;
  const eqp = S.clist.filter(c => c.t !== 'dh'), gs = S.clist.filter(c => c.t === 'dh');
  for (let i = eqp.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [eqp[i], eqp[j]] = [eqp[j], eqp[i]]; }
  // xếp thành hàng theo bề rộng, rồi giãn đều các hàng và các thiết bị trong hàng trên toàn khung
  const rows = [[]]; let wsum = 0;
  for (const c of eqp) {
    const w = T[c.t].w + 70;
    if (wsum + w > W - 120 && rows[rows.length - 1].length) { rows.push([]); wsum = 0; }
    rows[rows.length - 1].push(c); wsum += w;
  }
  if (rows.length < 3 && eqp.length > 6) { const all = rows.flat(), k = Math.ceil(all.length / 3); rows.length = 0; for (let i = 0; i < all.length; i += k) rows.push(all.slice(i, i + k)); }
  rows.push(gs);
  const placed = {}, n = rows.length, top = 60, bot = H - 40;
  rows.forEach((row, ri) => {
    const yc = top + (ri + 0.5) * (bot - top) / n;
    const tw = row.reduce((a, c) => a + T[c.t].w, 0), gap = (W - 100 - tw) / (row.length + 1);
    let x = 50 + gap;
    for (const c of row) { const w = T[c.t].w; placed[c.id] = {x: Math.round((x + w / 2) / 10) * 10, y: Math.round(yc / 10) * 10, r: 0}; x += w + gap; }
  });
  return placed;
}
function removeComp(id) {
  snapshot(); delete A.placed[id];
  A.pipes = A.pipes.filter(p => !p.a.startsWith(id + ':') && !p.b.startsWith(id + ':'));
  sel = null; changed();
}
function removePipe(id) { snapshot(); A.pipes = A.pipes.filter(p => p.id !== id); sel = null; changed(); }
function addPipe(a, b) {
  if (a === b) return;
  const ca = a.split(':')[0], cb = b.split(':')[0];
  if (ca === cb) { toast('Không nối hai cửa của cùng một thiết bị'); return; }
  if (isGauge(ca) && isGauge(cb)) { toast('Không nối đồng hồ với đồng hồ'); return; }
  if (A.pipes.some(p => pkey(p.a, p.b) === pkey(a, b))) { toast('Hai cửa này đã được nối'); return; }
  snapshot();
  A.pipes.push({id: 'p' + (A.seq++), a, b});
  changed();
}
function rotateSel() { if (sel && sel.k === 'c' && !isGauge(sel.id)) { snapshot(); const pc = A.placed[sel.id]; pc.r = (pc.r + 1) % 4; for (const p of A.pipes) if (p.a.startsWith(sel.id + ':') || p.b.startsWith(sel.id + ':')) { delete p.m; delete p.pts; } changed(); } }
function deleteSel() { if (!sel) return; if (sel.k === 'c') { toast('Thiết bị có sẵn trong bài lắp – chỉ xóa được ống nối'); return; } removePipe(sel.id); }
function solve() {
  snapshot();
  A.placed = {}; A.pipes = []; A.seq = 1;
  for (const c of S.clist) A.placed[c.id] = {x: c.x, y: c.y, r: c.r};
  for (const sp of S.pl) A.pipes.push({id: 'p' + (A.seq++), a: sp.a, b: sp.b, m: sp.opt.m, pts: sp.opt.pts});
  for (const g of S.clist.filter(c => c.t === 'dh')) A.pipes.push({id: 'p' + (A.seq++), a: g.id + ':g', b: g.sol});
  sel = null; changed(); doCheck(true); fit();
}
function clearAll() { snapshot(); A = {placed: arrange(), pipes: [], seq: 1}; sel = null; changed(); fit(); }
function startRun() {
  if (!res || !res.ok) doCheck(true);
  if (!res.ok) { toast('Hệ thống chưa lắp đúng – không thể vận hành. Xem danh sách lỗi.', 3500); return; }
  run = true; $('#btnRun').textContent = '■ Dừng'; $('#btnRun').className = 'tb stop';
  $('#modes').hidden = !S.modes; stepIdx = -1;
  render(); renderLegend(); renderSteps(); showInfo();
  toast('Hệ thống đang vận hành – xem dòng môi chất và đồng hồ áp suất');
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
  for (const k in gstate) delete gstate[k];
  try { A = JSON.parse(lsGet('agvc_lr2_' + id) || 'null') || {placed: {}, pipes: [], seq: 1}; } catch (e) { A = {placed: {}, pipes: [], seq: 1}; }
  if (S.clist.some(c => !A.placed[c.id])) { const fresh = arrange(); for (const c of S.clist) if (!A.placed[c.id]) A.placed[c.id] = fresh[c.id]; }
  for (const k in A.placed) if (!S.cmap[k]) delete A.placed[k];
  A.pipes = A.pipes.filter(p => S.cmap[p.a.split(':')[0]] && S.cmap[p.b.split(':')[0]] && A.placed[p.a.split(':')[0]] && A.placed[p.b.split(':')[0]]);
  $('#home').hidden = true; $('#work').hidden = false; $('#side').style.display = '';
  $('#sysName').textContent = S.name; $('#sysSub').textContent = S.sub; $('#sysSrc').textContent = 'Nguồn: ' + S.src;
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
  let h = `<h2>Tổng hợp các hệ thống lạnh trong bộ phần mềm AGVC</h2><p>Chọn một hệ thống ở menu bên trái hoặc nhấp vào thẻ. Các thiết bị của hệ thống có sẵn trên sơ đồ; kéo để sắp xếp, nối các cửa bằng ống đồng, lắp đồng hồ áp suất, bấm <b>Kiểm tra</b> rồi <b>Vận hành</b> để xem môi chất tuần hoàn và nguyên lý từng bước.</p><div class="cards">`;
  for (const s of SYSTEMS) {
    const n = c => s.clist.filter(x => x.cat === c).length;
    h += `<div class="sc" data-s="${s.id}"><h3>${done[s.id] ? '✔ ' : ''}${esc(s.name)}</h3><div class="s">${esc(s.sub)}</div><div class="n">🔧 ${n('chinh')} thiết bị chính · ${n('phu')} thiết bị phụ · ${n('dh')} đồng hồ · ${s.pl.length} mối nối${s.modes ? ' · ' + s.modes.length + ' chế độ' : ''}</div><div class="src">${esc(s.src)}</div></div>`;
  }
  h += `</div><h2 style="margin-top:14px">Bảng tổng hợp thiết bị</h2><table class="sum"><tr><th>Hệ thống</th><th>Thiết bị chính</th><th>Thiết bị phụ</th><th>Đồng hồ</th></tr>`;
  for (const s of SYSTEMS) {
    const l = c => s.clist.filter(x => x.cat === c).map(x => esc(x.name)).join(', ');
    h += `<tr><td><b>${esc(s.name)}</b><br><small>${esc(s.sub)}</small></td><td>${l('chinh')}</td><td>${l('phu')}</td><td>${l('dh')}</td></tr>`;
  }
  h += '</table>';
  $('#home').innerHTML = h;
  document.querySelectorAll('#home .sc').forEach(c => c.onclick = () => openSys(c.dataset.s));
  $('#palette').innerHTML = '<h3>Thiết bị</h3><p style="color:#5f6f81">Chọn một hệ thống – các thiết bị chính, thiết bị phụ và đồng hồ đo áp suất có sẵn trên sơ đồ.</p>';
  $('#info').innerHTML = '<h3>Cách dùng</h3><p>1. Chọn hệ thống – thiết bị có sẵn trên sơ đồ.<br>2. Kéo thiết bị sắp xếp đúng vị trí, xoay (R) cho phù hợp.<br>3. Kéo từ cửa ○ đến cửa ○ để nối ống; đồng hồ nối bằng ống mềm vào cửa đo.<br>4. ✔ Kiểm tra → sửa lỗi → ▶ Vận hành.<br>5. Xem nguyên lý từng bước, đổi chế độ (nếu có).</p>';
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
    drag = {k: 'wire', from: port.dataset.c + ':' + port.dataset.p, x0: pt.x, y0: pt.y};
    const pi = portInfo(port.dataset.c, port.dataset.p);
    drag.start = attach(pi, [pt.x, pt.y]);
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
    if (!isHose(p) && p._g && p._g.axis !== undefined) drag = {k: 'pipe', p, moved: false, axis: p._g.axis};
    cv.setPointerCapture(e.pointerId); render(); showInfo(); return;
  }
  sel = null; render(); showInfo();
  drag = {k: 'pan', cx: e.clientX, cy: e.clientY, vb0: {...vb}};
  cv.setPointerCapture(e.pointerId);
});
cv.addEventListener('pointermove', e => {
  if (!drag) {
    return;
  }
  const pt = svgPt(e);
  if (drag.k === 'move') {
    if (!drag.moved) { snapshot(); drag.moved = true; }
    const pc = A.placed[drag.id];
    pc.x = Math.max(20, Math.min(W - 20, Math.round((pt.x - drag.dx) / 10) * 10)); pc.y = Math.max(20, Math.min(H - 20, Math.round((pt.y - drag.dy) / 10) * 10));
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
  } else if (drag.k === 'move' && drag.moved) {
    const r = cv.getBoundingClientRect();
    changed();
  } else if (drag.k === 'pipe' && drag.moved) changed();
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
  else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') { e.preventDefault(); doUndo(); }
  else if (e.key === 'Escape') { sel = null; render(); showInfo(); }
});
function doUndo() { const s = undo.pop(); if (!s) { toast('Không còn thao tác để hoàn tác'); return; } A = JSON.parse(s); sel = null; res = null; if (run) stopRun(true); lsSet('agvc_lr2_' + S.id, s); $('#result').innerHTML = ''; render(); showInfo(); renderSteps(); }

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
$('#btnDel').onclick = deleteSel;
$('#btnUndo').onclick = doUndo;
$('#btnClear').onclick = clearAll;
$('#btnSol').onclick = solve;
$('#zIn').onclick = () => zoom(1 / 1.2); $('#zOut').onclick = () => zoom(1.2); $('#zFit').onclick = fit;
$('#spd').oninput = e => speed = +e.target.value;
$('#btnHome').onclick = showHome;
$('#exam').onchange = () => { applyExam(); if (res) doCheck(true); };

// ---------------- Khởi động ----------------
initSvg();
const h0 = location.hash.slice(1);
if (SYS[h0]) openSys(h0); else showHome();
requestAnimationFrame(frame);
