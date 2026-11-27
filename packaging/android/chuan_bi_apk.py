"""Chuẩn bị dự án Android (Capacitor) cho ứng dụng HTML AGVC.

  python chuan_bi_apk.py web                      – tạo www/ (trang ứng dụng + phông chữ nhúng sẵn, chạy không cần Internet)
  python chuan_bi_apk.py android --version 1.10  – sau "npx cap add android": biểu tượng, màn hình chờ, tên, phiên bản

Mặc định đóng gói AGVC_MoPhongTinhNhietLuong; đổi bằng --app <thư mục> --html <tệp>.
"""
import argparse, re, shutil
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WWW, RES = HERE / "www", HERE / "android" / "app" / "src" / "main" / "res"
FONTS = [("barlow-condensed", ["600", "700"]), ("be-vietnam-pro", ["400", "500", "600", "700"])]
NEN = (238, 241, 246)          # màu nền trang (--bg)


def lam_web(app, html, ten):
    if WWW.exists():
        shutil.rmtree(WWW)
    (WWW / "fonts").mkdir(parents=True)
    css = []
    for font, weights in FONTS:
        goc = HERE / "node_modules" / "@fontsource" / font
        for w in weights:
            for blk in re.findall(r"@font-face\s*{[^}]*}", (goc / f"{w}.css").read_text(encoding="utf-8")):
                m = re.search(r"url\(\./files/([^)]+?\.woff2)\)", blk)
                shutil.copy(goc / "files" / m.group(1), WWW / "fonts" / m.group(1))
                css.append(re.sub(r"src:[^;]*;", f"src: url(fonts/{m.group(1)}) format('woff2');", blk))
    (WWW / "fonts.css").write_text("\n".join(css), encoding="utf-8")
    s = (ROOT / app / html).read_text(encoding="utf-8")
    s = re.sub(r'<link rel="preconnect"[^>]*>\s*', "", s)
    s = re.sub(r'<link href="https://fonts\.googleapis\.com[^>]*>', '<link rel="stylesheet" href="fonts.css">', s)
    s = re.sub(r"@import url\('https://fonts\.googleapis\.com[^)]*\);", "", s)
    assert "fonts.googleapis" not in s, "còn liên kết Google Fonts"
    # tên hiển thị của bản Android (tiêu đề trang, thanh tên, tiêu đề chính, chân trang)
    s, n = re.subn(r"Mô phỏng tính nhiệt lượng", ten, s)
    print(f"đổi tên hiển thị thành '{ten}':", n, "chỗ")
    (WWW / "index.html").write_text(s, encoding="utf-8")
    print("www/ sẵn sàng:", len(css), "khối @font-face")


def logo(app):
    return Image.open(ROOT / app / "logo_truong.png").convert("RGBA")


def dan(nen, lg, ti_le):
    W, H = nen.size
    k = int(min(W, H) * ti_le)
    l = lg.resize((k, k), Image.LANCZOS)
    nen.alpha_composite(l, ((W - k) // 2, (H - k) // 2))
    return nen


def lam_android(app, version, ten):
    lg = logo(app)
    for d, n in {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}.items():
        thu_muc = RES / f"mipmap-{d}"
        # biểu tượng cũ (Android < 8): ô vuông bo góc trắng; biểu tượng tròn
        vuong = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        ImageDraw.Draw(vuong).rounded_rectangle((0, 0, n - 1, n - 1), radius=n // 6, fill="white")
        dan(vuong, lg, 0.84).save(thu_muc / "ic_launcher.png")
        tron = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        ImageDraw.Draw(tron).ellipse((0, 0, n - 1, n - 1), fill="white")
        dan(tron, lg, 0.80).save(thu_muc / "ic_launcher_round.png")
        # biểu tượng thích ứng (Android 8+): lớp trước 108 dp, logo nằm trong vùng an toàn 66 dp
        f = n * 108 // 48
        dan(Image.new("RGBA", (f, f), (0, 0, 0, 0)), lg, 0.60).save(thu_muc / "ic_launcher_foreground.png")
    for vec in (RES / "drawable-v24").glob("ic_launcher_foreground.xml"):
        vec.unlink()
    (RES / "values" / "ic_launcher_background.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#FFFFFF</color>\n</resources>\n',
        encoding="utf-8")
    for sp in RES.glob("drawable*/splash.png"):
        im = Image.open(sp)
        dan(Image.new("RGBA", im.size, NEN + (255,)), lg, 0.32).convert("RGB").save(sp)
    # tên ứng dụng
    st = RES / "values" / "strings.xml"
    s = st.read_text(encoding="utf-8")
    for k in ("app_name", "title_activity_main"):
        s = re.sub(rf'(<string name="{k}">)[^<]*(</string>)', rf"\g<1>{ten}\g<2>", s)
    st.write_text(s, encoding="utf-8")
    # phiên bản: 1.10 → versionCode 11000, 1.10.2 → 11002
    so = [int(x) for x in re.findall(r"\d+", version)][:3] + [0, 0, 0]
    code = so[0] * 10000 + so[1] * 100 + so[2]
    g = HERE / "android" / "app" / "build.gradle"
    s = g.read_text(encoding="utf-8")
    s = re.sub(r"versionCode \d+", f"versionCode {max(code, 1)}", s)
    s = re.sub(r'versionName "[^"]*"', f'versionName "{version}"', s)
    g.write_text(s, encoding="utf-8")
    print(f"android/ đã chỉnh: biểu tượng, màn hình chờ, tên '{ten}', phiên bản {version} ({code})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("buoc", choices=["web", "android"])
    ap.add_argument("--app", default="AGVC_MoPhongTinhNhietLuong")
    ap.add_argument("--html", default="tinh_nhiet_luong.html")
    ap.add_argument("--version", default="1.0")
    ap.add_argument("--ten", default="HVAC-Calculator")
    a = ap.parse_args()
    lam_web(a.app, a.html, a.ten) if a.buoc == "web" else lam_android(a.app, a.version, a.ten)
