"""Texture chi tiết: vân vải, da, mặt đồng hồ, màn điện thoại, trời đêm phản chiếu, đường ướt, nổi khối mặt tiền."""
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

G = Path(__file__).parent.parent
RA = G / "tex_game" / "that"
rng = np.random.default_rng(4)


def nhieu(n, o):
    a = Image.fromarray((rng.random((o, o)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)
    return np.asarray(a, np.float32) / 255


def phap_tuyen(cao, manh, ten):
    dx = (np.roll(cao, -1, 1) - np.roll(cao, 1, 1)) * manh
    dy = (np.roll(cao, -1, 0) - np.roll(cao, 1, 0)) * manh
    n = np.stack([-dx, dy, np.ones_like(cao)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)).save(RA / ten)


def chu(co):
    return ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", co)


n = 256
y, x = np.mgrid[0:n, 0:n] / n
vai = (np.sin(x * math.tau * 64) * np.sin(y * math.tau * 64)) * 0.35 + nhieu(n, 128) * 0.4 + nhieu(n, 12) * 1.6
phap_tuyen(vai, 1.6, "vai_n.png")
phap_tuyen(nhieu(n, 80) + nhieu(n, 30) * 0.8, 2.2, "da_n.png")

# mặt đồng hồ 0..80
a = Image.new("RGB", (512, 512), (214, 208, 188))
d = ImageDraw.Draw(a)
d.ellipse((6, 6, 506, 506), outline=(30, 30, 30), width=10)
for v in range(0, 81, 5):
    g = math.radians(210 - v * 3)
    u = (math.cos(g), -math.sin(g))
    r0 = 196 if v % 20 == 0 else 214
    d.line((256 + u[0] * r0, 256 + u[1] * r0, 256 + u[0] * 236, 256 + u[1] * 236), fill=(25, 25, 25), width=9 if v % 20 == 0 else 4)
    if v % 20 == 0:
        d.text((256 + u[0] * 156, 256 + u[1] * 156), str(v), font=chu(46), fill=(20, 20, 20), anchor="mm")
d.text((256, 190), "km/h", font=chu(30), fill=(60, 60, 60), anchor="mm")
d.rectangle((186, 330, 326, 376), fill=(28, 28, 28))
d.text((256, 353), "048213", font=chu(32), fill=(225, 225, 225), anchor="mm")
d.arc((50, 50, 462, 462), -10, 30, fill=(170, 30, 20), width=16)
a.save(RA / "dong_ho.png")

# màn điện thoại: bản đồ đêm
a = Image.new("RGB", (264, 480), (14, 24, 34))
d = ImageDraw.Draw(a)
for i in range(34):
    p = rng.integers(0, 480, 2)
    q = (p[0] + rng.integers(-120, 120), p[1]) if i % 2 else (p[0], p[1] + rng.integers(-150, 150))
    d.line((int(p[0]), int(p[1]), int(q[0]), int(q[1])), fill=(38, 58, 74), width=int(rng.integers(3, 9)))
d.line((132, 440, 132, 290, 190, 290, 190, 150, 100, 150, 100, 70), fill=(40, 200, 130), width=12, joint="curve")
d.rectangle((0, 0, 264, 52), fill=(8, 130, 80))
d.text((132, 26), "ĐANG GIAO", font=chu(24), fill=(255, 255, 255), anchor="mm")
d.rectangle((0, 416, 264, 480), fill=(10, 16, 22))
a.save(RA / "dien_thoai.png")

# trời đêm thành phố để kim loại, sơn, đường ướt có cái mà phản chiếu
h, w = 256, 512
t = np.linspace(0, 1, h)[:, None]
troi = np.zeros((h, w, 3), np.float32)
troi[:] = np.array([0.075, 0.11, 0.17])
troi += np.exp(-((t - 0.5) / 0.09) ** 2)[..., None] * np.array([0.16, 0.12, 0.10])
troi[int(h * 0.56):] *= 0.6
a = Image.fromarray((np.clip(troi, 0, 1) * 255).astype(np.uint8))
d = ImageDraw.Draw(a)
mau = [(255, 180, 90), (255, 60, 150), (70, 200, 255), (255, 240, 200), (110, 255, 120)]
for i in range(170):
    px, py = int(rng.integers(0, w)), int(rng.normal(h * 0.46, 12))
    r = int(rng.integers(1, 4))
    d.rectangle((px, py, px + r, py + r * 2), fill=mau[int(rng.integers(0, 5))])
for i in range(9):
    px = int(rng.integers(0, w))
    d.ellipse((px, 40, px + 16, 56), fill=(255, 205, 130))
a.filter(ImageFilter.GaussianBlur(1.2)).save(RA / "troi.png")

# đường ướt: độ nhám (vũng nước bóng) và mặt sần
n = 512
vung = np.clip((nhieu(n, 6) * 0.7 + nhieu(n, 20) * 0.3 - 0.52) * 7, 0, 1)
nham = 0.66 - vung * 0.46 + (nhieu(n, 200) - 0.5) * 0.2 * (1 - vung)
Image.fromarray((np.clip(nham, 0.03, 1) * 255).astype(np.uint8)).save(RA / "duong_r.png")
phap_tuyen((nhieu(n, 256) * 0.7 + nhieu(n, 90) * 0.8) * (1 - vung * 0.93), 2.4, "duong_n.png")
den = np.asarray(Image.open(G / "tex_game" / "duong.jpg").convert("L").resize((n, n)), np.float32) / 255
hat = den * (1 - vung * 0.12) * 1.15 + (rng.random((n, n)) > 0.985) * 0.16 * (1 - vung)
Image.fromarray((np.clip(hat, 0, 1) * 255).astype(np.uint8)).convert("RGB").save(RA / "duong.jpg", quality=90)

# nổi khối cho mặt tiền nhà
for i in range(4):
    l = Image.open(G / "tex" / "pho" / f"nha{i}.jpg").convert("L").resize((512, 680)).filter(ImageFilter.GaussianBlur(0.8))
    phap_tuyen(np.asarray(l, np.float32) / 255, 5.0, f"nha{i}_n.png")

# vệt loang của đèn trên đường ướt và quầng sáng
y, x = np.mgrid[0:256, 0:128].astype(np.float32)
vx = np.exp(-(((x - 64) / 26) ** 2)) * np.exp(-(((y - 128) / 70) ** 2))
soc = 0.55 + 0.45 * np.asarray(Image.fromarray((rng.random((90, 6)) * 255).astype(np.uint8)).resize((128, 256), Image.BICUBIC), np.float32) / 255
Image.fromarray(np.dstack([np.full((256, 128, 3), 255), np.clip(vx * soc * 255, 0, 255)]).astype(np.uint8), "RGBA").save(RA / "vet.png")
y, x = np.mgrid[0:128, 0:128].astype(np.float32)
r = np.hypot(x - 64, y - 64) / 64
q = np.clip(np.exp(-r * r * 9) * 0.9 + np.exp(-r * r * 60), 0, 1) * np.clip(1 - r, 0, 1)
Image.fromarray(np.dstack([np.full((128, 128, 3), 255), q * 255]).astype(np.uint8), "RGBA").save(RA / "quang.png")
print("ok", len(list(RA.iterdir())))

# bóng: tròn mềm dưới chân; dáng người ngồi xe đổ dài (đầu ảnh = xa nhất)
y, x = np.mgrid[0:128, 0:128].astype(np.float32)
r = np.hypot(x - 64, y - 64) / 64
Image.fromarray(np.dstack([np.zeros((128, 128, 3)), np.clip((1 - r) * 1.9, 0, 1) * 235]).astype(np.uint8), "RGBA").save(RA / "bong_tron.png")
a = Image.new("L", (256, 512), 0)
d = ImageDraw.Draw(a)
d.ellipse((108, 400, 148, 508), fill=255)                          # bánh sau
d.rounded_rectangle((88, 300, 168, 450), 30, fill=255)             # thân xe, yên
d.polygon([(90, 330), (60, 420), (84, 440), (112, 350)], fill=255)  # chân
d.polygon([(166, 330), (196, 420), (172, 440), (144, 350)], fill=255)
d.polygon([(84, 320), (60, 170), (100, 132), (156, 132), (196, 170), (172, 320)], fill=255)   # lưng, vai
d.line((66, 178, 30, 228, 58, 270), fill=255, width=28, joint="curve")   # tay
d.line((190, 178, 226, 228, 198, 270), fill=255, width=28, joint="curve")
d.line((24, 250, 232, 250), fill=255, width=14)                    # ghi đông
for cx in (26, 230):
    d.line((cx, 250, cx, 196), fill=255, width=7)
    d.ellipse((cx - 20, 176, cx + 20, 204), fill=255)              # gương
d.rectangle((114, 110, 142, 140), fill=255)
d.ellipse((90, 20, 166, 118), fill=255)                            # mũ bảo hiểm
a = np.asarray(a.filter(ImageFilter.GaussianBlur(5)), np.float32)
Image.fromarray(np.dstack([np.zeros((512, 256, 3)), a]).astype(np.uint8), "RGBA").save(RA / "bong_nguoi.png")

# nắp cống gang: vành, gân, lỗ móc
a = Image.new("RGB", (256, 256), (92, 84, 74))
d = ImageDraw.Draw(a)
for r, w, c in ((126, 10, (52, 47, 42)), (112, 5, (130, 120, 104)), (84, 4, (48, 43, 38)), (40, 4, (125, 114, 98))):
    d.ellipse((128 - r, 128 - r, 128 + r, 128 + r), outline=c, width=w)
for i in range(16):
    g = i * math.tau / 16
    d.line((128 + 46 * math.cos(g), 128 + 46 * math.sin(g), 128 + 78 * math.cos(g), 128 + 78 * math.sin(g)), fill=(128, 116, 100), width=9)
for x0 in (104, 138):
    d.rounded_rectangle((x0, 122, x0 + 14, 134), 5, fill=(15, 13, 11))
m = Image.new("L", (256, 256), 0)
ImageDraw.Draw(m).ellipse((3, 3, 253, 253), fill=255)
a.putalpha(m)
a.save(RA / "nap.png")
