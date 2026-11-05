import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np
from CoolProp.CoolProp import PropsSI

F = 'R404A'
ETA = 0.70          # hiệu suất chỉ thị
TAU = 0.85          # tỷ lệ thời gian làm đá trong một chu kỳ (còn lại: tách đá)
ETA_SD = 0.85       # hệ số sử dụng lạnh (tổn thất vỏ, làm lạnh khay, tan đá khi xả)
G_DA = 1000.0       # kg/ngày – năng suất thiết kế
CN, R_DONG, CD = 4.19, 334.0, 2.09
TN, TDA = 30.0, -5.0

def fmt(x, d=1):
    if x is None: return '–'
    s = f"{x:.{d}f}"
    if s.startswith('-'):
        s = s[1:]
        if float(s) == 0: return s.replace('.', ',')
        return '−' + s.replace('.', ',')
    return s.replace('.', ',')

def ltx(x, d=2):
    s = fmt(x, d).replace(',', '{,}').replace('−', '-')
    return f"({s})" if x < 0 else s

def diem(P_bar, loai, gt, ten):
    P = P_bar * 1e5
    h = PropsSI('H', loai, gt, 'P', P, F) / 1000
    t = PropsSI('T', 'H', h*1000, 'P', P, F) - 273.15
    s = PropsSI('S', 'H', h*1000, 'P', P, F) / 1000
    v = 1 / PropsSI('D', 'H', h*1000, 'P', P, F)
    try: x = PropsSI('Q', 'H', h*1000, 'P', P, F)
    except Exception: x = -1
    return dict(ten=ten, t=t, P=P_bar, h=h, s=s, v=v, x=x if 0 <= x <= 1 else None)

def chu_trinh(t0, tk, SH, SC):
    P0 = PropsSI('P', 'T', t0+273.15, 'Q', 1, F)/1e5
    Pk = PropsSI('P', 'T', tk+273.15, 'Q', 0, F)/1e5
    p1p = diem(P0, 'Q', 1, "1'"); p2p = diem(Pk, 'Q', 1, "2'"); p3p = diem(Pk, 'Q', 0, "3'")
    p1 = diem(P0, 'T', p1p['t']+SH+273.15, '1') if SH > 0.05 else dict(p1p, ten='1')
    p2s = diem(Pk, 'S', p1['s']*1000, '2s')
    p2 = diem(Pk, 'H', (p1['h'] + (p2s['h']-p1['h'])/ETA)*1000, '2')
    p3 = diem(Pk, 'T', p3p['t']-SC+273.15, '3') if SC > 0.05 else dict(p3p, ten='3')
    p4 = diem(P0, 'H', p3['h']*1000, '4')
    p4p = diem(P0, 'H', p3p['h']*1000, "4'")
    return dict(P0=P0, Pk=Pk, p1=p1, p1p=p1p, p2=p2, p2s=p2s, p2p=p2p, p3=p3, p3p=p3p, p4=p4, p4p=p4p)

def lam(pi):  # hệ số cấp gần đúng
    return max(0.3, 1 - 0.045*(pi**(1/1.05) - 1))

q_da = CN*(TN-0) + R_DONG + CD*(0-TDA)
Q0_tk = G_DA*q_da/(86400*TAU*ETA_SD)

SC_LIST = [
  dict(key='giua', ten='Giữa mẻ làm đá', mo='Chế độ thiết kế', t0=-22, tk=42, SH=6, SC=4, tkk=35, tn=30, ice=0.6),
  dict(key='dau', ten='Đầu mẻ làm đá', mo='Nước còn ấm, tải lớn', t0=-10, tk=45, SH=7, SC=4, tkk=35, tn=30, ice=0.22),
  dict(key='cuoi', ten='Cuối mẻ làm đá', mo='Đá đã dày, sắp tách đá', t0=-28, tk=40, SH=5, SC=4, tkk=35, tn=30, ice=0.95),
]

# dung tích quét lý thuyết định từ chế độ thiết kế
c0 = chu_trinh(-22, 42, 6, 4)
m0 = Q0_tk/(c0['p1']['h']-c0['p4']['h'])
VLT = m0*c0['p1']['v']/lam(c0['Pk']/c0['P0'])   # m3/s

def ket_qua(s):
    c = chu_trinh(s['t0'], s['tk'], s['SH'], s['SC'])
    p1, p2, p3, p4, p1p, p2p, p3p, p2s = (c[k] for k in ['p1','p2','p3','p4','p1p','p2p','p3p','p2s'])
    pi = c['Pk']/c['P0']; lb = lam(pi)
    m = VLT*lb/p1['v']
    q0 = p1['h']-p4['h']; l = p2['h']-p1['h']; qk = p2['h']-p3['h']
    Q0, N, Qk = m*q0, m*l, m*qk
    eps = q0/l; T0, Tk = s['t0']+273.15, s['tk']+273.15
    epc = T0/(Tk-T0)
    Vtt = m*p1['v']*3600
    Gd = Q0*86400*TAU*ETA_SD/q_da
    lmh, lng, lql = m*(p2['h']-p2p['h']), m*(p2p['h']-p3p['h']), m*(p3p['h']-p3['h'])
    # chẩn đoán
    cb = []
    SH, SC, t2 = s['SH'], s['SC'], p2['t']
    if SH < 1: cb.append(('do','SH ≈ 0 K','Nguy cơ lỏng về máy nén: van tiết lưu mở lớn, dàn lạnh thiếu tải.'))
    elif SH < 3: cb.append(('vang','SH nhỏ','Van tiết lưu mở lớn hoặc tải nhỏ.'))
    if SH > 15: cb.append(('vang',f'SH lớn {fmt(SH,0)} K','Thiếu gas, van tiết lưu nghẹt hoặc phin lọc tắc.'))
    if SC < 1: cb.append(('do',f'SC ≈ {fmt(SC,1)} K','Mắt ga có bọt: thiếu gas hoặc dàn ngưng giải nhiệt kém.'))
    elif SC < 2: cb.append(('vang','SC nhỏ','Lượng gas hơi thiếu.'))
    if SC > 12: cb.append(('vang','SC lớn','Thừa gas, lỏng ngập dàn ngưng.'))
    if t2 > 110: cb.append(('do',f't đẩy {fmt(t2,0)} °C','Vượt 110 °C: dầu dễ phân hủy, van đẩy nhanh hỏng.'))
    elif t2 > 100: cb.append(('vang',f't đẩy {fmt(t2,0)} °C','Gần ngưỡng 110 °C, theo dõi giải nhiệt và SH.'))
    if pi > 10: cb.append(('do',f'π = {fmt(pi,1)}','Tỷ số nén quá lớn cho máy nén một cấp.'))
    elif pi > 8: cb.append(('vang',f'π = {fmt(pi,1)}','Tỷ số nén lớn, hệ số cấp và ε giảm mạnh.'))
    dk = s['tk']-s['tkk']
    if dk > 15: cb.append(('vang',f'tk − tkk = {fmt(dk,0)} K','Độ chênh ngưng tụ lớn: dàn ngưng bẩn, quạt yếu, thiếu gió.'))
    # kiểm tra cân bằng
    sai = abs(Q0+N-Qk)/Qk*100
    pts = [p1p,p1,p2s,p2,p2p,p3p,p3,p4,c['p4p']]
    return dict(s=s, c=c, pi=pi, lam=lb, m=m, q0=q0, l=l, qk=qk, Q0=Q0, N=N, Qk=Qk, eps=eps,
                epc=epc, Vtt=Vtt, Gd=Gd, lmh=lmh, lng=lng, lql=lql, cb=cb, sai=sai, pts=pts,
                qv=q0/p1['v'], dq0=p3p['h']-p3['h'])

R = [ket_qua(s) for s in SC_LIST]

# ---------------------- chế độ ra đá (xả gas nóng) ----------------------
N_ME = 60            # số mẻ đá/ngày (chu kỳ 24 phút)
PHI_TAN = 0.03       # phần khối lượng đá tan ở mặt tiếp xúc để viên đá rời khay
M_KHAY, C_KHAY = 30.0, 0.45   # kg, kJ/(kg.K) – khay inox + ống đồng dàn bay hơi
TK1, TK2 = -20.0, 2.0         # nhiệt độ khay đầu và cuối quá trình ra đá, °C
XA = dict(key='xa', ten='Chế độ ra đá', mo='Xả gas nóng tách đá', tev=5, tk=32, SH=3, tkk=35, tn=30, ice=0.95)

