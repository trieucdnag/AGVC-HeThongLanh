"""Dựng trang mô phỏng mo_hinh_kho_lanh.html từ template.html + nền bản vẽ BV-01 + số liệu data.json.
    python tools/gen.py      # (khi đổi mô hình tính) tính lại data.json
    python tools/build.py
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "mo_hinh_kho_lanh.html"


def main():
    t = (HERE / "template.html").read_text(encoding="utf-8")
    t = t.replace("/*NEN*/", (HERE / "nen.svg").read_text(encoding="utf-8"))
    t = t.replace("/*KICH_THUOC*/", (HERE / "kich_thuoc.svg").read_text(encoding="utf-8"))
    t = t.replace("/*DATA*/", (HERE / "data.json").read_text(encoding="utf-8"))
    # logo trường (như app tủ lạnh mono): thu nhỏ, nhúng base64 để chạy không cần Internet
    import base64
    import io
    from PIL import Image
    im = Image.open(HERE.parent / "logo_truong.png").convert("RGBA"); im.thumbnail((160, 160))
    buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
    t = t.replace("__LOGO__", "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode())
    html = ("<!doctype html>\n<html lang=\"vi\"><head><meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
            "<title>Mô phỏng mô hình kho lạnh – AGVC</title>\n"
            "<link href=\"https://fonts.googleapis.com/css2?family=Roboto+Condensed:wght@400;700&family=Barlow+Condensed:wght@500;600;700&family=JetBrains+Mono:wght@400;600&display=swap\" rel=\"stylesheet\">\n"
            "<style>html,body{margin:0;background:#eef1f4}</style></head><body>\n" + t + "\n</body></html>\n")
    OUT.write_text(html, encoding="utf-8")
    print(OUT, len(html) // 1024, "KB")


if __name__ == "__main__":
    main()
