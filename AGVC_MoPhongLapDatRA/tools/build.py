"""Dựng lap_dat_ra.html từ tools/template.html: nhúng logo trường (base64), CSS (sim.css), bảng áp suất R32 (r32.js),
bộ máy mô phỏng (core.js), hình vẽ SVG (scenes.js), công việc chuyên biệt (tasks.js) và định nghĩa các bài (mods.js).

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
for key, f in [('__CSS__', 'sim.css'), ('__R32__', 'r32.js'), ('__CORE__', 'core.js'), ('__SCENES__', 'scenes.js'),
               ('__TASKS__', 'tasks.js'), ('__MODS__', 'mods.js')]:
    t = t.replace(key, (HERE / f).read_text(encoding='utf-8').replace('</script', '<\\/script'))

(HERE.parent / 'lap_dat_ra.html').write_text(t, encoding='utf-8')
print('Đã ghi lap_dat_ra.html')
