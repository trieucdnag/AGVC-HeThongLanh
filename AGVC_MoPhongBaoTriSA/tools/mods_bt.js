/* Định nghĩa các bài mô phỏng bảo trì máy SkyAir theo «Tài liệu hướng dẫn bảo trì điều hòa không khí Sky Air – 14 bước bảo trì Daikin».
   Tiêu chí B1 – B36 (100 điểm) do Bộ môn Điện lạnh xây dựng từ tài liệu. Máy mẫu: dàn lạnh cassette + dàn nóng RZF71 (R32). */
"use strict";
var R32 = window.LDRA_R32;
var D = {
  B1: ["Liên hệ khách hàng: giới thiệu, xác nhận số lượng – địa chỉ, tình trạng máy, thời gian dự kiến", 2, "Chuẩn bị – kiểm tra trước bảo trì (bước 1)"],
  B2: ["Chuẩn bị dụng cụ đồ nghề phù hợp (bơm cao áp có aptomat chống rò, thang có đệm cao su…)", 2, "Chuẩn bị – kiểm tra trước bảo trì (bước 1)"],
  B3: ["Trang bị bảo hộ: nón cài quai, áo phản quang, giày, găng tay, kính, dây an toàn", 2, "Chuẩn bị – kiểm tra trước bảo trì (bước 1)"],
  B4: ["Kiểm tra trực quan, lắng nghe khách hàng; xác định CB, nguồn điện cho bơm, nguồn nước", 3, "Chuẩn bị – kiểm tra trước bảo trì (bước 1)"],
  B5: ["Kiểm tra cách điện, chạy làm lạnh, kiểm tra chức năng điều khiển; ghi / chụp trạng thái điều khiển và CB", 3, "Chuẩn bị – kiểm tra trước bảo trì (bước 1)"],
  B6: ["Xem thông số cảm biến trên điều khiển (BRC1C: mã 41; BRC1E: chế độ giám sát)", 3, "Chuẩn bị – kiểm tra trước bảo trì (bước 1)"],
  B7: ["Kiểm tra mã lỗi trên điều khiển không dây / có dây", 2, "Chuẩn bị – kiểm tra trước bảo trì (bước 1)"],
  B8: ["Đo thông số trước bảo trì, ghi Bảng đo thông số bảo trì (mẫu Daikin), nhận định, thông báo khách hàng", 4, "Chuẩn bị – kiểm tra trước bảo trì (bước 1)"],
  B9: ["Tắt CB, treo biển cảnh báo, kiểm tra chắc chắn không còn điện", 4, "An toàn – bảo vệ tài sản (bước 1 – 2)"],
  B10: ["Che phủ đồ đạc, sàn nhà; đặt dụng cụ trên bạt; đặt biển báo khu vực", 2, "An toàn – bảo vệ tài sản (bước 1 – 2)"],
  B11: ["Tháo lưới lọc, mặt nạ đúng cách (chốt, 4 nắp góc, giắc cánh đảo); đặt nơi bằng phẳng đã che chắn", 3, "Bảo trì dàn lạnh (bước 3 – 6)"],
  B12: ["Tháo hộp điều khiển: ghi nhớ vị trí dây, rút giắc X15A, X18A, X20A, X25A", 3, "Bảo trì dàn lạnh (bước 3 – 6)"],
  B13: ["Xả đáy nước ngưng vào xô, tháo máng nước ngưng", 2, "Bảo trì dàn lạnh (bước 3 – 6)"],
  B14: ["Tháo quạt (đai ốc, giá đỡ), không tháo ốc cân bằng động, che chắn motor quạt", 3, "Bảo trì dàn lạnh (bước 3 – 6)"],
  B15: ["Che chắn kín dàn lạnh bằng áo trùm, chuẩn bị dụng cụ chứa nước", 2, "Bảo trì dàn lạnh (bước 3 – 6)"],
  B16: ["Vệ sinh lưới lọc, mặt nạ, máng nước, cánh quạt đúng lưu ý", 3, "Bảo trì dàn lạnh (bước 3 – 6)"],
  B17: ["Xịt dàn lạnh: cách 10 – 15 cm, vuông góc, từ trên xuống, chỉnh lực nước phù hợp", 4, "Bảo trì dàn lạnh (bước 3 – 6)"],
  B18: ["Vệ sinh bơm nước ngưng, van phao, đường ống xả; kiểm tra máng nước", 3, "Bảo trì dàn lạnh (bước 3 – 6)"],
  B19: ["Lau khô; lắp lại theo thứ tự ngược; quay quạt bằng tay; tra mỡ trục; lắp nút xả đáy", 4, "Bảo trì dàn lạnh (bước 3 – 6)"],
  B20: ["Vệ sinh PCB bằng cọ khô, cắm lại giắc, siết lại dây nguồn – dây tín hiệu 1-2-3", 3, "Bảo trì dàn lạnh (bước 3 – 6)"],
  B21: ["Kiểm tra tổng quan dàn lạnh: cánh đảo, ngàm, ốc vít, cân bằng, độ hở mặt nạ, sạch trần", 2, "Bảo trì dàn lạnh (bước 3 – 6)"],
  B22: ["Bảo trì dàn lạnh giấu trần nối ống gió, áp trần, tủ đứng đúng đặc điểm", 3, "Bảo trì dàn lạnh (bước 3 – 6)"],
  B23: ["Kiểm tra chắc chắn dàn nóng không có điện (bút thử / đồng hồ)", 2, "Bảo trì dàn nóng (bước 7 – 9)"],
  B24: ["Che chắn khu vực, chụp hình / báo cáo tài sản xung quanh (khi được phép)", 2, "Bảo trì dàn nóng (bước 7 – 9)"],
  B25: ["Tháo đúng thứ tự: nắp trên – nắp che cánh quạt – vỏ trước – quạt (cờ lê 10 mm, đánh dấu)", 3, "Bảo trì dàn nóng (bước 7 – 9)"],
  B26: ["Che chắn khoang máy nén, bo mạch, linh kiện điện, motor quạt (đầu trục)", 3, "Bảo trì dàn nóng (bước 7 – 9)"],
  B27: ["Xịt dàn nóng: ≤ 600 PSI, cách > 1,5 m (micro channel), góc ≤ 25°, trong ra ngoài rồi ngoài vào", 4, "Bảo trì dàn nóng (bước 7 – 9)"],
  B28: ["Lau khô, vệ sinh bo mạch, kiểm tra giắc (quạt, van tiết lưu, cảm biến), siết dây", 2, "Bảo trì dàn nóng (bước 7 – 9)"],
  B29: ["Lắp quạt, quay kiểm tra, gắn vỏ; kiểm tra khung đỡ, siết ốc chân dàn nóng", 3, "Bảo trì dàn nóng (bước 7 – 9)"],
  B30: ["Báo người xung quanh, tay khô, tay phải đóng CB; kiểm tra điện áp nguồn", 3, "Sau bảo trì (bước 10 – 14)"],
  B31: ["Vận hành 15 phút, kiểm tra chức năng máy và điều khiển", 2, "Sau bảo trì (bước 10 – 14)"],
  B32: ["Đo thông số sau bảo trì, ghi cột Sau BT, so sánh với Trước BT, kết luận", 4, "Sau bảo trì (bước 10 – 14)"],
  B33: ["Kiểm tra thoát nước ngưng, rò rỉ ga, rò rỉ điện; thu hồi môi chất trên dây đồng hồ; gắn nắp chụp", 3, "Sau bảo trì (bước 10 – 14)"],
  B34: ["Cài đặt lại tín hiệu lọc (2 500 giờ) trên điều khiển", 2, "Sau bảo trì (bước 10 – 14)"],
  B35: ["Dọn dẹp, lau khô khu vực, đặt lại nội thất", 2, "Sau bảo trì (bước 10 – 14)"],
  B36: ["Báo cáo công việc, tư vấn sử dụng, ký nhận bàn giao", 3, "Sau bảo trì (bước 10 – 14)"]
};
function items(list) { return list.map(function (k) { return [k, k.replace("B", "") + ". " + D[k][0], D[k][1], D[k][2]]; }); }
function rng(a, b) { var r = []; for (var i = a; i <= b; i++) r.push("B" + i); return r; }
/* bước sắp xếp: list [[text, item, after?]] → steps; phương án sai = các bước phía sau */
function orderSteps(list, item, q) { return list.map(function (p, i) { var later = list.slice(i + 1).slice(0, 3);
  return { q: q || "Thao tác tiếp theo:", ok: p[0], after: p[2], bad: later.map(function (x) { return [x[0], p[1] || item, "Sai thứ tự – trước đó phải: " + p[0]]; }).concat(p[3] || []) }; }); }
