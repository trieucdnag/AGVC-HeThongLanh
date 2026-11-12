"""Tính trước áp suất các mức (cao áp, hạ áp, trung gian…) của từng hệ thống bằng CoolProp → data.json.

Mỗi mức: môi chất, nhiệt độ bão hòa, phía điểm sương (hạ áp) hay điểm sôi (cao áp).
Mức 'fixed' là áp suất nước (bar dư) đặt sẵn. Mức 'vac' là áp suất tuyệt đối (kPa) của nước – máy hấp thụ.
Chạy:  python gen.py  →  python build.py
"""
import json
import math
from pathlib import Path

import CoolProp.CoolProp as CP

HERE = Path(__file__).parent
K = 273.15


def psat(fluid, t, side):
    q = 1 if side == 'dew' else 0
    return CP.PropsSI('P', 'T', t + K, 'Q', q, fluid) / 1e5  # bar tuyệt đối


def tsat(fluid, p_bar, side='dew'):
    q = 1 if side == 'dew' else 0
    return CP.PropsSI('T', 'P', p_bar * 1e5, 'Q', q, fluid) - K


# (môi chất, t bão hòa, phía)
LEVELS = {
    'mot_cap': {'H': ('R404A', 40, 'bub'), 'L': ('R404A', -10, 'dew')},
    'ac_mono': {'H': ('R32', 45, 'bub'), 'L': ('R32', 7, 'dew')},
    'ac_inv': {'H': ('R32', 45, 'bub'), 'L': ('R32', 7, 'dew'),
               'Hs': ('R32', 47, 'bub'), 'Ls': ('R32', 0, 'dew')},
    'kho_2nd': {'H': ('R404A', 40, 'bub'), 'L': ('R404A', -28, 'dew'), 'L2': ('R404A', -8, 'dew')},
    'kho_3mn': {'H': ('R404A', 40, 'bub'), 'L': ('R404A', -25, 'dew')},
    'kho_dc': {'H': ('R404A', 38, 'bub'), 'L': ('R404A', -28, 'dew'), 'L2': ('R404A', -8, 'dew')},
    'hai_cap': {'H': ('R717', 35, 'bub'), 'L': ('R717', -35, 'dew'), 'M': 'geo'},
    'ghep_tang': {'HH': ('R404A', 40, 'bub'), 'HL': ('R404A', -35, 'dew'),
                  'LH': ('R23', -30, 'bub'), 'LL': ('R23', -80, 'dew')},
    'tu_lanh_mono': {'H': ('R600a', 42, 'bub'), 'L': ('R600a', -25, 'dew')},
    'tu_lanh_sbs': {'H': ('R600a', 40, 'bub'), 'LF': ('R600a', -27, 'dew'), 'LR': ('R600a', -10, 'dew')},
    'may_da': {'H': ('R404A', 40, 'bub'), 'L': ('R404A', -22, 'dew'),
               'Hr': ('R404A', 28, 'bub'), 'Lr': ('R404A', 10, 'dew')},
    'water_chiller': {'H': ('R134a', 38, 'bub'), 'L': ('R134a', 3, 'dew'),
                      'W1': ('fixed', 2.8), 'W2': ('fixed', 3.6)},
    'vrv': {'H': ('R410A', 46, 'bub'), 'L': ('R410A', 6, 'dew'),
            'Hs': ('R410A', 45, 'bub'), 'Ls': ('R410A', -2, 'dew')},
    'hap_thu': {'AH': ('vac', 40), 'AL': ('vac', 5)},
}
# Áp suất cân bằng khi máy dừng (môi chất ở nhiệt độ phòng); R23 lấy 20 °C (dưới điểm tới hạn 26 °C)
T_EQ = {'R23': 20}


def main():
    out = {}
    for sid, lv in LEVELS.items():
        d = {}
        for key, spec in lv.items():
            if spec == 'geo':
                continue
            if spec[0] == 'fixed':
                d[key] = {'u': 'w', 'pg': spec[1]}
            elif spec[0] == 'vac':
                p = psat('Water', spec[1], 'dew') * 100  # kPa
                d[key] = {'u': 'vac', 'kpa': round(p, 3), 't': spec[1], 'f': 'H2O'}
            else:
                f, t, side = spec
                p = psat(f, t, side)
                d[key] = {'u': 'r', 'p': round(p, 3), 't': t, 'f': f}
        if 'M' in lv:  # áp suất trung gian tối ưu ptg = √(p0·pk)
            f = d['L']['f']
            p = math.sqrt(d['L']['p'] * d['H']['p'])
            d['M'] = {'u': 'r', 'p': round(p, 3), 't': round(tsat(f, p), 1), 'f': f}
        out[sid] = d
    eq = {}
    for f in ['R404A', 'R32', 'R717', 'R23', 'R600a', 'R134a', 'R410A']:
        t = T_EQ.get(f, 30)
        eq[f] = {'p': round(psat(f, t, 'dew'), 3), 't': t}
    eq['H2O'] = {'kpa': round(psat('Water', 30, 'dew') * 100, 3), 't': 30}
    (HERE / 'data.json').write_text(json.dumps({'lv': out, 'eq': eq}, ensure_ascii=False), encoding='utf-8')
    print('Đã ghi data.json')


if __name__ == '__main__':
    main()
