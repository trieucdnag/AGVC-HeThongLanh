"""Dựng water_chiller.html từ tools/template.html, nhúng logo trường dạng base64.

Chạy trong thư mục tools:  python build.py
Bảng áp suất bão hòa R134a trong trang được tính bằng CoolProp (−20…70 °C, bước 2 K):
    from CoolProp.CoolProp import PropsSI
    [PropsSI('P', 'T', t + 273.15, 'Q', 0, 'R134a') / 1e5 for t in range(-20, 71, 2)]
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

(HERE.parent / 'water_chiller.html').write_text(t, encoding='utf-8')
print('Đã ghi water_chiller.html')
