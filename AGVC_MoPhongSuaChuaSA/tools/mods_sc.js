/* Định nghĩa các bài mô phỏng SỬA CHỮA máy điều hòa SkyAir theo tài liệu đào tạo dịch vụ của Daikin Việt Nam (sơ đồ chẩn đoán 9 bước,
   chu trình lạnh khi sự cố, mã lỗi, chẩn đoán chi tiết A3 – E4) và «Phiếu đánh giá thực hành sửa chữa – mã lỗi A3».
   Tiêu chí S1 – S29 (100 điểm) do Bộ môn Điện lạnh xây dựng; nhóm D bám theo các mục trừ điểm của phiếu đánh giá A3. */
"use strict";
var D = {
  S1: ["Trang phục, bảo hộ: mũ vải, áo tay dài cài nút, găng tay, giày bảo hộ", 3, "A. Chuẩn bị – kiểm tra sơ bộ – nguồn điện (bước 1 – 3)"],
  S2: ["Chuẩn bị dụng cụ đo, đồ nghề, bạt trải sàn, túi đồ nghề", 2, "A. Chuẩn bị – kiểm tra sơ bộ – nguồn điện (bước 1 – 3)"],
  S3: ["Xác nhận ban đầu: hồ sơ, lịch sử sửa chữa, lắng nghe khách hàng, xin phép dùng điện – nước", 2, "A. Chuẩn bị – kiểm tra sơ bộ – nguồn điện (bước 1 – 3)"],
  S4: ["Kiểm tra sơ bộ: mã lỗi, CB (tắt khi có khách), model – seri, nhãn ga, van chặn, vị trí lắp đặt, nhiệt độ ngoài trời", 4, "A. Chuẩn bị – kiểm tra sơ bộ – nguồn điện (bước 1 – 3)"],
  S5: ["Kiểm tra nguồn điện: tắt CB – biển báo, siết đầu nối, đo cách điện đủ 3 chân (> 1 MΩ), điện áp ± 10 %", 4, "A. Chuẩn bị – kiểm tra sơ bộ – nguồn điện (bước 1 – 3)"],
  S6: ["Kết nối đồng hồ ga: kim về 0, 2 mỏ lết, van an toàn, hút chân không dây, kiểm tra rò", 5, "B. Đồng hồ ga – đo thông số – chẩn đoán chu trình (bước 4, 7)"],
  S7: ["Đánh giá áp suất khi máy dừng so với áp suất bão hòa theo nhiệt độ ngoài trời", 2, "B. Đồng hồ ga – đo thông số – chẩn đoán chu trình (bước 4, 7)"],
  S8: ["Đo thông số đúng vị trí, chạy ổn định, gió dàn lạnh ít nhất 4 điểm lấy trung bình", 3, "B. Đồng hồ ga – đo thông số – chẩn đoán chu trình (bước 4, 7)"],
  S9: ["Tính đúng T_c, T_e, độ quá nhiệt SH, độ quá lạnh SC", 4, "B. Đồng hồ ga – đo thông số – chẩn đoán chu trình (bước 4, 7)"],
  S10: ["Chẩn đoán đúng tình trạng chu trình lạnh từ thông số đo", 5, "B. Đồng hồ ga – đo thông số – chẩn đoán chu trình (bước 4, 7)"],
  S11: ["Tháo đồng hồ ga đúng quy trình (thu ga trong dây về hệ thống, không xì ga, mở lại van lỏng)", 4, "B. Đồng hồ ga – đo thông số – chẩn đoán chu trình (bước 4, 7)"],
  S12: ["Xem mã lỗi, lịch sử lỗi (mã 40) trên BRC1C61", 3, "C. Remote – PCB – thu hồi ga – chạy khẩn cấp (bước 5 – 6)"],
  S13: ["Xem dữ liệu cảm biến (mã 41), nhận định cảm biến bất thường", 3, "C. Remote – PCB – thu hồi ga – chạy khẩn cấp (bước 5 – 6)"],
  S14: ["Ghi lại và trả cài đặt của khách hàng như ban đầu", 2, "C. Remote – PCB – thu hồi ga – chạy khẩn cấp (bước 5 – 6)"],
  S15: ["Hiểu ý nghĩa mã lỗi và hướng kiểm tra đầu tiên", 4, "C. Remote – PCB – thu hồi ga – chạy khẩn cấp (bước 5 – 6)"],
  S16: ["Thu hồi ga (pump down) đúng trình tự", 3, "C. Remote – PCB – thu hồi ga – chạy khẩn cấp (bước 5 – 6)"],
  S17: ["Chạy khẩn cấp đúng trình tự (SS1, DS1-1, DS1-2)", 3, "C. Remote – PCB – thu hồi ga – chạy khẩn cấp (bước 5 – 6)"],
  S18: ["Đội mũ; bảo vệ quanh dàn lạnh; tháo mặt nạ – lưới lọc, nắp hộp điện đặt lên bạt (phiếu A3: −5, −3, −3, −5)", 4, "D. Chẩn đoán – sửa chữa A3 (phiếu đánh giá)"],
  S19: ["Kiểm tra giắc X25A (bơm), X15A (phao); chạy lại quan sát bơm, mực nước", 3, "D. Chẩn đoán – sửa chữa A3 (phiếu đánh giá)"],
  S20: ["Đo thông mạch công tắc phao; chạy khẩn cấp đo điện áp X25A (phiếu A3: −3)", 4, "D. Chẩn đoán – sửa chữa A3 (phiếu đánh giá)"],
  S21: ["Xác định đúng thiết bị cần thay (phiếu A3: −10)", 6, "D. Chẩn đoán – sửa chữa A3 (phiếu đánh giá)"],
  S22: ["Tắt nguồn; tháo hộp điều khiển đặt lên bạt; xả đáy trước khi tháo máng (phiếu A3: −5, −5, −5)", 4, "D. Chẩn đoán – sửa chữa A3 (phiếu đánh giá)"],
  S23: ["Thay thế: dây không căng/chùng, dây rút, cố định dây, không siết quá lực, không rơi ốc – đồ nghề", 4, "D. Chẩn đoán – sửa chữa A3 (phiếu đánh giá)"],
  S24: ["Kiểm tra hoạt động; ngoại quan: logo DAIKIN, ốc vít, canh bơm – phao, tấm chắn", 2, "D. Chẩn đoán – sửa chữa A3 (phiếu đánh giá)"],
  S25: ["E4 – bước 1, 2: van chặn; cảm biến R3T (lạnh) / R5T (sưởi) – giắc, điện trở theo bảng", 4, "E. Chẩn đoán E4 (áp suất thấp bất thường)"],
  S26: ["E4 – bước 3: xác nhận áp suất thấp thật bằng đồng hồ ga, đối chiếu cảm biến áp suất", 3, "E. Chẩn đoán E4 (áp suất thấp bất thường)"],
  S27: ["E4 – kiểm tra mạch ga 7 mục, kết luận đúng nguyên nhân", 6, "E. Chẩn đoán E4 (áp suất thấp bất thường)"],
  S28: ["Dọn dẹp, trả cài đặt remote, reset mã lỗi", 2, "F. Hoàn tất – báo cáo (bước 8 – 9)"],
  S29: ["Giải thích khách hàng, đề xuất phòng ngừa, báo cáo", 2, "F. Hoàn tất – báo cáo (bước 8 – 9)"]
};
function items(list) { return list.map(function (k) { return [k, k.replace("S", "") + ". " + D[k][0], D[k][1], D[k][2]]; }); }
function rng(a, b) { var r = []; for (var i = a; i <= b; i++) r.push("S" + i); return r; }
function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
function cut(t, n) { return t.length > n ? t.slice(0, n - 2) + "…" : t; }
function orderSteps(list, item, q) { return list.map(function (p, i) { var later = list.slice(i + 1).slice(0, 3);
  return { q: q || "Thao tác tiếp theo:", ok: p[0], after: p[2], bad: later.map(function (x) { return [x[0], p[1] || item, "Sai thứ tự – trước đó phải: " + p[0]]; }).concat(p[3] || []) }; }); }
function board(title, L, opt) { return function (s, k) { sceneBoard(s, title, L.map(function (x) { return cut(typeof x === "string" ? x : x[0], 48); }), k, opt); }; }
var TK = {};

/* ===================== A. Chuẩn bị – kiểm tra sơ bộ – nguồn điện ===================== */
TK.ppe = function () { return T.multi({ title: "Trang phục và bảo hộ trước khi thực hành", crit: ["S1"], hint: "3 lưu ý an toàn: trang phục phù hợp – làm việc an toàn (tắt CB, biển báo) – kiểm soát sức khỏe. Đội mũ không đúng bị trừ 5 điểm trên phiếu A3.", q: "Chọn TẤT CẢ trang phục, bảo hộ đúng:",
  makeChoices: function () { return [{ t: "Đội mũ vải / mũ bảo hộ đúng quy cách", pick: true }, { t: "Áo tay dài, cài nút cẩn thận", pick: true }, { t: "Găng tay", pick: true }, { t: "Giày bảo hộ", pick: true }, { t: "Soi gương kiểm tra trang phục trước khi làm việc", pick: true },
    { t: "Áo thun ngắn tay cho mát", pick: false }, { t: "Mang dép lê để dễ leo thang", pick: false }].map(function (c) { c.item = "S1"; c.why = (c.pick ? "Bỏ sót: " : "Chọn sai: ") + c.t; return c; }); } }); };
