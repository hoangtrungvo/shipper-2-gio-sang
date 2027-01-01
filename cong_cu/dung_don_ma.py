# Đồ cho ba tình huống ma khi giao đơn. Chạy: blender -b -P dung_don_ma.py
# Mặt trước quay về -Y (Godot +Z), gốc ở chân món đó.
import os
DAY = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(DAY, "dung_pho.py"), encoding="utf-8").read()
__file__ = os.path.join(DAY, "dung_pho.py")
exec(src[:src.index("# ---------- nhà ống")])

DA_NG = vl("dm_da", (0.78, 0.72, 0.66), 0.8, phat=0.12)
TOC = vl("dm_toc", (0.03, 0.025, 0.03), 0.6)
AO_BA = vl("dm_ao", (0.80, 0.80, 0.76), 0.85, phat=0.16)
QUAN = vl("dm_quan", (0.16, 0.14, 0.20), 0.9, phat=0.05)
NON = vl("dm_non", (0.78, 0.66, 0.38), 0.85, phat=0.14)
DEP = vl("dm_dep", (0.55, 0.08, 0.08), 0.6, phat=0.1)
DO = vl("dm_do", (0.75, 0.07, 0.05), 0.7, phat=1.6)
VANG = vl("dm_vang", (1.0, 0.75, 0.15), 0.5, phat=2.0)
SANG = vl("dm_sang", (1.0, 0.80, 0.45), 0.5, phat=2.6)
LUA = vl("dm_lua", (1.0, 0.45, 0.08), 0.8, phat=5.0)
GIAY = vl("dm_giay", (0.80, 0.62, 0.20), 0.6, phat=0.25)
GO_SON = vl("dm_goson", (0.35, 0.07, 0.04), 0.4, phat=0.04)
XE = vl("dm_xe", (0.10, 0.36, 0.34), 0.5, phat=0.06)
KIEN = vl("dm_kien", (0.55, 0.72, 0.70), 0.2, 0.5, phat=0.5)
DONG_T = vl("dm_dong", (0.55, 0.40, 0.16), 0.35, 0.8, phat=0.05)
TRANG = vl("dm_trang", (0.9, 0.9, 0.86), 0.5, phat=0.25)

# ---------- người đứng đợi: áo bà ba, nón lá, một tay vẫy
exec(open(os.path.join(DAY, "nguoi_3d.py"), encoding="utf-8").read())
d = than_nguoi(AO_BA, DA_NG, QUAN, tay=[None, ((0.4, -0.08, 1.24), (0.36, -0.17, 1.52))])
khuon_mat(d, DA_NG, TOC, "dai")
ong((d[0], d[1] + 0.01, d[2] + 0.08), (d[0], d[1] + 0.01, d[2] + 0.25), 0.3, NON, r2=0.004, canh=40)
for r, z in ((0.24, 0.115), (0.16, 0.165), (0.08, 0.214)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.004, major_segments=40, minor_segments=5, location=(d[0], d[1] + 0.01, d[2] + z))
    o = bpy.context.object; o.data.materials.append(GO); parts.append(o)
gop("nguoi")

# ---------- cọc biển sạp số 7
ong((0, 0, 0), (0, 0, 2.15), 0.028, GO, canh=6)
hop((0.62, 0.06, 0.62), (0, 0, 2.4), DO, 0.03)
hop((0.52, 0.07, 0.52), (0, 0, 2.4), NHUA, 0.02)
chu("7", (0, -0.045, 2.39), 0.52, VANG)
chu("SẠP", (0, -0.045, 2.82), 0.17, VANG)
cau((0, 0, 1.75), 0.11, DO, 1, 1, 1.25, phan=2)
for z in (1.62, 1.88):
    ong((0, 0, z - 0.015), (0, 0, z + 0.015), 0.065, VANG, canh=10)
gop("bien_7")

# ---------- xe hủ tiếu gõ (dài theo X, khách đứng phía -Y)
hop((1.9, 0.75, 0.55), (0, 0, 0.66), XE, 0.04)
hop((1.98, 0.84, 0.07), (0, 0, 0.97), GO, 0.02)
for x in (-0.68, 0.68):
    ong((x, -0.40, 0.3), (x, -0.34, 0.3), 0.3, CAO_SU, canh=16)
    ong((x, -0.42, 0.3), (x, -0.40, 0.3), 0.09, CROM, canh=10)
    ong((x, 0.34, 0.3), (x, 0.40, 0.3), 0.3, CAO_SU, canh=16)
ong((0.95, 0, 0.8), (1.35, 0, 0.95), 0.022, SAT, canh=6)
# tủ kính: hủ tiếu, trứng, rau
hop((1.05, 0.5, 0.04), (-0.35, 0, 1.03), TRANG)
for x in (-0.87, 0.17):
    for y in (-0.25, 0.25):
        ong((x, y, 1.0), (x, y, 1.48), 0.018, CROM, canh=6)
hop((1.1, 0.56, 0.035), (-0.35, 0, 1.49), CROM, 0.008)
hop((1.0, 0.015, 0.012), (-0.35, -0.26, 1.27), KIEN)
for i in range(6):
    cau((-0.76 + i * 0.16, -0.08, 1.11), 0.075, TRANG if i % 3 else VANG, 1, 1, 0.6, phan=2)
    cau((-0.74 + i * 0.16, 0.12, 1.09), 0.06, LA if i % 2 else DO, 1, 1, 0.6, phan=1)
