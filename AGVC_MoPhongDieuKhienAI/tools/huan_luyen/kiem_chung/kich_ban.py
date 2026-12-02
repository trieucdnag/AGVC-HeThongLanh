"""Kịch bản dùng chung cho đối chiếu Python – JS."""
PHONG = dict(dien_tich=16, so_nguoi=2, cach_nhiet="Trung bình", nang=True, tn_max=36.0, bien_thien=True,
             t_dau=31.0, rh_dau=70, gio_dau=9)
# (thời điểm s, lệnh remote)
LENH = [(0, dict(on=True, mode="cool", tset=25, fan="auto")),
        (3 * 3600, dict(on=True, mode="cool", tset=27, fan="auto")),
        (5 * 3600, dict(on=True, mode="cool", tset=27, fan="cao")),
        (6 * 3600, dict(on=True, mode="cool", tset=24, fan="auto", eco=True)),
        (7 * 3600, dict(on=True, mode="dry", tset=24, fan="auto")),
        (8 * 3600, dict(on=False, mode="dry", tset=24, fan="auto"))]
TONG_S = 9 * 3600