var TK = {};
/* ===================== Bài 1: chuẩn bị – kiểm tra trước – an toàn ===================== */
TK.contact = function () { var L = ["Giới thiệu: ai, từ đâu đến, mục đích", "Xác nhận số lượng máy, địa chỉ", "Hỏi tình trạng, trạng thái máy (độ cao, lưu ý)", "Thông báo thời gian dự kiến thực hiện"];
  return T.seq({ title: "Liên hệ khách hàng trước khi tới công trình", crit: ["B1"], hint: "4 nội dung: giới thiệu – xác nhận số lượng, địa chỉ – tình trạng máy (độ cao, lưu ý) – thời gian dự kiến.",
    scene: function (s, k) { sceneBoard(s, "Gọi điện cho khách hàng", L, k, { icon: "📞", icon2: "🏢" }); },
    steps: [{ q: "Mở đầu cuộc gọi:", ok: "Giới thiệu bản thân: là ai, từ đơn vị nào, gọi để làm gì", bad: [["Hỏi ngay địa chỉ rồi cúp máy", "B1", "Phải giới thiệu: ai, từ đâu đến, mục đích"]] },
      { ok: "Xác nhận thông tin số lượng máy cần bảo trì, địa chỉ", bad: [["Đến nơi rồi mới hỏi có bao nhiêu máy", "B1", "Xác nhận số lượng, địa chỉ trước khi đến"]] },
      { ok: "Hỏi tình trạng cần thực hiện, trạng thái máy: độ cao lắp đặt, các lưu ý", bad: [["Không cần hỏi, máy nào cũng như nhau", "B1", "Độ cao, tình trạng máy quyết định dụng cụ (thang, giàn giáo, bơm)"]] },
      { ok: "Thông báo khách hàng thời gian dự kiến thực hiện", bad: [["Hẹn «khi nào rảnh sẽ ghé»", "B1", "Thông báo thời gian dự kiến cụ thể"]] }] }); };
TK.tools = function () { return T.multi({ title: "Chuẩn bị dụng cụ đồ nghề", crit: ["B2"], hint: "Chọn TẤT CẢ dụng cụ, cách chuẩn bị ĐÚNG theo danh mục dụng cụ bảo trì của Daikin.", q: "Chuẩn bị đúng cho ca bảo trì cassette + RZF71:",
  choices: [{ t: "Bơm cao áp 15 ~ 25 kgf/cm² có aptomat chống rò, có carte che bộ phận chuyển động, chân đế đệm cao su", pick: true },
    { t: "Thang còn sử dụng tốt, chân có đệm cao su", pick: true }, { t: "Áo trùm rửa máy, ni-lông che phủ, tấm bạt lót nền, xô đựng nước", pick: true },
    { t: "Lược chải cánh nhôm, chổi cọ, khăn lau, bình xịt RP7", pick: true }, { t: "Đồng hồ đo điện, ampe kìm, nhiệt kế, đồng hồ gas + dây phù hợp", pick: true },
    { t: "Máy phun hơi nước nóng, béc phun chuyên dụng", pick: true },
    { t: "Dùng bơm cao áp loại không có aptomat chống rò cho rẻ", pick: false }, { t: "Mượn thang nhôm của khách, chân trơn không đệm", pick: false }],
  makeChoices: function () { return this.choices.map(function (c) { c.item = "B2"; c.why = (c.pick ? "Bỏ sót: " : "Chọn sai: ") + c.t; return c; }); } }); };
TK.ppe = function () { return T.multi({ title: "Trang bị bảo hộ lao động", crit: ["B3"], hint: "Nón bảo hộ cài quai, áo phản quang, giày bảo hộ, găng tay, kính bảo hộ, dây an toàn khi làm trên cao.", q: "Chọn TẤT CẢ trang bị bảo hộ cần có:",
  makeChoices: function () { return [{ t: "Nón bảo hộ cài quai", pick: true }, { t: "Áo phản quang / áo bảo hộ", pick: true }, { t: "Giày bảo hộ", pick: true }, { t: "Găng tay", pick: true }, { t: "Kính bảo hộ, mặt nạ khi xịt rửa", pick: true },
    { t: "Dây an toàn khi làm việc trên cao", pick: true }, { t: "Dép lê cho dễ leo thang", pick: false }, { t: "Mũ lưỡi trai thay nón bảo hộ", pick: false }].map(function (c) { c.item = "B3"; c.why = (c.pick ? "Bỏ sót: " : "Chọn sai: ") + c.t; return c; }); } }); };