TK.tools = function () { return T.multi({ title: "Chuẩn bị dụng cụ, đồ nghề", crit: ["S2"], hint: "Đồng hồ đo điện, ampe kìm, megaohm, nhiệt kế (nhiều đầu dò), bộ đồng hồ ga + van nạp + van an toàn, bơm chân không, 2 mỏ lết, lục giác, bạt, túi đồ nghề, dây rút.", q: "Chọn TẤT CẢ dụng cụ cần cho ca chẩn đoán sự cố:",
  makeChoices: function () { return [{ t: "Đồng hồ đo điện, ampe kìm, dụng cụ đo cách điện (megaohm)", pick: true }, { t: "Nhiệt kế có nhiều đầu dò (không khí, bề mặt ống)", pick: true },
    { t: "Bộ đồng hồ ga, van nạp ga, van an toàn, bơm chân không", pick: true }, { t: "2 mỏ lết, lục giác (van chặn), tua vít", pick: true }, { t: "Bạt trải sàn, túi đồ nghề, dây rút, xô hứng nước", pick: true },
    { t: "Bình ga nạp sẵn để «châm thêm ga» trước khi kiểm tra", pick: false }, { t: "Kìm cắt ống để cắt thử ống đồng tìm chỗ nghẹt", pick: false }].map(function (c) { c.item = "S2"; c.why = (c.pick ? "Bỏ sót: " : "Chọn sai: ") + c.t; return c; }); } }); };
TK.confirm = function () { var L = [["Đọc hồ sơ: lịch sử mua hàng, lịch sử sửa chữa, thông tin khách hàng", "S3"], ["Xác nhận thời gian đến, thời gian dự kiến làm việc", "S3"],
    ["Chào hỏi, thái độ chuyên nghiệp; lắng nghe khách hàng mô tả sự cố", "S3"], ["Xin phép trước khi sử dụng nguồn điện, nguồn nước của khách hàng", "S3"]];
  return T.seq({ title: "Bước 1 – Xác nhận ban đầu (chuẩn bị trước khi bắt đầu)", crit: ["S3"], hint: "Đọc hồ sơ → xác nhận thời gian → lắng nghe khách hàng → xin phép dùng điện, nước. Cố gắng hoàn thành trong 1 lần đến.",
    scene: board("Bước 1 – Xác nhận ban đầu", L, { icon: "📋", icon2: "🏢" }),
    steps: orderSteps(L, "S3").map(function (x, i) { if (i === 3) x.bad.push(["Tự lấy nước ở vòi gần nhất, không cần hỏi", "S3", "Không dùng nguồn nước, nguồn điện khi chưa được khách hàng cho phép"]); return x; }) }); };
TK.prelim = function () { var L = [["Xác nhận dàn lạnh, dàn nóng, remote; xem mã lỗi trên remote", "S4"], ["Xác nhận vị trí, công suất CB; tắt CB khi có mặt khách hàng", "S4"],
    ["Dàn nóng: model – số seri khớp dàn lạnh; nhãn môi chất, lượng ga", "S4"], ["Van chặn mở hoàn toàn (không đóng hoặc đóng một phần)", "S4"],
    ["Vị trí lắp đặt (quẩn gió), chiều dài – chênh cao ống; bụi bẩn, rỉ sét, rò dầu", "S4"], ["Đo nhiệt độ ngoài trời ở chỗ râm, không bị gió dàn nóng thổi vào", "S4"]];
  return T.seq({ title: "Bước 2 – Kiểm tra sơ bộ trước khi kiểm tra hệ thống", crit: ["S4"], hint: "Remote – mã lỗi → CB (cùng khách hàng) → model, nhãn ga → van chặn → vị trí lắp đặt, ống → nhiệt độ ngoài trời đo chỗ râm.",
    scene: board("Bước 2 – Kiểm tra sơ bộ", L, { icon: "🔍" }),
    steps: orderSteps(L, "S4").map(function (x, i) { if (i === 1) x.bad.push(["Tự tắt CB tổng của tòa nhà, không báo khách", "S4", "Không tắt cầu dao khi chưa có sự đồng ý của khách hàng"]);
      if (i === 5) x.bad.push(["Đo nhiệt độ ngay trước miệng gió thổi của dàn nóng", "S4", "Đo ở chỗ râm, không bị ảnh hưởng nắng và gió thổi ra của dàn nóng"]); return x; }) }); };
TK.power = function () { var L = [["Tắt CB, treo biển «Đang thao tác điện»", "S5"], ["Siết lại các đầu kết nối (vít lỏng, mất, đấu sai)", "S5"],
    ["Đo cách điện mạch nguồn và máy nén khi điện áp bằng 0 – đo đủ 3 chân tại domino", "S5"], ["Đóng CB, đo điện áp nguồn khi chưa chạy (so định mức ± 10 %)", "S5"]];
  return T.seq({ title: "Bước 3 – Kiểm tra nguồn điện", crit: ["S5"], hint: "Tắt CB, biển báo → siết đầu nối → đo cách điện (> 1 MΩ, đủ 3 chân) → đóng CB đo điện áp (± 10 %; khi chạy sụt áp ≤ 2 %).",
    scene: function (s, k) { sceneBoard(s, "Bước 3 – Kiểm tra nguồn điện", L.map(function (x) { return cut(x[0], 48); }), k, { icon: "⚡" }); cbSign(s, 20, 300, k >= 1 && k < 4); },
    steps: orderSteps(L, "S5").map(function (x, i) { if (i === 2) x.bad.push(["Đo cách điện khi máy đang có điện", "S5", "Đo cách điện khi điện áp bằng 0"], ["Chỉ đo 1 chân là đủ", "S5", "Phải đo đủ cả 3 chân kết nối"]); return x; })
      .concat([{ q: "Đo cách điện máy nén được 0,4 MΩ. Kết luận:", ok: "Không đạt (< 1 MΩ) – máy nén/dây bị giảm cách điện, không cho máy chạy", bad: [["Đạt, vì > 0 MΩ", "S5", "Tiêu chuẩn điện trở cách điện > 1 MΩ"]] }]) }); };

/* ===================== B. Đồng hồ ga – đo – chẩn đoán chu trình ===================== */
var CASES = {
  bt: { n: "Bình thường – chu trình hoạt động tốt", te: 6, dc: 15, sh: 5, sc: 5, dsh: 22, ii: .9, ddl: 12, ddn: 7 },
  thieu: { n: "Thiếu môi chất (thiếu ga)", te: -3, dc: 9, sh: 15, sc: 1.5, dsh: 40, ii: .72, ddl: 6, ddn: 4 },
  du: { n: "Nạp thừa môi chất (dư ga)", te: 10, dc: 22, sh: .5, sc: 12, dsh: 8, ii: 1.12, ddl: 9, ddn: 9 },
  ngung: { n: "Ngưng tụ không đủ (dàn nóng bẩn / quẩn gió)", te: 9, dc: 26, sh: 7, sc: 4, dsh: 30, ii: 1.18, ddl: 9, ddn: 13 },
  bayhoi: { n: "Bay hơi không đủ (lưới lọc, dàn lạnh bẩn / quạt dàn lạnh yếu)", te: -4, dc: 10, sh: 2, sc: 5, dsh: 15, ii: .75, ddl: 17, ddn: 4 },
  yeu: { n: "Máy nén yếu bơm", te: 13, dc: 8, sh: 9, sc: 3, dsh: 30, ii: .68, ddl: 5, ddn: 3 },
  khi: { n: "Có khí không ngưng trong mạch ga", te: 9, dc: 25, sh: 6, sc: 2, dsh: 28, ii: 1.15, ddl: 9, ddn: 8, stop: .45 }
};
function makeReading(key) { var c = CASES[key], to = Math.round(rnd(32, 36) * 2) / 2, n = function (a) { return rnd(-a, a); };
  var te = c.te + n(.6), tc = to + c.dc + n(.6), ti = Math.round(rnd(26, 28) * 2) / 2, inom = 10.5;
  return { key: key, to: to, ti: ti, te: te, tc: tc, pe: Math.round(psat(te, "dew") * 100) / 100, pc: Math.round(psat(tc, "bub") * 100) / 100, pstop: Math.round((psat(to, "dew") + (c.stop || 0) + n(.03)) * 100) / 100,
    ts: te + c.sh + n(.4), tl: tc - c.sc + n(.4), td: tc + c.dsh + n(1), tio: ti - c.ddl + n(.4), tdo: to + c.ddn + n(.4), i: inom * c.ii + n(.2), inom: inom, v0: Math.round(rnd(224, 232)), v: Math.round(rnd(220, 226)) }; }
TK.gaugeOn = function () { var L = [["Kiểm tra kim đồng hồ về 0, dây không nứt, van đồng hồ đóng", "S6"], ["Tháo nắp cổng dịch vụ bằng 2 mỏ lết, nối van nạp ga (van an toàn)", "S6"],
    ["Nối bơm chân không, mở van đồng hồ hút chân không dây đến áp suất âm", "S6"], ["Đóng van đồng hồ, tắt bơm chân không", "S6"], ["Mở van nạp ga phía áp suất thấp – kim áp kế lên", "S6"], ["Kiểm tra rò rỉ tại các mối nối", "S6"]];
  return T.seq({ title: "Bước 4 – Kết nối bộ đồng hồ ga", crit: ["S6"], hint: "Kim về 0 → 2 mỏ lết, van nạp – van an toàn → hút chân không dây → đóng van, tắt bơm → mở van nạp → kiểm tra rò. Phiếu A3: thiếu 2 mỏ lết −5; không kiểm kim 0 −3; không van an toàn −3; không hút chân không −5.",
    scene: function (s, k, st) { sceneCycle(s, st, k >= 5 ? "stop" : "none"); txt(s, 320, 404, "Kết nối đồng hồ ga: " + (k >= 6 ? "hoàn tất ✔" : (k + 1) + "/6"), { anchor: "middle", fs: 11, fw: "bold", fill: "#0a4f8c" }); },
    steps: orderSteps(L, "S6").map(function (x, i) { if (i === 1) x.bad.push(["Dùng 1 mỏ lết vặn nắp cổng dịch vụ cho nhanh", "S6", "Tháo, lắp nắp và van dịch vụ bằng 2 mỏ lết (giữ – xoay)"]); if (i === 2) x.bad.push(["Bỏ qua hút chân không, xả ga đuổi khí", "S6", "Hút chân không dây, đồng hồ để loại bỏ không khí ẩm, không xả ga"]); return x; }) }); };
