"""Tính trước thông số môi chất của từng hệ thống, cho từng loại gas lạnh, bằng CoolProp → data.json.

- Mức áp suất (H, L, M…): giữ nhiệt độ bão hòa t0, tk của hệ thống; đổi gas thì áp suất thay đổi.
- Trạng thái môi chất tại từng điểm (mã trạng thái/mức): áp suất, nhiệt độ, nhiệt độ bão hòa,
  độ quá nhiệt / độ quá lạnh / độ khô x – nén đoạn nhiệt với hiệu suất 0,7; tiết lưu đẳng entanpi.
- Mức 'fixed' là nước (bar dư); máy hấp thụ dùng nước – LiBr (áp suất tuyệt đối kPa).
Chạy:  python gen.py  →  python build.py
"""
import json
import math
from pathlib import Path

import CoolProp.CoolProp as CP

HERE = Path(__file__).parent
K = 273.15
ETA = 0.7          # hiệu suất nén đoạn nhiệt
PATM = 1.01325


def P(fl, t, q):
    return CP.PropsSI('P', 'T', t + K, 'Q', q, fl) / 1e5


def prop(o, a, va, b, vb, fl):
    return CP.PropsSI(o, a, va, b, vb, fl)


# ---------------- Gas lạnh cho từng hệ thống (gas đầu tiên = gas của ứng dụng gốc) ----------------
GASES = {
    'mot_cap': ['R404A', 'R507A', 'R134a', 'R22', 'R290'],
    'ac_mono': ['R32', 'R410A', 'R22', 'R290'],
    'ac_inv': ['R32', 'R410A', 'R290'],
    'kho_3mn': ['R404A', 'R507A', 'R22', 'R134a'],
    'kho_dc': ['R404A', 'R507A', 'R134a', 'R22'],
    'hai_cap': ['R717', 'R404A', 'R507A', 'R22'],
    'ghep_tang': ['R404A/R23', 'R507A/R23', 'R134a/R23', 'R290/R170'],
    'tu_lanh_mono': ['R600a', 'R134a', 'R290'],
    'tu_lanh_sbs': ['R600a', 'R134a'],
    'may_da': ['R404A', 'R507A', 'R22', 'R134a'],
    'water_chiller': ['R134a', 'R1234ze(E)'],
    'hap_thu': ['H2O/LiBr'],
}
NAME = {'R1234ze(E)': 'R1234ze', 'H2O/LiBr': 'Nước – LiBr'}

# Mức áp suất: (nhiệt độ bão hòa, phía 'bub' cao áp | 'dew' hạ áp, tầng 0 = cao / 1 = thấp của ghép tầng)
LEVELS = {
    'mot_cap': {'H': (40, 'bub'), 'L': (-10, 'dew')},
    'ac_mono': {'H': (45, 'bub'), 'L': (7, 'dew')},
    'ac_inv': {'H': (46, 'bub'), 'L': (7, 'dew')},
    'kho_3mn': {'H': (38, 'bub'), 'L': (-31, 'dew'), 'L2': (-8, 'dew')},
    'kho_dc': {'H': (36, 'bub'), 'L': (-25, 'dew'), 'L2': (-2, 'dew')},
    'hai_cap': {'H': (35, 'bub'), 'L': (-35, 'dew'), 'M': 'geo'},
    'ghep_tang': {'HH': (40, 'bub', 0), 'HL': (-35, 'dew', 0), 'LH': (-30, 'bub', 1), 'LL': (-80, 'dew', 1)},
    'tu_lanh_mono': {'H': (42, 'bub'), 'L': (-25, 'dew')},
    'tu_lanh_sbs': {'H': (40, 'bub'), 'LF': (-27, 'dew'), 'LR': (-10, 'dew')},
    'may_da': {'H': (40, 'bub'), 'L': (-22, 'dew'), 'Hr': (28, 'bub'), 'Lr': (10, 'dew')},
    'water_chiller': {'H': (38, 'bub'), 'L': (3, 'dew'), 'W1': ('fixed', 2.8), 'W2': ('fixed', 3.6)},
    'hap_thu': {'AHH': ('vac', 90), 'AH': ('vac', 36), 'AL': ('vac', 4.4), 'W': ('fixed', 2.5)},
}
# Độ quá nhiệt hơi hút (K)
SH = {'ac_mono': 5, 'ac_inv': 5, 'tu_lanh_mono': 5, 'tu_lanh_sbs': 5, 'water_chiller': 2}
# Các cấp nén: (tên, mức hút, mức đẩy, chế độ hoặc None)
STAGES = {
    'hai_cap': [('Máy nén hạ áp', 'L', 'M', None), ('Máy nén cao áp', 'M', 'H', None)],
    'ghep_tang': [('Tầng cao', 'HL', 'HH', None), ('Tầng thấp', 'LL', 'LH', None)],
    'tu_lanh_sbs': [('Cấp dàn F (ngăn đông)', 'LF', 'H', 'F'), ('Cấp dàn R (ngăn mát)', 'LR', 'H', 'R')],
    'may_da': [('Làm đá', 'L', 'H', 'lam'), ('Ra đá (gas nóng)', 'Lr', 'Hr', 'ra')],
    'kho_3mn': [('Cụm máy nén (hút từ kho đông và sau EPR kho mát)', 'L', 'H', None)],
    'kho_dc': [('Máy nén (hút sau KVP – buồng đông)', 'L', 'H', None)],
}
# Nguồn hút của máy nén cho từng mức đẩy (theo chế độ nếu có)
HGSRC = {'tu_lanh_sbs': {'H': {'F': 'LF', 'R': 'LR'}}, 'may_da': {'H': 'L', 'Hr': 'Lr'},
         'hai_cap': {'M': 'L', 'H': 'M'}, 'ghep_tang': {'HH': 'HL', 'LH': 'LL'}}
