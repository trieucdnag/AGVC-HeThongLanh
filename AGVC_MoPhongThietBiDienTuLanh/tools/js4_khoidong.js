/* ---------- Thẻ số liệu dùng chung cho thiết bị khởi động ---------- */
function theKD() {
  const n = D.w / WS * NS_RPM, It = cAbs(D.It), pf = It > 0.01 ? Math.cos(cArg(D.It)) : 0;
  return [the_("Tốc độ", fmt(n, 0), "vg/ph", n > 2700 ? "on" : n < 5 && D.on && D.olp && It > 0.5 ? "al" : ""), the_("I chân C", fmt(It, 2), "A"), the_("I cuộn chạy", fmt(cAbs(D.Im), 2), "A"),
    the_("I cuộn đề", fmt(cAbs(D.Ia), cAbs(D.Ia) < 0.1 ? 3 : 2), "A"), the_("cos φ", It > 0.01 ? fmt(pf, 2) : "–", ""), the_("Công suất", fmt(It > 0.01 ? KD.U * It * pf : 0, 0), "W"),
    the_("OLP", D.olp ? fmt(D.Tolp, 0) : "HỞ", D.olp ? "°C" : "", D.olp ? "" : "al"), the_("Chênh áp", fmt(D.dP, 1), "bar")];
}
const ctlKD = (kinds, extra) => `<span class="lab">Vận hành máy nén</span>${nutKD()}
  <span class="lab">Mạch khởi động</span><div class="seg" id="s_kieu"></div>${extra || ""}${segDP}
  <span class="lab">Giả lập hư hỏng</span><div class="seg" id="s_loi"></div>
  <span class="note">Sơ đồ đầy đủ, đồ thị dòng điện và giản đồ vectơ: mục <b>Mạch khởi động máy nén</b> bên dưới.</span>`;
function ganKD(kinds, root) {
  ganNutKD(root);
  segUI($("s_kieu"), kinds.map(k => [k, KIEU[k][0] + `<small>${KIEU[k][1]}</small>`]), () => KD.kieu, v => datKieu(v), SEGS_DV);
  rngDP(root);
  segUI($("s_loi"), loiSeg(kinds), () => KD.loi, v => { KD.loi = v; if (v === "rlNguoc") D.rl = true; }, SEGS_DV);
}
function soDoNho(s, R, x, y, k = 0.6) {
  const g = el("g", {}, s);
  R.sd = veSoDoKD(g, KD.kieu, { tf: `translate(${x},${y}) scale(${k})` });
  R.ds.push(...R.sd.ds);
  g.querySelectorAll("text").forEach(t => { t.style.fontSize = t.closest(".pill") ? "15px" : t.classList.contains("t-xs") ? "15px" : "17px"; if (t.classList.contains("ct")) t.style.display = "none"; });
  g.querySelectorAll(".pill rect").forEach(r => { set(r, { height: 26, y: +r.getAttribute("y") - 2, width: 108, x: +r.getAttribute("x") - 5 }); });
}
const stKD = () => { const [a, b, c] = giaiDoanKD(); return [a, b, c]; };