TK.stopP = function () { return T.seq({ title: "Áp suất khi máy dừng – đối chiếu nhiệt độ ngoài trời", crit: ["S7"], hint: "Khi dừng máy đủ lâu, áp suất cân bằng ≈ áp suất bão hòa tương ứng nhiệt độ ngoài trời (chênh lệch cho phép trong khoảng 0,3 MPa). Cao hơn nhiều → nghi khí không ngưng.",
    brief: "Tra bảng áp suất bão hòa R410A (bên dưới), so với áp suất đồng hồ khi máy đang dừng." + satTableHTML(),
    scene: function (s, k, st) { sceneCycle(s, st, "stop"); },
    steps: [{ q: "Nhận định áp suất khi máy dừng:", ok: "", bad: [] }], _dyn: true }); };
TK.measure = function () { var L = [["Cho máy chạy làm lạnh, chờ vận hành ổn định (không đo ngay sau khởi động)", "S8"], ["Đo điện áp khi chạy, dòng máy nén trên dây kết nối máy nén", "S8"],
    ["Đo nhiệt độ ống đẩy, ống hút, trước van tiết lưu (đầu dò bề mặt, bọc cách nhiệt)", "S8"], ["Đo nhiệt độ gió vào, gió ra dàn lạnh ít nhất 4 điểm, lấy trung bình", "S8"], ["Đo nhiệt độ ngoài trời, gió ra dàn nóng; đọc áp suất cao, thấp", "S8"]];
  return T.seq({ title: "Bước 7 – Đo thông số hoạt động", crit: ["S8"], hint: "Chạy ổn định → điện áp, dòng (dây máy nén) → nhiệt độ ống (đầu dò bề mặt) → gió dàn lạnh ≥ 4 điểm TB → ngoài trời, gió ra dàn nóng, áp suất.",
    scene: function (s, k, st) { sceneCycle(s, st, k >= 5 ? "run" : (k >= 1 ? "run" : "stop")); },
    steps: orderSteps(L, "S8").map(function (x, i) { if (i === 3) x.bad.push(["Đo 1 điểm gió ra giữa miệng thổi là đủ", "S8", "Phải đo ít nhất 4 điểm gió thổi và tính trung bình (phiếu A3: −3)"]); if (i === 0) x.bad.push(["Đo ngay khi vừa bật máy 30 giây", "S8", "Chờ máy chạy ổn định rồi mới đo"]); return x; }) }); };
TK.calc = function () { return T.param({ title: "Tính T_c, T_e, độ quá nhiệt, độ quá lạnh", crit: ["S9"], btn: "Kiểm tra kết quả tính", hint: "T_c tra cột lỏng sôi theo áp suất cao; T_e tra cột hơi bão hòa theo áp suất thấp. SH = T_s − T_e; SC = T_c − T_trước van. Sai số cho phép ± 1,5 K (T_c, T_e), ± 2 K (SH, SC).",
    brief: "Đọc số liệu trên hình (đồng hồ ga, nhiệt kế), nhập kết quả tính (°C, K)." + satTableHTML(),
    scene: function (s, v, st) { sceneCycle(s, st, "run"); },
    fields: [{ k: "tc", label: "Nhiệt độ ngưng tụ T_c (°C)", type: "number", val: "", dp: 1 }, { k: "te", label: "Nhiệt độ bay hơi T_e (°C)", type: "number", val: "", dp: 1 },
      { k: "sh", label: "Độ quá nhiệt SH (K)", type: "number", val: "", dp: 1 }, { k: "sc", label: "Độ quá lạnh SC (K)", type: "number", val: "", dp: 1 }],
    check: function (v, st) { var r = st.rd, tc = tsat(r.pc, "bub"), te = tsat(r.pe, "dew"), e = [], f = function (x) { return fmt(x, 1); };
      if (!(Math.abs(v.tc - tc) <= 1.5)) e.push(["S9", "T_c sai: đúng ≈ " + f(tc) + " °C (tra lỏng sôi tại " + fmt(r.pc, 2) + " MPa)"]);
      if (!(Math.abs(v.te - te) <= 1.5)) e.push(["S9", "T_e sai: đúng ≈ " + f(te) + " °C (tra hơi bão hòa tại " + fmt(r.pe, 2) + " MPa)"]);
      if (!(Math.abs(v.sh - (r.ts - te)) <= 2)) e.push(["S9", "SH sai: SH = T_s − T_e = " + f(r.ts) + " − " + f(te) + " ≈ " + f(r.ts - te) + " K"]);
      if (!(Math.abs(v.sc - (tc - r.tl)) <= 2)) e.push(["S9", "SC sai: SC = T_c − T_trước van = " + f(tc) + " − " + f(r.tl) + " ≈ " + f(tc - r.tl) + " K"]);
      return e; },
    after: function (v, st) { st.calc = v; } }); };
TK.diag = function () { return T.seq({ title: "Chẩn đoán tình trạng chu trình lạnh", crit: ["S10"], hint: "So với giá trị tham khảo: P_c 2,67 ~ 3,39 MPa; P_e 0,6 ~ 0,98 MPa; SH, SC 5 ± 3 K; T_d = T_c + 20 ~ 25; dòng < 115 %; gió dàn lạnh 10 ~ 15 K; gió dàn nóng 5 ~ 10 K. Dùng bảng TỔNG HỢP và áp suất khi dừng máy.",
    scene: function (s, k, st) { sceneCycle(s, st, "run"); }, steps: [{ q: "", ok: "", bad: [] }], _dyn: true }); };
TK.gaugeOff = function () { var L = [["Cho máy chạy làm lạnh", "S11"], ["Đóng van nạp ga phía áp suất thấp", "S11"], ["Mở van đồng hồ để ga trong dây về hệ thống", "S11"], ["Đóng van chặn ga lỏng", "S11"],
    ["Chờ áp suất trên đồng hồ về 0", "S11"], ["Tháo van nạp ga khỏi cổng dịch vụ, lắp nắp bằng 2 mỏ lết", "S11"], ["Mở van chặn ga lỏng hoàn toàn, kiểm tra rò rỉ", "S11"]];
  return T.seq({ title: "Bước 8 – Tháo đồng hồ ga (thu ga trong dây về hệ thống)", crit: ["S11"], hint: "Máy chạy lạnh → đóng van nạp → mở van đồng hồ → đóng van lỏng → chờ áp về 0 → tháo, lắp nắp → mở lại van lỏng, kiểm rò.",
    scene: board("Tháo đồng hồ ga", L, { icon: "🧰" }),
    steps: orderSteps(L, "S11").map(function (x, i) { if (i === 6) x.bad.push(["Để nguyên van lỏng đóng cho an toàn", "S11", "Phải mở lại van chặn ga lỏng hoàn toàn – nếu không máy sẽ báo E4/U0"]); if (i === 2) x.bad.push(["Xả ga trong dây ra ngoài", "S11", "Không xì ga ra môi trường – thu ga trong dây về hệ thống"]); return x; }) }); };

/* ===================== C. Remote – PCB ===================== */
TK.custNote = function () { return T.seq({ title: "Ghi lại cài đặt của khách hàng trên remote", crit: ["S14"], hint: "Trước khi vào các chế độ kiểm tra: ghi chế độ, nhiệt độ cài đặt, tốc độ quạt, hướng gió của khách hàng.",
    scene: function (s) { sceneRemote(s, "BRC1C61 – chế độ thông thường", ["COOL  SET 24°C", "FAN H  SWING"], "Ghi lại cài đặt trước khi kiểm tra"); },
    steps: [{ q: "Trước khi vào chế độ kiểm tra, kỹ thuật viên cần:", ok: "Ghi lại cài đặt của khách: COOL – 24 °C – quạt H – đảo gió", bad: [["Không cần ghi, sau sẽ cài lại mặc định nhà máy", "S14", "Nhiều trường hợp khách phàn nàn vì cài đặt bị thay đổi – phải ghi lại và trả như ban đầu"]] }] }); };
