/* ===================== Điều khiển giao diện dùng chung ===================== */
let SEGS_DV = [], RNGS_DV = [];
const SEGS_KD = [], RNGS_KD = [];
function segUI(e, items, get, setv, list) {
  e.innerHTML = items.map(([v, l, cls]) => `<button type="button" data-v="${v}" class="${cls || ""}">${l}</button>`).join("");
  e.querySelectorAll("button").forEach(b => b.addEventListener("click", () => { const v = b.dataset.v; setv(isNaN(+v) || v === "" ? v : +v); dongBoUI(); }));
  list.push({ e, get });
}
function rngUI(inp, out, get, setv, f, list) {
  inp.addEventListener("input", () => { setv(+inp.value); out.textContent = f(+inp.value); dongBoUI(); });
  list.push({ inp, out, get, f });
}
function dongBoUI() {
  [...SEGS_DV, ...SEGS_KD].forEach(s => s.e.querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.v) === String(s.get()))));
  [...RNGS_DV, ...RNGS_KD].forEach(r => { if (document.activeElement !== r.inp) r.inp.value = r.get(); r.out.textContent = r.f(r.get()); });
}
const nutKD = () => `<div class="row"><button type="button" class="btn go" data-a="cap">⚡ Cấp điện</button><button type="button" class="btn stop" data-a="ngat">⏻ Ngắt điện</button><button type="button" class="btn" data-a="lai">↺ Đặt lại</button></div>`;
function ganNutKD(root) {
  root.querySelectorAll("[data-a]").forEach(b => b.addEventListener("click", () => { const a = b.dataset.a; if (a === "cap") capDien(); else if (a === "ngat") ngatDien(); else { datLaiDC(); evKD("Đặt lại: PTC, OLP nguội, áp suất cân bằng"); } }));
}
function datKieu(k) {
  if (KD.kieu === k) return;
  const dangChay = D.on; KD.kieu = k;
  if (KD.loi && LOI_KD[KD.loi][1] && !LOI_KD[KD.loi][1].includes(k)) KD.loi = "";
  D.rl = false; dungKD(); if (typeof dungTQ === "function") dungTQ();
  evKD(`Đổi kiểu khởi động: ${KIEU[k][0]}${dangChay ? " (đang có điện)" : ""}`);
}
const segDP = `<label class="rng">Chênh áp đẩy – hút <b data-o="dp"></b><input type="range" data-i="dp" min="0" max="8" step="0.5"></label>`;
function rngDP(root) { rngUI(root.querySelector("[data-i=dp]"), root.querySelector("[data-o=dp]"), () => +D.dP.toFixed(1), v => { D.dP = v; }, v => fmt(v, 1) + " bar", RNGS_DV); }
const loiSeg = (kinds) => Object.entries(LOI_KD).filter(([k, v]) => !v[1] || v[1].some(x => kinds.includes(x))).map(([k, v]) => [k, v[0], k ? "bad" : ""]);
const the_ = (k, v, u, cls) => [k, v, u, cls || ""];

/* ===================== 8 thiết bị ===================== */
const TB = {};