/* ---------- 5. THERMIC PTC ---------- */
TB.ptc = {
  ten: "Thermic PTC", phu: "rơ le khởi động bán dẫn nhiệt", ki: "PTC", kieu: ["ptc", "ptcr"],
  tieu: "Thermic PTC (rơ le khởi động PTC) – viên gốm bán dẫn có điện trở tăng vọt khi nóng",
  ve(s) {
    const R = { ds: [] };
    txt(s, 18, 30, "Cấu tạo PTC cắm trên chân máy nén", "t-v");
    el("rect", { x: 30, y: 70, width: 200, height: 270, rx: 14, fill: "color-mix(in srgb,var(--fg) 10%,var(--surface))", stroke: "var(--fg)", "stroke-width": 1.4 }, s);
    R.glow = el("ellipse", { cx: 130, cy: 200, rx: 70, ry: 100, fill: "var(--hot)", opacity: 0 }, s);
    R.disc = el("rect", { x: 112, y: 110, width: 36, height: 180, rx: 8, stroke: "var(--fg)", "stroke-width": 1.5 }, s);
    el("path", { d: "M112,140 Q70,200 112,260 M70,200 L70,340", fill: "none", stroke: "var(--copper)", "stroke-width": 4 }, s);
    el("path", { d: "M148,140 Q190,200 148,260 M190,200 L190,340", fill: "none", stroke: "var(--copper)", "stroke-width": 4 }, s);
    el("circle", { cx: 70, cy: 344, r: 9, fill: "var(--surface)", stroke: "var(--fg)", "stroke-width": 2 }, s); el("circle", { cx: 190, cy: 344, r: 9, fill: "var(--surface)", stroke: "var(--fg)", "stroke-width": 2 }, s);
    txt(s, 70, 372, "lỗ cắm S", "t-xs", { "text-anchor": "middle" }); txt(s, 190, 372, "lỗ cắm R", "t-xs", { "text-anchor": "middle" });
    txt(s, 130, 96, "viên gốm BaTiO₃", "t-xs", { "text-anchor": "middle" }); txt(s, 40, 200, "lá", "t-xs t-mu"); txt(s, 40, 213, "tiếp điểm", "t-xs t-mu");
    R.disT = txt(s, 130, 206, "", "t-m", { "text-anchor": "middle", style: "font-size:11px" });
    R.t1 = txt(s, 18, 404, "", "t-m", { style: "font-size:14px" }); R.t2 = txt(s, 18, 424, "", "t-xs"); R.t3 = txt(s, 18, 444, "", "t-xs t-mu");
    soDoNho(s, R, 262, 92, 0.62);
    txt(s, 450, 40, "Vị trí trong mạch", "t-v", { "text-anchor": "middle" }); txt(s, 450, 58, "PTC nối giữa chân R và chân S", "t-xs t-mu", { "text-anchor": "middle" });
    return R;
  },
  cap(R) {
    capNhatSoDoKD(R.sd);
    const ho = KD.loi === "ptcHo";
    set(R.disc, { fill: ho ? "var(--surface)" : mauNhiet(D.Tp, -25, 170), "stroke-dasharray": ho ? "6 4" : "", stroke: ho ? "var(--bad)" : "var(--fg)" });
    set(R.glow, { opacity: ho ? 0 : clamp((D.Tp - 60) / 200, 0, 0.35) });
    R.disT.textContent = ho ? "VỠ" : fmt(D.Tp, 0) + " °C";
    R.t1.textContent = ho ? "R PTC = ∞ (hở mạch)" : `R PTC = ${fOhm(D.Rp).join(" ")} ở ${fmt(D.Tp, 0)} °C`;
    R.t2.textContent = `Dòng qua PTC ${fmt(D.Ip, D.Ip < 0.1 ? 3 : 2)} A · công suất ${fmt(isFinite(D.Rp) ? D.Ip * D.Ip * D.Rp : 0, 1)} W`;
    R.t3.textContent = D.Tp > PTC_TC ? "Trên nhiệt độ Curie: điện trở tăng ×10 mỗi 12 K → gần như hở mạch cuộn đề." : "Dưới nhiệt độ Curie: điện trở nhỏ, cuộn đề được cấp điện.";
    return { st: stKD(), cards: [the_("Nhiệt độ PTC", fmt(D.Tp, 0), "°C", D.Tp > PTC_TC ? "al" : ""), the_("Điện trở PTC", ho ? "∞" : fOhm(D.Rp)[0], ho ? "" : fOhm(D.Rp)[1]), the_("I qua PTC", fmt(D.Ip, D.Ip < 0.1 ? 3 : 2), "A"), ...theKD().slice(0, 3), theKD()[6]] };
  },
  ctl: ctlKD(["ptc", "ptcr"], `<label class="rng">Điện trở nguội R25 <b id="o_r"></b><input type="range" id="i_r" min="10" max="47" step="1"></label>`),
  gan() { ganKD(["ptc", "ptcr"], $("dvCtl")); rngUI($("i_r"), $("o_r"), () => KD.R25, v => { KD.R25 = v; }, v => v + " Ω", RNGS_DV); },
  dmm: [["Hai lỗ cắm R – S của PTC (tháo khỏi máy nén)", () => KD.loi === "ptcHo" ? ["OL", "Ω", "Hở mạch: vỡ viên gốm (lắc nghe lọc xọc) → thay PTC."] : [...fOhm(Rptc(D.Tp, KD.R25)), D.Tp > 60 ? "PTC còn nóng nên điện trở lớn: chờ 3 – 5 phút cho nguội rồi đo lại (bình thường 15 – 33 Ω)." : "Nguội: bình thường 15 – 33 Ω (mô phỏng R25 = " + KD.R25 + " Ω)."]],
    ["Điện áp hai đầu PTC (đang chạy)", () => [fmt(D.on && D.olp && isFinite(D.Rp) ? D.Ip * D.Rp : 0, 0), "V~", "Khi PTC đã nóng, gần như toàn bộ điện áp đặt lên PTC (nó 'hở' cuộn đề), dòng duy trì chỉ vài – chục mA."]],
    ["Ampe kìm dây chân S", () => [fmt(cAbs(D.Ia), 2), "A", "Lúc khởi động vài A trong < 1 s rồi gần 0. Nếu dòng chân S không giảm → PTC không ngắt (sai loại)."]]],
  charts: [{ id: "c1", t: "Đặc tính điện trở – nhiệt độ PTC", sub: "thang log · nhiệt độ Curie ≈ 110 °C · chấm: điểm làm việc hiện tại" }, { id: "c2", t: "Nhiệt độ PTC theo thời gian", sub: "5 phút gần nhất · nóng < 1 s khi đề, nguội 3 – 5 phút sau khi ngắt điện" }],
  veCharts() {
    const c = []; for (let t = 0; t <= 180; t += 2) c.push([t, Rptc(t, KD.R25)]);
    veChart($("c1"), { x: [0, 180], y: [5, 1e5], ylog: 1, xl: "nhiệt độ viên gốm (°C)", yl: "Ω", ser: [{ pts: c, c: "var(--hot)", w: 2.5, name: `R25 = ${KD.R25} Ω` }], vl: [{ x: PTC_TC, c: "var(--muted)", t: "Curie" }],
      pts: KD.loi === "ptcHo" ? [] : [{ x: clamp(D.Tp, 0, 180), y: D.Rp, c: "var(--accent)", r: 7 }] });
    veLt($("c2"), 1);
  },
  txt: [["Nhiệm vụ – vị trí", `<ul class="k"><li>Cấp điện cho <b>cuộn đề</b> trong lúc khởi động rồi tự <b>ngắt</b> khi máy nén đã quay, thay cho rơ le cơ khí.</li><li>Cắm trực tiếp lên chân <b>R</b> và <b>S</b> của máy nén (cùng OLP trên chân C); dùng cho máy nén có chênh áp cân bằng lúc khởi động (tủ ống mao).</li></ul>`],
    ["Cấu tạo", `<ul class="k"><li><b>Viên gốm bán dẫn BaTiO₃</b> (hệ số nhiệt điện trở dương – PTC) hình đĩa, kẹp giữa hai <b>lá tiếp điểm</b> đàn hồi.</li><li>Vỏ nhựa chịu nhiệt có hai lỗ cắm vào chân máy nén và vít / đầu cốt nối dây nguồn. Một số loại tích hợp OLP hoặc capa chạy.</li></ul>`],
    ["Nguyên lý làm việc", `<ul class="k"><li>Nguội (≈ 25 °C): điện trở nhỏ <b>15 – 33 Ω</b> → cuộn đề có điện, hai cuộn lệch pha tạo từ trường quay, máy nén khởi động.</li><li>Dòng vài A nung viên gốm; vượt nhiệt độ <b>Curie (≈ 110 °C)</b> điện trở tăng vọt đến hàng chục kΩ trong &lt; 1 s → cuộn đề gần như bị ngắt.</li><li>Khi chạy, PTC chỉ còn dòng duy trì vài – chục mA (≈ 1,5 – 3 W) để giữ nóng.</li><li>Sau khi máy dừng, PTC cần <b>3 – 5 phút</b> nguội mới khởi động lại được – cũng là lúc áp suất hai phía cân bằng qua ống mao.</li></ul>`],
    ["Kiểm tra – đo", `<ul class="k"><li>Rút PTC, chờ nguội, đo hai lỗ cắm: <b>15 – 33 Ω</b> (tùy loại); ∞ là vỡ; vài kΩ là còn nóng.</li><li>Lắc nghe tiếng lọc xọc: viên gốm vỡ. Quan sát vết cháy, nứt vỏ.</li><li>Ampe kìm dây chân S: dòng phải về gần 0 sau khoảng 1 s.</li></ul>`],
    ["Hư hỏng thường gặp", `<ul class="k"><li><b>Vỡ viên gốm / hở mạch</b>: cuộn đề không có điện, máy nén kêu ù, OLP nhảy theo chu kỳ, tủ không lạnh.</li><li>Sai trị số (R25 quá lớn): mômen khởi động giảm, khó đề khi điện áp thấp. Thay đúng mã theo công suất máy nén.</li><li>Khởi động lại ngay khi PTC còn nóng hoặc chưa cân bằng áp suất: không đề được, OLP nhảy (không phải hỏng).</li></ul>`]]
};

