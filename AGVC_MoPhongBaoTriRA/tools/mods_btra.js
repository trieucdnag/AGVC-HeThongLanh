/* Định nghĩa các bài mô phỏng bảo trì máy điều hòa treo tường Room Air theo «Tài liệu hướng dẫn bảo trì điều hòa không khí treo tường
   Daikin Room Air – 15 bước» và «Cách sử dụng điều hòa không khí giúp tiết kiệm năng lượng». Máy mẫu: FTKC25TVMV / RKC25TVMV (R32).
   Tiêu chí R1 – R36 (100 điểm) do Bộ môn Điện lạnh xây dựng từ tài liệu. */
"use strict";
var R32 = window.LDRA_R32;
var D = {
  R1: ["Liên hệ khách hàng: 30 giây đầu (ai, từ đâu, gọi làm gì), xưng hô bằng tên, không tranh cãi", 2, "Chuẩn bị – kiểm tra trước bảo trì (bước 1 – 2)"],
  R2: ["Chuẩn bị dụng cụ đồ nghề (bơm cao áp, thang rút, nhiệt – tốc kế, Hioki 3280, đồng hồ Tasco, áo trùm, bạt…)", 2, "Chuẩn bị – kiểm tra trước bảo trì (bước 1 – 2)"],
  R3: ["Bảo hộ: nón, áo tay dài cài nút lịch sự, giày bảo hộ, bao tay, kính; khóa CB, biển cảnh báo", 2, "Chuẩn bị – kiểm tra trước bảo trì (bước 1 – 2)"],
  R4: ["Kiểm tra sơ bộ trực quan, chức năng remote; ghi / chụp trạng thái remote và CB", 3, "Chuẩn bị – kiểm tra trước bảo trì (bước 1 – 2)"],
  R5: ["Kiểm tra mã lỗi bằng remote (giữ CANCEL 5 giây đến «00», nhấn CANCEL đến tiếng bíp dài)", 3, "Chuẩn bị – kiểm tra trước bảo trì (bước 1 – 2)"],
  R6: ["Chạy thử, đo thông số trước bảo trì, ghi Bảng đo thông số Room Air, nhận định", 4, "Chuẩn bị – kiểm tra trước bảo trì (bước 1 – 2)"],
  R7: ["Tắt CB, xác nhận nguồn đã ngắt, dán biển cảnh báo", 4, "Chuẩn bị – kiểm tra trước bảo trì (bước 1 – 2)"],
  R8: ["Che phủ đồ đạc, sàn nhà bằng bạt; dụng cụ trên giá đỡ; chuẩn bị bao tay, mặt nạ, kính", 2, "Chuẩn bị – kiểm tra trước bảo trì (bước 1 – 2)"],
  R9: ["Đảm bảo dàn lạnh không có điện; tháo lưới lọc (2 tay kéo mặt nạ), tháo mặt nạ (2 đai ốc, 3 móc trên)", 3, "Bảo trì dàn lạnh (bước 3 – 7)"],
  R10: ["Rút rắc cắm quạt, che chắn bo mạch và linh kiện điện dàn lạnh", 3, "Bảo trì dàn lạnh (bước 3 – 7)"],
  R11: ["Che chắn áo trùm vào dàn lạnh – không làm ướt tường, xung quanh", 2, "Bảo trì dàn lạnh (bước 3 – 7)"],
  R12: ["Tháo máng nước ngưng (cánh đảo, ốc trái – phải, ngàm móc), tháo motor cánh đảo", 3, "Bảo trì dàn lạnh (bước 3 – 7)"],
  R13: ["Vệ sinh mặt nạ (úp xuống), lưới lọc, máng nước; xin phép khu vực vệ sinh; lau khô", 3, "Bảo trì dàn lạnh (bước 3 – 7)"],
  R14: ["Dùng chất vệ sinh ABUYUTORI khi dàn lạnh bám dầu mỡ", 2, "Bảo trì dàn lạnh (bước 3 – 7)"],
  R15: ["Xịt dàn: 20 – 30 cm, vuông góc, trên xuống, cả dàn chính và phụ; kiểm tra nước máng phụ", 4, "Bảo trì dàn lạnh (bước 3 – 7)"],
  R16: ["Vệ sinh quạt: giữ quạt, vòi phải ↔ trái, quay 1/8 vòng; xịt lại dàn và quạt; không làm rơi đối trọng", 3, "Bảo trì dàn lạnh (bước 3 – 7)"],
  R17: ["Tách dàn trao đổi nhiệt khi quá dơ (2 – 3 năm chưa bảo trì, bụi vải…) sau khi thu hồi môi chất", 2, "Bảo trì dàn lạnh (bước 3 – 7)"],
  R18: ["Thông ống nước xả bằng nước áp lực ~1 phút, quan sát lưu lượng ra ngoài, kiểm tra rò rỉ", 3, "Bảo trì dàn lạnh (bước 3 – 7)"],
  R19: ["Khử trùng hơi nước nóng: lau khô dàn, 1 lít nước, chờ ~2 phút, vòi áp sát, trên xuống – phải sang trái", 3, "Bảo trì dàn lạnh (bước 3 – 7)"],
  R20: ["Lau khô; gắn motor cánh đảo, máng nước đúng kỹ thuật; quay quạt; tra mỡ đầu trục trái; đủ miếng cân bằng", 3, "Bảo trì dàn lạnh (bước 3 – 7)"],
  R21: ["Cọ khô bo mạch, kiểm tra han rỉ; cắm lại rắc cắm; siết dây nguồn, dây khiển 1-2-3", 3, "Bảo trì dàn lạnh (bước 3 – 7)"],
  R22: ["Gắn mặt nạ, phin lọc, nắp điện; kiểm tra tổng quan (cánh đảo, quạt, mắt thần, ngàm, ốc vít, chắc chắn)", 3, "Bảo trì dàn lạnh (bước 3 – 7)"],
  R23: ["Kiểm tra chắc chắn dàn nóng không có điện (bút thử, đồng hồ)", 2, "Bảo trì dàn nóng (bước 8 – 10)"],
  R24: ["Che chắn khu vực, chụp hình / báo cáo tài sản xung quanh, lót sàn", 2, "Bảo trì dàn nóng (bước 8 – 10)"],
  R25: ["Tháo nắp trên – nắp che cánh quạt – vỏ trước – quạt (cờ lê 10 mm); đặt gọn tránh trầy", 3, "Bảo trì dàn nóng (bước 8 – 10)"],
  R26: ["Che chắn khoang máy nén, bo mạch, linh kiện điện, motor quạt (đầu trục)", 3, "Bảo trì dàn nóng (bước 8 – 10)"],
  R27: ["Xịt dàn từ trong ra ngoài trước (trên xuống) rồi ngoài vào; xịt tấm đế, cánh quạt, vỏ; dòng nước vừa phải", 3, "Bảo trì dàn nóng (bước 8 – 10)"],
  R28: ["Cọ khô bo mạch, lau khô đầu trục; cắm lại rắc (quạt, van tiết lưu, cảm biến); gắn nắp chụp", 2, "Bảo trì dàn nóng (bước 8 – 10)"],
  R29: ["Gắn quạt đúng ốc, quay kiểm tra; gắn vỏ, quay lại; kiểm tra ốc chân đế", 2, "Bảo trì dàn nóng (bước 8 – 10)"],
  R30: ["Kiểm tra dây kết nối: domino chắc chắn, dây te (tiếp đất), CB cấp nguồn, nẹp giữ dây", 3, "Bảo trì dàn nóng (bước 8 – 10)"],
  R31: ["Báo người xung quanh, tay khô – tay phải bật CB, kiểm tra điện áp; vận hành 15 phút; kiểm tra remote", 3, "Sau bảo trì (bước 11 – 15)"],
  R32: ["Đo thông số sau bảo trì, ghi cột Sau BT, so sánh, kết luận", 4, "Sau bảo trì (bước 11 – 15)"],
  R33: ["Thu hồi môi chất trên dây đồng hồ; nước ngưng thoát tốt (đầu ống không ngập nước, dốc xuống); rò ga, rò điện; gắn nắp chụp", 3, "Sau bảo trì (bước 11 – 15)"],
  R34: ["Dọn dẹp, lau khô, đặt lại nội thất; thiết lập lại nhiệt độ, chức năng, trạng thái CB như trước khi nhận máy", 2, "Sau bảo trì (bước 11 – 15)"],
  R35: ["Hướng dẫn remote ARC480A47 và cách sử dụng điều hòa hiệu quả, tiết kiệm năng lượng", 3, "Sau bảo trì (bước 11 – 15)"],
  R36: ["Báo cáo, nhập thông số bảo trì trên app Daikin, tư vấn app, ký nhận bàn giao", 3, "Sau bảo trì (bước 11 – 15)"]
};
function items(list) { return list.map(function (k) { return [k, k.replace("R", "") + ". " + D[k][0], D[k][1], D[k][2]]; }); }
function rng(a, b) { var r = []; for (var i = a; i <= b; i++) r.push("R" + i); return r; }
function orderSteps(list, item, q) { return list.map(function (p, i) { var later = list.slice(i + 1).slice(0, 3);
  return { q: q || "Thao tác tiếp theo:", ok: p[0], after: p[2], bad: later.map(function (x) { return [x[0], p[1] || item, "Sai thứ tự – trước đó phải: " + p[0]]; }) }; }); }