/* ---------- 1. THERMOSTAT ---------- */
TB.th = {
  ten: "Thermostat", phu: "rơ le nhiệt độ – bầu cảm biến, hộp xếp", ki: "TH",
  tieu: "Thermostat (rơ le nhiệt độ kiểu hộp xếp) – điều khiển máy nén theo nhiệt độ ngăn mát",
  ve(s) {
    const R = { ds: [] };
    el("rect", { x: 10, y: 230, width: 190, height: 230, rx: 8, fill: "color-mix(in srgb,var(--cold) 9%,var(--surface))", stroke: "var(--line)" }, s);
    txt(s, 20, 250, "NGĂN MÁT (bầu cảm biến)", "t-xs t-mu"); R.tb = txt(s, 20, 270, "", "t-m", { style: "font-size:15px" });
    // ống mao dẫn và bầu cảm biến
    el("path", { d: "M88,384 L88,250 L204,250 L204,400 L238,400", fill: "none", stroke: "var(--copper)", "stroke-width": 3 }, s);
    for (let i = 0; i < 4; i++) el("ellipse", { cx: 88, cy: 300 + i * 16, rx: 16, ry: 6, fill: "none", stroke: "var(--copper)", "stroke-width": 2.4 }, s);
    R.bau = el("rect", { x: 72, y: 382, width: 32, height: 66, rx: 14, stroke: "var(--copper)", "stroke-width": 2.5 }, s);
    call(s, 104, 420, 130, 420); txt(s, 134, 416, "Bầu cảm biến", "t-xs"); txt(s, 134, 430, "(gas R134a)", "t-xs t-mu");
    call(s, 104, 330, 128, 330); txt(s, 132, 334, "Ống mao dẫn", "t-xs");
    // vỏ
    el("rect", { x: 216, y: 28, width: 352, height: 424, rx: 12, fill: "color-mix(in srgb,var(--plastic) 55%,var(--surface))", stroke: "var(--fg)", "stroke-width": 1.4 }, s);
    // buồng hộp xếp
    el("path", { d: "M238,296 L238,426 L326,426 L326,296", fill: "none", stroke: "var(--fg)", "stroke-width": 2 }, s);
    R.hx = el("path", { d: "", fill: "color-mix(in srgb,var(--metal) 70%,var(--surface))", stroke: "var(--fg)", "stroke-width": 1.4 }, s);
    R.hxTop = el("rect", { x: 244, y: 0, width: 76, height: 8, fill: "var(--metal2)" }, s);
    R.rod = el("line", { x1: 282, y1: 0, x2: 282, y2: 206, stroke: "var(--fg)", "stroke-width": 4 }, s);
    R.pT = txt(s, 282, 446, "", "t-xs", { "text-anchor": "middle" });
    call(s, 326, 380, 346, 380); txt(s, 350, 376, "Hộp xếp (xi-phông)", "t-xs"); txt(s, 350, 390, "giãn khi áp suất tăng", "t-xs t-mu");
    // đòn bẩy
    el("path", { d: "M228,218 L240,200 L252,218 Z", fill: "var(--metal2)" }, s);
    R.lev = el("g", {}, s);
    el("rect", { x: 236, y: 196, width: 290, height: 8, rx: 3, fill: "var(--iron)" }, R.lev);
    el("circle", { cx: 240, cy: 200, r: 4.5, fill: "var(--fg)" }, s);
    txt(s, 300, 232, "Đòn bẩy", "t-xs t-mu");
    // lò xo chỉnh nhiệt độ + núm
    R.lx = el("path", { d: "", fill: "none", stroke: "var(--fg)", "stroke-width": 2 }, s);
    R.seat = el("rect", { x: 380, y: 0, width: 40, height: 6, fill: "var(--metal2)" }, s);
    el("line", { x1: 400, y1: 86, x2: 400, y2: 96, stroke: "var(--fg)", "stroke-width": 3 }, s);
    R.cam = el("path", { d: "M386,96 L414,96 L410,104 L390,104 Z", fill: "var(--metal2)" }, s);
    el("circle", { cx: 400, cy: 60, r: 24, fill: "var(--surface)", stroke: "var(--fg)", "stroke-width": 2 }, s);
    R.knob = el("line", { x1: 400, y1: 60, x2: 400, y2: 40, stroke: "var(--accent)", "stroke-width": 4, "stroke-linecap": "round" }, s);
    for (let k = 0; k <= 7; k++) { const a = (-135 + k * 38.5) * Math.PI / 180; txt(s, 400 + 33 * Math.sin(a), 64 - 33 * Math.cos(a), k ? String(k) : "OFF", "t-xs t-mu", { "text-anchor": "middle", style: "font-size:9.5px" }); }
    txt(s, 340, 48, "Núm chỉnh", "t-xs", { "text-anchor": "end" });
    call(s, 390, 150, 370, 150); txt(s, 366, 146, "Lò xo chỉnh", "t-xs", { "text-anchor": "end" }); txt(s, 366, 160, "nhiệt độ", "t-xs", { "text-anchor": "end" });
    // cơ cấu tiếp điểm tác động nhanh
    el("rect", { x: 466, y: 92, width: 92, height: 86, rx: 6, fill: "var(--surface)", stroke: "var(--fg)", "stroke-width": 1.4 }, s);
    R.plg = el("rect", { x: 515, y: 0, width: 10, height: 10, fill: "var(--metal2)" }, s);
    el("circle", { cx: 548, cy: 120, r: 5, fill: "var(--brass)" }, s);
    el("circle", { cx: 480, cy: 150, r: 4, fill: "var(--fg)" }, s);
    R.blade = el("line", { x1: 480, y1: 150, x2: 546, y2: 146, stroke: "var(--copper)", "stroke-width": 4, "stroke-linecap": "round" }, s);
    el("path", { d: "M500,160 l6,-5 l6,5 l6,-5 l6,5", fill: "none", stroke: "var(--muted)", "stroke-width": 1.3 }, s);
    txt(s, 512, 88, "Tiếp điểm tác động nhanh", "t-xs", { "text-anchor": "middle" });
    txt(s, 512, 194, "lò xo vi sai", "t-xs t-mu", { "text-anchor": "middle" });
    // đầu dây
    R.w1 = taoDay(s, "M636,112 L568,112 L548,120", R.ds); R.w2 = taoDay(s, "M480,150 L480,170 L568,170 L636,170", R.ds);
    txt(s, 636, 104, "1 ← pha L", "t-xs", { "text-anchor": "end" }); txt(s, 636, 186, "2 → chân 3 timer", "t-xs", { "text-anchor": "end" });
    // mũi tên lực
    R.fb = el("path", { d: "", stroke: "var(--hot)", "stroke-width": 3, fill: "none" }, s); R.fbT = txt(s, 300, 0, "", "t-xs", { style: "fill:var(--hot);font-weight:600" });
    R.fs = el("path", { d: "", stroke: "var(--cold)", "stroke-width": 3, fill: "none" }, s); R.fsT = txt(s, 432, 0, "", "t-xs", { style: "fill:var(--cold);font-weight:600" });
    return R;
  },
  cap(R) {
    const th = THk(TSC.k), P = T_.P;
    const Pon = th ? PS134(th.on) : 99, Poff = th ? PS134(th.off) : 99;
    R.tb.textContent = `t bầu = ${fmt(T_.Tb, 1)} °C`;
    set(R.bau, { fill: mauNhiet(T_.Tb, -15, 40) });
    const H = clamp(30 + 26 * (P - 1.4), 14, 104), yt = 414 - H, n = 7;
    const pL = [], pR = [];
    for (let j = 0; j <= 2 * n; j++) { const y = (414 - j * H / (2 * n)).toFixed(1); pL.push(`${j % 2 ? 254 : 244},${y}`); pR.unshift(`${j % 2 ? 310 : 320},${y}`); }
    set(R.hx, { d: "M" + pL.join(" L") + " L" + pR.join(" L") + " Z" });
    set(R.hxTop, { y: yt - 8 });
    const Fb = Math.max(0, (P - 1.013) * 1e5 * A_HX), Fon = Math.max(0, (Pon - 1.013) * 1e5 * A_HX), Foff = Math.max(0, (Poff - 1.013) * 1e5 * A_HX);
    const Fm = th ? (Fon + Foff) / 2 : 60;
    const goc = clamp((Fb - Fm) / 25, -1, 1) * 2.2 + (T_.on ? 1.3 : -1.3);
    R.lev.setAttribute("transform", `rotate(${-goc} 240 200)`);
    const yLev = x => 200 - (x - 240) * Math.tan(goc * Math.PI / 180);
    set(R.rod, { y1: yt - 8, y2: yLev(282) + 4 });
    const seatY = TSC.k ? 132 - (TSC.k - 1) * 6 : 142;
    set(R.seat, { y: seatY - 6 });
    const yl = yLev(400) - 4, nz = 8; let d = `M400,${seatY}`;
    for (let i = 1; i <= nz; i++) d += ` L${i % 2 ? 390 : 410},${(seatY + (yl - seatY) * (i - 0.5) / nz).toFixed(1)}`;
    set(R.lx, { d: d + ` L400,${yl.toFixed(1)}` });
    set(R.knob, { transform: `rotate(${-135 + TSC.k * 38.5} 400 60)` });
    const ye = yLev(520);
    set(R.plg, { y: 176, height: Math.max(4, ye - 180) });
    set(R.blade, { y2: T_.on ? 124 : 146, stroke: T_.on ? "var(--ok)" : "var(--copper)" });
    datDay(R.w1, "L", T_.on ? 1.2 : 0); datDay(R.w2, T_.on ? "L" : null, T_.on ? 1.2 : 0);
    const lb = 4 + Fb * 0.9, ls = 4 + Fm * 0.9;
    set(R.fb, { d: `M292,${yt - 14} l0,${-lb} m-5,8 l5,-8 l5,8` }); set(R.fbT, { y: yt - 20 - lb / 2 }); R.fbT.textContent = `${fmt(Fb, 0)} N`;
    set(R.fs, { d: `M428,${seatY + 4} l0,${ls} m-5,-8 l5,8 l5,-8` }); set(R.fsT, { y: seatY + 14 + ls / 2 }); R.fsT.textContent = th ? `${fmt(Fm, 0)} N` : "max";
    R.pT.textContent = `P bầu = ${fmt(P, 2)} bar (tuyệt đối)`;
    const st = TSC.loi === "dinh" ? ["DÍNH TIẾP ĐIỂM", "Tiếp điểm luôn đóng dù ngăn mát đã lạnh: máy nén chạy liên tục, ngăn mát xuống dưới 0 °C.", "b"]
      : TSC.loi === "matgas" ? ["MẤT GAS BẦU CẢM BIẾN", "Áp suất trong bầu ≈ chân không, hộp xếp không giãn: tiếp điểm luôn hở, máy nén không chạy dù tủ nóng.", "b"]
      : !th ? ["OFF – TẮT", "Núm ở OFF: lò xo bị nén tối đa, hộp xếp không thắng được – tiếp điểm luôn hở.", "w"]
      : T_.on ? ["ĐÓNG – MÁY NÉN CHẠY", `Bầu ${fmt(T_.Tb, 1)} °C: lực hộp xếp ${fmt(Fb, 0)} N đẩy đòn bẩy, tiếp điểm đóng; sẽ hở khi bầu lạnh xuống ${fmt(th.off, 1)} °C.`, "g"]
      : ["HỞ – MÁY NÉN NGHỈ", `Bầu ${fmt(T_.Tb, 1)} °C: lò xo thắng lực hộp xếp, tiếp điểm hở; sẽ đóng khi bầu ấm lên ${fmt(th.on, 1)} °C.`, ""];
    return { st, cards: [the_("Nhiệt độ bầu", fmt(T_.Tb, 1), "°C"), the_("Áp suất bầu", fmt(P, 2), "bar"), the_("Lực hộp xếp", fmt(Fb, 0), "N"),
      the_("Đặt đóng / hở", th ? `${fmt(th.on, 1)} / ${fmt(th.off, 1)}` : "OFF", "°C"), the_("Tiếp điểm", T_.on ? "ĐÓNG" : "HỞ", "", T_.on ? "on" : "off"), the_("Thời gian", fmt(T_.t / 60, 0), "phút")] };
  },
  ctl: `<span class="lab">Núm chỉnh và chế độ</span>
    <label class="rng">Núm thermostat <b id="o_k"></b><input type="range" id="i_k" min="0" max="7" step="1"></label>
    <div class="seg" id="s_mode"></div>
    <label class="rng" id="l_tb">Nhiệt độ bầu (kéo tay) <b id="o_tb"></b><input type="range" id="i_tb" min="-12" max="20" step="0.5"></label>
    <span class="lab">Tốc độ mô phỏng</span><div class="seg" id="s_toc"></div>
    <span class="lab">Giả lập hư hỏng</span><div class="seg" id="s_loi"></div>`,
  gan() {
    rngUI($("i_k"), $("o_k"), () => TSC.k, v => { TSC.k = v; }, v => v ? "số " + v : "OFF", RNGS_DV);
    segUI($("s_mode"), [["tu", "Tự động<small>bầu nằm trong ngăn mát</small>"], ["tay", "Kéo tay<small>đặt nhiệt độ bầu</small>"]], () => TSC.mode, v => { TSC.mode = v; }, SEGS_DV);
    rngUI($("i_tb"), $("o_tb"), () => TSC.tbTay, v => { TSC.tbTay = v; }, v => fmt(v, 1) + " °C", RNGS_DV);
    segUI($("s_toc"), [[1, "×1"], [10, "×10"], [60, "×60"]], () => TSC.toc, v => { TSC.toc = v; }, SEGS_DV);
    segUI($("s_loi"), [["", "Bình thường"], ["matgas", "Mất gas bầu cảm biến", "bad"], ["dinh", "Dính tiếp điểm", "bad"]], () => TSC.loi, v => { TSC.loi = v; }, SEGS_DV);
  },
  dmm: [["Hai cực 1 – 2 (thang Ω, đã rút điện)", () => T_.on ? ["0,05", "Ω", "Thông mạch: tiếp điểm đang đóng (bầu đủ ấm). Vặn núm về OFF phải đo được OL."] : ["OL", "Ω", "Hở mạch: tiếp điểm đang hở. Ở nhiệt độ phòng, núm từ số 1 trở lên phải thông; nếu vẫn OL → mất gas bầu hoặc cháy tiếp điểm."]],
    ["Điện áp hai cực 1 – 2 (thang V~, đang có điện)", () => T_.on ? ["0,0", "V~", "Tiếp điểm đóng: hai cực cùng điện thế."] : ["220", "V~", "Tiếp điểm hở: cực 1 là pha L, cực 2 nối về N qua motor timer, điện trở xả đá → đo được điện áp nguồn."]]],
  charts: [{ id: "c1", t: "Nhiệt độ bầu cảm biến và tiếp điểm", sub: "120 phút gần nhất · vùng tô: tiếp điểm đóng (máy nén chạy)" }, { id: "c2", t: "Áp suất gas trong bầu theo nhiệt độ", sub: "đường bão hòa R134a · điểm đóng / hở theo núm · điểm đang làm việc" }],
  veCharts() {
    const tr = T_.tr, tn = T_.t / 60, x0 = Math.max(0, tn - 120), th = THk(TSC.k);
    const bands = []; let b0 = null;
    tr.forEach(([t, , on], i) => { if (on && b0 === null) b0 = t; if ((!on || i === tr.length - 1) && b0 !== null) { bands.push({ x0: b0, x1: t, c: "var(--ok)", o: .13 }); b0 = null; } });
    veChart($("c1"), { x: [x0, Math.max(x0 + 30, tn)], y: [-8, 16], xl: "thời gian (phút)", yl: "°C", bands, ser: [{ pts: tr.map(r => [r[0], r[1]]), c: "var(--accent)", name: "t bầu" }],
      hl: th ? [{ y: th.on, c: "var(--L)", t: `đóng ${fmt(th.on, 1)} °C` }, { y: th.off, c: "var(--N)", t: `hở ${fmt(th.off, 1)} °C` }] : [] });
    const cur = []; for (let t = -15; t <= 22; t += 0.5) cur.push([t, PS134(t)]);
    veChart($("c2"), { x: [-15, 22], y: [0, 6.5], xl: "nhiệt độ bầu (°C)", yl: "bar (tuyệt đối)", ser: [{ pts: cur, c: "var(--muted)", name: "P bão hòa R134a" }],
      pts: [...(th ? [{ x: th.on, y: PS134(th.on), c: "var(--L)", r: 5, t: "đóng" }, { x: th.off, y: PS134(th.off), c: "var(--N)", r: 5, t: "hở" }] : []), { x: T_.Tb, y: T_.P, c: "var(--accent)", r: 7 }] });
  },
  txt: [["Nhiệm vụ – vị trí", `<ul class="k"><li>Đóng – ngắt điện cho máy nén (qua timer chân 3–4) theo <b>nhiệt độ ngăn mát</b>, giữ nhiệt độ ngăn mát quanh giá trị đặt.</li><li>Đặt trong hộp điều khiển ở nóc ngăn mát, bầu cảm biến (đầu ống mao) kẹp ở luồng gió hồi hoặc vách ngăn mát. Ngăn đông không có thermostat, nhiệt độ ngăn đông chỉnh bằng cửa gió.</li><li>Nối tiếp ngay sau pha L: thermostat hở thì máy nén, quạt và motor timer cùng dừng – timer chỉ đếm thời gian máy chạy.</li></ul>`],
    ["Cấu tạo", `<ul class="k"><li><b>Bầu cảm biến – ống mao dẫn – hộp xếp</b> tạo thành hệ kín nạp gas (thường R134a, R12 hoặc chất lỏng dễ bay hơi).</li><li><b>Đòn bẩy</b> nhận lực hộp xếp, <b>lò xo chỉnh nhiệt độ</b> tạo lực ngược; <b>núm chỉnh</b> xoay cam thay đổi độ nén lò xo.</li><li><b>Cơ cấu tiếp điểm tác động nhanh</b> (snap) với <b>lò xo vi sai</b> tạo độ chênh đóng – ngắt (≈ 2 K), tránh đóng ngắt liên tục.</li><li>Hai cực nối dây (một số loại có cực nối đất, cực đèn).</li></ul>`],
    ["Nguyên lý làm việc", `<ul class="k"><li>Ngăn mát ấm lên → gas trong bầu bay hơi, <b>áp suất bão hòa tăng</b> → hộp xếp giãn, lực đẩy đòn bẩy tăng.</li><li>Khi lực hộp xếp thắng lực lò xo (áp suất ≥ áp suất đóng) → cơ cấu snap lật nhanh, <b>tiếp điểm đóng</b> → máy nén chạy.</li><li>Ngăn mát lạnh dần → áp suất bầu giảm → lực lò xo thắng → tiếp điểm <b>hở</b> ở nhiệt độ thấp hơn nhiệt độ đóng một khoảng vi sai.</li><li>Vặn núm số lớn: lò xo nới ra, áp suất cần để đóng nhỏ hơn → ngăn mát <b>lạnh hơn</b>. Số 4 (mặc định): ngắt 2,1 °C, đóng 4,1 °C. OFF: lò xo nén tối đa, luôn hở.</li></ul>`],
    ["Kiểm tra – đo", `<ul class="k"><li>Rút điện, tháo hai đầu dây, đo Ω hai cực: ở nhiệt độ phòng, núm số 1 – 7 phải <b>thông (≈ 0 Ω)</b>; vặn OFF phải <b>hở (OL)</b>.</li><li>Ngâm bầu vào nước đá (0 °C): ở số lớn vẫn thông, ở số nhỏ hở → còn gas, còn làm việc.</li><li>Khi có điện: đo áp hai cực = 220 V lúc tủ nóng → tiếp điểm không đóng (hỏng). Thử nhanh: nối tắt hai cực, máy nén chạy → lỗi ở thermostat.</li></ul>`],
    ["Hư hỏng thường gặp", `<ul class="k"><li><b>Mất gas bầu cảm biến</b> (ống mao gãy, nứt): tiếp điểm luôn hở – tủ không chạy.</li><li><b>Dính, cháy rỗ tiếp điểm</b>: dính thì máy chạy mãi, ngăn mát đóng đá; rỗ thì tiếp xúc chập chờn, máy chạy ngắt bất thường.</li><li>Bầu cảm biến tuột khỏi vị trí, sai vị trí: nhiệt độ ngăn sai lệch. Thay thế phải đúng loại (dải nhiệt, chiều dài ống mao, số cực).</li></ul>`]]
};

