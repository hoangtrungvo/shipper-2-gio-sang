# Đồ "phố đông": xe chạy, người khuya, gánh hàng, chó. Chạy ngầm: blender -b -P dung_dong.py
# Blender +Y = phía trước (Godot -Z). Màu tô vào đỉnh: mỗi món tối đa 2 bề mặt ("mo" thường, "sang" tự sáng).
import os
DAY = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(DAY, "dung_pho.py"), encoding="utf-8").read()
__file__ = os.path.join(DAY, "dung_pho.py")
exec(src[:src.index("# ---------- nhà ống")])


def _vl_mau(ten):
    m = bpy.data.materials.new(ten); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"
    nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    return m


MO, SG = _vl_mau("dong_mo"), _vl_mau("dong_sang")


def moi(ten, bm, mau):              # thay hàm moi của dung_pho: mau = (r, g, b) hoặc (r, g, b, "sang")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(ten); bm.to_mesh(me); bm.free()
    return _to_mau(ten, me, mau)


def _to_mau(ten, me, mau):
    me.materials.clear()
    me.materials.append(SG if len(mau) > 3 else MO)
    a = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    lin = (*[c ** 2.2 for c in mau[:3]], 1.0)
    for d in a.data:
        d.color = lin
    ob = bpy.data.objects.new(ten, me); bpy.context.scene.collection.objects.link(ob)
    parts.append(ob)
    return ob


