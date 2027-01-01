# Vân bề mặt cũ kỹ cho 10 nơi mới. Chạy: python tex_vung.py  -> tex/vung/*.jpg (nhúng vào glb), tex_game/vung/*.jpg (mặt nền)
import os, re
import numpy as np
from PIL import Image

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = 512
rng = np.random.default_rng(7)


def nhieu(tan, x=1.0, y=1.0):
    """nhiễu lặp khít, tan = số đốm trên một cạnh; x, y kéo giãn."""
    fx = np.fft.fftfreq(N) * N * x
    fy = np.fft.fftfreq(N) * N * y
    r = np.sqrt(fx[None, :] ** 2 + fy[:, None] ** 2)
    a = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * np.exp(-((r / tan) ** 2))))
    return (a - a.mean()) / (a.std() + 1e-9)


def fbm():
    return (nhieu(4) + 0.6 * nhieu(14) + 0.35 * nhieu(48) + 0.2 * nhieu(160)) / 1.5


def muot(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def pha(anh, mau, k):
    return anh + (np.array(mau, float)[None, None, :] - anh) * k[..., None]


def nen(mau, sai=0.08):
    a = np.ones((N, N, 3)) * np.array(mau, float)[None, None, :]
    return a * (1 + sai * fbm())[..., None]


yy, xx = np.mgrid[0:N, 0:N] / N


def van(kieu, mau):
    a = nen(mau)
    if kieu == "vua":                                   # tường vữa: ố, bong tróc, nước mưa chảy, nứt
        a = pha(a, (0.28, 0.24, 0.18), muot(0.5, 1.8, fbm()) * 0.55)
        troc = muot(1.25, 1.4, fbm())
        a = pha(a, (0.42, 0.27, 0.2), troc * 0.75)
        a = pha(a, (0.75, 0.73, 0.66), muot(1.1, 1.25, fbm()) * (1 - troc) * 0.25)
        a = pha(a, (0.1, 0.09, 0.07), muot(0.6, 2.2, nhieu(34, 1.0, 9.0)) * muot(-0.3, 1.2, nhieu(6)) * 0.5)
        nut = np.exp(-(nhieu(9) / 0.035) ** 2) * muot(0.4, 1.4, nhieu(5))
        a = pha(a, (0.08, 0.07, 0.06), nut * 0.7)
    elif kieu in ("gach", "ngoi"):
        hang, cot = (12, 6) if kieu == "gach" else (9, 10)
        v = yy * hang
        u = xx * cot + (np.floor(v) % 2) * 0.5
        o = (np.floor(v) * 31 + np.floor(u) % cot * 17).astype(int) % 64
        a = a * (0.75 + 0.5 * rng.random(64)[o])[..., None]
        if kieu == "gach":
            mach = 1 - muot(0.03, 0.09, np.minimum(v % 1, 1 - v % 1) * 1.0) * muot(0.01, 0.045, np.minimum(u % 1, 1 - u % 1))
            a = pha(a, (0.5, 0.47, 0.42), mach * 0.8)
        else:
            cong = np.sin((u % 1) * np.pi)
            a = a * (0.45 + 0.65 * cong)[..., None]
            a = a * (0.55 + 0.45 * muot(0.0, 0.35, v % 1))[..., None]
        a = pha(a, (0.13, 0.17, 0.08), muot(0.7, 1.7, fbm()) * 0.6)
    elif kieu == "ton":                                  # tôn gợn sóng rỉ
        a = a * (0.75 + 0.3 * np.sin(xx * 2 * np.pi * 14))[..., None]
        gi = muot(0.3, 1.4, fbm() + 0.6 * nhieu(30, 1.0, 8.0))
        a = pha(a, (0.36, 0.16, 0.06), gi * 0.85)
        a = pha(a, (0.1, 0.05, 0.03), muot(1.3, 2.0, fbm()) * 0.7)
    elif kieu == "go":
        tam = np.floor(xx * 5).astype(int)
        a = a * (0.8 + 0.4 * rng.random(5)[tam])[..., None]
        tho = np.sin((nhieu(3, 6.0, 1.0) * 2.2 + xx * 60) * 2.0)
        a = a * (1 + 0.16 * tho + 0.1 * nhieu(120, 6.0, 1.0))[..., None]
        khe = 1 - muot(0.01, 0.05, np.minimum(xx * 5 % 1, 1 - xx * 5 % 1))
        a = pha(a, (0.04, 0.03, 0.02), khe * 0.85)
        a = pha(a, (0.35, 0.33, 0.28), muot(0.9, 1.8, fbm()) * 0.4)
    elif kieu == "da":
        v = yy * 5
        u = xx * 3 + (np.floor(v) % 2) * 0.5
        o = (np.floor(v) * 7 + np.floor(u) % 3).astype(int) % 32
        a = a * (0.8 + 0.4 * rng.random(32)[o])[..., None] * (1 + 0.14 * nhieu(90))[..., None]
        mach = 1 - muot(0.02, 0.07, np.minimum(v % 1, 1 - v % 1)) * muot(0.01, 0.04, np.minimum(u % 1, 1 - u % 1))
        a = pha(a, (0.1, 0.1, 0.08), mach * 0.75)
        a = pha(a, (0.16, 0.25, 0.09), muot(0.4, 1.4, fbm()) * 0.75)
        a = pha(a, (0.6, 0.62, 0.5), muot(1.5, 2.0, fbm()) * 0.4)
    elif kieu == "son":                                  # sơn cũ: xước, rỉ, bạc màu
        a = pha(a, (0.75, 0.72, 0.66), muot(0.4, 2.0, fbm()) * 0.22)
        a = pha(a, (0.33, 0.15, 0.06), muot(1.35, 1.65, fbm() + 0.3 * nhieu(60)) * 0.9)
        a = pha(a, (0.8, 0.8, 0.76), muot(2.2, 3.0, nhieu(90, 0.15, 1.0)) * 0.4)
        a = pha(a, (0.08, 0.07, 0.05), muot(0.8, 2.4, nhieu(30, 1.0, 10.0)) * 0.35)
    elif kieu == "la":
        a = a * (1 + 0.35 * nhieu(40) + 0.25 * nhieu(130))[..., None]
    return a


def luu(a, thu_muc, ten):
    os.makedirs(os.path.join(GOC, thu_muc), exist_ok=True)
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(GOC, thu_muc, ten + ".jpg"), quality=88)


