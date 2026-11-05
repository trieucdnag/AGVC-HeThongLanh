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
  dict(key='thieu', ten='Thiếu gas', mo='Rò rỉ, thiếu môi chất', t0=-31, tk=38, SH=21, SC=0.5, tkk=35, tn=30, ice=0.4),
  dict(key='ban', ten='Dàn ngưng bẩn', mo='Bụi bám, quạt yếu', t0=-20, tk=56, SH=6, SC=3, tkk=35, tn=30, ice=0.55),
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
    if Gd < 0.85*G_DA and s.get('key') in ('thieu','ban'): cb.append(('vang',f'Năng suất đá {fmt(Gd,0)} kg/ngày','Thấp hơn 85 % thiết kế: mẻ đá kéo dài.'))
    # kiểm tra cân bằng
    sai = abs(Q0+N-Qk)/Qk*100
    pts = [p1p,p1,p2s,p2,p2p,p3p,p3,p4,c['p4p']]
    return dict(s=s, c=c, pi=pi, lam=lb, m=m, q0=q0, l=l, qk=qk, Q0=Q0, N=N, Qk=Qk, eps=eps,
                epc=epc, Vtt=Vtt, Gd=Gd, lmh=lmh, lng=lng, lql=lql, cb=cb, sai=sai, pts=pts,
                qv=q0/p1['v'], dq0=p3p['h']-p3['h'])