TK.precheck = function () { var L = [["Kiểm tra trực quan DN, DL, điều khiển, bơm nước xả, rung ồn; lắng nghe khách hàng về hiện trạng máy", "B4"],
    ["Xác định vị trí CB cùng khách hàng – CB khi tắt không ảnh hưởng thiết bị khác (máy tính, camera…)", "B4"], ["Xác nhận vị trí nguồn điện cho bơm, máy xịt hơi nước", "B4"],
    ["Xác định nguồn nước và vị trí vệ sinh mặt nạ, máng nước ngưng", "B4"], ["Kiểm tra độ cách điện dàn nóng – dàn lạnh trước khi thao tác", "B5"], ["Cho máy vận hành ở chế độ làm lạnh", "B5"],
    ["Kiểm tra trực quan dàn lạnh: mùi hôi, tiếng ồn bất thường, rò rỉ nước", "B5"], ["Dùng điều khiển kiểm tra chức năng: tốc độ quạt, cánh đảo gió", "B5"], ["Ghi chú / chụp lại trạng thái điều khiển và CB", "B5"]];
  return T.seq({ title: "Thông tin và kiểm tra máy trước khi bảo trì", crit: ["B4", "B5"], hint: "Trực quan – CB – nguồn điện cho bơm – nguồn nước – cách điện – chạy làm lạnh – trực quan DL – chức năng điều khiển – ghi / chụp trạng thái điều khiển và CB.",
    scene: function (s, k) { sceneBoard(s, "Kiểm tra trước khi bảo trì", L.map(function (x) { return x[0].length > 46 ? x[0].slice(0, 44) + "…" : x[0]; }), k, { icon: "🔍" }); },
    steps: orderSteps(L, "B4").map(function (st, i) { if (i === 8) st.bad = [["Không cần ghi lại, nhớ là được", "B5", "Phải ghi chú hoặc chụp lại trạng thái điều khiển và CB trước khi bảo trì"]]; if (i === 4) st.bad = st.bad.concat([["Bỏ qua kiểm tra cách điện vì máy vẫn chạy", "B5", "Kiểm tra độ cách điện DN – DL trước khi thao tác"]]); return st; }) }); };
TK.sensorC = function () { var scr = [["BRC1C – Chế độ bình thường", "  COOL  26°C", "  FAN ▮▮"], ["Chế độ cài đặt", "  MODE NO. 10", "  FIRST CODE 01"], ["Chế độ dịch vụ", "  MODE NO. 40", "  UNIT 0"], ["Chế độ dịch vụ – mã 41", "  41  UNIT 0", "  Sensor 0: 27°C"], ["Mã 41 – cảm biến 2", "  41  UNIT 0", "  Sensor 2: 6°C (ống lỏng)"], ["Mã 41 – cảm biến 3", "  41  UNIT 0", "  Sensor 3: 9°C (ống hơi)"], ["Đã về chế độ bình thường", "  COOL  26°C", ""]];
  return T.seq({ title: "Xem thông số cảm biến trên điều khiển BRC1C", crit: ["B6"], hint: "Giữ nút TEST ≥ 4 s → cài đặt; giữ TEST ≥ 4 s → dịch vụ; chọn mã 41; ▲▼ chọn vị trí cảm biến: 0 điều khiển, 2 ống lỏng, 3 ống hơi; chỉ xem được thông số dàn lạnh.",
    scene: function (s, k) { var x = scr[Math.min(6, k)]; sceneRemote(s, x[0], [x[1], x[2]], "Vị trí cảm biến: 0 – điều khiển · 2 – ống lỏng · 3 – ống hơi"); },
    steps: [{ q: "Từ chế độ bình thường, vào chế độ cài đặt:", ok: "Nhấn giữ nút TEST tối thiểu 4 giây", bad: [["Nhấn nhanh nút TEST 4 lần", "B6", "TEST 4 lần là vận hành thử; phải nhấn GIỮ ≥ 4 giây"]] },
      { q: "Từ chế độ cài đặt, vào chế độ dịch vụ:", ok: "Nhấn giữ nút TEST tối thiểu 4 giây lần nữa", bad: [["Nhấn ON/OFF", "B6", "Giữ TEST ≥ 4 giây để vào chế độ dịch vụ"]] },
      { q: "Chọn mã cài đặt để xem thông số cảm biến:", ok: "Chọn cài đặt số 41", bad: [["Chọn mã 10", "B6", "Mã xem thông số cảm biến là 41"], ["Chọn mã 30", "B6", "Mã xem thông số cảm biến là 41"]] },
      { q: "Xem nhiệt độ ống lỏng:", ok: "Nhấn ▲ / ▼ chọn vị trí cảm biến 2", bad: [["Chọn vị trí 3", "B6", "Vị trí 3 là ống hơi; ống lỏng là 2"]] },
      { q: "Xem nhiệt độ ống hơi:", ok: "Chọn vị trí cảm biến 3", bad: [["Chọn vị trí 0", "B6", "0 là cảm biến ở điều khiển từ xa"]] },
      { q: "Kết thúc:", ok: "Nhấn nút trở về chế độ bình thường (thông số dàn nóng xem bằng cách khác – BRC1C chỉ xem được dàn lạnh)", bad: [["Tắt CB để thoát", "B6", "Nhấn nút trở về chế độ bình thường"]] }] }); };
TK.sensorE = function () { var scr = [["BRC1E – Chế độ bình thường", "Fan   17:41", "Cool 26°C"], ["Chế độ giám sát (Service)", "> Indoor Unit Status", "  Outdoor Unit Status"], ["Indoor Unit Status", "TH1 27°C  TH2  8°C", "TH4 16°C"], ["Service Settings", "  Indoor Unit Status", "> Outdoor Unit Status"], ["Outdoor Unit Status", "TH1 34°C  TH2 45°C", "TH3 78°C"]];
  return T.seq({ title: "Xem thông số cảm biến trên điều khiển BRC1E", crit: ["B6"], hint: "Giữ Cancel ~4 s → chế độ giám sát; ▲▼ chọn Indoor Unit Status, ↵: TH1 gió hồi, TH2 dàn trao đổi nhiệt, TH4 gió ra; Cancel 1 lần trở lại; Outdoor Unit Status: TH1 gió ngoài trời, TH2 dàn, TH3 đầu đẩy máy nén.",
    scene: function (s, k) { var x = scr[Math.min(4, k)]; sceneRemote(s, x[0], [x[1], x[2]], "Các thông số hiển thị tùy thuộc model"); },
    steps: [{ q: "Vào chế độ giám sát:", ok: "Nhấn giữ nút Cancel trong khoảng 4 giây", bad: [["Nhấn Menu 1 lần", "B6", "Phải nhấn giữ Cancel khoảng 4 giây"]] },
      { q: "Xem thông số dàn lạnh:", ok: "▲▼ chọn Indoor Unit Status, nhấn ↵", bad: [["Chọn Error History", "B6", "Thông số cảm biến ở mục Indoor / Outdoor Unit Status"]] },
      { q: "TH1 trên Indoor Unit Status là:", ok: "Cảm biến gió vào (hồi); TH2 dàn trao đổi nhiệt; TH4 gió ra", bad: [["Cảm biến đầu đẩy máy nén", "B6", "Đầu đẩy máy nén là TH3 của dàn nóng"]], after: function () {} },
      { q: "Chuyển sang dàn nóng:", ok: "Nhấn Cancel 1 lần trở lại, chọn Outdoor Unit Status, nhấn ↵", bad: [["Tắt điều khiển rồi bật lại", "B6", "Nhấn Cancel 1 lần để quay trở lại menu giám sát"]] },
      { q: "TH3 trên Outdoor Unit Status là:", ok: "Cảm biến đầu đẩy máy nén (TH1 gió ngoài trời, TH2 dàn trao đổi nhiệt)", bad: [["Cảm biến gió ra dàn nóng", "B6", "TH1 gió ngoài trời, TH2 dàn trao đổi nhiệt, TH3 đầu đẩy máy nén"]] }] }); };
