# Ghép trang: chạy gen.py trước (tạo data.json), cần thư mục KaTeX:
#   npm pack katex@0.16.9 && tar xzf katex-0.16.9.tgz   (tạo thư mục package/ cạnh file này)
import re, base64, json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
css = open('package/dist/katex.min.css').read()
keep = {'KaTeX_Main-Regular','KaTeX_Main-Bold','KaTeX_Math-Italic','KaTeX_Size1-Regular','KaTeX_Size2-Regular','KaTeX_Size3-Regular','KaTeX_Size4-Regular','KaTeX_AMS-Regular'}
def rep(m):
    block = m.group(0)
    f = re.search(r'url\(fonts/(KaTeX_[A-Za-z0-9-]+)\.woff2\)', block)
    if not f or f.group(1) not in keep: return ''
    name = f.group(1)
    b64 = base64.b64encode(open(f'package/dist/fonts/{name}.woff2','rb').read()).decode()
    return re.sub(r'src:[^;}]+', f'src:url(data:font/woff2;base64,{b64}) format("woff2")', block)
css = re.sub(r'@font-face\{[^}]*\}', rep, css)
t = open('template.html').read()
import io
from PIL import Image
_im = Image.open('../logo_truong.png').convert('RGBA'); _im.thumbnail((160, 160))
_buf = io.BytesIO(); _im.save(_buf, 'PNG', optimize=True)
logo = base64.b64encode(_buf.getvalue()).decode()
t = t.replace('__LOGO__', 'data:image/png;base64,' + logo)
t = t.replace('__KATEXCSS__', css).replace('__DATA__', open('data.json').read())
# Nhúng KaTeX để công thức hiển thị cả khi không có Internet (bộ cài Windows/macOS)
kx = open('package/dist/katex.min.js', encoding='utf-8').read().replace('</script', '<\\/script')
t = t.replace('<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.js"></script>', '<script>' + kx + '</script>')
t = t.replace("<script>if(!window.katex)document.write('<script src=\"https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js\"><\\/script>');</script>", '')
t = t.replace("katex.render(s, el, {throwOnError:false, displayMode:false})", "katex.render(s, el, {throwOnError:false, displayMode:false, strict:'ignore'})")
open('../tu_lanh_inverter.html','w').write(t)
print(len(t)//1024, 'KB')
