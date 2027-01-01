"""Texture phố: mặt tiền từ ảnh mẫu (làm tối, ố), mặt đường ướt vẽ bằng nhiễu."""
from pathlib import Path
import numpy as np
from PIL import Image

G = Path(__file__).parent.parent
rng = np.random.default_rng(9)


def nhieu(n, o):
    a = Image.fromarray((rng.random((o, o)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)
    return np.asarray(a, np.float32) / 255


for i, ten in enumerate(["tx_nha", "tx_nha2", "tx_nha3", "tx_nha4"]):
    a = np.asarray(Image.open(G / "anh_mau" / f"{ten}.jpg").convert("RGB").resize((768, 1024)), np.float32) / 255
    a = a * (0.85 if ten != "tx_nha2" else 0.65)
    m = np.clip((nhieu(1024, 9)[:, :768] * 0.6 + nhieu(1024, 40)[:, :768] * 0.4 - 0.45) * 2.5, 0, 1)[..., None]
    a *= 1 - m * 0.45
    Image.fromarray((a * 255).astype(np.uint8)).save(G / "tex" / "pho" / f"nha{i}.jpg", quality=86)

n = 512
d = 0.16 + (nhieu(n, 256) - 0.5) * 0.14 + (nhieu(n, 24) - 0.5) * 0.08
d *= 1 - np.clip((nhieu(n, 7) - 0.55) * 4, 0, 1) * 0.45          # vũng nước sẫm
d *= 1 - np.clip(1 - np.abs(nhieu(n, 11) - 0.5) * 60, 0, 1) * 0.5  # vết nứt
Image.fromarray((np.clip(d, 0, 1) * 255).astype(np.uint8)).convert("RGB").save(G / "tex" / "pho" / "duong.jpg", quality=88)