function short(L) { return L.map(function (x) { var t = x[0] || x; return t.length > 46 ? t.slice(0, 44) + "…" : t; }); }
function mc(list, item) { return list.map(function (c) { c.item = c.item || item; c.why = (c.pick ? "Bỏ sót: " : "Chọn sai: ") + c.t; return c; }); }
var TK = {};
/* ===================== Bài 1: chuẩn bị – kiểm tra trước bảo trì ===================== */
TK.contact = function () { return T.multi({ title: "Liên hệ khách hàng qua điện thoại", crit: ["R1"], hint: "Chọn TẤT CẢ việc NÊN làm (slide «Liên hệ khách hàng»).", q: "Khi gọi điện cho khách hàng, kỹ thuật viên nên:",
  makeChoices: function () { return mc([{ t: "Tạo ấn tượng trong 30 giây đầu: ai, từ đâu tới, gọi làm gì", pick: true }, { t: "Giao tiếp bằng tên, dùng danh xưng tích cực", pick: true },
    { t: "Giọng nói rõ ràng, truyền cảm, nhiệt tình; tốc độ vừa phải", pick: true }, { t: "Xác nhận số lượng máy, địa chỉ, tình trạng máy, thời gian dự kiến", pick: true }, { t: "Biết dừng cuộc gọi đúng lúc", pick: true },
    { t: "Tranh cãi, bào chữa khi khách phàn nàn qua điện thoại", pick: false }, { t: "Vừa gọi vừa làm việc khác, ngả người ra ghế xoay", pick: false }, { t: "Đặt câu hỏi dẫn dắt: «Tôi cho rằng…», «Ý ông là…»", pick: false }], "R1"); } }); };
TK.tools = function () { return T.multi({ title: "Dụng cụ đồ nghề và bảo hộ", crit: ["R2", "R3"], hint: "Chọn TẤT CẢ dụng cụ, trang bị cần mang theo (slide «Thiết bị bảo hộ», «Dụng cụ đồ nghề»).", q: "Mang theo khi đi bảo trì máy treo tường:",
  makeChoices: function () { return mc([{ t: "Bơm cao áp, thang rút, dây an toàn", pick: true, item: "R2" }, { t: "Nhiệt và tốc kế, đồng hồ điện Hioki 3280, đồng hồ gas Tasco", pick: true, item: "R2" },
    { t: "Áo trùm vệ sinh, bạt vệ sinh, bạt phủ, khăn, cọ quét / máy thổi hơi, thùng kéo đựng thiết bị", pick: true, item: "R2" }, { t: "Nón làm việc, áo tay dài cài nút lịch sự, giày bảo hộ, bao tay, kính bảo hộ", pick: true, item: "R3" },
    { t: "Khóa CB và biển cảnh báo", pick: true, item: "R3" }, { t: "Mặc áo thun ngắn tay, đi dép cho mát", pick: false, item: "R3" }, { t: "Không cần đồng hồ gas vì chỉ vệ sinh", pick: false, item: "R2" }]); } }); };