TK.codeView = function (code) { var scr = [["BRC1C61 – thông thường", "COOL SET 24°C", "TEST ⚠ nháy"], ["Chế độ kiểm tra", "UNIT NO. 0", "Mã: " + code], ["Chế độ cài đặt", "MODE NO. 10", "FIRST CODE 01"], ["Chế độ dịch vụ", "MODE NO. 40", "Lịch sử: " + code + " A3 U4"], ["Đã về chế độ thông thường", "COOL SET 24°C", ""]];
  return T.seq({ title: "Bước 5 – Xem mã lỗi và lịch sử lỗi trên BRC1C61", crit: ["S12"], hint: "INSPECTION/TEST 1 lần: xem mã sự cố (UNIT NO.); giữ TEST > 4 s: cài đặt; giữ tiếp > 4 s: dịch vụ – mã 40 lịch sử lỗi (tối đa 9).",
    scene: function (s, k) { var x = scr[Math.min(4, k)]; sceneRemote(s, x[0], [x[1], x[2]], "Đèn hoạt động nhấp nháy, hiển thị TEST – có sự cố"); },
    steps: [{ q: "Remote hiển thị TEST, đèn hoạt động nháy. Xem mã sự cố:", ok: "Nhấn INSPECTION/TEST 1 lần", bad: [["Nhấn giữ ON/OFF 5 giây", "S12", "Nhấn INSPECTION/TEST 1 lần để vào chế độ kiểm tra, xem mã"], ["Tắt CB rồi bật lại cho hết lỗi", "S12", "Phải đọc mã lỗi trước, không reset nguồn"]] },
      { q: "Vào chế độ cài đặt (field setting):", ok: "Nhấn giữ INSPECTION/TEST hơn 4 giây", bad: [["Nhấn INSPECTION/TEST thêm 1 lần", "S12", "Nhấn 1 lần nữa là sang chạy kiểm tra; phải GIỮ > 4 giây"]] },
      { q: "Vào chế độ dịch vụ để xem lịch sử lỗi:", ok: "Nhấn giữ INSPECTION/TEST hơn 4 giây lần nữa, chọn mã 40", bad: [["Chọn mã 41", "S12", "41 là dữ liệu cảm biến; lịch sử lỗi là mã 40"]] },
      { q: "Kết thúc xem lịch sử:", ok: "Nhấn INSPECTION/TEST trở về chế độ thông thường, ghi lại mã lỗi hiện tại và lịch sử", bad: [["Xóa ngay lịch sử lỗi cho gọn", "S12", "Ghi lại lịch sử để chẩn đoán; chỉ reset mã lỗi khi đã sửa xong"]] }] }); };
TK.sensor41 = function () { var bad = pick([["02", "ống lỏng trên dàn trao đổi nhiệt", "C4"], ["03", "ống hơi trên dàn trao đổi nhiệt", "C5"], ["01", "gió hồi", "C9"]]), room = Math.round(rnd(27, 30));
  var val = { "00": room, "01": room + .5, "02": room - .5, "03": room - .5 }; val[bad[0]] = pick([room + 22, room - 25]);
  var scr = [["Chế độ dịch vụ", "MODE NO. 41", "UNIT 0"]].concat(["00", "01", "02", "03"].map(function (c) { return ["Mã 41 – cảm biến " + c, "41  UNIT 0", "Sensor " + c + ": " + val[c] + "°C"]; }));
  var names = { "00": "trên remote", "01": "gió hồi", "02": "ống lỏng", "03": "ống hơi" };
  return T.seq({ title: "Xem dữ liệu cảm biến (mã 41) khi máy đã dừng 1 giờ, phòng " + room + " °C", crit: ["S13"], hint: "Máy dừng lâu: các cảm biến phải xấp xỉ nhiệt độ phòng. Lệch lớn hoặc dao động → cảm biến có vấn đề (đo điện trở, so bảng).",
    scene: function (s, k) { var x = scr[Math.min(scr.length - 1, k)]; sceneRemote(s, x[0], [x[1], x[2]], "00 remote · 01 gió hồi · 02 ống lỏng · 03 ống hơi"); },
    steps: [{ q: "Trong chế độ dịch vụ, chọn mã xem dữ liệu cảm biến:", ok: "Mã 41", bad: [["Mã 40", "S13", "40 là lịch sử lỗi"], ["Mã 10", "S13", "10 là field setting"]] },
      { q: "Xem cảm biến 00:", ok: "Nhấn nút chọn vị trí cảm biến 00 (" + names["00"] + ")", bad: [] }, { q: "Xem tiếp:", ok: "Chọn cảm biến 01 (" + names["01"] + ")", bad: [] },
      { q: "Xem tiếp:", ok: "Chọn cảm biến 02 (" + names["02"] + ")", bad: [] }, { q: "Xem tiếp:", ok: "Chọn cảm biến 03 (" + names["03"] + ")", bad: [] },
      { q: "Đã xem: 00 = " + val["00"] + " °C; 01 = " + val["01"] + " °C; 02 = " + val["02"] + " °C; 03 = " + val["03"] + " °C. Nhận định:", ok: "Cảm biến " + bad[0] + " (" + bad[1] + ") bất thường – rút giắc đo điện trở so bảng (mã liên quan " + bad[2] + ")",
        bad: ["00", "01", "02", "03"].filter(function (c) { return c !== bad[0]; }).slice(0, 2).map(function (c) { return ["Cảm biến " + c + " (" + names[c] + ") bất thường", "S13", "Cảm biến " + c + " gần nhiệt độ phòng – bình thường; cảm biến lệch lớn là " + bad[0]]; })
          .concat([["Tất cả bình thường", "S13", "Cảm biến " + bad[0] + " lệch " + Math.abs(val[bad[0]] - room) + " K so với nhiệt độ phòng"]]) }] }); };
var CODES = [["A3", "Mực nước xả bất thường", "Kiểm tra bơm nước (X25A), công tắc phao (X15A), đường ống nước ngưng"], ["A6", "Motor quạt dàn lạnh bất thường", "Tắt nguồn 10 phút; kiểm tra vật cản, quay tay, điện trở các chân motor"],
  ["C9", "Cảm biến gió hồi bất thường", "Kiểm tra giắc, đo điện trở cảm biến so bảng"], ["E3", "Áp suất cao bất thường – HPS tác động", "Kiểm tra giải nhiệt dàn nóng, quạt dàn nóng, van chặn, HPS"],
  ["E4", "Áp suất thấp bất thường", "Kiểm tra van chặn, cảm biến R3T/R5T, áp suất thấp thật bằng đồng hồ ga"], ["E7", "Motor quạt dàn nóng bất thường", "Kiểm tra nguồn, vật cản, quay tay, điện trở motor quạt"],
  ["E9", "Van tiết lưu điện tử bất thường", "Kiểm tra giắc, điện trở cuộn EEV (40 – 50 Ω R410A), hoạt động ẩm"], ["F3", "Nhiệt độ ống đẩy bất thường", "Kiểm tra mạch ga (thiếu ga), vị trí – điện trở cảm biến ống đẩy"],
  ["J3", "Cảm biến ống đẩy (R2T) bất thường", "Kiểm tra giắc, đo điện trở cảm biến (bảng J3)"], ["L5", "Quá dòng đầu ra DC", "Kiểm tra van chặn, nguồn, cuộn dây máy nén, power transistor"],
  ["U0", "Thiếu môi chất lạnh", "Kiểm tra van chặn, lượng ga, rò rỉ, nghẹt"], ["U4", "Lỗi truyền tín hiệu dàn nóng – dàn lạnh", "Kiểm tra nguồn, dây kết nối, đèn HAP PCB, cầu chì"],
  ["U5", "Lỗi truyền tín hiệu dàn lạnh – remote", "Kiểm tra dây remote, cài đặt remote chính/phụ"]];
TK.codes = function () { var L = shuf(CODES).slice(0, 4);
  return T.seq({ title: "Ý nghĩa mã lỗi và hướng kiểm tra đầu tiên", crit: ["S15"], hint: "A: dàn lạnh; C: cảm biến dàn lạnh; E, F, H, J, L, P: dàn nóng; U: hệ thống (truyền tín hiệu, nguồn, thiếu ga).",
    scene: function (s, k) { var c = L[Math.min(3, k)]; sceneRemote(s, "Remote báo lỗi", ["UNIT NO. 0", "Mã lỗi: " + c[0]], "Tra mã lỗi – chọn ý nghĩa và cách kiểm tra"); },
    steps: L.map(function (c) { var others = shuf(CODES.filter(function (x) { return x[0] !== c[0]; })).slice(0, 2);
      return { q: "Remote báo mã <b>" + c[0] + "</b>:", ok: c[1] + " → " + c[2], why: c[0] + ": " + c[1] + ".", bad: others.map(function (o) { return [o[1] + " → " + o[2], "S15", "Đó là mã " + o[0] + "; " + c[0] + " là: " + c[1]]; }) }; }) }); };
TK.custBack = function () { return T.seq({ title: "Trả lại cài đặt của khách hàng", crit: ["S14"], hint: "Trước khi thoát: trả lại chế độ, nhiệt độ, tốc độ quạt như ban đầu; reset mã lỗi khi đã sửa xong.",
    scene: function (s) { sceneRemote(s, "BRC1C61 – chế độ thông thường", ["COOL  SET 24°C", "FAN H  SWING"], "Cài đặt ban đầu của khách: COOL – 24 °C – quạt H – đảo gió"); },
    steps: [{ q: "Sau khi kiểm tra xong, remote đang ở FAN – 26 °C – quạt L. Kỹ thuật viên:", ok: "Cài lại COOL – 24 °C – quạt H – đảo gió như đã ghi", bad: [["Để nguyên, khách tự chỉnh", "S14", "Phải trả lại cài đặt của khách hàng như ban đầu"]] }] }); };
