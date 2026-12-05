"""Remote hồng ngoại máy điều hòa Inverter (component hai chiều st.components.v2).

Giao diện remote gửi tên phím về Python; Python đổi trạng thái remote trong session_state và tính lại trạng thái
hệ thống ở chế độ vận hành Auto.
"""
from __future__ import annotations

import re
from pathlib import Path

_TPL = (Path(__file__).parent / "remote_template.html").read_text(encoding="utf-8")
CSS = re.search(r"<style>(.*?)</style>", _TPL, re.S).group(1)
JS = re.search(r"<script>(.*?)</script>", _TPL, re.S).group(1)

MODE = ["cool", "dry", "fan"]
QUAT = ["auto", "thap", "vua", "cao"]
MAC_DINH = dict(rm_mode="cool", rm_quat="auto", rm_turbo=False, rm_eco=False, rm_sleep=False, rm_swing=True)


def nhan_phim(ss, k: str) -> str:
    """Áp dụng một phím remote lên session_state ss. Trả về thông báo ngắn."""
    bao = ""
    if ss.che_do_ht != "Auto":
        ss.che_do_ht = "Auto"
        ss.chay = True
        bao = "Remote: hệ thống chuyển sang chế độ vận hành Auto. "
        if k == "nguon":
            return bao + "Máy BẬT."
    if k == "nguon":
        ss.chay = not ss.chay
        if not ss.chay:
            ss.rm_turbo = ss.rm_sleep = False
        return bao + ("Máy BẬT." if ss.chay else "Máy TẮT.")
    if not ss.chay:                       # máy tắt: remote chỉ nhận phím ON/OFF
        return bao + "Máy đang tắt – nhấn ON/OFF để bật."
    if k == "mode":
        ss.rm_mode = MODE[(MODE.index(ss.rm_mode) + 1) % len(MODE)]
        if ss.rm_mode != "cool":
            ss.rm_turbo = False
        if ss.rm_mode == "fan":
            ss.rm_sleep = False
    elif k == "fan":
        ss.rm_quat = QUAT[(QUAT.index(ss.rm_quat) + 1) % len(QUAT)]
        ss.rm_turbo = False
    elif k in ("len", "xuong") and ss.rm_mode != "fan":
        ss.t_dat = float(min(30.0, max(16.0, round(ss.t_dat) + (1 if k == "len" else -1))))
    elif k == "swing":
        ss.rm_swing = not ss.rm_swing
    elif k == "sleep" and ss.rm_mode != "fan":
        ss.rm_sleep = not ss.rm_sleep
        if ss.rm_sleep:
            ss.rm_turbo = False
    elif k == "turbo" and ss.rm_mode == "cool":
        ss.rm_turbo = not ss.rm_turbo
        if ss.rm_turbo:
            ss.rm_sleep = ss.rm_eco = False
    elif k == "eco" and ss.rm_mode != "fan":
        ss.rm_eco = not ss.rm_eco
        if ss.rm_eco:
            ss.rm_turbo = False
    return bao


def du_lieu(ss) -> dict:
    return dict(on=bool(ss.chay and ss.che_do_ht == "Auto"), auto=ss.che_do_ht == "Auto", mode=ss.rm_mode,
                tset=float(ss.t_dat), fan=ss.rm_quat, turbo=bool(ss.rm_turbo), eco=bool(ss.rm_eco),
                sleep=bool(ss.rm_sleep), swing=bool(ss.rm_swing))
