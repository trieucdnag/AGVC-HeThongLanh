/* Định nghĩa các mô phỏng: dl (dàn lạnh), dn (dàn nóng), ong (ống – điện – nước xả), hck (hút chân không – vận hành), final (toàn quy trình) */
"use strict";
var R32 = window.LDRA_R32;
var D = {
  D1: ["Trang phục và bảo hộ (giày, găng tay, áo dài tay)", 1, "Công việc chung"], D2: ["Không đặt đồ nghề bên ngoài khu vực cho phép", 1, "Công việc chung"], D3: ["Không đặt đồ nghề lên thiết bị", 2, "Công việc chung"],
  D4: ["Không làm rơi đồ nghề", 3, "Công việc chung"], D5: ["Khu vực làm việc sạch sẽ (rác, băng keo…)", 2, "Công việc chung"], D6: ["Đồ nghề gọn gàng, không để lộn xộn", 2, "Công việc chung"],
  D7: ["Bảo vệ dàn lạnh (đặt trên thảm, mang găng tay)", 3, "Thao tác với dàn lạnh"], D8: ["Tấm treo: độ cao, khoảng cách tới tâm lỗ khoét đúng", 2, "Thao tác với dàn lạnh"], D9: ["Bắt tấm treo bằng vít, đủ 7 vít", 1, "Thao tác với dàn lạnh"],
  D10: ["Xác nhận độ cân bằng tấm treo", 1, "Thao tác với dàn lạnh"], D11: ["Xác nhận độ cân bằng dàn lạnh", 1, "Thao tác với dàn lạnh"], D12: ["Tháo đầu côn dàn lạnh bằng 2 cờ lê, đúng hướng", 2, "Thao tác với dàn lạnh"], D13: ["Bảo vệ đầu côn dàn lạnh bằng băng keo sau khi tháo", 3, "Thao tác với dàn lạnh"],
  D14: ["Vị trí dàn nóng: khoảng cách mặt hút – tường đủ và đều", 1, "Thao tác với dàn nóng"], D15: ["Tháo đầu côn dàn nóng bằng 2 cờ lê, đúng hướng", 2, "Thao tác với dàn nóng"], D16: ["Bảo vệ đầu côn dàn nóng bằng băng keo", 3, "Thao tác với dàn nóng"],
  D17: ["Cắt ống: số vòng quay 12 ~ 20", 1, "Đường ống môi chất lạnh"], D18: ["Bảo vệ đường ống: bịt đầu ống, không chạm đất", 3, "Đường ống môi chất lạnh"], D19: ["Loại bỏ hết ba via đúng quy trình, kiểm tra bằng tăm", 3, "Đường ống môi chất lạnh"],
  D20: ["Hướng đầu ống xuống dưới khi loại bỏ ba via", 3, "Đường ống môi chất lạnh"], D21: ["Chén loe đạt tiêu chuẩn", 3, "Đường ống môi chất lạnh"], D22: ["Bảo vệ chén loe bằng băng keo sau khi loe", 3, "Đường ống môi chất lạnh"],
  D23: ["Uốn ống từ từ, không móp bẹp", 2, "Đường ống môi chất lạnh"], D24: ["Ống lỏng và ống hơi không chéo nhau", 1, "Đường ống môi chất lạnh"],
  D25: ["Bảo ôn không bị rách", 1, "Hoàn thiện"], D26: ["Không hở bảo ôn tại dàn lạnh, dàn nóng", 1, "Hoàn thiện"], D27: ["Bảo ôn thi công sát mép bảo ôn nguyên bản dàn lạnh", 1, "Hoàn thiện"], D28: ["Quấn si đúng hướng (từ dưới lên)", 1, "Hoàn thiện"],
  D29: ["Bôi dầu lạnh đúng vị trí bề mặt loe", 2, "Kết nối"], D30: ["Sử dụng cờ lê lực đúng cách (đúng hướng, đủ lực)", 3, "Kết nối"],
  D31: ["Ống nước xả ở vị trí dưới cùng so với ống môi chất", 2, "Đường ống nước xả"], D32: ["Kết nối ống nước xả chặt bằng băng keo", 1, "Đường ống nước xả"], D33: ["Kiểm tra rò rỉ nước ngưng bằng bình xịt nước", 1, "Đường ống nước xả"],
  D34: ["Bấm đầu cos, kết nối không lỏng", 2, "Thi công điện"], D35: ["Không hở quá lớn khi tước vỏ và bấm cos", 1, "Thi công điện"], D36: ["Đấu đúng dây dẫn", 3, "Thi công điện"],
  D37: ["Kiểm tra vị trí «0», kết nối đúng dây gas", 1, "Kết nối đồng hồ gas"],
  D38: ["Hút chân không đúng thứ tự (bơm → van đồng hồ → van nạp)", 2, "Hút chân không"], D39: ["Mở van nạp đúng cách (thêm 90° sau khi chạm kim ty)", 1, "Hút chân không"], D40: ["Dừng bơm đúng cách (≥ 10 phút, đúng thứ tự)", 2, "Hút chân không"],
  D41: ["Duy trì chân không 5 phút (đánh dấu kim)", 2, "Hút chân không"], D42: ["Kim đồng hồ không dâng", 4, "Hút chân không"],
  D43: ["Thử xì lần 1: mở van đường đi (ống lỏng) trước", 1, "Kiểm tra rò rỉ môi chất"], D44: ["Áp suất thử xì 30 ~ 40 psi", 1, "Kiểm tra rò rỉ môi chất"], D45: ["Thử xì lần 1 đủ các vị trí", 3, "Kiểm tra rò rỉ môi chất"],
  D46: ["Không rò rỉ (lần 1)", 4, "Kiểm tra rò rỉ môi chất"], D47: ["Thử xì lần 2 đủ các vị trí", 3, "Kiểm tra rò rỉ môi chất"], D48: ["Không rò rỉ (lần 2)", 4, "Kiểm tra rò rỉ môi chất"], D49: ["Lắp nắp van, siết bằng 2 cờ lê", 1, "Kiểm tra rò rỉ môi chất"],
  D50: ["Bảng dữ liệu vận hành điền đầy đủ, đúng", 3, "Chạy thử và kiểm tra thông số"]
};
function items(list, extra) { var r = list.map(function (k) { return [k, k.replace("D", "") + ". " + D[k][0], D[k][1], D[k][2]]; }); return r.concat(extra || []); }

/* ---------------- Công việc dùng chung ---------------- */
var TK = {};
TK.prep = function () { return T.seq({ title: "Chuẩn bị – an toàn – bố trí đồ nghề", hint: "Trang phục bảo hộ, trải bạt, đặt dàn lạnh trên thảm, đồ nghề trong khay.", crit: ["D1", "D2", "D3", "D4", "D7"],
  scene: function (s, k) { stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f4f1ea" }, s); V("rect", { x: 60, y: 250, width: 520, height: 130, fill: k >= 2 ? "#5d8fc9" : "#c9bfae", opacity: .85 }, s); if (k >= 2) txt(s, 320, 370, "Bạt lót sàn 2 × 2 m", { anchor: "middle", fill: "#fff", fs: 12 });
    if (k >= 3) { V("rect", { x: 380, y: 270, width: 160, height: 50, rx: 6, fill: "#2f3b45" }, s); txt(s, 460, 300, "Khay đồ nghề", { anchor: "middle", fill: "#fff", fs: 12 }); }
    indoorUnit(s, 100, 275 + (k >= 3 ? 0 : -60), 220, 60, { label: k >= 3 ? "Dàn lạnh (trên thảm)" : "Dàn lạnh (trong thùng)" });
    txt(s, 320, 60, ["Bắt đầu ca làm việc", "Đã mặc đồ bảo hộ", "Đã trải bạt bảo vệ khu vực", "Đồ nghề, dàn lạnh đã bố trí đúng", "Sẵn sàng thi công"][Math.min(4, k)], { anchor: "middle", fs: 18, fw: "bold", fill: "#0a4f8c" });
    if (k >= 1) txt(s, 320, 90, "👷 Giày bảo hộ · găng tay · áo dài tay · kính", { anchor: "middle", fs: 14 }); },
  steps: [
    { q: "Trước khi thi công, người thợ cần:", ok: "Mang giày bảo hộ, găng tay, áo dài tay", why: "Trang phục bảo hộ đúng quy định.", bad: [["Mặc áo thun ngắn tay, đi dép cho thoải mái", "D1", "Thiếu trang phục bảo hộ: giày, găng tay, áo dài tay"]] },
    { q: "Tại vị trí lắp đặt trong nhà khách hàng:", ok: "Trải bạt lót sàn, che phủ đồ đạc khu vực thi công", why: "Bảo vệ vị trí lắp đặt – bước (1) của quy trình.", bad: [["Bắt đầu khoan ngay để tiết kiệm thời gian", "D5", "Không bảo vệ vị trí lắp đặt – bụi, rác bám đồ đạc khách hàng"]] },
    { q: "Bố trí dàn lạnh và đồ nghề:", ok: "Đặt dàn lạnh nằm trên thảm, đồ nghề trong khay trên bạt", why: "Bảo vệ dàn lạnh, đồ nghề trong khu vực cho phép.", bad: [["Đặt dụng cụ lên nóc dàn nóng/dàn lạnh cho tiện lấy", "D3", "Đặt đồ nghề lên thiết bị – trầy xước, móp vỏ máy"], ["Để đồ nghề ngoài hành lang, lối đi chung", "D2", "Đặt đồ nghề bên ngoài khu vực cho phép"], ["Dựng dàn lạnh trực tiếp trên nền gạch, tay trần", "D7", "Dàn lạnh không đặt lên thảm, không mang găng tay"]] },
    { q: "Khi leo thang thao tác trên cao:", ok: "Mang dụng cụ trong túi đeo, đưa từng món, giữ 3 điểm tựa", why: "Tránh rơi đồ nghề – nguy hiểm, trừ điểm nặng.", bad: [["Cầm nhiều dụng cụ trên tay leo thang một lần", "D4", "Nguy cơ rơi đồ nghề (rơi 2 lần trở lên bị trừ 3 điểm)"]] }] }); };