TK.pumpdown = function (model) { var bs = model >= 100 ? "BS4" : "BS1"; var L = [["Xác nhận van dịch vụ đường lỏng và đường hơi đang mở", "S16"], ["Khởi động máy bằng remote", "S16"], ["Nhấn nút thu hồi " + bs + " trên PCB dàn nóng (model " + model + ")", "S16"],
    ["Máy nén, quạt dàn nóng chạy tự động; chờ 3 – 5 phút máy dừng", "S16"], ["Đóng chặt van dịch vụ đường lỏng", "S16"], ["Đóng van dịch vụ đường hơi", "S16"], ["Tắt nguồn cấp (remote có thể báo U4)", "S16"]];
  var V2 = [["mở", "mở"], ["mở", "mở"], ["mở", "mở"], ["mở", "mở"], ["ĐÓNG", "mở"], ["ĐÓNG", "ĐÓNG"], ["ĐÓNG", "ĐÓNG"], ["ĐÓNG", "ĐÓNG"]];
  return T.seq({ title: "Thu hồi ga (pump down) trước khi tháo/di dời máy – RZR" + model, crit: ["S16"], hint: "Van mở → chạy máy → nhấn BS1 (50/60/71) hoặc BS4 (100/125/140) → 3 – 5 phút máy dừng → đóng van lỏng → đóng van hơi → tắt nguồn.",
    scene: function (s, k) { scenePCB(s, { leds: k >= 3 && k < 4 ? { 1: "bl", 2: "on" } : {}, press: k === 3 ? (bs === "BS4" ? 4 : 1) : 0, power: k < 7, valves: V2[Math.min(7, k)], note: k >= 3 && k < 4 ? "Đang thu hồi ga…" : "", remote: k >= 7 ? "U4 (bình thường sau thu hồi)" : "" }); },
    steps: orderSteps(L, "S16").map(function (x, i) { if (i === 4) x.bad.push(["Đóng van đường hơi trước", "S16", "Đóng van đường LỎNG trước, sau đó van đường hơi"]); if (i === 2) x.bad.push(["Nhấn " + (bs === "BS4" ? "BS1" : "BS4") + "", "S16", "Model " + model + " dùng nút " + bs]); return x; }) }); };
TK.emergency = function () { var L = [["Tắt nguồn cấp", "S17"], ["Gạt công tắc SS1 trên PCB dàn lạnh sang EMG", "S17"], ["Gạt DS1-1 trên PCB dàn nóng sang ON", "S17"], ["Gạt DS1-2 trên PCB dàn nóng sang COOL", "S17"], ["Cấp lại nguồn – remote hiển thị 88", "S17"],
    ["Kết thúc: tắt nguồn, đưa SS1 về NORM, DS1-1 về OFF", "S17"]];
  var ST = [{ ss1: "NORM", d1: "OFF", d2: "HEAT", p: true }, { ss1: "NORM", d1: "OFF", d2: "HEAT", p: false }, { ss1: "EMG", d1: "OFF", d2: "HEAT", p: false }, { ss1: "EMG", d1: "ON", d2: "HEAT", p: false }, { ss1: "EMG", d1: "ON", d2: "COOL", p: false }, { ss1: "EMG", d1: "ON", d2: "COOL", p: true }, { ss1: "NORM", d1: "OFF", d2: "COOL", p: false }];
  return T.seq({ title: "Chạy khẩn cấp làm lạnh (remote/PCB lỗi)", crit: ["S17"], hint: "Tắt nguồn → SS1 = EMG → DS1-1 = ON → DS1-2 = COOL → cấp nguồn (88) → kết thúc: tắt nguồn, SS1 về NORM. Chạy 20 phút – dừng 10 phút chống đóng băng; không dùng được nếu chính PCB đó hỏng.",
    scene: function (s, k) { var x = ST[Math.min(6, k)]; scenePCB(s, { ss1: x.ss1, ds11: x.d1, ds12: x.d2, power: x.p, remote: k === 5 ? "88 – đang chạy khẩn cấp" : "", note: k === 5 ? "Máy nén ON · quạt H · bơm nước ON" : "" }); },
    steps: orderSteps(L, "S17").map(function (x, i) { if (i === 1) x.bad.push(["Gạt SS1 khi đang có điện", "S17", "Chỉ thao tác công tắc khi đã tắt nguồn"]); return x; }) }); };

/* ===================== D. Sự cố A3 ===================== */
var A3C = { pump: { n: "Bơm nước xả hỏng", dev: "Thay bơm nước xả" }, flt: { n: "Công tắc phao hỏng (hở mạch)", dev: "Thay công tắc phao" }, pcb: { n: "PCB dàn lạnh hỏng (không cấp điện cho bơm)", dev: "Thay PCB dàn lạnh (A1P)" },
  pipe: { n: "Đường ống nước ngưng ngược dốc / tắc", dev: "Sửa lại đường ống nước ngưng (độ dốc 1/100), thông tắc – không thay thiết bị" } };
TK.a3prep = function () { var L = [["Đội mũ bảo hộ đúng quy cách", "S18", function (st) { st.a3.helmet = 1; }], ["Trải bạt bảo vệ xung quanh dàn lạnh", "S18", function (st) { st.a3.tarp.push("Bạt quanh dàn lạnh"); }],
    ["Tháo mặt nạ kèm lưới lọc, kiểm tra lưới lọc, đặt nằm trên bạt", "S18", function (st) { st.a3.tarp.push("Mặt nạ + lưới lọc"); }], ["Tháo nắp hộp điện dàn lạnh, đặt lên bạt", "S18", function (st) { st.a3.tarp.push("Nắp hộp điện"); }]];
  return T.seq({ title: "Remote báo A3 – an toàn, bảo vệ, tháo mặt nạ và nắp hộp điện", crit: ["S18"], hint: "Phiếu A3: không đội mũ −5; không bảo vệ quanh dàn lạnh −3; tháo mặt nạ – lưới lọc sai −3 (đặt nằm, không dựng đứng); nắp hộp điện không đặt lên bạt −5.",
    scene: function (s, k, st) { sceneA3(s, st); },
    steps: orderSteps(L, "S18").map(function (x, i) { if (i === 2) x.bad.push(["Dựng mặt nạ đứng dựa vào tường", "S18", "Đặt nằm trên bạt – dựng đứng có thể đổ, hỏng"]); if (i === 3) x.bad.push(["Để nắp hộp điện trên nóc thang", "S18", "Đặt lên bạt trải sàn – tránh rơi, hỏng"]); return x; }) }); };
TK.a3check = function (cause) { return T.seq({ title: "Lưu trình A3 – kiểm tra giắc, chạy lại quan sát bơm và mực nước", crit: ["S19"], hint: "Giắc bơm X25A, phao X15A cắm chắc, dây không đứt → bật nguồn chạy lại → bơm có chạy? mực nước có cao? (bơm chạy + nước cao → đường ống; bơm không chạy → kiểm tra phao, bơm, PCB).",
    scene: function (s, k, st) { var a = st.a3; if (k >= 2) { a.pumpRun = cause === "pipe"; a.level = cause === "pipe" ? .9 : (cause === "flt" ? .2 : .85); a.err = "A3"; a.reveal = cause === "pipe" && k >= 3; } sceneA3(s, st); },
    steps: [{ q: "Kiểm tra giắc trên PCB dàn lạnh:", ok: "Kiểm tra giắc X25A (bơm) và X15A (phao) cắm chắc, dây không đứt", bad: [["Kiểm tra giắc X20A (quạt) và X18A (cảm biến dàn)", "S19", "A3 liên quan bơm X25A và phao X15A"]] },
      { q: "Giắc bình thường. Bước tiếp:", ok: "Cắm lại, bật nguồn cho máy chạy lại để quan sát", bad: [["Thay ngay bơm nước cho chắc", "S19", "Phải kiểm tra theo lưu trình, không thay mò"]] },
      { q: "Quan sát (hình): bơm " + (cause === "pipe" ? "CÓ chạy" : "KHÔNG chạy") + ", mực nước trong máng " + (cause === "flt" ? "THẤP" : "CAO") + ". Hướng tiếp theo:",
        ok: cause === "pipe" ? "Bơm chạy mà nước vẫn cao → kiểm tra hệ thống đường ống nước ngưng" : "Bơm không chạy → kiểm tra công tắc phao, sau đó bơm và PCB",
        bad: [[cause === "pipe" ? "Bơm không chạy → thay PCB" : "Kiểm tra đường ống nước ngưng trước", "S19", cause === "pipe" ? "Bơm đang chạy – nghi đường ống" : "Bơm không chạy – kiểm tra phao, bơm, PCB"]] }] }); };
