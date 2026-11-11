# Ghép trang: chạy gen.py trước (tạo data.json bằng CoolProp), sau đó: python build.py
import base64, io, json, os
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open('data.json', encoding='utf-8'))
GIU = ('sat', 'H1', 'V1', 'H2S', 'T2', 'may', 'nhom', 'gwp', 'odp', 'mol', 'Tc')       # chỉ giữ bảng cần cho mô phỏng
d = dict(luoi=d['luoi'], hang=d['hang'], dm=d['dm'], moi_chat={k: {x: v[x] for x in GIU} for k, v in d['moi_chat'].items()})
t = open('template.html', encoding='utf-8').read()
im = Image.open('../logo_truong.png').convert('RGBA'); im.thumbnail((160, 160))
buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True)
t = t.replace('__LOGO__', 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode())
t = t.replace('__DATA__', json.dumps(d, ensure_ascii=False, separators=(',', ':')))
open('../nap_gas_dieu_hoa.html', 'w', encoding='utf-8').write(t)
print(len(t) // 1024, 'KB')