TK.placeIndoor = function () { return T.param({ title: "Chọn vị trí dàn lạnh trên tường", hint: "Cách trần ≥ 30 mm (không quá thấp, ≤ 200 mm), cách tường bên ≥ 50 mm, cách tivi > 1 m, xa đèn huỳnh quang, đáy máy ≥ 1,8 m.", crit: ["D8"],
  fields: [{ k: "g", label: "Khoảng cách từ đỉnh dàn lạnh tới trần", min: 0, max: 400, step: 5, val: 300, unit: "mm" }, { k: "x", label: "Khoảng cách từ cạnh trái dàn lạnh tới tường trái", min: 0, max: 3230, step: 10, val: 900, unit: "mm" }],
  scene: sceneRoom,
  check: function (v, st) { var e = [];
    if (v.g < 30) e.push(["D8", "Dàn lạnh cách trần " + v.g + " mm < 30 mm – không đủ không gian gió hồi, không tháo được dàn lạnh"]);
    if (v.g > 200) e.push(["D8", "Dàn lạnh lắp quá thấp (" + v.g + " mm từ trần) – gió lạnh không phân bố đều phòng"]);
    if (v.x < 50 || 4000 - v.x - 770 < 50) e.push(["D8", "Khoảng cách tới tường bên < 50 mm"]);
    if (v._dTV < 1000) e.push(["D8", "Dàn lạnh cách tivi " + fmt(v._dTV / 1000, 2) + " m – phải > 1 m"]);
    if (v._dLamp < 500) e.push(["D8", "Dàn lạnh đặt sát đèn huỳnh quang – ảnh hưởng nhận tín hiệu remote"]);
    st.posIndoor = v; return e; }, okmsg: "Vị trí dàn lạnh đạt yêu cầu." }); };
TK.plate = function () { return T.param({ title: "Gắn tấm treo – bắt vít – cân bằng", hint: "Dùng vít đi kèm sản phẩm, bắt đủ 7 vít; chỉnh nghiêng về 0 (bọt nước giữa 2 vạch) rồi mới siết chặt.", crit: ["D9", "D10"],
  fields: function () { return [{ k: "tilt", label: "Chỉnh độ nghiêng tấm treo", min: -3, max: 3, step: .1, val: Math.round(rnd(1.2, 2.6) * 10) / 10 * (Math.random() < .5 ? -1 : 1), unit: "°", dp: 1 },
    { k: "screws", label: "Số vít bắt tấm treo", type: "select", val: "4", opts: [["4", "4 vít (4 góc)"], ["5", "5 vít"], ["7", "7 vít (khuyến cáo)"]] }, { k: "kind", label: "Loại vít", type: "select", val: "", opts: [["", "— chọn —"], ["kit", "Vít đi kèm sản phẩm + tắc kê"], ["any", "Đinh thép / vít bất kỳ có sẵn"]] }]; },
  scene: scenePlate,
  check: function (v, st) { var e = []; if (Math.abs(v.tilt) > .2) e.push(["D10", "Tấm treo còn nghiêng " + fmt(v.tilt, 1) + "° – chưa xác nhận cân bằng bằng ni-vô"]); if (v.screws !== "7") e.push(["D9", "Chỉ bắt " + v.screws + " vít – phải bắt đủ 7 vít"]); if (v.kind !== "kit") e.push(["D9", "Phải dùng vít đi kèm sản phẩm (bắt bằng vít, không dùng đinh)"]); st.screws = parseInt(v.screws, 10); return e; },
  okmsg: "Tấm treo chắc chắn, cân bằng." }); };
TK.drill = function (extraItem) { return T.param({ title: "Khoan lỗ xuyên tường", hint: "Dò dây điện, ống nước trong tường trước; mũi khoét ϕ65, dốc xuống ra ngoài; lắp ống lót, nắp che, bít kín khe hở.", crit: [extraItem || "D8"],
  fields: [{ k: "scan", label: "Trước khi khoan", type: "select", val: "", opts: [["", "— chọn —"], ["yes", "Dò dây điện, ống nước, kiểm tra phía ngoài tường"], ["no", "Khoan luôn theo dấu tấm treo"]] },
    { k: "d", label: "Đường kính mũi khoét", type: "select", val: "50", opts: [["50", "ϕ50 mm"], ["65", "ϕ65 mm"], ["80", "ϕ80 mm"]] },
    { k: "dir", label: "Độ dốc lỗ", type: "select", val: "flat", opts: [["in", "Dốc xuống vào trong phòng"], ["flat", "Nằm ngang"], ["out", "Dốc xuống ra phía ngoài"]] },
    { k: "sleeve", label: "Ống lót / nắp che", type: "select", val: "", opts: [["", "— chọn —"], ["yes", "Lắp ống lót, nắp che, bít kín khe hở"], ["no", "Không cần"]] }],
  scene: sceneDrill,
  check: function (v) { var it = extraItem || "D8", e = []; if (v.scan !== "yes") e.push([it, "Không dò dây điện, ống nước trong tường trước khi khoan – nguy cơ khoan trúng"]); if (v.d !== "65") e.push([it, "Lỗ xuyên tường FTKC25 phải là ϕ65 mm"]); if (v.dir !== "out") e.push([it, "Lỗ phải dốc xuống ra phía ngoài để nước không chảy ngược vào phòng"]); if (v.sleeve !== "yes") e.push([it, "Phải lắp ống lót, nắp che lỗ và bít kín khe hở"]); return e; } }); };
TK.drain = function () { return T.seq({ title: "Đổi vị trí ống xả (đi ống bên trái)", hint: "Tháo vít – kéo ống xả – kéo nút xả – cắm nút xả bằng lục giác 4 mm (không bôi dầu) – lắp ống xả, siết vít.", crit: ["X_drain"],
  scene: function (s, k) { stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f4f7f9" }, s); txt(s, 320, 30, "Mặt dưới dàn lạnh (nhìn từ phía sau)", { anchor: "middle", fs: 13, fw: "bold" });
    V("rect", { x: 80, y: 120, width: 480, height: 130, rx: 20, fill: C.unit, stroke: C.unitL, "stroke-width": 2 }, s);
    var hoseLeft = k >= 4, capRight = k >= 3; V("rect", { x: hoseLeft ? 60 : 540, y: 200, width: 40, height: 18, fill: k === 1 || k === 2 ? "#ddd" : "#90a4ae" }, s);
    if (!(k === 1 || k === 2)) V("path", { d: hoseLeft ? "M60,209 C10,220 20,330 60,380" : "M580,209 C630,220 620,330 580,380", stroke: "#90a4ae", "stroke-width": 12, fill: "none" }, s);
    V("circle", { cx: capRight ? 560 : 80, cy: 209, r: 10, fill: k >= 2 && !capRight ? "#fff" : "#37474f" }, s);
    txt(s, 320, 300, ["Ống xả đang ở bên phải (xuất xưởng)", "Đã tháo vít, kéo ống xả ra", "Đã kéo nút xả bên trái ra", "Nút xả đã cắm sang bên phải", "Ống xả đã lắp bên trái, siết vít"][Math.min(4, k)], { anchor: "middle", fs: 14 }); },
  steps: [{ ok: "Tháo vít giữ, kéo ống xả ra khỏi dàn lạnh", bad: [["Cắt ống xả cũ, nối ống mới bằng băng keo", "X_drain", "Không cắt ống xả – phải tháo vít, kéo ống xả ra"]] },
    { ok: "Kéo nút xả (nắp) ở phía bên kia ra", bad: [["Đục thủng nút xả để lắp ống", "X_drain", "Phải kéo nút xả ra rồi đổi vị trí"]] },
    { ok: "Cắm nút xả vào vị trí cũ của ống xả bằng lục giác 4 mm, không bôi chất nhờn", bad: [["Bôi dầu nhờn vào nút xả cho dễ cắm", "X_drain", "Không bôi chất nhờn – có thể gây rò rỉ nước"]] },
    { ok: "Lắp ống xả vào vị trí mới cẩn thận, siết vít, không để khe hở", bad: [["Cắm ống xả hờ, không siết vít", "X_drain", "Ống xả phải lắp sát, siết vít – tránh tuột, rò nước"]] }] }); };