WATER_T = {'water_chiller': {'cw1/W1': 32, 'cw2/W1': 37, 'chw1/W2': 7, 'chw2/W2': 12}}

# Máy hấp thụ hai cấp nước – LiBr: (t °C, ghi chú) theo từng điểm; khóa có hậu tố .b là đoạn thứ hai cùng mã
HAP = {
    'av/AHH': (145, 'Hơi nước quá nhiệt sinh ra từ dung dịch trong HTG'),
    'al/AH': (88, 'Nước ngưng trong ống LTG (≈ 90 °C), giãn nở vào bình ngưng'),
    'av/AH': (85, 'Hơi nước quá nhiệt sinh ra trong LTG'),
    'al/AH.b': (36, 'Nước ngưng bão hòa ra khỏi bình ngưng'),
    'am/AL': (4.4, 'Nước sau ống chữ U – một phần bốc hơi, độ khô x ≈ 0,05'),
    'al/AL': (4.4, 'Nước môi chất bão hòa trong khay bình bay hơi'),
    'avl/AL': (4.4, 'Hơi nước bão hòa khô về bình hấp thụ'),
    'dl/AL': (35, 'Dung dịch loãng ≈ 57 % LiBr'),
    'dl/AH': (35.5, 'Dung dịch loãng ≈ 57 % LiBr – sau bơm'),
    'dl/AH.b': (68, 'Dung dịch loãng ≈ 57 % LiBr – sau LTHX'),
    'dl/AHH': (122, 'Dung dịch loãng ≈ 57 % LiBr – sau HTHX'),
    'dm/AHH': (150, 'Dung dịch trung gian ≈ 60 % LiBr'),
    'dm/AH': (90, 'Dung dịch trung gian ≈ 60 % LiBr – sau HTHX'),
    'dd/AH': (88, 'Dung dịch đặc ≈ 63 % LiBr'),
    'dd/AL': (48, 'Dung dịch đặc ≈ 63 % LiBr – sau LTHX'),
    'cw1/W': (32, 'Nước giải nhiệt cấp từ tháp'),
    'cw2/W': (35.5, 'Nước giải nhiệt sau bình hấp thụ'),
    'cw2/W.b': (37.5, 'Nước giải nhiệt sau bình ngưng, về tháp'),
    'chw1/W': (7, 'Nước lạnh cấp'),
    'chw2/W': (12, 'Nước lạnh hồi'),
}


def fluids(gas):
    return gas.split('/') if '/' in gas else [gas, gas]


def r1(v):
    return round(v, 1)


def levels(sid, gas):
    lv = LEVELS[sid]
    hi, lo = fluids(gas)
    d = {}
    for key, spec in lv.items():
        if spec == 'geo':
            continue
        if spec[0] == 'fixed':
            d[key] = {'u': 'w', 'pg': spec[1]}
        elif spec[0] == 'vac':
            d[key] = {'u': 'vac', 'kpa': round(P('Water', spec[1], 1) * 100, 3), 't': spec[1], 'f': 'H2O'}
        else:
            f = lo if len(spec) > 2 and spec[2] == 1 else hi
            d[key] = {'u': 'r', 'p': round(P(f, spec[0], 0 if spec[1] == 'bub' else 1), 3), 't': spec[0], 'f': f}
    if 'M' in lv:  # áp suất trung gian tối ưu ptg = √(p0·pk)
        f = d['L']['f']
        p = math.sqrt(d['L']['p'] * d['H']['p'])
        d['M'] = {'u': 'r', 'p': round(p, 3), 't': r1(prop('T', 'P', p * 1e5, 'Q', 1, f) - K), 'f': f}
    return d