TK.precheck = function () { var L = [["Kiểm tra sơ bộ trực quan dàn lạnh, dàn nóng (đóng băng, rò nước, tiếng ồn…), lắng nghe khách hàng", "R4"], ["Kiểm tra chức năng trên remote", "R4"],
    ["Ghi chú hoặc chụp lại trạng thái remote (nhiệt độ cài đặt, chế độ…) và CB", "R4"]];
  return T.seq({ title: "Kiểm tra máy trước khi bảo trì", crit: ["R4"], hint: "Trực quan (dàn lạnh đóng băng…) → chức năng remote → ghi / chụp trạng thái remote và CB trước khi thao tác.",
    scene: function (s, k, st) { sceneBoard(s, "Kiểm tra máy trước khi bảo trì", short(L), k, { icon: "🔍", icon2: "📷" }); },
    steps: orderSteps(L, "R4").map(function (x, i) { if (i === 2) x.bad = [["Không cần ghi, sau bảo trì để máy ở trạng thái mặc định", "R4", "Phải ghi / chụp trạng thái remote và CB để thiết lập lại như ban đầu"]]; return x; }) }); };
TK.errcode = function () { var scr = [["26°C", "COOL"], ["00", "Giữ CANCEL 5 s"], ["U4", "pi"], ["A5", "pi pi"], ["U0", "pi"], ["…", "pi / pi pi"], ["26°C", "Đã thoát"]];
  return T.seq({ title: "Kiểm tra mã lỗi bằng remote ARC480A47", crit: ["R5"], hint: "Bước 1: giữ CANCEL 5 giây đến khi hiện «00». Bước 2: nhấn CANCEL nhiều lần, mỗi lần một mã; mã nào kèm tiếng bíp DÀI là mã lỗi. Tiếng «pi» ngắn / «pi pi» không phải mã lỗi. Hết danh sách không có tiếng bíp dài → máy không có mã lỗi. Thoát: giữ CANCEL 5 giây hoặc tự thoát sau 1 phút.",
    scene: function (s, k) { var x = scr[Math.min(6, k)]; sceneARC(s, x, "Bíp DÀI = mã lỗi · «pi» ngắn / «pi pi» không phải mã lỗi"); },
    steps: [{ q: "Khách báo máy lạnh kém. Trước khi đo thông số, kiểm tra mã lỗi – bước 1:", ok: "Nhấn và giữ CANCEL khoảng 5 giây đến khi màn hình hiển thị «00»", bad: [["Nhấn TEMP ▲ 5 lần", "R5", "Giữ CANCEL 5 giây đến khi hiện «00»"], ["Chỉ xem đèn dàn lạnh, đèn không nháy thì bỏ qua", "R5", "Vẫn kiểm tra mã lỗi bằng remote theo quy trình"]] },
      { q: "Remote hiện U4, dàn lạnh kêu 1 tiếng «pi» ngắn:", ok: "Chưa phải mã lỗi – tiếp tục nhấn CANCEL", bad: [["Ghi nhận lỗi U4", "R5", "Một tiếng «pi» ngắn không phải mã lỗi đang có"]] },
      { q: "Remote hiện A5, dàn lạnh kêu «pi pi»:", ok: "Chưa phải mã lỗi – tiếp tục nhấn CANCEL", bad: [["Ghi nhận lỗi A5", "R5", "Hai tiếng «pi pi» liên tục không phải mã lỗi đang có"]] },
      { q: "Nếu đang hiển thị một mã mà dàn lạnh kêu tiếng bíp DÀI thì:", ok: "Dừng lại – mã đang hiển thị là mã lỗi; ghi nhận, thông báo khách hàng", bad: [["Tiếp tục nhấn CANCEL cho hết danh sách rồi chọn mã cuối", "R5", "Nghe tiếng bíp dài thì dừng: mã đang hiển thị là mã lỗi"]] },
      { q: "Đã nhấn CANCEL hết danh sách, chỉ nghe «pi» / «pi pi», không có tiếng bíp dài:", ok: "Kết luận máy không có mã lỗi – ghi «Không có» vào Bảng đo", bad: [["Ghi mã cuối cùng (U0) là mã lỗi", "R5", "Không có tiếng bíp dài → không có mã lỗi"]] },
      { q: "Thoát chế độ kiểm tra mã lỗi:", ok: "Nhấn giữ CANCEL 5 giây (hoặc tự thoát sau 1 phút)", bad: [["Tháo pin remote", "R5", "Giữ CANCEL 5 giây hoặc chờ tự thoát sau 1 phút"]] }] }); };
TK.measBefore = function () { return T.measureRA({ title: "Chạy thử máy – đo thông số trước bảo trì", crit: ["R6"], item: "R6", phase: "truoc", hint: "Ghi cột «Trước BT» của Bảng đo thông số bảo trì Room Air: gió vào / ra dàn lạnh, dàn nóng; áp suất đường về đổi psi → kgf/cm² (÷ 14,2); dòng điện; điện áp; mã lỗi; tổng quan. Dàn lạnh bẩn: áp suất về thấp, gió ra rất lạnh; dàn nóng bẩn: dòng cao, gió ra dàn nóng rất nóng." }); };
TK.safety = function () { var L = [["Tắt CB và xác nhận nguồn điện đã ngắt kết nối vào máy", "R7", function (st) { st.cbOff = true; }], ["Khóa CB, dán biển cảnh báo", "R7"],
    ["Che phủ, bảo quản đồ đạc nội thất bằng bạt", "R8"], ["Che phủ sàn, nền nhà bằng bạt", "R8"], ["Đặt tất cả dụng cụ lên giá đỡ bảo vệ; chuẩn bị bao tay, mặt nạ, kính bảo hộ", "R8"]];
  return T.seq({ title: "Chuẩn bị bảo trì – an toàn, che phủ", crit: ["R7", "R8"], hint: "Tắt CB, xác nhận ngắt nguồn → khóa CB, biển cảnh báo → che phủ đồ đạc → che phủ sàn → dụng cụ trên giá đỡ, bảo hộ.",
    scene: function (s, k, st) { sceneBoard(s, "Chuẩn bị bảo trì", short(L), k, { icon: k ? "⚠️" : "🔌" }); if (k >= 1) cbSign(s, 20, 280, true); },
    steps: orderSteps(L, "R7").map(function (x, i) { if (i === 0) x.bad.push(["Chỉ tắt máy bằng remote là đủ", "R7", "Phải tắt CB và xác nhận nguồn đã ngắt"]); return x; }) }); };