TK.errcode = function () { var L = ["Vào chế độ tìm mã sự cố", "Tìm dàn lạnh – nghe 2 tiếng bíp", "Vào tìm mã thứ nhất", "Tìm mã thứ nhất – nghe 2 tiếng bíp", "Vào tìm mã thứ hai", "Tìm mã thứ hai – 1 tiếng bíp dài: hiển thị mã sự cố"];
  return T.seq({ title: "Kiểm tra mã lỗi bằng điều khiển không dây", crit: ["B7"], hint: "Đèn hoạt động nhấp nháy → dùng điều khiển: 1 vào tìm mã → 2 tìm dàn lạnh (2 bíp) → 3 vào mã thứ nhất → 4 tìm mã thứ nhất (2 bíp) → 5 vào mã thứ hai → 6 tìm mã thứ hai (1 bíp dài).",
    scene: function (s, k) { sceneBoard(s, "Đèn báo hoạt động nhấp nháy – tìm mã lỗi", L, k, { icon: "📟", icon2: "🔔" }); },
    steps: orderSteps(L.map(function (t) { return [t, "B7"]; }), "B7", "Bước tiếp theo khi tìm mã lỗi:").concat([{ q: "Điều khiển có dây BRC1C62 hiển thị TEST nhấp nháy, đèn vận hành nhấp nháy; BRC1E báo «Error: Push Menu button»:", ok: "Có sự cố – BRC1E nhấn Menu để xem mã sự cố", bad: [["Bình thường, tiếp tục bảo trì", "B7", "Đèn vận hành nhấp nháy là có sự cố, phải xem mã lỗi"]] }]) }); };
TK.measBefore = function () { return T.measureBT({ title: "Đo thông số trước bảo trì – nhận định tình trạng máy", crit: ["B8"], item: "B8", phase: "truoc", hint: "Ghi cột «Trước BT» của Bảng đo thông số bảo trì (mẫu Daikin): nhiệt độ gió vào / ra dàn lạnh, dàn nóng; áp suất đường về đổi MPa → kgf/cm² (× 10,2); dòng điện; điện áp; mã lỗi. Tổng quan: dàn lạnh bẩn – áp suất về thấp, gió ra rất lạnh; dàn nóng bẩn – dòng cao, gió ra dàn nóng rất nóng." }); };
TK.safety = function () { var L = [["Thông báo khách hàng, tắt CB cấp nguồn cho máy", "B9", function (st) { st.cbOff = true; }], ["Treo biển cảnh báo tại các nguồn điện có liên quan (khóa aptomat nếu có)", "B9"],
    ["Kiểm tra nguồn điện tại dàn nóng / dàn lạnh bằng bút thử, đồng hồ – chắc chắn không còn điện", "B9"], ["Che phủ đồ đạc nội thất, sàn nhà bằng bạt", "B10"], ["Đặt biển báo khu vực; đặt tất cả dụng cụ lên giá đỡ hoặc bạt lót", "B10"]];
  return T.seq({ title: "An toàn công việc và bảo vệ tài sản khách hàng", crit: ["B9", "B10"], hint: "Tắt nguồn – treo biển cảnh báo – kiểm tra không còn điện – che phủ đồ đạc, sàn – biển báo, dụng cụ trên bạt.",
    scene: function (s, k, st) { sceneBoard(s, "An toàn – bảo vệ tài sản", L.map(function (x) { return x[0].length > 46 ? x[0].slice(0, 44) + "…" : x[0]; }), k, { icon: k >= 1 ? "⚠️" : "🔌" }); if (k >= 1) cbSign(s, 20, 280, true); },
    steps: orderSteps(L, "B9").map(function (x, i) { if (i === 2) x.bad = x.bad.concat([["Không cần kiểm tra vì đã tắt CB", "B9", "Phải kiểm tra lại nguồn tại dàn nóng / dàn lạnh – có thể còn nguồn khác"]]); return x; }) }); };
/* ===================== Bài 2: bảo trì dàn lạnh cassette ===================== */
TK.disDL = function () { var L = [["Tháo khay lưới hồi: đẩy nhẹ móc khóa, thả từ từ, mở góc ~45°, tháo chốt ở 3 vị trí; tháo lưới lọc thô (dây treo, băng dính, 4 ngàm)", "B11", function (st) { st.rm.grille = 1; }],
    ["Mở nắp 4 góc, nới lỏng 4 vít treo mặt nạ, rút giắc motor cánh đảo, tháo mặt nạ – đặt nơi bằng phẳng đã che chắn", "B11", function (st) { st.rm.panel = 1; }],
    ["Nới 2 vít, trượt tháo nắp hộp điều khiển; ghi nhớ vị trí dây; rút giắc X15A (van phao), X18A (cảm biến dàn), X20A (quạt), X25A (bơm); tháo 2 vít hạ hộp điều khiển", "B12", function (st) { st.rm.pcb = 1; }],
    ["Tháo nắp xả đáy cho nước ngưng chảy vào xô; tháo 4 vít, hạ máng nước ngưng", "B13", function (st) { st.rm.pan = 1; }],
    ["Tháo đai ốc và giá đỡ cánh quạt, hạ quạt – không tháo ốc cân bằng động", "B14", function (st) { st.rm.fan = 1; }],
    ["Che chắn motor quạt và giắc quạt dàn lạnh", "B14", function (st) { st.motor = 1; }],
    ["Trùm áo trùm kín dàn lạnh, dán băng dính cố định, đặt xô chứa nước – không để nước làm ướt trần", "B15", function (st) { st.wrap = 1; }]];
  return T.seq({ title: "Tháo linh kiện và che chắn dàn lạnh cassette", crit: ["B11", "B12", "B13", "B14", "B15"], hint: "Lưới lọc → mặt nạ (4 nắp góc, giắc cánh đảo) → hộp điều khiển (X15A, X18A, X20A, X25A) → xả đáy, máng nước → quạt → che motor → áo trùm, xô.",
    scene: function (s, k, st) { sceneCassetteBT(s, k, st); },
    steps: orderSteps(L, "B11").map(function (x, i) {
      if (i === 1) x.bad.push(["Kéo mạnh mặt nạ xuống khi chưa rút giắc cánh đảo", "B11", "Phải rút giắc motor cánh đảo trước khi hạ mặt nạ; tránh gãy ngàm 4 nắp góc"]);
      if (i === 2) x.bad.push(["Cắt dây cho nhanh, lắp lại sẽ nối", "B12", "Rút giắc, ghi nhớ vị trí kết nối dây nguồn – không cắt dây"]);
      if (i === 4) x.bad.push(["Tháo cả ốc cân bằng động trên quạt để rửa cho sạch", "B14", "Không được tháo rời các ốc cân bằng động trên quạt"]);
      return x; }) }); };