TK.a3meas = function (cause) { var steps;
  if (cause === "pipe") steps = [{ q: "Kiểm tra đường ống nước ngưng:", ok: "Kiểm tra độ cân bằng dàn lạnh, độ cao nâng ống ngay sau dàn lạnh, độ dốc ≥ 1/100, ống võng/tắc", after: function (st) { st.a3.reveal = 1; st.a3.meter = "Ống ngược dốc"; },
    bad: [["Đo điện áp X25A", "S20", "Bơm đang chạy bình thường – kiểm tra đường ống"]] },
    { q: "Xác nhận công tắc phao để chắc chắn:", ok: "Đo thông mạch công tắc phao bằng đồng hồ điện – thông mạch (bình thường)", after: function (st) { st.a3.meter = "Phao: 0,2 Ω"; }, bad: [["Bỏ qua, không cần đo", "S20", "Phiếu A3: phải xác nhận thông mạch công tắc phao (−3)"]] }];
  else steps = [{ q: "Kiểm tra công tắc phao:", ok: "Rút X15A, đo thông mạch công tắc phao bằng đồng hồ điện", after: function (st) { st.a3.meter = cause === "flt" ? "Phao: OL (hở)" : "Phao: 0,2 Ω"; st.a3.floatBad = cause === "flt"; },
      bad: [["Đo điện áp xoay chiều tại X15A", "S20", "Rút giắc, đo THÔNG MẠCH công tắc phao"]] }].concat(cause === "flt" ? [] : [
    { q: "Phao thông mạch. Kiểm tra bơm bằng chạy khẩn cấp:", ok: "Tắt nguồn → SS1 = EMG, DS1-1 = ON, DS1-2 = COOL → cấp nguồn (88)", after: function (st) { st.a3.emg = 1; }, bad: [["Cấp 220 V trực tiếp vào bơm để thử", "S20", "Dùng chạy khẩn cấp, đo điện áp tại X25A"]] },
    { q: "Đo điện áp tại chân X25A (model FCF – bơm 13 V DC):", ok: "Đo điện áp DC tại X25A", after: function (st) { st.a3.meter = cause === "pump" ? "X25A: 13,1 V DC" : "X25A: 0,0 V DC"; }, bad: [["Đo điện trở X25A khi đang có điện", "S20", "Đo điện áp (DC với FCF/FHA/FBA; AC 220 – 240 V với FFF)"]] }]);
  return T.seq({ title: "Đo kiểm: công tắc phao, điện áp X25A khi chạy khẩn cấp", crit: ["S20"], hint: "Phao: rút X15A đo thông mạch (hở → phao hỏng). Bơm: chạy khẩn cấp, đo X25A (FCF/FHA/FBA ≈ 13 V DC; FFF 220 – 240 V AC): có điện áp mà bơm không chạy → bơm hỏng; không có → PCB hỏng.",
    scene: function (s, k, st) { sceneA3(s, st); }, steps: steps }); };
TK.a3dev = function (cause) { var ok = A3C[cause].dev; var others = ["pump", "flt", "pcb", "pipe"].filter(function (x) { return x !== cause; });
  return T.seq({ title: "Báo giám khảo: thiết bị cần thay / hướng xử lý", crit: ["S21"], hint: "Phiếu A3: trả lời sai thiết bị cần thay bị trừ 10 điểm.",
    scene: function (s, k, st) { sceneA3(s, st); },
    steps: [{ q: "Kết luận nguyên nhân A3:", ok: ok, why: A3C[cause].n + ".", bad: others.map(function (o) { return [A3C[o].dev, "S21", "Sai thiết bị – kết quả đo cho thấy: " + A3C[cause].n]; }) }] }); };
TK.a3fix = function (cause) { var part = cause === "pump" ? "bơm nước xả" : cause === "flt" ? "công tắc phao" : cause === "pcb" ? "PCB dàn lạnh" : "đoạn ống nước ngưng";
  var L = [["TẮT nguồn cấp, kiểm tra lại không còn điện", "S22"], ["Rút giắc X15A, X18A, X20A, X25A; tháo hộp điều khiển đặt lên bạt", "S22", function (st) { st.a3.tarp.push("Hộp điều khiển"); }],
    ["Tháo nắp xả đáy cho nước ngưng chảy vào xô, rồi tháo máng nước", "S22", function (st) { st.a3.level = 0; st.a3.tarp.push("Máng nước"); }],
    ["Thay " + part + "; dây không quá căng, không chùng", "S23"], ["Cố định lại bằng dây rút; tách và cố định dây nguồn – dây điều khiển", "S23"],
    ["Lắp lại máng, hộp điện không siết quá lực; không làm rơi ốc vít, đồ nghề", "S23"]];
  if (cause === "pipe") L = [["TẮT nguồn cấp, kiểm tra lại không còn điện", "S22"], ["Tháo nắp xả đáy cho nước ngưng chảy vào xô", "S22", function (st) { st.a3.level = 0; }], ["Tháo hộp điều khiển đặt lên bạt khi cần thao tác bên trong", "S22", function (st) { st.a3.tarp.push("Hộp điều khiển"); }],
    ["Sửa lại đường ống: độ dốc 1/100, cùm đỡ 1 ~ 1,5 m, thông tắc", "S23", function (st) { st.a3.pipeBad = 0; }], ["Cố định dây bằng dây rút, dây không căng/chùng", "S23"], ["Lắp lại không siết quá lực; không làm rơi ốc vít, đồ nghề", "S23"]];
  return T.seq({ title: "Thay thế / sửa chữa – " + part, crit: ["S22", "S23"], hint: "Phiếu A3: không tắt nguồn −5; hộp điều khiển dựng đứng −5; không xả đáy trước khi tháo máng −5; dây căng/chùng −3; không dây rút −3; siết quá lực −5; rơi ốc −1/lần; rơi đồ nghề −5/lần; không cố định dây −3.",
    scene: function (s, k, st) { sceneA3(s, st); },
    steps: orderSteps(L, "S22").map(function (x, i) { if (i === 0) x.bad.push(["Thao tác luôn khi máy còn điện cho nhanh", "S22", "Phải tắt nguồn và kiểm tra lại trước khi thay thế"]);
      if (i === 2 && cause !== "pipe") x.bad.push(["Tháo máng ngay, nước tràn thì lau sau", "S22", "Xả đáy trước khi tháo máng – tràn nước bị trừ 5 điểm"]); if (i === 5) x.bad.push(["Siết thật mạnh các vít hộp điện cho chắc", "S23", "Không siết quá lực – hỏng tài sản khách hàng"]); return x; }) }); };
TK.a3final = function (cause) { return T.multi({ title: "Kiểm tra hoạt động và ngoại quan sau sửa chữa", crit: ["S24"], hint: "Chạy lại kiểm tra bơm – thoát nước, không còn A3; ngoại quan: logo DAIKIN đúng vị trí, đủ ốc vít đúng loại, bơm – phao canh đúng vị trí nguyên bản, lắp đủ tấm chắn trước dàn nóng.", q: "Chọn TẤT CẢ việc cần làm trước khi bàn giao:",
  after: function (sel, list, st) { st.a3.err = ""; st.a3.level = .1; st.a3.pumpRun = 1; st.a3.reveal = 0; st.a3.emg = 0; },
  makeChoices: function () { return [{ t: "Cấp nguồn, chạy lạnh – đổ nước vào máng kiểm tra bơm chạy, nước thoát, không còn A3", pick: true }, { t: "Mặt nạ lắp đúng, biểu tượng DAIKIN đúng vị trí ban đầu", pick: true },
    { t: "Không thiếu, không lắp sai loại ốc vít", pick: true }, { t: "Bơm nước xả và van phao canh đúng vị trí nguyên bản", pick: true }, { t: "Lắp lại đầy đủ tấm chắn trước dàn nóng (nếu đã tháo)", pick: true },
    { t: "Để SS1 ở EMG cho máy chạy liên tục", pick: false }, { t: "Bỏ bớt ốc vít khó lắp cho nhanh", pick: false }].map(function (c) { c.item = "S24"; c.why = (c.pick ? "Bỏ sót: " : "Chọn sai: ") + c.t; return c; }); } }); };

/* ===================== E. Sự cố E4 ===================== */
var E4C = { valve: { n: "Van chặn chưa mở", fix: "Mở hoàn toàn van chặn bằng lục giác" }, r3t: { n: "Cảm biến R3T giữa dàn lạnh hỏng (điện trở sai)", fix: "Thay cảm biến R3T" },
  dirty: { n: "Bay hơi không đủ: lưới lọc / dàn lạnh bẩn, quạt dàn lạnh yếu", fix: "Vệ sinh lưới lọc, dàn lạnh; sửa quạt dàn lạnh" }, eev: { n: "Nghẹt van tiết lưu điện tử (chênh nhiệt độ trước – sau van lớn)", fix: "Thay van tiết lưu, thổi nitơ, hút chân không, nạp ga định lượng" },
  kink: { n: "Ống đồng bị gập/tắc", fix: "Thay đoạn ống gập, hút chân không, nạp ga định lượng" }, gas: { n: "Thiếu ga do rò rỉ", fix: "Tìm điểm rò, sửa, hút chân không, nạp ga định lượng" },
  pcb: { n: "Áp suất thực bình thường – PCB dàn nóng báo sai", fix: "Thay PCB dàn nóng" } };
