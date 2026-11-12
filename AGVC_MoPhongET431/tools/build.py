"""Dựng et431.html từ tools/template.html: nhúng logo trường (base64), bảng tính chất R513A và lõi mô hình phys.js.

Chạy trong thư mục tools:  python gen.py  →  python build.py      (kiểm tra lõi mô hình: node test.js)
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
t = t.replace('__LOGO__', 'data:image/png;base64,' + base64.b64encode(_buf.getvalue()).decode())
t = t.replace('__DATA__', (HERE / 'data.json').read_text(encoding='utf-8'))
t = t.replace('__PHYS__', (HERE / 'phys.js').read_text(encoding='utf-8').replace("'use strict';\n", '', 1))

(HERE.parent / 'et431.html').write_text(t, encoding='utf-8')
print('Đã ghi et431.html')