/* ===================== Bài 2: dàn lạnh treo tường ===================== */
TK.disDL = function () { var L = [["Dùng bút thử xác nhận dàn lạnh không có điện", "R9"], ["Dùng cả 2 tay kéo tấm mặt nạ trước lên, rút lưới lọc", "R9", function (st) { st.rm.filter = 1; }],
    ["Mở nắp che, tháo 2 đai ốc giữ mặt nạ; tháo 3 móc trên; tháo mặt nạ – đặt úp xuống sàn", "R9", function (st) { st.rm.panel = 1; }],
    ["Rút rắc cắm quạt; che chắn bo mạch và linh kiện điện tại dàn lạnh", "R10", function (st) { st.plug = 1; st.cov.pcb = 1; }],
    ["Tháo cánh đảo gió, motor cánh đảo; tháo ốc trái – phải, gỡ ngàm móc, hạ máng nước ngưng", "R12", function (st) { st.rm.pan = 1; }],
    ["Che chắn áo trùm vệ sinh vào dàn lạnh, đặt xô – không làm ướt tường, xung quanh", "R11", function (st) { st.wrap = 1; }]];
  return T.seq({ title: "Tháo lưới lọc, mặt nạ, máng nước – che chắn dàn lạnh", crit: ["R9", "R10", "R11", "R12"], hint: "Không điện → lưới lọc → mặt nạ (2 đai ốc, 3 móc) → rắc quạt, che bo mạch → máng nước (cánh đảo, motor, ốc, ngàm) → áo trùm.",
    scene: function (s, k, st) { sceneWallBT(s, k, st); },
    steps: orderSteps(L, "R9").map(function (x, i) { if (i === 2) x.bad.push(["Cạy mạnh mặt nạ ra khi chưa tháo 2 đai ốc", "R9", "Tháo 2 đai ốc giữ mặt nạ và 3 móc trên – tránh gãy ngàm"]);
      if (i === 4) x.bad.push(["Tháo máng khi còn gắn motor cánh đảo", "R12", "Tháo motor cánh đảo trước – tránh hỏng, gãy ngàm cánh đảo"]); return x; }) }); };
TK.washParts = function () { return T.multi({ title: "Vệ sinh mặt nạ, lưới lọc, máng nước", crit: ["R13"], hint: "Chọn TẤT CẢ cách làm ĐÚNG (slide «Lưu ý khi vệ sinh mặt nạ và máng nước»).", q: "Khi vệ sinh mặt nạ, lưới lọc, máng nước:",
  makeChoices: function () { return mc([{ t: "Xin phép và xác định khu vực vệ sinh lưới lọc, mặt nạ, máng nước", pick: true }, { t: "Đặt mặt nạ luôn úp xuống sàn, tránh trầy xước bề mặt", pick: true },
    { t: "Sau khi vệ sinh, đặt đúng vị trí và lau khô cẩn thận", pick: true }, { t: "Dọn dẹp lại khu vực vệ sinh sau khi xong", pick: true }, { t: "Mặt nạ: lau bằng khăn ẩm, mềm; chỉ dùng chất tẩy rửa trung tính", pick: true },
    { t: "Đặt mặt nạ ngửa lên sàn gạch để dễ chà", pick: false }, { t: "Dùng chất tẩy mạnh cho mặt nạ sáng bóng", pick: false }], "R13"); },
  after: function (sel, list, st) { st.washed = { filter: 1, panel: 1, pan: 1 }; } }); };
TK.chem = function () { return T.multi({ title: "Chất vệ sinh ABUYUTORI – tách dàn khi quá dơ", crit: ["R14", "R17"], hint: "ABUYUTORI cho dàn bám dầu mỡ; tách dàn trao đổi nhiệt khi nhiều bụi vải, bụi giấy hoặc 2 – 3 năm chưa bảo trì – thu hồi môi chất trước.", q: "Phát biểu nào ĐÚNG?",
  makeChoices: function () { return mc([{ t: "ABUYUTORI giúp dễ vệ sinh dàn lạnh bám dầu mỡ, tăng hiệu suất làm lạnh sau bảo trì", pick: true, item: "R14" },
    { t: "Dàn lạnh ở khu vực nhiều bụi vải, bụi giấy hoặc 2 – 3 năm chưa bảo trì: cần tách dàn trao đổi nhiệt ra vệ sinh", pick: true, item: "R17" },
    { t: "Trước khi tách dàn phải thu hồi môi chất, bịt kín đầu ống nước, ngắt các đầu loe, gỡ hộp giữ ống đồng (2 móc), nâng nhẹ ống", pick: true, item: "R17" },
    { t: "Tách dàn mà không cần thu hồi môi chất, chỉ cần tắt máy", pick: false, item: "R17" }, { t: "ABUYUTORI dùng cho mọi máy, kể cả dàn sạch, xịt thật nhiều", pick: false, item: "R14" }]); } }); };