TK.e4 = function (cause) {
  var trueLow = cause !== "pcb" && cause !== "r3t", pe = trueLow ? (cause === "valve" ? .02 : rnd(.08, .2)) : rnd(.72, .85), temp = Math.round(rnd(24, 30)), rStd = 20 * Math.exp(3950 * (1 / (temp + 273.15) - 1 / 298.15)), rMeas = cause === "r3t" ? rStd * 3.2 : rStd * rnd(.97, 1.03);
  var s1 = [{ q: "Bước 1 – van chặn:", ok: "Kiểm tra van chặn lỏng và hơi đã mở hoàn toàn chưa", after: function (st) { st.e4.note = cause === "valve" ? "Van chặn lỏng đang ĐÓNG!" : "Hai van chặn đã mở hoàn toàn"; if (cause === "valve") st.e4.vLiq = false; },
      bad: [["Nạp thêm ga ngay vì áp suất thấp", "S25", "Bước 1 luôn là kiểm tra van chặn – không nạp ga mò"]] }];
  if (cause === "valve") return [T.seq({ title: "E4 – Bước 1: van chặn", crit: ["S25"], hint: "Van chặn chưa mở là nguyên nhân E4 thường gặp sau lắp đặt/sửa chữa.", scene: function (s, k, st) { sceneE4(s, st); },
    steps: s1.concat([{ q: "Van chặn lỏng đang đóng. Xử lý:", ok: E4C.valve.fix + ", chạy lại theo dõi áp suất", after: function (st) { st.e4.vLiq = true; st.e4.err = "OK"; st.e4.note = "Áp suất thấp trở lại bình thường – hết E4"; }, bad: [["Thay PCB dàn nóng", "S25", "Nguyên nhân là van chặn đóng"]] }]) })];
  var t1 = T.seq({ title: "E4 – Bước 1, 2: van chặn và cảm biến R3T (đang chạy lạnh)", crit: ["S25"], hint: "Chạy lạnh: kiểm tra R3T giữa dàn lạnh (sưởi: R5T giữa dàn nóng) – giắc cắm, rút giắc đo điện trở so bảng (25 °C ≈ 20 kΩ).",
    scene: function (s, k, st) { sceneE4(s, st); },
    steps: s1.concat([{ q: "Bước 2 – máy báo lỗi khi chạy LÀM LẠNH, kiểm tra cảm biến:", ok: "Cảm biến R3T giữa dàn lạnh: giắc cắm chắc, rút giắc đo điện trở", after: function (st) { st.e4.meter = fmt(rMeas, 1) + " kΩ @" + temp + "°C"; },
        bad: [["Cảm biến R5T giữa dàn nóng", "S25", "R5T kiểm tra khi lỗi ở chế độ SƯỞI; làm lạnh kiểm tra R3T"]] },
      { q: "R3T đo " + fmt(rMeas, 1) + " kΩ ở " + temp + " °C (bảng chuẩn ≈ " + fmt(rStd, 1) + " kΩ). Nhận định:", ok: cause === "r3t" ? "Sai lệch lớn – R3T hỏng, thay cảm biến R3T" : "Trong phạm vi – R3T bình thường, sang bước 3",
        after: function (st) { if (cause === "r3t") { st.e4.err = "OK"; st.e4.note = "Thay R3T – hết E4"; } }, bad: [[cause === "r3t" ? "R3T bình thường, sang bước 3" : "R3T hỏng, thay cảm biến", "S25", "So điện trở đo với bảng chuẩn (cho phép sai lệch nhỏ)"]] }]) });
  if (cause === "r3t") return [t1];
  var t2 = T.seq({ title: "E4 – Bước 3: áp suất thấp có thấp thật không?", crit: ["S26"], hint: "Đo bằng đồng hồ ga; đồng thời đo điện áp cảm biến áp suất thấp: P_L = 0,57·V_L − 0,28. Áp suất thật bình thường → thay PCB dàn nóng.",
    scene: function (s, k, st) { sceneE4(s, st); },
    steps: [{ q: "Kiểm tra áp suất thấp thực tế:", ok: "Kết nối đồng hồ ga đúng quy trình, cho máy chạy và đọc áp suất thấp", after: function (st) { st.e4.showP = 1; st.e4.pe = pe; }, bad: [["Tin số liệu PCB, không cần đồng hồ", "S26", "Phải xác nhận áp suất thật bằng đồng hồ ga"]] },
      { q: "Đồng hồ ga chỉ " + fmt(pe, 2) + " MPa khi chạy lạnh. Kết luận:", ok: trueLow ? "Áp suất thấp bất thường THẬT – kiểm tra mạch ga" : "Áp suất thật bình thường – cảm biến/PCB báo sai → đối chiếu cảm biến áp suất, thay PCB dàn nóng",
        after: function (st) { if (!trueLow) { st.e4.err = "OK"; st.e4.note = "Thay PCB dàn nóng – hết E4"; } }, bad: [[trueLow ? "Áp suất bình thường, thay PCB" : "Áp suất thấp thật, nạp thêm ga", "S26", "Áp suất làm lạnh bình thường 0,6 ~ 0,98 MPa; E4 khi < 0,12 MPa"]] }] });
  if (cause === "pcb") return [t1, t2];
  var obs = { dirty: ["Quạt dàn lạnh quay yếu, lưới lọc bám bụi dày", "Không có chênh lệch nhiệt độ bất thường trên đường ống, van"], eev: ["Quạt, lưới lọc bình thường; không quẩn gió", "Nhiệt độ trước van tiết lưu 38 °C, sau van −15 °C, van có tiếng rít"],
    kink: ["Quạt, lưới lọc bình thường; không quẩn gió", "Ống đồng ra dàn nóng bị gập, chênh nhiệt độ trước – sau chỗ gập lớn, bám tuyết"], gas: ["Quạt, lưới lọc bình thường; không quẩn gió", "Không có điểm nghẹt; ống lỏng ấm, ống hơi không lạnh; công tắc hạ áp bình thường; có vết dầu ở rắc co"] }[cause];
  var t3 = T.seq({ title: "E4 – Kiểm tra mạch ga 7 mục và kết luận", crit: ["S27"], hint: "1 quạt dàn lạnh – 2 lưới lọc, dàn bẩn – 3 quẩn gió – 4 ống gập, tắc – 5 chênh nhiệt độ trước/sau van tiết lưu – 6 chênh nhiệt độ trước/sau van chặn – 7 công tắc hạ áp S1PL (thông mạch).",
    scene: function (s, k, st) { if (k >= 1) { st.e4.reveal = 1; st.e4.dirty = cause === "dirty"; st.e4.eevBad = cause === "eev"; st.e4.kink = cause === "kink"; } if (k >= 2 && cause === "eev") st.e4.meter = "Trước 38°C / sau −15°C"; sceneE4(s, st); },
    steps: [{ q: "Bắt đầu kiểm tra mạch ga từ:", ok: "Trực quan: quạt dàn lạnh, lưới lọc, dàn trao đổi nhiệt, vị trí lắp đặt (quẩn gió)", bad: [["Cắt ống kiểm tra bên trong", "S27", "Kiểm tra từ trực quan, đo nhiệt độ – không cắt ống mò"]] },
      { q: "Kết quả trực quan: " + obs[0] + ". Tiếp theo:", ok: "Kiểm tra ống gập/tắc; đo chênh nhiệt độ trước – sau van tiết lưu, van chặn", bad: [["Kết luận ngay thiếu ga", "S27", "Phải kiểm tra đủ các mục"]] },
      { q: "Kết quả: " + obs[1] + ". Kết luận nguyên nhân:", ok: E4C[cause].n + " → " + E4C[cause].fix, why: "Đúng.",
        after: function (st) { st.e4.err = "OK"; st.e4.note = "Đã xử lý: " + E4C[cause].fix; },
        bad: ["dirty", "eev", "kink", "gas"].filter(function (x) { return x !== cause; }).map(function (o) { return [E4C[o].n + " → " + E4C[o].fix, "S27", "Không phù hợp kết quả kiểm tra – nguyên nhân: " + E4C[cause].n]; }) }] });
  return [t1, t2, t3]; };

/* ===================== F. Hoàn tất ===================== */
TK.finish = function () { var L = [["Tháo đồng hồ ga (nếu còn), lắp nắp, kiểm tra không rò ga", "S28"], ["Vệ sinh khu vực sạch hơn lúc đến; kiểm đồ nghề, sắp xếp vào thùng", "S28"], ["Trả cài đặt remote như ban đầu; reset mã lỗi", "S28"],
    ["Giải thích ngắn gọn, dễ hiểu trước máy về sự cố và việc đã làm", "S29"], ["Đề xuất phòng ngừa, vận hành cẩn trọng; hẹn ngày kiểm tra tiếp; báo cáo", "S29"]];
  return T.seq({ title: "Bước 8 – 9: Dọn dẹp và báo cáo khách hàng", crit: ["S28", "S29"], hint: "Đồng hồ ga – vệ sinh – đồ nghề – trả cài đặt, reset mã lỗi – giải thích – đề xuất, hẹn kiểm tra tiếp.",
    scene: board("Hoàn tất – báo cáo", L, { icon: "🧹", icon2: "🤝" }),
    steps: orderSteps(L, "S28").map(function (x, i) { if (i === 3) x.bad.push(["Chỉ nói «xong rồi» rồi ra về", "S29", "Giải thích sự cố và việc đã làm ngắn gọn, dễ hiểu"]); return x; }) }); };