/* ---------- 2. TIMER XẢ ĐÁ 4 CHÂN ---------- */
TB.tm = {
  ten: "Timer xả đá", phu: "4 chân: 3–1 motor, 3–4 lạnh, 3–2 xả đá", ki: "TM",
  tieu: "Timer xả đá 4 chân – motor đồng bộ, hộp số, bánh cam và tiếp điểm chuyển mạch",
  ve(s) {
    const R = { ds: [] };
    el("rect", { x: 30, y: 26, width: 580, height: 304, rx: 12, fill: "color-mix(in srgb,var(--plastic) 55%,var(--surface))", stroke: "var(--fg)", "stroke-width": 1.4 }, s);
    txt(s, 46, 66, "TIMER XẢ ĐÁ", "t-l"); txt(s, 46, 84, "(kiểu Sankyo TMDE / TMDJ)", "t-xs t-mu");
    // motor đồng bộ
    el("circle", { cx: 120, cy: 168, r: 50, fill: "var(--surface)", stroke: "var(--iron)", "stroke-width": 9 }, s);
    R.rot = el("g", { transform: "translate(120,168)" }, s);
    el("path", { d: "M0,-32 A32,32 0 0 1 0,32 Z", fill: "color-mix(in srgb,var(--L) 55%,var(--surface))" }, R.rot);
    el("path", { d: "M0,32 A32,32 0 0 1 0,-32 Z", fill: "color-mix(in srgb,var(--N) 55%,var(--surface))" }, R.rot);
    txt(R.rot, 12, 5, "N", "t-m"); txt(R.rot, -20, 5, "S", "t-m");
    el("circle", { cx: 120, cy: 168, r: 4, fill: "var(--fg)" }, s);
    R.mtT = txt(s, 120, 238, "", "t-xs", { "text-anchor": "middle" });
    txt(s, 120, 104, "Motor đồng bộ", "t-xs", { "text-anchor": "middle" });
    // hộp số
    R.g = [[205, 120, 16, 10, -1, 0.5], [252, 172, 26, 16, 1, 0.31], [204, 228, 15, 9, -1, 0.21]].map(([x, y, r, z, dir, k]) => {
      const gg = el("g", { transform: `translate(${x},${y})` }, s);
      el("path", { d: banhRang(r, z), fill: "var(--metal)", stroke: "var(--fg)", "stroke-width": 1 }, gg); el("circle", { r: 3, fill: "var(--fg)" }, gg);
      return { gg, x, y, dir, k, a: 0 };
    });
    txt(s, 232, 268, "Hộp số giảm tốc", "t-xs", { "text-anchor": "middle" });
    // bánh cam
    R.cam = el("g", { transform: "translate(400,180)" }, s);
    R.camP = el("path", { d: "", fill: "var(--surface)", stroke: "var(--fg)", "stroke-width": 1.8 }, R.cam);
    R.arcL = el("path", { d: "", fill: "none", stroke: "var(--N)", "stroke-width": 7, opacity: .55 }, R.cam);
    R.arcX = el("path", { d: "", fill: "none", stroke: "var(--L)", "stroke-width": 7, opacity: .7 }, R.cam);
    el("line", { x1: 0, y1: 0, x2: 0, y2: -40, stroke: "var(--fg)", "stroke-width": 5, "stroke-linecap": "round" }, R.cam);
    el("circle", { r: 18, fill: "var(--metal)", stroke: "var(--fg)", "stroke-width": 1.2 }, R.cam);
    el("rect", { x: -3, y: -15, width: 6, height: 30, fill: "var(--fg)" }, R.cam);
    txt(s, 400, 300, "Bánh cam – núm xoay tay cùng trục", "t-xs", { "text-anchor": "middle" });
    // cần dò cam và tiếp điểm chuyển mạch
    R.rol = el("circle", { cx: 400, cy: 87, r: 7, fill: "var(--brass)", stroke: "var(--fg)" }, s);
    R.link = el("line", { x1: 400, y1: 87, x2: 440, y2: 87, stroke: "var(--fg)", "stroke-width": 3 }, s);
    R.blade = el("line", { x1: 440, y1: 87, x2: 560, y2: 114, stroke: "var(--copper)", "stroke-width": 4.5, "stroke-linecap": "round" }, s);
    el("path", { d: "M474,104 L480,96 L486,104 Z", fill: "var(--fg)" }, s);
    el("circle", { cx: 564, cy: 78, r: 5.5, fill: "var(--brass)", stroke: "var(--fg)" }, s); txt(s, 576, 74, "2", "t-m", { style: "fill:var(--accent);font-size:13px" });
    el("circle", { cx: 564, cy: 120, r: 5.5, fill: "var(--brass)", stroke: "var(--fg)" }, s); txt(s, 576, 134, "4", "t-m", { style: "fill:var(--accent);font-size:13px" });
    txt(s, 500, 66, "cần tiếp điểm (chân 3)", "t-xs t-mu", { "text-anchor": "middle" });
    // dây trong timer
    R.wi3 = taoDay(s, "M270,330 L270,300 L294,300 L294,40 L480,40 L480,100", R.ds);
    R.wi3m = taoDay(s, "M270,300 L80,300 L80,214 L104,214", R.ds);
    R.wi1 = taoDay(s, "M136,214 L150,214 L150,330", R.ds);
    R.wi4 = taoDay(s, "M564,126 L576,126 L576,292 L420,292 L420,330", R.ds);
    R.wi2 = taoDay(s, "M564,72 L596,72 L596,306 L520,306 L520,330", R.ds);
    // chân và dây ngoài
    [[150, "1"], [270, "3"], [420, "4"], [520, "2"]].forEach(([x, n]) => { el("rect", { x: x - 7, y: 326, width: 14, height: 22, fill: "var(--brass)", stroke: "var(--fg)" }, s); txt(s, x + 14, 366, n, "t-m", { style: "fill:var(--accent);font-size:15px" }); });
    R.wo3 = taoDay(s, "M270,450 L270,348", R.ds); R.wo1 = taoDay(s, "M150,348 L150,450", R.ds); R.wo4 = taoDay(s, "M420,348 L420,450", R.ds); R.wo2 = taoDay(s, "M520,348 L520,450", R.ds);
    txt(s, 264, 462, "từ thermostat (L)", "t-xs", { "text-anchor": "end" }); txt(s, 144, 462, "về giữa sò – cầu chì", "t-xs", { "text-anchor": "end" });
    txt(s, 414, 462, "→ máy nén, quạt", "t-xs", { "text-anchor": "end" }); txt(s, 636, 462, "→ sò, cầu chì, đ.trở", "t-xs", { "text-anchor": "end" });
    R.u = {}; [["3", 270, 398], ["1", 150, 398], ["4", 420, 398], ["2", 520, 418]].forEach(([k, x, y]) => R.u[k] = pill(s, x, y, 92, "pv"));
    R.dem = txt(s, 46, 316, "", "t-xs");
    return R;
  },
  cap(R, dt) {
    const M = X.M, T = XD.tL + XD.tX, phi = X.cam / T * 360;
    // biên dạng cam: vùng làm lạnh bán kính 86, vùng xả đá (rãnh) bán kính 70; góc tính theo chiều kim đồng hồ từ đỉnh
    const AL = XD.tL / T * 360, p = (a, r) => { const t = (a - 90) * Math.PI / 180; return `${(r * Math.cos(t)).toFixed(1)},${(r * Math.sin(t)).toFixed(1)}`; };
    if (R.camAL !== AL) {
      R.camAL = AL;
      set(R.camP, { d: `M${p(0, 86)} A86,86 0 ${AL > 180 ? 1 : 0} 1 ${p(AL, 86)} L${p(AL + 2, 70)} A70,70 0 0 1 ${p(358, 70)} Z` });
      set(R.arcL, { d: `M${p(2, 78)} A78,78 0 ${AL > 180 ? 1 : 0} 1 ${p(AL - 2, 78)}` }); set(R.arcX, { d: `M${p(AL + 3, 62)} A62,62 0 0 1 ${p(357, 62)}` });
    }
    R.cam.setAttribute("transform", `translate(400,180) rotate(${-phi})`);
    const rr = M.p34 ? 86 : 70; R.rr = R.rr === undefined ? rr : R.rr + (rr - R.rr) * Math.min(1, dt * 12);
    const yR = 180 - R.rr - 7;
    set(R.rol, { cy: yR }); set(R.link, { y1: yR, y2: yR });
    const yb = 96 - (yR - 96) * 2;
    set(R.blade, { y1: yR, y2: clamp(yb, 82, 116), stroke: M.V3 ? "var(--L)" : "var(--copper)" });
    if (M.tmQ) R.ga = (R.ga || 0) + dt * 360 * 1.2;
    R.rot.setAttribute("transform", `translate(120,168) rotate(${(R.ga || 0) % 360})`);
    R.g.forEach(g => { g.gg.setAttribute("transform", `translate(${g.x},${g.y}) rotate(${(g.dir * (R.ga || 0) * g.k * 0.2) % 360})`); });
    R.mtT.textContent = M.tmQ ? "đang quay" : M.tmTat ? "bị sò nối tắt – đứng" : M.tm ? "có điện nhưng kẹt" : M.V3 ? "mất đường về N – đứng" : "không có điện";
    const I4 = M.V4 ? 1.0 : 0, I2 = M.ht ? XP.Qht / 220 : 0, Itm = M.tm ? 220 / (XP.Rht + XP.Rtm) : 0;
    datDay(R.wo3, M.V3 ? "L" : null, I4 + I2 + Itm); datDay(R.wi3, M.V3 ? "L" : null, I4 + I2); datDay(R.wi3m, M.V3 ? "L" : null, Itm);
    datDay(R.wi1, M.J_L ? "L" : M.tm ? "N" : M.V3 ? "L" : null, Itm); datDay(R.wo1, M.J_L ? "L" : M.tm ? "N" : M.V3 ? "L" : null, Itm);
    datDay(R.wi4, M.V4 ? "L" : null, I4); datDay(R.wo4, M.V4 ? "L" : null, I4);
    datDay(R.wi2, M.V2 ? "L" : null, I2); datDay(R.wo2, M.V2 ? "L" : null, I2);
    const u = (k, v) => R.u[k].set(`U${k}–N ${fmt(v, v > 0 && v < 20 ? 1 : 0)} V`, v > 0);
    u("3", M.V3 ? 220 : 0); u("4", M.V4 ? 220 : 0); u("2", M.V2 ? 220 : 0); u("1", M.U1);
    const hm = h => `${Math.floor(h)} h ${String(Math.floor(h % 1 * 60)).padStart(2, "0")} ph`;
    R.dem.textContent = M.p34 ? `Đã đếm ${hm(X.cam)} / ${XD.tL} h làm lạnh – còn ${hm(XD.tL - X.cam)} đến xả đá` : `Đoạn xả đá: đã qua ${fmt((X.cam - XD.tL) * 60, 0)} / ${fmt(XD.tX * 60, 0)} phút`;
    const st = !M.V3 ? ["THERMOSTAT HỞ – TIMER ĐỨNG", "Chân 3 không có điện: motor timer, máy nén cùng dừng. Timer chỉ đếm thời gian máy nén chạy.", ""]
      : M.p34 ? (M.tmQ ? ["3–4: CHẠY LẠNH", "Chân 4 cấp điện máy nén, quạt; motor timer có điện qua 3–1 (về N qua cầu chì nhiệt, điện trở xả đá – dòng vài mA), cam quay chậm.", "g"]
        : ["3–4: MOTOR TIMER KHÔNG QUAY", XD.loi === "tmDut" ? "Cuộn motor đứt: timer kẹt ở 3–4, tủ không bao giờ xả đá, dàn đóng tuyết dày." : "Cầu chì nhiệt hoặc điện trở xả đá đứt: motor mất đường về N, timer đứng ở 3–4 – không bao giờ xả đá.", "b"])
      : M.ht ? ["3–2: XẢ ĐÁ – MOTOR BỊ NỐI TẮT", "Sò lạnh đóng: điểm giữa sò – cầu chì mang pha L, hai đầu motor cùng điện thế nên motor đứng; điện trở xả đá nung dàn.", "w"]
      : M.tmQ ? ["3–2: NHỎ GIỌT", "Sò lạnh đã hở: điện trở tắt, motor timer quay lại hết đoạn cam xả đá rồi chuyển về 3–4.", "w"]
      : ["3–2: TIMER ĐỨNG", "Không có dòng xả đá và motor không có đường về N (cầu chì nhiệt / điện trở đứt) – máy nén không chạy.", "b"];
    return { st, cards: [the_("Vị trí cam", fmt(X.cam, 2), "h"), the_("Tiếp điểm", M.p34 ? "3–4" : "3–2", "", M.p34 ? "on" : "al"), the_("Motor timer", M.tmQ ? "QUAY" : "ĐỨNG", "", M.tmQ ? "on" : "off"),
      the_("Máy nén", M.mn ? "CHẠY" : "DỪNG", "", M.mn ? "on" : "off"), the_("Điện trở xả đá", M.ht ? "NÓNG" : "TẮT", "", M.ht ? "al" : "off"), the_("Dàn lạnh", fmt(X.Te, 1), "°C")] };
  },
  ctl: `<span class="lab">Khoảng làm lạnh của cam</span><div class="seg" id="s_tl"></div>
    <span class="lab">Thermostat</span><div class="seg" id="s_th"></div>
    <span class="lab">Núm xoay tay</span><div class="row"><button type="button" class="btn" id="b_xa">↻ Xoay sang xả đá</button><button type="button" class="btn" id="b_lanh">↻ Về làm lạnh</button></div>
    <span class="lab">Tốc độ mô phỏng</span><div class="seg" id="s_toc"></div>
    <span class="lab">Giả lập hư hỏng</span><div class="seg" id="s_loi"></div>`,
  gan() {
    segUI($("s_tl"), [[6, "6 h"], [8, "8 h"], [10, "10 h"], [12, "12 h"]], () => XD.tL, v => { const xa = X.cam >= XD.tL; if (xa) X.cam = v + (X.cam - XD.tL); else X.cam = Math.min(X.cam, v - 0.01); XD.tL = v; X.M = machXD(); }, SEGS_DV);
    segUI($("s_th"), [["tu", "Tự động<small>chạy 25 ph – nghỉ 15 ph</small>"], ["dong", "Luôn đóng"], ["ho", "Hở"]], () => XD.thMode, v => { XD.thMode = v; }, SEGS_DV);
    $("b_xa").onclick = () => xoayTimer(true); $("b_lanh").onclick = () => xoayTimer(false);
    segUI($("s_toc"), [[60, "×60"], [600, "×600"], [3600, "×3600"]], () => XD.toc, v => { XD.toc = v; }, SEGS_DV);
    segUI($("s_loi"), [["", "Bình thường"], ["tmDut", "Motor timer đứt", "bad"], ["ccDut", "Cầu chì nhiệt đứt", "bad"]], () => XD.loi, v => { XD.loi = v; }, SEGS_DV);
  },
  dmm: [["Chân 3 – 1: cuộn motor (Ω, tháo rời)", () => XD.loi === "tmDut" ? ["OL", "Ω", "Hở mạch: đứt cuộn motor → thay timer."] : ["16,0", "kΩ", "Cuộn motor đồng bộ ≈ 7 – 20 kΩ tùy hãng (mô phỏng 16 kΩ)."]],
    ["Chân 3 – 4 (Ω)", () => X.M.p34 ? ["0,05", "Ω", "Thông: cam đang ở đoạn làm lạnh."] : ["OL", "Ω", "Hở: cam đang ở đoạn xả đá (3–2)."]],
    ["Chân 3 – 2 (Ω)", () => !X.M.p34 ? ["0,05", "Ω", "Thông: cam đang ở đoạn xả đá."] : ["OL", "Ω", "Hở: cam đang ở đoạn làm lạnh. Xoay núm đến khi nghe 'tách' sẽ chuyển sang thông."]],
    ["Chân 2 – 4 (Ω)", () => ["OL", "Ω", "Luôn hở: 4 và 2 không bao giờ cùng nối với 3."]],
    ["Chân 1 – 4 (Ω)", () => X.M.p34 ? (XD.loi === "tmDut" ? ["OL", "Ω", "Đứt cuộn motor."] : ["16,0", "kΩ", "Qua cuộn motor (1→3) và tiếp điểm 3–4 đang đóng."]) : ["OL", "Ω", "Tiếp điểm 3–4 đang hở."]],
    ["Điện áp chân 1 – N (đang có điện)", () => [fmt(X.M.U1, X.M.U1 > 0 && X.M.U1 < 20 ? 1 : 0), "V~", "3–4 + motor quay: chân 1 chỉ ≈ 4 V (sụt áp trên điện trở xả đá 302 Ω nối tiếp motor 16 kΩ). Xả đá, sò đóng: chân 1 = 220 V."]]],
  charts: [{ id: "c1", t: "Vòng cam timer", sub: "xanh: 3–4 làm lạnh · đỏ: 3–2 xả đá · vạch: vị trí hiện tại (giờ máy chạy)" }, { id: "c2", t: "Trạng thái theo thời gian", sub: "12 giờ gần nhất (thời gian thực của tủ)" }],
  veCharts() {
    const T = XD.tL + XD.tX;
    veChart($("c1"), { H: 170, x: [0, T], y: [0, 1], yt: [], xl: "giờ máy nén chạy (h)", bands: [{ x0: 0, x1: XD.tL, c: "var(--N)", o: .35 }, { x0: XD.tL, x1: T, c: "var(--L)", o: .7 }],
      vl: [{ x: X.cam, c: "var(--fg)", d: "0", t: X.M.p34 ? "3–4" : "3–2" }], extra: (fx, fy) => `<text x="${(fx(0) + fx(XD.tL)) / 2}" y="${fy(0.45)}" text-anchor="middle" style="fill:var(--fg);font-size:13px">3–4 chạy lạnh ${XD.tL} h</text><text x="${fx(T) - 4}" y="${fy(0.9) - 4}" text-anchor="end" style="fill:var(--L);font-size:11px">3–2: ${fmt(XD.tX * 60, 0)} ph</text>` });
    const tr = X.tr, tn = X.t / 3600, x0 = Math.max(0, tn - 12);
    const lane = (i, b) => tr.map(r => [r[0], b + 0.62 * r[i]]);
    veChart($("c2"), { x: [x0, Math.max(x0 + 2, tn)], y: [0, 4.2], yt: [0.3, 1.3, 2.3, 3.3], yf: v => ["motor timer", "điện trở", "máy nén", "thermostat"][Math.round(v - 0.3)], ml: 82, xl: "thời gian (h)",
      ser: [{ pts: lane(7, 3), c: "var(--accent)", step: 1 }, { pts: lane(5, 2), c: "var(--ok)", step: 1 }, { pts: lane(4, 1), c: "var(--hot)", step: 1 }, { pts: lane(6, 0), c: "var(--c2)", step: 1 }] });
  },
  txt: [["Nhiệm vụ – vị trí", `<ul class="k"><li>Tự động chuyển tủ sang <b>xả đá</b> sau một khoảng thời gian máy nén chạy (thường 6 – 12 h), rồi trở về làm lạnh.</li><li>Đặt trong hộp điều khiển cạnh thermostat; chân 3 nối sau thermostat nên <b>chỉ đếm thời gian máy nén làm việc</b>.</li></ul>`],
    ["Cấu tạo", `<ul class="k"><li><b>Motor đồng bộ</b> 220 V – 50 Hz (rô to nam châm vĩnh cửu, cuộn dây vài – vài chục kΩ, dòng vài mA).</li><li><b>Hộp số giảm tốc</b> nhiều cấp kéo <b>bánh cam</b> quay rất chậm (một vòng ≈ 8 h + đoạn xả đá).</li><li><b>Cần dò cam và tiếp điểm chuyển mạch</b>: chân chung 3 chuyển giữa 4 (làm lạnh) và 2 (xả đá).</li><li><b>Núm xoay tay</b> cùng trục cam – dùng ép xả đá khi kiểm tra. Bốn chân: <b>3–1 motor · 3–4 lạnh · 3–2 xả đá</b>.</li></ul>`],
    ["Nguyên lý làm việc", `<ul class="k"><li><b>3–4:</b> máy nén, quạt chạy; motor timer có điện qua 3–1, dòng về N qua cầu chì nhiệt và điện trở xả đá (≈ 13 mA – điện trở không nóng). Cam quay.</li><li>Hết đoạn làm lạnh, cần dò rơi vào rãnh cam → chuyển <b>3–2</b>: máy nén, quạt dừng; điện trở xả đá có điện qua sò lạnh (đang đóng).</li><li>Khi sò đóng, chân 1 mang pha L như chân 3 → <b>motor bị nối tắt, đứng yên</b> suốt lúc nung. Dàn lên +10 °C sò hở: điện trở tắt, motor quay lại (nhỏ giọt) hết rãnh cam rồi về 3–4.</li><li>Nhờ vậy thời gian xả đá tự điều chỉnh theo lượng tuyết: tuyết nhiều thì nung lâu.</li></ul>`],
    ["Kiểm tra – đo", `<ul class="k"><li>Đo Ω: 3–1 vài – vài chục kΩ (cuộn motor); 3–4 hoặc 3–2 thông tùy vị trí cam, không bao giờ cả hai; 2–4 luôn hở.</li><li>Xoay núm theo chiều kim đồng hồ đến khi nghe "tách": tủ chuyển sang xả đá (máy nén dừng). Dùng để thử mạch xả đá.</li><li>Đánh dấu vị trí núm, để máy chạy 1 giờ: núm phải dịch chuyển.</li></ul>`],
    ["Hư hỏng thường gặp", `<ul class="k"><li><b>Motor timer đứt / kẹt bánh răng</b>: kẹt ở 3–4 thì không xả đá (tuyết bám kín dàn, ngăn mát hết lạnh trước); kẹt ở 3–2 thì máy nén không chạy.</li><li><b>Cầu chì nhiệt hoặc điện trở xả đá đứt</b>: motor mất đường về N nên timer cũng đứng – kiểm tra cả mạch xả đá trước khi kết luận hỏng timer.</li><li>Cháy rỗ tiếp điểm 3–4: máy nén chập chờn. Thay timer đúng sơ đồ chân và thời gian chu kỳ.</li></ul>`]]
};

