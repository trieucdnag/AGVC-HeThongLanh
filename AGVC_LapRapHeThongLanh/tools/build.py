"""Dựng lap_rap.html từ tools/template.html: nhúng logo trường (base64), đặc tả hệ thống (systems.js),
chương trình (engine.js) và bảng áp suất (data.json).

Chạy trong thư mục tools:  python gen.py  →  python build.py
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
t = t.replace('__SYSTEMS__', (HERE / 'systems.js').read_text(encoding='utf-8'))
t = t.replace('__ENGINE__', (HERE / 'engine.js').read_text(encoding='utf-8'))
t = t.replace('__DATA__', (HERE / 'data.json').read_text(encoding='utf-8'))

(HERE.parent / 'lap_rap.html').write_text(t, encoding='utf-8')
print('Đã ghi lap_rap.html')
