# Cảnh của 10 nơi mới. Chạy: blender -b -P dung_vung.py -> mo_hinh/vung.glb
# Mặt trước mỗi món quay về -Y (Godot +Z).
import os
DAY = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(DAY, "dung_pho.py"), encoding="utf-8").read()
__file__ = os.path.join(DAY, "dung_pho.py")
exec(src[:src.index("# ---------- nhà ống")])

import bmesh
from mathutils import noise

CO_VAN = {}          # vật liệu có vân -> (mét mỗi ô vân)
PHANG = {}           # vật liệu có vân -> bản sơn trơn (cho xe, ghe: giữ nguyên)
O_VAN = {"trang": 3.0, "vang_tuong": 3.0, "gach": 1.5, "ngoi": 1.5, "ton": 1.6, "go": 1.5, "go_do": 1.6, "da": 2.2,
         "reu": 1.0, "xanh": 2.2, "la": 0.8, "do": 2.2, "cam": 2.4, "xanh_la": 2.2}


def m(ten, mau, nham=0.85, kim=0.0, phat=0.0):
    mat_ = vl("v_" + ten, mau, nham, kim, phat=phat)
    if ten in O_VAN:
        nt = mat_.node_tree
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(GOC, "tex", "vung", ten + ".jpg"))
        nt.links.new(t.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
        CO_VAN[mat_] = O_VAN[ten]
        PHANG[mat_] = vl("v_tron_" + ten, mau, nham, kim)
    return mat_

TRANG = m("trang", (0.72, 0.74, 0.72))
VANG_T = m("vang_tuong", (0.62, 0.5, 0.25))
GACH = m("gach", (0.42, 0.2, 0.14))
NGOI = m("ngoi", (0.4, 0.13, 0.08), 0.7)
TON = m("ton", (0.35, 0.38, 0.4), 0.45, 0.6)
GO2 = m("go", (0.3, 0.19, 0.11))
GO_D = m("go_do", (0.28, 0.07, 0.05), 0.35)
DA = m("da", (0.36, 0.37, 0.34), 0.95)
REU = m("reu", (0.16, 0.24, 0.12), 0.95)
TOI = m("toi", (0.025, 0.028, 0.035), 0.3)
DEN = m("den", (0.05, 0.05, 0.055), 0.6)
XANH = m("xanh", (0.06, 0.25, 0.42), 0.4)
LA_C = m("la", (0.08, 0.2, 0.07))
DO = m("do", (0.62, 0.07, 0.05), 0.5)
CAM = m("cam", (0.85, 0.42, 0.05), 0.5)
VANG = m("vang", (0.9, 0.68, 0.1), 0.35, 0.5)
XLA = m("xanh_la", (0.07, 0.35, 0.2), 0.4)
CUA_V = m("cua_vang", (1.0, 0.76, 0.42), 0.5, phat=2.2)
CUA_X = m("cua_xanh", (0.6, 0.85, 0.9), 0.5, phat=1.6)
DO_S = m("do_sang", (1.0, 0.08, 0.05), 0.5, phat=4.0)
VAI = [DO, XANH, TRANG, VANG_T, LA_C]


def so_cua(x0, x1, nx, z0, dz, nz, y, sang=0.25, mat_sang=CUA_V, co=(0.9, 1.15)):
    for i in range(nx):
        x = x0 + (x1 - x0) * (i + 0.5) / nx
        for k in range(nz):
            z = z0 + k * dz
            hop((co[0] + 0.16, 0.08, co[1] + 0.16), (x, y, z), TRANG)
            hop((co[0], 0.1, co[1]), (x, y - 0.01, z), mat_sang if rng.random() < sang else TOI)
            hop((0.05, 0.13, co[1]), (x, y - 0.02, z), SAT)


def mai(w, d, z, cao, mat_, x=0.0, y=0.0, cong=False):
    """mái hai dốc, sống mái chạy theo X."""
    a = math.atan2(cao, d / 2)
    dai = math.hypot(cao, d / 2) + 0.25
    for s in (-1, 1):
        hop((w, dai, 0.12), (x, y + s * d / 4, z + cao / 2), mat_, rx=-s * a)
        for i in range(int(w / 0.45)):
            xx = x - w / 2 + 0.25 + i * 0.45
            ong((xx, y + s * (d / 2 + 0.1), z - 0.04), (xx, y, z + cao + 0.1), 0.05, mat_, canh=6)
        if cong:
            for e in (-1, 1):
                ong((x + e * w / 2, y + s * d / 2, z), (x + e * (w / 2 + 0.9), y + s * (d / 2 + 0.5), z + 0.7), 0.14, mat_, r2=0.02, canh=8)
    ong((x - w / 2, y, z + cao + 0.1), (x + w / 2, y, z + cao + 0.1), 0.13, mat_)


def banh(x, y, z, r, day=0.22, huong="x"):
    rot = (0, math.pi / 2, 0) if huong == "x" else (math.pi / 2, 0, 0)
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r * 0.28, location=(x, y, z), rotation=rot)
    o = bpy.context.object; o.data.materials.append(CAO_SU); parts.append(o)
    d = (day / 2, 0, 0) if huong == "x" else (0, day / 2, 0)
    ong((x - d[0], y - d[1], z), (x + d[0], y + d[1], z), r * 0.5, CROM)


def ong_nuoc(x, y, cao):
    ong((x, y, 0), (x, y, cao), 0.055, TON, canh=8)
    for z in (0.5, cao / 2, cao - 0.3):
        ong((x, y - 0.01, z), (x, y - 0.01, z + 0.08), 0.075, SAT, canh=8)