def ket_qua_xa(s):
    Pev = PropsSI('P', 'T', s['tev']+273.15, 'Q', 1, F)/1e5
    Pk = PropsSI('P', 'T', s['tk']+273.15, 'Q', 0, F)/1e5
    p1p = diem(Pev, 'Q', 1, "1'")
    p1 = diem(Pev, 'T', p1p['t']+s['SH']+273.15, '1')
    p2s = diem(Pk, 'S', p1['s']*1000, '2s')
    p2 = diem(Pk, 'H', (p1['h'] + (p2s['h']-p1['h'])/ETA)*1000, '2')
    p5 = diem(Pev, 'H', p2['h']*1000, '5')
    pi = Pk/Pev; lb = lam(pi); m = VLT*lb/p1['v']
    l = p2['h']-p1['h']; qxa = p5['h']-p1['h']
    N, Qxa = m*l, m*qxa
    G_me = G_DA/N_ME
    Q_tan = PHI_TAN*G_me*R_DONG
    Q_khay = M_KHAY*C_KHAY*(TK2-TK1)
    Q_ra = Q_tan + Q_khay
    tau_ra = Q_ra/Qxa
    tau_cp = (1-TAU)*86400/N_ME
    cb = []
    if p2['t'] > 110: cb.append(('do', f't đẩy {fmt(p2["t"],0)} °C', 'Vượt 110 °C khi xả gas nóng.'))
    if tau_ra > tau_cp: cb.append(('vang', f'τ ra đá {fmt(tau_ra/60,1)} phút', 'Dài hơn thời gian cho phép, giảm năng suất đá.'))
    sai = abs(Qxa-N)/N*100
    c = dict(P0=Pev, Pk=Pk, p1=p1, p1p=p1p, p2=p2, p2s=p2s, p5=p5)
    return dict(xa=True, s=s, c=c, pi=pi, lam=lb, m=m, l=l, qxa=qxa, N=N, Qxa=Qxa, G_me=G_me, Q_tan=Q_tan,
                Q_khay=Q_khay, Q_ra=Q_ra, tau_ra=tau_ra, tau_cp=tau_cp, cb=cb, sai=sai, pts=[p1p, p1, p2s, p2, p5])

RX = ket_qua_xa(XA)

# ---------------------- SVG sơ đồ ----------------------
def pha(p):
    if p['x'] is not None and 0.02 < p['x'] < 0.98: return 'am'
    return None

def gauge(cx, cy, r, P, ten, tsat):
    steps = [1,2,3,4,6,10,16,25,40,60,100]
    mx = next(v for v in steps if v >= 1.15*P)
    a0, a1 = -225, 45
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r}" class="agvs-gface"/>']
    for i in range(11):
        a = math.radians(a0 + (a1-a0)*i/10)
        r1, r2 = r-4, r-(9 if i % 5 == 0 else 6)
        out.append(f'<line x1="{cx+r1*math.cos(a):.1f}" y1="{cy+r1*math.sin(a):.1f}" x2="{cx+r2*math.cos(a):.1f}" y2="{cy+r2*math.sin(a):.1f}" class="agvs-tick"/>')
    for i in (0,5,10):
        a = math.radians(a0 + (a1-a0)*i/10); rr = r-16
        out.append(f'<text x="{cx+rr*math.cos(a):.1f}" y="{cy+rr*math.sin(a)+3:.1f}" class="agvs-gt" text-anchor="middle">{fmt(mx*i/10,0)}</text>')
    a = math.radians(a0 + (a1-a0)*min(P/mx,1))
    out.append(f'<line x1="{cx}" y1="{cy}" x2="{cx+(r-8)*math.cos(a):.1f}" y2="{cy+(r-8)*math.sin(a):.1f}" class="agvs-needle"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="3" class="agvs-hub"/>')
    out.append(f'<text x="{cx}" y="{cy-r-6}" class="agvs-lbl" text-anchor="middle">{ten}</text>')
    out.append(f'<text x="{cx}" y="{cy+r+15}" class="agvs-gv" text-anchor="middle">{fmt(P,2)} bar</text><text x="{cx}" y="{cy+r+29}" class="agvs-sm" text-anchor="middle">ts {fmt(tsat,1)} °C</text>')
    return ''.join(out)

def tag(x, y, txt, do=True, anchor='start'):
    dot = '●' if do else '○'
    cls = 'agvs-dot' if do else 'agvs-dot0'
    return f'<text x="{x}" y="{y}" class="agvs-tag" text-anchor="{anchor}"><tspan class="{cls}">{dot}</tspan> {txt}</text>'

def nut(x, y, ten, p):
    tip = f"Điểm {ten}: t = {fmt(p['t'])} °C · P = {fmt(p['P'],2)} bar · h = {fmt(p['h'])} kJ/kg"
    return (f'<g class="agvs-node"><title>{tip}</title><circle cx="{x}" cy="{y}" r="11"/>'
            f'<text x="{x}" y="{y+4}" text-anchor="middle">{ten}</text></g>')