/* ---------- 6. RƠ LE KHỞI ĐỘNG KIỂU DÒNG ĐIỆN ---------- */
TB.rl = {
  ten: "Rơ le dòng", phu: "rơ le khởi động kiểu dòng điện", ki: "RL", kieu: ["rl", "rlcd"],
  tieu: "Rơ le khởi động kiểu dòng điện – cuộn hút nối tiếp cuộn chạy, tiếp điểm nối cuộn đề",
  ve(s) {
    const R = { ds: [] };
    txt(s, 18, 30, "Cấu tạo rơ le dòng (mặt cắt)", "t-v");
    R.g = el("g", {}, s);
    const g = R.g;
    el("rect", { x: 40, y: 62, width: 180, height: 330, rx: 12, fill: "color-mix(in srgb,var(--fg) 12%,var(--surface))", stroke: "var(--fg)", "stroke-width": 1.4 }, g);
    el("rect", { x: 66, y: 102, width: 30, height: 10, fill: "var(--metal)", stroke: "var(--fg)" }, g); el("rect", { x: 164, y: 102, width: 30, height: 10, fill: "var(--metal)", stroke: "var(--fg)" }, g);
    R.bridge = el("rect", { x: 62, y: 0, width: 136, height: 9, rx: 3, fill: "var(--brass)", stroke: "var(--fg)" }, g);
    R.rod = el("rect", { x: 125, y: 0, width: 10, height: 10, fill: "var(--metal2)" }, g);
    el("rect", { x: 74, y: 214, width: 112, height: 130, rx: 6, fill: "var(--surface)", stroke: "var(--fg)" }, g);
    for (let i = 0; i < 6; i++) { el("rect", { x: 78, y: 220 + i * 20, width: 22, height: 16, rx: 6, fill: "var(--copper)" }, g); el("rect", { x: 160, y: 220 + i * 20, width: 22, height: 16, rx: 6, fill: "var(--copper)" }, g); }
    el("rect", { x: 104, y: 200, width: 52, height: 150, fill: "none", stroke: "var(--muted)", "stroke-dasharray": "3 3" }, g);
    R.plg = el("rect", { x: 108, y: 0, width: 44, height: 78, rx: 4, fill: "var(--iron)", stroke: "var(--fg)" }, g);
    [[62, "L"], [130, "M"], [198, "S"]].forEach(([x, n]) => { el("rect", { x: x - 8, y: 380, width: 16, height: 26, fill: "var(--brass)", stroke: "var(--fg)" }, g); txt(g, x, 424, n, "t-m", { "text-anchor": "middle", style: "fill:var(--accent);font-size:14px" }); });
    R.fm = el("path", { d: "", stroke: "var(--L)", "stroke-width": 3.2, fill: "none" }, g);
    R.fg = el("path", { d: "M236,250 l0,46 m-5,-8 l5,8 l5,-8", stroke: "var(--muted)", "stroke-width": 3.2, fill: "none" }, s);
    txt(s, 246, 270, "trọng lực", "t-xs t-mu"); R.fmT = txt(s, 246, 220, "", "t-xs", { style: "fill:var(--L);font-weight:600" });
    R.lbl = [txt(s, 130, 92, "tiếp điểm tĩnh – cầu tiếp điểm", "t-xs", { "text-anchor": "middle" }), txt(s, 130, 362, "cuộn hút (dây to, ít vòng)", "t-xs", { "text-anchor": "middle" })];
    R.nguoc = txt(s, 130, 52, "", "t-v", { "text-anchor": "middle", style: "fill:var(--bad)" });
    R.t1 = txt(s, 18, 446, "", "t-m", { style: "font-size:13px" }); R.t2 = txt(s, 18, 464, "", "t-xs t-mu");
    soDoNho(s, R, 278, 92, 0.6);
    txt(s, 460, 40, "Vị trí trong mạch", "t-v", { "text-anchor": "middle" }); txt(s, 460, 58, "L–M: cuộn hút nối tiếp cuộn chạy · L–S: tiếp điểm", "t-xs t-mu", { "text-anchor": "middle" });
    return R;
  },
  cap(R) {
    capNhatSoDoKD(R.sd);
    const ng = KD.loi === "rlNguoc", u = D.plg;
    R.g.setAttribute("transform", ng ? "rotate(180 130 230)" : "");
    R.nguoc.textContent = ng ? "LẮP NGƯỢC" : "";
    R.lbl.forEach(t => t.style.display = ng ? "none" : "");
    const yP = 262 - 26 * u, yB = 148 - 26 * u;
    set(R.plg, { y: yP }); set(R.bridge, { y: yB, fill: D.rl ? "var(--ok)" : "var(--brass)" }); set(R.rod, { y: yB + 9, height: yP - yB - 9 });
    const Im = cAbs(D.Im), Fm = Math.min(90, 46 * (Im / I_HUT) ** 2 * (D.rl ? (I_HUT / I_NHA) ** 2 : 1));
    set(R.fm, { d: Fm > 2 ? `M236,${246} l0,${-Fm} m-5,8 l5,-8 l5,8` : "" });
    if (ng) set(R.fm, { d: "" });
    R.fmT.textContent = !ng && Fm > 2 ? `lực từ ∝ I² (${fmt(Im, 2)} A)` : "";
    set(R.fmT, { y: 236 - Fm });
    R.t1.textContent = `Tiếp điểm ${D.rl ? "ĐÓNG" : "HỞ"} · I cuộn hút ${fmt(Im, 2)} A (hút > ${fmt(I_HUT, 2)} A, nhả < ${fmt(I_NHA, 2)} A)`;
    R.t2.textContent = ng ? "Lắp ngược: lõi sắt rơi về phía tiếp điểm, cuộn đề luôn có điện." : KD.loi === "rlKet" ? "Tiếp điểm cháy / lõi kẹt: cuộn đề không bao giờ có điện." : "Lõi sắt nặng, chỉ được lắp đúng chiều (mũi tên UP hướng lên).";
    return { st: stKD(), cards: [the_("Tiếp điểm", D.rl ? "ĐÓNG" : "HỞ", "", D.rl ? "on" : "off"), the_("I cuộn hút", fmt(Im, 2), "A"), the_("I hút / nhả", `${fmt(I_HUT, 1)} / ${fmt(I_NHA, 2)}`, "A"), ...theKD().filter((_, i) => [0, 1, 3, 6].includes(i))] };
  },
  ctl: ctlKD(["rl", "rlcd"], `<label class="rng">Điện áp nguồn <b id="o_u"></b><input type="range" id="i_u" min="170" max="245" step="5"></label>`),
  gan() { ganKD(["rl", "rlcd"], $("dvCtl")); rngUI($("i_u"), $("o_u"), () => KD.U, v => { KD.U = v; }, v => v + " V", RNGS_DV); },
  dmm: [["L – M: cuộn hút (Ω)", () => ["0,15", "Ω", "Cuộn dây to, ít vòng: gần như 0 Ω. Hở (OL) → đứt cuộn hút."]],
    ["L – S: tiếp điểm, đặt đúng chiều (Ω)", () => KD.loi === "rlNguoc" && false ? ["0,05", "Ω", ""] : ["OL", "Ω", "Đúng chiều: lõi sắt rơi xuống, tiếp điểm hở → OL là bình thường."]],
    ["L – S: lật ngược rơ le (Ω)", () => KD.loi === "rlKet" ? ["OL", "Ω", "Lật ngược vẫn OL → tiếp điểm cháy / lõi kẹt → thay rơ le."] : ["0,05", "Ω", "Lật ngược: lõi sắt rơi vào cầu tiếp điểm → thông. Đây là cách thử nhanh rơ le dòng."]],
    ["Ampe kìm dây chân R (qua cuộn hút)", () => [fmt(cAbs(D.Im), 2), "A", "Lúc khởi động ≈ 4 A > I hút → tiếp điểm đóng; chạy ≈ 0,9 A < I nhả → tiếp điểm hở."]]],
  charts: [{ id: "c1", t: "Dòng cuộn chạy (qua cuộn hút) khi khởi động", sub: "0 – 3 s · vùng xanh: tiếp điểm đóng, cuộn đề có điện" }, { id: "c2", t: "Lực điện từ và trọng lực lõi sắt", sub: "lõi ở dưới (khe hở lớn) cần I hút; lõi đã hút (khe hở nhỏ) giữ được đến I nhả" }],
  veCharts() {
    const tr = D.tr, bands = []; let b0 = null;
    tr.forEach((r, i) => { if (r[5] && b0 === null) b0 = r[0]; if ((!r[5] || i === tr.length - 1) && b0 !== null) { bands.push({ x0: b0, x1: r[0], c: "var(--ok)", o: .15 }); b0 = null; } });
    veChart($("c1"), { x: [0, 3], y: [0, 6], xl: "thời gian sau khi cấp điện (s)", yl: "A", bands, ser: [{ pts: tr.map(r => [r[0], r[1]]), c: "var(--accent)", name: "I cuộn chạy" }, { pts: tr.map(r => [r[0], r[2]]), c: "var(--c2)", name: "I cuộn đề", d: "5 3" }],
      hl: [{ y: I_HUT, c: "var(--L)", t: `I hút ${fmt(I_HUT, 2)} A` }, { y: I_NHA, c: "var(--N)", t: `I nhả ${fmt(I_NHA, 2)} A`, d: "2 3" }] });
    const a = [], b = []; for (let i = 0; i <= 6; i += 0.1) { a.push([i, (i / I_HUT) ** 2]); b.push([i, (i / I_NHA) ** 2]); }
    const Im = cAbs(D.Im);
    veChart($("c2"), { x: [0, 6], y: [0, 3], xl: "dòng qua cuộn hút (A)", yl: "lực / trọng lượng lõi", ser: [{ pts: a, c: "var(--L)", name: "lõi ở dưới" }, { pts: b, c: "var(--c2)", name: "lõi đã hút", d: "6 4" }],
      hl: [{ y: 1, c: "var(--muted)", t: "trọng lượng lõi" }], pts: [{ x: Math.min(Im, 6), y: (Im / (D.rl ? I_NHA : I_HUT)) ** 2, c: "var(--accent)", r: 7 }] });
  },
  txt: [["Nhiệm vụ – vị trí", `<ul class="k"><li>Đóng cuộn đề (hoặc cuộn đề + capa đề) lúc khởi động, <b>ngắt khi máy nén đạt khoảng 75 – 85 % tốc độ</b>, dựa vào dòng điện cuộn chạy.</li><li>Cắm lên chân <b>R (lỗ M)</b> và <b>S</b> của máy nén; dây nguồn vào cực <b>L</b>. Dùng cho máy nén đời cũ, tủ đông, máy nén lớn (thường đi kèm capa đề).</li></ul>`],
    ["Cấu tạo", `<ul class="k"><li><b>Cuộn hút</b> dây đồng to, ít vòng, nối tiếp cuộn chạy (L–M).</li><li><b>Lõi sắt</b> (piston) trượt trong ống, mang <b>cầu tiếp điểm</b>; <b>tiếp điểm tĩnh</b> nối L – S, thường hở nhờ trọng lực.</li><li>Vỏ nhựa có mũi tên chiều lắp: phải lắp <b>đúng chiều</b> vì làm việc nhờ trọng lực.</li></ul>`],
    ["Nguyên lý làm việc", `<ul class="k"><li>Cấp điện: rô to đứng yên, dòng cuộn chạy lớn (≈ 4 A, 4 – 5 lần định mức) → lực từ > trọng lượng lõi → lõi bị hút lên, <b>tiếp điểm đóng</b>, cuộn đề có điện.</li><li>Rô to tăng tốc, sức phản điện động tăng → dòng cuộn chạy giảm; dưới <b>dòng nhả</b> lõi rơi xuống, <b>tiếp điểm hở</b>, máy chạy bằng cuộn chạy.</li><li>Dòng nhả nhỏ hơn dòng hút vì khi lõi đã vào sâu trong cuộn dây, khe hở từ nhỏ, lực từ lớn hơn.</li></ul>`],
    ["Kiểm tra – đo", `<ul class="k"><li>L–M ≈ 0 Ω (cuộn hút). Đặt đúng chiều: L–S <b>OL</b>; lật ngược: L–S <b>thông</b>. Lắc nghe lõi sắt di chuyển nhẹ nhàng.</li><li>Ampe kìm chân S: có dòng chỉ trong khoảng 0,1 – 0,5 s lúc đề.</li></ul>`],
    ["Hư hỏng thường gặp", `<ul class="k"><li><b>Lắp ngược / dính tiếp điểm</b>: cuộn đề có điện liên tục → dòng lớn, OLP nhảy, cháy cuộn đề, nổ capa đề.</li><li><b>Tiếp điểm cháy, lõi kẹt</b>: cuộn đề không có điện → máy nén kêu ù, OLP nhảy.</li><li>Sai loại (dòng hút không phù hợp công suất máy nén); điện áp thấp làm dòng khởi động nhỏ hơn dòng hút → rơ le không đóng (thử kéo điện áp xuống 185 V).</li></ul>`]]
};