def may_lanh(x, y, z):
    hop((0.8, 0.32, 0.55), (x, y - 0.16, z), TRANG, 0.04)
    ong((x - 0.14, y - 0.33, z), (x - 0.14, y - 0.34, z), 0.21, DEN, canh=16)
    for k in range(6):
        hop((0.22, 0.02, 0.025), (x + 0.22, y - 0.33, z - 0.18 + k * 0.07), SAT)


def chan_song(x, y, z, w, h):
    for i in range(int(w / 0.16) + 1):
        ong((x - w / 2 + i * 0.16, y, z - h / 2), (x - w / 2 + i * 0.16, y, z + h / 2), 0.011, SAT, canh=4)
    for e in (-1, 1):
        ong((x - w / 2, y, z + e * h / 2), (x + w / 2, y, z + e * h / 2), 0.016, SAT, canh=4)


def to_giay(x, y, z, w, h, mat_=None):
    hop((w, 0.012, h), (x, y, z), mat_ or TRANG, ry=rng.uniform(-0.08, 0.08))
    for k in range(int(h / 0.07) - 1):
        hop((w * rng.uniform(0.5, 0.85), 0.006, 0.018), (x, y - 0.009, z + h / 2 - 0.08 - k * 0.07), DEN)


# ---------- bệnh viện
hop((24, 5, 12), (0, 0, 6), TRANG)
for k in range(4):
    hop((24.4, 5.4, 0.18), (0, 0, 3.0 * (k + 1)), DA)
so_cua(-11.5, 11.5, 10, 4.6, 3.0, 3, -2.5, 0.3, CUA_X)
so_cua(-11.5, -3, 4, 1.4, 3.0, 1, -2.5, 0.2, CUA_X)
so_cua(3, 11.5, 4, 1.4, 3.0, 1, -2.5, 0.2, CUA_X)
hop((5, 0.12, 2.6), (0, -2.52, 1.3), m("kinh", (0.35, 0.55, 0.6), 0.3, phat=0.45))
for x in (-1.25, 0, 1.25):
    hop((0.08, 0.16, 2.6), (x, -2.55, 1.3), SAT)
hop((7, 2.4, 0.25), (0, -3.6, 2.95), DA)
for x in (-3.2, 3.2):
    ong((x, -4.6, 0), (x, -4.6, 2.85), 0.13, TRANG)
hop((2.0, 0.15, 0.65), (0, -2.6, 13.0), DO_S)
hop((0.65, 0.15, 2.0), (0, -2.6, 13.0), DO_S)
for i in range(10):
    x = -11.5 + 23 * (i + 0.5) / 10
    for k in range(3):
        hop((1.35, 0.22, 0.09), (x, -2.58, 4.6 + k * 3.0 - 0.68), DA)
        if rng.random() < 0.28:
            may_lanh(x + 0.15, -2.5, 4.6 + k * 3.0 - 1.15)
for x in (-11.8, -7.1, 7.1, 11.8):
    ong_nuoc(x, -2.6, 12.0)
for i in range(9):
    hop((0.9, 0.9, 0.5), (-10 + i * 2.5, rng.uniform(-1, 1), 12.25), TON, 0.05)
for k in range(3):
    hop((6.2, 0.6, 0.1), (0, -4.9 - k * 0.5, 0.25 - k * 0.09), DA)
to_giay(-3.4, -2.55, 1.6, 0.75, 1.0)
to_giay(3.5, -2.55, 1.55, 0.9, 0.7, VANG_T)
gop("bv_nha")
hop((2.0, 3.4, 1.25), (0, 0.25, 1.25), TRANG, 0.14)
hop((1.95, 1.2, 1.0), (0, -1.9, 0.9), TRANG, 0.25)
hop((1.7, 0.08, 0.55), (0, -2.45, 1.15), TOI)
for s in (-1, 1):
    hop((0.06, 2.6, 0.22), (s * 1.02, 0.3, 1.2), DO)
    hop((0.07, 0.75, 0.55), (s * 1.0, -1.7, 1.2), TOI)
    for y in (-1.7, 1.25):
        banh(s * 0.98, y, 0.36, 0.28)
hop((1.1, 0.3, 0.16), (0, -1.3, 1.95), DO_S)
gop("bv_xe")
for i in range(4):
    x = -0.9 + i * 0.6
    hop((0.52, 0.5, 0.07), (x, 0, 0.46), XANH, 0.02)
    hop((0.52, 0.07, 0.5), (x, 0.28, 0.8), XANH, 0.02)
ong((-1.15, 0, 0.42), (1.15, 0, 0.42), 0.03, CROM)
for x in (-1.1, 1.1):
    ong((x, 0, 0), (x, 0, 0.42), 0.03, CROM)
ong((1.5, 0, 0), (1.5, 0, 1.9), 0.018, CROM)
hop((0.18, 0.05, 0.28), (1.5, 0, 1.75), CUA_X, 0.02)
hop((0.16, 0.12, 0.2), (-0.7, -0.1, 0.6), DO, 0.03)
for i in range(5):
    hop((0.2, 0.14, 0.004), (rng.uniform(-1, 1), rng.uniform(-0.7, -0.35), 0.01), TRANG, rz=rng.random() * 3)
gop("bv_ghe")

# ---------- xóm trọ
for i in range(4):
    x = -4.8 + i * 3.2
    hop((3.15, 3, 2.7), (x, 0, 1.35), [VANG_T, TRANG, DA, VANG_T][i])
    hop((1.0, 0.1, 2.05), (x - 0.65, -1.52, 1.02), [XANH, XLA, GO2, XANH][i])
    so_cua(x + 0.15, x + 1.35, 1, 1.5, 1, 1, -1.52, 0.5, CUA_V, (0.8, 0.8))
    hop((0.3, 0.06, 0.18), (x - 0.65, -1.6, 2.25), TRANG)