TK.sprayDL = function () { return T.param({ title: "Vệ sinh dàn trao đổi nhiệt và quạt dàn lạnh bằng bơm áp suất cao", crit: ["R15", "R16"], hint: "Vòi cách dàn 20 – 30 cm, vuông góc, trên xuống, xịt cả dàn chính và phụ; kiểm tra nước máng phụ. Quạt: giữ quạt bằng tay, vòi chậm phải ↔ trái, quay 1/8 vòng sau mỗi lần; xịt lại dàn và quạt 1 lần; không làm rơi đối trọng.",
  fields: [{ k: "d", label: "Khoảng cách đầu vòi – dàn", min: 5, max: 50, step: 1, val: 8, unit: "cm" }, { k: "ang", label: "Góc lệch so với phương vuông góc với dàn", min: 0, max: 60, step: 5, val: 40, unit: "°" },
    { k: "dir", label: "Hướng xịt dàn", type: "select", val: "up", opts: [["up", "Từ dưới lên"], ["down", "Từ trên xuống dưới"]] },
    { k: "all", label: "Phạm vi xịt dàn", type: "select", val: "main", opts: [["main", "Chỉ dàn chính phía trước"], ["both", "Cả dàn chính và dàn phụ, cả khu vực phía sau; kiểm tra nước máng phụ chảy bình thường"]] },
    { k: "fan", label: "Vệ sinh quạt (lồng quạt)", type: "select", val: "free", opts: [["free", "Xịt mạnh cho quạt tự quay nhanh để sạch hết"], ["hold", "Giữ quạt bằng tay, vòi chậm phải ↔ trái, quay 1/8 vòng sau mỗi lần; xịt lại dàn và quạt 1 lần"]] },
    { k: "pcb", label: "Bo mạch dàn lạnh", type: "select", val: "no", opts: [["no", "Không cần che, đã tắt CB"], ["yes", "Đã che chắn khu vực bo mạch"]] }],
  scene: sceneSprayRA,
  check: function (v, st) { var e = []; if (v.d < 20 || v.d > 30) e.push(["R15", "Khoảng cách " + v.d + " cm – yêu cầu 20 – 30 cm"]); if (v.ang > 10) e.push(["R15", "Góc xịt phải vuông góc với dàn trao đổi nhiệt"]);
    if (v.dir !== "down") e.push(["R15", "Hướng xịt từ trên xuống dưới"]); if (v.all !== "both") e.push(["R15", "Xịt cả dàn chính và phụ, khu vực phía sau; kiểm tra nước máng phụ"]);
    if (v.fan !== "hold") e.push(["R16", "Giữ quạt khi xịt, tránh quạt quay quá nhanh, lưu ý đối trọng trên quạt"]); if (v.pcb !== "yes") e.push(["R10", "Che chắn khu vực bo mạch dàn lạnh khi xịt"]);
    if (e.length && st.penalize) st.leftDL = 1; if (!e.length) st.cleanDL = 1; return e; } }); };
TK.drain = function () { return T.seq({ title: "Kiểm tra, vệ sinh đường ống nước xả", crit: ["R18"], hint: "Sau khi vệ sinh quạt và dàn: dùng nước áp lực thông ống nước xả khoảng 1 phút; quan sát lưu lượng nước thoát ra bên ngoài; kiểm tra rò rỉ quanh dàn lạnh và ống.",
  scene: function (s, k) { sceneBoard(s, "Đường ống nước xả", ["Thông ống bằng nước áp lực ~1 phút", "Quan sát lưu lượng nước thoát ra ngoài", "Kiểm tra rò rỉ quanh dàn lạnh, ống thoát"], k, { icon: "💧" }); },
  steps: [{ q: "Thời điểm và cách thông ống nước xả:", ok: "Sau khi vệ sinh quạt và dàn – dùng nước áp lực thông ống khoảng 1 phút", bad: [["Trước khi xịt dàn, thổi bằng miệng", "R18", "Thông ống sau khi vệ sinh quạt, dàn – dùng nước áp lực ~1 phút"]] },
    { ok: "Quan sát, kiểm tra lưu lượng nước thoát ra từ bên ngoài đường ống", bad: [["Không cần ra ngoài kiểm tra", "R18", "Phải quan sát lưu lượng nước thoát ra bên ngoài"]] },
    { ok: "Kiểm tra xung quanh dàn lạnh và đường ống thoát nước có rò rỉ ra ngoài không", bad: [["Bỏ qua vì chưa thấy nước nhỏ giọt", "R18", "Kiểm tra rò rỉ quanh dàn lạnh và ống thoát"]] }] }); };
TK.steam = function () { return T.param({ title: "Khử trùng dàn lạnh bằng hơi nước nóng", crit: ["R19"], hint: "Lau khô nước trên dàn trước; châm 1 lít nước, cấp nguồn, chờ ~2 phút máy đun; xịt đều từ trên xuống, phải sang trái, vòi áp sát dàn, di chuyển chậm (~30 giây từ trên xuống). Nước nóng 80 °C tiếp xúc > 10 phút hiệu quả chống vi-rút.",
  fields: [{ k: "dry", label: "Trước khi xịt hơi nóng", type: "select", val: "", opts: [["", "— chọn —"], ["wet", "Xịt ngay khi dàn còn ướt"], ["dry", "Dùng khăn khô thấm nước trên bề mặt dàn"]] },
    { k: "w", label: "Lượng nước châm vào máy xịt hơi nước", min: .2, max: 3, step: .1, val: .5, unit: "lít", dp: 1 }, { k: "t", label: "Thời gian chờ máy đun tạo hơi", min: 0, max: 10, step: .5, val: .5, unit: "phút", dp: 1 },
    { k: "how", label: "Cách xịt", type: "select", val: "", opts: [["", "— chọn —"], ["far", "Đứng xa 30 cm, quét nhanh"], ["ok", "Vòi áp sát dàn, từ trên xuống, phải sang trái, di chuyển chậm (~30 giây từ trên xuống)"]] }],
  scene: function (s, v, st) { sceneWallBT(s, 6, st); txt(s, 320, 240, "Máy xịt hơi nước: " + fmt(v.w, 1) + " lít · chờ " + fmt(v.t, 1) + " phút", { anchor: "middle", fs: 13, fw: "bold", fill: "#0a4f8c" }); },
  check: function (v) { var e = []; if (v.dry !== "dry") e.push(["R19", "Lau khô nước trên dàn trước để hơi nóng hiệu quả nhất"]); if (Math.abs(v.w - 1) > .15) e.push(["R19", "Châm khoảng 1 lít nước vào máy xịt hơi nước"]);
    if (v.t < 2) e.push(["R19", "Chờ khoảng 2 phút để máy đun và tạo hơi nước nóng"]); if (v.how !== "ok") e.push(["R19", "Vòi áp sát dàn, xịt đều trên xuống, phải sang trái, di chuyển chậm"]); return e; } }); };