TK.flareOff = function (unit) { var a = unit === "DL" ? ["D12", "D13"] : ["D15", "D16"]; return T.seq({ title: "Tháo đầu côn " + (unit === "DL" ? "dàn lạnh" : "dàn nóng"), hint: "Dùng 2 cờ lê (1 giữ thân rắc co, 1 tháo đai ốc) đúng chiều; bịt băng keo đầu côn ngay.", crit: a,
  scene: function (s, k) { stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f4f7f9" }, s); V("rect", { x: 100, y: 190, width: 240, height: 30, fill: "url(#cug2)", stroke: C.cuD }, s); var lg = V("linearGradient", { id: "cug2", x1: 0, y1: 0, x2: 0, y2: 1 }, s.querySelector("defs")); V("stop", { offset: 0, "stop-color": "#e7a06a" }, lg); V("stop", { offset: 1, "stop-color": "#8f4a1e" }, lg);
    V("polygon", { points: "330,180 370,180 380,205 370,230 330,230 320,205", fill: "#d9b44a", stroke: "#8a6d12" }, s); if (k < 1) V("rect", { x: 370, y: 190, width: 60, height: 30, fill: "#c9cfd4", stroke: "#777" }, s);
    if (k >= 2) V("rect", { x: 370, y: 186, width: 22, height: 38, rx: 4, fill: "#e8e0a0", stroke: "#a49b4e" }, s);
    txt(s, 320, 120, ["Đầu côn còn lắp nắp – rắc co xuất xưởng", "Đã tháo đai ốc / nắp bằng 2 cờ lê", "Đầu côn đã được bịt băng keo"][Math.min(2, k)], { anchor: "middle", fs: 15, fw: "bold" });
    txt(s, 320, 300, unit === "DL" ? "Ống nhánh dàn lạnh (ϕ6,4 và ϕ9,5)" : "Van 2 ngả / van 3 ngả dàn nóng", { anchor: "middle", fs: 12 }); },
  steps: [{ q: "Tháo đai ốc (nắp chụp) đầu côn:", ok: "Dùng 2 cờ lê: 1 giữ thân rắc co, 1 tháo đai ốc ngược chiều kim đồng hồ", why: "Không làm xoắn ống / van.", bad: [["Dùng 1 mỏ lết vặn mạnh đai ốc", a[0], "Không dùng 2 cờ lê khi tháo – ống bị xoắn, van bị lệch"], ["Dùng 2 cờ lê nhưng vặn cùng chiều siết", a[0], "Sai hướng cờ lê"]] },
    { q: "Sau khi tháo đầu côn:", ok: "Bịt kín đầu côn bằng băng keo ngay", why: "Nguyên tắc Sạch – Khô.", bad: [["Để hở, chờ loe ống xong mới bịt", a[1], "Không bảo vệ đầu côn bằng băng keo sau khi tháo – bụi, ẩm lọt vào"]] }] }); };
TK.hang = function () { return T.param({ title: "Luồn ống – treo dàn lạnh – cân bằng", hint: "Ống xả dưới cùng; móc dàn lạnh theo dấu △; kê cuộn si tạo khoảng trống để kết nối; dàn lạnh phải cân bằng.", crit: ["D11"],
  fields: function () { return [{ k: "tilt", label: "Chỉnh cân bằng dàn lạnh", min: -3, max: 3, step: .1, val: Math.round(rnd(.8, 2) * 10) / 10 * (Math.random() < .5 ? -1 : 1), unit: "°", dp: 1 },
    { k: "hook", label: "Móc dàn lạnh lên tấm treo", type: "select", val: "", opts: [["", "— chọn —"], ["tri", "Theo dấu tam giác △, móc chắc các móc trên"], ["any", "Đẩy đại vào tấm treo"]] }]; },
  scene: function (s, v) { stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: C.wall }, s); indoorUnit(s, 140, 120, 360, 110, { rot: v.tilt * 3, label: "Dàn lạnh FTKC25" });
    V("rect", { x: 260, y: 80, width: 120, height: 20, rx: 5, fill: "#ffd84d", stroke: "#a88a00", transform: "rotate(" + v.tilt * 3 + ",320,175)" }, s); V("ellipse", { cx: 320 + Math.max(-15, Math.min(15, v.tilt * 8)), cy: 90, rx: 6, ry: 5, fill: "#fff", stroke: "#4d6a12" }, s);
    txt(s, 320, 300, "Độ nghiêng: " + fmt(v.tilt, 1) + "°", { anchor: "middle", fs: 15, fw: "bold", fill: Math.abs(v.tilt) <= .2 ? C.ok : "#6b4b00" });
    txt(s, 320, 330, "Máng xả dưới nằm ngang – nghiêng sẽ thoát nước kém, tràn máng", { anchor: "middle", fs: 12 }); },
  check: function (v) { var e = []; if (Math.abs(v.tilt) > .2) e.push(["D11", "Dàn lạnh còn nghiêng " + fmt(v.tilt, 1) + "° – chưa xác nhận cân bằng"]); if (v.hook !== "tri") e.push(["D11", "Phải móc dàn lạnh theo dấu △ vào các móc trên tấm treo"]); return e; } }); };
/* Dàn nóng */
TK.siteOutdoor = function () { return T.multi({ title: "Chọn vị trí đặt dàn nóng", hint: "Chọn TẤT CẢ các vị trí đạt yêu cầu.", crit: ["D14"], q: "Vị trí nào đạt yêu cầu lắp đặt dàn nóng?",
  scene: function (s, list, sel) { stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#eef3f6" }, s);
    var P = [[20, 15], [225, 15], [430, 15], [120, 215], [330, 215]];
    list.forEach(function (c, i) { var x = P[i][0], y = P[i][1], g = V("g", { transform: "translate(" + x + "," + y + ")" }, s);
      V("rect", { x: 0, y: 0, width: 190, height: 185, rx: 10, fill: sel[i] ? "#fff3e0" : "#fff", stroke: sel[i] ? "#e8a400" : "#c5ced6", "stroke-width": sel[i] ? 3 : 1 }, g);
      txt(g, 12, 24, String.fromCharCode(65 + i), { fs: 20, fw: "bold", fill: "#0a4f8c" });
      if (i === 0) { V("rect", { x: 20, y: 140, width: 150, height: 8, fill: "#9e9e9e" }, g); for (var k = 0; k < 7; k++) V("line", { x1: 25 + k * 22, y1: 100, x2: 25 + k * 22, y2: 140, stroke: "#9e9e9e", "stroke-width": 3 }, g); V("line", { x1: 20, y1: 100, x2: 170, y2: 100, stroke: "#9e9e9e", "stroke-width": 3 }, g); outdoorUnit(g, 55, 60, 80, 60, { label: false }); }
      if (i === 1) { V("rect", { x: 30, y: 40, width: 130, height: 120, fill: "#8d6e63", stroke: "#4e342e", "stroke-width": 3 }, g); outdoorUnit(g, 55, 80, 80, 60, { label: false }); V("rect", { x: 30, y: 40, width: 130, height: 120, fill: "rgba(80,50,30,.55)" }, g); V("rect", { x: 80, y: 46, width: 30, height: 8, fill: "#fff" }, g); }
      if (i === 2) { V("rect", { x: 110, y: 40, width: 60, height: 80, fill: "#bbdefb", stroke: "#546e7a", "stroke-width": 3 }, g); txt(g, 140, 135, "Phòng ngủ", { anchor: "middle", fs: 10 }); outdoorUnit(g, 15, 70, 70, 55, { label: false }); V("path", { d: "M85,95 L108,85", stroke: "#e3542f", "stroke-width": 3, "marker-end": "url(#ar)" }, g); }
      if (i === 3) { V("path", { d: "M10,160 L180,120 L180,175 L10,175 z", fill: "#90a4ae" }, g); outdoorUnit(g, 60, 75, 75, 55, { label: false, rot: -12 }); V("rect", { x: 62, y: 132, width: 16, height: 10, fill: "#b5532f" }, g); V("rect", { x: 112, y: 122, width: 16, height: 10, fill: "#b5532f" }, g); }
      if (i === 4) { V("rect", { x: 10, y: 140, width: 170, height: 30, fill: "#bdbdbd" }, g); V("rect", { x: 45, y: 128, width: 100, height: 12, fill: "#9e9e9e" }, g); outdoorUnit(g, 55, 68, 80, 60, { label: false }); txt(g, 150, 50, "☀", { fs: 22, fill: "#f9a825" }); }
    }); },
  choices: [{ t: "A. Ban công thoáng, giá đỡ chắc chắn, phía trước là lan can cao 1 m, có không gian bảo trì", pick: true, item: "D14", why: "Bỏ sót vị trí A – vị trí đạt yêu cầu" },
    { t: "B. Trong hộc kỹ thuật kín, chỉ có 1 khe gió nhỏ", pick: false, item: "D14", why: "B không đạt: không đủ không gian giải nhiệt, gió nóng quẩn lại" },
    { t: "C. Sát cửa sổ phòng ngủ nhà hàng xóm, thổi gió nóng thẳng vào", pick: false, item: "D14", why: "C không đạt: ảnh hưởng hàng xóm (gió nóng, tiếng ồn)" },
    { t: "D. Trên mái tôn, kê gạch, không có giá đỡ", pick: false, item: "D14", why: "D không đạt: không vững chắc, không cố định được chân" },
    { t: "E. Sân thượng thoáng, bệ bê tông chắc chắn, cách xa nguồn nhiệt, chiều dài ống 7 m", pick: true, item: "D14", why: "Bỏ sót vị trí E – vị trí đạt yêu cầu" }] }); };