mai(13.2, 4.4, 2.7, 0.85, TON, y=-0.3)
for i in range(4):
    x = -4.8 + i * 3.2
    hop((1.2, 0.35, 0.12), (x - 0.65, -1.72, 0.06), DA, 0.02)
    chan_song(x + 0.75, -1.62, 1.5, 0.96, 0.9)
    hop((0.06, 0.05, 0.06), (x - 0.25, -1.6, 1.0), VANG)
    hop((0.34, 0.14, 0.44), (x + 1.45, -1.57, 1.75), TON, 0.02)
    ong((x + 1.45, -1.62, 1.97), (x + 1.45, -1.62, 2.7), 0.014, DEN, canh=5)
    for d in (-0.12, 0.08):
        hop((0.11, 0.25, 0.04), (x - 0.65 + d + rng.uniform(-0.2, 0.2), -1.9, 0.14), [XANH, DO, DEN][rng.randrange(3)], 0.015)
    if i % 2 == 0:
        ong((x + 1.2, -1.85, 0), (x + 1.2, -1.85, 0.34), 0.17, [DO, XANH][i // 2], r2=0.21, canh=14)
    to_giay(x + 0.15, -1.52, 1.15, 0.32, 0.42)
ong_nuoc(6.35, -1.6, 2.6)
for k in range(3):
    ong((-6.4, -1.66 - k * 0.02, 2.5 - k * 0.1), (6.4, -1.66, 2.42 - k * 0.12), 0.006, DEN, canh=4)
gop("tro_day")
for x in (-2.6, 2.6):
    ong((x, 0, 0), (x, 0, 2.3), 0.05, GO2)
ong((-2.6, 0, 2.2), (2.6, 0, 2.2), 0.008, SAT)
x = -2.2
while x < 2.2:
    w = rng.uniform(0.35, 0.7); h = rng.uniform(0.45, 1.05)
    hop((w, 0.035, h), (x + w / 2, 0, 2.17 - h / 2), VAI[rng.randrange(5)], 0.01)
    x += w + 0.14
gop("tro_phoi")
for x, y, s in ((0, 0, 1.0), (0.75, 0.15, 0.75), (-0.6, 0.3, 0.6)):
    cau((x, y, 0.42 * s), 0.38 * s, GACH, 1, 1, 1.1)
    ong((x, y, 0.75 * s), (x, y, 0.88 * s), 0.2 * s, GACH)
    ong((x, y, 0.88 * s), (x, y, 0.92 * s), 0.24 * s, GO2)
gop("lu")

# ---------- bến đò
for i in range(9):
    y = -2.8 + i * 0.7
    w = 1.7 * math.sin(math.pi * (i + 0.7) / 9.6)
    hop((w, 0.72, 0.14), (0, y, 0.18), GO2)
    for s in (-1, 1):
        hop((0.1, 0.74, 0.45), (s * w / 2, y, 0.4), GO_D)
ong((0, -3.1, 0.5), (0, -3.7, 1.15), 0.09, GO_D, r2=0.02)
for s in (-1, 1):
    cau((s * 0.22, -2.85, 0.55), 0.09, TRANG, 0.5, 1.3, 0.8)
    cau((s * 0.25, -2.94, 0.55), 0.04, DEN)
for k in range(7):
    a = math.pi * k / 6
    hop((0.42, 2.0, 0.07), (math.cos(a) * 0.72, 0.6, 0.55 + math.sin(a) * 0.9), TON, ry=a - math.pi / 2)
ong((0.3, 2.6, 0.4), (1.3, 4.2, 0.1), 0.035, GO2)
ong((0, -1.9, 0.3), (0, -1.9, 1.7), 0.035, GO2)
cau((0, -1.9, 1.85), 0.2, DO_S, 1, 1, 1.3)
hop((1.5, 0.05, 0.05), (0, -0.2, 0.62), CUA_V)
gop("ghe")
ong((0, 0, -0.6), (0, 0, 1.6), 0.11, GO2)
cau((0, 0, 1.8), 0.17, CUA_V, 1, 1, 1.35)
ong((0, 0, 2.02), (0, 0, 2.1), 0.14, GO_D)
gop("coc")
for x in (-1.7, 1.7):
    for y in (-1.3, 1.3):
        ong((x, y, 0), (x, y, 2.5), 0.09, GO2)
hop((3.6, 0.1, 1.5), (0, 1.35, 1.0), GO2)
hop((3.0, 0.55, 0.08), (0, 0.9, 0.5), GO_D)
mai(4.4, 3.6, 2.45, 1.0, NGOI)
cau((0, -1.3, 2.05), 0.2, DO_S, 1, 1, 1.25)
for k in range(16):
    x = -1.6 + k * 0.21
    ong((x, 1.28, 2.3), (x + 0.5, 1.28, 0.7), 0.006, SAT, canh=4)
    ong((x + 0.5, 1.28, 2.3), (x, 1.28, 0.7), 0.006, SAT, canh=4)
for i in range(4):
    cau((-1.2 + i * 0.75, 1.15, 0.72), 0.16, VANG_T if i % 2 else GO2, 1, 1, 0.8)
gop("choi")
for i in range(26):
    a = rng.uniform(0, 6.28); r = rng.uniform(0.4, 1.5); h = rng.uniform(1.4, 2.9)
    p0 = (rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), 0)
    p1 = (p0[0] + math.cos(a) * r * 0.35, p0[1] + math.sin(a) * r * 0.35, h * 0.75)
    p2 = (p0[0] + math.cos(a) * r, p0[1] + math.sin(a) * r, h)
    ong(p0, p1, 0.05, LA_C, r2=0.035, canh=5)
    ong(p1, p2, 0.09, LA_C, r2=0.0, canh=4)
gop("dua_nuoc")

# ---------- chùa hoang
hop((13, 7, 0.5), (0, 0, 0.25), DA)
hop((10, 5, 3.2), (0, 0.4, 2.1), VANG_T)
for x in (-5.6, -3.4, -1.2, 1.2, 3.4, 5.6):
    ong((x, -2.9, 0.5), (x, -2.9, 3.6), 0.17, GO_D)
for x, w in ((0, 1.9), (-3.0, 1.3), (3.0, 1.3)):
    hop((w, 0.12, 2.5), (x, -2.12, 1.75), GO_D)
    hop((0.05, 0.16, 2.5), (x, -2.14, 1.75), DEN)
hop((0.7, 0.1, 1.6), (0, -2.2, 1.4), CUA_V)
mai(13.4, 8.4, 3.6, 1.7, NGOI, cong=True)
hop((7, 3.6, 1.1), (0, 0, 5.6), VANG_T)
mai(9, 5.6, 6.1, 1.6, NGOI, cong=True)
cau((0, 0, 8.1), 0.28, VANG)
for i in range(40):
    cau((rng.uniform(-6.4, 6.4), -3.5, rng.uniform(0.05, 0.5)), rng.uniform(0.08, 0.25), REU, 1.4, 0.4, 0.8)
ong((0, -4.4, 0.0), (0, -4.4, 0.35), 0.35, DA, canh=10)
cau((0, -4.4, 0.75), 0.52, GO_D, 1, 1, 0.75)
ong((0, -4.4, 0.98), (0, -4.4, 1.12), 0.55, GO_D, canh=20)
for i in range(14):
    x, y = rng.uniform(-0.3, 0.3), -4.4 + rng.uniform(-0.2, 0.2)
    ong((x, y, 1.08), (x, y, 1.42 + rng.random() * 0.16), 0.008, GO, canh=4)
    cau((x, y, 1.5), 0.016, DO_S, phan=1)
for x in (-4.5, -2.3, 2.3, 4.5):
    ong((x, -2.95, 3.5), (x, -2.95, 2.95), 0.008, SAT, canh=4)
    cau((x, -2.95, 2.72), 0.24, DO, 1, 1, 1.15)
    ong((x, -2.95, 2.4), (x, -2.95, 2.5), 0.1, VANG, canh=10)
for x in (-1.2, 1.2):
    hop((0.28, 0.05, 2.3), (x, -3.09, 1.9), DO)
    for k in range(6):
        hop((0.15, 0.015, 0.22), (x, -3.125, 2.85 - k * 0.38), VANG, 0.03)
for k in range(2):
    hop((4.0 - k * 0.8, 0.55, 0.16), (0, -3.75 + k * 0.4, 0.08 + k * 0.17), DA, 0.02)
gop("chua")
z = 0.0
for k in range(5):
    w = 2.0 - k * 0.3
    hop((w, w, 0.9), (0, 0, z + 0.45), GACH)
    hop((w + 0.45, w + 0.45, 0.14), (0, 0, z + 0.97), REU if k % 2 else NGOI, 0.04)
    hop((w * 0.25, 0.08, 0.45), (0, -w / 2, z + 0.45), TOI)
    z += 1.04
ong((0, 0, z), (0, 0, z + 0.9), 0.2, DA, r2=0.0)
gop("thap")
for x in (-4.4, -2.1, 2.1, 4.4):
    hop((0.6, 0.6, 3.6 if abs(x) < 3 else 2.7), (x, 0, 1.8 if abs(x) < 3 else 1.35), VANG_T, 0.04)
    cau((x, 0, 3.85 if abs(x) < 3 else 2.95), 0.24, DA)
hop((4.8, 0.5, 0.55), (0, 0, 3.75), VANG_T)
mai(5.4, 1.5, 4.0, 0.6, NGOI, cong=True)
for s in (-1, 1):
    hop((1.8, 0.4, 0.4), (s * 3.25, 0, 2.6), VANG_T)
    mai(2.4, 1.1, 2.8, 0.4, NGOI, x=s * 3.25)
hop((1.9, 0.12, 0.5), (0, -0.33, 3.75), GO_D, 0.04)
for k in range(5):
    hop((0.2, 0.02, 0.24), (-0.66 + k * 0.33, -0.4, 3.75), VANG, 0.04)
for x in (-2.1, 2.1):
    hop((0.3, 0.04, 2.4), (x, -0.33, 1.7), DO)
    for k in range(6):
        hop((0.16, 0.012, 0.22), (x, -0.36, 2.65 - k * 0.4), VANG, 0.03)
for i in range(50):
    x = rng.choice((-4.4, -2.1, 2.1, 4.4)) + rng.uniform(-0.3, 0.3)
    cau((x, -0.3, rng.uniform(0.0, 0.7)), rng.uniform(0.05, 0.13), REU, 1, 0.4, 1.2, phan=2)
gop("tam_quan")
hop((1.4, 1.4, 0.5), (0, 0, 0.25), DA, 0.06)
cau((0, 0, 0.75), 0.62, DA, 1.15, 0.85, 0.5)
cau((0, 0.05, 1.25), 0.4, DA, 1.0, 0.75, 1.25)
cau((0, 0, 1.95), 0.26, REU)
cau((0, 0, 2.2), 0.09, REU)
for s in (-1, 1):
    ong((s * 0.4, 0, 1.4), (s * 0.18, -0.4, 0.95), 0.1, DA)
gop("tuong_da")

# ---------- trường học
for k in range(2):
    z = k * 3.2
    hop((18, 3.4, 3.0), (0, 1.0, z + 1.5), VANG_T)
    hop((18.6, 5.8, 0.18), (0, -0.1, z + 3.1), DA)
    for i in range(7):
        x = -9 + i * 3
        ong((x, -2.7, z), (x, -2.7, z + 3.0), 0.13, TRANG)
    for i in range(6):
        x = -7.5 + i * 3
        hop((0.95, 0.1, 2.1), (x - 0.75, -0.72, z + 1.05), XLA)
        so_cua(x + 0.1, x + 1.35, 1, z + 1.6, 1, 1, -0.72, 0.07)
    if k:
        ong((-9, -2.7, z + 1.0), (9, -2.7, z + 1.0), 0.04, SAT)
        for i in range(60):
            ong((-9 + i * 0.3, -2.7, z + 0.1), (-9 + i * 0.3, -2.7, z + 1.0), 0.012, SAT, canh=4)
mai(19, 6.4, 6.4, 1.5, NGOI)
hop((4.6, 0.12, 0.6), (0, -3.0, 6.0), TRANG)
for k in range(2):
    for i in range(6):
        x = -7.5 + i * 3
        chan_song(x + 0.72, -0.85, k * 3.2 + 1.6, 0.95, 1.15)
    for i in range(3):
        to_giay(-6 + i * 5.2 + rng.uniform(-0.5, 0.5), -0.75, k * 3.2 + 1.55, 0.9, 0.62, [TRANG, VANG_T, XLA][i])
for x in (-9.1, 9.1):
    ong_nuoc(x, -2.75, 6.4)
ong((-4.6, -2.95, 3.45), (-4.6, -2.95, 3.85), 0.16, VANG, r2=0.1, canh=12)
gop("truong")
hop((1.4, 1.4, 0.3), (0, 0, 0.15), DA)
ong((0, 0, 0.3), (0, 0, 6.2), 0.05, CROM)
cau((0, 0, 6.25), 0.09, VANG)
hop((0.75, 0.02, 0.5), (0.42, 0, 5.7), DO)
gop("cot_co")
for s in (-1, 1):
    ong((s * 1.5, -0.8, 0), (s * 1.5, 0, 2.4), 0.06, XANH)
    ong((s * 1.5, 0.8, 0), (s * 1.5, 0, 2.4), 0.06, XANH)
ong((-1.5, 0, 2.4), (1.5, 0, 2.4), 0.06, XANH)
for x, y in ((-0.6, 0.0), (0.6, -0.45)):
    for d in (-0.24, 0.24):
        ong((x + d, 0, 2.4), (x + d, y, 0.55), 0.008, SAT)
    hop((0.55, 0.22, 0.05), (x, y, 0.52), GO_D)
gop("xich_du")

# ---------- cây xăng hoang
for x in (-3.6, 3.6):
    ong((x, 0, 0), (x, 0, 4.2), 0.2, TRANG)
hop((10, 5.6, 0.6), (0, 0, 4.45), TRANG, 0.08)
hop((10.1, 5.7, 0.18), (0, 0, 4.35), DO)
for x in (-2.4, 2.4):
    hop((1.4, 0.5, 0.06), (x, 0, 4.12), CUA_X)
gop("mai_xang")
hop((1.3, 0.9, 0.2), (0, 0, 0.1), DA, 0.03)
hop((0.65, 0.45, 1.35), (0, 0, 0.88), DO, 0.06)
hop((0.45, 0.04, 0.35), (0, -0.24, 1.25), CUA_X)
hop((0.65, 0.46, 0.22), (0, 0, 1.68), TRANG, 0.04)
for s in (-1, 1):
    ong((s * 0.34, 0, 1.3), (s * 0.6, 0, 0.5), 0.025, DEN)
    ong((s * 0.6, 0, 0.5), (s * 0.4, -0.2, 0.9), 0.025, DEN)
gop("tru_bom")
hop((7, 3.4, 3.0), (0, 0, 1.5), TRANG)
hop((7.2, 3.6, 0.35), (0, 0, 3.15), DO)
hop((2.6, 0.08, 1.7), (-1.4, -1.72, 1.35), CUA_X)
for x in (-2.7, -1.4, -0.1):
    hop((0.06, 0.12, 1.7), (x, -1.74, 1.35), SAT)
hop((1.1, 0.08, 2.3), (1.9, -1.72, 1.15), TOI)
for i in range(6):
    ong((3.9 + (i % 2) * 0.62, -1.2 + i * 0.2, 0), (3.9 + (i % 2) * 0.62, -1.2 + i * 0.2, 0.85), 0.28, XANH if i % 3 else DO)
hop((1.6, 0.1, 0.5), (-1.4, -1.76, 2.6), XANH, 0.02)
to_giay(0.55, -1.75, 1.6, 0.55, 0.75)
may_lanh(2.9, -1.7, 2.4)
ong_nuoc(-3.4, -1.75, 3.0)
gop("nha_xang")

# ---------- bến xe
for s, mat_ in ((0, CAM),):
    hop((2.5, 8.6, 2.35), (0, 0, 1.75), mat_, 0.35)
    hop((2.54, 8.0, 0.28), (0, 0, 1.25), TRANG)
    for i in range(7):
        y = -3.3 + i * 1.1
        for x in (-1.27, 1.27):
            hop((0.04, 0.88, 0.75), (x, y, 2.2), CUA_V if rng.random() < 0.15 else TOI)
    hop((2.1, 0.06, 1.1), (0, -4.32, 2.1), TOI)
    hop((1.3, 0.08, 0.28), (0, -4.33, 2.82), CUA_V)
    for x in (-0.8, 0.8):
        cau((x, -4.3, 1.0), 0.17, CUA_V, 1, 0.4, 1)
    for x in (-1.2, 1.2):
        for y in (-2.9, 2.7):
            banh(x, y, 0.55, 0.43)
gop("xe_khach")
for x in (-3, 0, 3):
    ong((x, 0.9, 0), (x, 0.9, 2.9), 0.07, SAT)
hop((7, 2.4, 0.14), (0, 0.2, 2.95), TON, rx=0.08)
for x in (-1.5, 1.5):
    hop((2.4, 0.5, 0.08), (x, 0.6, 0.46), GO2)
    hop((2.4, 0.06, 0.4), (x, 0.86, 0.85), GO2)
    for e in (-1, 1):
        ong((x + e, 0.6, 0), (x + e, 0.6, 0.46), 0.04, SAT)
hop((2.2, 0.08, 1.1), (0, 0.95, 1.85), TRANG)
for k in range(5):
    hop((1.8, 0.03, 0.06), (0, 0.9, 1.45 + k * 0.2), DEN)
gop("nha_cho")

# ---------- ga xép
hop((2.6, 10, 2.5), (0, 0, 2.05), XLA, 0.25)
hop((2.3, 9.6, 0.5), (0, 0, 3.45), TON, 0.2)
for i in range(8):
    for x in (-1.32, 1.32):
        hop((0.04, 0.8, 0.8), (x, -4.0 + i * 1.15, 2.4), CUA_V if i == 5 else TOI)
hop((2.0, 9.0, 0.35), (0, 0, 0.65), SAT)
for x in (-1.05, 1.05):
    for y in (-3.8, -2.6, 2.6, 3.8):
        banh(x, y, 0.42, 0.34)
gop("tau")
for i in range(20):
    hop((2.2, 0.26, 0.1), (0, -5 + i * 0.52, 0.05), GO2)
for x in (-0.75, 0.75):
    hop((0.09, 10.4, 0.12), (x, 0, 0.16), CROM)
gop("ray")
hop((0.4, 0.4, 1.1), (0, 0, 0.55), DA)
for i in range(8):
    hop((0.6, 0.1, 0.12), (0.5 + i * 0.55, 0, 1.05 + i * 0.25), DO if i % 2 else TRANG, ry=-0.43)
cau((0, -0.22, 1.25), 0.11, DO_S)
gop("chan_tau")
hop((9, 4, 3.4), (0, 0, 1.7), VANG_T)
mai(9.8, 5.4, 3.4, 1.4, NGOI)
hop((1.4, 0.1, 2.4), (0, -2.02, 1.2), GO_D)
so_cua(-4, -1.2, 2, 1.7, 1, 1, -2.02, 0.4)
so_cua(1.2, 4, 2, 1.7, 1, 1, -2.02, 0.4)
cau((0, -2.1, 3.0), 0.38, TRANG, 1, 0.15, 1)
ong((0, -2.18, 3.0), (0.0, -2.18, 3.27), 0.015, DEN)
ong((0, -2.18, 3.0), (0.16, -2.18, 2.94), 0.015, DEN)
hop((3.2, 0.1, 0.55), (0, -2.1, 3.75), XANH, 0.03)
for k in range(9):
    hop((0.2, 0.02, 0.26), (-1.2 + k * 0.3, -2.17, 3.75), TRANG, 0.03)
to_giay(-0.95, -2.06, 1.6, 0.5, 0.75, VANG_T)
to_giay(0.95, -2.06, 1.6, 0.5, 0.75)
for x in (-4.4, 4.4):
    ong_nuoc(x, -2.08, 3.4)
for x, w, h in ((-3.5, 0.7, 0.45), (-3.4, 0.55, 0.35), (3.4, 0.8, 0.5)):
    hop((w, 0.35, h), (x, -2.4, h / 2 if w > 0.6 else 0.62), GO_D, 0.05)
    hop((0.22, 0.05, 0.08), (x, -2.4, (h if w > 0.6 else 0.8) + 0.04), DEN, 0.02)
gop("nha_ga")

# ---------- công viên trò chơi
R, Z = 6.0, 7.0
for s in (-1, 1):
    for x in (-3.2, 3.2):
        ong((x, s * 1.0, 0), (0, s * 0.6, Z), 0.16, XANH)
    for i in range(24):
        a, b = i / 24 * 6.283, (i + 1) / 24 * 6.283
        ong((math.cos(a) * R, s * 0.5, Z + math.sin(a) * R), (math.cos(b) * R, s * 0.5, Z + math.sin(b) * R), 0.06, DO, canh=6)
    for i in range(8):
        a = i / 8 * 6.283
        ong((0, s * 0.5, Z), (math.cos(a) * R, s * 0.5, Z + math.sin(a) * R), 0.035, TRANG, canh=5)
ong((0, -0.7, Z), (0, 0.7, Z), 0.3, VANG)
for i in range(8):
    a = i / 8 * 6.283
    x, z = math.cos(a) * R, Z + math.sin(a) * R
    hop((1.2, 0.95, 0.65), (x, 0, z - 0.85), [DO, VANG, XANH, XLA][i % 4], 0.22)
    ong((x, 0, z), (x, 0, z - 0.5), 0.03, SAT)
    cau((x, -0.56, z), 0.09, [CUA_V, CUA_X, DO_S, CUA_V][i % 4] if i % 3 else TOI)
gop("du_quay")
ong((0, 0, 0), (0, 0, 0.35), 3.2, GO_D, canh=24)
ong((0, 0, 0.35), (0, 0, 3.4), 0.22, VANG)
ong((0, 0, 3.4), (0, 0, 4.5), 3.6, DO, r2=0.05, canh=16)
for i in range(16):
    a = i / 16 * 6.283
    cau((math.cos(a) * 3.55, math.sin(a) * 3.55, 3.38), 0.08, CUA_V if i % 5 else TOI)
for i in range(6):
    a = i / 6 * 6.283
    x, y = math.cos(a) * 2.3, math.sin(a) * 2.3
    tx, ty = -math.sin(a), math.cos(a)
    mm = [TRANG, VANG_T, DEN][i % 3]
    ong((x, y, 0.35), (x, y, 3.4), 0.03, CROM)
    ong((x - tx * 0.4, y - ty * 0.4, 1.25), (x + tx * 0.4, y + ty * 0.4, 1.25), 0.24, mm)
    ong((x + tx * 0.35, y + ty * 0.35, 1.3), (x + tx * 0.62, y + ty * 0.62, 1.85), 0.13, mm)
    cau((x + tx * 0.72, y + ty * 0.72, 1.82), 0.15, mm, 1, 1, 0.8)
    for e in (-0.35, 0.3):
        ong((x + tx * e, y + ty * e, 1.15), (x + tx * (e + 0.15), y + ty * (e + 0.15), 0.6), 0.06, mm)
gop("ngua_go")
for x in (-0.45, 0.45):
    ong((x, 1.4, 0), (x, 0.9, 2.2), 0.05, XANH)
for i in range(7):
    ong((-0.45, 1.36 - i * 0.07, 0.28 * (i + 0.5)), (0.45, 1.36 - i * 0.07, 0.28 * (i + 0.5)), 0.025, CROM)
hop((0.95, 0.7, 0.08), (0, 0.65, 2.2), VANG)
hop((0.85, 3.0, 0.08), (0, -0.95, 1.2), CAM, rx=0.72)
for x in (-0.45, 0.45):
    hop((0.07, 3.0, 0.2), (x, -0.95, 1.3), DO, rx=0.72)
gop("cau_truot")

# ---------- trại hòm
def hom(o, rz=0.0):
    x, y, z = o
    c, s = math.cos(rz), math.sin(rz)
    for d, w, h in ((-0.75, 0.6, 0.55), (0.0, 0.78, 0.66), (0.72, 0.66, 0.6)):
        hop((0.76, w, h), (x + c * d, y + s * d, z + h / 2), GO_D, 0.08, rz=rz)
    hop((2.2, 0.28, 0.16), (x, y, z + 0.72), GO_D, 0.06, rz=rz)
    for d in (-1.14, 1.14):
        cau((x + c * d, y + s * d, z + 0.35), 0.12, VANG, 0.3, 1, 1)
hom((0, 0, 0.35))
for d in (-0.7, 0.7):
    hop((0.12, 0.9, 0.35), (d, 0, 0.17), GO2)
gop("quan_tai")
hop((10, 0.3, 3.4), (0, 1.8, 1.7), VANG_T)
for x in (-5, 0, 5):
    hop((0.3, 3.6, 3.4), (x, 0.1, 1.7), VANG_T)
mai(10.8, 4.8, 3.4, 1.1, NGOI)
for x in (-2.6, 2.6):
    for z in (0.35, 1.3, 2.25):
        hom((x, 0.6, z), rng.uniform(-0.05, 0.05))
    hop((4.4, 1.2, 0.06), (x, 0.6, 1.24), GO2)
    hop((4.4, 1.2, 0.06), (x, 0.6, 2.19), GO2)
    hop((0.7, 0.06, 0.12), (x, -1.5, 3.1), CUA_V)
hop((3.4, 0.12, 0.55), (0, -1.75, 3.6), GO_D, 0.04)
for k in range(9):
    hop((0.22, 0.02, 0.28), (-1.35 + k * 0.34, -1.82, 3.6), VANG, 0.04)
for x in (-4.6, -0.4, 0.4, 4.6):
    ong((x, -1.5, 3.3), (x, -1.5, 2.8), 0.006, SAT, canh=4)
    cau((x, -1.5, 2.6), 0.18, DO, 1, 1, 1.2)
for i in range(60):
    x, y = rng.uniform(-4.8, 4.8), rng.uniform(-2.6, -0.4)
    hop((0.09, 0.14, 0.003), (x, y, 0.008 + rng.random() * 0.01), VANG if i % 3 else TRANG, rz=rng.random() * 3)
gop("tiem_hom")
for s in (-1, 1):
    ong((s * 0.5, 0.1, 0), (0, 0.1, 1.7), 0.025, GO2)
for i in range(26):
    a = i / 26 * 6.283
    cau((math.cos(a) * 0.58, 0, 1.2 + math.sin(a) * 0.58), 0.13, LA_C, phan=2)
    cau((math.cos(a) * 0.43, -0.07, 1.2 + math.sin(a) * 0.43), 0.09, [TRANG, VANG, TRANG, DO][i % 4], phan=2)
hop((0.9, 0.03, 0.2), (0, -0.16, 1.2), TRANG, ry=0.3)
gop("vong_hoa")

# ---------- rác và đồ vứt
for i in range(110):
    x, y = rng.gauss(0, 0.7), rng.gauss(0, 0.5)
    hop((0.11, 0.07, 0.004), (x, y, 0.006 + rng.random() * 0.03), [GO2, REU, VANG_T, GO2][i % 4], rz=rng.random() * 3, rx=rng.uniform(-0.3, 0.3))
gop("rac_la")
for i in range(14):
    hop((rng.uniform(0.14, 0.3), rng.uniform(0.1, 0.22), 0.004), (rng.gauss(0, 0.8), rng.gauss(0, 0.6), 0.008 + i * 0.001), TRANG if i % 3 else VANG_T, rz=rng.random() * 3)
for i in range(5):
    x, y = rng.gauss(0, 0.6), rng.gauss(0, 0.5)
    ong((x, y, 0.045), (x + 0.16, y + rng.uniform(-0.08, 0.08), 0.045), 0.04, [XLA, XANH, DO][i % 3], canh=10)
gop("rac_giay")
for x, y, z, s in ((0, 0, 0.3, 0.6), (0.65, 0.1, 0.25, 0.5), (0.15, 0.02, 0.82, 0.44)):
    hop((s, s, s), (x, y, z), GO2, 0.015, rz=rng.uniform(-0.3, 0.3))
    for e in (-1, 1):
        hop((s + 0.03, 0.06, 0.07), (x, y - s / 2, z + e * s * 0.36), GO)
gop("thung_go")
for k, (x, y, z) in enumerate(((0, 0, 0.12), (0.03, 0.02, 0.35), (-0.02, 0, 0.58), (0.72, 0.1, 0.12))):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.115, major_segments=22, minor_segments=8, location=(x, y, z))
    o = bpy.context.object; o.data.materials.append(CAO_SU); parts.append(o)
