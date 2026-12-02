// Chạy hàm buoc() GỐC của app (trích từ thoi_gian_template.html) trong Node, dt = 1 s
import fs from "fs";
const src = fs.readFileSync(new URL("./js_loi.js", import.meta.url), "utf8");
const lib = new Function(src + "\nreturn {tinhChat, trangThaiDau, buoc, rh};")();
const {D, LENH, TONG_S} = JSON.parse(fs.readFileSync(new URL("./D_kich_ban.json", import.meta.url), "utf8"));
D.tc_fn = lib.tinhChat(D.tc); D.tay = undefined;
const S = lib.trangThaiDau(D);
function remote(L){                        // giống phatLenh
  const U = S.U, t = S.t, cu = Object.assign({}, U);
  U.mode = L.mode; U.tset = L.tset; U.fan = L.fan;
  if (L.on && !cu.on){ U.on = true; U.t_on = t; }
  if (!L.on && cu.on){ U.on = false; }
  const sl = !!L.sleep, tb = !!L.turbo;
  if (sl && !cu.sleep) U.t_sleep = t; U.sleep = L.on && sl;
  if (tb && !cu.turbo) U.t_turbo = t; U.turbo = L.on && tb;
  U.eco = L.on && !!L.eco;
}
const out = []; let k = 0;
for (let i = 0; i < TONG_S; i++){
  while (k < LENH.length && LENH[k][0] <= S.t){ remote(LENH[k][1]); k++; }
  lib.buoc(S, D, 1);
  if (Math.round(S.t) % 60 === 0) out.push([S.t, S.Ta, lib.rh(S.Ta, S.w), S.f, S.d.W, S.Pdien, S.E, S.xung, S.d.Te, S.d.Tc, S.d.T2, S.ql, S.qn, S.chay ? 1 : 0]);
}
fs.writeFileSync(new URL("./ket_qua_js.json", import.meta.url), JSON.stringify(out));
console.log("JS xong", out.length, "mẫu; E =", S.E.toFixed(3), "kWh");
