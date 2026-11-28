"""Dựng mophong_vrf_toshiba.html từ tools/template.html, nhúng logo trường dạng base64.

Chạy trong thư mục tools:  python build.py
Áp suất bão hòa R410A trong trang dùng công thức gần đúng ln P(kPa) = 15,363 − 2371 / T(K),
khớp CoolProp trong khoảng −10 … 60 °C (sai số < 2 %).
"""
import base64
import io
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
t = (HERE / 'template.html').read_text(encoding='utf-8')

_im = Image.open(HERE.parent / 'logo_truong.png').convert('RGBA')
_im.thumbnail((160, 160))
_buf = io.BytesIO()
_im.save(_buf, 'PNG', optimize=True)
logo = base64.b64encode(_buf.getvalue()).decode()
t = t.replace('__LOGO__', 'data:image/png;base64,' + logo)

(HERE.parent / 'mophong_vrf_toshiba.html').write_text(t, encoding='utf-8')
print('Đã ghi mophong_vrf_toshiba.html')