TK.reDL = function () { var L = [["Lau khô dàn, phụ kiện, quạt dàn lạnh; tháo áo trùm", "R20", function (st) { st.wrap = 0; }],
    ["Gắn motor, cánh đảo vào máng nước, kiểm tra kẹt, cong vênh; gắn máng đúng ốc, khớp ngàm", "R20", function (st) { st.rm.pan = 0; }],
    ["Dùng tay quay quạt xác nhận lắp máng bình thường; tra mỡ đầu trục quạt bên trái; đủ miếng cân bằng động", "R20"],
    ["Kiểm tra han rỉ, ôxi hóa; dùng cọ khô vệ sinh bo mạch; cắm lại rắc (quạt, motor cánh đảo, cảm biến); gắn nắp chụp", "R21", function (st) { st.cov.pcb = 0; st.plug = 0; }],
    ["Dùng vít siết đủ lực dây nguồn, dây khiển 1-2-3 theo thông số nhà sản xuất", "R21"], ["Gắn lại mặt nạ, phin lọc, nắp điện", "R22", function (st) { st.rm.panel = 0; st.rm.filter = 0; }],
    ["Kiểm tra tổng quan: cánh đảo, quạt quay bình thường; ngàm khớp; đủ ốc; mắt thần đúng vị trí, không bị che; sạch; chắc chắn", "R22"]];
  return T.seq({ title: "Lắp lại dàn lạnh – bo mạch – kiểm tra tổng quan", crit: ["R20", "R21", "R22"], hint: "Lau khô → máng nước + motor cánh đảo → quay quạt, tra mỡ trục trái → bo mạch, rắc cắm → siết dây 1-2-3 → mặt nạ, phin lọc → kiểm tra tổng quan.",
    scene: function (s, k, st) { sceneWallBT(s, k, st); },
    steps: orderSteps(L, "R20").map(function (x, i) { if (i === 3) x.bad.push(["Lau bo mạch bằng khăn ẩm", "R21", "Dùng cọ khô vệ sinh bo mạch"]); if (i === 6) x.bad.push(["Mắt thần thụt vào trong cũng được", "R22", "Mắt thần không bị che, không thụt vào bên trong"]); return x; }) }); };
/* ===================== Bài 3: dàn nóng ===================== */
TK.disDN = function () { var L = [["Dùng bút thử / đồng hồ kiểm tra vỏ máy, vị trí kết nối điện – chắc chắn dàn nóng không có điện", "R23"],
    ["Che chắn khu vực; chụp hình (nếu khách cho phép) / báo cáo tài sản xung quanh; lót sàn, di dời vật cản khi được phép", "R24"],
    ["Tháo nắp trên", "R25", function (st) { st.dn.top = 1; }], ["Tháo nắp che cánh quạt", "R25", function (st) { st.dn.guard = 1; }], ["Tháo vỏ trước", "R25", function (st) { st.dn.front = 1; }],
    ["Dùng cờ lê 10 mm tháo đai ốc quạt dàn nóng (chú ý trục vát), đặt gọn tránh trầy", "R25", function (st) { st.dn.fan = 1; }],
    ["Che chắn bo mạch, linh kiện điện", "R26", function (st) { st.cov.pcb = 1; }], ["Che chắn khoang máy nén", "R26", function (st) { st.cov.comp = 1; }], ["Che chắn motor quạt (đầu trục cốt)", "R26", function (st) { st.cov.motor = 1; }]];
  return T.seq({ title: "An toàn – tháo vỏ, quạt và che chắn dàn nóng", crit: ["R23", "R24", "R25", "R26"], hint: "Không điện → che chắn, chụp hình → nắp trên → nắp che cánh quạt → vỏ trước → quạt (cờ lê 10 mm) → che bo mạch, máy nén, motor.",
    scene: function (s, k, st) { sceneOutdoorBT(s, k, st, ["Dàn nóng RKC25 – trước khi tháo", "Đã kiểm tra không còn điện", "Đã che chắn khu vực", "Đã tháo nắp trên", "Đã tháo nắp che cánh quạt", "Đã tháo vỏ trước", "Đã tháo quạt dàn nóng", "Đã che chắn bo mạch", "Đã che chắn máy nén", "Đã che chắn motor quạt"][Math.min(9, k)]); },
    steps: orderSteps(L, "R25").map(function (x, i) { if (i === 0) x.bad.push(["Đã tắt CB trong nhà nên không cần kiểm tra", "R23", "Phải kiểm tra chắc chắn dàn nóng không có điện"]); return x; }) }); };
TK.sprayDN = function () { return T.param({ title: "Vệ sinh dàn trao đổi nhiệt, quạt, vỏ dàn nóng", crit: ["R27"], hint: "Xịt từ bên trong ra ngoài trước (trên xuống) đến khi sạch, sau đó xịt từ ngoài vào; lặp lại đến khi sạch hoàn toàn; xịt cả tấm đế, cánh quạt, vỏ máy; dòng nước nhẹ nhàng, không quá mạnh làm biến dạng cánh tản nhiệt.",
  fields: [{ k: "dir", label: "Hướng xịt", type: "select", val: "o", opts: [["o", "Chỉ xịt từ ngoài vào"], ["i", "Chỉ xịt từ trong ra"], ["io", "Trong ra ngoài trước (trên xuống), sau đó ngoài vào; lặp lại đến khi sạch"]] },
    { k: "all", label: "Phạm vi", type: "select", val: "coil", opts: [["coil", "Chỉ dàn trao đổi nhiệt"], ["all", "Dàn, tấm đế, cánh quạt và vỏ máy"]] },
    { k: "p", label: "Lực nước", type: "select", val: "max", opts: [["max", "Mạnh nhất có thể cho nhanh sạch"], ["mid", "Vừa phải, dòng nhẹ – không làm biến dạng cánh tản nhiệt"]] }],
  scene: function (s, v, st) { sceneOutdoorBT(s, 9, st, v.dir === "io" ? "① Trong → ngoài (trên xuống)   ② Ngoài → trong" : v.dir === "i" ? "Chỉ xịt trong → ngoài" : "Chỉ xịt ngoài → trong"); if (v.p === "max") txt(s, 320, 70, "⚠ Lực nước quá mạnh – biến dạng cánh tản nhiệt", { anchor: "middle", fs: 12, fill: C.bad, fw: "bold" }); },
  check: function (v, st) { var e = []; if (v.dir !== "io") e.push(["R27", "Xịt trong ra ngoài trước, sau đó ngoài vào, lặp lại đến khi sạch"]); if (v.all !== "all") e.push(["R27", "Xịt cả tấm đế dàn nóng, cánh quạt và vỏ máy"]);
    if (v.p !== "mid") e.push(["R27", "Dòng nước vừa phải – quá mạnh làm biến dạng cánh tản nhiệt"]); if (e.length && st.penalize) st.leftDN = 1; if (!e.length) st.cleanDN = 1; return e; } }); };
