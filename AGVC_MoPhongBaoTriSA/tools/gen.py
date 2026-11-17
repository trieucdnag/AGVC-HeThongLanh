"""Tính bảng áp suất bão hòa R32 (−30 … 60 °C) bằng CoolProp → r32.js (window.LDRA_R32 = {T: [°C], P: [bar tuyệt đối]}).

Chạy trong thư mục tools:  python gen.py  →  python build.py
"""
import json
from pathlib import Path

from CoolProp.CoolProp import PropsSI

T = list(range(-30, 61))
P = [round(PropsSI('P', 'T', t + 273.15, 'Q', 0, 'R32') / 1e5, 4) for t in T]
(Path(__file__).parent / 'r32.js').write_text('window.LDRA_R32=' + json.dumps({'T': T, 'P': P}) + ';', encoding='utf-8')
print('Đã ghi r32.js')