def chu_mau(s, o, co, mau, lat=False):
    cu = bpy.data.curves.new("chu", "FONT"); cu.body = s; cu.size = co; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.resolution_u = 2
    ob = bpy.data.objects.new("chu", cu); bpy.context.scene.collection.objects.link(ob)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    me.transform(Matrix.Translation(o) @ Matrix.Rotation(math.pi if lat else 0.0, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X"))
    _to_mau("chu", me, mau)


DEN = (0.05, 0.05, 0.06)
THEP = (0.35, 0.36, 0.38)
DA = (0.68, 0.47, 0.34)
NON = (0.78, 0.66, 0.40)
PHA = (1.0, 0.95, 0.75, "s")
HAU = (1.0, 0.08, 0.05, "s")
AM = (1.0, 0.7, 0.3, "s")
KINH = (0.10, 0.16, 0.22)


def banh(x, y, r, day=0.11):
    ong((x - day / 2, y, r), (x + day / 2, y, r), r, DEN, canh=10)
    ong((x - day / 2 - 0.005, y, r), (x + day / 2 + 0.005, y, r), r * 0.45, THEP, canh=8)


# ---------- xe máy có người chạy, mặc áo mưa
def xe_may(ten, son, ao, mu, hang=False):
    for y in (-0.62, 0.62):
        banh(0, y, 0.31)
    hop((0.26, 0.9, 0.28), (0, -0.15, 0.60), son, 0.08)
    hop((0.28, 0.18, 0.62), (0, 0.38, 0.68), son, 0.06, rx=math.radians(-20))
    ong((0, 0.62, 0.33), (0, 0.42, 1.02), 0.04, THEP, canh=5)
    ong((-0.33, 0.40, 1.05), (0.33, 0.40, 1.05), 0.02, DEN, canh=5)
    cau((0, 0.52, 0.98), 0.08, PHA, 1.1, 0.6, 0.9, phan=1)
    hop((0.14, 0.04, 0.08), (0, -0.72, 0.70), HAU)
    for s in (-1, 1):
        ong((s * 0.13, -0.22, 0.86), (s * 0.19, 0.12, 0.76), 0.085, DEN, r2=0.07, canh=6)
        ong((s * 0.19, 0.12, 0.76), (s * 0.17, 0.30, 0.38), 0.065, DEN, r2=0.055, canh=6)
        ong((s * 0.21, -0.02, 1.36), (s * 0.29, 0.38, 1.07), 0.065, ao, r2=0.045, canh=6)
    ong((0, -0.34, 0.80), (0, -0.14, 1.45), 0.27, ao, r2=0.16, canh=8)      # áo mưa xoè
    cau((0, -0.08, 1.62), 0.15, mu, phan=2)
    hop((0.2, 0.03, 0.08), (0, 0.065, 1.61), KINH)
    if hang:
        hop((0.5, 0.42, 0.42), (0, -0.70, 1.0), (0.06, 0.42, 0.22), 0.04)
        hop((0.3, 0.02, 0.1), (0, -0.92, 1.02), (0.9, 0.9, 0.85, "s"))
    gop(ten)


xe_may("xm_0", (0.45, 0.06, 0.06), (0.08, 0.30, 0.65), (0.8, 0.8, 0.8))
xe_may("xm_1", (0.08, 0.10, 0.14), (0.75, 0.62, 0.06), (0.6, 0.1, 0.1))
xe_may("xm_2", (0.10, 0.25, 0.30), (0.55, 0.14, 0.40), (0.1, 0.1, 0.12), True)

# ---------- taxi đêm
SON = (0.20, 0.62, 0.44)
hop((1.66, 3.9, 0.55), (0, 0, 0.62), SON, 0.14)
hop((1.52, 2.0, 0.55), (0, -0.25, 1.12), SON, 0.2)
hop((1.54, 1.6, 0.32), (0, -0.25, 1.15), KINH, 0.05)
hop((1.36, 2.02, 0.32), (0, -0.25, 1.15), KINH, 0.05)
for x in (-0.76, 0.76):
    for y in (-1.25, 1.25):
        banh(x, y, 0.33, 0.2)
for x in (-0.58, 0.58):
    hop((0.34, 0.05, 0.14), (x, 1.955, 0.68), PHA)
    hop((0.30, 0.05, 0.14), (x, -1.955, 0.72), HAU)
hop((0.62, 0.22, 0.18), (0, -0.25, 1.49), (1.0, 0.85, 0.25, "s"), 0.03)
for x in (-0.835, 0.835):
    hop((0.015, 2.9, 0.07), (x, 0, 0.74), (0.75, 0.75, 0.65, "s"))        # vạch phản quang hông xe
chu_mau("TAXI", (0, -0.37, 1.49), 0.13, DEN)
hop((0.4, 0.03, 0.13), (0, -1.96, 0.55), (0.8, 0.8, 0.75))
gop("xe_hoi")

# ---------- xe ba gác chở hàng
for x in (-0.62, 0.62):
    banh(x, 0.35, 0.30)
banh(0, -1.05, 0.30)
hop((1.35, 1.15, 0.1), (0, 0.45, 0.66), (0.20, 0.30, 0.45), 0.02)
for x in (-0.66, 0.66):
    hop((0.05, 1.15, 0.28), (x, 0.45, 0.82), (0.20, 0.30, 0.45))
for i, (x, y, z, m) in enumerate(((-0.3, 0.6, 0.95, (0.5, 0.35, 0.18)), (0.28, 0.35, 0.98, (0.62, 0.58, 0.45)), (0.0, 0.55, 1.35, (0.4, 0.28, 0.15)))):
    hop((0.55, 0.55, 0.46), (x, y, z), m, 0.05, rz=(i - 1) * 0.25)
hop((0.22, 0.9, 0.2), (0, -0.6, 0.62), (0.4, 0.1, 0.08), 0.05)
ong((-0.3, -0.25, 1.02), (0.3, -0.25, 1.02), 0.02, DEN, canh=5)
for s in (-1, 1):
    ong((s * 0.12, -0.8, 0.85), (s * 0.18, -0.45, 0.75), 0.08, DEN, canh=6)
    ong((s * 0.18, -0.45, 0.75), (s * 0.17, -0.38, 0.38), 0.06, DEN, canh=6)
    ong((s * 0.2, -0.72, 1.35), (s * 0.25, -0.3, 1.04), 0.06, (0.35, 0.36, 0.3), r2=0.045, canh=6)
ong((0, -0.88, 0.82), (0, -0.72, 1.42), 0.22, (0.35, 0.36, 0.3), r2=0.17, canh=8)
cau((0, -0.68, 1.57), 0.12, DA, phan=2)
ong((0, -0.68, 1.62), (0, -0.68, 1.80), 0.26, NON, r2=0.0, canh=10)
cau((0, 1.06, 0.72), 0.07, PHA, phan=1)
hop((0.1, 0.04, 0.07), (0, -1.38, 0.55), HAU)
gop("ba_gac")


# ---------- người đứng (gốc ở chân, mặt quay về +Y)
def dau_nguoi(z, non, y=0.0):
    cau((0, y, z), 0.125, DA, phan=2)
    cau((0, y - 0.035, z + 0.03), 0.128, DEN, phan=2)
    for x in (-0.045, 0.045):
        cau((x, y + 0.118, z + 0.005), 0.016, DEN, phan=1)
    if non:
        ong((0, y, z + 0.07), (0, y, z + 0.25), 0.29, NON, r2=0.0, canh=12)


def than_tren(ao, z, y=0.0, non=False, tay_du=False):
    ong((0, y, z), (0, y, z + 0.62), 0.20, ao, r2=0.15, canh=8)
    cau((0, y, z + 0.60), 0.17, ao, 1.25, 0.85, 0.6, phan=2)
    for s in (-1, 1):
        if tay_du and s > 0:
            ong((0.23, y, z + 0.55), (0.24, y + 0.12, z + 0.30), 0.055, ao, canh=6)
            ong((0.24, y + 0.12, z + 0.30), (0.13, y + 0.20, z + 0.52), 0.045, ao, canh=6)
        else:
            ong((s * 0.23, y, z + 0.55), (s * 0.28, y + 0.03, z + 0.02), 0.055, ao, r2=0.04, canh=6)
            cau((s * 0.285, y + 0.03, z - 0.02), 0.045, DA, phan=1)
    dau_nguoi(z + 0.80, non, y)


def chan_dung(quan):
    for x in (-0.1, 0.1):
        ong((x, 0, 0.04), (x, 0, 0.82), 0.065, quan, r2=0.095, canh=6)
        hop((0.12, 0.24, 0.07), (x, 0.05, 0.035), DEN, 0.02)


chan_dung((0.10, 0.11, 0.15))
than_tren((0.10, 0.38, 0.55), 0.8, non=True)
gop("nguoi_0")
# ông che dù
chan_dung((0.18, 0.15, 0.12))
than_tren((0.62, 0.60, 0.55), 0.8, tay_du=True)
ong((0.13, 0.20, 1.30), (0.05, 0.08, 2.08), 0.012, THEP, canh=5)
ong((0.04, 0.07, 1.98), (0.04, 0.07, 2.22), 0.68, (0.45, 0.08, 0.10), r2=0.02, canh=10)
gop("nguoi_1")
# bà ngồi ghế nhựa bán hàng, trước mặt có mẹt
hop((0.34, 0.34, 0.05), (0, 0, 0.30), (0.55, 0.07, 0.06), 0.012)
for sx in (-1, 1):
    for sy in (-1, 1):
        ong((sx * 0.12, sy * 0.12, 0.29), (sx * 0.17, sy * 0.17, 0), 0.018, (0.55, 0.07, 0.06), canh=4)
    ong((sx * 0.1, 0.02, 0.40), (sx * 0.16, 0.38, 0.44), 0.085, (0.08, 0.08, 0.1), canh=6)
    ong((sx * 0.16, 0.38, 0.44), (sx * 0.15, 0.42, 0.04), 0.065, (0.08, 0.08, 0.1), canh=6)
than_tren((0.36, 0.18, 0.34), 0.35, non=True)
ong((0, 0.72, 0.16), (0, 0.72, 0.22), 0.36, (0.45, 0.32, 0.14), canh=10)
for i in range(12):
    cau((rng.uniform(-0.23, 0.23), 0.72 + rng.uniform(-0.2, 0.2), 0.27), 0.07, [(0.75, 0.6, 0.15), (0.2, 0.45, 0.12), (0.7, 0.2, 0.1)][i % 3], phan=1)
cau((0.42, 0.55, 0.12), 0.07, AM, phan=1)
gop("nguoi_2")

# ---------- người đi bộ: thân (áo mưa) + một chân dùng chung, gốc chân ở hông
for i, (ao, non) in enumerate((((0.70, 0.58, 0.08), True), ((0.25, 0.30, 0.35), False))):
    ong((0, 0, 0.62), (0, 0, 1.42), 0.30, ao, r2=0.14, canh=8)
    for s in (-1, 1):
        ong((s * 0.18, 0, 1.33), (s * 0.31, 0.03, 0.85), 0.06, ao, r2=0.045, canh=6)
    dau_nguoi(1.60, non)
    gop("di_%d" % i)
ong((0, 0, 0), (0, 0, -0.78), 0.09, (0.09, 0.09, 0.12), r2=0.06, canh=6)
hop((0.12, 0.24, 0.07), (0, 0.05, -0.79), DEN, 0.02)
gop("chan")


# ---------- xe đẩy hàng rong (mặt bán quay về +Y)
def xe_day(ten, thung, mai, chu_bien, mau_bien):
    hop((1.5, 0.7, 0.55), (0, 0, 0.75), thung, 0.03)
    hop((1.56, 0.78, 0.05), (0, 0, 1.05), THEP, 0.01)
    for x in (-0.58, 0.58):
        banh(x, -0.2, 0.28, 0.08)
        ong((x, 0.25, 0), (x, 0.25, 0.5), 0.03, THEP, canh=5)
    hop((1.3, 0.04, 0.5), (-0.05, -0.25, 1.35), AM)                       # tủ kính sáng đèn
    for x in (-0.72, -0.26, 0.2, 0.62):
        hop((0.035, 0.6, 0.5), (x, 0.0, 1.35), THEP)
    hop((1.4, 0.64, 0.04), (-0.05, 0.0, 1.62), THEP)
    for x in (-0.72, 0.72):
        ong((x, -0.3, 1.05), (x, -0.3, 2.15), 0.02, THEP, canh=5)
    hop((1.75, 1.05, 0.07), (0, 0.05, 2.18), mai, 0.02, rx=math.radians(8))
    hop((1.5, 0.04, 0.3), (0, 0.5, 2.0), DEN)
    chu_mau(chu_bien, (0, 0.525, 2.0), 0.22, mau_bien, lat=True)
    hop((1.2, 0.02, 0.2), (0, 0.36, 0.78), DEN)
    chu_mau(chu_bien, (0, 0.375, 0.78), 0.15, mau_bien, lat=True)
    for i in range(4):
        cau((-0.55 + i * 0.22, 0.1, 1.16), 0.085, (0.75, 0.55, 0.22), 1, 1.8, 0.7, phan=1)
    ong((0.5, 0.05, 1.08), (0.5, 0.05, 1.36), 0.16, (0.6, 0.62, 0.65), canh=10)
    gop(ten)


xe_day("xe_hu_tieu", (0.10, 0.28, 0.45), (0.15, 0.40, 0.30), "HỦ TIẾU GÕ", (1.0, 0.85, 0.3, "s"))
xe_day("xe_banh_mi", (0.55, 0.12, 0.08), (0.60, 0.48, 0.10), "BÁNH MÌ", (1.0, 0.95, 0.85, "s"))

# ---------- chó hoang: thân + một chân dùng chung
LONG = (0.34, 0.22, 0.11)
hop((0.28, 0.72, 0.28), (0, 0, 0.52), LONG, 0.09)
cau((0, 0.28, 0.54), 0.19, LONG, 0.95, 1.0, 1.0, phan=2)
ong((0, 0.30, 0.58), (0, 0.46, 0.74), 0.10, LONG, r2=0.085, canh=7)
cau((0, 0.50, 0.78), 0.13, LONG, phan=2)
hop((0.11, 0.18, 0.09), (0, 0.65, 0.76), LONG, 0.03)
cau((0, 0.75, 0.78), 0.03, DEN, phan=1)
hop((0.085, 0.15, 0.025), (0, 0.64, 0.695), (0.5, 0.05, 0.06))
for s in (-1, 1):
    ong((s * 0.08, 0.47, 0.86), (s * 0.12, 0.44, 1.0), 0.045, DEN, r2=0.0, canh=5)
    cau((s * 0.06, 0.615, 0.815), 0.022, (1.0, 0.25, 0.1, "s"), phan=1)       # mắt đỏ phản đèn
ong((0, -0.34, 0.58), (0, -0.56, 0.86), 0.05, LONG, r2=0.015, canh=6)
gop("cho_than")
ong((0, 0, 0.02), (0, 0, -0.42), 0.06, LONG, r2=0.035, canh=6)
hop((0.08, 0.12, 0.05), (0, 0.025, -0.41), LONG, 0.015)
gop("cho_chan")

bpy.ops.export_scene.gltf(filepath=os.path.join(GOC, "mo_hinh", "dong.glb"), export_format="GLB")
for i, o in enumerate(bpy.context.scene.objects):
    o.location = (i % 5 * 5.0, i // 5 * 6.0, 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(GOC, "blender", "dong.blend"))
print("KQ", [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in bpy.context.scene.objects])