/* ---------- 7. CAPA CHẠY ---------- */
let crCache = null;
TB.cr = {
  ten: "Capa chạy", phu: "tụ ngâm dầu / tụ màng 450 VAC", ki: "Cr", kieu: ["ptcr"],
  tieu: "Capa chạy (tụ làm việc) – nối thường trực với cuộn đề, nâng cos φ và hiệu suất",
  ve(s) {
    const R = { ds: [] };
    txt(s, 18, 30, "Cấu tạo capa chạy", "t-v");
    el("rect", { x: 56, y: 110, width: 150, height: 240, rx: 18, fill: "color-mix(in srgb,var(--metal) 80%,var(--surface))", stroke: "var(--fg)", "stroke-width": 1.5 }, s);
    el("rect", { x: 50, y: 96, width: 162, height: 24, rx: 6, fill: "var(--fg)", opacity: .75 }, s);
    [94, 168].forEach(x => { el("rect", { x: x - 6, y: 72, width: 12, height: 26, fill: "var(--metal2)", stroke: "var(--fg)" }, s); });
    el("rect", { x: 76, y: 150, width: 110, height: 180, rx: 8, fill: "var(--surface)", stroke: "var(--fg)", "stroke-dasharray": "4 3" }, s);
    for (let i = 0; i < 6; i++) el("ellipse", { cx: 131, cy: 240, rx: 48 - i * 8, ry: 80 - i * 13, fill: "none", stroke: i % 2 ? "var(--c3)" : "var(--accent)", "stroke-width": 2.4 }, s);
    R.q = el("rect", { x: 220, y: 150, width: 16, height: 180, rx: 4, fill: "var(--line)" }, s);
    R.qv = el("rect", { x: 220, y: 240, width: 16, height: 0, rx: 4, fill: "var(--accent)" }, s);
    txt(s, 228, 144, "u C", "t-xs", { "text-anchor": "middle" });
    txt(s, 131, 370, "màng PP mạ kim loại cuộn tròn", "t-xs", { "text-anchor": "middle" });
    R.nh = txt(s, 131, 388, "", "t-xs t-mu", { "text-anchor": "middle" });
    R.t1 = txt(s, 18, 424, "", "t-m", { style: "font-size:13px" }); R.t2 = txt(s, 18, 444, "", "t-xs t-mu");
    soDoNho(s, R, 270, 92, 0.6);
    txt(s, 450, 40, "Vị trí trong mạch", "t-v", { "text-anchor": "middle" }); txt(s, 450, 58, "nối S – R, song song PTC: luôn nối tiếp cuộn đề", "t-xs t-mu", { "text-anchor": "middle" });
    return R;
  },
  cap(R, dt) {
    capNhatSoDoKD(R.sd);
    const C = KD.loi === "crKho" ? KD.Cr * 0.25 : KD.Cr;
    R.ph = (R.ph || 0) + dt * 2 * Math.PI * 0.6;
    const u = D.Uc * Math.sin(R.ph), h = clamp(Math.abs(u) / 300 * 90, 0, 90);
    set(R.qv, { y: u >= 0 ? 240 - h : 240, height: h, fill: u >= 0 ? "var(--L)" : "var(--N)" });
    R.nh.textContent = `CBB65 · ${fmt(KD.Cr, 1)} µF ±5 % · 450 VAC`;
    R.t1.textContent = KD.loi === "crChap" ? "Capa chập: cuộn đề nối thẳng – dòng lớn, OLP nhảy" : `C = ${fmt(C, 2)} µF · Xc = ${fmt(1 / (2 * Math.PI * F * C * 1e-6), 0)} Ω · U capa = ${fmt(D.Uc, 0)} V`;
    R.t2.textContent = "Điện áp trên capa chạy lớn hơn điện áp nguồn → phải dùng loại 400 – 450 VAC.";
    const It = cAbs(D.It);
    return { st: stKD(), cards: [the_("Điện dung", fmt(C, 2), "µF"), the_("U capa", fmt(D.Uc, 0), "V"), the_("I qua capa", fmt(D.Icr || 0, 2), "A"), ...theKD().filter((_, i) => [1, 2, 4, 5].includes(i))] };
  },
  ctl: ctlKD(["ptcr", "ptc"], `<label class="rng">Điện dung capa chạy <b id="o_c"></b><input type="range" id="i_c" min="1" max="10" step="0.5"></label>`),
  gan() { ganKD(["ptcr", "ptc"], $("dvCtl")); rngUI($("i_c"), $("o_c"), () => KD.Cr, v => { KD.Cr = v; crCache = null; }, v => fmt(v, 1) + " µF", RNGS_DV); },
  dmm: [["Điện dung (thang µF, đã xả tụ)", () => KD.loi === "crChap" ? ["0,0", "Ω", "Chập: thang Ω chỉ ≈ 0 Ω → thay capa."] : [fmt(KD.loi === "crKho" ? KD.Cr * 0.25 : KD.Cr, 2), "µF", KD.loi === "crKho" ? "Giảm 75 % so với nhãn → capa khô, thay mới (cho phép sai lệch ±5 %)." : "Đúng nhãn ±5 % là tốt."]],
    ["Thang Ω (đồng hồ kim) hai cực", () => KD.loi === "crChap" ? ["0,0", "Ω", "Kim lên hết và đứng yên: chập."] : ["OL", "Ω", "Kim vọt lên rồi trả về ∞ (tụ nạp điện) là tốt; capa chạy điện dung nhỏ nên kim vọt ít, dùng thang ×10 k."]],
    ["Điện áp hai cực (đang chạy)", () => [fmt(D.Uc, 0), "V~", "≈ 250 – 280 V khi chạy (cao hơn điện áp nguồn do cộng hưởng với cuộn đề)."]]],
  charts: [{ id: "c1", t: "Dạng sóng điện áp và dòng điện", sub: "2 chu kỳ 50 Hz từ trạng thái tức thời · u/100 để cùng thang với dòng điện" }, { id: "c2", t: "Ảnh hưởng của điện dung capa chạy (máy chạy xác lập)", sub: "dòng tổng chân C và cos φ theo điện dung · chấm: giá trị đang chọn" }],
  veCharts() {
    const pts = n => { const a = []; for (let k = 0; k <= 160; k++) { const t = k / 160 * 0.04, x = 2 * Math.PI * F * t; a.push([t * 1000, n(x)]); } return a; };
    const sn = (c, x) => Math.SQRT2 * cAbs(c) * Math.sin(x + cArg(c));
    const Um = Math.SQRT2 * KD.U / 100, Imax = Math.max(1, Math.SQRT2 * Math.max(cAbs(D.It), cAbs(D.Im), cAbs(D.Ia)) * 1.15, Um * 1.05);
    veChart($("c1"), { x: [0, 40], y: [-Imax, Imax], xl: "thời gian (ms)", yl: "A  ·  V/100", ser: [{ pts: pts(x => Um * Math.sin(x)), c: "var(--muted)", name: "u/100", d: "5 3" },
      { pts: pts(x => sn(D.Im, x)), c: "var(--accent)", name: "i chạy" }, { pts: pts(x => sn(D.Ia, x)), c: "var(--c2)", name: "i đề" }, { pts: pts(x => sn(D.It, x)), c: "var(--L)", name: "i chân C", w: 2.6 }], hl: [{ y: 0, c: "var(--line)", d: "1 0" }] });
    if (!crCache || crCache.U !== KD.U) {
      crCache = { U: KD.U, I: [], pf: [] };
      for (let c = 0; c <= 10.01; c += 0.5) { const r = xacLap(c ? Zc(Math.max(c, 0.1)) : null, KD.U); crCache.I.push([c, cAbs(r.It)]); crCache.pf.push([c, r.pf]); }
    }
    const cNow = KD.loi === "crKho" ? KD.Cr * 0.25 : KD.Cr, rr = xacLap(KD.loi === "crChap" ? Cx(0.05) : Zc(cNow), KD.U);
    veChart($("c2"), { x: [0, 10], y: [0, 1.2], xl: "điện dung capa chạy (µF)", yl: "A  ·  cos φ", ser: [{ pts: crCache.I, c: "var(--L)", name: "I chân C (A)" }, { pts: crCache.pf, c: "var(--ok)", name: "cos φ", d: "6 4" }],
      pts: [{ x: cNow, y: cAbs(rr.It), c: "var(--L)", r: 6, t: fmt(cAbs(rr.It), 2) + " A" }, { x: cNow, y: rr.pf, c: "var(--ok)", r: 6, t: fmt(rr.pf, 2) }], vl: [{ x: 0, c: "var(--muted)", t: "không capa" }] });
  },
  txt: [["Nhiệm vụ – vị trí", `<ul class="k"><li>Giữ cuộn đề <b>làm việc liên tục</b> qua một tụ nhỏ (2 – 6 µF): động cơ thành động cơ hai pha (PSC) khi chạy.</li><li>Giảm dòng điện, tăng <b>cos φ</b> và hiệu suất (tủ tiết kiệm điện), máy chạy êm hơn. Nối S – R, thường song song với PTC (PTC lo phần khởi động).</li></ul>`],
    ["Cấu tạo", `<ul class="k"><li>Tụ <b>màng polypropylen mạ kim loại</b> cuộn tròn (CBB60/CBB65), vỏ nhôm hoặc nhựa, có thể ngâm dầu; tự phục hồi khi đánh thủng nhỏ.</li><li>Không phân cực, chịu điện áp xoay chiều liên tục <b>400 – 450 VAC</b>, điện dung vài µF, sai số ±5 %.</li></ul>`],
    ["Nguyên lý làm việc", `<ul class="k"><li>Dòng cuộn đề qua tụ <b>sớm pha</b> so với dòng cuộn chạy → hai từ trường vuông góc gần như lệch pha 90° → từ trường quay tròn đều hơn.</li><li>Dòng phản kháng của tụ bù bớt dòng từ hóa của động cơ → <b>dòng tổng giảm</b>, cos φ tăng từ ≈ 0,6 lên ≈ 0,9.</li><li>Điện dung quá lớn: dòng cuộn đề lớn, nóng; quá nhỏ (capa khô): mất tác dụng tiết kiệm. Điện áp trên tụ ≈ 250 – 280 V.</li></ul>`],
    ["Kiểm tra – đo", `<ul class="k"><li><b>Xả điện tụ</b> trước khi đo. Đo điện dung bằng đồng hồ: sai lệch quá ±5 – 10 % thì thay.</li><li>Đồng hồ kim thang ×10 k: kim vọt lên rồi trả về ∞ là tốt; đứng ở 0 Ω là chập; không nhúc nhích là đứt.</li><li>Quan sát: phồng, chảy dầu, nứt vỏ → thay.</li></ul>`],
    ["Hư hỏng thường gặp", `<ul class="k"><li><b>Khô (giảm điện dung)</b>: dòng tăng, máy nóng, tốn điện nhưng vẫn chạy – dễ bị bỏ sót.</li><li><b>Chập</b>: cuộn đề nối thẳng vào nguồn khi chạy → dòng lớn, OLP nhảy, cháy cuộn đề.</li><li>Hở: máy vẫn chạy (PTC lo khởi động) nhưng mất tác dụng tiết kiệm điện. Thay đúng µF và điện áp.</li></ul>`]]
};