def states(sid, gas, lv, keys):
    """Trạng thái tại từng điểm: {khóa: {p (bar tuyệt đối) | kpa | pg, t, ts, n}}"""
    out = {}
    if sid == 'hap_thu':
        for k, (t, n) in HAP.items():
            lvk = k.split('/')[1].split('.')[0]
            L = lv[lvk]
            if L['u'] == 'w':
                out[k] = {'pg': L['pg'], 't': t, 'n': n}
            else:
                out[k] = {'kpa': L['kpa'], 't': t, 'n': n}
                if k[0] == 'a':   # môi chất nước: có nhiệt độ bão hòa; dung dịch LiBr sôi ở nhiệt độ cao hơn
                    out[k]['ts'] = L['t']
        return out
    sh = SH.get(sid, 8)

    def tsat(L):
        return L['t']

    def vap_sh(L, t):  # hơi quá nhiệt tại mức L
        return {'p': L['p'], 't': r1(t), 'ts': L['t'], 'n': f'Hơi quá nhiệt – độ quá nhiệt {t - L["t"]:.0f} K'}

    def suction(Lk):
        L = lv[Lk]
        return L, L['t'] + sh

    def discharge(src_k, dst_k):
        Ls, Ld = lv[src_k], lv[dst_k]
        f = Ls['f']
        if src_k == 'M' and sid == 'hai_cap':          # máy nén cao áp hút hơi bão hòa từ bình trung gian
            h1 = prop('H', 'P', Ls['p'] * 1e5, 'Q', 1, f)
            s1 = prop('S', 'P', Ls['p'] * 1e5, 'Q', 1, f)
        else:
            t1 = Ls['t'] + sh
            pd = Ls['p'] * 1e5
            # với môi chất hỗn hợp, nhiệt độ điểm sương ứng với Ls['p']
            h1 = prop('H', 'P', pd, 'T', t1 + K, f)
            s1 = prop('S', 'P', pd, 'T', t1 + K, f)
        pk = Ld['p'] * 1e5
        h2s = prop('H', 'P', pk, 'S', s1, f)
        h2 = h1 + (h2s - h1) / ETA
        return prop('T', 'P', pk, 'H', h2, f) - K, h2

    def liquid(L, t):
        return {'p': L['p'], 't': r1(t), 'ts': L['t'], 'n': f'Lỏng quá lạnh – độ quá lạnh {L["t"] - t:.0f} K' if L['t'] - t >= 0.5 else 'Lỏng bão hòa'}

    def throttle(Lliq, tliq, Llow):
        f = Llow['f']
        h = prop('H', 'P', Lliq['p'] * 1e5, 'T', tliq + K, f)
        pl = Llow['p'] * 1e5
        x = prop('Q', 'P', pl, 'H', h, f)
        t = prop('T', 'P', pl, 'H', h, f) - K
        return {'p': Llow['p'], 't': r1(t), 'ts': Llow['t'], 'x': round(x, 2), 'n': f'Hơi ẩm (lỏng đang sôi) – độ khô x = {x:.2f}'.replace('.', ',')}

    # nhiệt độ lỏng
    def t_hl(Hk):
        return lv[Hk]['t'] - 3

    def t_sc(Hk):
        if sid == 'hai_cap':
            return lv['M']['t'] + 5
        return lv[Hk]['t'] - (12 if sid in ('tu_lanh_sbs',) else 10)

    def liq_src(lowk):
        """mức đẩy và nhiệt độ lỏng cấp cho mức hạ áp lowk"""
        if sid == 'ghep_tang':
            Hk = 'LH' if lowk == 'LL' else 'HH'
            return Hk, t_hl(Hk)
        if sid == 'may_da' and lowk == 'Lr':
            return 'Hr', t_hl('Hr')
        Hk = 'H'
        if sid in ('kho_dc', 'tu_lanh_sbs', 'hai_cap'):
            return Hk, t_sc(Hk)
        return Hk, t_hl(Hk)

    for key in keys:
        mo = key.split('|')[0] if '|' in key else None
        code, lk = key.split('|')[-1].split('/')
        L = lv.get(lk)
        if code in ('cw1', 'cw2', 'chw1', 'chw2'):
            t = WATER_T.get(sid, {}).get(f'{code}/{lk}', 30)
            out[key] = {'pg': L['pg'], 't': t, 'n': {'cw1': 'Nước giải nhiệt cấp', 'cw2': 'Nước giải nhiệt hồi', 'chw1': 'Nước lạnh cấp', 'chw2': 'Nước lạnh hồi'}[code]}
        elif code == 'lv':
            out[key] = vap_sh(L, L['t'] + sh)
        elif code == 'ms':
            out[key] = {'p': L['p'], 't': L['t'], 'ts': L['t'], 'n': 'Hơi bão hòa khô (x = 1)'}
        elif code in ('hg', 'mv'):
            src = HGSRC.get(sid, {}).get(lk, 'L')
            if isinstance(src, dict):
                src = src.get(mo, list(src.values())[0])
            if sid == 'kho_3mn' or sid == 'kho_dc':
                src = 'L'
            t2, _ = discharge(src, lk)
            o = vap_sh(L, t2)
            o['n'] = f'Hơi quá nhiệt sau nén – độ quá nhiệt {t2 - L["t"]:.0f} K'
            out[key] = o
        elif code == 'hgl':  # gas nóng tiết lưu sang phía hạ áp (máy đá – ra đá)
            src = 'Hr'
            t2, h2 = discharge('Lr', src)
            f = L['f']
            t = prop('T', 'P', L['p'] * 1e5, 'H', h2, f) - K
            out[key] = vap_sh(L, t)
            out[key]['n'] = f'Gas nóng qua van điện từ, giảm áp – hơi quá nhiệt {t - L["t"]:.0f} K'
        elif code == 'hl':
            out[key] = liquid(L, t_hl(lk))
        elif code == 'sc':
            out[key] = liquid(L, t_sc(lk))
        elif code == 'oil':
            t2, _ = discharge('L', lk)
            out[key] = {'p': L['p'], 't': r1(t2 - 25), 'ts': L['t'], 'n': 'Dầu bôi trơn tách từ hơi nén, hồi về cácte'}
        elif code == 'lm':
            if sid == 'may_da' and lk == 'Lr':   # ra đá: gas nóng ngưng tụ trong khay
                out[key] = {'p': L['p'], 't': L['t'], 'ts': L['t'], 'x': 0.5, 'n': 'Hơi ẩm – gas nóng đang ngưng tụ, nhả nhiệt làm tan mặt đá'}
            else:
                Hk, tl = liq_src(lk)
                out[key] = throttle(lv[Hk], tl, L)
        elif code == 'mm':
            out[key] = throttle(lv['H'], t_hl('H'), L)
        else:
            raise ValueError(key)
    return out