gop("chong_lop")
for i in range(90):
    x, y = rng.gauss(0, 0.35), rng.gauss(0, 0.35)
    ong((x, y, 0), (x + rng.uniform(-0.12, 0.12), y + rng.uniform(-0.12, 0.12), rng.uniform(0.14, 0.42)), 0.012, LA_C, r2=0.0, canh=3)
gop("co_dai")

# ---------- chung
for x in (-2, 0, 2):
    hop((0.18, 0.18, 1.5), (x, 0, 0.75), DA, 0.02)
for z in (0.55, 1.15):
    hop((4.0, 0.06, 0.09), (0, 0, z), SAT)
for i in range(20):
    ong((-1.9 + i * 0.2, 0, 0.2), (-1.9 + i * 0.2, 0, 1.38), 0.015, SAT, canh=4)
gop("rao")
for x in (-5.0, 5.0):
    ong((x, 0, 0), (x, 0, 5.2), 0.17, SAT)
    cau((x, 0, 5.4), 0.22, CUA_V)
hop((10.4, 0.24, 1.15), (0, 0, 4.7), DEN, 0.05)
hop((10.6, 0.3, 0.08), (0, 0, 5.32), DO_S)
gop("cong_vao")

# ---------- vân theo mét, vết cũ theo đỉnh; xe và ghe giữ nguyên
XE = {"bv_xe", "xe_khach", "tau", "ghe"}
for ob in bpy.context.scene.objects:
    me = ob.data
    if ob.name in XE:
        for i, mt in enumerate(me.materials):
            if mt in PHANG:
                me.materials[i] = PHANG[mt]
        continue
    if ob.name not in ("rac_la", "rac_giay", "co_dai", "du_quay", "rao"):
        bm = bmesh.new(); bm.from_mesh(me)
        for lan in range(5):                              # chia cạnh dài để vết bẩn có chỗ đổ bóng
            dai = [e for e in bm.edges if e.calc_length() > 1.1]
            if not dai:
                break
            bmesh.ops.subdivide_edges(bm, edges=dai, cuts=1, use_grid_fill=True)
        bm.to_mesh(me); bm.free()
    uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for f in me.polygons:
        mt = me.materials[f.material_index]
        o_ = CO_VAN.get(mt, 2.0)
        n = f.normal
        for li in f.loop_indices:
            p = me.vertices[me.loops[li].vertex_index].co
            if abs(n.z) >= max(abs(n.x), abs(n.y)):
                uv.data[li].uv = (p.x / o_, p.y / o_)
            elif abs(n.x) > abs(n.y):
                uv.data[li].uv = (p.y / o_, p.z / o_)
            else:
                uv.data[li].uv = (p.x / o_, p.z / o_)
    a = me.color_attributes.new("cu", "FLOAT_COLOR", "POINT")
    nor = [v.normal.copy() for v in me.vertices]
    for i, v in enumerate(me.vertices):
        p = v.co
        k = 1.0
        k -= 0.38 * max(0.0, 1.0 - p.z / 1.3) ** 1.5                                   # chân tường ẩm
        k -= 0.22 * max(0.0, noise.noise(Vector((p.x * 2.6, p.y * 2.6, p.z * 0.35))))    # vệt nước chảy
        k -= 0.2 * max(0.0, noise.noise(p * 0.7 + Vector((9, 3, 1))))                    # mảng ố
        k -= 0.12 * max(0.0, -nor[i].z)
        k = max(0.4, k)
        reu = max(0.0, 1.0 - p.z / 0.9) * max(0.0, noise.noise(p * 3.0)) * 0.5
        a.data[i].color = (k * (1 - reu * 0.4), k, k * (0.96 - reu * 0.4), 1.0)
    me.color_attributes.active_color = a

bpy.ops.export_scene.gltf(filepath=os.path.join(GOC, "mo_hinh", "vung.glb"), export_format="GLB", export_vertex_color="ACTIVE", export_image_format="JPEG")
print("KQ", [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in bpy.context.scene.objects])
x = 0
for o in bpy.context.scene.objects:
    o.location = (x, 0, 0); x += o.dimensions.x + 2
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(GOC, "blender", "vung.blend"))
