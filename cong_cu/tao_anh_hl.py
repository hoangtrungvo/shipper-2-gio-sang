"""Ảnh mẫu + texture hành lang (Cloudflare)."""
import sys
from pathlib import Path
import tao_anh as A

K = "old run-down Vietnamese apartment block (chung cu cu Saigon) corridor at night"
C = " Photorealistic, high detail, no people, no text."
T = " Flat seamless tileable texture, photographed straight on, even lighting, no shadows, no perspective, no objects, no text."
ANH = {
    "hl_mau": f"{K}, peeling cream and teal painted walls, wooden doors with rusty iron security gates, electric meters and tangled wires, potted plants, plastic stools, shoe rack, red altar light, flickering fluorescent tube." + C,
    "hl_mau2": f"{K}, long narrow corridor seen in one point perspective, iron grille doors, laundry, incense burning in a tin can, stained cement tile floor, green light." + C,
    "tx_tuong": "Old cream painted plaster wall, peeling paint, water stains, mould, cracks." + T,
    "tx_duoi": "Old dark teal green painted wall, scuffed, flaking paint, grime." + T,
    "tx_nen": "Vietnamese vintage encaustic cement floor tiles, faded geometric flower pattern, grid of 4 by 4 tiles, worn and dirty." + T,
    "tx_go": "Old dark brown wooden planks, vertical grain, worn varnish, scratches." + T,
    "tx_tran": "Stained white concrete ceiling, yellow brown water damage patches, peeling." + T,
    "tx_giay": "Red Vietnamese paper talisman sheet with black brush strokes, old wrinkled paper, flat, fills the whole frame.",
}
ra = Path(__file__).parent.parent / "anh_mau"
token = A.chay.doc_token()
for ten, p in ANH.items():
    if sys.argv[1:] and ten not in sys.argv[1:]:
        continue
    anh = A.chay.tao(p, token)
    if anh:
        (ra / f"{ten}.jpg").write_bytes(anh)
    print("ok" if anh else "hong", ten)