def svg_for(r):
    xa = r.get('xa', False)
    s, c = r['s'], r['c']
    p1, p2, p1p = c['p1'], c['p2'], c['p1p']
    m = r['m']
    if xa:
        gv = dict(hv=m*p2['v'], hut=m*p1['v'])
    else:
        p3, p4, p2p, p3p = c['p3'], c['p4'], c['p2p'], c['p3p']
        gv = dict(hv=m*p2['v'], lq=m*p3['v'], am=m*p4['v'], hut=m*p1['v'])
    ref = max(gv.values())
    def dur(k): return 2.0 - 1.6*min(1, (gv[k]/ref)**0.35)
    o = []
    def pipe(d, st, kind, k, extra=''):
        o.append(f'<path d="{d}" class="agvs-halo"/>')
        o.append(f'<path d="{d}" class="agvs-p agvs-{st}{extra}"/>')
        o.append(f'<path d="{d}" class="agvs-f agvs-f{kind}" style="animation-duration:{dur(k):.2f}s"/>')
    def idle(d):
        o.append(f'<path d="{d}" class="agvs-halo"/>')
        o.append(f'<path d="{d}" class="agvs-p agvs-idle"/>')

    # hệ thống nước: máng hứng, bơm, van xả, van cấp nước, kho đá (vẽ trước, dưới ống gas)
    o.append('<path d="M430 587 V410 H820" class="agvs-w"/><path d="M470 582 H452 V600 H443" class="agvs-w"/>')
    if not xa:
        o.append('<path d="M430 587 V410 H820" class="agvs-wf"/>')
        for x in range(480, 821, 34):
            o.append(f'<line x1="{x}" y1="414" x2="{x}" y2="424" class="agvs-drip"/>')
        for x in range(500, 821, 40):
            o.append(f'<line x1="{x}" y1="551" x2="{x}" y2="571" class="agvs-drip agvs-drip2"/>')
    # máng nước
    o.append('<rect x="470" y="572" width="360" height="18" rx="3" class="agvs-tank"/><rect x="472" y="579" width="356" height="9" rx="2" class="agvs-water"/>')
    o.append('<text x="650" y="587" class="agvs-sm" text-anchor="middle">Máng nước tuần hoàn</text>')
    # bơm
    spin = '' if xa else ' agvs-spin'
    o.append(f'<g class="agvs-pump"><title>Bơm nước tuần hoàn – {"dừng" if xa else "chạy"}</title><circle cx="430" cy="600" r="13"/><g class="{spin.strip()}" style="animation-duration:.8s"><path d="M430 591 L433 600 L430 609 L427 600Z"/></g></g>')
    o.append(f'<text x="414" y="597" class="agvs-sm" text-anchor="end">Bơm</text><text x="414" y="610" class="agvs-sm" text-anchor="end">{"dừng" if xa else "chạy"}</text>')
    # van xả nước (xả nước cặn khi ra đá)
    o.append('<path d="M430 613 V676 H376" class="agvs-w"/>')
    if xa: o.append('<path d="M430 613 V676 H376" class="agvs-wf"/>')
    o.append(f'<g class="agvs-sv{" agvs-svon" if xa else ""}"><title>Van điện từ xả nước – {"MỞ" if xa else "đóng"}</title><rect x="393" y="667" width="22" height="18" rx="3"/><text x="404" y="680" text-anchor="middle">SV</text></g>')
    o.append(f'<text x="404" y="700" class="agvs-sm" text-anchor="middle">Van xả nước{" – mở" if xa else ""}</text>')
    o.append('<path d="M382 670 L374 676 L382 682" class="agvs-air"/>')
    # van cấp nước
    o.append('<path d="M900 581 H830" class="agvs-w"/>')
    if xa: o.append('<path d="M900 581 H830" class="agvs-wf" style="animation-direction:reverse"/>')
    o.append(f'<g class="agvs-sv{" agvs-svon" if xa else ""}"><title>Van điện từ cấp nước – {"MỞ" if xa else "đóng"}</title><rect x="855" y="572" width="22" height="18" rx="3"/><text x="866" y="585" text-anchor="middle">SV</text></g>')
    o.append(f'<text x="866" y="551" class="agvs-sm" text-anchor="middle">Van cấp</text><text x="866" y="564" class="agvs-sm" text-anchor="middle">nước{" – mở" if xa else ""}</text>')
    o.append(tag(898, 604, f"Nước cấp {fmt(s['tn'],0)} °C", False, 'end'))
    # kho đá
    o.append('<rect x="480" y="608" width="350" height="64" rx="4" class="agvs-bin"/>')
    o.append('<text x="496" y="626" class="agvs-lbl" style="font-size:12px">KHO CHỨA ĐÁ</text>')
    import random
    rnd = random.Random(7)
    for k in range(26):
        bx = 520 + (k % 13)*22 + rnd.uniform(-4, 4); by = 652 + (k // 13)*-12 + rnd.uniform(-2, 2)
        o.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="14" height="12" rx="2.5" class="agvs-ice" transform="rotate({rnd.uniform(-20,20):.0f} {bx+7:.1f} {by+6:.1f})"/>')
    o.append('<g class="agvs-sens"><title>Cảm biến đầy kho đá – dừng máy khi đá chạm cảm biến</title><circle cx="812" cy="622" r="6"/></g>')
    o.append('<text x="802" y="626" class="agvs-sm" text-anchor="end">Cảm biến đầy kho</text>')

    # ống đẩy + đường gas nóng
    pipe('M200 416 V300', 'hv', 'v', 'hv')
    if xa:
        idle('M200 300 V140 H380')
        pipe('M200 300 H880 V500 H840', 'hv', 'v', 'hv')
        o.append('<g class="agvs-sv agvs-svon"><rect x="548" y="288" width="24" height="24" rx="3"/><text x="560" y="304" text-anchor="middle">SV</text></g>')
        o.append('<text x="560" y="328" class="agvs-sm agvs-on" text-anchor="middle">Van điện từ gas nóng – ĐANG MỞ (ra đá)</text>')
    else:
        pipe('M200 300 V140 H380', 'hv', 'v', 'hv')
        o.append('<path d="M200 300 H880 V500" class="agvs-hg"/>')
        o.append('<g class="agvs-sv"><rect x="548" y="288" width="24" height="24" rx="3"/><text x="560" y="304" text-anchor="middle">SV</text></g>')
        o.append('<text x="560" y="328" class="agvs-sm" text-anchor="middle">Van điện từ gas nóng (ra đá) – đang đóng</text>')
    o.append('<circle cx="200" cy="300" r="4" class="agvs-tee"/><circle cx="880" cy="500" r="4" class="agvs-tee"/>')
    o.append('<path d="M200 198 H214 M200 222 H214" class="agvs-gl"/>')
    o.append('<g class="agvs-ps"><title>Rơ-le áp suất cao HP – ngắt máy nén khi Pk vượt ngưỡng (ví dụ 28 bar)</title><rect x="214" y="189" width="28" height="18" rx="3"/><text x="228" y="202" text-anchor="middle">HP</text></g>')
    o.append(f'<g class="agvs-ps"><title>Rơ-le áp suất điều khiển quạt dàn ngưng – {"quạt dừng khi ra đá" if xa else "đóng/cắt quạt để giữ Pk"}</title><rect x="214" y="213" width="28" height="18" rx="3"/><text x="228" y="226" text-anchor="middle">FC</text></g>')

    # dàn ngưng
    x0, x1 = 380, 820; W = x1-x0
    o.append(f'<rect x="{x0}" y="95" width="{W}" height="80" rx="4" class="agvs-hx"/>')
    n = 22
    if xa:
        for i in range(n):
            x = x0 + 10 + (W-20)*i/(n-1)
            o.append(f'<line x1="{x:.1f}" y1="102" x2="{x:.1f}" y2="168" class="agvs-tube agvs-idle"/>')
        o.append(f'<text x="{(x0+x1)/2:.0f}" y="191" class="agvs-zl" text-anchor="middle">Không có dòng – quạt dừng, gas đi tắt qua van gas nóng</text>')
    else:
        fr = [r['lmh'], r['lng'], r['lql']]; tot = sum(fr)
        b1 = x0 + W*fr[0]/tot; b2 = b1 + W*fr[1]/tot
        for i in range(n):
            x = x0 + 10 + (W-20)*i/(n-1)
            st = 'hv' if x < b1 else ('ng' if x < b2 else 'lq')
            o.append(f'<line x1="{x:.1f}" y1="102" x2="{x:.1f}" y2="168" class="agvs-tube agvs-{st}"/>')
        for b in (b1, b2):
            o.append(f'<line x1="{b:.1f}" y1="97" x2="{b:.1f}" y2="173" class="agvs-bd"/>')
        o.append(f'<text x="{(x0+b1)/2:.0f}" y="191" class="agvs-zl" text-anchor="middle">Làm mát hơi</text>')
        o.append(f'<text x="{(b1+b2)/2:.0f}" y="191" class="agvs-zl" text-anchor="middle">Ngưng tụ</text>')
        o.append(f'<text x="{(b2+x1)/2:.0f}" y="191" class="agvs-zl" text-anchor="middle">Quá lạnh</text>' if (x1-b2) > 50 else
                 f'<text x="{x1+4}" y="191" class="agvs-zl">QL</text>')
    o.append('<text x="380" y="86" class="agvs-lbl">DÀN NGƯNG TỤ GIẢI NHIỆT GIÓ</text>')
    for fx in (700, 800):
        o.append(f'<g class="agvs-fan"><circle cx="{fx}" cy="52" r="30" class="agvs-fanh"/><g class="{spin.strip()}" style="animation-duration:.6s"><circle cx="{fx}" cy="52" r="28" fill="none" stroke="none"/>'
                 + ''.join(f'<ellipse cx="{fx}" cy="{52-14}" rx="6" ry="13" transform="rotate({a} {fx} 52)"/>' for a in (0,120,240))
                 + f'</g><circle cx="{fx}" cy="52" r="4" class="agvs-hub"/></g>')
        if not xa: o.append(f'<path d="M{fx-12} 16 L{fx} 6 L{fx+12} 16" class="agvs-air"/>')
    if xa:
        o.append('<text x="842" y="56" class="agvs-sm">Quạt dừng</text>')
    else:
        o.append(tag(372, 160, f"Gió vào {fmt(s['tkk'],0)} °C", False, 'end'))
        tra = s['tkk'] + r['Qk']/(1.2*1.005*1.0)  # lưu lượng gió giả thiết 1,0 m3/s
        o.append(tag(842, 30, f"Gió ra {fmt(tra,1)} °C", False))

    # đường lỏng
    if xa:
        idle('M820 140 H930 V215'); idle('M930 325 V345 H1050 V455')
    else:
        pipe('M820 140 H930 V215', 'lq', 'l', 'lq'); pipe('M930 325 V345 H1050 V455', 'lq', 'l', 'lq')
    o.append('<rect x="905" y="215" width="50" height="110" rx="20" class="agvs-rcv"/>'
             '<rect x="908" y="262" width="44" height="60" rx="16" class="agvs-lq agvs-lqfill"/>')
    o.append('<text x="964" y="255" class="agvs-sm">Bình chứa</text><text x="964" y="269" class="agvs-sm">cao áp</text>')
    o.append('<rect x="1041" y="352" width="18" height="22" rx="4" class="agvs-comp2"/>')
    o.append('<text x="1068" y="367" class="agvs-sm">Phin lọc sấy</text>')
    o.append(f'<g class="agvs-sv{" agvs-svok" if not xa else ""}"><title>Van điện từ đường lỏng – {"đóng khi ra đá" if xa else "mở khi làm đá"}</title><rect x="1039" y="386" width="22" height="20" rx="3"/><text x="1050" y="400" text-anchor="middle">SV</text></g>')
    o.append(f'<text x="1068" y="400" class="agvs-sm{"" if not xa else " agvs-on"}">{"Van ĐT lỏng – ĐÓNG" if xa else "Van ĐT đường lỏng"}</text>')
    bub = (not xa) and s['SC'] < 1
    o.append(f'<circle cx="1050" cy="428" r="9" class="agvs-sg"/>')
    if bub:
        o.append('<g class="agvs-bub"><circle cx="1047" cy="431" r="2.2"/><circle cx="1053" cy="424" r="1.8"/><circle cx="1051" cy="433" r="1.4"/></g>')
    o.append(f'<text x="1068" y="432" class="agvs-sm">Mắt ga{" – có bọt" if bub else ""}</text>')
    if not xa: o.append(tag(1068, 453, f"T lỏng {fmt(p3['t'],1)} °C"))
    o.append('<g class="agvs-txv"><path d="M1038 458 L1062 482 L1062 458 L1038 482Z"/><path d="M1042 458 Q1050 446 1058 458" /></g>')
    o.append('<text x="1068" y="474" class="agvs-sm">Van tiết lưu nhiệt</text>')
    if xa:
        o.append('<text x="1068" y="488" class="agvs-sm">(không cấp lỏng)</text>')
        idle('M1050 484 V500 H884')
    else:
        pipe('M1050 484 V500 H840', 'am', 'w', 'am')
    o.append('<path d="M1038 450 H990 V372 H400 V492" class="agvs-cap"/>')

    # dàn bay hơi – khay đá
    ex0, ex1, ey0, ey1 = 460, 840, 425, 548
    o.append(f'<rect x="{ex0}" y="{ey0}" width="{ex1-ex0}" height="{ey1-ey0}" rx="4" class="agvs-hx"/>')
    n = 20
    if xa:
        bb = None
        for i in range(n):
            x = ex0 + 10 + (ex1-ex0-20)*i/(n-1)
            o.append(f'<line x1="{x:.1f}" y1="432" x2="{x:.1f}" y2="541" class="agvs-tube agvs-hv"/>')
    else:
        ffs = (p1p['h']-p4['h'])/(p1['h']-p4['h'])
        bb = ex1 - (ex1-ex0)*ffs
        for i in range(n):
            x = ex0 + 10 + (ex1-ex0-20)*i/(n-1)
            st = 'am' if x > bb else 'hut'
            o.append(f'<line x1="{x:.1f}" y1="432" x2="{x:.1f}" y2="541" class="agvs-tube agvs-{st}"/>')
    cols, rows = 9, 3
    cw, ch = (ex1-ex0-20)/cols, (ey1-ey0-16)/rows
    sz = s['ice']
    for i in range(cols):
        for j in range(rows):
            cx = ex0+10+cw*(i+.5); cy = ey0+8+ch*(j+.5)
            w = cw*0.78*sz + 4; h = ch*0.78*sz + 4
            if xa:
                dl = ((i*7 + j*3) % 11)*0.28
                dy = 640 - cy
                o.append(f'<rect x="{cx-w/2:.1f}" y="{cy-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="3" class="agvs-ice agvs-fall" style="--dy:{dy:.0f}px;animation-delay:-{dl:.2f}s"/>')
            else:
                o.append(f'<rect x="{cx-w/2:.1f}" y="{cy-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="3" class="agvs-ice"/>')
    if xa:
        o.append(f'<text x="{(ex0+ex1)/2:.0f}" y="564" class="agvs-zl" text-anchor="middle">Gas nóng làm ấm khay, đá rời khay, đẩy mở rèm đá, rơi vào kho</text>')
        o.append(f'<text x="840" y="398" class="agvs-sm" text-anchor="end">ts dàn = {fmt(s["tev"],0)} °C</text>')
    else:
        o.append(f'<line x1="{bb:.1f}" y1="427" x2="{bb:.1f}" y2="546" class="agvs-bd"/>')
        o.append(f'<text x="{(bb+ex1)/2:.0f}" y="564" class="agvs-zl" text-anchor="middle">Sôi (hơi ẩm)</text>')
        o.append(f'<text x="{(ex0+bb)/2:.0f}" y="564" class="agvs-zl" text-anchor="middle">Quá nhiệt</text>' if bb-ex0 > 55 else '')
        o.append(f'<text x="840" y="398" class="agvs-sm" text-anchor="end">t0 = {fmt(s["t0"],0)} °C</text>')
    o.append('<text x="460" y="398" class="agvs-lbl">DÀN BAY HƠI – KHAY LÀM ĐÁ</text>')
    pon = s.get('key') == 'cuoi'
    o.append(f'<g class="agvs-probe{" agvs-probeon" if pon else ""}"><title>Đầu dò độ dày đá – {"đá chạm đầu dò: báo chuyển sang ra đá" if pon else "chưa chạm đá"}</title><rect x="826" y="432" width="9" height="20" rx="2"/></g>')

    # ống hút
    wet = s['SH'] < 1
    pipe('M460 500 H330 V470 H264', 'am' if wet else 'hut', 'w' if wet else 'v', 'hut', ' agvs-blink' if wet else '')
    o.append('<g><title>Bầu cảm biến van tiết lưu nhiệt – đặt ở đầu ra dàn bay hơi</title><rect x="392" y="492" width="16" height="16" rx="3" class="agvs-bulb"/></g>')
    o.append('<g class="agvs-acc"><title>Bình tách lỏng – giữ lại lỏng, nhất là khi ra đá gas nóng ngưng tụ trên khay lạnh</title><rect x="285" y="444" width="28" height="52" rx="12"/></g>')
    o.append('<text x="299" y="436" class="agvs-sm" text-anchor="middle">Bình tách lỏng</text>')
    o.append(tag(340, 528, f"T hút {fmt(p1['t'],1)} °C"))
    o.append('<path d="M330 500 V566 M268 557 H330" class="agvs-gl"/>')
    o.append('<g class="agvs-ps"><title>Rơ-le áp suất thấp LP – ngắt máy nén khi P0 quá thấp (thiếu gas, tắc lỏng)</title><rect x="240" y="548" width="28" height="18" rx="3"/><text x="254" y="561" text-anchor="middle">LP</text></g>')
    o.append(gauge(330, 600, 34, c['P0'], 'ÁP THẤP', s['tev'] if xa else s['t0']))
    o.append('<path d="M200 250 H134" class="agvs-gl"/>')
    o.append(gauge(100, 250, 34, c['Pk'], 'ÁP CAO', s['tk']))
    o.append(tag(212, 366, f"T đẩy {fmt(p2['t'],1)} °C"))

    # máy nén bán kín (nhìn ngang): nắp xi lanh + cacte bên trái, động cơ làm mát bằng hơi hút bên phải
    hot = p2['t'] > 110 or wet
    o.append('<g class="agvs-semi"><title>Máy nén piston bán kín – động cơ làm mát bằng hơi hút, nắp xi lanh tháo được</title>')
    o.append('<rect x="124" y="516" width="146" height="7" rx="2" class="agvs-base"/>')
    o.append('<rect x="134" y="510" width="14" height="8" class="agvs-base"/><rect x="246" y="510" width="14" height="8" class="agvs-base"/>')
    # cacte
    o.append('<rect x="130" y="456" width="84" height="56" rx="7" class="agvs-comp"/>')
    o.append('<circle cx="150" cy="496" r="7" class="agvs-oil"/><line x1="143" y1="497" x2="157" y2="497" class="agvs-oill"/>')
    o.append('<text x="150" y="477" class="agvs-sm" text-anchor="middle" style="font-size:9px">dầu</text>')
    # hai nắp xi lanh có cánh tản nhiệt
    for hx in (140, 178):
        o.append(f'<rect x="{hx}" y="430" width="32" height="28" rx="3" class="agvs-comp"/>')
        for k in range(4):
            o.append(f'<line x1="{hx-3}" y1="{435+k*6}" x2="{hx+35}" y2="{435+k*6}" class="agvs-fin"/>')
    # van chặn đẩy trên nắp
    o.append('<rect x="192" y="416" width="16" height="14" rx="2" class="agvs-svc"/>')
    # thân động cơ có gân
    o.append('<rect x="212" y="444" width="44" height="68" rx="9" class="agvs-comp"/>')
    for k in range(5):
        o.append(f'<line x1="{218+k*8}" y1="448" x2="{218+k*8}" y2="508" class="agvs-fin"/>')
    o.append('<rect x="218" y="428" width="30" height="16" rx="2" class="agvs-tbox"/><text x="233" y="440" text-anchor="middle" class="agvs-sm" style="font-size:8px">3P</text>')
    # van chặn hút ở đầu động cơ
    o.append('<rect x="254" y="461" width="10" height="18" rx="2" class="agvs-svc"/>')
    # cửa sổ rô-to: quay khi máy chạy
    o.append('<circle cx="234" cy="484" r="13" class="agvs-win"/>'
             '<g class="agvs-spin" style="animation-duration:.9s"><circle cx="234" cy="484" r="11" fill="none" stroke="none"/><g class="agvs-rotor">'
             + ''.join(f'<path d="M234 484 L234 473 A11 11 0 0 1 243.5 478.5 Z" transform="rotate({a} 234 484)"/>' for a in (0,120,240))
             + '</g></g><circle cx="234" cy="484" r="2.5" class="agvs-hub"/>')
    o.append('</g>')
    if hot: o.append('<rect x="118" y="410" width="158" height="118" rx="10" class="agvs-alarm"/>')
    o.append('<text x="186" y="540" class="agvs-lbl" text-anchor="middle" style="font-size:12.5px">MÁY NÉN BÁN KÍN</text>')

    # điểm nút
    o.append(nut(200, 404, '2', p2)); o.append(nut(274, 470, '1', p1))
    if xa:
        o.append(nut(862, 500, '5', c['p5']))
    else:
        o.append(nut(b1, 140, "2'", p2p)); o.append(nut(b2, 140, "3'", p3p))
        o.append(nut(872, 140, '3', p3)); o.append(nut(990, 500, '4', p4)); o.append(nut(bb, 500, "1'", p1p))

    # bảng chỉ số
    nw = len(r['cb']); ok = nw == 0
    o.append('<rect x="902" y="518" width="288" height="164" rx="6" class="agvs-panel"/>')
    if xa:
        o.append(f'<circle cx="922" cy="544" r="8" class="{"agvs-lxa" if ok else "agvs-lwarn"}"/>')
        o.append(f'<text x="938" y="549" class="agvs-st">{"ĐANG RA ĐÁ" if ok else f"CẢNH BÁO ({nw})"}</text>')
        kv = [('Q xả', f"{fmt(r['Qxa'],2)} kW"), ('N', f"{fmt(r['N'],2)} kW"), ('m', f"{fmt(r['m'],3)} kg/s"),
              ('π', fmt(r['pi'],2)), ('SH', f"{fmt(s['SH'],1)} K"), ('t5', f"{fmt(c['p5']['t'],1)} °C"),
              ('τ ra', f"{fmt(r['tau_ra']/60,1)} ph"), ('τ cp', f"{fmt(r['tau_cp']/60,1)} ph")]
    else:
        o.append(f'<circle cx="922" cy="544" r="8" class="{"agvs-lok" if ok else "agvs-lwarn"}"/>')
        o.append(f'<text x="938" y="549" class="agvs-st">{"VẬN HÀNH BÌNH THƯỜNG" if ok else f"CẢNH BÁO ({nw})"}</text>')
        kv = [('Q0', f"{fmt(r['Q0'],2)} kW"), ('N', f"{fmt(r['N'],2)} kW"), ('Qk', f"{fmt(r['Qk'],2)} kW"),
              ('ε', fmt(r['eps'],2)), ('SH', f"{fmt(s['SH'],1)} K"), ('SC', f"{fmt(s['SC'],1)} K"),
              ('π', fmt(r['pi'],2)), ('Đá', f"{fmt(r['Gd'],0)} kg/ng")]
    for i, (k, v) in enumerate(kv):
        cx = 914 + (i % 2)*140; cy = 574 + (i//2)*22
        o.append(f'<text x="{cx}" y="{cy}" class="agvs-pk">{k}</text><text x="{cx+128}" y="{cy}" class="agvs-pv" text-anchor="end">{v}</text>')
    if ok:
        msg = 'Hút gas nóng: bơm nước và quạt dàn ngưng dừng.' if xa else 'Mọi chỉ số trong ngưỡng giảng dạy.'
        o.append(f'<text x="914" y="664" class="agvs-sm">{msg}</text>')
    else:
        tt = [w[1] for w in r['cb']]
        for k, ln in enumerate([' · '.join(tt[:2]), ' · '.join(tt[2:4])]):
            if ln: o.append(f'<text x="914" y="{662+k*16}" class="agvs-pw">⚠ {ln}</text>')

    # chú giải
    lg = [('hv','Hơi cao áp / gas nóng'),('ng','Đang ngưng tụ'),('lq','Lỏng cao áp'),('am','Hơi ẩm – đang sôi'),('hut','Hơi hút'),('w','Nước'),('idle','Không có dòng')]
    x = 20
    for k, t in lg:
        o.append(f'<line x1="{x}" y1="714" x2="{x+22}" y2="714" class="agvs-p agvs-{k}" style="stroke-width:6"/>' if k != 'w'
                 else f'<line x1="{x}" y1="714" x2="{x+22}" y2="714" class="agvs-w"/>')
        o.append(f'<text x="{x+28}" y="718" class="agvs-sm">{t}</text>')
        x += 28 + len(t)*6.3 + 14
    o.append(f'<text x="{x+4}" y="718" class="agvs-sm"><tspan class="agvs-dot">●</tspan> số đo  <tspan class="agvs-dot0">○</tspan> tính</text>')
    return '<svg class="agvs" viewBox="0 0 1200 726" role="img" aria-label="Sơ đồ máy đá viên">' + ''.join(o) + '</svg>'

# ---------------------- công thức ----------------------
def formulas(r):
    c, s = r['c'], r['s']
    h = {k: c[k]['h'] for k in ['p1','p2','p3','p4','p1p','p2p','p3p','p2s']}
    m = r['m']
    L = []
    L.append(('Năng suất lạnh riêng', r'q_0 = h_1 - h_4', rf"= {ltx(h['p1'],1)} - {ltx(h['p4'],1)}", rf"\mathbf{{{ltx(r['q0'],1)}}}\ \text{{kJ/kg}}"))
    L.append(('Công nén riêng', r'l = h_2 - h_1', rf"= {ltx(h['p2'],1)} - {ltx(h['p1'],1)}", rf"\mathbf{{{ltx(r['l'],1)}}}\ \text{{kJ/kg}}"))
    L.append(('Nhiệt thải riêng', r'q_k = h_2 - h_3', rf"= {ltx(h['p2'],1)} - {ltx(h['p3'],1)}", rf"\mathbf{{{ltx(r['qk'],1)}}}\ \text{{kJ/kg}}"))
    L.append(('Hệ số cấp (giả thiết)', r'\lambda = 1 - 0{,}045\left(\pi^{1/1{,}05} - 1\right),\ \pi = \dfrac{P_k}{P_0}',
              rf"\pi = \dfrac{{{ltx(c['Pk'],2)}}}{{{ltx(c['P0'],2)}}} = {ltx(r['pi'],2)}", rf"\lambda = \mathbf{{{ltx(r['lam'],3)}}}"))
    L.append(('Lưu lượng môi chất', r'm = \dfrac{\lambda \cdot V_{lt}}{v_1}', rf"= \dfrac{{{ltx(r['lam'],3)} \cdot {ltx(VLT*1000,3)}\cdot 10^{{-3}}}}{{{ltx(c['p1']['v'],4)}}}", rf"\mathbf{{{ltx(m,4)}}}\ \text{{kg/s}}"))
    L.append(('Năng suất lạnh', r'Q_0 = m \cdot q_0', rf"= {ltx(m,4)} \cdot {ltx(r['q0'],1)}", rf"\mathbf{{{ltx(r['Q0'],2)}}}\ \text{{kW}}"))
    L.append(('Công suất nén', r'N = m \cdot l', rf"= {ltx(m,4)} \cdot {ltx(r['l'],1)}", rf"\mathbf{{{ltx(r['N'],2)}}}\ \text{{kW}}"))
    L.append(('Nhiệt thải dàn ngưng', r'Q_k = m \cdot q_k', rf"= {ltx(m,4)} \cdot {ltx(r['qk'],1)}", rf"\mathbf{{{ltx(r['Qk'],2)}}}\ \text{{kW}}"))
    L.append(('Hệ số lạnh', r'\varepsilon = \dfrac{q_0}{l}', rf"= \dfrac{{{ltx(r['q0'],1)}}}{{{ltx(r['l'],1)}}}", rf"\mathbf{{{ltx(r['eps'],2)}}}"))
    L.append(('Hệ số lạnh Carnot', r'\varepsilon_c = \dfrac{T_0}{T_k - T_0}', rf"= \dfrac{{{ltx(s['t0']+273.15,2)}}}{{{ltx(s['tk']+273.15,2)} - {ltx(s['t0']+273.15,2)}}}",
              rf"\mathbf{{{ltx(r['epc'],2)}}};\ \ \varepsilon/\varepsilon_c = {ltx(r['eps']/r['epc']*100,1)}\,\%"))
    L.append(('Thể tích hút thực', r'V_{tt} = m \cdot v_1 \cdot 3600', rf"= {ltx(m,4)} \cdot {ltx(c['p1']['v'],4)} \cdot 3600", rf"\mathbf{{{ltx(r['Vtt'],2)}}}\ \text{{m}}^3\text{{/h}}"))
    L.append(('Năng suất đá quy đổi', r'G_{đ} = \dfrac{Q_0 \cdot 86400 \cdot \tau \cdot \eta}{q_{đá}}', rf"= \dfrac{{{ltx(r['Q0'],2)} \cdot 86400 \cdot 0{{,}}85 \cdot 0{{,}}85}}{{{ltx(q_da,1)}}}", rf"\mathbf{{{ltx(r['Gd'],0)}}}\ \text{{kg/ngày}}"))
    ok = r['sai'] <= 0.5
    L.append(('Kiểm tra cân bằng', r'Q_0 + N = Q_k', rf"{ltx(r['Q0'],2)} + {ltx(r['N'],2)} = {ltx(r['Q0']+r['N'],2)}", rf"Q_k = {ltx(r['Qk'],2)}\ \ (\text{{sai số }} {ltx(r['sai'],2)}\,\%)", ok))
    return L

def formulas_xa(r):
    c, s = r['c'], r['s']
    h1, h2, h5 = c['p1']['h'], c['p2']['h'], c['p5']['h']
    m = r['m']
    L = []
    L.append(('Tỷ số nén – hệ số cấp', r'\pi = \dfrac{P_k}{P_{d}},\ \ \lambda = 1 - 0{,}045\left(\pi^{1/1{,}05} - 1\right)',
              rf"\pi = \dfrac{{{ltx(c['Pk'],2)}}}{{{ltx(c['P0'],2)}}} = {ltx(r['pi'],2)}", rf"\lambda = \mathbf{{{ltx(r['lam'],3)}}}"))
    L.append(('Lưu lượng môi chất', r'm = \dfrac{\lambda \cdot V_{lt}}{v_1}', rf"= \dfrac{{{ltx(r['lam'],3)} \cdot {ltx(VLT*1000,3)}\cdot 10^{{-3}}}}{{{ltx(c['p1']['v'],4)}}}", rf"\mathbf{{{ltx(m,4)}}}\ \text{{kg/s}}"))
    L.append(('Công nén riêng', r'l = h_2 - h_1', rf"= {ltx(h2,1)} - {ltx(h1,1)}", rf"\mathbf{{{ltx(r['l'],1)}}}\ \text{{kJ/kg}}"))
    L.append(('Tiết lưu qua van gas nóng', r'h_5 = h_2', rf"t_5 = {ltx(c['p5']['t'],1)}\ ^\circ\text{{C}}", rf"\mathbf{{{ltx(h5,1)}}}\ \text{{kJ/kg}}"))
    L.append(('Nhiệt xả riêng cho khay', r'q_{x} = h_5 - h_1', rf"= {ltx(h5,1)} - {ltx(h1,1)}", rf"\mathbf{{{ltx(r['qxa'],1)}}}\ \text{{kJ/kg}}"))
    L.append(('Công suất nén', r'N = m \cdot l', rf"= {ltx(m,4)} \cdot {ltx(r['l'],1)}", rf"\mathbf{{{ltx(r['N'],2)}}}\ \text{{kW}}"))
    L.append(('Nhiệt xả cấp cho khay đá', r'Q_{x} = m \cdot q_{x}', rf"= {ltx(m,4)} \cdot {ltx(r['qxa'],1)}", rf"\mathbf{{{ltx(r['Qxa'],2)}}}\ \text{{kW}}"))
    L.append(('Khối lượng đá một mẻ', r'G_{m} = \dfrac{G}{n_{m}}', rf"= \dfrac{{1000}}{{{N_ME}}}", rf"\mathbf{{{ltx(r['G_me'],1)}}}\ \text{{kg}}"))
    L.append(('Nhiệt làm tan mặt tiếp xúc', r'Q_{tan} = \varphi \cdot G_{m} \cdot r', rf"= 0{{,}}03 \cdot {ltx(r['G_me'],1)} \cdot 334", rf"\mathbf{{{ltx(r['Q_tan'],1)}}}\ \text{{kJ}}"))
    L.append(('Nhiệt làm ấm khay', r'Q_{kh} = m_{kh} c_{kh} (t_{k2} - t_{k1})', rf"= 30 \cdot 0{{,}}45 \cdot (2 - (-20))", rf"\mathbf{{{ltx(r['Q_khay'],1)}}}\ \text{{kJ}}"))
    L.append(('Thời gian ra đá', r'\tau_{ra} = \dfrac{Q_{tan} + Q_{kh}}{Q_{x}}', rf"= \dfrac{{{ltx(r['Q_tan'],1)} + {ltx(r['Q_khay'],1)}}}{{{ltx(r['Qxa'],2)}}}",
              rf"\mathbf{{{ltx(r['tau_ra'],0)}}}\ \text{{s}} = {ltx(r['tau_ra']/60,1)}\ \text{{phút}}"))
    L.append(('Thời gian cho phép', r'\tau_{cp} = \dfrac{(1 - \tau) \cdot 86400}{n_{m}}', rf"= \dfrac{{0{{,}}15 \cdot 86400}}{{{N_ME}}}", rf"\mathbf{{{ltx(r['tau_cp'],0)}}}\ \text{{s}} = {ltx(r['tau_cp']/60,1)}\ \text{{phút}}"))
    ok = r['sai'] <= 0.5
    L.append(('Kiểm tra cân bằng', r'Q_{x} = N', rf"{ltx(r['Qxa'],2)} \approx {ltx(r['N'],2)}", rf"Q_k = 0\ \ (\text{{sai số }} {ltx(r['sai'],2)}\,\%)", ok))
    return L

LOAD = [
  ('Nhiệt lấy đi để làm 1 kg đá', r'q_{đá} = C_n (t_n - 0) + r + C_{đ}(0 - t_{đ})',
   rf"= 4{{,}}19 \cdot 30 + 334 + 2{{,}}09 \cdot 5", rf"\mathbf{{{ltx(q_da,1)}}}\ \text{{kJ/kg}}"),
  ('Năng suất lạnh yêu cầu', r'Q_0 = \dfrac{G \cdot q_{đá}}{86400 \cdot \tau \cdot \eta}',
   rf"= \dfrac{{1000 \cdot {ltx(q_da,1)}}}{{86400 \cdot 0{{,}}85 \cdot 0{{,}}85}}", rf"\mathbf{{{ltx(Q0_tk,2)}}}\ \text{{kW}}"),
  ('Dung tích quét lý thuyết (chọn từ chế độ thiết kế)', r'V_{lt} = \dfrac{m \cdot v_1}{\lambda}',
   rf"= \dfrac{{{ltx(m0,4)} \cdot {ltx(c0['p1']['v'],4)}}}{{{ltx(lam(c0['Pk']/c0['P0']),3)}}}", rf"\mathbf{{{ltx(VLT*3600,2)}}}\ \text{{m}}^3\text{{/h}}"),
]

# ---------------------- dữ liệu đồ thị ----------------------
def vom(n=160):
    Tc, Tmin = PropsSI('Tcrit', F), 273.15-60
    hl, hv, P = [], [], []
    for T in np.sort(Tc - np.logspace(np.log10(0.3), np.log10(Tc - Tmin), n)):
        try:
            a = PropsSI('H','T',T,'Q',0,F)/1000; b = PropsSI('H','T',T,'Q',1,F)/1000
            p = PropsSI('P','T',T,'Q',0,F)/1e5
            hl.append(round(a,2)); hv.append(round(b,2)); P.append(round(p,4))
        except Exception: pass
    hc = PropsSI('H','T',Tc,'P',PropsSI('Pcrit',F)+1,F)/1000; pc = PropsSI('Pcrit',F)/1e5
    hl.append(round(hc,2)); hv.append(round(hc,2)); P.append(round(pc,4))
    return dict(hl=hl, hv=hv, P=P)

def sweep():
    out = dict(t0=[], Q0=[], eps=[], pi=[], tk=[], Q0k=[], epsk=[])
    for t0 in np.arange(-34, -5.9, 1.0):
        k = ket_qua(dict(t0=t0, tk=42, SH=6, SC=4, tkk=35, tn=30, ice=.5))
        out['t0'].append(float(t0)); out['Q0'].append(round(k['Q0'],3)); out['eps'].append(round(k['eps'],3)); out['pi'].append(round(k['pi'],2))
    for tk in np.arange(32, 58.1, 1.0):
        k = ket_qua(dict(t0=-22, tk=tk, SH=6, SC=4, tkk=35, tn=30, ice=.5))
        out['tk'].append(float(tk)); out['Q0k'].append(round(k['Q0'],3)); out['epsk'].append(round(k['eps'],3))
    return out

VITRI = {"1'":'Hơi bão hòa khô ra dàn bay hơi', '1':'Hút máy nén (sau quá nhiệt)', '2s':'Cuối nén đoạn nhiệt (lý thuyết)',
         '2':'Đầu đẩy máy nén', "2'":'Hơi bão hòa trong dàn ngưng', "3'":'Lỏng bão hòa trong dàn ngưng',
         '3':'Lỏng trước van tiết lưu', '4':'Sau van tiết lưu', "4'":'Sau tiết lưu nếu không quá lạnh'}

VITRI_XA = {"1'":'Hơi bão hòa khô ở áp suất dàn', '1':'Hút máy nén (ra dàn bay hơi)', '2s':'Cuối nén đoạn nhiệt (lý thuyết)',
            '2':'Đầu đẩy máy nén', '5':'Sau van điện từ gas nóng, vào dàn'}

NX = {
 'xa':   ['Đá đủ dày chạm đầu dò, bộ điều khiển chuyển sang ra đá: mở van điện từ gas nóng, đóng van điện từ đường lỏng, dừng bơm nước và quạt dàn ngưng; hơi đẩy đi tắt vào dàn bay hơi.',
          'Van điện từ đường lỏng phải đóng: bầu cảm biến bị gas nóng làm ấm, nếu còn cấp lỏng thì van tiết lưu nhiệt mở to, lỏng tràn về máy nén.',
          'Đồng thời van xả mở để xả bớt nước cũ có cặn, van cấp nước mở nạp nước mới cho mẻ sau.',
          'Hơi nóng nhả nhiệt cho khay (5 → 1), lớp đá tiếp xúc tan khoảng 3 % và viên đá trượt xuống; áp suất dàn tăng lên ứng với ts ≈ +5 °C.',
          'Nhiệt cấp cho khay chính bằng công nén vì không thải nhiệt qua dàn ngưng (bỏ qua tổn thất ống): Q xả ≈ N.',
          'SH hút chỉ khoảng 3 K, dễ có lỏng về máy nén khi khay còn lạnh: máy đá thường có bình tách lỏng trên đường hút.',
          'Đá rơi đẩy mở rèm đá, công tắc rèm báo về bộ điều khiển để kết thúc ra đá (dự phòng: hết thời gian tối đa); máy quay về chu trình làm đá.'],
 'giua': ['Chế độ thiết kế: t0 = −22 °C phù hợp R404A cho khay đá dạng vỉ, nước đóng băng đều trên bề mặt dàn.',
          'π ≈ 7 vẫn trong giới hạn máy nén một cấp; nhiệt độ đầu đẩy dưới 100 °C.',
          'Phần lớn nhiệt thải ở dàn ngưng là ẩn nhiệt ngưng tụ; vùng làm mát hơi chiếm khoảng một phần tư.',
          'Năng suất đá đạt xấp xỉ 1000 kg/ngày theo thiết kế.'],
 'dau':  ['Đầu mẻ, nước còn ấm nên áp suất bay hơi cao, môi chất có thể tích riêng nhỏ: lưu lượng và Q0 đều lớn.',
          'Công suất điện tăng, dàn ngưng thải nhiệt nhiều nhất nên tk cũng tăng.',
          'Năng suất đá quy đổi ở đây là tốc độ tức thời; trung bình cả mẻ mới bằng năng suất thiết kế.'],
 'cuoi': ['Đá dày lên làm tăng nhiệt trở giữa nước và dàn, t0 tụt dần về −28 °C: dấu hiệu chuẩn bị tách đá.',
          'v1 tăng nên lưu lượng giảm, Q0 và ε giảm; tỷ số nén vượt 8 làm hệ số cấp giảm.',
          'Đầu dò độ dày đá (nhấp nháy trên sơ đồ) chạm lớp nước trên mặt đá: sau khoảng 7–10 s liên tục, bộ điều khiển chuyển sang chế độ ra đá.'],
}

THIETBI = [
 ['Máy nén kín', 'Hút hơi từ dàn bay hơi, nén lên áp suất ngưng tụ', 'Chạy', 'Chạy'],
 ['Dàn ngưng tụ giải nhiệt gió + quạt', 'Thải nhiệt Qk ra không khí, ngưng tụ hơi thành lỏng', 'Quạt chạy theo FC', 'Quạt dừng, không có dòng'],
 ['Rơ-le áp suất điều khiển quạt (FC)', 'Đóng/cắt quạt để giữ Pk ổn định khi trời lạnh', 'Làm việc', 'Không tác động'],
 ['Bình chứa cao áp', 'Chứa lỏng, bù lượng gas giữa hai chế độ', 'Cấp lỏng', 'Tích lỏng'],
 ['Phin lọc sấy', 'Hút ẩm, giữ cặn bẩn trên đường lỏng', '—', '—'],
 ['Van điện từ đường lỏng', 'Cho phép hoặc ngắt cấp lỏng tới van tiết lưu', 'Mở', 'Đóng'],
 ['Mắt ga', 'Quan sát lỏng, độ ẩm môi chất', '—', '—'],
 ['Van tiết lưu nhiệt + bầu cảm biến', 'Hạ áp, điều chỉnh lưu lượng giữ SH dàn bay hơi', 'Điều chỉnh', 'Không cấp lỏng'],
 ['Dàn bay hơi – khay làm đá', 'Nước chảy qua khay đóng băng thành viên đá', 'Bay hơi, t0 −10 → −28 °C', 'Nhận nhiệt gas nóng'],
 ['Van điện từ gas nóng', 'Đưa hơi đẩy đi tắt vào dàn bay hơi để tách đá', 'Đóng', 'Mở'],
 ['Bình tách lỏng', 'Giữ lỏng lại, bảo vệ máy nén khỏi va đập thủy lực', 'Dự phòng', 'Tách lỏng ngưng tụ'],
 ['Rơ-le áp suất cao (HP)', 'Ngắt máy nén khi Pk quá cao (ví dụ 28 bar)', 'Bảo vệ', 'Bảo vệ'],
 ['Rơ-le áp suất thấp (LP)', 'Ngắt máy nén khi P0 quá thấp (thiếu gas, tắc lỏng)', 'Bảo vệ', 'Bảo vệ'],
 ['Bơm nước tuần hoàn', 'Bơm nước từ máng lên ống phân phối, tưới đều khay', 'Chạy', 'Dừng'],
 ['Van điện từ cấp nước', 'Nạp nước mới vào máng (phao/đầu dò mức nước)', 'Đóng (nạp đủ đầu mẻ)', 'Mở'],
 ['Van điện từ xả nước', 'Xả nước cũ nhiều khoáng, giảm đóng cặn khay', 'Đóng', 'Mở'],
 ['Đầu dò độ dày đá', 'Báo đá đủ dày để chuyển sang ra đá', 'Theo dõi', '—'],
 ['Rèm đá + công tắc rèm', 'Ngăn nước bắn vào kho; báo đá đã rơi để kết thúc ra đá', 'Đóng', 'Mở khi đá rơi'],
 ['Cảm biến đầy kho', 'Dừng máy khi kho đá đầy, chạy lại khi đá vơi', 'Theo dõi', 'Theo dõi'],
 ['Tủ điện điều khiển', 'Cấp nguồn, đóng cắt và bảo vệ các phụ tải, hiển thị trạng thái', 'Đèn LÀM ĐÁ', 'Đèn RA ĐÁ'],
]
TRINHTU = [
 'Khởi động: van xả đóng, van cấp nước mở nạp đầy máng; máy nén, quạt dàn ngưng (theo FC) và bơm nước chạy, van điện từ đường lỏng mở.',
 'Làm đá: nước tưới đều trên khay lạnh, đóng băng dần thành viên đá; nước chưa đông chảy về máng và được bơm tuần hoàn. Đá dày lên, t0 giảm từ khoảng −10 °C về −28 °C.',
 'Chuyển chế độ: nước chảy trên mặt đá chạm đầu dò độ dày đá liên tục khoảng 7–10 s, bộ điều khiển chuyển sang ra đá.',
 'Ra đá: mở van gas nóng, đóng van điện từ đường lỏng, dừng bơm nước và quạt; van xả mở xả nước cũ, van cấp nước nạp nước mới. Gas nóng làm ấm khay, lớp đá tiếp xúc tan.',
 'Kết thúc ra đá: tấm đá trượt khỏi khay, đẩy mở rèm đá rơi vào kho; công tắc rèm báo về, bộ điều khiển quay về làm đá (dự phòng theo thời gian ra đá tối đa).',
 'Dừng máy: cảm biến đầy kho tác động thì máy dừng sau khi hoàn tất mẻ ra đá; HP, LP ngắt máy nén khi áp suất vượt ngưỡng bảo vệ.',
]

U_DM, COSPHI, ETA_DC = 380.0, 0.85, 0.85
def dong_dien(N):  # dòng điện máy nén 3 pha từ công suất nén chỉ thị
    return N/ETA_DC*1000/(math.sqrt(3)*U_DM*COSPHI)

TUDIEN = [
 ['QF – Aptomat tổng 3P 32 A', 'Đóng cắt nguồn 3P 380 V, bảo vệ ngắn mạch toàn hệ thống'],
 ['QF1 – Aptomat mạch điều khiển 1P 6 A', 'Bảo vệ mạch điều khiển 220 V và bộ nguồn 24 VDC'],
 ['Rơ-le bảo vệ pha', 'Ngắt khi mất pha, lệch áp, sai thứ tự pha – bảo vệ máy nén 3 pha'],
 ['K1 + OL1 – Khởi động từ, rơ-le nhiệt máy nén', 'Đóng cắt máy nén; OL1 ngắt khi quá dòng, báo đèn QUÁ TẢI'],
 ['K2 – Khởi động từ quạt dàn ngưng', 'Cấp điện quạt qua rơ-le áp suất FC; cắt khi ra đá'],
 ['K3 – Khởi động từ bơm nước', 'Chạy bơm khi làm đá, dừng khi ra đá'],
 ['KA1…KA4 – Rơ-le trung gian', 'Đóng van gas nóng, van ĐT đường lỏng, van cấp nước, van xả nước'],
 ['Bộ điều khiển trung tâm (PLC / bo mạch máy đá)', 'Trình tự làm đá – ra đá; đọc đầu dò độ dày đá, công tắc rèm, cảm biến đầy kho'],
 ['KT – Rơ-le thời gian trễ', 'Trễ khởi động lại máy nén khoảng 3 phút để cân bằng áp suất'],
 ['Bộ điều khiển nhiệt độ hiển thị', 'Hiển thị nhiệt độ ống hút, dự phòng kết thúc ra đá theo nhiệt độ'],
 ['Biến dòng CT, vôn kế, ampe kế', 'Đo điện áp nguồn và dòng điện máy nén'],
 ['Chuỗi an toàn nối tiếp cuộn K1', 'Dừng khẩn cấp – HP – LP – OL1: một tiếp điểm hở là máy nén dừng'],
]

def ptab(r, vitri):
    return [dict(ten=p['ten'], vt=vitri[p['ten']], t=fmt(p['t'],1), P=fmt(p['P'],2), h=fmt(p['h'],1), s=fmt(p['s'],4),
                 v=fmt(p['v'],4), x=(fmt(p['x'],3) if p['x'] is not None else '–'), hh=round(p['h'],2), PP=round(p['P'],4), tt=round(p['t'],2))
            for p in r['pts']]

def pack_xa(r):
    c, s = r['c'], r['s']
    return dict(key='xa', mode='xa', ten=s['ten'], mo=s['mo'], svg=svg_for(r), pts=ptab(r, VITRI_XA), f=formulas_xa(r),
        cards=[['ts dàn', fmt(s['tev'],0), '°C'], ['P dàn', fmt(c['P0'],2), 'bar'], ['tk', fmt(s['tk'],0), '°C'], ['Pk', fmt(c['Pk'],2), 'bar'],
               ['SH hút', fmt(s['SH'],1), 'K'], ['m', fmt(r['m'],3), 'kg/s'], ['N', fmt(r['N'],2), 'kW'], ['Q xả', fmt(r['Qxa'],2), 'kW'],
               ['τ ra đá', fmt(r['tau_ra']/60,1), 'phút']],
        num=dict(I=dong_dien(r['N']), N=r['N'], Qxa=r['Qxa'], tau=r['tau_ra'], l=r['l'], qxa=r['qxa'], SH=s['SH'], t2=c['p2']['t'], t5=c['p5']['t'], pi=r['pi'], t0=None),
        cb=r['cb'], nx=NX['xa'],
        okt='Nhiệt độ đầu đẩy và thời gian ra đá trong giới hạn; viên đá rời khay trước khi hết thời gian cho phép.')

def pack(r):
    c = r['c']
    return dict(
        key=r['s']['key'], mode='lam', ten=r['s']['ten'], mo=r['s']['mo'],
        cards=[['t0', fmt(r['s']['t0'],0), '°C'], ['P0', fmt(c['P0'],2), 'bar'], ['tk', fmt(r['s']['tk'],0), '°C'], ['Pk', fmt(c['Pk'],2), 'bar'],
               ['SH', fmt(r['s']['SH'],1), 'K'], ['SC', fmt(r['s']['SC'],1), 'K'], ['t gió vào', fmt(r['s']['tkk'],0), '°C'],
               ['Q0', fmt(r['Q0'],2), 'kW'], ['ε', fmt(r['eps'],2), ''], ['Đá quy đổi', fmt(r['Gd'],0), 'kg/ngày']],
        okt='SH, SC, nhiệt độ đầu đẩy, tỷ số nén và độ chênh ngưng tụ đều trong ngưỡng.',
        inp=dict(t0=fmt(r['s']['t0'],0), tk=fmt(r['s']['tk'],0), SH=fmt(r['s']['SH'],1), SC=fmt(r['s']['SC'],1),
                 P0=fmt(c['P0'],2), Pk=fmt(c['Pk'],2), tkk=fmt(r['s']['tkk'],0)),
        svg=svg_for(r),
        pts=[dict(ten=p['ten'], vt=VITRI[p['ten']], t=fmt(p['t'],1), P=fmt(p['P'],2), h=fmt(p['h'],1), s=fmt(p['s'],4),
                  v=fmt(p['v'],4), x=(fmt(p['x'],3) if p['x'] is not None else '–'), hh=round(p['h'],2), PP=round(p['P'],4), tt=round(p['t'],2))
             for p in r['pts']],
        f=formulas(r),
        num=dict(I=dong_dien(r['N']), Q0=r['Q0'], N=r['N'], Qk=r['Qk'], q0=r['q0'], l=r['l'], qk=r['qk'], lmh=r['lmh'], lng=r['lng'], lql=r['lql'],
                 eps=r['eps'], pi=r['pi'], Gd=r['Gd'], SH=r['s']['SH'], SC=r['s']['SC'], dq0=r['dq0'], x4=c['p4']['x'], t2=c['p2']['t'], t0=r['s']['t0']),
        cb=r['cb'], nx=NX[r['s']['key']])

_c = R[0]['c']
REF = [[round(_c[k]['h'],2), round(_c[k]['P'],4)] for k in ['p1','p2','p2p','p3p','p3','p4','p1p','p1']]
DATA = dict(sc=[pack(r) for r in R] + [pack_xa(RX)], vom=vom(), sw=sweep(), load=LOAD, ref=REF, tb=THIETBI, tt=TRINHTU, td=TUDIEN)
json.dump(DATA, open(os.path.join(HERE, 'data.json'), 'w'), ensure_ascii=False)

print('XA', 'Pev', round(RX['c']['P0'],2), 'Pk', round(RX['c']['Pk'],2), 'm', round(RX['m'],3), 'N', round(RX['N'],2), 'Qxa', round(RX['Qxa'],2), 't2', round(RX['c']['p2']['t'],1), 't5', round(RX['c']['p5']['t'],1), 'tau', round(RX['tau_ra']), '/', round(RX['tau_cp']))
for r in R:
    print(r['s']['ten'], 'P0', round(r['c']['P0'],2), 'Pk', round(r['c']['Pk'],2), 'Q0', round(r['Q0'],2), 'N', round(r['N'],2),
          'eps', round(r['eps'],2), 't2', round(r['c']['p2']['t'],1), 'pi', round(r['pi'],2), 'Gd', round(r['Gd']), 'sai%', round(r['sai'],3), len(r['cb']))
print('q_da', q_da, 'Q0tk', Q0_tk, 'Vlt m3/h', VLT*3600)
