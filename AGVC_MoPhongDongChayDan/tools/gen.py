"""Tính bảng tính chất nhiệt động – truyền dẫn của môi chất bằng CoolProp, ghi tools/data.json
cho mô phỏng dòng chảy hai pha trong dàn bay hơi và dàn ngưng tụ.

Chạy trong thư mục tools:  python gen.py   (rồi python build.py)
Mỗi môi chất:
    sat   bảng bão hòa theo nhiệt độ điểm sương T (−45…65 °C, bước 1 K), tính tại áp suất p = p_sương(T):
          p bar, tb °C nhiệt độ điểm sôi ở p (môi chất có độ trượt nhiệt độ: tb < T),
          hl, hv J/kg; rl, rv kg/m³; ml, mv Pa·s; kl, kv W/(m·K); cl, cv J/(kg·K); sg N/m sức căng bề mặt
    sup   lưới hơi quá nhiệt theo (t bão hòa bước 5 K, độ quá nhiệt 0…100 K bước 5 K): h, r, m, k, c
    dome  vòm bão hòa để vẽ đồ thị lgP-h; pc bar, tc °C, M g/mol (cho tương quan sôi bọt Cooper)
Gốc entanpi: h' = 200 kJ/kg ở 0 °C (quy ước IIR).
"""
import json
from pathlib import Path

from CoolProp.CoolProp import PropsSI

HERE = Path(__file__).parent
K0 = 273.15
FLUIDS = ['R22', 'R32', 'R134a', 'R410A', 'R404A', 'R407C', 'R290', 'R600a', 'R1234yf', 'R717']


def r(x, n=5):
    return x if x != x else float(f'{x:.{n}g}')


def safe(k, F, *a):
    """PropsSI; nếu bộ giải tương tự (ECS) không hội tụ ở đúng bão hòa thì lấy lệch 0,05 K vào vùng một pha."""
    try:
        return PropsSI(k, *a, F)
    except ValueError:
        pass
    if a[2] == 'Q':
        p, q = a[1], a[3]
        T = PropsSI('T', 'P', p, 'Q', q, F)
        for d in (0.05, 0.5, 2.0):
            try:
                return PropsSI(k, 'P', p, 'T', T + (d if q == 1 else -d), F)
            except ValueError:
                pass
    return float('nan')       # điền sau bằng nội suy theo các điểm lân cận (fill_nan)


def fill_nan(v):
    """Thay giá trị NaN bằng nội suy / ngoại suy tuyến tính theo chỉ số."""
    ok = [i for i, x in enumerate(v) if x == x]
    for i, x in enumerate(v):
        if x != x:
            lo = [j for j in ok if j < i][-2:]
            hi = [j for j in ok if j > i][:2]
            a, b = (lo[-1], hi[0]) if lo and hi else ((hi[0], hi[1]) if not lo else (lo[0], lo[1]))
            v[i] = r(v[a] + (v[b] - v[a]) * (i - a) / (b - a))
    return v


out = {}
for F in FLUIDS:
    H0 = PropsSI('H', 'T', K0, 'Q', 0, F) - 200e3
    sat = {k: [] for k in ('T', 'p', 'tb', 'hl', 'hv', 'rl', 'rv', 'ml', 'mv', 'kl', 'kv', 'cl', 'cv', 'sg')}
    for t in range(-45, 66):
        T = t + K0
        p = PropsSI('P', 'T', T, 'Q', 1, F)
        L = lambda k: safe(k, F, 'P', p, 'Q', 0)
        V = lambda k: safe(k, F, 'P', p, 'Q', 1)
        sat['T'].append(t); sat['p'].append(r(p / 1e5, 6)); sat['tb'].append(r(L('T') - K0, 5))
        sat['hl'].append(r(L('H') - H0, 6)); sat['hv'].append(r(V('H') - H0, 6))
        sat['rl'].append(r(L('D'))); sat['rv'].append(r(V('D')))
        sat['ml'].append(r(L('V'))); sat['mv'].append(r(V('V')))
        sat['kl'].append(r(L('L'))); sat['kv'].append(r(V('L')))
        sat['cl'].append(r(L('C'))); sat['cv'].append(r(V('C')))
        sat['sg'].append(r(L('I')))
    for k in sat:
        sat[k] = fill_nan(sat[k])
    TS = list(range(-45, 66, 5))
    DSH = list(range(0, 101, 5))
    sup = {'T': TS, 'D': DSH, 'h': [], 'r': [], 'm': [], 'k': [], 'c': []}
    for t in TS:
        p = PropsSI('P', 'T', t + K0, 'Q', 1, F)
        row = {k: [] for k in 'hrmkc'}
        for d in DSH:
            a = ('P', p, 'Q', 1) if d == 0 else ('P', p, 'T', t + d + K0)
            row['h'].append(r(safe('H', F, *a) - H0, 6)); row['r'].append(r(safe('D', F, *a)))
            row['m'].append(r(safe('V', F, *a))); row['k'].append(r(safe('L', F, *a)))
            row['c'].append(r(safe('C', F, *a)))
        for k in 'hrmkc':
            sup[k].append(fill_nan(row[k]))
    Tc, Pc = PropsSI('Tcrit', F), PropsSI('pcrit', F)
    dome = {'p': [], 'hl': [], 'hv': []}
    t = -60.0
    while t < Tc - K0 - 0.05:
        try:
            p = PropsSI('P', 'T', t + K0, 'Q', 1, F)
            a, b = PropsSI('H', 'P', p, 'Q', 0, F) - H0, PropsSI('H', 'P', p, 'Q', 1, F) - H0
            if b > a:
                dome['p'].append(r(p / 1e5)); dome['hl'].append(r(a)); dome['hv'].append(r(b))
        except Exception:
            pass          # CoolProp không hội tụ sát điểm tới hạn: bỏ qua
        t += 2.0 if t < Tc - K0 - 10 else 0.5
    dome['pc'] = r(Pc / 1e5); dome['tc'] = r(Tc - K0, 4)
    dome['hc'] = r((dome['hl'][-1] + dome['hv'][-1]) / 2)
    out[F] = {'sat': sat, 'sup': sup, 'dome': dome, 'M': r(PropsSI('M', F) * 1000, 5)}
    print(F, 'tới hạn', dome['tc'], '°C', dome['pc'], 'bar; σ(0 °C) =', sat['sg'][45])

(HERE / 'data.json').write_text(json.dumps(out, separators=(',', ':')), encoding='utf-8')
print('Đã ghi data.json –', len((HERE / 'data.json').read_text()), 'ký tự')
