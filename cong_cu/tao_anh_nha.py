from pathlib import Path
import tao_anh as A
T = " Flat texture photographed straight on, even lighting, no perspective, the facade fills the whole frame."
ANH = {
    "tx_nha3": "Front facade of a narrow old Vietnamese concrete house at night, rusty blue rolling shutter, small balcony with potted plants, stained yellow wall, windows dark." + T,
    "tx_nha4": "Front facade of an old Saigon apartment house at night, iron collapsible gate, barred windows upstairs with one warm light, water stained grey wall, electric meters." + T,
}
token = A.chay.doc_token()
for ten, p in ANH.items():
    anh = A.chay.tao(p, token)
    if anh:
        (Path(__file__).parent.parent / "anh_mau" / f"{ten}.jpg").write_bytes(anh)
    print("ok" if anh else "hong", ten)