TK.reDN = function () { var L = [["Cọ khô vệ sinh bo mạch, khăn vệ sinh phụ kiện; lau khô đầu trục cốt motor quạt (bôi dầu tùy loại quạt)", "R28", function (st) { st.cov = {}; }],
    ["Kiểm tra, cắm lại rắc cắm (quạt, van tiết lưu, cảm biến) không lỏng, không hư; gắn nắp chụp, vỏ che bo mạch", "R28"],
    ["Gắn quạt đúng ốc / vít, khung đỡ; quay kiểm tra kẹt, cứng, vênh, kêu, mất thăng bằng", "R29", function (st) { st.dn.fan = 0; }],
    ["Gắn lại linh kiện, vỏ máy; quay lại quạt – không kẹt, không cạ khung; kiểm tra ốc chân đế", "R29", function (st) { st.dn = {}; }],
    ["Kiểm tra dây kết nối: dây nguồn, dây tín hiệu chắc chắn vào domino, không lỏng, đứt gãy", "R30"], ["Kiểm tra dây te (tiếp đất) dàn nóng, chất lượng CB cấp nguồn, nẹp giữ dây điện", "R30"]];
  return T.seq({ title: "Bo mạch, lắp quạt, vỏ – kiểm tra dây kết nối dàn nóng", crit: ["R28", "R29", "R30"], hint: "Bo mạch, trục quạt → rắc cắm → gắn quạt, quay thử → gắn vỏ, quay lại, ốc chân → dây kết nối domino → dây te, CB, nẹp giữ dây.",
    scene: function (s, k, st) { sceneOutdoorBT(s, 9, st, ["Sau khi xịt rửa – dàn sạch", "Đã vệ sinh bo mạch, trục quạt", "Đã cắm lại rắc, gắn nắp chụp", "Đã gắn quạt, quay thử", "Đã gắn vỏ, ốc chân chắc chắn", "Domino chắc chắn", "Dây te, CB, nẹp giữ dây đạt"][Math.min(6, k)]); },
    steps: orderSteps(L, "R28").map(function (x, i) { if (i === 5) x.bad = [["Dây te không cần kiểm tra", "R30", "Kiểm tra dây te dàn nóng có được kết nối hay không"]]; return x; }) }); };
/* ===================== Bài 4: sau bảo trì ===================== */
TK.powerOn = function () { var L = [["Thông báo cho mọi người xung quanh trước khi bật nguồn", "R31"], ["Tay khô, dùng tay phải mở CB", "R31", function (st) { st.cbOff = false; }],
    ["Kiểm tra đủ điện áp cấp nguồn cho máy (dàn nóng hoặc dàn lạnh)", "R31"], ["Vận hành, cài đặt, kiểm tra chức năng (tốc độ quạt, cánh đảo gió…) trong 15 phút hoạt động", "R31"],
    ["Kiểm tra remote: chức năng bình thường, màn hình mất nét, mờ; dùng khăn vệ sinh remote", "R31"]];
  return T.seq({ title: "Cấp điện lại – vận hành – kiểm tra remote", crit: ["R31"], hint: "Báo người xung quanh → tay khô, tay phải bật CB → điện áp → vận hành 15 phút → kiểm tra, vệ sinh remote.",
    scene: function (s, k) { sceneBoard(s, "Bước 11 – kiểm tra chức năng", short(L), k, { icon: "⚡" }); cbSign(s, 20, 280, k < 2); },
    steps: orderSteps(L, "R31").map(function (x, i) { if (i === 1) x.bad.push(["Tay còn ướt sau khi rửa dàn, bật nhanh", "R31", "Tay khô, dùng tay phải mở CB"]); return x; }) }); };
TK.measAfter = function () { return T.measureRA({ title: "Vận hành – đo thông số sau bảo trì", crit: ["R32"], item: "R32", phase: "sau", hint: "Ghi cột «Sau BT» của Bảng đo thông số bảo trì Room Air, so sánh với «Trước BT»; áp suất đổi psi → kgf/cm² (÷ 14,2). Bảng đo đầy đủ in ở cuối báo cáo kết quả." }); };
TK.other = function () { return T.multi({ title: "Các kiểm tra khác sau bảo trì", crit: ["R33", "R34"], hint: "Chọn TẤT CẢ việc ĐÚNG.", q: "Sau khi vận hành và đo thông số:",
  makeChoices: function () { return mc([{ t: "Thu hồi môi chất trên dây đồng hồ đúng kỹ thuật (tiêu chuẩn Daikin)", pick: true, item: "R33" },
    { t: "Kiểm tra ống thoát nước: đầu cuối không ngập trong nước, ống dốc xuống, không bẫy võng; tư vấn nếu lắp chưa phù hợp", pick: true, item: "R33" },
    { t: "Kiểm tra rò rỉ môi chất tại vị trí kết nối, đầu van dịch vụ; kiểm tra rò rỉ điện; gắn lại nắp chụp", pick: true, item: "R33" },
    { t: "Thiết lập lại nhiệt độ, chức năng và trạng thái bật / tắt CB như trước khi nhận máy", pick: true, item: "R34" }, { t: "Dọn dẹp sạch sẽ, thu xếp dụng cụ, đặt lại nội thất đã xin phép di dời", pick: true, item: "R34" },
    { t: "Tháo dây đồng hồ, xả phần gas trong dây ra ngoài", pick: false, item: "R33" }, { t: "Để đầu ống nước xả ngập trong xô nước cho êm", pick: false, item: "R33" }]); } }); };