TK.washParts = function () { return T.multi({ title: "Vệ sinh lưới lọc, mặt nạ, máng nước, cánh quạt", crit: ["B16"], hint: "Chọn TẤT CẢ cách làm ĐÚNG theo «Các lưu ý khi vệ sinh».", q: "Cách vệ sinh nào đúng?",
  makeChoices: function () { return [{ t: "Lưới lọc: rửa nước hoặc dùng máy hút bụi; khung nhựa: vòi nước nhẹ, chải nhẹ nhàng", pick: true },
    { t: "Máng nước ngưng: tránh làm rách, hỏng lớp cách nhiệt trên máng", pick: true }, { t: "Máng nước có ion bạc kháng khuẩn – nên thay 4 tháng / lần để phụ kiện hiệu quả", pick: true },
    { t: "Mặt nạ: vệ sinh vị trí bằng vải ở miệng thổi; lưu ý giắc cắm và motor cánh đảo", pick: true }, { t: "Cánh quạt: ốc rỉ sét dùng chất hỗ trợ trước khi tháo; lưu ý nẹp cân bằng động; lau khô trục, bôi trơn chống rỉ", pick: true },
    { t: "Xịt nước áp lực cao trực tiếp vào motor cánh đảo trên mặt nạ", pick: false }, { t: "Tháo nẹp cân bằng trên cánh quạt để rửa cho sạch", pick: false }].map(function (c) { c.item = "B16"; c.why = (c.pick ? "Bỏ sót: " : "Chọn sai: ") + c.t; return c; }); },
  after: function (sel, list, st) { st.washed = { grille: 1, panel: 1, pan: 1, fan: 1 }; } }); };
TK.sprayDL = function () { return T.param({ title: "Vệ sinh dàn trao đổi nhiệt dàn lạnh bằng bơm áp suất cao", crit: ["B17"], hint: "Đầu vòi cách dàn 10 – 15 cm, góc xịt vuông góc, hướng từ trên xuống; chỉnh lực nước bằng van trên vòi (bơm 15 ~ 25 kgf/cm²); dàn lạnh đã trùm áo, có xô hứng.",
  fields: [{ k: "d", label: "Khoảng cách đầu vòi – dàn", min: 3, max: 40, step: 1, val: 30, unit: "cm" }, { k: "ang", label: "Góc lệch so với phương vuông góc với dàn", min: 0, max: 60, step: 5, val: 40, unit: "°" },
    { k: "p", label: "Áp lực nước (chỉnh van trên vòi)", min: 5, max: 40, step: 1, val: 35, unit: "kgf/cm²" }, { k: "dir", label: "Hướng xịt", type: "select", val: "up", opts: [["up", "Từ dưới lên"], ["down", "Từ trên xuống dưới"]] },
    { k: "cover", label: "Che chắn", type: "select", val: "no", opts: [["no", "Không trùm áo, xịt nhanh"], ["yes", "Đã trùm áo kín dàn lạnh, có xô hứng nước, PCB đã tháo ra"]] }],
  scene: sceneSprayDL,
  check: function (v, st) { var e = []; if (v.d < 10 || v.d > 15) e.push(["B17", "Khoảng cách " + v.d + " cm – yêu cầu 10 – 15 cm"]); if (v.ang > 10) e.push(["B17", "Góc xịt phải vuông góc với dàn trao đổi nhiệt"]);
    if (v.p > 25 || v.p < 15) e.push(["B17", "Áp lực " + v.p + " kgf/cm² – chỉnh lực nước phù hợp bề mặt dàn (bơm 15 ~ 25 kgf/cm²)"]); if (v.dir !== "down") e.push(["B17", "Hướng xịt từ trên xuống dưới"]);
    if (v.cover !== "yes") e.push(["B15", "Phải trùm áo kín dàn lạnh, có dụng cụ chứa nước – không làm ướt trần"]); if (e.length && st.penalize) st.leftDL = 1; if (!e.length) st.cleanDL = 1; return e; } }); };
TK.pump = function () { return T.seq({ title: "Vệ sinh bơm nước ngưng – van phao – đường ống xả", crit: ["B18"], hint: "Cắt dây rút, rút ống nước khỏi bơm; vệ sinh van phao, đường hút – đường đẩy với áp lực nước nhỏ vừa phải; bơm quá dơ thì mở tách bánh công tác; dùng nước áp lực thông ống xả, kiểm tra độ nghiêng; kiểm tra máng (mòn, ăn mòn do dầu).",
  scene: function (s, k) { sceneBoard(s, "Bơm nước ngưng – van phao – ống xả", ["Cắt dây rút, rút ống nước khỏi bơm", "Vệ sinh van phao", "Vệ sinh đường hút, đường đẩy – nước áp lực nhỏ", "Bơm quá dơ: tách bánh công tác", "Thông ống xả, kiểm tra độ nghiêng", "Kiểm tra máng nước (mòn, chứa nước tốt)"], k, { icon: "💧" }); },
  steps: [{ ok: "Cắt dây rút bằng kìm cắt, rút ống nước kết nối với bơm nước ngưng", bad: [["Giật mạnh ống nước ra khỏi bơm", "B18", "Cắt dây rút rồi rút ống nhẹ nhàng"]] },
    { ok: "Vệ sinh van phao (công tắc phao)", bad: [["Bỏ qua van phao", "B18", "Van phao bẩn gây báo lỗi mực nước (A3) hoặc tràn nước"]] },
    { ok: "Vệ sinh đường hút và đường đẩy của bơm với áp lực nước nhỏ vừa phải", bad: [["Xịt áp lực cao thẳng vào motor bơm", "B18", "Dùng áp lực nước nhỏ vừa phải"]] },
    { q: "Bơm nước ngưng quá dơ:", ok: "Mở bơm, tách bánh công tác để vệ sinh", bad: [["Thay bơm mới ngay", "B18", "Trường hợp quá dơ: mở bơm, vệ sinh bánh công tác"]] },
    { ok: "Dùng nước áp lực vệ sinh đường ống thoát nước, kiểm tra độ nghiêng và lưu thông (quan sát vị trí thông hơi)", bad: [["Không cần kiểm tra ống xả", "B18", "Kiểm tra ống thoát đảm bảo độ nghiêng, lưu thông tốt"]] },
    { ok: "Kiểm tra máng nước xả có bị mòn, có chứa nước tốt không (dầu rò rỉ có thể ăn mòn máng)", bad: [["Máng nhựa không cần kiểm tra", "B18", "Máng có thể bị ăn mòn bởi dầu khi rò rỉ ống môi chất"]] }] }); };
