"""Ảnh mẫu qua Cloudflare Workers AI (token đọc từ CF_API_TOKEN).  python tao_anh.py [tên...]"""
import sys
from pathlib import Path

sys.path.insert(0, r"D:\2D\TuTien\cong_cu\tao_anh")
import chay

M = ("Asian female ghost, very long straight black wet hair hanging over her face, pale grey skin, dirty white long nightgown, "
     "thin bony arms and legs, long dark fingernails")
C = " Photorealistic horror game character, high detail, no text."
ANH = {
    "ma_bo_truoc": f"{M}, crawling on all fours in a spider-walk, elbows and knees bent sharply upward, head twisted upside down, seen from the front, full body, dim old apartment corridor with flickering fluorescent light." + C,
    "ma_bo_ngang": f"{M}, crawling on all fours in a spider-walk, back arched, joints bent the wrong way, full body side view, plain dark grey studio background." + C,
    "ma_dung": f"{M}, standing upright, head tilted unnaturally to one side, full body front view, plain dark grey studio background, character reference sheet." + C,
}
if __name__ == "__main__":
    ra = Path(__file__).parent.parent / "anh_mau"
    token = chay.doc_token()
    for ten, p in ANH.items():
        if sys.argv[1:] and ten not in sys.argv[1:]:
            continue
        anh = chay.tao(p, token)
        if anh:
            (ra / f"{ten}.jpg").write_bytes(anh)
        print("ok" if anh else "hong", ten)