def all_keys(sid, lv):
    ks = []
    for k, L in lv.items():
        if L['u'] == 'w':
            ks += [c + '/' + k for c in ('cw1', 'cw2', 'chw1', 'chw2')]
        elif L['u'] == 'r':
            spec = LEVELS[sid].get(k)
            if k == 'M':
                ks += ['mv/M', 'ms/M', 'mm/M']
            elif spec[1] == 'dew':
                ks += ['lv/' + k, 'lm/' + k] + (['hgl/' + k] if sid == 'may_da' and k == 'Lr' else [])
            else:
                ks += ['hg/' + k, 'hl/' + k, 'sc/' + k] + (['oil/' + k] if sid == 'kho_dc' else [])
    if sid == 'tu_lanh_sbs':
        ks += ['F|hg/H', 'R|hg/H']
    if sid != 'hai_cap':
        ks = [k for k in ks if not k.startswith('sc/') or sid in ('kho_dc', 'tu_lanh_sbs')]
    return ks


def stage_list(sid, lv):
    st = STAGES.get(sid)
    if st is None:
        if 'H' in lv and 'L' in lv and lv['H']['u'] == 'r':
            st = [('Máy nén', 'L', 'H', None)]
        else:
            return []
    o = []
    for name, a, b, mo in st:
        o.append({'n': name, 'lo': a, 'hi': b, 'm': mo, 'pi': round(lv[b]['p'] / lv[a]['p'], 2)})
    return o


def main():
    out = {}
    for sid, gl in GASES.items():
        so = {'gases': [[g, NAME.get(g, g)] for g in gl], 'd': {}}
        for gas in gl:
            lv = levels(sid, gas)
            st = states(sid, gas, lv, all_keys(sid, lv))
            so['d'][gas] = {'lv': lv, 'st': st, 'stg': stage_list(sid, lv)}
        out[sid] = so
    (HERE / 'data.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
    print('Đã ghi data.json')


if __name__ == '__main__':
    main()