TK.steam = function () { return T.seq({ title: "Khử trùng dàn lạnh bằng hơi nước nóng", crit: ["B17"], hint: "Lau nước trên bề mặt dàn trao đổi nhiệt, sau đó xịt khử trùng dàn lạnh bằng hơi nước nóng (bảng 3.4 Vệ sinh dàn lạnh).",
  scene: function (s, k, st) { sceneCassetteBT(s, 3, st); txt(s, 320, 300, ["Dàn vừa xịt nước áp lực", "Đã lau nước bề mặt dàn", "Đã khử trùng bằng hơi nước nóng"][Math.min(2, k)], { anchor: "middle", fs: 15, fw: "bold", fill: "#0a4f8c" }); },
  steps: [{ ok: "Lau nước trên bề mặt dàn trao đổi nhiệt", bad: [["Xịt hơi nóng ngay khi dàn còn đọng nước", "B17", "Lau nước bề mặt dàn trước khi khử trùng"]] },
    { ok: "Xịt khử trùng dàn lạnh bằng hơi nước nóng (máy phun hơi nước nóng)", bad: [["Xịt cồn công nghiệp lên dàn", "B17", "Khử trùng bằng hơi nước nóng theo tài liệu"]] }] }); };
TK.reDL = function () { var L = [["Lau khô dàn, quạt, phụ kiện", "B19"], ["Lắp cánh quạt, quay tay xác nhận quạt quay bình thường; tra mỡ trục quạt (không động vào ốc cân bằng động)", "B19", function (st) { st.rm.fan = 0; }],
    ["Lắp máng nước, lắp nút bịt xả đáy sát vào máng; quay tay quạt kiểm tra lại", "B19", function (st) { st.rm.pan = 0; }],
    ["Vệ sinh PCB bằng cọ khô; lắp PCB, cắm lại các giắc chắc chắn (quạt, motor cánh đảo, cảm biến…); gắn nắp chụp", "B20", function (st) { st.rm.pcb = 0; }],
    ["Siết đủ lực dây nguồn, dây khiển 1-2-3 theo thông số nhà sản xuất", "B20"], ["Gắn mặt nạ, siết vừa phải ốc 4 góc, cắm giắc cánh đảo; lắp lưới lọc", "B19", function (st) { st.rm.panel = 0; st.rm.grille = 0; st.wrap = 0; st.motor = 0; }],
    ["Kiểm tra tổng quan: cánh đảo, quạt, ngàm khớp, ốc vít đủ, cân bằng – vững chắc, độ hở mặt nạ với trần, lau sạch, không bẩn trần", "B21"]];
  return T.seq({ title: "Lắp lại dàn lạnh – kiểm tra tổng quan", crit: ["B19", "B20", "B21"], hint: "Lắp theo thứ tự ngược quy trình tháo: quạt → máng nước → PCB + giắc → mặt nạ và 4 góc → hoàn thiện, lau sạch → vệ sinh khu vực.",
    scene: function (s, k, st) { sceneCassetteBT(s, k, st); },
    steps: orderSteps(L, "B19").map(function (x, i) {
      if (i === 3) x.bad.push(["Lau bo mạch bằng khăn ẩm cho sạch", "B20", "Tránh khăn ẩm, tay ướt chạm vào bo mạch – dùng cọ khô"]);
      if (i === 5) x.bad.push(["Siết thật chặt ốc 4 góc mặt nạ", "B19", "Siết chặt vừa phải – siết quá làm vênh, nứt mặt nạ"]); return x; }) }); };
TK.otherDL = function () { return T.multi({ title: "Bảo trì các loại dàn lạnh khác", crit: ["B22"], hint: "Chọn TẤT CẢ phát biểu ĐÚNG về dàn lạnh giấu trần nối ống gió, áp trần một hướng thổi, tủ đứng.", q: "Phát biểu nào đúng?",
  makeChoices: function () { return [{ t: "Giấu trần nối ống gió: chừa không gian bảo trì (cửa thăm 300 × 300 mm dưới hộp điều khiển)", pick: true },
    { t: "Giấu trần FBQ71: tháo 11 vít nắp mặt sau; FBQ100 – 140: 14 vít, rồi tháo máng nước ngưng (vật liệu xốp, tránh hư hỏng)", pick: true },
    { t: "Giấu trần: model 2 lồng quạt – tránh nhầm lẫn lồng quạt; bôi mỡ bò trục quạt và ổ trục; vệ sinh cả miệng gió thổi và gió hồi", pick: true },
    { t: "Áp trần một hướng thổi: nhấn 2 chốt mở lưới hút, kéo chốt khóa lấy lưới lọc; trượt 2 tấm ốp hai bên để tháo máng nước", pick: true },
    { t: "Tủ đứng: kẹp cố định các dây khi tháo quạt lồng sóc; tháo 4 vít cố định dàn trao đổi nhiệt; che chắn, kiểm tra ống thoát nước trước khi vệ sinh", pick: true },
    { t: "Giấu trần: xịt dàn không cần che miệng gió thổi vì có ống gió", pick: false }, { t: "Tủ đứng: dùng khăn ướt lau bo mạch PCB", pick: false }].map(function (c) { c.item = "B22"; c.why = (c.pick ? "Bỏ sót: " : "Chọn sai: ") + c.t; return c; }); } }); };
