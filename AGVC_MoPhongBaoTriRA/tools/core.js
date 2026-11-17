/* LDRA-SIM – bộ máy mô phỏng thao tác lắp đặt máy RA, đóng gói SCORM 1.2
   Tác giả nội dung: Bộ môn Điện lạnh – Khoa Điện – Trường CĐ nghề An Giang */
"use strict";
var NS = "http://www.w3.org/2000/svg";
function $(id) { return document.getElementById(id); }
function E(t, a, h) { var e = document.createElement(t); if (a) for (var k in a) { if (k === "cls") e.className = a[k]; else e.setAttribute(k, a[k]); } if (h !== undefined) e.innerHTML = h; return e; }
function V(t, a, p, txt) { var e = document.createElementNS(NS, t); if (a) for (var k in a) e.setAttribute(k, a[k]); if (txt !== undefined) e.textContent = txt; if (p) p.appendChild(e); return e; }
function shuf(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
function fmt(x, d) { if (!isFinite(x)) return "–"; return Number(x).toLocaleString("vi-VN", { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }); }
function rnd(a, b) { return a + Math.random() * (b - a); }

/* ------------------------------ SCORM 1.2 ------------------------------ */
var SC = { api: null, ok: false };
SC.find = function () {
  var w = window, n = 0;
  while (w && n < 12) { try { if (w.API) return w.API; } catch (e) {} if (w.parent === w) break; w = w.parent; n++; }
  try { if (window.opener && window.opener.API) return window.opener.API; } catch (e) {}
  return null;
};
SC.init = function () {
  SC.api = SC.find();
  if (SC.api) { try { SC.ok = String(SC.api.LMSInitialize("")) === "true"; } catch (e) { SC.ok = false; } }
  if (SC.ok) { var st = SC.get("cmi.core.lesson_status"); if (st === "not attempted" || st === "") SC.set("cmi.core.lesson_status", "incomplete"); SC.api.LMSCommit(""); }
};
SC.get = function (k) { try { return SC.api.LMSGetValue(k); } catch (e) { return ""; } };
SC.set = function (k, v) { try { return SC.api.LMSSetValue(k, String(v)); } catch (e) { return "false"; } };
SC.finish = function (score10, passed, detail) {
  if (!SC.ok) return false;
  SC.set("cmi.core.score.min", "0"); SC.set("cmi.core.score.max", "10"); SC.set("cmi.core.score.raw", score10.toFixed(1));
  SC.set("cmi.core.lesson_status", passed ? "passed" : "failed");
  SC.set("cmi.core.session_time", SIM.sessionTime());
  try { SC.set("cmi.comments", detail.slice(0, 4000)); } catch (e) {}
  SC.api.LMSCommit(""); SC.api.LMSFinish(""); SC.ok = false; return true;
};
window.addEventListener("beforeunload", function () { if (SC.ok) { try { SC.set("cmi.core.session_time", SIM.sessionTime()); SC.api.LMSCommit(""); SC.api.LMSFinish(""); } catch (e) {} } });

/* ------------------------------ Bộ máy ------------------------------ */
var SIM = {
  mode: "learn", items: {}, order: [], tasks: [], idx: 0, st: {}, t0: Date.now(), done: false, timer: null, limit: 0, extraScore: null
};
SIM.sessionTime = function () { var s = Math.floor((Date.now() - SIM.t0) / 1000); var h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60; return (h < 10 ? "0" : "") + h + ":" + (m < 10 ? "0" : "") + m + ":" + (x < 10 ? "0" : "") + x; };
SIM.item = function (id, label, pts, group) { if (!SIM.items[id]) { SIM.items[id] = { id: id, label: label, pts: pts, group: group || "", faults: [] }; SIM.order.push(id); } };
SIM.fault = function (id, why) {
  var it = SIM.items[id]; if (!it) return;
  if (it.faults.indexOf(why) >= 0) return;
  it.faults.push(why); SIM.addLog("✗ " + why, true); SIM.drawScore();
};
SIM.score = function () { var tot = 0, got = 0; SIM.order.forEach(function (k) { var it = SIM.items[k]; tot += it.pts; if (!it.faults.length) got += it.pts; }); return { tot: tot, got: got, s10: tot ? got / tot * 10 : 0 }; };
SIM.addLog = function (s, bad) { var l = $("log"); if (!l) return; var d = E("div", { cls: bad ? "bad" : "" }, s); l.insertBefore(d, l.firstChild); };
SIM.drawScore = function () {
  var s = SIM.score(); var el = $("scoreNow");
  if (el) el.innerHTML = SIM.mode === "learn" ? "Điểm hiện tại: <b>" + fmt(s.s10, 1) + "</b>/10" : "Lỗi đã ghi nhận: <b>" + SIM.order.filter(function (k) { return SIM.items[k].faults.length; }).length + "</b>";
};
SIM.msg = function (html, cls) { var m = $("msg"); m.className = "msg " + (cls || ""); m.innerHTML = html; };
SIM.hint = function (html) { return SIM.mode === "learn" ? html : ""; };

SIM.start = function (cfg) {
  if (SIM.timer) clearInterval(SIM.timer); SIM.timer = null;
  SIM.items = {}; SIM.order = []; SIM.idx = 0; SIM.done = false; SIM.extraScore = null; SIM.extraNote = null; SIM.t0 = Date.now();
  if ($("log")) $("log").innerHTML = ""; if ($("clock")) $("clock").textContent = ""; $("report").style.display = "none"; $("app").style.display = "";
  SIM.cfg = cfg; SIM.mode = cfg.mode || "learn"; SIM.limit = cfg.limit || 0;
  document.title = cfg.title;
  $("ttl").textContent = cfg.title; $("sub").innerHTML = cfg.sub || "";
  (cfg.items || []).forEach(function (x) { SIM.item(x[0], x[1], x[2], x[3]); });
  SIM.tasks = cfg.tasks; SIM.st = cfg.state ? cfg.state() : {};
  SC.init();
  $("lmsState").innerHTML = SC.ok ? "🟢 Đã kết nối LMS – điểm sẽ được ghi khi nộp bài" : (SIM.mode === "learn" ? "Chế độ luyện tập – có gợi ý, giải thích lỗi" : "Chế độ kiểm tra – không gợi ý");
  $("btnSubmit").onclick = function () { if (SIM.done) return; if (confirm("Nộp bài và kết thúc mô phỏng?" + (SIM.idx < SIM.tasks.length ? "\nCòn " + (SIM.tasks.length - SIM.idx) + " công việc chưa làm – các tiêu chí chưa thực hiện sẽ bị tính không đạt." : ""))) SIM.submit(); };
  if (SC.ok && SIM.onLMS) SIM.onLMS();
  if (SIM.limit) { var end = Date.now() + SIM.limit * 60000; SIM.timer = setInterval(function () { var r = Math.max(0, end - Date.now()); var m = Math.floor(r / 60000), s = Math.floor(r % 60000 / 1000); $("clock").textContent = "⏱ " + m + ":" + (s < 10 ? "0" : "") + s; if (r <= 0) { clearInterval(SIM.timer); alert("Hết giờ làm bài – hệ thống tự nộp bài."); SIM.submit(); } }, 1000); }
  SIM.drawSteps(); SIM.go(0); SIM.drawScore();
};
SIM.drawSteps = function () {
  var b = $("steps"); b.innerHTML = "";
  SIM.tasks.forEach(function (t, i) { var d = E("div", { cls: "stp" + (i < SIM.idx ? " ok" : i === SIM.idx ? " on" : "") }, "<i>" + (i + 1) + "</i><span>" + t.title + "</span>"); b.appendChild(d); });
};
SIM.go = function (i) {
  SIM.idx = i; SIM.drawSteps();
  if (i >= SIM.tasks.length) { SIM.finishView(); return; }
  var t = SIM.tasks[i]; var panel = $("panel"); panel.innerHTML = "";
  var stage = $("stage"); while (stage.firstChild) stage.removeChild(stage.firstChild);
  panel.appendChild(E("h3", null, (i + 1) + ". " + t.title));
  if (t.hint && SIM.mode === "learn") panel.appendChild(E("div", { cls: "hint" }, "💡 " + t.hint));
  if (t.brief) panel.appendChild(E("div", { cls: "brief" }, t.brief));
  SIM.msg("", "");
  setTimeout(function () { if (!stage.firstChild) { V("text", { x: 320, y: 200, "text-anchor": "middle", "font-size": 18, fill: "#0a4f8c" }, stage, "Đọc yêu cầu và thao tác ở khung bên phải ▶"); } }, 0);
  t.run(panel, stage, function () { SIM.addLog("✓ Hoàn thành: " + t.title); var nb = E("button", { cls: "btn pri" }, i + 1 < SIM.tasks.length ? "Tiếp tục ▶" : "Xem kết quả ▶"); nb.onclick = function () { SIM.go(i + 1); }; panel.appendChild(nb); nb.scrollIntoView({ block: "nearest" }); });
};
SIM.finishView = function () {
  var panel = $("panel"); panel.innerHTML = "<h3>Đã hoàn thành các công việc</h3><p>Kiểm tra lại nhật ký thao tác, sau đó bấm <b>Nộp bài</b> để ghi điểm.</p>";
  var b = E("button", { cls: "btn pri" }, "📤 Nộp bài"); b.onclick = function () { SIM.submit(); }; panel.appendChild(b);
  var stage = $("stage"); while (stage.firstChild) stage.removeChild(stage.firstChild);
  V("text", { x: 320, y: 210, "text-anchor": "middle", "font-size": 22, fill: "#0a4f8c" }, stage, "✔ Hoàn tất – chờ nộp bài");
};
SIM.submit = function () {
  if (SIM.done) return; SIM.done = true; if (SIM.timer) clearInterval(SIM.timer);
  for (var i = SIM.idx; i < SIM.tasks.length; i++) { (SIM.tasks[i].crit || []).forEach(function (k) { if (SIM.items[k] && !SIM.items[k].faults.length) SIM.items[k].faults.push("Chưa thực hiện"); }); }
  if (SIM.cfg.beforeSubmit) SIM.cfg.beforeSubmit();
  var s = SIM.score(); var s10 = Math.round(s.s10 * 10) / 10;
  if (SIM.extraScore) { s10 = Math.round(SIM.extraScore(s.s10) * 10) / 10; }
  var passed = s10 >= 5;
  var rows = "", det = [];
  var lastG = null;
  SIM.order.forEach(function (k) { var it = SIM.items[k]; if (it.group !== lastG) { rows += "<tr class='g'><td colspan='4'>" + it.group + "</td></tr>"; lastG = it.group; }
    rows += "<tr class='" + (it.faults.length ? "x" : "c") + "'><td>" + it.label + "</td><td>" + it.pts + "</td><td>" + (it.faults.length ? 0 : it.pts) + "</td><td>" + (it.faults.length ? it.faults.join("; ") : "Đạt") + "</td></tr>";
    if (it.faults.length) det.push(k + ":" + it.faults[0]); });
  var sent = SC.finish(s10, passed, "Diem " + s10 + " | " + det.join(" | "));
  var r = $("report"); r.style.display = "block";
  r.innerHTML = "<div class='rhead " + (passed ? "p" : "f") + "'><div class='big'>" + fmt(s10, 1) + "<small>/10</small></div><div><b>" + (passed ? "ĐẠT" : "CHƯA ĐẠT") + "</b><br>" + (SIM.extraNote || ("Điểm tiêu chí: " + s.got + "/" + s.tot)) + "<br>" + (sent ? "✅ Điểm đã được gửi về sổ điểm LMS." : "Kết quả được lưu vào lịch sử trên trình duyệt này.") + "<br>Thời gian làm bài: " + SIM.sessionTime() + "</div></div>" +
    "<h3>Bảng đánh giá chi tiết</h3><table class='rep'><tr><th>Tiêu chí</th><th>Điểm chuẩn</th><th>Đạt được</th><th>Nhận xét</th></tr>" + rows + "</table><p class='note'>Có thể đóng cửa sổ này. " + (SIM.mode === "learn" ? "Vào lại hoạt động để làm lần mới – LMS lấy lần có điểm cao nhất." : "") + "</p>";
  $("app").style.display = "none"; window.scrollTo(0, 0);
  if (SIM.reportExtra) { try { r.insertAdjacentHTML("beforeend", SIM.reportExtra(SIM.st) || ""); } catch (e) {} }
  if (SIM.onReport) SIM.onReport(s10, passed, s);
};

/* ------------------------------ Kiểu công việc ------------------------------ */
var T = {};
/* Chọn thao tác kế tiếp. steps: [{q, ok, why?, bad:[[text,item,reason]], after?}] ; scene(stage, k, st) */
T.seq = function (o) {
  return { _o: o, title: o.title, hint: o.hint, brief: o.brief, crit: o.crit, run: function (panel, stage, done) {
    var k = 0; SIM._k = function () { return k; }; var box = E("div", { cls: "seq" }); panel.appendChild(box);
    function draw() {
      if (o.scene) { while (stage.firstChild) stage.removeChild(stage.firstChild); o.scene(stage, k, SIM.st); }
      box.innerHTML = "";
      if (k >= o.steps.length) { if (o.end) o.end(SIM.st); done(); return; }
      var s = o.steps[k];
      box.appendChild(E("div", { cls: "q" }, (s.q || "Thao tác tiếp theo là gì?")));
      var opts = [[s.ok, null, null]].concat(s.bad || []); opts = shuf(opts); var tried = {};
      opts.forEach(function (p) { var b = E("button", { cls: "opt" }, p[0]); b.onclick = function () {
          if (p[1] === null) { SIM.addLog("✓ " + p[0]); if (s.after) s.after(SIM.st); k++; if (s.why && SIM.mode === "learn") SIM.msg("✔ " + s.why, "ok"); else SIM.msg("✔ Đúng.", "ok"); draw(); }
          else { b.disabled = true; b.classList.add("x"); if (!tried[p[1]]) { tried[p[1]] = 1; SIM.fault(p[1], p[2]); } SIM.msg(SIM.mode === "learn" ? "✗ " + p[2] : "✗ Thao tác chưa phù hợp – hãy chọn lại.", "bad"); if (p[3]) p[3](SIM.st); }
        }; box.appendChild(b); });
      box.appendChild(E("div", { cls: "prog" }, "Bước " + (k + 1) + "/" + o.steps.length));
    }
    draw();
  } };
};
/* Thông số: fields [{k,label,type:'range'|'select'|'number', min,max,step,val,opts:[[v,t]], unit}], check(v,st) -> [[item,reason]...] ; scene(stage,v,st) */
T.param = function (o) {
  return { _o: o, title: o.title, hint: o.hint, brief: o.brief, crit: o.crit, run: function (panel, stage, done) {
    var v = {}; var f = E("div", { cls: "fields" }); panel.appendChild(f);
    var FL = typeof o.fields === "function" ? o.fields(SIM.st) : o.fields;
    FL.forEach(function (x) { v[x.k] = x.val; var w = E("label", { cls: "fld" }); w.appendChild(E("span", null, x.label));
      var inp;
      if (x.type === "select") { inp = E("select"); x.opts.forEach(function (p) { var op = E("option", { value: p[0] }, p[1]); inp.appendChild(op); }); inp.value = x.val; }
      else { inp = E("input", { type: x.type || "range", min: x.min, max: x.max, step: x.step || 1, value: x.val }); }
      var out = E("b", { cls: "val" }); w.appendChild(inp); if (x.type !== "select") w.appendChild(out);
      function upd() { v[x.k] = x.type === "select" ? inp.value : parseFloat(inp.value); out.textContent = fmt(v[x.k], x.dp || 0) + " " + (x.unit || ""); redraw(); }
      inp.addEventListener("input", upd); inp.addEventListener("change", upd); f.appendChild(w); x._u = upd; });
    function redraw() { if (o.scene) { while (stage.firstChild) stage.removeChild(stage.firstChild); o.scene(stage, v, SIM.st); } }
    FL.forEach(function (x) { if (x.type !== "select") x._u(); }); redraw();
    var b = E("button", { cls: "btn pri" }, o.btn || "Xác nhận"); var tries = 0;
    b.onclick = function () { var errs = o.check(v, SIM.st) || []; tries++;
      if (!errs.length) { b.remove(); f.querySelectorAll("input,select").forEach(function (i) { i.disabled = true; }); if (o.after) o.after(v, SIM.st); SIM.msg("✔ " + (o.okmsg || "Đạt yêu cầu."), "ok"); done(); return; }
      errs.forEach(function (e) { SIM.fault(e[0], e[1]); });
      if (o.oneShot || SIM.mode === "exam") { b.remove(); f.querySelectorAll("input,select").forEach(function (i) { i.disabled = true; }); if (o.after) o.after(v, SIM.st); SIM.msg(SIM.mode === "learn" ? "✗ " + errs.map(function (e) { return e[1]; }).join("<br>✗ ") : "Đã ghi nhận.", SIM.mode === "learn" ? "bad" : ""); done(); return; }
      SIM.msg("✗ " + errs.map(function (e) { return e[1]; }).join("<br>✗ ") + "<br><i>Điều chỉnh lại rồi xác nhận (lỗi đã bị trừ điểm).</i>", "bad"); };
    panel.appendChild(b);
  } };
};
/* Chọn nhiều: choices [{t, bad:bool, item, why}] – chọn các phương án "bad" (hoặc ok) theo yêu cầu */
T.multi = function (o) {
  return { _o: o, title: o.title, hint: o.hint, brief: o.brief, crit: o.crit, run: function (panel, stage, done) {
    var list = o.makeChoices ? o.makeChoices(SIM.st) : o.choices; var sel = {}; SIM._list = list;
    if (o.scene) o.scene(stage, list, sel, SIM.st);
    var box = E("div", { cls: "multi" }); panel.appendChild(E("div", { cls: "q" }, o.q));
    list.forEach(function (c, i) { var l = E("label", { cls: "mc" }); var cb = E("input", { type: "checkbox" }); cb.onchange = function () { sel[i] = cb.checked; if (o.scene) { while (stage.firstChild) stage.removeChild(stage.firstChild); o.scene(stage, list, sel, SIM.st); } }; l.appendChild(cb); l.appendChild(E("span", null, " " + c.t)); box.appendChild(l); });
    panel.appendChild(box);
    var b = E("button", { cls: "btn pri" }, "Xác nhận");
    b.onclick = function () { var miss = [], wrong = [];
      list.forEach(function (c, i) { if (c.pick && !sel[i]) miss.push(c); if (!c.pick && sel[i]) wrong.push(c); });
      miss.concat(wrong).forEach(function (c) { SIM.fault(c.item, c.why); });
      box.querySelectorAll("label").forEach(function (l, i) { l.classList.add(list[i].pick ? "c" : (sel[i] ? "x" : "n")); l.querySelector("input").disabled = true; });
      b.remove(); if (o.after) o.after(sel, list, SIM.st);
      SIM.msg(!miss.length && !wrong.length ? "✔ Chính xác." : (SIM.mode === "learn" ? "✗ " + miss.concat(wrong).map(function (c) { return c.why; }).join("<br>✗ ") : "Đã ghi nhận."), !miss.length && !wrong.length ? "ok" : (SIM.mode === "learn" ? "bad" : ""));
      done(); };
    panel.appendChild(b);
  } };
};