# tên vật liệu trong dung_vung.py -> kiểu vân; màu lấy đúng theo file đó
KIEU = {"trang": "vua", "vang_tuong": "vua", "gach": "gach", "ngoi": "ngoi", "ton": "ton", "go": "go", "go_do": "son", "da": "da",
        "reu": "la", "xanh": "son", "la": "la", "do": "son", "cam": "son", "xanh_la": "son"}
src = open(os.path.join(GOC, "cong_cu", "dung_vung.py"), encoding="utf-8").read()
for ten, mau in re.findall(r'm\("(\w+)", \(([^)]*)\)', src):
    if ten in KIEU:
        luu(van(KIEU[ten], [float(v) for v in mau.split(",")]), "tex/vung", ten)

# ---------- mặt nền
a = van("vua", (0.23, 0.23, 0.22))                       # bê tông tấm
khe = 1 - muot(0.004, 0.012, np.minimum(xx * 2 % 1, 1 - xx * 2 % 1)) * muot(0.004, 0.012, np.minimum(yy * 2 % 1, 1 - yy * 2 % 1))
luu(pha(a, (0.07, 0.07, 0.06), khe * 0.8), "tex_game/vung", "nen_be")
a = van("gach", (0.34, 0.16, 0.11))                      # sân gạch rêu
luu(pha(a, (0.1, 0.14, 0.07), muot(0.2, 1.6, fbm()) * 0.6), "tex_game/vung", "nen_gach")
a = nen((0.2, 0.15, 0.1), 0.22)                          # đất nện, sỏi
a = pha(a, (0.5, 0.46, 0.4), muot(2.0, 2.6, nhieu(110)) * 0.8)
a = pha(a, (0.08, 0.06, 0.04), muot(0.5, 1.8, fbm()) * 0.6)
a = pha(a, (0.13, 0.17, 0.07), muot(1.1, 1.8, fbm()) * muot(0.0, 1.0, nhieu(100)) * 0.8)
luu(a, "tex_game/vung", "nen_dat")
luu(van("go", (0.27, 0.18, 0.11)), "tex_game/vung", "nen_van")
a = nen((0.11, 0.11, 0.12), 0.12) * (1 + 0.2 * nhieu(180))[..., None]      # nhựa vá, nứt
a = pha(a, (0.05, 0.05, 0.055), muot(1.0, 1.15, fbm()) * 0.8)
a = pha(a, (0.02, 0.02, 0.02), np.exp(-(nhieu(7) / 0.03) ** 2) * muot(0.2, 1.2, nhieu(4)) * 0.9)
luu(a, "tex_game/vung", "nen_nhua")
print("xong")