/* ===================== Bài 3: bảo trì dàn nóng ===================== */
TK.disDN = function () { var L = [["Dùng bút thử điện / đồng hồ kiểm tra vỏ máy, các vị trí kết nối điện – chắc chắn không còn điện", "B23"],
    ["Che chắn khu vực làm việc; chụp hình (nếu khách hàng cho phép) / báo cáo tài sản có giá trị xung quanh; lót sàn", "B24"],
    ["Tháo nắp trên", "B25", function (st) { st.dn.top = 1; }], ["Tháo nắp che cánh quạt", "B25", function (st) { st.dn.guard = 1; }], ["Tháo vỏ trước", "B25", function (st) { st.dn.front = 1; }],
    ["Đánh dấu vị trí, dùng cờ lê 10 mm tháo ốc quạt dàn nóng (model 2 quạt: tránh nhầm lẫn 2 quạt)", "B25", function (st) { st.dn.fan = 1; }],
    ["Che chắn bo mạch, linh kiện điện", "B26", function (st) { st.cov.pcb = 1; }], ["Che chắn khoang máy nén", "B26", function (st) { st.cov.comp = 1; }], ["Che chắn động cơ quạt (che đầu trục cốt)", "B26", function (st) { st.cov.motor = 1; }]];
  return T.seq({ title: "An toàn – tháo vỏ, quạt và che chắn dàn nóng", crit: ["B23", "B24", "B25", "B26"], hint: "Không điện → che chắn, chụp hình tài sản → nắp trên → nắp che cánh quạt → vỏ trước → quạt (cờ lê 10 mm) → che bo mạch, máy nén, motor quạt.",
    scene: function (s, k, st) { sceneOutdoorBT(s, k, st); },
    steps: orderSteps(L, "B25").map(function (x, i) { if (i === 0) x.bad.push(["Đã tắt CB ở trong nhà nên không cần kiểm tra", "B23", "Phải kiểm tra chắc chắn dàn nóng không có điện"]);
      if (i === 5) x.bad.push(["Tháo quạt không đánh dấu, lắp lại tùy ý", "B25", "Đánh dấu vị trí, lắp đúng ốc / vít của quạt"]); return x; }) }); };
TK.sprayDN = function () { return T.param({ title: "Vệ sinh dàn ngưng (micro channel) bằng nước áp lực cao", crit: ["B27"], hint: "Áp lực ≤ 600 PSI, khoảng cách > 1,5 m với dàn micro channel; góc xịt vuông góc, lệch ≤ 25°; xịt từ trong ra ngoài trước (trên xuống dưới) đến khi sạch, sau đó ngoài vào; xịt cả tấm đế, cánh quạt, vỏ máy.",
  fields: [{ k: "p", label: "Áp lực nước", min: 200, max: 1200, step: 50, val: 1000, unit: "PSI" }, { k: "d", label: "Khoảng cách vòi – dàn", min: .3, max: 3, step: .1, val: .6, unit: "m", dp: 1 },
    { k: "ang", label: "Góc lệch so với phương vuông góc", min: 0, max: 60, step: 5, val: 45, unit: "°" },
    { k: "dir", label: "Hướng xịt", type: "select", val: "o", opts: [["o", "Chỉ xịt từ ngoài vào"], ["i", "Chỉ xịt từ trong ra"], ["io", "Trong ra ngoài trước (trên xuống), sau đó ngoài vào; lặp lại đến khi sạch"]] },
    { k: "all", label: "Phạm vi", type: "select", val: "coil", opts: [["coil", "Chỉ dàn trao đổi nhiệt"], ["all", "Dàn, tấm đế dàn nóng, cánh quạt và vỏ máy"]] }],
  scene: sceneSprayDN,
  check: function (v, st) { var e = []; if (v.p > 600) e.push(["B27", "Áp lực " + v.p + " PSI > 600 PSI – hỏng dàn micro channel"]); if (v.d <= 1.5) e.push(["B27", "Khoảng cách " + fmt(v.d, 1) + " m – dàn micro channel cần > 1,5 m"]);
    if (v.ang > 25) e.push(["B27", "Góc xịt lệch " + v.ang + "° > 25°"]); if (v.dir !== "io") e.push(["B27", "Xịt từ trong ra ngoài trước, sau đó ngoài vào, lặp lại đến khi sạch"]); if (v.all !== "all") e.push(["B27", "Yêu cầu xịt cả tấm đế dàn nóng, cánh quạt và vỏ máy"]);
    if (!e.length) st.cleanDN = 1; if (e.length && st.penalize) st.leftDN = 1; return e; } }); };
TK.reDN = function () { var L = [["Dùng cọ khô vệ sinh bo mạch, khăn vệ sinh phụ kiện; lau khô đầu trục cốt động cơ quạt", "B28", function (st) { st.cov = {}; }],
    ["Kiểm tra, cắm lại giắc (quạt, van tiết lưu, cảm biến…) không lỏng, không hư; siết lại dây nguồn, dây tín hiệu; gắn nắp chụp bo mạch", "B28"],
    ["Gắn lại cánh quạt đúng ốc / vít; quay quạt kiểm tra kẹt, cứng, vênh, kêu, mất thăng bằng", "B29", function (st) { st.dn.fan = 0; }],
    ["Gắn lại các linh kiện cần thiết, vỏ trước, nắp che cánh quạt, nắp trên", "B29", function (st) { st.dn.front = 0; st.dn.guard = 0; st.dn.top = 0; }],
    ["Quay lại quạt sau khi gắn vỏ: không kẹt, không cạ vào khung", "B29"], ["Kiểm tra khung đỡ, vị trí lắp đặt, siết lại ốc chân đế dàn nóng", "B29"]];
  return T.seq({ title: "Lau khô, vệ sinh bo mạch, lắp và kiểm tra quạt dàn nóng", crit: ["B28", "B29"], hint: "Bo mạch, giắc, dây → lắp quạt, quay thử → lắp vỏ → quay lại quạt → khung đỡ, ốc chân.",
    scene: function (s, k, st) { sceneOutdoorBT(s, 9, st, ["Sau khi xịt rửa – dàn sạch", "Đã vệ sinh bo mạch, lau khô trục cốt", "Đã kiểm tra giắc, siết dây", "Đã lắp quạt, quay thử", "Đã gắn vỏ, nắp", "Quạt quay trơn, không cạ khung", "Đã siết ốc chân đế"][Math.min(6, k)]); },
    steps: orderSteps(L, "B28").map(function (x, i) { if (i === 0) x.bad.push(["Xịt nước rửa bo mạch cho sạch", "B28", "Bo mạch chỉ vệ sinh bằng cọ khô"]); return x; }) }); };