TK.remote = function () { return T.multi({ title: "Hướng dẫn remote ARC480A47 (FTKC25/35)", crit: ["R35"], hint: "Chọn TẤT CẢ cặp nút – chức năng ĐÚNG (slide «FTKC / ATKC – Chức năng điều khiển»).", q: "Cặp nút – chức năng nào đúng?",
  makeChoices: function () { return mc([{ t: "ECONO – chế độ tiết kiệm điện (giới hạn dòng, tránh quá tải cầu dao)", pick: true }, { t: "POWERFUL – làm lạnh nhanh Inverter (20 phút)", pick: true },
    { t: "SENSOR – mắt thần thông minh: không có người 20 phút, tự chỉnh cài đặt tiết kiệm điện", pick: true }, { t: "MOLD – chống ẩm mốc: sau khi tắt, chạy quạt làm khô dàn lạnh", pick: true },
    { t: "COMFORT – luồng gió dễ chịu: làm lạnh cánh đảo hướng lên", pick: true }, { t: "CHILD LOCK – khóa trẻ em (model 25, 35)", pick: true },
    { t: "QUIET – tăng tốc quạt tối đa", pick: false }, { t: "CANCEL – tắt máy ngay lập tức", pick: false }], "R35"); } }); };
TK.advice = function () { return T.multi({ title: "Tư vấn sử dụng điều hòa hiệu quả, tiết kiệm năng lượng", crit: ["R35"], hint: "Chọn TẤT CẢ lời tư vấn ĐÚNG theo tài liệu «Cách sử dụng điều hòa không khí giúp tiết kiệm năng lượng».", q: "Tư vấn nào đúng?",
  makeChoices: function () { return mc([{ t: "Cài nhiệt độ làm lạnh 26 ~ 28 °C (sưởi 20 ~ 24 °C); tăng 1 °C tiết kiệm điện đáng kể", pick: true }, { t: "Để tốc độ quạt tự động (Auto)", pick: true },
    { t: "Cánh đảo hướng lên trên hoặc thổi ngang; kết hợp quạt hướng lên trần để tuần hoàn gió", pick: true }, { t: "Ra ngoài dưới 30 phút thì để máy tiếp tục chạy; không bật tắt liên tục", pick: true },
    { t: "Thông gió (mở cửa sổ) trước khi bật máy khi phòng còn nóng", pick: true }, { t: "Vệ sinh lưới lọc thường xuyên (hàng tuần nếu có thể); dàn nóng ở bóng râm, cách tường, thông thoáng", pick: true },
    { t: "Để quạt tốc độ thấp nhất cho đỡ tốn điện", pick: false }, { t: "Phòng đủ lạnh thì tắt, nóng lại bật để tiết kiệm", pick: false }], "R35"); } }); };
TK.handover = function () { var L = [["Bật máy chạy thử, quan sát một thời gian; báo cáo tình trạng máy", "R36"], ["Nhập thông số vận hành, hình ảnh máy, phiếu công tác trên app Daikin", "R36"],
    ["Tư vấn khách hàng sử dụng app dịch vụ Daikin", "R36"], ["Ký nhận bàn giao, chào khách hàng và ra về", "R36"]];
  return T.seq({ title: "Bàn giao máy, gửi báo cáo cho khách hàng", crit: ["R36"], hint: "Chạy thử, báo cáo → nhập thông số trên app → tư vấn app → ký nhận, chào khách.",
    scene: function (s, k) { sceneBoard(s, "Bước 15 – bàn giao", short(L), k, { icon: "📱", icon2: "🤝" }); },
    steps: orderSteps(L, "R36").map(function (x, i) { if (i === 3) x.bad = [["Ra về không cần khách ký nhận", "R36", "Phải ký nhận bàn giao"]]; return x; }) }); };
/* ---------- Cấu hình bài ---------- */
var MODS = {};
function stInit(o) { return function () { return Object.assign({ rm: {}, dn: {}, cov: {}, dirt: ["dl", "dn", "both"][Math.floor(Math.random() * 3)], cbOff: false }, o || {}); }; }
MODS.cb = function () { return { title: "Mô phỏng – Chuẩn bị, kiểm tra trước bảo trì", sub: "Bài 1 · Bước 1 – 2 · FTKC25 / RKC25", items: items(rng(1, 8)), state: stInit(), tasks: [TK.contact(), TK.tools(), TK.precheck(), TK.errcode(), TK.measBefore(), TK.safety()] }; };
MODS.dl = function () { return { title: "Mô phỏng – Bảo trì dàn lạnh treo tường", sub: "Bài 2 · Bước 3 – 7", items: items(rng(9, 22)), state: stInit({ cbOff: true }), tasks: [TK.disDL(), TK.washParts(), TK.chem(), TK.sprayDL(), TK.drain(), TK.steam(), TK.reDL()] }; };
MODS.dn = function () { return { title: "Mô phỏng – Bảo trì dàn nóng", sub: "Bài 3 · Bước 8 – 10 · RKC25", items: items(rng(23, 30)), state: stInit({ cbOff: true }), tasks: [TK.disDN(), TK.sprayDN(), TK.reDN()] }; };
MODS.sau = function () { return { title: "Mô phỏng – Sau bảo trì, tư vấn, bàn giao", sub: "Bài 4 · Bước 11 – 15 · remote ARC480A47", items: items(rng(31, 36)), state: stInit({ cbOff: true }), tasks: [TK.powerOn(), TK.measAfter(), TK.other(), TK.remote(), TK.advice(), TK.handover()] }; };
MODS.final = function () { return { title: "THI TỔNG HỢP – Bảo trì máy Room Air 15 bước", sub: "FTKC25 / RKC25 · 36 tiêu chí – 100 điểm · không gợi ý", mode: "exam", limit: 60, items: items(rng(1, 36)), state: stInit({ penalize: true }),
  tasks: [TK.contact(), TK.tools(), TK.precheck(), TK.errcode(), TK.measBefore(), TK.safety(), TK.disDL(), TK.washParts(), TK.chem(), TK.sprayDL(), TK.drain(), TK.steam(), TK.reDL(), TK.disDN(), TK.sprayDN(), TK.reDN(), TK.powerOn(), TK.measAfter(), TK.other(), TK.remote(), TK.advice(), TK.handover()] }; };