/* ---------- 3. CẢM BIẾN LẠNH – SÒ LẠNH ---------- */
function veDan(s, R, x0, y0) {         // cụm dàn lạnh nhỏ + điện trở xả đá
  el("rect", { x: x0, y: y0, width: 220, height: 250, rx: 8, fill: "color-mix(in srgb,var(--cold) 7%,var(--surface))", stroke: "var(--line)" }, s);
  txt(s, x0 + 10, y0 + 18, "DÀN LẠNH (sau ngăn đông)", "t-xs t-mu");
  for (let i = 0; i < 11; i++) el("line", { x1: x0 + 24 + i * 17, y1: y0 + 34, x2: x0 + 24 + i * 17, y2: y0 + 206, stroke: "var(--metal2)", "stroke-width": 1 }, s);
  R.ong = [];
  for (let r = 0; r < 5; r++) { R.ong.push(el("line", { x1: x0 + 16, y1: y0 + 50 + r * 34, x2: x0 + 204, y2: y0 + 50 + r * 34, stroke: "var(--copper)", "stroke-width": 8, "stroke-linecap": "round" }, s)); }
  R.tuyet = el("rect", { x: x0 + 12, y: y0 + 36, width: 196, height: 170, rx: 6, fill: "var(--surface)", opacity: 0 }, s);
  R.ht = el("path", { d: `M${x0 + 14},${y0 + 226} ` + Array.from({ length: 12 }, (_, i) => `l8,${i % 2 ? -10 : 10} l8,${i % 2 ? 10 : -10}`).join(" "), fill: "none", stroke: "var(--fg)", "stroke-width": 3 }, s);
  txt(s, x0 + 110, y0 + 248, "điện trở xả đá 160 W", "t-xs t-mu", { "text-anchor": "middle" });
  R.teT = txt(s, x0 + 214, y0 + 18, "", "t-m", { "text-anchor": "end" });
}
function capDan(R) {
  R.ong.forEach(o => o.setAttribute("stroke", X.Te < -2 ? "var(--cold)" : X.Te > 15 ? "var(--hot)" : "var(--copper)"));
  set(R.tuyet, { opacity: clamp(X.ice / 700, 0, 0.75) });
  set(R.ht, { stroke: X.M.ht ? "var(--hot)" : "var(--fg)", "stroke-width": X.M.ht ? 5 : 3 }); R.ht.classList.toggle("blink", X.M.ht);
  R.teT.textContent = `${fmt(X.Te, 1)} °C`;
}
TB.so = {
  ten: "Cảm biến lạnh", phu: "sò lạnh – đĩa lưỡng kim xả đá", ki: "SÒ",
  tieu: "Cảm biến lạnh (sò lạnh) – đĩa lưỡng kim kẹp trên ống dàn lạnh, đóng < −5 °C, hở > +10 °C",
  ve(s) {
    const R = { ds: [] };
    veDan(s, R, 10, 40);
    el("rect", { x: 168, y: 146, width: 30, height: 26, rx: 5, fill: "var(--fg)" }, s); txt(s, 183, 190, "sò", "t-xs", { "text-anchor": "middle" });
    el("path", { d: "M198,146 L330,104 M198,172 L330,436", class: "call" }, s);
    // phóng to mặt cắt
    el("rect", { x: 330, y: 70, width: 300, height: 390, rx: 14, fill: "var(--surface)", stroke: "var(--accent)", "stroke-dasharray": "6 4" }, s);
    txt(s, 344, 92, "Mặt cắt sò lạnh (phóng to)", "t-v");
    R.ongZ = el("circle", { cx: 480, cy: 420, r: 26, fill: "var(--copper)", stroke: "var(--fg)" }, s);
    el("path", { d: "M440,412 Q480,372 520,412", fill: "none", stroke: "var(--metal2)", "stroke-width": 4 }, s);
    txt(s, 520, 446, "ống dàn lạnh + kẹp", "t-xs t-mu");
    el("path", { d: "M400,380 L400,190 L560,190 L560,380 Z", fill: "color-mix(in srgb,var(--plastic) 60%,var(--surface))", stroke: "var(--fg)", "stroke-width": 1.6 }, s);
    R.de = el("rect", { x: 404, y: 364, width: 152, height: 14, fill: "var(--metal)" }, s);
    txt(s, 566, 376, "đế kim loại", "t-xs t-mu");
    R.dia1 = el("path", { d: "", fill: "none", stroke: "var(--invar)", "stroke-width": 5, "stroke-linecap": "round" }, s);
    R.dia2 = el("path", { d: "", fill: "none", stroke: "var(--brass)", "stroke-width": 5, "stroke-linecap": "round" }, s);
    call(s, 420, 330, 340, 300); txt(s, 340, 290, "Đĩa lưỡng kim", "t-xs", { "text-anchor": "start" });
    txt(s, 566, 314, "trên: giãn ít", "t-xs", { style: "fill:var(--invar)" }); txt(s, 566, 328, "dưới: giãn nhiều", "t-xs", { style: "fill:var(--brass)" });
    R.pin = el("rect", { x: 475, y: 0, width: 10, height: 10, fill: "var(--ceramic)" }, s);
    txt(s, 566, 270, "chốt sứ", "t-xs t-mu");
    el("circle", { cx: 416, cy: 236, r: 4, fill: "var(--fg)" }, s);
    R.blade = el("line", { x1: 416, y1: 236, x2: 540, y2: 250, stroke: "var(--copper)", "stroke-width": 4, "stroke-linecap": "round" }, s);
    el("circle", { cx: 536, cy: 226, r: 5, fill: "var(--brass)", stroke: "var(--fg)" }, s);
    txt(s, 566, 230, "tiếp điểm", "t-xs t-mu");
    R.w1 = taoDay(s, "M430,110 L430,160 L416,190 L416,236", R.ds); R.w2 = taoDay(s, "M536,222 L536,160 L536,110", R.ds);
    txt(s, 424, 124, "← chân 2 timer", "t-xs", { "text-anchor": "end" }); txt(s, 544, 124, "→ cầu chì nhiệt", "t-xs");
    R.tt = txt(s, 16, 330, "", "t-m", { style: "font-size:14px" });
    return R;
  },
  cap(R) {
    capDan(R);
    const dong = X.M.soC;
    // độ võng đĩa: đóng (lạnh) lồi lên, hở (ấm) lõm xuống; thêm biến dạng nhỏ liên tục theo nhiệt độ
    const v = (dong ? 12 : -10) + clamp(-(X.Te - 2) / 30, -1, 1) * 3, y0 = 344;
    const arc = dy => `M420,${y0 + dy} Q480,${y0 + dy - 2 * v} 540,${y0 + dy}`;
    set(R.dia1, { d: arc(-3) }); set(R.dia2, { d: arc(3) });
    const yTop = y0 - v - 6, yBl = dong ? 230 : 252;
    set(R.pin, { y: yBl + 4, height: Math.max(4, yTop - yBl - 4) });
    set(R.blade, { y2: yBl, stroke: dong ? "var(--ok)" : "var(--copper)" });
    set(R.ongZ, { fill: mauNhiet(X.Te, -25, 40) });
    const I = X.M.ht ? XP.Qht / 220 : 0;
    datDay(R.w1, X.M.V2 ? "L" : null, I); datDay(R.w2, X.M.J_L ? "L" : null, I);
    R.tt.textContent = `Dàn ${fmt(X.Te, 1)} °C · ${dong ? "ĐÓNG ≈ 0 Ω" : "HỞ (∞)"}`;
    const st = XD.loi === "soHo" ? ["SÒ HỎNG – LUÔN HỞ", "Đĩa lưỡng kim không lật khi lạnh: đến kỳ xả đá điện trở không nóng, tuyết bám ngày càng dày.", "b"]
      : XD.loi === "soDinh" ? ["SÒ DÍNH – LUÔN ĐÓNG", "Hết tuyết dàn vẫn bị nung: nhiệt độ vượt +10 °C, tiếp tục tăng đến khi cầu chì nhiệt 72 °C đứt.", "b"]
      : dong ? (X.M.ht ? ["ĐÓNG – ĐANG NUNG XẢ ĐÁ", `Dàn ${fmt(X.Te, 1)} °C < +10 °C: sò còn đóng, điện trở xả đá có điện, tuyết còn ${fmt(X.ice, 0)} g.`, "w"] : ["ĐÓNG – SẴN SÀNG XẢ ĐÁ", `Dàn ${fmt(X.Te, 1)} °C đã dưới −5 °C: đĩa lưỡng kim lồi lên đẩy chốt, tiếp điểm đóng (chờ timer chuyển 3–2).`, "g"])
      : ["HỞ", `Dàn ${fmt(X.Te, 1)} °C: đĩa lõm xuống, tiếp điểm hở. Chỉ đóng lại khi dàn lạnh xuống −5 °C.`, ""];
    return { st, cards: [the_("Dàn lạnh", fmt(X.Te, 1), "°C"), the_("Sò lạnh", dong ? "ĐÓNG" : "HỞ", "", dong ? "on" : "off"), the_("Điện trở xả đá", X.M.ht ? "NÓNG" : "TẮT", "", X.M.ht ? "al" : "off"),
      the_("Tuyết bám", fmt(X.ice, 0), "g"), the_("Timer", X.M.p34 ? "3–4" : "3–2", ""), the_("Cầu chì nhiệt", X.cc && XD.loi !== "ccDut" ? "TỐT" : "ĐỨT", "", X.cc && XD.loi !== "ccDut" ? "on" : "al")] };
  },
  ctl: `<span class="lab">Nhiệt độ dàn lạnh</span><div class="seg" id="s_mode"></div>
    <label class="rng" id="l_te">Nhiệt độ dàn (kéo tay) <b id="o_te"></b><input type="range" id="i_te" min="-30" max="30" step="0.5"></label>
    <div class="row"><button type="button" class="btn" id="b_xa">↻ Ép xả đá ngay (xoay timer)</button></div>
    <span class="lab">Tốc độ mô phỏng</span><div class="seg" id="s_toc"></div>
    <span class="lab">Giả lập hư hỏng</span><div class="seg" id="s_loi"></div>`,
  gan() {
    segUI($("s_mode"), [["tu", "Tự động<small>chu kỳ lạnh – xả đá</small>"], ["tay", "Kéo tay<small>đặt nhiệt độ dàn</small>"]], () => XD.teTay === null ? "tu" : "tay", v => { XD.teTay = v === "tay" ? Math.round(X.Te * 2) / 2 : null; }, SEGS_DV);
    rngUI($("i_te"), $("o_te"), () => XD.teTay ?? Math.round(X.Te * 2) / 2, v => { XD.teTay = v; }, v => fmt(v, 1) + " °C", RNGS_DV);
    $("b_xa").onclick = () => xoayTimer(true);
    segUI($("s_toc"), [[60, "×60"], [600, "×600"], [3600, "×3600"]], () => XD.toc, v => { XD.toc = v; }, SEGS_DV);
    segUI($("s_loi"), [["", "Bình thường"], ["soHo", "Sò hỏng – luôn hở", "bad"], ["soDinh", "Sò dính – luôn đóng", "bad"]], () => XD.loi, v => { XD.loi = v; }, SEGS_DV);
  },
  dmm: [["Hai dây sò (thang Ω, tháo rời)", () => X.M.soC ? ["0,08", "Ω", `Đang ${fmt(X.Te, 1)} °C: sò đóng. Sò tốt: ở nhiệt độ phòng phải HỞ; cho vào ngăn đông 10 – 15 phút (dưới −5 °C) phải THÔNG.`] : ["OL", "Ω", `Đang ${fmt(X.Te, 1)} °C: sò hở – bình thường ở nhiệt độ phòng. Làm lạnh dưới −5 °C vẫn OL → sò hỏng.`]],
    ["Điện áp chân 2 – điểm giữa (đang xả đá)", () => X.M.V2 ? (X.M.soC ? ["0,0", "V~", "Sò đóng: hai đầu cùng pha L."] : ["216", "V~", "Sò hở: một đầu là pha L, đầu kia về N qua cầu chì, điện trở (và motor timer)."]) : ["0,0", "V~", "Chân 2 chưa có điện (timer đang ở 3–4)."]]],
  charts: [{ id: "c1", t: "Đặc tính đóng – hở (vòng trễ)", sub: "lạnh dần: đóng ở −5 °C · ấm dần: hở ở +10 °C · chấm: trạng thái hiện tại" }, { id: "c2", t: "Nhiệt độ dàn lạnh và sò lạnh", sub: "12 giờ gần nhất · vùng cam: điện trở xả đá nóng · vùng xanh: sò đóng" }],
  veCharts() {
    veChart($("c1"), { x: [-30, 30], y: [-0.2, 1.25], yt: [0, 1], yf: v => v ? "đóng" : "hở", ml: 50, xl: "nhiệt độ dàn (°C)",
      ser: [{ pts: [[30, 0], [-5, 0], [-5, 1], [-30, 1]], c: "var(--cold)", w: 2.5, name: "lạnh dần" }, { pts: [[-30, 1.04], [10, 1.04], [10, 0.04], [30, 0.04]], c: "var(--hot)", w: 2.5, d: "6 4", name: "ấm dần" }],
      arr: [{ x0: -5, y0: 0.3, x1: -5, y1: 0.7, c: "var(--cold)" }, { x0: 10, y0: 0.7, x1: 10, y1: 0.3, c: "var(--hot)" }],
      pts: [{ x: clamp(X.Te, -30, 30), y: X.M.soC ? 1 : 0, c: "var(--accent)", r: 7 }] });
    const tr = X.tr, tn = X.t / 3600, x0 = Math.max(0, tn - 12);
    const band = (i, c) => { const b = []; let s0 = null; tr.forEach((r, k) => { if (r[i] && s0 === null) s0 = r[0]; if ((!r[i] || k === tr.length - 1) && s0 !== null) { b.push({ x0: s0, x1: r[0], c, o: .16 }); s0 = null; } }); return b; };
    veChart($("c2"), { x: [x0, Math.max(x0 + 2, tn)], y: [-30, 40], xl: "thời gian (h)", yl: "°C", bands: [...band(3, "var(--cold)"), ...band(4, "var(--hot)")],
      ser: [{ pts: tr.map(r => [r[0], r[1]]), c: "var(--accent)", name: "dàn lạnh" }], hl: [{ y: -5, c: "var(--cold)", t: "−5 °C đóng" }, { y: 10, c: "var(--hot)", t: "+10 °C hở" }] });
  },
  txt: [["Nhiệm vụ – vị trí", `<ul class="k"><li>Cho phép điện trở xả đá làm việc khi dàn còn tuyết (dàn lạnh) và <b>ngắt điện trở khi dàn đã sạch tuyết</b> (+10 °C) – kết thúc xả đá theo nhiệt độ.</li><li>Kẹp trên ống dàn lạnh (thường ở đầu ra), nối tiếp sau chân 2 của timer, trước cầu chì nhiệt.</li></ul>`],
    ["Cấu tạo", `<ul class="k"><li>Vỏ nhựa kín nước, <b>đế kim loại</b> áp sát ống dàn để truyền nhiệt.</li><li><b>Đĩa lưỡng kim</b> dập lồi: hai lớp kim loại có hệ số giãn nở khác nhau (lớp dưới giãn nhiều, lớp trên giãn ít) cán dính nhau.</li><li><b>Chốt sứ</b> cách điện truyền chuyển động đĩa lên <b>lá tiếp điểm</b>; hai dây ra (thường màu giống nhau, không phân cực).</li></ul>`],
    ["Nguyên lý làm việc", `<ul class="k"><li>Dàn lạnh xuống <b>−5 °C</b> (lúc chạy lạnh): lớp dưới co nhiều hơn, đĩa <b>lật nhanh</b> sang lồi lên, đẩy chốt đóng tiếp điểm – sò sẵn sàng cho kỳ xả đá.</li><li>Timer chuyển 3–2: dòng qua sò → cầu chì → điện trở xả đá, dàn nóng lên; tuyết tan giữ dàn ở 0 °C.</li><li>Hết tuyết, dàn lên <b>+10 °C</b>: đĩa lật về lõm, <b>tiếp điểm hở</b>, điện trở tắt; motor timer quay lại hết đoạn nhỏ giọt rồi về 3–4.</li><li>Vòng trễ 15 K giúp sò không đóng lại ngay trong lúc nước đang nhỏ giọt.</li></ul>`],
    ["Kiểm tra – đo", `<ul class="k"><li>Ở nhiệt độ phòng đo hai dây: <b>OL</b> (bình thường). Bỏ sò vào ngăn đông 10 – 15 phút, đo nhanh: <b>≈ 0 Ω</b>.</li><li>Thử điện trở xả đá khi dàn còn ấm: nối tắt hai dây sò rồi xoay timer sang 3–2 – <b>không để lâu</b> vì dàn sẽ quá nhiệt làm đứt cầu chì nhiệt.</li></ul>`],
    ["Hư hỏng thường gặp", `<ul class="k"><li><b>Sò luôn hở</b> (mỏi đĩa, hở mối nối, ngấm nước): không xả đá – tuyết bám dày, ngăn mát kém lạnh trước, sau đó cả ngăn đông.</li><li><b>Sò dính</b>: điện trở nung quá lâu, dàn quá nhiệt → <b>cầu chì nhiệt đứt</b>, có thể làm biến dạng vách nhựa. Thay đúng dải nhiệt độ (đóng/hở).</li></ul>`]]
};

