"""Ảnh mẫu + texture cảnh đường (Cloudflare)."""
from pathlib import Path
import tao_anh as A

K = "narrow Vietnamese city alley (hem Saigon) at 2am, wet asphalt, shuttered shopfronts, tangled power lines, dim yellow street lamps, a few neon signs, thin fog"
C = " Photorealistic, high detail, no people, no readable text."
T = " Flat texture photographed straight on, even lighting, no perspective, no text."
ANH = {
    "d_hem": f"{K}, one point perspective looking down the alley." + C,
    "d_xe": "First person view riding an old Vietnamese underbone motorbike (Honda Wave) at night, handlebars, round speedometer, mirrors, hands on grips, phone holder showing a map, dark alley ahead." + C,
    "tx_nha": "Front facade of a narrow old Vietnamese tube house at night, closed corrugated rolling shutter on ground floor, balcony with iron bars and one dim window upstairs, peeling paint, full facade fills the frame." + T,
    "tx_nha2": "Front facade of an old Vietnamese shop house, green wooden shutters, small red altar light, air conditioner, laundry on balcony, full facade fills the frame." + T,
    "tx_duong": "Wet cracked asphalt road surface seen from directly above, seamless." + T,
}
ra = Path(__file__).parent.parent / "anh_mau"
token = A.chay.doc_token()
for ten, p in ANH.items():
    anh = A.chay.tao(p, token)
    if anh:
        (ra / f"{ten}.jpg").write_bytes(anh)
    print("ok" if anh else "hong", ten)
