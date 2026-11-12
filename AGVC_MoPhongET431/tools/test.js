// Kiểm tra lõi mô hình bằng Node:  node test.js
const fs = require('fs'), vm = require('vm');
global.W = JSON.parse(fs.readFileSync(__dirname + '/data.json', 'utf8'));
global.fm = (x, n) => (Math.abs(x) < 5e-10 ? 0 : x).toFixed(n).replace('.', ',');
global.log = (m) => { if(!S.quiet) console.log('   [log]', m); };
vm.runInThisContext(fs.readFileSync(__dirname + '/phys.js', 'utf8'));
vm.runInThisContext(`
function show(tag){ const g = x => x.toFixed(1); const r = R;
  console.log(tag.padEnd(26), 'P1', (r.p0-PATM).toFixed(2), 'P2', (r.pk-PATM).toFixed(2), 't0', g(S.Te), 'tk', g(S.Tk), 'T1', g(D.T1), 'T2', g(D.T2), 'T3', g(D.T3), 'T4', g(D.T4),
   'T6', g(D.T6), 'T8', g(D.T8), 'T9', g(D.T9), 'T10', g(D.T10), 'T11', g(D.T11), 'T12', g(D.T12), 'Tt', g(S.Tt),
   '| F1', g(D.F1), 'L/h mc', (r.mc*3600).toFixed(1), 'Q1', r.Q1.toFixed(0), 'Q2', r.Q2.toFixed(0), 'Q8', r.Q8.toFixed(0), 'Qk', r.Q6w.toFixed(0), 'Pel', r.Pel.toFixed(0),
   'SH1', g(r.SH1), 'SH2', g(r.SH2), 'SC', g(r.SC), 'w', r.w1.toFixed(2), r.w2.toFixed(2), 'y', S.y1.toFixed(2), S.y2.toFixed(2), 'ice', S.ice.toFixed(2), r.wetc?'WET':'', S.hp?'HP':'', S.lp?'LP':''); }
function reset(o){ Object.assign(S, {t:0, Te:22, Tk:22, Tt:20, M1:0, M2:0, y1:0.5, y2:0.5, mv1:0, mv2:0, q2p:0, ice:0, main:true, comp:true, pump:true, fan:100,
  sv1:false, sv2:true, vq:true, vb:false, sh1:6, sh2:6, f2:120, f3:150, ftap:120, Ttap:24, Ta:28, cc:true, pc:true, hp:false, lp:false, mcp:0}, o||{}); R = {}; }
`);
const cases = process.argv[2] ? [process.argv[2]] : null;
const run = (name, o, sec, after) => { if(cases && !name.includes(cases[0])) return; reset(o); if(sec) settle(sec); else settleTank(); show(name); if(after){ after(); } };
run('tam + IHX', {});
run('tam + bypass', {vq:false, vb:true});
run('ong canh + IHX', {sv1:true, sv2:false});
run('ca hai + IHX', {sv1:true});
run('ca hai F2=60', {sv1:true, f2:60});
run('ca hai F2=80', {sv1:true, f2:80});
run('tam cung chieu', {pc:false, cc:false});
run('tam F2=40', {f2:40});
run('tam F2=250', {f2:250});
run('F3=40', {f3:40});
run('tam SH2=12', {sh2:12});
run('tam bom tat', {pump:false}, 600);
run('ca hai SV dong', {sv2:false}, 600);
run('ong canh quat 0', {sv1:true, sv2:false, fan:0}, 900);
run('long tat (2 van dong)', {vq:false}, 600);
run('tap=0 3h', {ftap:0}, 3*3600);
