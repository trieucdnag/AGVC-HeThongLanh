"""Tính bảng tính chất nước – hơi nước bão hòa bằng CoolProp, ghi tools/data.json.

Chạy trong thư mục tools:  python gen.py   (rồi python build.py)
Bảng dùng cho mô hình bình ngưng tụ WL 230: 0…140 °C, bước 2 K.
    p    áp suất bão hòa, bar
    hfg  nhiệt ẩn hóa hơi, J/kg
    rl   khối lượng riêng nước sôi, kg/m³      rv  khối lượng riêng hơi bão hòa khô, kg/m³
    k    hệ số dẫn nhiệt nước sôi, W/(m·K)     mu  độ nhớt động lực nước sôi, Pa·s
    cp   nhiệt dung riêng nước sôi, J/(kg·K)
"""
import json
from pathlib import Path

from CoolProp.CoolProp import PropsSI

HERE = Path(__file__).parent
F = 'Water'


def r(x, n=6):
    return float(f'{x:.{n}g}')


d = {k: [] for k in ('T', 'p', 'hfg', 'rl', 'rv', 'k', 'mu', 'cp')}
for t in range(0, 141, 2):
    K = t + 273.15 if t > 0 else 273.16
    d['T'].append(t)
    d['p'].append(r(PropsSI('P', 'T', K, 'Q', 0, F) / 1e5))
    d['hfg'].append(r(PropsSI('H', 'T', K, 'Q', 1, F) - PropsSI('H', 'T', K, 'Q', 0, F)))
    d['rl'].append(r(PropsSI('D', 'T', K, 'Q', 0, F)))
    d['rv'].append(r(PropsSI('D', 'T', K, 'Q', 1, F)))
    d['k'].append(r(PropsSI('L', 'T', K, 'Q', 0, F)))
    d['mu'].append(r(PropsSI('V', 'T', K, 'Q', 0, F)))
    d['cp'].append(r(PropsSI('C', 'T', K, 'Q', 0, F)))

(HERE / 'data.json').write_text(json.dumps(d, separators=(',', ':')), encoding='utf-8')
print('Đã ghi data.json –', len(d['T']), 'điểm')
