// Chạy lõi sim.js trong Node theo kịch bản trong tệp JSON (dùng cho kiem_tra_sim.py)
import fs from "fs";
import {createRequire} from "module";
const require = createRequire(import.meta.url);
const SIM = require("./sim.js");
const vao = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const D = vao.D; D.tc_fn = SIM.tinhChat(D.tc);
const K = vao.K; K.lich = vao.lich;
const M = D.mlp, W = Object.assign({}, SIM.DK.W);
const out = {};
for (const kieu of vao.kieu){
  const B = SIM.taoBoMoPhong(D, K, kieu);
  if (vao.nap_ls) for (let i = 0; i < 61; i++) SIM.lsThem(B.ctl, B.S.Ta, false);   // như bài so sánh Python
  const r = [], qd = [];
  for (let s = 0; s < vao.giay; s++){
    const tt = Math.round(B.S.t);
    SIM.chayMotGiay(B, D, K, M, W);
    if (kieu === "ai" && tt % 60 === 0 && B.ctl.ai && B.ctl.ai.ok) qd.push([tt, B.ctl.ai.best.f, B.ctl.ai.best.q, B.ctl.ai.best.J]);
    if (Math.round(B.S.t) % 60 === 0) r.push([B.S.t, B.S.Ta, B.S.f, B.S.E, B.S.xung, B.S.d.T2]);
  }
  out[kieu] = {r, qd, so_kd: B.S.so_kd, tu_kiem_tra: SIM.mlpTuKiemTra(M)};
}
fs.writeFileSync(process.argv[3], JSON.stringify(out));
