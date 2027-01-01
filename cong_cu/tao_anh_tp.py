"""Ảnh mẫu các khu thành phố đêm (Cloudflare)."""
from pathlib import Path
import tao_anh as A

C = " Vietnam, 2am, cinematic, photorealistic, wet road, thin fog, no people, no readable text."
ANH = {
    "k_neon": "Wide city boulevard with neon shop signs, trees along the sidewalk, median with flowers, distant tall apartment blocks." + C,
    "k_cho": "Closed night market street with striped canvas stalls, hanging bare bulbs, crates, baskets, plastic stools." + C,
    "k_cau": "Old steel bridge over a dark river, orange sodium lamps, railings, city lights far away." + C,
    "k_mo": "Lonely rural road beside a Vietnamese cemetery with white tombs and incense, banyan trees, rice fields, one dim lamp." + C,
    "k_nga_tu": "Empty crossroads with blinking yellow traffic light, roadside votive offerings burning on the sidewalk." + C,
}
ra = Path(__file__).parent.parent / "anh_mau"
token = A.chay.doc_token()
for ten, p in ANH.items():
    anh = A.chay.tao(p, token)
    if anh:
        (ra / f"{ten}.jpg").write_bytes(anh)
    print("ok" if anh else "hong", ten)
