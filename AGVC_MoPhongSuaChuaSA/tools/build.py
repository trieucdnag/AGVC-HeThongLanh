"""Dựng sua_chua_sa.html từ tools/template.html: nhúng logo trường (base64), CSS (sim.css), bảng áp suất bão hòa R410A (sat_sc.js),
bộ máy mô phỏng (core.js), hình vẽ SVG dùng chung (scenes.js, scenes_sa.js, scenes_bt.js) và riêng cho sửa chữa (scenes_sc.js),
ngân hàng câu hỏi ôn tập (bank_sc.js) và định nghĩa các bài sửa chữa SkyAir (mods_sc.js).

Chạy trong thư mục tools:  python build.py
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
for key, f in [('__CSS__', 'sim.css'), ('__SAT__', 'sat_sc.js'), ('__CORE__', 'core.js'), ('__SCENES__', 'scenes.js'),
               ('__SCENES_SA__', 'scenes_sa.js'), ('__SCENES_BT__', 'scenes_bt.js'), ('__SCENES_SC__', 'scenes_sc.js'),
               ('__BANK__', 'bank_sc.js'), ('__MODS__', 'mods_sc.js')]:
    t = t.replace(key, (HERE / f).read_text(encoding='utf-8').replace('</script', '<\\/script'))

(HERE.parent / 'sua_chua_sa.html').write_text(t, encoding='utf-8')
print('Đã ghi sua_chua_sa.html')