R = [ket_qua(s) for s in SC_LIST]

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
    s, c = r['s'], r['c']
    p1,p2,p3,p4,p1p,p2p,p3p = (c[k] for k in ['p1','p2','p3','p4','p1p','p2p','p3p'])
    m = r['m']
    gv = dict(hv=m*p2['v'], lq=m*p3['v'], am=m*p4['v'], hut=m*p1['v'])
    ref = max(gv.values())
    def dur(k): return 2.0 - 1.6*min(1, (gv[k]/ref)**0.35)
    o = []
    def pipe(d, st, kind, k, extra=''):
        o.append(f'<path d="{d}" class="agvs-halo"/>')
        o.append(f'<path d="{d}" class="agvs-p agvs-{st}{extra}"/>')
        o.append(f'<path d="{d}" class="agvs-f agvs-f{kind}" style="animation-duration:{dur(k):.2f}s"/>')

    # nước tuần hoàn (vẽ trước, dưới ống gas)
    o.append('<path d="M446 630 H480" class="agvs-w"/><path d="M430 614 V410 H820" class="agvs-w"/>'
             '<path d="M430 614 V410 H820" class="agvs-wf"/>')
    for x in range(480, 821, 34):
        o.append(f'<line x1="{x}" y1="414" x2="{x}" y2="424" class="agvs-drip"/>')
    for x in range(500, 821, 40):
        o.append(f'<line x1="{x}" y1="563" x2="{x}" y2="588" class="agvs-drip agvs-drip2"/>')
    o.append('<rect x="480" y="590" width="340" height="60" rx="4" class="agvs-tank"/>'
             '<rect x="482" y="604" width="336" height="44" rx="3" class="agvs-water"/>')
    o.append('<g class="agvs-pump"><circle cx="430" cy="630" r="16"/><g class="agvs-spin" style="animation-duration:.8s"><path d="M430 619 L433 630 L430 641 L427 630Z"/></g></g>')
    o.append('<text x="430" y="664" class="agvs-sm" text-anchor="middle">Bơm nước</text>')
    o.append(f'<text x="650" y="628" class="agvs-sm" text-anchor="middle">Bể nước tuần hoàn</text>')
    o.append(tag(650, 643, f"Nước cấp {fmt(s['tn'],0)} °C", False, 'middle'))

    # đường gas nóng xả đá (đóng)
    o.append('<path d="M200 300 H880 V500" class="agvs-hg"/>')
    o.append('<g class="agvs-sv"><rect x="548" y="288" width="24" height="24" rx="3"/><text x="560" y="304" text-anchor="middle">SV</text></g>')
    o.append('<text x="560" y="328" class="agvs-sm" text-anchor="middle">Van điện từ gas nóng (tách đá) – đang đóng</text>')
    o.append('<circle cx="200" cy="300" r="4" class="agvs-tee"/><circle cx="880" cy="500" r="4" class="agvs-tee"/>')

    # ống đẩy
    pipe('M200 418 V140 H380', 'hv', 'v', 'hv')
    # dàn ngưng
    x0, x1 = 380, 820; W = x1-x0
    fr = [r['lmh'], r['lng'], r['lql']]; tot = sum(fr)
    b1 = x0 + W*fr[0]/tot; b2 = b1 + W*fr[1]/tot
    o.append(f'<rect x="{x0}" y="95" width="{W}" height="80" rx="4" class="agvs-hx"/>')
    n = 22
    for i in range(n):
        x = x0 + 10 + (W-20)*i/(n-1)
        st = 'hv' if x < b1 else ('ng' if x < b2 else 'lq')
        o.append(f'<line x1="{x:.1f}" y1="102" x2="{x:.1f}" y2="168" class="agvs-tube agvs-{st}"/>')
    for b, t in ((b1, "2'"), (b2, "3'")):
        o.append(f'<line x1="{b:.1f}" y1="97" x2="{b:.1f}" y2="173" class="agvs-bd"/>')
    o.append(f'<text x="{(x0+b1)/2:.0f}" y="191" class="agvs-zl" text-anchor="middle">Làm mát hơi</text>')
    o.append(f'<text x="{(b1+b2)/2:.0f}" y="191" class="agvs-zl" text-anchor="middle">Ngưng tụ</text>')
    o.append(f'<text x="{(b2+x1)/2:.0f}" y="191" class="agvs-zl" text-anchor="middle">Quá lạnh</text>' if (x1-b2) > 50 else
             f'<text x="{x1+4}" y="191" class="agvs-zl">QL</text>')
    o.append('<text x="380" y="86" class="agvs-lbl">DÀN NGƯNG TỤ GIẢI NHIỆT GIÓ</text>')
    for fx in (700, 800):
        o.append(f'<g class="agvs-fan"><circle cx="{fx}" cy="52" r="30" class="agvs-fanh"/><g class="agvs-spin" style="animation-duration:.6s"><circle cx="{fx}" cy="52" r="28" fill="none" stroke="none"/>'
                 + ''.join(f'<ellipse cx="{fx}" cy="{52-14}" rx="6" ry="13" transform="rotate({a} {fx} 52)"/>' for a in (0,120,240))
                 + f'</g><circle cx="{fx}" cy="52" r="4" class="agvs-hub"/></g>')
        o.append(f'<path d="M{fx-12} 16 L{fx} 6 L{fx+12} 16" class="agvs-air"/>')
    o.append(tag(372, 160, f"Gió vào {fmt(s['tkk'],0)} °C", False, 'end'))
    tra = s['tkk'] + r['Qk']/(1.2*1.005*1.0)  # lưu lượng gió giả thiết 1,0 m3/s
    o.append(tag(842, 30, f"Gió ra {fmt(tra,1)} °C", False))

    # đường lỏng
    pipe('M820 140 H930 V215', 'lq', 'l', 'lq')
    o.append('<rect x="905" y="215" width="50" height="110" rx="20" class="agvs-rcv"/>'
             '<rect x="908" y="262" width="44" height="60" rx="16" class="agvs-lq agvs-lqfill"/>')
    o.append('<text x="964" y="255" class="agvs-sm">Bình chứa</text><text x="964" y="269" class="agvs-sm">cao áp</text>')
    pipe('M930 325 V345 H1050 V455', 'lq', 'l', 'lq')
    o.append('<rect x="1041" y="358" width="18" height="26" rx="4" class="agvs-comp2"/>')
    o.append('<text x="1068" y="375" class="agvs-sm">Phin lọc</text>')
    o.append(tag(1068, 400, f"T lỏng {fmt(p3['t'],1)} °C"))
    bub = r['s']['SC'] < 1
    o.append(f'<circle cx="1050" cy="425" r="10" class="agvs-sg{" agvs-sgb" if bub else ""}"/>')
    if bub:
        o.append('<g class="agvs-bub"><circle cx="1047" cy="428" r="2.2"/><circle cx="1053" cy="421" r="1.8"/><circle cx="1051" cy="430" r="1.4"/></g>')
    o.append(f'<text x="1068" y="429" class="agvs-sm">Mắt ga{" – có bọt" if bub else ""}</text>')
    # van tiết lưu
    o.append('<g class="agvs-txv"><path d="M1038 458 L1062 482 L1062 458 L1038 482Z"/><path d="M1042 458 Q1050 446 1058 458" /></g>')
    o.append('<text x="1068" y="474" class="agvs-sm">Van tiết lưu nhiệt</text>')
    pipe('M1050 484 V500 H840', 'am', 'w', 'am')
    o.append('<path d="M1038 450 H990 V372 H356 V492" class="agvs-cap"/>')

    # dàn bay hơi – khay đá
    ex0, ex1, ey0, ey1 = 460, 840, 425, 560
    ffs = (p1p['h']-p4['h'])/(p1['h']-p4['h'])
    bb = ex1 - (ex1-ex0)*ffs
    o.append(f'<rect x="{ex0}" y="{ey0}" width="{ex1-ex0}" height="{ey1-ey0}" rx="4" class="agvs-hx"/>')
    n = 20
    for i in range(n):
        x = ex0 + 10 + (ex1-ex0-20)*i/(n-1)
        st = 'am' if x > bb else 'hut'
        o.append(f'<line x1="{x:.1f}" y1="432" x2="{x:.1f}" y2="553" class="agvs-tube agvs-{st}"/>')
    cols, rows = 9, 3
    cw, ch = (ex1-ex0-20)/cols, (ey1-ey0-16)/rows
    sz = r['s']['ice']
    for i in range(cols):
        for j in range(rows):
            cx = ex0+10+cw*(i+.5); cy = ey0+8+ch*(j+.5)
            w = cw*0.78*sz + 4; h = ch*0.78*sz + 4
            o.append(f'<rect x="{cx-w/2:.1f}" y="{cy-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="3" class="agvs-ice"/>')
    o.append(f'<line x1="{bb:.1f}" y1="427" x2="{bb:.1f}" y2="558" class="agvs-bd"/>')
    o.append(f'<text x="{(bb+ex1)/2:.0f}" y="577" class="agvs-zl" text-anchor="middle">Sôi (hơi ẩm)</text>')
    o.append(f'<text x="{(ex0+bb)/2:.0f}" y="577" class="agvs-zl" text-anchor="middle">Quá nhiệt</text>' if bb-ex0 > 55 else '')
    o.append('<text x="460" y="398" class="agvs-lbl">DÀN BAY HƠI – KHAY LÀM ĐÁ</text>')
    o.append(f'<text x="840" y="398" class="agvs-sm" text-anchor="end">t0 = {fmt(s["t0"],0)} °C</text>')

    # ống hút
    wet = s['SH'] < 1
    pipe('M460 500 H310 V470 H254', 'am' if wet else 'hut', 'w' if wet else 'v', 'hut', ' agvs-blink' if wet else '')
    o.append('<rect x="346" y="492" width="16" height="16" rx="3" class="agvs-bulb"/>')
    o.append(tag(322, 528, f"T hút {fmt(p1['t'],1)} °C"))
    o.append('<path d="M310 500 V572" class="agvs-gl"/>')
    o.append(gauge(310, 600, 34, c['P0'], 'ÁP THẤP', s['t0']))
    o.append('<path d="M200 250 H134" class="agvs-gl"/>')
    o.append(gauge(100, 250, 34, c['Pk'], 'ÁP CAO', s['tk']))
    o.append(tag(212, 366, f"T đẩy {fmt(p2['t'],1)} °C"))

    # máy nén
    hot = p2['t'] > 110 or wet
    o.append(f'<circle cx="200" cy="470" r="52" class="agvs-comp"/>')
    if hot: o.append('<circle cx="200" cy="470" r="60" class="agvs-alarm"/>')
    o.append('<g class="agvs-spin" style="animation-duration:1s"><circle cx="200" cy="470" r="40" fill="none" stroke="none"/><g class="agvs-rotor">'
             + ''.join(f'<path d="M200 470 L200 432 A38 38 0 0 1 233 451 Z" transform="rotate({a} 200 470)"/>' for a in (0,120,240))
             + '</g></g><circle cx="200" cy="470" r="7" class="agvs-hub"/>')
    o.append('<text x="200" y="542" class="agvs-lbl" text-anchor="middle">MÁY NÉN</text>')

    # điểm nút
    o.append(nut(200, 404, '2', p2)); o.append(nut(b1, 140, "2'", p2p)); o.append(nut(b2, 140, "3'", p3p))
    o.append(nut(872, 140, '3', p3)); o.append(nut(990, 500, '4', p4)); o.append(nut(bb, 500, "1'", p1p))
    o.append(nut(272, 470, '1', p1))

    # bảng chỉ số
    nw = len(r['cb']); ok = nw == 0
    o.append('<rect x="902" y="522" width="288" height="168" rx="6" class="agvs-panel"/>')
    o.append(f'<circle cx="922" cy="544" r="8" class="{"agvs-lok" if ok else "agvs-lwarn"}"/>')
    o.append(f'<text x="938" y="549" class="agvs-st">{"VẬN HÀNH BÌNH THƯỜNG" if ok else f"CẢNH BÁO ({nw})"}</text>')
    kv = [('Q0', f"{fmt(r['Q0'],2)} kW"), ('N', f"{fmt(r['N'],2)} kW"), ('Qk', f"{fmt(r['Qk'],2)} kW"),
          ('ε', fmt(r['eps'],2)), ('SH', f"{fmt(s['SH'],1)} K"), ('SC', f"{fmt(s['SC'],1)} K"),
          ('π', fmt(r['pi'],2)), ('Đá', f"{fmt(r['Gd'],0)} kg/ng")]
    for i, (k, v) in enumerate(kv):
        cx = 914 + (i % 2)*140; cy = 574 + (i//2)*22
        o.append(f'<text x="{cx}" y="{cy}" class="agvs-pk">{k}</text><text x="{cx+128}" y="{cy}" class="agvs-pv" text-anchor="end">{v}</text>')
    if ok:
        o.append('<text x="914" y="664" class="agvs-sm">Mọi chỉ số trong ngưỡng giảng dạy.</text>')
    else:
        tt = [w[1] for w in r['cb']]
        lines = [' · '.join(tt[:2]), ' · '.join(tt[2:4])]
        for k, ln in enumerate(lines):
            if ln: o.append(f'<text x="914" y="{662+k*16}" class="agvs-pw">⚠ {ln}</text>')

    # chú giải
    lg = [('hv','Hơi cao áp'),('ng','Đang ngưng tụ'),('lq','Lỏng cao áp'),('am','Hơi ẩm – đang sôi'),('hut','Hơi hút'),('w','Nước tuần hoàn')]
    x = 20
    for k, t in lg:
        o.append(f'<line x1="{x}" y1="690" x2="{x+22}" y2="690" class="agvs-p agvs-{k}" style="stroke-width:6"/>' if k != 'w'
                 else f'<line x1="{x}" y1="690" x2="{x+22}" y2="690" class="agvs-w"/>')
        o.append(f'<text x="{x+28}" y="694" class="agvs-sm">{t}</text>')
        x += 28 + len(t)*6.6 + 18
    o.append(f'<text x="{x+6}" y="694" class="agvs-sm"><tspan class="agvs-dot">●</tspan> số đo  <tspan class="agvs-dot0">○</tspan> tính / giả thiết</text>')
    return '<svg class="agvs" viewBox="0 0 1200 705" role="img" aria-label="Sơ đồ máy đá viên">' + ''.join(o) + '</svg>'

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

NX = {
 'giua': ['Chế độ thiết kế: t0 = −22 °C phù hợp R404A cho khay đá dạng vỉ, nước đóng băng đều trên bề mặt dàn.',
          'π ≈ 7 vẫn trong giới hạn máy nén một cấp; nhiệt độ đầu đẩy dưới 100 °C.',
          'Phần lớn nhiệt thải ở dàn ngưng là ẩn nhiệt ngưng tụ; vùng làm mát hơi chiếm khoảng một phần tư.',
          'Năng suất đá đạt xấp xỉ 1000 kg/ngày theo thiết kế.'],
 'dau':  ['Đầu mẻ, nước còn ấm nên áp suất bay hơi cao, môi chất có thể tích riêng nhỏ: lưu lượng và Q0 đều lớn.',
          'Công suất điện tăng, dàn ngưng thải nhiệt nhiều nhất nên tk cũng tăng.',
          'Năng suất đá quy đổi ở đây là tốc độ tức thời; trung bình cả mẻ mới bằng năng suất thiết kế.'],
 'cuoi': ['Đá dày lên làm tăng nhiệt trở giữa nước và dàn, t0 tụt dần về −28 °C: dấu hiệu chuẩn bị tách đá.',
          'v1 tăng nên lưu lượng giảm, Q0 và ε giảm; tỷ số nén vượt 8 làm hệ số cấp giảm.',
          'Bộ điều khiển thường dùng áp suất hút hoặc nhiệt độ ống hút cuối mẻ để chuyển sang xả gas nóng.'],
 'thieu':['Thiếu gas: P0 thấp hơn hẳn bình thường, SH rất lớn, mắt ga có bọt, SC gần 0.',
          'Dàn bay hơi chỉ một phần là vùng sôi; phần còn lại làm quá nhiệt hơi nên đá đóng không đều, mỏng ở cuối dàn.',
          'Hơi hút quá nhiệt nhiều đẩy nhiệt độ đầu đẩy lên khoảng 86 °C (bình thường khoảng 70 °C); R404A có nhiệt độ đầu đẩy thấp nên dấu hiệu này kém rõ hơn R22.',
          'Xử lý: dò rỉ, khắc phục, hút chân không, nạp lại theo khối lượng trên nhãn máy.'],
 'ban':  ['Dàn ngưng bẩn: tk tăng lên 56 °C, độ chênh tk − tkk vượt 20 K.',
          'Pk cao làm công nén tăng, lưu lượng giảm, năng suất đá giảm rõ rệt.',
          'Nhiệt độ đầu đẩy tăng lên khoảng 85 °C; vệ sinh dàn ngưng, kiểm tra quạt và khoảng thông gió quanh máy.'],
}

def pack(r):
    c = r['c']
    return dict(
        key=r['s']['key'], ten=r['s']['ten'], mo=r['s']['mo'],
        inp=dict(t0=fmt(r['s']['t0'],0), tk=fmt(r['s']['tk'],0), SH=fmt(r['s']['SH'],1), SC=fmt(r['s']['SC'],1),
                 P0=fmt(c['P0'],2), Pk=fmt(c['Pk'],2), tkk=fmt(r['s']['tkk'],0)),
        svg=svg_for(r),
        pts=[dict(ten=p['ten'], vt=VITRI[p['ten']], t=fmt(p['t'],1), P=fmt(p['P'],2), h=fmt(p['h'],1), s=fmt(p['s'],4),
                  v=fmt(p['v'],4), x=(fmt(p['x'],3) if p['x'] is not None else '–'), hh=round(p['h'],2), PP=round(p['P'],4), tt=round(p['t'],2))
             for p in r['pts']],
        f=formulas(r),
        num=dict(Q0=r['Q0'], N=r['N'], Qk=r['Qk'], q0=r['q0'], l=r['l'], qk=r['qk'], lmh=r['lmh'], lng=r['lng'], lql=r['lql'],
                 eps=r['eps'], pi=r['pi'], Gd=r['Gd'], SH=r['s']['SH'], SC=r['s']['SC'], dq0=r['dq0'], x4=c['p4']['x'], t2=c['p2']['t']),
        cb=r['cb'], nx=NX[r['s']['key']])

DATA = dict(sc=[pack(r) for r in R], vom=vom(), sw=sweep(), load=LOAD)
json.dump(DATA, open(os.path.join(HERE, 'data.json'), 'w'), ensure_ascii=False)

for r in R:
    print(r['s']['ten'], 'P0', round(r['c']['P0'],2), 'Pk', round(r['c']['Pk'],2), 'Q0', round(r['Q0'],2), 'N', round(r['N'],2),
          'eps', round(r['eps'],2), 't2', round(r['c']['p2']['t'],1), 'pi', round(r['pi'],2), 'Gd', round(r['Gd']), 'sai%', round(r['sai'],3), len(r['cb']))
print('q_da', q_da, 'Q0tk', Q0_tk, 'Vlt m3/h', VLT*3600)
