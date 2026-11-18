"""Tính bảng tính chất môi chất bằng CoolProp cho mô phỏng dòng môi chất trong hệ thống lạnh 4 thiết bị, ghi tools/data.json.

Chạy trong thư mục tools:  python gen.py   (rồi python build.py)
Mỗi môi chất (R22, R32, R410A, R134a, R404A, R407C, R507A, R290, R600a, R1234yf, R1234ze(E), R717):
    sat   bảng bão hòa theo nhiệt độ điểm sương T (−45…70 °C, bước 1 K): p bar (áp suất điểm sương ở T),
          pl bar (áp suất điểm sôi ở T), hl, sl lỏng bão hòa ở cùng áp suất p, tb °C nhiệt độ điểm sôi ở p
          (môi chất có độ trượt nhiệt độ như R407C: tb < T), hlT J/kg lỏng bão hòa ở nhiệt độ T (dùng cho lỏng quá lạnh),
          hv, sv hơi bão hòa khô, rl kg/m³ lỏng ở T, rv kg/m³, cpl, cpv J/(kg·K)
    sup   lưới hơi quá nhiệt theo (t bão hòa bước 5 K, độ quá nhiệt 0…150 K bước 5 K): h J/kg, s J/(kg·K), r kg/m³
    dome  vòm bão hòa để vẽ đồ thị lgP-h (đến sát điểm tới hạn), pc bar, tc °C
Gốc entanpi, entropi: h' = 200 kJ/kg, s' = 1 kJ/(kg·K) ở 0 °C (quy ước IIR).
"""
import json
from pathlib import Path

from CoolProp.CoolProp import PropsSI

HERE = Path(__file__).parent
K0 = 273.15
FLUIDS = ['R22', 'R32', 'R410A', 'R134a', 'R404A', 'R407C', 'R507A', 'R290', 'R600a', 'R1234yf', 'R1234ze(E)', 'R717']


def r(x, n=6):
    return float(f'{x:.{n}g}')


out = {}
for F in FLUIDS:
    H0 = PropsSI('H', 'T', K0, 'Q', 0, F) - 200e3
    S0 = PropsSI('S', 'T', K0, 'Q', 0, F) - 1e3
    H = lambda *a: PropsSI('H', *a, F) - H0
    S = lambda *a: PropsSI('S', *a, F) - S0
    sat = {k: [] for k in ('T', 'p', 'pl', 'tb', 'hl', 'hlT', 'hv', 'sl', 'sv', 'rl', 'rv', 'cpl', 'cpv')}
    for t in range(-45, 71):
        T = t + K0
        pv, pl = PropsSI('P', 'T', T, 'Q', 1, F), PropsSI('P', 'T', T, 'Q', 0, F)
        sat['T'].append(t); sat['p'].append(r(pv / 1e5)); sat['pl'].append(r(pl / 1e5))
        sat['tb'].append(r(PropsSI('T', 'P', pv, 'Q', 0, F) - K0, 5))
        sat['hl'].append(r(H('P', pv, 'Q', 0))); sat['hlT'].append(r(H('T', T, 'Q', 0))); sat['hv'].append(r(H('T', T, 'Q', 1)))
        sat['sl'].append(r(S('P', pv, 'Q', 0))); sat['sv'].append(r(S('T', T, 'Q', 1)))
        sat['rl'].append(r(PropsSI('D', 'T', T, 'Q', 0, F))); sat['rv'].append(r(PropsSI('D', 'T', T, 'Q', 1, F)))
        sat['cpl'].append(r(PropsSI('C', 'T', T, 'Q', 0, F))); sat['cpv'].append(r(PropsSI('C', 'T', T, 'Q', 1, F)))
    TS = list(range(-45, 71, 5))
    DSH = list(range(0, 151, 5))
    sup = {'T': TS, 'D': DSH, 'h': [], 's': [], 'r': []}
    for t in TS:
        p = PropsSI('P', 'T', t + K0, 'Q', 1, F)
        rh, rs, rr = [], [], []
        for d in DSH:
            if d == 0:
                rh.append(r(H('P', p, 'Q', 1))); rs.append(r(S('P', p, 'Q', 1))); rr.append(r(PropsSI('D', 'P', p, 'Q', 1, F)))
            else:
                T = t + d + K0
                rh.append(r(H('P', p, 'T', T))); rs.append(r(S('P', p, 'T', T))); rr.append(r(PropsSI('D', 'P', p, 'T', T, F)))
        sup['h'].append(rh); sup['s'].append(rs); sup['r'].append(rr)
    Tc, Pc = PropsSI('Tcrit', F), PropsSI('pcrit', F)
    dome = {'p': [], 'hl': [], 'hv': []}
    t = -60.0
    while t < Tc - K0 - 0.05:
        try:
            p = PropsSI('P', 'T', t + K0, 'Q', 1, F)
            a, b = H('P', p, 'Q', 0), H('P', p, 'Q', 1)
            if b > a:
                dome['p'].append(r(p / 1e5)); dome['hl'].append(r(a)); dome['hv'].append(r(b))
        except Exception:
            pass          # CoolProp không hội tụ sát điểm tới hạn: bỏ qua
        t += 2.0 if t < Tc - K0 - 10 else 0.5
    dome['pc'] = r(Pc / 1e5); dome['tc'] = r(Tc - K0, 4)
    dome['hc'] = r((dome['hl'][-1] + dome['hv'][-1]) / 2)
    out[F] = {'sat': sat, 'sup': sup, 'dome': dome}
    print(F, 'tới hạn', dome['tc'], '°C', dome['pc'], 'bar; vòm', len(dome['p']), 'điểm')

(HERE / 'data.json').write_text(json.dumps(out, separators=(',', ':')), encoding='utf-8')
print('Đã ghi data.json –', len((HERE / 'data.json').read_text()), 'ký tự')