/* ---------- Bài kiểm tra lý thuyết: 25 câu ngẫu nhiên từ ngân hàng ôn tập ---------- */
T.quiz = function (o) {
  return { title: o.title, hint: o.hint, brief: o.brief, crit: o.crit, run: function (panel, stage, done) {
    $("panelwrap").classList.add("wide"); $("stagewrap").style.display = "none";
    var box = E("div"); panel.appendChild(box); var sel = {}; window.__QS = o.qs;
    o.qs.forEach(function (q, i) { var d = E("div", { cls: "grp" }); d.appendChild(E("div", { cls: "gt" }, "Câu " + (i + 1) + " <small style='font-weight:400;color:#6b7782'>(Bài " + q.b + ")</small>"));
      d.appendChild(E("div", { cls: "q" }, q.q)); q.view = shuf(q.opts);
      q.view.forEach(function (t, j) { var l = E("label", { cls: "mc" }); var r = E("input", { type: "radio", name: "q" + i }); r.onchange = function () { sel[i] = j; }; l.appendChild(r); l.appendChild(E("span", null, " " + t)); d.appendChild(l); });
      q.el = d; box.appendChild(d); });
    var b = E("button", { cls: "btn pri" }, "Nộp phần trả lời"); panel.appendChild(b);
    b.onclick = function () { var miss = o.qs.filter(function (q, i) { return sel[i] === undefined; }).length;
      if (miss && !confirm("Còn " + miss + " câu chưa trả lời – vẫn nộp?")) return;
      o.qs.forEach(function (q, i) { var got = sel[i] !== undefined ? q.view[sel[i]] : null, ok = got === q.a;
        q.el.querySelectorAll("label").forEach(function (l, j) { l.querySelector("input").disabled = true; if (q.view[j] === q.a) l.classList.add("c"); else if (j === sel[i]) l.classList.add("x"); });
        if (!ok) SIM.fault(q.id, (got ? "Sai" : "Chưa trả lời") + " – đáp án đúng: " + q.a + (q.ex ? ". " + q.ex : ""));
        if (SIM.mode === "learn") q.el.appendChild(E("div", { cls: "hint" }, (ok ? "✔ " : "✗ ") + "Đáp án: " + q.a + (q.ex ? " – " + q.ex : ""))); });
      b.remove(); done(); };
  } };
};
function quizItems() { var all = []; Object.keys(window.BANK_SC).forEach(function (b) { window.BANK_SC[b].forEach(function (x) { all.push({ b: b, q: x[0], a: x[1], opts: [x[1]].concat(x[2]), ex: x[3] }); }); });
  var byB = {}; all.forEach(function (x) { (byB[x.b] = byB[x.b] || []).push(x); });
  var qs = []; Object.keys(byB).forEach(function (b) { qs = qs.concat(shuf(byB[b]).slice(0, b <= 7 ? 3 : 2)); });
  qs = shuf(qs).slice(0, 25); qs.forEach(function (q, i) { q.id = "Q" + (i + 1); }); return qs; }

/* ---------- Cấu hình bài ---------- */
var MODS = {};
function base(o) { return Object.assign({ a3: { tarp: [] }, e4: {} }, o || {}); }
MODS.sb = function () { return { title: "Mô phỏng – Chuẩn bị, kiểm tra sơ bộ, kiểm tra nguồn điện", sub: "Bài 1 · Sơ đồ chẩn đoán bước 1 – 3", items: items(rng(1, 5)), state: function () { return base(); },
  tasks: [TK.ppe(), TK.tools(), TK.confirm(), TK.prelim(), TK.power()] }; };
function cycleTasks(key, withStop) { var t = [TK.gaugeOn()]; if (withStop) t.push(TK.stopP()); t.push(TK.measure(), TK.calc(), TK.diag(), TK.gaugeOff());
  return t; }
function dynamicSteps(cfg, st) {
  cfg.tasks.forEach(function (t) { if (!t._o || !t._o._dyn) return; var r = st.rd, c = CASES[r.key];
    if (t.title.indexOf("Áp suất khi máy dừng") === 0) { var ps = psat(r.to, "dew"), hi = r.pstop - ps > .3;
      t._o.steps[0] = { q: "Ngoài trời " + fmt(r.to, 1) + " °C → áp suất bão hòa ≈ " + fmt(ps, 2) + " MPa. Đồng hồ khi dừng máy: " + fmt(r.pstop, 2) + " MPa. Nhận định:",
        ok: hi ? "Cao hơn áp suất bão hòa hơn 0,3 MPa – nghi có khí không ngưng trong mạch ga" : "Phù hợp áp suất bão hòa theo nhiệt độ ngoài trời – có môi chất, chưa thấy khí không ngưng",
        bad: [[hi ? "Bình thường, vì áp suất càng cao càng đủ ga" : "Bất thường – nghi có khí không ngưng", "S7", "So áp suất khi dừng với áp suất bão hòa ở nhiệt độ ngoài trời (chênh trong khoảng 0,3 MPa là bình thường)"]] }; }
    if (t.title.indexOf("Chẩn đoán tình trạng") === 0) {
      var tc = tsat(r.pc, "bub"), te = tsat(r.pe, "dew");
      t._o.steps[0] = { q: "Số liệu: P_c = " + fmt(r.pc, 2) + " MPa (T_c ≈ " + fmt(tc, 1) + " °C); P_e = " + fmt(r.pe, 2) + " MPa (T_e ≈ " + fmt(te, 1) + " °C); T_d = " + fmt(r.td, 1) + " °C; SH ≈ " + fmt(r.ts - te, 1) + " K; SC ≈ " + fmt(tc - r.tl, 1) + " K; dòng " + fmt(r.i / r.inom * 100, 0) + " % định mức; gió dàn lạnh Δt = " + fmt(r.ti - r.tio, 1) + " K; gió dàn nóng Δt = " + fmt(r.tdo - r.to, 1) + " K" + (st.stopHi ? "; áp suất dừng máy cao hơn bão hòa" : "") + ". Tình trạng máy:",
        ok: c.n, why: c.n + ".", bad: Object.keys(CASES).filter(function (k) { return k !== r.key; }).map(function (k) { return [CASES[k].n, "S10", "Không khớp số liệu – đúng là: " + c.n]; }) }; } }); }
MODS.ga = function () { var key = pick(Object.keys(CASES)); var rd = makeReading(key); var cfg = { title: "Mô phỏng – Đồng hồ ga, đo thông số, chẩn đoán chu trình lạnh", sub: "Bài 2 · Bước 4, 7, 8 · máy R410A ngẫu nhiên 1 trong 7 tình trạng", items: items(rng(6, 11)),
  state: function () { return base({ rd: rd, stopHi: rd.pstop - psat(rd.to, "dew") > .3 }); }, tasks: cycleTasks(key, true) }; dynamicSteps(cfg, { rd: rd, stopHi: rd.pstop - psat(rd.to, "dew") > .3 }); return cfg; };
MODS.rm = function () { var model = pick([71, 100, 125, 140]); return { title: "Mô phỏng – Remote, PCB dàn nóng, thu hồi ga, chạy khẩn cấp", sub: "Bài 3 · Bước 5 – 6 · BRC1C61 + dàn nóng RZR" + model, items: items(rng(12, 17)), state: function () { return base(); },
  tasks: [TK.custNote(), TK.codeView(pick(["E3", "U4", "A6", "C9", "F3"])), TK.sensor41(), TK.codes(), TK.pumpdown(model), TK.emergency(), TK.custBack()] }; };
MODS.a3 = function () { var cause = pick(Object.keys(A3C)); return { title: "Mô phỏng – Chẩn đoán và sửa chữa sự cố A3", sub: "Bài 4 · Theo Phiếu đánh giá thực hành sửa chữa – mã lỗi A3 · cassette FCF", items: items(rng(18, 24)), state: function () { return base({ a3: { tarp: [], err: "A3", level: .8, pipeBad: cause === "pipe" } }); },
  tasks: [TK.a3prep(), TK.a3check(cause), TK.a3meas(cause), TK.a3dev(cause), TK.a3fix(cause), TK.a3final(cause)] }; };
MODS.e4 = function () { var cause = pick(Object.keys(E4C)), crit = cause === "valve" || cause === "r3t" ? ["S25"] : cause === "pcb" ? ["S25", "S26"] : rng(25, 27);
  return { title: "Mô phỏng – Chẩn đoán sự cố E4 (áp suất thấp bất thường)", sub: "Bài 5 · Lưu trình 3 bước · máy SkyAir R410A chạy lạnh · nguyên nhân ngẫu nhiên", items: items(crit), state: function () { return base({ e4: { err: "E4" } }); }, tasks: TK.e4(cause) }; };
MODS.lt = function () { var qs = quizItems(); return { title: "Kiểm tra lý thuyết sửa chữa SA – 25 câu ngẫu nhiên", sub: "Bài 6 · Ngân hàng ôn tập 9 bài · 30 phút", items: qs.map(function (q, i) { return [q.id, "Câu " + (i + 1) + ": " + cut(q.q, 90), 4, "Kiểm tra lý thuyết (4 điểm/câu)"]; }),
  limit: 30, state: function () { return {}; }, tasks: [T.quiz({ title: "25 câu trắc nghiệm – chọn 1 đáp án đúng", crit: qs.map(function (q) { return q.id; }), qs: qs, hint: "Đọc kỹ từng câu; nộp phần trả lời trước khi hết giờ. Luyện tập: xem giải thích sau khi nộp." })] }; };
MODS.final = function () { var cause = pick(Object.keys(A3C)), key = Math.random() < .6 ? "bt" : pick(["thieu", "du", "ngung", "bayhoi"]), rd = makeReading(key);
  var crit = ["S1", "S2", "S3", "S4", "S5", "S18", "S19", "S20", "S21", "S22", "S23", "S24", "S6", "S8", "S9", "S10", "S11", "S12", "S28", "S29"];
  var cfg = { title: "THI TỔNG HỢP – Chẩn đoán toàn diện máy SkyAir (mã lỗi A3)", sub: "Sơ đồ 9 bước · sửa A3 + kiểm tra hoạt động dàn nóng · 60 phút · không gợi ý", mode: "exam", limit: 60, items: items(crit),
    state: function () { return base({ rd: rd, a3: { tarp: [], err: "A3", level: .8, pipeBad: cause === "pipe" } }); },
    tasks: [TK.ppe(), TK.tools(), TK.confirm(), TK.prelim(), TK.power(), TK.codeView("A3"), TK.a3prep(), TK.a3check(cause), TK.a3meas(cause), TK.a3dev(cause), TK.a3fix(cause), TK.a3final(cause),
      TK.gaugeOn(), TK.measure(), TK.calc(), TK.diag(), TK.gaugeOff(), TK.finish()] };
  dynamicSteps(cfg, { rd: rd }); return cfg; };