TK.placeOutdoor = function () { return T.param({ title: "Đặt và cố định dàn nóng", hint: "Mặt hút cách tường ≥ 250 mm và đều nhau; tường chắn mặt thổi ≤ 1 200 mm; cân bằng; bắt bu lông 4 chân.", crit: ["D14"],
  fields: [{ k: "back", label: "Khoảng cách mặt hút (phía sau) tới tường", min: 50, max: 600, step: 10, val: 100, unit: "mm" }, { k: "side", label: "Khoảng cách cạnh trái tới tường bên", min: 50, max: 600, step: 10, val: 150, unit: "mm" },
    { k: "front", label: "Chiều cao tường chắn phía trước", type: "select", val: "1500", opts: [["800", "800 mm"], ["1200", "1 200 mm"], ["1500", "1 500 mm"], ["2000", "2 000 mm"]] },
    { k: "level", label: "Cân bằng dàn nóng", type: "select", val: "", opts: [["", "— chọn —"], ["yes", "Kiểm tra bằng ni-vô, cân bằng"], ["no", "Đặt theo mặt giá đỡ, không kiểm tra"]] },
    { k: "fix", label: "Cố định chân", type: "select", val: "", opts: [["", "— chọn —"], ["bolt", "Đệm cao su + bắt bu lông 4 chân"], ["brick", "Kê gạch, buộc dây điện giữ"], ["none", "Đặt tự do (nặng nên không cần)"]] }],
  scene: sceneOutdoor,
  check: function (v) { var e = []; if (v.back < 250) e.push(["D14", "Mặt hút cách tường " + v.back + " mm < 250 mm (bảng chấm Daikin: < 160 mm hoặc không đều là không đạt)"]); if (v.side < 250) e.push(["D14", "Cạnh bên cách tường " + v.side + " mm < 250 mm"]);
    if (+v.front > 1200) e.push(["D14", "Tường chắn phía trước cao " + v.front + " mm > 1 200 mm – gió nóng quẩn lại"]); if (v.level !== "yes") e.push(["D14", "Chưa kiểm tra cân bằng dàn nóng"]); if (v.fix !== "bolt") e.push(["D14", "Dàn nóng phải cố định bằng bu lông 4 chân (không kê gạch, buộc dây)"]); return e; } }); };