hop((0.95, 0.1, 0.05), (-0.35, 0.18, 1.445), SANG)
# nồi nước lèo
ong((0.55, 0.02, 1.0), (0.55, 0.02, 1.38), 0.25, CROM, canh=16)
ong((0.55, 0.02, 1.38), (0.55, 0.02, 1.42), 0.27, CROM, r2=0.2, canh=16)
cau((0.55, 0.02, 1.45), 0.035, NHUA, phan=1)
for i in range(3):
    ong((0.9, -0.22, 1.0 + i * 0.07), (0.9, -0.22, 1.06 + i * 0.07), 0.055, TRANG, r2=0.085, canh=12)
# mái và bảng hiệu
for x in (-0.92, 0.92):
    ong((x, 0.3, 1.0), (x, 0.3, 2.15), 0.022, SAT, canh=6)
hop((2.15, 0.95, 0.07), (0, 0.05, 2.18), GO_SON, 0.02)
hop((1.75, 0.05, 0.36), (0, -0.43, 2.02), DO, 0.02)
chu("HỦ TIẾU GÕ", (0, -0.47, 2.01), 0.23, VANG)
for x in (-1.0, 1.0):
    ong((x, -0.4, 2.15), (x, -0.4, 1.95), 0.004, NHUA, canh=4)
    cau((x, -0.4, 1.82), 0.11, DO, 1, 1, 1.25, phan=2)
gop("xe_hu_tieu")
# ghế đẩu + hai thanh gõ
hop((0.3, 0.3, 0.05), (0, 0, 0.32), vl("dm_ghe", (0.08, 0.25, 0.55), 0.45, phat=0.08), 0.014)
for sx in (-1, 1):
    for sy in (-1, 1):
        ong((sx * 0.11, sy * 0.11, 0.31), (sx * 0.16, sy * 0.16, 0), 0.017, vl("dm_ghe"), canh=5)
for i in (-1, 1):
    ong((-0.1, i * 0.035, 0.37), (0.1, i * 0.035, 0.37), 0.016, GO, canh=6)
gop("ghe_go")

# ---------- bàn thờ dưới gốc đa
for x in (-0.6, 0.6):
    for y in (-0.22, 0.22):
        hop((0.08, 0.08, 0.7), (x, y, 0.35), GO_SON, 0.01)
hop((1.45, 0.6, 0.07), (0, 0, 0.73), GO_SON, 0.015)
hop((1.25, 0.02, 0.35), (0, -0.29, 0.53), DO, 0.008)
chu("福", (0, -0.305, 0.53), 0.22, VANG)
ong((0, 0.05, 0.76), (0, 0.05, 0.93), 0.09, DONG_T, r2=0.14, canh=14)
for x in (-0.04, 0, 0.04):
    ong((x, 0.05, 0.9), (x * 1.8, 0.05, 1.27), 0.006, DEP, canh=4)
    cau((x * 1.8, 0.05, 1.28), 0.016, LUA, phan=1)
for x in (-0.5, 0.5):
    ong((x, 0.05, 0.76), (x, 0.05, 1.05), 0.03, DO, canh=8)
    ong((x, 0.05, 1.05), (x, 0.05, 1.18), 0.028, LUA, r2=0.0, canh=8)
for i, x in enumerate((-0.28, 0.28)):
    ong((x, -0.08, 0.765), (x, -0.08, 0.79), 0.12, TRANG, canh=12)
    for j in range(5):
        cau((x + rng.uniform(-0.06, 0.06), -0.08 + rng.uniform(-0.05, 0.05), 0.83), 0.045, [VANG, DO, LA][(i + j) % 3], phan=1)
gop("ban_tho")
# xấp giấy tiền
for i in range(9):
    hop((0.34, 0.2, 0.014), (0, 0, 0.008 + i * 0.015), GIAY, rz=rng.uniform(-0.15, 0.15))
hop((0.07, 0.215, 0.15), (0, 0, 0.07), DO)
gop("giay")
# đèn lồng đỏ treo (gốc ở chỗ treo)
ong((0, 0, 0), (0, 0, -0.25), 0.005, NHUA, canh=4)
cau((0, 0, -0.45), 0.18, DO, 1, 1, 1.15, phan=2)
for z in (-0.25, -0.65):
    ong((0, 0, z - 0.025), (0, 0, z + 0.025), 0.1, VANG, canh=12)
for i in range(5):
    ong((-0.04 + i * 0.02, 0, -0.67), (-0.05 + i * 0.025, 0, -0.88), 0.005, VANG, canh=4)
gop("long_den")

to_bui(0.7)
bpy.ops.export_scene.gltf(filepath=os.path.join(GOC, "mo_hinh", "don_ma.glb"), export_format="GLB", export_vertex_color="ACTIVE")
for i, o in enumerate(bpy.context.scene.objects):
    o.location = (i * 3.0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(GOC, "blender", "don_ma.blend"))
print("KQ", [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in bpy.context.scene.objects])
