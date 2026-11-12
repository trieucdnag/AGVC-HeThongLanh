"""Tính bảng tính chất R1233zd(E) bão hòa, ghi tools/data.json.

Chạy trong thư mục tools:  python gen.py   (rồi python build.py)
Bảng dùng cho mô hình ống bay hơi WL 210: 0…110 °C, bước 1 K.
    p    áp suất bão hòa, bar (tuyệt đối)
    rl   khối lượng riêng lỏng sôi, kg/m³       rv   khối lượng riêng hơi bão hòa khô, kg/m³
    hl   entanpi lỏng sôi, J/kg                  hv   entanpi hơi bão hòa khô, J/kg
    cl   nhiệt dung riêng lỏng sôi, J/(kg·K)     cv   nhiệt dung riêng hơi bão hòa khô, J/(kg·K)
    kl   hệ số dẫn nhiệt lỏng, W/(m·K)           kv   hệ số dẫn nhiệt hơi, W/(m·K)
    ml   độ nhớt động lực lỏng, Pa·s             mv   độ nhớt động lực hơi, Pa·s
    sg   sức căng bề mặt, N/m

Tính chất nhiệt động (p, ρ, h, c_p) lấy từ CoolProp. CoolProp chưa có mô hình độ nhớt, dẫn nhiệt và sức căng bề mặt
cho R1233zd(E), nên các đại lượng kl, kv, ml, mv, sg dùng tương quan ước lượng theo số liệu công bố
(sai số vài phần trăm – đủ cho mô phỏng giảng dạy).
"""
import json
import math
from pathlib import Path

from CoolProp.CoolProp import PropsSI

HERE = Path(__file__).parent
F = 'R1233zd(E)'
TC = PropsSI('Tcrit', F)


def r(x, n=6):
    return float(f'{x:.{n}g}')


d = {k: [] for k in ('T', 'p', 'rl', 'rv', 'hl', 'hv', 'cl', 'cv', 'kl', 'kv', 'ml', 'mv', 'sg')}
for t in range(0, 111):
    K = t + 273.15
    d['T'].append(t)
    d['p'].append(r(PropsSI('P', 'T', K, 'Q', 0, F) / 1e5))
    d['rl'].append(r(PropsSI('D', 'T', K, 'Q', 0, F)))
    d['rv'].append(r(PropsSI('D', 'T', K, 'Q', 1, F)))
    d['hl'].append(r(PropsSI('H', 'T', K, 'Q', 0, F)))
    d['hv'].append(r(PropsSI('H', 'T', K, 'Q', 1, F)))
    d['cl'].append(r(PropsSI('C', 'T', K, 'Q', 0, F)))
    d['cv'].append(r(PropsSI('C', 'T', K, 'Q', 1, F)))
    # Tương quan ước lượng (CoolProp chưa có mô hình truyền chất cho R1233zd(E))
    d['kl'].append(r(0.0900 - 0.00028 * t))
    d['kv'].append(r(0.0088 + 0.00005 * t))
    d['ml'].append(r(math.exp(-11.402 + 1096.0 / K)))
    d['mv'].append(r(9.5e-6 + 3.2e-8 * t))
    d['sg'].append(r(0.06195 * (1 - K / TC) ** 1.277))

d['pc'] = r(PropsSI('Pcrit', F) / 1e5)
d['M'] = r(PropsSI('M', F) * 1000)
(HERE / 'data.json').write_text(json.dumps(d, separators=(',', ':')), encoding='utf-8')
print('Đã ghi data.json –', len(d['T']), 'điểm; t_s(1,013 bar) =',
      round(PropsSI('T', 'P', 101325, 'Q', 0, F) - 273.15, 2), '°C')