/* ===================== Bài 4: sau bảo trì ===================== */
TK.powerOn = function () { var L = [["Thông báo cho mọi người xung quanh biết trước khi bật nguồn", "B30"], ["Đảm bảo tay khô, dùng tay phải đóng CB", "B30", function (st) { st.cbOff = false; }],
    ["Kiểm tra đủ điện áp cấp nguồn cho máy (theo thông số nhà sản xuất)", "B30"], ["Vận hành, cài đặt, kiểm tra chức năng (tốc độ quạt, cánh đảo gió…) trong 15 phút hoạt động", "B31"],
    ["Kiểm tra điều khiển: chức năng, màn hình mờ / mất nét; dùng khăn vệ sinh điều khiển", "B31"]];
  return T.seq({ title: "Cấp điện lại – vận hành kiểm tra chức năng", crit: ["B30", "B31"], hint: "Thông báo người xung quanh → tay khô, tay phải đóng CB → kiểm tra điện áp → vận hành 15 phút kiểm tra chức năng → kiểm tra, vệ sinh điều khiển.",
    scene: function (s, k, st) { sceneBoard(s, "Sau bảo trì – cấp điện, vận hành", L.map(function (x) { return x[0].length > 46 ? x[0].slice(0, 44) + "…" : x[0]; }), k, { icon: "⚡" }); cbSign(s, 20, 280, k < 2); },
    steps: orderSteps(L, "B30").map(function (x, i) { if (i === 1) x.bad.push(["Dùng tay trái đóng CB khi tay còn ướt", "B30", "Tay khô, dùng tay phải đóng CB"]); if (i === 3) x.bad.push(["Chạy thử 1 phút thấy mát là xong", "B31", "Vận hành, kiểm tra chức năng trong 15 phút"]); return x; }) }); };
TK.measAfter = function () { return T.measureBT({ title: "Đo thông số sau bảo trì – so sánh và kết luận", crit: ["B32"], item: "B32", phase: "sau", hint: "Ghi cột «Sau BT» của Bảng đo thông số bảo trì (mẫu Daikin), so sánh với cột «Trước BT»; áp suất đổi MPa → kgf/cm² (× 10,2). Bảng đo đầy đủ in ở cuối báo cáo kết quả." }); };
TK.other = function () { return T.multi({ title: "Các kiểm tra khác sau bảo trì", crit: ["B33", "B34"], hint: "Chọn TẤT CẢ công việc ĐÚNG.", q: "Sau khi vận hành, cần:",
  makeChoices: function () { return [{ t: "Kiểm tra nước ngưng thoát ra từ dàn lạnh, dàn nóng; tư vấn nếu ống thoát gắn chưa phù hợp (võng, đưa vào cống)", pick: true, item: "B33" },
    { t: "Kiểm tra rò rỉ môi chất ở vị trí kết nối, đầu van dịch vụ; kiểm tra rò rỉ điện", pick: true, item: "B33" }, { t: "Thu hồi môi chất trên dây đồng hồ đúng kỹ thuật, gắn lại nắp chụp van, thử xì lại", pick: true, item: "B33" },
    { t: "Nhấn nút lưới lọc (Filter) trên điều khiển để hệ thống đếm lại 2 500 giờ", pick: true, item: "B34" },
    { t: "Tháo dây đồng hồ ngay khi máy đang chạy, xả gas trong dây ra ngoài", pick: false, item: "B33" }, { t: "Không cần cài lại tín hiệu lọc vì sẽ tự mất", pick: false, item: "B34" }].map(function (c) { c.why = (c.pick ? "Bỏ sót: " : "Chọn sai: ") + c.t; return c; }); } }); };
TK.handover = function () { var L = [["Dọn dẹp sạch sẽ, lau khô khu vực làm việc", "B35"], ["Thu xếp gọn gàng dụng cụ; đặt lại nội thất đã xin phép di dời", "B35"], ["Hoàn thành bảng đo thông số trước / sau bảo trì, báo cáo công việc", "B36"],
    ["Tư vấn sử dụng điều hòa hiệu quả, chức năng điều khiển, ứng dụng (APP); yêu cầu kỹ thuật, an toàn", "B36"], ["Ký nhận bàn giao, chào khách hàng và ra về", "B36"]];
  return T.seq({ title: "Vệ sinh khu vực – báo cáo – tư vấn – bàn giao", crit: ["B35", "B36"], hint: "Dọn dẹp → xếp dụng cụ, đặt lại nội thất → báo cáo, bảng đo → tư vấn → ký nhận bàn giao.",
    scene: function (s, k) { sceneBoard(s, "Hoàn thành – bàn giao", L.map(function (x) { return x[0].length > 46 ? x[0].slice(0, 44) + "…" : x[0]; }), k, { icon: "🧹", icon2: "🤝" }); },
    steps: orderSteps(L, "B35").map(function (x, i) { if (i === 4) x.bad.push(["Ra về không cần khách ký nhận", "B36", "Phải ký nhận bàn giao"]); return x; }) }); };
/* ---------- Cấu hình bài ---------- */
var MODS = {};
function stInit(o) { return function () { return Object.assign({ rm: {}, dn: {}, cov: {}, dirt: ["dl", "dn", "both"][Math.floor(Math.random() * 3)], cbOff: false }, o || {}); }; }
MODS.cb = function () { return { title: "Mô phỏng – Chuẩn bị, kiểm tra máy trước bảo trì, an toàn", sub: "Bài 1 · Bước 1 – 2 · cassette + RZF71", items: items(rng(1, 10)), state: stInit(),
  tasks: [TK.contact(), TK.tools(), TK.ppe(), TK.precheck(), TK.sensorC(), TK.sensorE(), TK.errcode(), TK.measBefore(), TK.safety()] }; };
MODS.dl = function () { return { title: "Mô phỏng – Bảo trì dàn lạnh cassette", sub: "Bài 2 · Bước 3 – 6 · tháo – vệ sinh – lắp lại", items: items(rng(11, 22)), state: stInit({ cbOff: true }),
  tasks: [TK.disDL(), TK.washParts(), TK.sprayDL(), TK.steam(), TK.pump(), TK.reDL(), TK.otherDL()] }; };
MODS.dn = function () { return { title: "Mô phỏng – Bảo trì dàn nóng", sub: "Bài 3 · Bước 7 – 9 · RZF71 dàn micro channel", items: items(rng(23, 29)), state: stInit({ cbOff: true }), tasks: [TK.disDN(), TK.sprayDN(), TK.reDN()] }; };
MODS.sau = function () { return { title: "Mô phỏng – Kiểm tra sau bảo trì, bàn giao", sub: "Bài 4 · Bước 10 – 14", items: items(rng(30, 36)), state: stInit({ cbOff: true }),
  tasks: [TK.powerOn(), TK.measAfter(), TK.other(), TK.handover()] }; };
MODS.final = function () { return { title: "THI TỔNG HỢP – Bảo trì máy SkyAir 14 bước", sub: "Cassette + RZF71 · 36 tiêu chí – 100 điểm · không gợi ý", mode: "exam", limit: 60, items: items(rng(1, 36)), state: stInit({ penalize: true }),
  tasks: [TK.contact(), TK.tools(), TK.ppe(), TK.precheck(), TK.sensorE(), TK.errcode(), TK.measBefore(), TK.safety(), TK.disDL(), TK.washParts(), TK.sprayDL(), TK.steam(), TK.pump(), TK.reDL(), TK.otherDL(), TK.disDN(), TK.sprayDN(), TK.reDN(), TK.powerOn(), TK.measAfter(), TK.other(), TK.handover()] }; };
