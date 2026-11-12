"""Tính bảng tính chất môi chất R513A bằng CoolProp và hiệu chỉnh máy nén theo catalogue ET 431, ghi tools/data.json.

Chạy trong thư mục tools:  python gen.py   (rồi python build.py)
    sat   bảng bão hòa theo nhiệt độ (−50…80 °C, bước 2 K): p bar (điểm sương), hl, hv J/kg, sv J/(kg·K),
          rl, rv kg/m³, cpv J/(kg·K)
    sup   lưới hơi quá nhiệt theo (t bão hòa, độ quá nhiệt): h J/kg, s J/(kg·K), r kg/m³
    dome  vòm bão hòa để vẽ đồ thị lgP-h (đến sát điểm tới hạn)
    VD    thể tích hút lý thuyết của máy nén, m³/s      ETA  hiệu suất tổng (đoạn nhiệt × cơ × điện)
Gốc entanpi, entropi: h' = 200 kJ/kg, s' = 1 kJ/(kg·K) ở 0 °C (quy ước IIR).
Hiệu chỉnh máy nén theo catalogue: năng suất lạnh 1308 W, công suất điện 514 W ở 7,2 / 54,4 °C
(giả định điều kiện thử: hơi hút 35 °C, lỏng trước tiết lưu 46,1 °C).
"""
import json
from pathlib import Path

from CoolProp.CoolProp import PropsSI

HERE = Path(__file__).parent
# R513A = R1234yf / R134a 56 / 44 % khối lượng → phần mol 0,5325 / 0,4675 (hỗn hợp gần đồng sôi, độ trượt < 0,1 K)
F = 'HEOS::R1234yf[0.5325]&R134a[0.4675]'
K0 = 273.15
H0 = PropsSI('H', 'T', K0, 'Q', 0, F) - 200e3
S0 = PropsSI('S', 'T', K0, 'Q', 0, F) - 1e3


def r(x, n=6):
    return float(f'{x:.{n}g}')


def H(*a):
    return PropsSI('H', *a, F) - H0


def S(*a):
    return PropsSI('S', *a, F) - S0


sat = {k: [] for k in ('T', 'p', 'hl', 'hv', 'sv', 'rl', 'rv', 'cpv')}
for t in range(-50, 81, 2):
    T = t + K0
    p = PropsSI('P', 'T', T, 'Q', 1, F)
    sat['T'].append(t)
    sat['p'].append(r(p / 1e5))
    sat['hl'].append(r(H('P', p, 'Q', 0)))
    sat['hv'].append(r(H('P', p, 'Q', 1)))
    sat['sv'].append(r(S('P', p, 'Q', 1)))
    sat['rl'].append(r(PropsSI('D', 'P', p, 'Q', 0, F)))
    sat['rv'].append(r(PropsSI('D', 'P', p, 'Q', 1, F)))
    sat['cpv'].append(r(PropsSI('C', 'P', p, 'Q', 1, F)))

TS = list(range(-50, 81, 5))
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
while t < 94:
    try:
        p = PropsSI('P', 'T', t + K0, 'Q', 1, F)
        a, b = H('P', p, 'Q', 0), H('P', p, 'Q', 1)
        if b - a > 3e3 and (not dome['hl'] or a > dome['hl'][-1]):
            dome['p'].append(r(p / 1e5)); dome['hl'].append(r(a)); dome['hv'].append(r(b))
    except Exception:
        pass          # CoolProp không hội tụ ở một số điểm gần tới hạn của hỗn hợp: bỏ qua
    t += 2.0
# Khép vòm tại điểm tới hạn R513A (94,9 °C; 37,7 bar – số liệu nhà sản xuất), entanpi lấy trung bình hai nhánh
dome['pc'] = 37.7
dome['hc'] = r((dome['hl'][-1] + dome['hv'][-1]) / 2)
print('Vòm bão hòa:', len(dome['p']), 'điểm; p cuối', dome['p'][-1], 'bar')

# Hiệu chỉnh máy nén
p0 = PropsSI('P', 'T', 7.2 + K0, 'Q', 1, F)
pk = PropsSI('P', 'T', 54.4 + K0, 'Q', 1, F)
h1 = H('P', p0, 'T', 35 + K0); s1 = S('P', p0, 'T', 35 + K0); r1 = PropsSI('D', 'P', p0, 'T', 35 + K0, F)
h4 = H('T', 46.1 + K0, 'Q', 0)
h2s = PropsSI('H', 'P', pk, 'S', s1 + S0, F) - H0
m = 1308 / (h1 - h4)
etav = 0.92 - 0.04 * pk / p0
VD = m / (r1 * etav)
ETA = m * (h2s - h1) / 514
print(f'm = {m*3600:.2f} kg/h; ηv = {etav:.3f}; VD = {VD*3600:.3f} m³/h; ETA = {ETA:.3f}')

d = {'sat': sat, 'sup': sup, 'dome': dome, 'VD': r(VD), 'ETA': r(ETA, 4)}
(HERE / 'data.json').write_text(json.dumps(d, separators=(',', ':')), encoding='utf-8')
print('Đã ghi data.json –', len((HERE / 'data.json').read_text()), 'ký tự')
