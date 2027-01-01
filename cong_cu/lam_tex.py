"""Làm texture hành lang từ ảnh mẫu: thêm ố bẩn, dịu màu."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

G = Path(__file__).parent.parent
rng = np.random.default_rng(4)


def nhieu(n, o):
    a = Image.fromarray((rng.random((o, o)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)
    return np.asarray(a, np.float32) / 255


def lam(ten, sang=1.0, xam=0.0, ban=0.3, mau_ban=(0.45, 0.36, 0.22)):
    a = np.asarray(Image.open(G / "anh_mau" / f"{ten}.jpg").convert("RGB").resize((1024, 1024)), np.float32) / 255
    l = a @ np.array([0.3, 0.59, 0.11], np.float32)
    a = a * (1 - xam) + l[..., None] * xam
    m = nhieu(1024, 6) * 0.5 + nhieu(1024, 19) * 0.3 + nhieu(1024, 90) * 0.2
    m = np.clip((m - 0.42) * 3, 0, 1)[..., None] * ban
    a = a * (1 - m) + a * np.array(mau_ban, np.float32) * m
    Image.fromarray((np.clip(a * sang, 0, 1) * 255).astype(np.uint8)).save(G / "tex" / "hl" / f"{ten}.jpg", quality=88)


lam("tx_tuong", sang=0.70, ban=0.42)
lam("tx_duoi", sang=0.62, xam=0.15, ban=0.7, mau_ban=(0.35, 0.3, 0.22))
lam("tx_nen", sang=0.55, xam=0.45, ban=0.75, mau_ban=(0.3, 0.26, 0.18))
lam("tx_go", sang=0.85, ban=0.4)
lam("tx_tran", sang=0.46, xam=0.45, ban=0.5)
lam("tx_giay", sang=0.8, ban=0.5)