/* ---------- 4. CẢM BIẾN NÓNG – CẦU CHÌ NHIỆT ---------- */
TB.cc = {
  ten: "Cảm biến nóng", phu: "sò nóng – cầu chì nhiệt 72 °C", ki: "CC",
  tieu: "Cảm biến nóng (cầu chì nhiệt 72 °C) – bảo vệ quá nhiệt khi xả đá",
  ve(s) {
    const R = { ds: [] };
    veDan(s, R, 10, 40);
    el("rect", { x: 150, y: 248, width: 44, height: 12, rx: 6, fill: "var(--metal)", stroke: "var(--fg)" }, s); txt(s, 172, 278, "cầu chì nhiệt", "t-xs", { "text-anchor": "middle" });
    el("path", { d: "M194,248 L300,170 M194,260 L300,330", class: "call" }, s);
    el("rect", { x: 236, y: 120, width: 396, height: 250, rx: 14, fill: "var(--surface)", stroke: "var(--accent)", "stroke-dasharray": "6 4" }, s);
    txt(s, 250, 142, "Mặt cắt cầu chì nhiệt kiểu viên nhạy nhiệt (phóng to)", "t-v");
    // vỏ kim loại
    el("rect", { x: 300, y: 196, width: 290, height: 80, rx: 10, fill: "color-mix(in srgb,var(--metal) 50%,var(--surface))", stroke: "var(--fg)", "stroke-width": 1.8 }, s);
    el("rect", { x: 300, y: 204, width: 40, height: 64, fill: "var(--ceramic)", opacity: .75 }, s); txt(s, 320, 296, "sứ cách điện", "t-xs t-mu", { "text-anchor": "middle" });
    R.wA = taoDay(s, "M250,236 L350,236", R.ds); el("rect", { x: 340, y: 230, width: 14, height: 12, fill: "var(--metal2)" }, s);
    R.star = el("rect", { x: 356, y: 210, width: 10, height: 52, rx: 2, fill: "var(--brass)", stroke: "var(--fg)" }, s);
    R.lxT = el("path", { d: "", fill: "none", stroke: "var(--muted)", "stroke-width": 1.6 }, s);
    R.lxN = el("path", { d: "", fill: "none", stroke: "var(--fg)", "stroke-width": 2.2 }, s);
    R.dia = el("rect", { x: 0, y: 206, width: 6, height: 60, fill: "var(--metal2)" }, s);
    R.pel = el("path", { d: "", fill: "color-mix(in srgb,var(--c3) 55%,var(--surface))", stroke: "var(--fg)" }, s);
    R.wB = taoDay(s, "M590,236 L630,236", R.ds);
    txt(s, 361, 190, "tiếp điểm trượt", "t-xs", { "text-anchor": "middle" }); txt(s, 452, 190, "lò xo nén", "t-xs", { "text-anchor": "middle" }); txt(s, 548, 190, "viên nhạy nhiệt", "t-xs", { "text-anchor": "middle" });
    txt(s, 252, 228, "dây vào", "t-xs t-mu"); txt(s, 628, 228, "dây ra", "t-xs t-mu", { "text-anchor": "end" });
    // thang nhiệt độ
    R.x = T => 260 + (T + 30) / 130 * 350;
    el("rect", { x: 260, y: 322, width: 350, height: 10, rx: 5, fill: "var(--line)" }, s);
    R.bar = el("rect", { x: 260, y: 322, width: 0, height: 10, rx: 5, fill: "var(--hot)" }, s);
    [-30, 0, 30, 72, 100].forEach(t => { el("line", { x1: R.x(t), y1: 334, x2: R.x(t), y2: 340, stroke: t === 72 ? "var(--bad)" : "var(--muted)", "stroke-width": t === 72 ? 2.5 : 1 }, s); txt(s, R.x(t), 354, t + " °C", "t-xs", { "text-anchor": "middle", style: t === 72 ? "fill:var(--bad);font-weight:600" : "" }); });
    R.tt = txt(s, 250, 410, "", "t-m", { style: "font-size:14px" }); R.tt2 = txt(s, 250, 430, "", "t-xs t-mu");
    return R;
  },
  cap(R) {
    capDan(R);
    const tot = X.cc && XD.loi !== "ccDut";
    const sx = tot ? 356 : 398, px = tot ? 470 : 470;
    set(R.star, { x: sx, fill: tot ? "var(--brass)" : "var(--muted)" });
    const zz = (x1, x2, y, a, n) => { let d = `M${x1},${y}`; for (let i = 1; i <= n; i++) d += ` L${(x1 + (x2 - x1) * (i - 0.5) / n).toFixed(1)},${y + (i % 2 ? -a : a)}`; return d + ` L${x2},${y}`; };
    set(R.lxN, { d: zz(sx + 10, tot ? px : 556, 236, 18, 9) });
    set(R.lxT, { d: zz(346, sx, 236, 8, 4) });
    set(R.dia, { x: tot ? px : 556 });
    set(R.pel, { d: tot ? "M478,206 L582,206 L582,266 L478,266 Z" : "M562,262 Q570,250 586,254 L588,272 L562,272 Z" });
    datDay(R.wA, X.M.J_L ? "L" : X.M.tm ? "L" : null, X.M.ht ? XP.Qht / 220 : X.M.tm ? 0.013 : 0);
    datDay(R.wB, tot && (X.M.ht || X.M.tm) ? (X.M.ht ? "L" : "L") : null, X.M.ht ? XP.Qht / 220 : X.M.tm ? 0.013 : 0);
    set(R.bar, { width: clamp(R.x(X.Tcc) - 260, 0, 350), fill: X.Tcc >= 72 ? "var(--bad)" : "var(--hot)" });
    R.tt.textContent = `Cầu chì ${fmt(X.Tcc, 1)} °C · ${tot ? "≈ 0 Ω (thông)" : "ĐỨT – ∞"}`;
    R.tt2.textContent = tot ? "Viên nhạy nhiệt rắn giữ lò xo nén, tiếp điểm trượt ép vào điện cực." : "Viên nhạy nhiệt chảy lỏng: lò xo nén bung ra, lò xo nhả đẩy tiếp điểm rời điện cực – không tự phục hồi.";
    const st = !tot ? ["ĐỨT – HỞ MẠCH VĨNH VIỄN", XD.loi === "ccDut" ? "Cầu chì đã đứt: điện trở xả đá không có điện, motor timer mất đường về N nên timer đứng yên." : `Nhiệt độ đã vượt ${XP.cc} °C: cầu chì đứt bảo vệ – phải tìm nguyên nhân (thường do sò dính) rồi thay cầu chì mới.`, "b"]
      : X.M.ht ? ["THÔNG – ĐANG XẢ ĐÁ", `Dòng xả đá ${fmt(XP.Qht / 220, 2)} A đi qua cầu chì; nhiệt độ cầu chì ${fmt(X.Tcc, 1)} °C (đứt ở ${XP.cc} °C).`, X.Tcc > 40 ? "w" : "g"]
      : ["THÔNG", `≈ 0 Ω. Dòng motor timer (≈ 13 mA) đi qua cầu chì khi timer ở 3–4. Nhiệt độ ${fmt(X.Tcc, 1)} °C.`, "g"];
    return { st, cards: [the_("Nhiệt độ cầu chì", fmt(X.Tcc, 1), "°C"), the_("Ngưỡng đứt", XP.cc, "°C"), the_("Trạng thái", tot ? "THÔNG" : "ĐỨT", "", tot ? "on" : "al"),
      the_("Dàn lạnh", fmt(X.Te, 1), "°C"), the_("Sò lạnh", X.M.soC ? "ĐÓNG" : "HỞ", "", X.M.soC ? "on" : "off"), the_("Điện trở xả đá", X.M.ht ? "NÓNG" : "TẮT", "", X.M.ht ? "al" : "off")] };
  },
  ctl: `<span class="lab">Nhiệt độ cầu chì</span><div class="seg" id="s_mode"></div>
    <label class="rng" id="l_t">Nhiệt độ (kéo tay) <b id="o_t"></b><input type="range" id="i_t" min="-30" max="100" step="1"></label>
    <div class="row"><button type="button" class="btn" id="b_xa">↻ Ép xả đá ngay</button><button type="button" class="btn" id="b_moi">🔧 Thay cầu chì mới</button></div>
    <span class="lab">Tốc độ mô phỏng</span><div class="seg" id="s_toc"></div>
    <span class="lab">Giả lập hư hỏng</span><div class="seg" id="s_loi"></div>
    <span class="note">Thử: chọn “Sò dính”, ép xả đá rồi quan sát nhiệt độ dàn vượt +10 °C, tăng đến 72 °C thì cầu chì đứt.</span>`,
  gan() {
    segUI($("s_mode"), [["tu", "Tự động<small>theo dàn lạnh, điện trở</small>"], ["tay", "Kéo tay<small>đặt nhiệt độ</small>"]], () => XD.tccTay === null ? "tu" : "tay", v => { XD.tccTay = v === "tay" ? Math.round(X.Tcc) : null; }, SEGS_DV);
    rngUI($("i_t"), $("o_t"), () => XD.tccTay ?? Math.round(X.Tcc), v => { XD.tccTay = v; }, v => fmt(v, 0) + " °C", RNGS_DV);
    $("b_xa").onclick = () => xoayTimer(true);
    $("b_moi").onclick = () => { X.cc = true; if (XD.loi === "ccDut") XD.loi = ""; if (XD.tccTay !== null && XD.tccTay >= 72) XD.tccTay = 25; X.Tcc = Math.min(X.Tcc, 25); evXD("Thay cầu chì nhiệt mới"); dongBoUI(); };
    segUI($("s_toc"), [[60, "×60"], [600, "×600"], [3600, "×3600"]], () => XD.toc, v => { XD.toc = v; }, SEGS_DV);
    segUI($("s_loi"), [["", "Bình thường"], ["soDinh", "Sò dính (cầu chì phải bảo vệ)", "bad"], ["ccDut", "Cầu chì đứt sẵn", "bad"]], () => XD.loi, v => { XD.loi = v; }, SEGS_DV);
  },
  dmm: [["Hai đầu cầu chì (thang Ω)", () => (X.cc && XD.loi !== "ccDut") ? ["0,02", "Ω", "Thông mạch – bình thường. Cầu chì không phụ thuộc nhiệt độ cho đến khi đứt."] : ["OL", "Ω", "Đứt: thay cầu chì cùng nhiệt độ danh định (72 °C) và dòng định mức; kiểm tra sò lạnh trước khi thay."]],
    ["Điện áp hai đầu cầu chì (đang xả đá)", () => (X.cc && XD.loi !== "ccDut") ? ["0,0", "V~", "Thông: không có sụt áp."] : (X.M.V2 && X.M.soC ? ["220", "V~", "Đứt: đầu phía sò là pha L, đầu phía điện trở về N → đo được điện áp nguồn."] : ["0,0", "V~", "Mạch xả đá chưa có điện."])]],
  charts: [{ id: "c1", t: "Nhiệt độ cầu chì nhiệt và dàn lạnh", sub: "12 giờ gần nhất · đường đỏ: 72 °C · vùng cam: điện trở xả đá nóng" }],
  veCharts() {
    const tr = X.tr, tn = X.t / 3600, x0 = Math.max(0, tn - 12);
    const b = []; let s0 = null; tr.forEach((r, k) => { if (r[4] && s0 === null) s0 = r[0]; if ((!r[4] || k === tr.length - 1) && s0 !== null) { b.push({ x0: s0, x1: r[0], c: "var(--hot)", o: .16 }); s0 = null; } });
    veChart($("c1"), { x: [x0, Math.max(x0 + 2, tn)], y: [-30, 100], xl: "thời gian (h)", yl: "°C", bands: b,
      ser: [{ pts: tr.map(r => [r[0], r[1]]), c: "var(--accent)", name: "dàn lạnh" }, { pts: tr.map(r => [r[0], r[2]]), c: "var(--c3)", name: "cầu chì", d: "5 3" }], hl: [{ y: 72, c: "var(--bad)", t: "72 °C – đứt" }, { y: 10, c: "var(--muted)", t: "+10 °C sò hở" }] });
  },
  txt: [["Nhiệm vụ – vị trí", `<ul class="k"><li><b>Bảo vệ quá nhiệt</b> cho dàn lạnh và vách nhựa khi xả đá: nếu sò lạnh dính, điện trở nung mãi, cầu chì đứt ở 72 °C cắt điện trở.</li><li>Kẹp trên dàn lạnh gần điện trở xả đá, nối tiếp giữa sò lạnh và điện trở. Điểm giữa sò – cầu chì nối về chân 1 timer.</li></ul>`],
    ["Cấu tạo", `<ul class="k"><li>Vỏ kim loại nối một dây; dây kia luồn qua <b>sứ cách điện</b> thành điện cực.</li><li><b>Tiếp điểm trượt</b> (hình sao) ép vào điện cực nhờ <b>lò xo nén</b>; lò xo nén tựa lên <b>viên nhạy nhiệt</b> (hợp chất hữu cơ có nhiệt độ nóng chảy chính xác).</li><li>Một số tủ dùng "sò nóng" lưỡng kim tự phục hồi hoặc cầu chì hợp kim dễ nóng chảy – nguyên lý bảo vệ giống nhau.</li></ul>`],
    ["Nguyên lý làm việc", `<ul class="k"><li>Bình thường: viên nhạy nhiệt rắn, giữ lò xo nén → tiếp điểm ép vào điện cực, <b>≈ 0 Ω</b>.</li><li>Nhiệt độ ≥ <b>72 °C</b>: viên nhạy nhiệt chảy lỏng, lò xo nén mất điểm tựa, lò xo nhả đẩy tiếp điểm rời điện cực → <b>hở mạch vĩnh viễn</b>, không tự đóng lại.</li><li>Khi cầu chì đứt, motor timer cũng mất đường về N (đi qua cầu chì và điện trở) nên timer đứng yên.</li></ul>`],
    ["Kiểm tra – đo", `<ul class="k"><li>Đo Ω hai đầu: <b>≈ 0 Ω</b> là tốt, <b>OL</b> là đứt.</li><li>Khi có điện, timer ở 3–2: đo áp hai đầu cầu chì = 220 V → đứt.</li><li>Không nối tắt cầu chì để dùng tạm: mất bảo vệ, dàn có thể quá nhiệt làm chảy vách nhựa, cháy.</li></ul>`],
    ["Hư hỏng thường gặp", `<ul class="k"><li><b>Đứt cầu chì</b> – thường do <b>sò lạnh dính</b> hoặc nối tắt sò khi thử quá lâu. Thay cầu chì phải kiểm tra sò.</li><li>Ngấm nước, rỉ mối nối: tiếp xúc chập chờn, xả đá không đều. Thay đúng loại (72 °C, 250 V, dòng ≥ 1 A).</li></ul>`]]
};
