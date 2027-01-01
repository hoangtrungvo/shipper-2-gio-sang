"""Tranh nền màn hình chính (Cloudflare)."""
from pathlib import Path
import tao_anh as A

C = " Rainy Vietnamese alley at 2am, neon reflections on wet asphalt, cinematic, photorealistic, moody teal and orange, no text, no letters, no signs with writing."
ANH = {
    "bia_1": "View from behind of a young motorbike delivery rider in a green raincoat and helmet with a delivery box, stopped on a scooter, looking down a long dark alley where a pale woman with long black hair stands far away under a flickering lamp, rider on the right third of the frame." + C,
    "bia_2": "Low angle of a scooter with a green delivery box parked under a single street lamp, its rider seen from behind, a faint ghostly white figure with long black hair deep in the dark alley, empty space on the left." + C,
}
ra = Path(__file__).parent.parent / "anh_mau"
token = A.chay.doc_token()
for ten, p in ANH.items():
    anh = A.chay.tao(p, token)
    if anh:
        (ra / f"{ten}.jpg").write_bytes(anh)
    print("ok" if anh else "hong", ten)
