# Ghép trang mô phỏng: template.html + js*.js + logo → ../thiet_bi_dien_tu_lanh.html (không cần Internet khi chạy)
import base64, glob, io, os
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
t = open('template.html', encoding='utf-8').read()
js = '\n'.join(open(f, encoding='utf-8').read() for f in sorted(glob.glob('js*.js')))
im = Image.open('../logo_truong.png').convert('RGBA'); im.thumbnail((160, 160))
buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True)
t = t.replace('__LOGO__', 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode())
t = t.replace('__JS__', js.replace('</script', '<\\/script'))
open('../thiet_bi_dien_tu_lanh.html', 'w', encoding='utf-8').write(t)
print(len(t) // 1024, 'KB')