/* ---------- 8. CAPA ĐỀ ---------- */
let cdCache = null;
TB.cd = {
  ten: "Capa đề", phu: "tụ hóa không cực tính khởi động", ki: "Cd", kieu: ["rlcd"],
  tieu: "Capa đề (tụ khởi động) – tụ hóa điện dung lớn, chỉ làm việc vài giây lúc đề",
  ve(s) {
    const R = { ds: [] };
    txt(s, 18, 30, "Cấu tạo capa đề", "t-v");
    el("rect", { x: 56, y: 118, width: 150, height: 230, rx: 16, fill: "#24292d", stroke: "var(--fg)", "stroke-width": 1.5 }, s);
    el("rect", { x: 50, y: 102, width: 162, height: 24, rx: 6, fill: "#3a4045" }, s);
    [94, 168].forEach(x => { el("rect", { x: x - 6, y: 78, width: 12, height: 26, fill: "var(--metal2)", stroke: "var(--fg)" }, s); });
    el("path", { d: "M94,80 L94,64 L108,64 " + Array.from({ length: 6 }, (_, i) => `l4,${i % 2 ? 8 : -8} l4,${i % 2 ? -8 : 8}`).join(" ") + " L168,64 L168,80", fill: "none", stroke: "var(--hot)", "stroke-width": 2 }, s);
    txt(s, 131, 52, "điện trở xả 15 kΩ", "t-xs", { "text-anchor": "middle" });
    el("rect", { x: 76, y: 160, width: 110, height: 160, rx: 6, fill: "var(--surface)", stroke: "var(--fg)", "stroke-dasharray": "4 3" }, s);
    for (let i = 0; i < 9; i++) el("line", { x1: 86, y1: 172 + i * 17, x2: 176, y2: 172 + i * 17, stroke: i % 3 === 1 ? "#d8c8a0" : "var(--metal2)", "stroke-width": i % 3 === 1 ? 6 : 3 }, s);
    txt(s, 131, 370, "2 lá nhôm anốt + giấy tẩm điện phân", "t-xs", { "text-anchor": "middle" });
    R.nh = txt(s, 131, 388, "", "t-xs t-mu", { "text-anchor": "middle" });
    R.nhiet = el("rect", { x: 56, y: 118, width: 150, height: 230, rx: 16, fill: "var(--hot)", opacity: 0 }, s);
    R.t1 = txt(s, 18, 424, "", "t-m", { style: "font-size:13px" }); R.t2 = txt(s, 18, 444, "", "t-xs t-mu");
    soDoNho(s, R, 270, 92, 0.6);
    txt(s, 450, 40, "Vị trí trong mạch", "t-v", { "text-anchor": "middle" }); txt(s, 450, 58, "nối tiếp tiếp điểm rơ le dòng, vào chân S", "t-xs t-mu", { "text-anchor": "middle" });
    return R;
  },
  cap(R) {
    capNhatSoDoKD(R.sd);
    R.tCd = (R.tCd || 0);
    R.nh.textContent = `${fmt(KD.Cd, 0)} µF · 250 VAC · NP · gián đoạn ≤ 3 s`;
    const dangLV = D.on && D.olp && D.rl && KD.loi !== "cdHo";
    R.nhietV = clamp((R.nhietV || 0) + (dangLV ? 0.004 : -0.002), 0, 0.5);
    set(R.nhiet, { opacity: R.nhietV });
    R.t1.textContent = KD.loi === "cdHo" ? "Capa đề hở: cuộn đề không có dòng" : `C = ${fmt(KD.Cd, 0)} µF · Xc = ${fmt(1 / (2 * Math.PI * F * KD.Cd * 1e-6), 1)} Ω · U capa ${fmt(D.Uc, 0)} V`;
    R.t2.textContent = dangLV && D.w > 0.85 * WS ? "Capa đề đang bị nối quá lâu → nóng, phồng, có thể nổ!" : "Chỉ nối trong lúc đề (≤ 1 s), rơ le dòng ngắt khi máy đạt ~80 % tốc độ.";
    return { st: stKD(), cards: [the_("Điện dung", KD.loi === "cdHo" ? "0" : fmt(KD.Cd, 0), "µF"), the_("U capa", fmt(D.Uc, 0), "V"), the_("Tiếp điểm rơ le", D.rl ? "ĐÓNG" : "HỞ", "", D.rl ? "on" : "off"), ...theKD().filter((_, i) => [0, 1, 3, 7].includes(i))] };
  },
  ctl: ctlKD(["rlcd", "rl"], `<label class="rng">Điện dung capa đề <b id="o_c"></b><input type="range" id="i_c" min="20" max="160" step="5"></label>`),
  gan() { ganKD(["rlcd", "rl"], $("dvCtl")); rngUI($("i_c"), $("o_c"), () => KD.Cd, v => { KD.Cd = v; cdCache = null; }, v => fmt(v, 0) + " µF", RNGS_DV); },
  dmm: [["Điện dung (thang µF, đã xả tụ)", () => KD.loi === "cdHo" ? ["0,00", "µF", "Mất điện dung / hở → thay capa đề."] : [fmt(KD.Cd, 1), "µF", "Capa đề cho phép sai số lớn hơn (−0 / +20 %)."]],
    ["Thang Ω hai cực (có điện trở xả)", () => KD.loi === "cdHo" ? ["15,0", "kΩ", "Chỉ đo được điện trở xả 15 kΩ, không thấy kim nạp tụ → capa hỏng."] : ["15,0", "kΩ", "Kim vọt mạnh về 0 rồi trả về ≈ 15 kΩ (điện trở xả song song) là tốt."]],
    ["Điện áp hai cực (lúc đề)", () => [fmt(D.Uc, 0), "V~", "Chỉ có trong lúc rơ le đóng; sau đó điện trở xả làm tụ hết điện trong vài giây."]]],
  charts: [{ id: "c1", t: "Đặc tính mômen – tốc độ", sub: "chỉ cuộn chạy · cuộn đề không capa (RSIR) · có capa đề (CSIR) · mômen cản khi áp suất cân bằng / chưa cân bằng" }, { id: "c2", t: "Dòng điện khi khởi động", sub: "0 – 3 s · vùng xanh: tiếp điểm rơ le đóng" }],
  veCharts() {
    if (!cdCache || cdCache.k !== KD.Cd + "|" + KD.U) {
      cdCache = { k: KD.Cd + "|" + KD.U, m: [], r: [], c: [], l0: [], l7: [] };
      for (let n = 0; n <= 2990; n += 40) { const s = 1 - n / NS_RPM, w = n / NS_RPM * WS;
        cdCache.m.push([n, giaiDC(s, null, KD.U).T]); cdCache.r.push([n, giaiDC(s, Cx(0.05), KD.U).T]); cdCache.c.push([n, giaiDC(s, Zc(KD.Cd), KD.U).T]);
        cdCache.l0.push([n, momenCan(w, 0)]); cdCache.l7.push([n, momenCan(w, 7)]); }
    }
    const pts = D.on && D.olp ? [{ x: D.w / WS * NS_RPM, y: D.Te, c: "var(--accent)", r: 7 }] : [];
    veChart($("c1"), { x: [0, 3000], y: [-0.5, 2.5], xl: "tốc độ rô to (vg/ph)", yl: "N·m", ser: [{ pts: cdCache.m, c: "var(--muted)", name: "chỉ cuộn chạy" }, { pts: cdCache.r, c: "var(--c2)", name: "RSIR" }, { pts: cdCache.c, c: "var(--L)", name: `CSIR ${KD.Cd} µF`, w: 2.6 },
      { pts: cdCache.l0, c: "var(--ok)", d: "6 4", name: "cản 0 bar" }, { pts: cdCache.l7, c: "var(--warn)", d: "6 4", name: "cản 7 bar" }], hl: [{ y: 0, c: "var(--line)", d: "1 0" }], pts });
    const tr = D.tr, bands = []; let b0 = null;
    tr.forEach((r, i) => { if (r[5] && b0 === null) b0 = r[0]; if ((!r[5] || i === tr.length - 1) && b0 !== null) { bands.push({ x0: b0, x1: r[0], c: "var(--ok)", o: .15 }); b0 = null; } });
    veChart($("c2"), { x: [0, 3], y: [0, 10], xl: "thời gian sau khi cấp điện (s)", yl: "A", bands, ser: [{ pts: tr.map(r => [r[0], r[3]]), c: "var(--L)", name: "I chân C" }, { pts: tr.map(r => [r[0], r[1]]), c: "var(--accent)", name: "I cuộn chạy" }, { pts: tr.map(r => [r[0], r[2]]), c: "var(--c2)", name: "I cuộn đề", d: "5 3" }] });
  },
  txt: [["Nhiệm vụ – vị trí", `<ul class="k"><li>Tăng mạnh <b>mômen khởi động</b> (gấp 2 – 4 lần) để máy nén đề được cả khi <b>chênh áp chưa cân bằng</b>: tủ đông, máy nén lớn, máy nén dùng van tiết lưu, điện áp yếu.</li><li>Nối tiếp tiếp điểm rơ le dòng (hoặc rơ le điện áp) vào chân S; chỉ có điện trong lúc đề.</li></ul>`],
    ["Cấu tạo", `<ul class="k"><li><b>Tụ hóa không cực tính</b> (hai lá nhôm anốt quay lưng nhau + giấy tẩm chất điện phân), vỏ nhựa đen, điện dung lớn 50 – 400 µF, 125 – 330 VAC.</li><li>Thường có <b>điện trở xả</b> 15 kΩ song song để tụ tự xả, bảo vệ tiếp điểm rơ le.</li><li>Chỉ chịu làm việc gián đoạn (vài giây, giới hạn số lần đề mỗi giờ).</li></ul>`],
    ["Nguyên lý làm việc", `<ul class="k"><li>Điện dung lớn làm dòng cuộn đề <b>sớm pha</b> gần 90° so với cuộn chạy ngay khi rô to đứng yên, dòng cuộn đề lớn → mômen khởi động lớn.</li><li>Khi máy đạt ~80 % tốc độ, rơ le ngắt capa đề + cuộn đề; nếu để lâu, mômen cuộn đề đổi dấu gần tốc độ đồng bộ, dòng rất lớn, tụ nóng và nổ.</li><li>Xem đồ thị: đường CSIR vượt cả mômen cản 7 bar, còn RSIR / PTC thì không.</li></ul>`],
    ["Kiểm tra – đo", `<ul class="k"><li><b>Xả tụ</b> (điện trở 15 – 20 kΩ) trước khi đo. Đo µF bằng đồng hồ; đồng hồ kim thang ×1 k: kim vọt mạnh rồi trả về.</li><li>Quan sát: phồng nắp, chảy nhựa, mùi khét → thay. Thay đúng hoặc lớn hơn ít điện dung, điện áp ≥ loại cũ.</li></ul>`],
    ["Hư hỏng thường gặp", `<ul class="k"><li><b>Mất điện dung / hở</b>: không đề được khi chênh áp, OLP nhảy liên tục.</li><li><b>Nổ, phồng</b>: do rơ le dính / lắp ngược làm capa đề nối quá lâu, đề quá nhiều lần liên tiếp.</li><li>Lắp nhầm capa đề vào vị trí capa chạy: tụ nóng, nổ sau vài phút.</li></ul>`]]
};

/* ---------- Đồ thị nhiệt độ PTC / OLP theo thời gian (dùng chung) ---------- */
function veLt(svg, chiPTC) {
  const lt = D.lt, t1 = D.t, t0 = Math.max(0, t1 - 300);
  const ser = [{ pts: lt.map(r => [r[0] - t1, r[1]]), c: "var(--hot)", name: "PTC" }];
  if (!chiPTC) ser.push({ pts: lt.map(r => [r[0] - t1, r[2]]), c: "var(--c2)", name: "OLP (lưỡng kim)" });
  veChart(svg, { x: [-clamp(Math.ceil(t1 / 10) * 10, 20, 300), 0], y: [20, 180], xl: "thời gian (s, 0 = hiện tại)", yl: "°C", ser,
    hl: [{ y: PTC_TC, c: "var(--hot)", t: "Curie PTC 110 °C", d: "2 3" }, ...(chiPTC ? [] : [{ y: OLP_CAT, c: "var(--bad)", t: "OLP cắt 120 °C" }, { y: OLP_DONG, c: "var(--ok)", t: "OLP đóng 80 °C" }])] });
}
