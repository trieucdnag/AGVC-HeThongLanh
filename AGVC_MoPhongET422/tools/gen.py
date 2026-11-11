"""Tính bảng tính chất môi chất R449A bằng CoolProp và hiệu chỉnh máy nén theo catalogue ET 422, ghi tools/data.json.

Chạy trong thư mục tools:  python gen.py   (rồi python build.py)
    sat   bảng bão hòa theo nhiệt độ điểm sương (−50…62 °C, bước 2 K): p bar; hv, sv, rv, cpv của hơi bão hòa khô;
          Tb nhiệt độ điểm sôi ở cùng áp suất; hl, rl, cpl của lỏng sôi
    sup   lưới hơi quá nhiệt theo (t điểm sương, độ quá nhiệt): h J/kg, s J/(kg·K), r kg/m³
    dome  vòm bão hòa để vẽ đồ thị lgP-h
    VD    thể tích hút lý thuyết của máy nén, m³/s      ETA  hiệu suất tổng (đoạn nhiệt × cơ × điện)
R449A là hỗn hợp không đồng sôi R32 / R125 / R1234yf / R134a = 24,3 / 24,7 / 25,3 / 25,7 % khối lượng
(độ trượt nhiệt độ khoảng 4 – 6 K): nhiệt độ bay hơi lấy theo điểm sương, nhiệt độ lỏng theo điểm sôi.
Gốc entanpi, entropi: h' = 200 kJ/kg, s' = 1 kJ/(kg·K) của lỏng sôi ở 0 °C (quy ước IIR).
Hiệu chỉnh máy nén theo catalogue: năng suất lạnh 1640 W, công suất điện 980 W ở −10 / 50 °C
(giả định điều kiện thử: nhiệt độ điểm sương, hơi hút 20 °C, lỏng không quá lạnh).
"""
import json
from pathlib import Path

from CoolProp.CoolProp import PropsSI

HERE = Path(__file__).parent
MW = {'R32': 52.024, 'R125': 120.021, 'R1234yf': 114.042, 'R134a': 102.032}
WT = {'R32': .243, 'R125': .247, 'R1234yf': .253, 'R134a': .257}
_n = {k: WT[k] / MW[k] for k in WT}
F = 'HEOS::' + '&'.join(f'{k}[{_n[k] / sum(_n.values()):.5f}]' for k in _n)
K0 = 273.15
H0 = PropsSI('H', 'T', K0, 'Q', 0, F) - 200e3
S0 = PropsSI('S', 'T', K0, 'Q', 0, F) - 1e3


def r(x, n=6):
    return float(f'{x:.{n}g}')


def H(*a):
    return PropsSI('H', *a, F) - H0


def S(*a):
    return PropsSI('S', *a, F) - S0


sat = {k: [] for k in ('T', 'p', 'Tb', 'hl', 'hv', 'sv', 'rl', 'rv', 'cpv', 'cpl')}
for t in range(-50, 63, 2):
    p = PropsSI('P', 'T', t + K0, 'Q', 1, F)
    sat['T'].append(t)
    sat['p'].append(r(p / 1e5))
    sat['Tb'].append(r(PropsSI('T', 'P', p, 'Q', 0, F) - K0, 5))
    sat['hl'].append(r(H('P', p, 'Q', 0)))
    sat['hv'].append(r(H('P', p, 'Q', 1)))
    sat['sv'].append(r(S('P', p, 'Q', 1)))
    sat['rl'].append(r(PropsSI('D', 'P', p, 'Q', 0, F)))
    sat['rv'].append(r(PropsSI('D', 'P', p, 'Q', 1, F)))
    sat['cpv'].append(r(PropsSI('C', 'P', p, 'Q', 1, F)))
    sat['cpl'].append(r(PropsSI('C', 'P', p, 'Q', 0, F)))

TS = list(range(-50, 61, 5))
DSH = list(range(0, 131, 10))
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

dome = {'p': [], 'hl': [], 'hv': []}
t = -50.0
while t < 80:
    try:
        p = PropsSI('P', 'T', t + K0, 'Q', 1, F)
        a, b = H('P', p, 'Q', 0), H('P', p, 'Q', 1)
        if b - a > 3e3 and (not dome['hl'] or a > dome['hl'][-1]):
            dome['p'].append(r(p / 1e5)); dome['hl'].append(r(a)); dome['hv'].append(r(b))
    except Exception:
        pass          # CoolProp không hội tụ ở một số điểm gần tới hạn của hỗn hợp: bỏ qua
    t += 2.0
# Khép vòm tại điểm tới hạn R449A (82,1 °C; 44,5 bar – số liệu nhà sản xuất), entanpi lấy trung bình hai nhánh
dome['pc'] = 44.5
dome['hc'] = r((dome['hl'][-1] + dome['hv'][-1]) / 2)
print('Vòm bão hòa:', len(dome['p']), 'điểm; p cuối', dome['p'][-1], 'bar')

# Hiệu chỉnh máy nén
p0 = PropsSI('P', 'T', -10 + K0, 'Q', 1, F)
pk = PropsSI('P', 'T', 50 + K0, 'Q', 1, F)
h1 = H('P', p0, 'T', 20 + K0); s1 = S('P', p0, 'T', 20 + K0); r1 = PropsSI('D', 'P', p0, 'T', 20 + K0, F)
h4 = H('P', pk, 'Q', 0)
h2s = PropsSI('H', 'P', pk, 'S', s1 + S0, F) - H0
m = 1640 / (h1 - h4)
etav = 0.92 - 0.04 * pk / p0
VD = m / (r1 * etav)
ETA = m * (h2s - h1) / 980
print(f'm = {m*3600:.2f} kg/h; ηv = {etav:.3f}; VD = {VD*3600:.3f} m³/h; ETA = {ETA:.3f}')

d = {'sat': sat, 'sup': sup, 'dome': dome, 'VD': r(VD), 'ETA': r(ETA, 4)}
(HERE / 'data.json').write_text(json.dumps(d, separators=(',', ':')), encoding='utf-8')
print('Đã ghi data.json –', len((HERE / 'data.json').read_text()), 'ký tự')