TK.measureLen = function () { return T.param({ title: "Đo đường ống – cắt ống", hint: "Đo từ vị trí ống trên tấm treo tới dàn nóng, cắt dài hơn khoảng 10 cm (ống hơi nối miệng thấp hơn ở dàn nóng).", crit: ["X_len"],
  fields: [{ k: "cut", label: "Chiều dài ống cắt (đo được 3,20 m)", type: "select", val: "", opts: [["", "— chọn —"], ["3.0", "3,00 m"], ["3.2", "3,20 m"], ["3.3", "3,30 m"], ["3.8", "3,80 m"]] }],
  scene: function (s, v) { stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f4f7f9" }, s); indoorUnit(s, 40, 60, 200, 60); outdoorUnit(s, 460, 250, 150, 110); V("path", { d: "M60,125 L60,200 L430,200 L430,300 L460,300", stroke: C.cu, "stroke-width": 5, fill: "none" }, s); dim(s, 60, 230, 430, 230, "Đo được 3,20 m", C.ac, 0); if (v.cut) txt(s, 320, 390, "Cắt ống " + v.cut.replace(".", ",") + " m", { anchor: "middle", fs: 15, fw: "bold" }); },
  check: function (v) { return v.cut === "3.3" ? [] : [["X_len", "Cắt ống dài hơn chiều dài đo khoảng 10 cm (3,30 m) để đủ loe và nắn ống"]]; } }); };
/* Ống – loe – kết nối */
TK.cut = function () { return T.cut({ title: "Cắt ống đồng ϕ9,5", hint: "Siết lưỡi dao nhẹ ¼ vòng rồi xoay dao 2 – 3 vòng, lặp lại; tổng 12 – 20 vòng. Siết mạnh làm móp ống.", crit: ["D17"], item: "D17" }); };
TK.deburr = function () { return T.seq({ title: "Loại bỏ ba via – vệ sinh – bảo vệ đầu ống", hint: "Đầu ống luôn hướng xuống; vét – giũa – vét + giũa lần 2 – kiểm tra tăm – lau sạch; bịt đầu ống khi chưa thao tác tiếp.", crit: ["D18", "D19", "D20"],
  scene: function (s, k) { stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f4f7f9" }, s);
    var lg = V("linearGradient", { id: "cug3", x1: 0, y1: 0, x2: 1, y2: 0 }, s.querySelector("defs")); V("stop", { offset: 0, "stop-color": "#8f4a1e" }, lg); V("stop", { offset: .5, "stop-color": "#e7a06a" }, lg); V("stop", { offset: 1, "stop-color": "#8f4a1e" }, lg);
    var down = k >= 1, g = V("g", { transform: down ? "" : "rotate(180,200,180)" }, s);
    V("rect", { x: 180, y: 60, width: 40, height: 190, fill: "url(#cug3)", stroke: C.cuD }, g); V("ellipse", { cx: 200, cy: 250, rx: 20, ry: 6, fill: "#5a3018" }, g);
    if (k < 4) for (var i = 0; i < 7; i++) V("path", { d: "M" + (182 + i * 6) + ",250 l3," + (5 + (i % 3) * 2) + " l3,-" + (5 + (i % 3) * 2), stroke: "#4e2a10", fill: "none", "stroke-width": 1.5 }, g);
    if (k >= 7) V("rect", { x: 176, y: 238, width: 48, height: 22, rx: 3, fill: "#e8e0a0", stroke: "#a49b4e" }, g);
    if (k === 2 || k === 4) { V("path", { d: "M200,262 l-14,40 h28 z", fill: "#90a4ae", stroke: "#455a64" }, s); V("rect", { x: 192, y: 302, width: 16, height: 50, rx: 4, fill: "#e65100" }, s); }
    if (k === 3 || k === 4) { V("rect", { x: 130, y: 256, width: 140, height: 10, fill: "#78909c", stroke: "#37474f" }, s); V("rect", { x: 270, y: 255, width: 50, height: 12, rx: 4, fill: "#5d4037" }, s); }
    if (k === 5) V("line", { x1: 200, y1: 262, x2: 260, y2: 340, stroke: "#d7b98e", "stroke-width": 4 }, s);
    if (k === 6) V("path", { d: "M170,262 q30,30 60,0 q-10,40 -30,50 q-20,-10 -30,-50", fill: "#fafafa", stroke: "#bbb" }, s);
    if (down && k < 7) for (var j = 0; j < 5; j++) V("circle", { cx: 190 + j * 5, cy: 300 + j * 9 + (k * 3 % 7), r: 1.6, fill: "#b8860b" }, s);
    txt(s, 430, 120, ["Ống vừa cắt – còn gờ, ba via", "Đầu ống đã hướng xuống", "Đã vét mặt trong (lần 1)", "Đã giũa mặt đầu (lần 1)", "Đã vét + giũa lần 2, lực nhẹ", "Kiểm tra tăm: trượt trơn – đạt", "Đã lau sạch mặt trong", "Đã bịt đầu ống bằng băng keo"][Math.min(7, k)], { anchor: "middle", fs: 16, fw: "bold", fill: "#0a4f8c" });
    if (down) txt(s, 430, 150, "Đầu ống hướng xuống – mạt đồng rơi ra ngoài", { anchor: "middle", fs: 12, fill: C.ok }); },
  steps: [{ q: "Tư thế ống khi vét, giũa:", ok: "Hướng đầu ống xuống dưới", bad: [["Hướng đầu ống lên trên để dễ nhìn", "D20", "Không hướng đầu ống xuống khi loại bỏ ba via – mạt đồng rơi vào ống"], ["Để ống nằm ngang trên nền", "D18", "Đầu ống chạm đất, không bảo vệ"]] },
    { ok: "Dùng dao vét loại bỏ ba via mặt trong (lần 1)", bad: [["Dùng giũa thô giũa cả mặt trong", "D19", "Mặt trong dùng dao vét, mặt đầu dùng giũa"]] },
    { ok: "Dùng giũa làm phẳng mặt đầu (lần 1)", bad: [["Bỏ qua bước giũa vì mặt cắt đã phẳng", "D19", "Không loại bỏ hết ba via đúng quy trình"]] },
    { ok: "Vét và giũa lần 2 với lực nhẹ", bad: [["Vét thật mạnh nhiều lần cho chắc", "D19", "Vét quá mức làm mỏng thành ống, chén loe dễ nứt"]] },
    { ok: "Kiểm tra mặt cắt bằng tăm", bad: [["Sờ bằng ngón tay là đủ", "D19", "Không dùng tăm kiểm tra ba via"]] },
    { ok: "Lau sạch mạt đồng bằng vải cotton không xơ, đầu ống hướng xuống", bad: [["Thổi bằng miệng cho sạch mạt đồng", "D18", "Thổi bằng miệng đưa hơi ẩm vào ống"]] },
    { ok: "Bịt đầu ống bằng băng keo khi chưa loe ngay", bad: [["Để ống trên nền, không bịt", "D18", "Không bịt đầu ống, đầu ống chạm đất"]] }] }); };
TK.flare = function (penal) { return T.param({ title: "Luồn đai ốc – loe ống ϕ9,5", hint: "Luồn đai ốc trước! Ống nhô A = 0 – 0,5 mm; quay tới tiếng «tách» rồi vặn thêm 2 vòng. Chén loe chuẩn 12,8 – 13,2 mm.", crit: ["D21"],
  fields: [{ k: "nut", label: "Đai ốc loe", type: "select", val: "", opts: [["", "— chọn —"], ["before", "Đã luồn đai ốc vào ống trước khi loe"], ["after", "Loe trước, luồn đai ốc sau"]] },
    { k: "A", label: "Khoảng nhô A của ống trên bàn loe", min: 0, max: 2, step: .1, val: 1.2, unit: "mm", dp: 1 }, { k: "turns", label: "Số vòng vặn thêm sau tiếng «tách»", min: 0, max: 4, step: 1, val: 0, unit: "vòng" }],
  scene: sceneFlare,
  check: function (v, st) { var e = [], D = flareDia(v); st.flareD = D; st.flareOK = true;
    if (v.nut !== "before") { e.push(["D21", "Không luồn đai ốc trước – phải cắt bỏ chén loe, loe lại"]); st.flareOK = false; }
    if (v.A > .5) { e.push(["D21", "Khoảng nhô A = " + fmt(v.A, 1) + " mm > 0,5 mm – chén loe quá lớn, dễ nứt"]); st.flareOK = false; }
    if (v.turns !== 2) { e.push(["D21", "Vặn thêm " + v.turns + " vòng sau tiếng «tách» – yêu cầu 2 vòng"]); }
    if (D < 12.8 || D > 13.2) { st.flareOK = false; if (v.A <= .5) e.push(["D21", "Đường kính chén loe " + fmt(D, 1) + " mm ngoài 12,8 ~ 13,2 mm"]); }
    if (!st.cutOK) { e.push(["D21", "Mặt cắt ống bị móp, còn gờ – chén loe có đường vân"]); st.flareOK = false; }
    if (penal && !st.flareOK) st.leaks.DLh = true; return e; }, oneShot: !!penal, okmsg: "Chén loe đạt kích thước 12,8 – 13,2 mm." }); };
TK.flareCheck = function () { return T.multi({ title: "Kiểm tra chén loe", hint: "Chọn các chén loe KHÔNG đạt (gờ sắc, trầy xước, méo, quá nhỏ, quá lớn, nứt).", crit: ["D21", "D22"], q: "Chọn TẤT CẢ chén loe không đạt:",
  makeChoices: function () { var all = [["ok", "đạt"], ["small", "quá nhỏ"], ["big", "quá lớn"], ["crack", "nứt / gờ sắc"], ["scratch", "trầy xước mặt trong"], ["oval", "méo mó"], ["burr", "còn ba via"]]; var pick = shuf(all.slice(1)).slice(0, 3); var L = shuf([all[0], all[0]].concat(pick));
    return L.map(function (x, i) { return { t: "Chén loe số " + (i + 1), type: x[0], pick: x[0] !== "ok", item: "D21", why: "Chén loe số " + (i + 1) + (x[0] === "ok" ? " đạt yêu cầu – không phải loại" : " bị " + x[1] + " – phải cắt bỏ, loe lại") }; }); },
  scene: function (s, list, sel) { stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f4f7f9" }, s); list.forEach(function (c, i) { drawFlareCard(s, 15 + (i % 3) * 205, 20 + Math.floor(i / 3) * 195, c.type, sel[i]); txt(s, 15 + (i % 3) * 205 + 95, 20 + Math.floor(i / 3) * 195 + 160, "Chén loe số " + (i + 1), { anchor: "middle", fs: 12, fw: "bold" }); }); },
  after: function () { } }); };
TK.tapeFlare = function () { return T.seq({ title: "Bảo vệ chén loe – uốn ống – sắp xếp ống", hint: "Bịt chén loe bằng băng keo; uốn từ từ (lò xo / 2 ngón cái), không quá 90°; ống lỏng – ống hơi song song, không chéo.", crit: ["D22", "D23", "D24"],
  scene: function (s, k) { stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f4f7f9" }, s); V("path", { d: "M80,320 L300,320 Q380,320 380,240 L380,80", stroke: C.cu, "stroke-width": 14, fill: "none" }, s); V("path", { d: "M80,350 L320,350 Q410,350 410,260 L410,80", stroke: C.cu, "stroke-width": 10, fill: "none" }, s);
    if (k >= 1) { V("rect", { x: 370, y: 62, width: 22, height: 22, fill: "#e8e0a0" }, s); V("rect", { x: 400, y: 62, width: 20, height: 22, fill: "#e8e0a0" }, s); } txt(s, 320, 30, ["Ống đã loe xong", "Chén loe đã bịt băng keo", "Đã uốn ống bán kính phù hợp", "Ống lỏng – ống hơi song song"][Math.min(3, k)], { anchor: "middle", fs: 16, fw: "bold" }); },
  steps: [{ ok: "Bịt chén loe bằng băng keo ngay sau khi loe", bad: [["Để chén loe hở để kiểm tra lại sau", "D22", "Không bảo vệ chén loe bằng băng keo sau khi loe"]] },
    { q: "Uốn ống ϕ9,5 qua lỗ tường:", ok: "Uốn từ từ bằng lò xo uốn / 2 ngón tay cái, bán kính lớn, không quá 90°", bad: [["Bẻ gập nhanh một lần cho gọn", "D23", "Uốn quá nhanh, gấp khúc – móp, bẹp ống"], ["Uốn quá 90° rồi nắn lại", "D23", "Không uốn quá 90° và không nắn đi nắn lại"]] },
    { q: "Sắp xếp 2 ống khi đi qua lỗ, tới dàn nóng:", ok: "Ống lỏng và ống hơi đi song song, ống hơi phía dưới khi qua lỗ", bad: [["Cho 2 ống bắt chéo nhau cho chắc", "D24", "Ống lỏng và ống hơi bị chéo nhau"]] }] }); };
TK.connect = function (penal) { return T.param({ title: "Kết nối rắc co bằng cờ lê lực", hint: "Dầu lạnh lên mặt chén loe; siết tay 4 – 5 vòng; cờ lê giữ + cờ lê lực đúng cỡ (ϕ6,4: 17 mm; ϕ9,5: 22 mm), siết theo chiều mũi tên tới «tách».", crit: ["D29", "D30"],
  fields: [{ k: "oil", label: "Bôi dầu lạnh", type: "select", val: "", opts: [["", "— chọn —"], ["face", "Lên mặt chén loe (mặt tiếp xúc rắc co)"], ["thread", "Lên ren rắc co và mặt ngoài đai ốc"], ["none", "Không bôi"]] },
    { k: "hand", label: "Siết bằng tay trước", type: "select", val: "", opts: [["", "— chọn —"], ["45", "4 – 5 vòng, trục ống thẳng trục rắc co"], ["0", "Dùng cờ lê siết ngay"]] },
    { k: "wr", label: "Cờ lê lực cho ống lỏng ϕ6,4 / ống hơi ϕ9,5", type: "select", val: "", opts: [["", "— chọn —"], ["17-22", "17 mm / 22 mm, kèm cờ lê giữ, đúng chiều mũi tên, tới «tách»"], ["22-17", "22 mm / 17 mm"], ["one", "Chỉ dùng 1 cờ lê lực, không cờ lê giữ"], ["long", "Mỏ lết dài 450 mm, siết thật chặt"]] }],
  scene: function (s, v) { stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f4f7f9" }, s); V("rect", { x: 60, y: 190, width: 220, height: 30, fill: C.cu, stroke: C.cuD }, s); V("polygon", { points: "270,175 320,175 332,205 320,235 270,235 258,205", fill: "#d9b44a", stroke: "#8a6d12" }, s); V("rect", { x: 330, y: 188, width: 120, height: 34, fill: "#c0c7cd", stroke: "#777" }, s); txt(s, 390, 260, "Rắc co dàn lạnh", { anchor: "middle", fs: 11 });
    if (v.oil === "face") V("ellipse", { cx: 332, cy: 205, rx: 5, ry: 16, fill: "#ffe082", opacity: .9 }, s); if (v.wr && v.wr !== "") { V("rect", { x: 280, y: 80, width: 22, height: 100, rx: 6, fill: "#455a64" }, s); if (v.wr !== "one") V("rect", { x: 360, y: 230, width: 22, height: 100, rx: 6, fill: "#78909c" }, s); }
    if (v.wr === "17-22") { txt(s, 290, 70, "«Tách!»", { anchor: "middle", fs: 16, fill: C.ok, fw: "bold" }); } },
  check: function (v, st) { var e = []; if (v.oil !== "face") e.push(["D29", "Bôi dầu lạnh sai vị trí – chỉ bôi lên mặt chén loe trước khi kết nối"]); if (v.hand !== "45") e.push(["D30", "Phải siết tay 4 – 5 vòng trước để tránh lệch ren"]);
    if (v.wr !== "17-22") { e.push(["D30", v.wr === "long" ? "Mỏ lết dài, siết quá lực – nứt đai ốc, vỡ chén loe" : v.wr === "one" ? "Không dùng cờ lê giữ – ống dàn lạnh bị xoắn" : "Chọn sai cỡ cờ lê lực"]); if (penal) st.leaks.DLl = true; }
    if (penal && v.oil === "none") st.leaks.DNh = true; return e; }, oneShot: !!penal }); };
TK.wire = function () { var opO = [["", "—"], ["L", "L"], ["N", "N"], ["1", "1"], ["2", "2"], ["3", "3"], ["⏚", "⏚"]], opI = [["", "—"], ["1", "1"], ["2", "2"], ["3", "3"], ["⏚", "⏚"]];
  var f = []; WIRES.p.forEach(function (w, i) { f.push({ k: "p" + i, label: "Dây nguồn màu " + w[0] + " → cầu đấu dàn nóng", type: "select", val: "", opts: opO }); });
  WIRES.c.forEach(function (w, i) { f.push({ k: "o" + i, label: "Cáp ĐK lõi " + w[0] + " → dàn nóng", type: "select", val: "", opts: opO }); f.push({ k: "i" + i, label: "Cáp ĐK lõi " + w[0] + " → dàn lạnh", type: "select", val: "", opts: opI }); });
  return T.param({ title: "Đấu dây nguồn – dây điều khiển – nối đất", hint: "Nguồn L – N cấp vào dàn nóng; cáp điều khiển nối cùng số 1 – 2 – 3 – ⏚ ở hai đầu (cùng màu cùng số).", crit: ["D36"], fields: f, scene: sceneWire,
    check: function (v) { var e = []; if (v.p0 !== "L" || v.p1 !== "N" || v.p2 !== "⏚") e.push(["D36", "Đấu sai dây nguồn: nâu → L, xanh dương → N, vàng-xanh → ⏚"]);
      var used = {}; var ok = true; WIRES.c.forEach(function (w, i) { var o = v["o" + i], ii = v["i" + i]; if (!o || o !== ii || o === "L" || o === "N") ok = false; if (used[o]) ok = false; used[o] = 1; });
      if (!ok) e.push(["D36", "Cáp điều khiển phải nối cùng số ở 2 đầu (1-1, 2-2, 3-3, ⏚-⏚), mỗi lõi một cực, không đấu vào L – N"]);
      if (v.o3 !== "⏚") e.push(["D36", "Lõi vàng-xanh phải dùng làm dây nối đất"]); return e; }, okmsg: "Đấu dây đúng sơ đồ." }); };
TK.crimp = function () { return T.param({ title: "Thi công điện – dây, CB, đầu cos", hint: "Dây nguồn ≥ 2,5 mm², dây ĐK ≥ 1,5 mm², CB 15 A; cos tròn + kìm đúng loại; tuốt vỏ vừa đủ; siết chặt; cố định bằng nẹp dây; không nối dây.", crit: ["D34", "D35"],
  fields: [{ k: "pw", label: "Tiết diện dây nguồn", type: "select", val: "", opts: [["", "—"], ["1.0", "1,0 mm²"], ["1.5", "1,5 mm²"], ["2.5", "2,5 mm²"]] }, { k: "cb", label: "CB", type: "select", val: "", opts: [["", "—"], ["10", "10 A"], ["15", "15 A + CB chống dòng rò"], ["32", "32 A"]] },
    { k: "cos", label: "Đầu cos – dụng cụ", type: "select", val: "", opts: [["", "—"], ["ok", "Cos tròn có vỏ bọc, kìm bấm cos bọc (ngàm đôi)"], ["bare", "Cos có vỏ bọc nhưng dùng kìm cos trần"], ["none", "Không dùng cos, xoắn đầu dây bắt thẳng"]] },
    { k: "strip", label: "Tuốt vỏ", type: "select", val: "", opts: [["", "—"], ["ok", "Vỏ ngoài 5 – 7 cm; lõi đồng lộ ≈ 1 mm sau đầu cos"], ["long", "Tuốt dài, lõi đồng lộ 5 – 8 mm"], ["short", "Vít bắt lên cả vỏ cách điện"]] },
    { k: "clamp", label: "Hoàn thiện", type: "select", val: "", opts: [["", "—"], ["ok", "Siết chặt bằng tô vít đúng cỡ, kẹp dây bằng nẹp, đóng nắp hộp điện"], ["join", "Nối thêm đoạn dây cho đủ dài, quấn băng keo"], ["open", "Để dây ngoài nẹp, nắp hộp điện mở cho thoáng"]] }],
  scene: function (s, v) { stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f4f7f9" }, s); V("rect", { x: 200, y: 160, width: 240, height: 70, rx: 6, fill: "#2e3338" }, s);
    V("circle", { cx: 320, cy: 195, r: 18, fill: "#c9cfd4" }, s); var lead = v.strip === "long" ? 50 : 20; V("rect", { x: 330, y: 186, width: 130, height: 18, fill: "#7a4a1f" }, s);
    if (v.cos !== "none") { V("circle", { cx: 320, cy: 195, r: 12, fill: "none", stroke: "#e0b14a", "stroke-width": 6 }, s); V("rect", { x: 330, y: 188, width: lead, height: 14, fill: "#e0b14a" }, s); if (v.cos === "ok") V("rect", { x: 330 + lead, y: 184, width: 34, height: 22, rx: 5, fill: "#e53935" }, s); }
    else V("path", { d: "M330,195 q-20,-20 -18,0 q4,14 16,6", stroke: "#e0b14a", "stroke-width": 4, fill: "none" }, s);
    if (v.clamp === "join") V("rect", { x: 470, y: 182, width: 40, height: 26, fill: "#222" }, s);
    txt(s, 320, 280, "Dây nguồn " + (v.pw || "?") + " mm² · CB " + (v.cb || "?") + " A", { anchor: "middle", fs: 14, fw: "bold" }); },
  check: function (v) { var e = []; if (v.pw !== "2.5") e.push(["D34", "Dây nguồn phải ≥ 2,5 mm² (FTKC25 – 60)"]); if (v.cb !== "15") e.push(["D34", "CB 15 A kèm CB chống dòng rò cho máy 25 – 60"]);
    if (v.cos !== "ok") e.push(["D34", v.cos === "none" ? "Không dùng đầu cos cho dây nhiều sợi – lỏng, phát nhiệt" : "Dùng kìm cos trần cho cos có vỏ bọc – rách vỏ bọc, hở kim loại"]); if (v.strip !== "ok") e.push(["D35", v.strip === "long" ? "Tước vỏ quá dài, lõi dây lộ ra" : "Siết vít vào vỏ cách điện – vít bị lỏng"]);
    if (v.clamp !== "ok") e.push(["D34", v.clamp === "join" ? "Không được nối dây – điện trở tiếp xúc tăng, nguy cơ cháy" : "Phải cố định dây bằng nẹp, đóng nắp hộp điện (côn trùng phá PCB)"]); return e; } }); };
TK.bundle = function () { return T.param({ title: "Bó ống – cách nhiệt – quấn si – ống nước xả", hint: "Ống xả dưới cùng; bảo ôn kín, sát mép bảo ôn dàn lạnh; quấn si từ dưới lên chồng ½; ống xả dốc ≥ 1/100, nối băng keo chặt; thử nước bằng bình xịt.", crit: ["D25", "D26", "D27", "D28", "D31", "D32", "D33"],
  fields: [{ k: "drain", label: "Vị trí ống xả trong bó ống", type: "select", val: "middle", opts: [["top", "Trên cùng"], ["middle", "Ở giữa"], ["bottom", "Dưới cùng"]] },
    { k: "ins", label: "Bảo ôn tại điểm nối dàn lạnh", type: "select", val: "", opts: [["", "—"], ["ok", "Bọc xi cách nhiệt kín, sát mép bảo ôn nguyên bản"], ["gap", "Để hở đoạn rắc co cho dễ kiểm tra"], ["torn", "Bảo ôn rách, quấn băng keo đè lên"]] },
    { k: "wrap", label: "Hướng quấn si", type: "select", val: "down", opts: [["down", "Từ trên xuống"], ["up", "Từ dưới lên, chồng ≥ ½ vòng"]] },
    { k: "slope", label: "Độ chênh cao ống xả (dài 2,5 m)", min: 0, max: 60, step: 5, val: 10, unit: "mm" },
    { k: "join", label: "Nối ống xả", type: "select", val: "", opts: [["", "—"], ["ok", "Cắm sâu, quấn băng keo chặt"], ["loose", "Cắm hờ, không quấn"]] },
    { k: "test", label: "Kiểm tra thoát nước", type: "select", val: "", opts: [["", "—"], ["spray", "Dùng bình xịt nước xịt vào dàn lạnh, quan sát nước chảy, rò rỉ"], ["none", "Chạy máy rồi xem sau"]] }],
  scene: sceneBundle,
  check: function (v) { var e = []; if (v.drain !== "bottom") e.push(["D31", "Ống nước xả phải ở vị trí dưới cùng so với ống môi chất"]); if (v.ins === "gap") e.push(["D26", "Hở bảo ôn tại dàn lạnh – đọng sương, nhỏ nước"]); if (v.ins === "torn") e.push(["D25", "Bảo ôn bị rách"]); if (v.ins !== "ok") e.push(["D27", "Bảo ôn thi công phải sát mép bảo ôn nguyên bản dàn lạnh"]);
    if (v.wrap !== "up") e.push(["D28", "Quấn si ngược hướng – phải quấn từ dưới lên để nước không chảy vào"]); if (v.slope < 25) e.push(["D31", "Ống xả 2,5 m cần chênh ≥ 25 mm (độ dốc 1/100)"]); if (v.join !== "ok") e.push(["D32", "Không dùng băng keo kết nối chặt ống nước xả"]); if (v.test !== "spray") e.push(["D33", "Phải dùng bình xịt nước kiểm tra rò rỉ nước ngưng"]); return e; } }); };
TK.cleanup = function () { return T.seq({ title: "Hoàn thiện – vệ sinh – bàn giao", crit: ["D5", "D6"], hint: "Thu gom rác, băng keo; xếp đồ nghề vào khay; hướng dẫn khách hàng.",
  scene: function (s, k) { stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f4f1ea" }, s); txt(s, 320, 200, ["Kết thúc thi công", "Khu vực đã sạch sẽ", "Đồ nghề đã xếp gọn", "Đã bàn giao cho khách hàng"][Math.min(3, k)], { anchor: "middle", fs: 20, fw: "bold", fill: "#0a4f8c" }); },
  steps: [{ ok: "Thu gom rác, băng keo, mạt đồng, lau sạch khu vực và vỏ máy", bad: [["Để khách hàng tự dọn", "D5", "Khu vực làm việc không sạch sẽ, còn rác, băng keo rải rác"]] },
    { ok: "Kiểm đếm, xếp đồ nghề vào khay/hộp", bad: [["Gom tất cả đồ nghề vào bao tải mang về", "D6", "Đồ nghề để lộn xộn"]] },
    { ok: "Hướng dẫn sử dụng remote, vệ sinh phin lọc, bàn giao tài liệu – phiếu bảo hành", bad: [["Chỉ đưa remote cho khách rồi về", "D5", "Thiếu bàn giao, hướng dẫn khách hàng"]] }] }); };
TK.pumpdown = function () { return T.seq({ title: "Thu hồi môi chất về dàn nóng (pump down)", crit: ["X_pd"], hint: "Chạy cưỡng bức làm lạnh 5 phút → khóa van lỏng → 2 – 5 phút, áp suất còn 0,5 – 1 kgf/cm² → khóa van hơi → thoát chế độ; tắt CB khi quạt dàn nóng ngừng.",
  scene: function (s, k) { stageInit(s); V("rect", { x: 0, y: 0, width: 640, height: 420, fill: "#f4f7f9" }, s); outdoorUnit(s, 380, 160, 200, 150); gaugeDial(s, 180, 180, 70, [120, 120, 120, 120, 8, 8, 8][Math.min(6, k)], "THẤP ÁP", true); txt(s, 320, 40, ["Máy đang dừng", "Chạy làm lạnh cưỡng bức", "Đã chạy 5 phút", "Đã khóa van ống lỏng", "Áp suất về 0,5 – 1 kgf/cm²", "Đã khóa van ống hơi", "Hoàn tất thu hồi"][Math.min(6, k)], { anchor: "middle", fs: 16, fw: "bold" }); },
  steps: [{ ok: "Giữ nút ON/OFF dàn lạnh 5 giây đến khi 2 đèn sáng, nghe «bíp bíp» (cưỡng bức làm lạnh)", bad: [["Bật remote chế độ sưởi", "X_pd", "Phải chạy làm lạnh cưỡng bức"]] },
    { ok: "Để máy chạy làm lạnh khoảng 5 phút", bad: [["Khóa van ngay khi vừa bật máy", "X_pd", "Phải chạy ổn định ~5 phút để gas phân bố đều"]] },
    { ok: "Dùng lục giác 4 mm khóa van chặn ống lỏng", bad: [["Khóa van ống hơi trước", "X_pd", "Khóa van ống hơi trước khi máy chạy – máy nén hút chân không, hỏng máy"]] },
    { ok: "Theo dõi đồng hồ 2 – 5 phút đến khi còn 0,5 – 1 kgf/cm²", bad: [["Chờ đến khi đồng hồ vào sâu vùng chân không", "X_pd", "Để máy nén chạy chân không – lọt khí, nguy hiểm với R32"]] },
    { ok: "Khóa van chặn ống hơi", bad: [["Tắt CB ngay", "X_pd", "Phải khóa van ống hơi trước, rồi thoát chế độ"]] },
    { ok: "Ấn ON/OFF dàn lạnh thoát chế độ cưỡng bức; tắt CB khi quạt dàn nóng đã ngừng", bad: [["Rút điện khi quạt dàn nóng còn quay", "X_pd", "Chỉ tắt CB sau khi quạt dàn nóng đã ngừng quay"]] }] }); };

/* ---------------- Cấu hình từng gói ---------------- */
var MODS = {};
MODS.dl = function () { return { title: "Mô phỏng – Lắp đặt cụm dàn lạnh", sub: "Bài 1 · FTKC25UAVMV · chấm theo Bảng đánh giá thực hành lắp đặt RA (Daikin)",
  items: items(["D1", "D2", "D3", "D4", "D7", "D8", "D9", "D10", "D11", "D12", "D13"], [["X_drill", "Khoan lỗ xuyên tường đúng (dò tường, ϕ65, dốc ra ngoài, ống lót)", 3, "Bổ sung"], ["X_drain", "Đổi vị trí ống xả đúng thao tác", 2, "Bổ sung"]]),
  tasks: [TK.prep(), TK.placeIndoor(), TK.plate(), TK.drill("X_drill"), TK.drain(), TK.flareOff("DL"), TK.hang()] }; };
MODS.dn = function () { return { title: "Mô phỏng – Lắp đặt cụm dàn nóng", sub: "Bài 2 · RKC25UAVMV · chấm theo Bảng đánh giá thực hành lắp đặt RA (Daikin)",
  items: items(["D14", "D15", "D16"], [["X_len", "Đo – cắt chiều dài ống đúng (dư ~10 cm)", 2, "Bổ sung"]]),
  tasks: [TK.siteOutdoor(), TK.placeOutdoor(), TK.flareOff("DN"), TK.measureLen()] }; };
MODS.ong = function () { return { title: "Mô phỏng – Lắp đặt ống gas, dây điện, ống nước xả", sub: "Bài 3 · ống ϕ6,4 / ϕ9,5 · chấm theo tiêu chí 17 – 36 (Daikin)",
  items: items(["D17", "D18", "D19", "D20", "D21", "D22", "D23", "D24", "D25", "D26", "D27", "D28", "D29", "D30", "D31", "D32", "D33", "D34", "D35", "D36"]),
  state: function () { return { leaks: {} }; },
  tasks: [TK.cut(), TK.deburr(), TK.flare(false), TK.flareCheck(), TK.tapeFlare(), TK.connect(false), TK.wire(), TK.crimp(), TK.bundle()] }; };
MODS.hck = function (opt) { opt = opt || {}; var L = [7, 8, 12.5, 13, 14][Math.floor(Math.random() * 5)]; var lk = Math.random() < .5 ? { DLh: true } : {};
  return { title: "Mô phỏng – Hút chân không, thử xì, nạp bổ sung, vận hành", sub: opt.partB === false ? "Bài 4 · Quy trình Daikin: bộ đồng hồ, bơm chân không, thử xì 2 bước, nạp bổ sung, bảng đo, pump down" : "Bài 5 · Phần A: quy trình Daikin (60 %) · Phần B: mô phỏng hệ thống nạp gas (40 %)",
    items: items(["D37", "D38", "D39", "D40", "D41", "D42", "D43", "D44", "D45", "D46", "D47", "D48", "D49", "D50"], [["X_ch", "Tính và nạp bổ sung đúng lượng gas", 3, "Bổ sung"], ["X_ev", "Kết luận đúng tình trạng vận hành", 3, "Bổ sung"], ["X_pd", "Thu hồi môi chất về dàn nóng đúng quy trình", 3, "Bổ sung"]]),
    state: function () { return { L: L, leaks: lk, penalize: false }; },
    tasks: [TK.gauge(), T.charge({ title: "Nạp bổ sung R32 theo chiều dài ống", hint: "m = (L − 10) × 20 g; L ≤ 10 m không nạp thêm.", crit: ["X_ch"], item: "X_ch" }), T.measure({ title: "Chạy thử – đo thông số – kết luận", hint: "Đo sau 15 phút; tra t₀ theo áp suất; SH = t ống về − t₀; đối chiếu tiêu chuẩn.", crit: ["D50", "X_ev"], item: "D50", item2: "X_ev" }), TK.pumpdown()].concat(opt.partB === false ? [] : [PARTB()]) }; };
TK.gauge = function () { return T.gauge({ title: "Hút chân không – giữ chân không – thử xì 2 lần", crit: ["D37", "D38", "D39", "D40", "D41", "D42", "D43", "D44", "D45", "D46", "D47", "D48", "D49"], hint: "Làm theo đúng quy trình Daikin. Có thể có mối nối xì ngẫu nhiên – phải phát hiện và xử lý." }); };
MODS.final = function () { var L = [8, 12, 12.5, 13][Math.floor(Math.random() * 4)];
  var all = []; for (var i = 1; i <= 50; i++) all.push("D" + i);
  return { title: "THI CUỐI KHÓA – Thực hành mô phỏng toàn bộ quy trình lắp đặt máy RA", sub: "Bộ máy FTKC25UAVMV / RKC25UAVMV · chấm theo Bảng đánh giá thực hành lắp đặt RA của Daikin (100 điểm → thang 10) · 60 phút · không gợi ý",
    mode: "exam", limit: 60, items: items(all), state: function () { return { L: L, leaks: {}, penalize: true }; },
    tasks: [TK.prep(), TK.placeIndoor(), TK.plate(), TK.drill("D8"), TK.flareOff("DL"), TK.siteOutdoor(), TK.placeOutdoor(), TK.flareOff("DN"), TK.cut(), TK.deburr(), TK.flare(true), TK.flareCheck(), TK.tapeFlare(), TK.hang(), TK.connect(true), TK.wire(), TK.crimp(), TK.bundle(), TK.gauge(),
      T.charge({ title: "Nạp bổ sung R32 theo chiều dài ống", crit: ["D50"], item: "D50" }), T.measure({ title: "Chạy thử – đo thông số – ghi bảng dữ liệu", crit: ["D50"], item: "D50", item2: "D50" }), TK.cleanup()] }; };
/* Phần B – nhúng mô phỏng nạp gas của bộ môn */
function PARTB() { return { title: "Phần B – Mô phỏng hệ thống: lắp đặt mới, nạp gas R32", crit: [], run: function (panel, stage, done) {
  var st = SIM.st; $("stagewrap").style.display = "none"; $("panelwrap").classList.add("wide");
  panel.insertAdjacentHTML("beforeend", "<div class='hint'>Trong mô phỏng bên dưới chọn: <b>Tình huống: Lắp đặt mới · R32 · 9.000 BTU/h · chiều dài ống " + fmt(st.L, 1) + " m</b>. Thực hiện đủ quy trình (thử kín, hút chân không ≤ 500 micron, giữ chân không, mở van, nạp bổ sung, chạy thử ≥ 15 phút, tháo đồng hồ). Bảng «Đánh giá quy trình» trong mô phỏng là căn cứ chấm điểm phần B. Khi xong bấm <b>Chấm phần B</b>.</div>");
  var fr = E("iframe", { src: "app.html#L=" + st.L, id: "appB", style: "width:100%;height:1500px;border:1px solid #c5ced6;border-radius:8px;background:#fff" }); panel.appendChild(fr);
  var b = E("button", { cls: "btn pri" }, "Chấm phần B"); panel.appendChild(b);
  b.onclick = function () { var d; try { d = fr.contentWindow.document; } catch (e) { d = null; } if (!d || !d.getElementById("dg")) { alert("Mô phỏng chưa tải xong."); return; }
    var its = d.querySelectorAll("#dg > div"), n = 0, got = 0; its.forEach(function (x) { n++; if (x.className === "d") got += 1; else if (x.className === "w") got += .5; });
    var nl = d.querySelectorAll("#loi li").length; var qt = (d.getElementById("qtTen") || {}).textContent || ""; var cfgOK = qt.indexOf("Lắp đặt mới") === 0 && qt.indexOf("R32") > 0;
    if (!cfgOK) { alert("Phần B phải chọn tình huống «Lắp đặt mới», môi chất R32."); return; }
    var sB = n ? Math.max(0, got / n * 10 - nl * .5) : 0; st.partB = Math.round(sB * 10) / 10; SIM.extraScore = function (sA) { return .6 * sA + .4 * st.partB; };
    SIM.extraNote = "Phần A (quy trình Daikin): tính 60 % · Phần B (mô phỏng hệ thống): " + fmt(st.partB, 1) + "/10 (" + fmt(got, 1) + "/" + n + " tiêu chí, " + nl + " lỗi quy trình) – tính 40 %";
    SIM.addLog("Phần B: " + fmt(got, 1) + "/" + n + " tiêu chí đạt, " + nl + " lỗi quy trình → " + fmt(st.partB, 1) + "/10"); b.disabled = true; $("stagewrap").style.display = ""; $("panelwrap").classList.remove("wide"); fr.style.height = "600px"; done(); };
} }; }
