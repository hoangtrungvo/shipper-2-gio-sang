# Hành lang chung cư cũ. Chạy: blender -b -P dung_hanh_lang.py
# Blender +Y = đi sâu vào hành lang (Godot -Z). Ra mo_hinh/hanh_lang.glb + blender/hanh_lang.blend
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
rng = random.Random(7)
R = 1.1                     # nửa bề rộng
Y0, Y1 = -2.2, 10.4
CAO = 2.85
CUA = (1.0, 4.0, 7.0)       # tâm cửa theo Y
VL = {}


def vl(ten, mau=(0.5, 0.5, 0.5), nham=0.8, kim=0.0, anh=None, phat=0.0):
    if ten in VL:
        return VL[ten]
    m = bpy.data.materials.new(ten); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    lin = tuple(c ** 2.2 for c in mau)
    b.inputs["Base Color"].default_value = (*lin, 1)
    b.inputs["Roughness"].default_value = nham
    b.inputs["Metallic"].default_value = kim
    if anh:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(GOC, "tex", "hl", anh + ".jpg"))
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if phat:
        b.inputs["Emission Color"].default_value = (*lin, 1)
        b.inputs["Emission Strength"].default_value = phat
    VL[ten] = m
    return m


TUONG = vl("tuong", anh="tx_tuong", nham=0.92)
DUOI = vl("duoi", anh="tx_duoi", nham=0.6)
NEN = vl("nen", anh="tx_nen", nham=0.55)
GO = vl("go", anh="tx_go", nham=0.55)
TRAN = vl("tran", anh="tx_tran", nham=0.95)
BUA = vl("bua", anh="tx_giay", nham=0.9)
SAT = vl("sat", (0.20, 0.13, 0.09), 0.55, 0.7)
SAT_XAM = vl("sat_xam", (0.38, 0.40, 0.40), 0.5, 0.6)
DONG = vl("dong", (0.62, 0.48, 0.22), 0.35, 0.9)
DEN_ = vl("den_", (0.04, 0.04, 0.04), 0.6)
DO = vl("do", (0.55, 0.07, 0.05), 0.55)
NHUA_X = vl("nhua_x", (0.12, 0.35, 0.52), 0.4)
NHUA_D = vl("nhua_d", (0.62, 0.12, 0.10), 0.4)
GOM = vl("gom", (0.45, 0.22, 0.12), 0.8)
LA = vl("la", (0.12, 0.26, 0.10), 0.7)
GIAY = vl("giay", (0.50, 0.47, 0.37), 0.95)
VAI_1 = vl("vai1", (0.30, 0.36, 0.44), 0.95)
VAI_2 = vl("vai2", (0.52, 0.42, 0.30), 0.95)


def uv_hop(me, ty):
    """UV chiếu theo trục pháp tuyến, ty = mét cho một ô ảnh."""
    uv = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        n = p.normal
        truc = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][truc]
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (co[a] / ty, co[b] / ty)


def vat(ten, bm, mat_, ty=1.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(ten); bm.to_mesh(me); bm.free()
    uv_hop(me, ty)
    me.materials.append(mat_)
    ob = bpy.data.objects.new(ten, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def hop(co, o, mat_, ty=1.0, vat_=0.0, xoay=0.0, ten="k"):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=co, verts=bm.verts)
    if vat_:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=vat_, segments=2, affect="EDGES", profile=0.6)
    if xoay:
        bmesh.ops.rotate(bm, matrix=Matrix.Rotation(xoay, 3, "Z"), verts=bm.verts)
    bmesh.ops.translate(bm, vec=o, verts=bm.verts)
    return vat(ten, bm, mat_, ty)


def tru(r, cao, o, mat_, truc="Z", r2=None, canh=14, ten="t"):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=canh, radius1=r, radius2=r if r2 is None else r2, depth=cao)
    if truc != "Z":
        bmesh.ops.rotate(bm, matrix=Matrix.Rotation(math.pi / 2, 3, "Y" if truc == "X" else "X"), verts=bm.verts)
    bmesh.ops.translate(bm, vec=o, verts=bm.verts)
    return vat(ten, bm, mat_)


def day(diem, r, mat_):
    cu = bpy.data.curves.new("day", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 1
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(diem) - 1)
    for p, d in zip(sp.bezier_points, diem):
        p.co = d; p.handle_left_type = p.handle_right_type = "AUTO"
    cu.resolution_u = 8
    ob = bpy.data.objects.new("day", cu); bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(mat_)
    return ob


def chu(s, o, co, mat_, x):
    cu = bpy.data.curves.new("chu", "FONT"); cu.body = s; cu.size = co; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0.002
    ob = bpy.data.objects.new("chu", cu); bpy.context.scene.collection.objects.link(ob)
    ob.location = o
    ob.rotation_euler = (math.pi / 2, 0, -x * math.pi / 2) if x else (math.pi / 2, 0, 0)
    cu.materials.append(mat_)
    return ob


# ---------- vỏ hành lang
L = Y1 - Y0; GIUA = (Y0 + Y1) / 2
hop((2 * R, L, 0.1), (0, GIUA, -0.05), NEN, 0.8)
hop((2 * R, L, 0.1), (0, GIUA, CAO + 0.05), TRAN, 2.2)
for x in (-1, 1):
    moc = [Y0] + [v for c in CUA for v in (c - 0.52, c + 0.52)] + [Y1]
    for a, b in zip(moc[::2], moc[1::2]):
        hop((0.24, b - a, 1.15), (x * (R + 0.12), (a + b) / 2, 0.575), DUOI, 1.6)
        hop((0.24, b - a, CAO - 1.15), (x * (R + 0.12), (a + b) / 2, 1.15 + (CAO - 1.15) / 2), TUONG, 2.0)
        hop((0.025, b - a, 0.035), (x * (R - 0.008), (a + b) / 2, 1.165), SAT, vat_=0.008)
        hop((0.03, b - a, 0.09), (x * (R - 0.012), (a + b) / 2, 0.045), DUOI, 1.6, vat_=0.006)
    for c in CUA:
        hop((0.24, 1.04, CAO - 2.18), (x * (R + 0.12), c, 2.18 + (CAO - 2.18) / 2), TUONG, 2.0)
# tường cuối có cửa sổ song sắt
hop((2 * R + 0.4, 0.2, CAO), (0, Y1 + 0.1, CAO / 2), TUONG, 2.0)
hop((2 * R, 0.01, 1.15), (0, Y1 - 0.004, 0.575), DUOI, 1.6)
hop((0.86, 0.03, 0.96), (0, Y1 - 0.01, 1.85), vl("troi", (0.10, 0.17, 0.24), 1.0, phat=0.6))
for i in range(6):
    tru(0.012, 0.96, (-0.36 + i * 0.144, Y1 - 0.045, 1.85), SAT)
for z in (1.37, 1.85, 2.33):
    hop((0.92, 0.04, 0.05), (0, Y1 - 0.04, z), GO, vat_=0.008)
for sx in (-0.45, 0.45):
    hop((0.06, 0.05, 1.02), (sx, Y1 - 0.035, 1.85), GO, vat_=0.01)


# ---------- cửa
def cua(x, y, so, khung_sat, he, bua):
    mx = x * R
    for d in (-0.49, 0.49):
        hop((0.16, 0.07, 2.18), (x * (R + 0.04), y + d, 1.09), GO, vat_=0.012)
    hop((0.16, 1.05, 0.08), (x * (R + 0.04), y, 2.15), GO, vat_=0.012)
    hop((0.12, 0.94, 0.025), (x * (R + 0.05), y, 0.012), SAT_XAM)
    xc = x * (R + 0.11)
    if he:                                   # cửa hé: sau lưng tối đen
        hop((0.01, 0.94, 2.1), (x * (R + 0.235), y, 1.05), DEN_)
    goc = x * math.radians(11) if he else 0.0
    truc = Vector((xc, y + 0.46, 0))
    tam = []
    tam.append(hop((0.045, 0.92, 2.1), (xc, y, 1.06), GO, 1.1, vat_=0.006))
    for z, h in ((0.55, 0.62), (1.55, 0.88)):
        for d in (-0.21, 0.21):
            tam.append(hop((0.018, 0.30, h), (xc - x * 0.026, y + d, z), GO, 0.6, vat_=0.012))
    tam.append(tru(0.028, 0.05, (xc - x * 0.055, y - 0.34, 1.02), DONG, "X"))
    tam.append(hop((0.012, 0.07, 0.15), (xc - x * 0.028, y - 0.34, 1.08), DONG, vat_=0.003))
    if bua:
        tam.append(hop((0.004, 0.2, 0.36), (xc - x * 0.04, y + 0.02, 1.66), BUA, 0.36))
    if goc:
        M = Matrix.Translation(truc) @ Matrix.Rotation(goc, 4, "Z") @ Matrix.Translation(-truc)
        for o in tam:
            o.data.transform(M)
    if khung_sat:                            # cửa sắt xếp
        xs = x * (R - 0.035)
        for i in range(11):
            tru(0.009, 2.06, (xs, y - 0.44 + i * 0.088, 1.05), SAT, canh=8)
        for z in (0.06, 0.62, 1.42, 2.08):
            hop((0.014, 0.92, 0.028), (xs, y, z), SAT)
        for i in range(10):
            a = Vector((xs, y - 0.44 + i * 0.088, 0.64)); b = a + Vector((0, 0.088, 0.78))
            if i % 2:
                a.z, b.z = b.z, a.z
            day([a, b], 0.005, SAT)
        hop((0.05, 0.06, 0.09), (xs - x * 0.02, y - 0.4, 1.08), DONG, vat_=0.008)
    hop((0.012, 0.22, 0.12), (mx - x * 0.008, y - 0.66, 1.72), SAT_XAM, vat_=0.004)
    chu(so, (mx - x * 0.018, y - 0.66, 1.72), 0.085, DEN_, x)


cua(-1, CUA[0], "701", True, False, False)
cua(1, CUA[0], "702", False, True, False)
cua(-1, CUA[1], "703", False, False, True)
cua(1, CUA[1], "704", True, False, True)
cua(-1, CUA[2], "705", True, False, False)
cua(1, CUA[2], "706", False, False, False)

# ---------- đồng hồ điện, hộp cầu dao, dây, ống
def dong_ho(x, y, z):
    xx = x * (R - 0.05)
    hop((0.09, 0.2, 0.27), (xx, y, z), SAT_XAM, vat_=0.015)
    tru(0.06, 0.012, (xx - x * 0.05, y, z + 0.035), GIAY, "X")
    hop((0.004, 0.11, 0.035), (xx - x * 0.048, y, z - 0.07), DEN_)
    day([(xx, y, z + 0.13), (x * (R - 0.03), y + rng.uniform(-0.1, 0.1), z + 0.5), (x * (R - 0.04), y + rng.uniform(-0.2, 0.3), CAO - 0.12)], 0.007, DEN_)


for y in (-0.05, 0.2, 2.15, 2.4, 2.65):
    dong_ho(-1, y, 1.78 + rng.uniform(-0.03, 0.05))
for y in (5.4, 5.65):
    dong_ho(1, y, 1.8)
hop((0.07, 0.3, 0.38), (R - 0.04, 2.5, 1.65), DO, vat_=0.02)
for x in (-1, 1):
    for k in range(4):
        z = CAO - 0.08 - k * 0.035
        diem = [(x * (R - 0.04 - rng.random() * 0.05), y, z - rng.random() * 0.12) for y in (Y0, 0.0, 1.7, 3.2, 5.0, 6.6, 8.4, Y1)]
        day(diem, 0.006 + 0.003 * (k % 2), DEN_ if k % 3 else SAT_XAM)
tru(0.045, L, (0.72, GIUA, CAO - 0.09), SAT, "Y")
for y, h in ((1.9, 0.4), (3.1, 0.55), (6.2, 0.35)):
    day([(-R + 0.06, y - 0.6, CAO - 0.2), (0, y, CAO - h), (R - 0.06, y + 0.3, CAO - 0.18)], 0.006, DEN_)

# ---------- bàn thờ nhỏ đèn đỏ
def ban_tho(x, y):
    xx = x * (R - 0.11)
    hop((0.22, 0.36, 0.025), (xx, y, 1.38), GO, vat_=0.006)
    hop((0.03, 0.32, 0.34), (x * (R - 0.02), y, 1.56), DO, vat_=0.008)
    tru(0.04, 0.07, (xx - x * 0.03, y, 1.43), GOM, r2=0.052)
    for i in range(5):
        a = (xx - x * 0.03 + rng.uniform(-0.02, 0.02), y + rng.uniform(-0.025, 0.025), 1.46)
        tru(0.0028, 0.2, (a[0], a[1], 1.56), DO, canh=6)
        tru(0.005, 0.012, (a[0], a[1], 1.665), vl("than", (1.0, 0.45, 0.1), 1.0, phat=4.0), canh=6)
    for d in (-0.13, 0.13):
        tru(0.018, 0.06, (xx, y + d, 1.42), DONG)
        tru(0.014, 0.035, (xx, y + d, 1.47), vl("den_do", (1.0, 0.12, 0.05), 0.5, phat=5.0), r2=0.004)


ban_tho(1, 2.35)


# ---------- ghế nhựa, chậu cây, kệ dép, lon nhang, áo phơi, rác
def ghe(x, y, mat_, xoay=0.0, do_=False):
    parts = [hop((0.27, 0.27, 0.035), (0, 0, 0.30), mat_, vat_=0.012)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(day([(sx * 0.10, sy * 0.10, 0.29), (sx * 0.145, sy * 0.145, 0.0)], 0.016, mat_))
    M = Matrix.Translation((x, y, 0.0)) @ Matrix.Rotation(xoay, 4, "Z")
    if do_:
        M = Matrix.Translation((x, y, 0.16)) @ Matrix.Rotation(xoay, 4, "Z") @ Matrix.Rotation(math.radians(100), 4, "X") @ Matrix.Translation((0, 0, -0.18))
    for p in parts:
        p.matrix_world = M @ p.matrix_world


ghe(-0.86, -0.1, NHUA_X, 0.3)
ghe(-0.84, 2.35, NHUA_D, -0.2)
ghe(0.55, 5.2, NHUA_D, 0.8, True)


def cay(x, y, cao):
    tru(0.09, 0.2, (x, y, 0.1), GOM, r2=0.13)
    tru(0.14, 0.025, (x, y, 0.2), GOM)
    for i in range(26):
        g = rng.uniform(0, 6.28); h = rng.uniform(0.18, cao)
        dau = Vector((x + math.cos(g) * rng.uniform(0.05, 0.17), y + math.sin(g) * rng.uniform(0.05, 0.17), 0.2 + h))
        day([(x, y, 0.2), ((x + dau.x) / 2, (y + dau.y) / 2, 0.2 + h * 0.8), tuple(dau)], 0.003, LA)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
        bmesh.ops.scale(bm, vec=(0.055, 0.028, 0.005), verts=bm.verts)
        bmesh.ops.rotate(bm, matrix=Matrix.Rotation(g, 3, "Z") @ Matrix.Rotation(rng.uniform(0, 1.0), 3, "Y"), verts=bm.verts)
        bmesh.ops.translate(bm, vec=dau, verts=bm.verts)
        vat("la", bm, LA)


cay(-0.9, 3.15, 0.5)
cay(0.9, 7.85, 0.65)
cay(-0.88, 9.9, 0.4)
# kệ dép
for z in (0.06, 0.24, 0.42):
    hop((0.24, 0.62, 0.015), (R - 0.14, 0.05, z), GO)
    for i in range(3):
        y = -0.16 + i * 0.2 + rng.uniform(-0.02, 0.02)
        for d in (-0.035, 0.035):
            hop((0.2, 0.055, 0.02), (R - 0.15, y + d, z + 0.018), [NHUA_X, NHUA_D, DEN_][(i + int(z * 10)) % 3], vat_=0.009, xoay=rng.uniform(-0.1, 0.1))
for sy in (-0.3, 0.4):
    for sx in (R - 0.25, R - 0.03):
        tru(0.008, 0.46, (sx, sy, 0.23), SAT, canh=6)
# lon đốt giấy tiền
tru(0.13, 0.3, (-0.82, 4.75, 0.15), SAT, canh=20)
tru(0.118, 0.01, (-0.82, 4.75, 0.301), DEN_, canh=20)
for i in range(16):
    tru(0.012, 0.004, (-0.82 + rng.uniform(-0.08, 0.08), 4.75 + rng.uniform(-0.08, 0.08), 0.308), vl("than", (1.0, 0.45, 0.1), 1.0, phat=4.0), canh=5)
# áo phơi
day([(-R + 0.03, 8.0, 2.3), (0, 8.05, 2.22), (R - 0.03, 8.1, 2.3)], 0.004, SAT_XAM)
for i, (x, mat_, h) in enumerate(((-0.8, VAI_1, 0.62), (-0.44, VAI_2, 0.44), (0.76, GIAY, 0.7))):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=12, y_segments=10, size=0.5)
    for v in bm.verts:
        u, w = v.co.x + 0.5, v.co.y + 0.5
        v.co = Vector((x + (u - 0.5) * (0.36 - 0.06 * (1 - w)), 8.05 + 0.025 * math.sin(u * 14 + i) * (1 - w), 2.23 - (1 - w) * h))
    vat("ao_phoi", bm, mat_)
# giấy tiền vàng mã vương dưới sàn
vang = vl("vang", (0.40, 0.30, 0.12), 0.7, 0.2)
for i in range(70):
    y = rng.triangular(Y0, Y1, 4.75)
    hop((0.05, 0.085, 0.0015), (rng.uniform(-R + 0.1, R - 0.1), y, 0.002 + rng.random() * 0.002), vang if i % 3 == 0 else GIAY, xoay=rng.uniform(0, 3.14))

# ---------- đèn ống
for i, y in enumerate((1.5, 5.0, 8.6)):
    hop((0.16, 1.0, 0.05), (0, y, CAO - 0.03), SAT_XAM, vat_=0.01)
    tru(0.022, 0.92, (0, y, CAO - 0.075), vl("ong%d" % i, (0.85, 1.0, 0.9), 0.4, phat=3.0), "Y", ten="ong_den_%d" % i)
    for d in (-0.47, 0.47):
        hop((0.06, 0.035, 0.06), (0, y + d, CAO - 0.075), GIAY, vat_=0.006)
chu("TẦNG 7", (0, Y1 - 0.016, 2.55), 0.17, DO, 0)

# ---------- gộp theo vật liệu (trừ ống đèn) rồi xuất
dg = bpy.context.evaluated_depsgraph_get()
for o in list(bpy.context.scene.collection.objects):
    if o.type in ("CURVE", "FONT"):
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        n = bpy.data.objects.new(o.type.lower(), me); bpy.context.scene.collection.objects.link(n)
        n.matrix_world = o.matrix_world.copy()
        bpy.data.objects.remove(o)
bpy.context.view_layer.update()
nhom = {}
for o in bpy.context.scene.collection.objects:
    if not o.name.startswith("ong_den"):
        nhom.setdefault(o.data.materials[0].name, []).append(o)
for ten, ds in nhom.items():
    for o in ds:
        o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
        if not o.data.uv_layers:
            uv_hop(o.data, 1.0)
        o.data.uv_layers[0].name = "UVMap"
    bpy.ops.object.select_all(action="DESELECT")
    for o in ds:
        o.select_set(True)
    bpy.context.view_layer.objects.active = ds[0]
    if len(ds) > 1:
        bpy.ops.object.join()
    ds[0].name = "hl_" + ten
bpy.ops.export_scene.gltf(filepath=os.path.join(GOC, "mo_hinh", "hanh_lang.glb"), export_format="GLB", export_image_format="AUTO")
tg = sum(len(p.vertices) - 2 for o in bpy.context.scene.objects for p in o.data.polygons)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(GOC, "blender", "hanh_lang.blend"))
print("KQ tam giac", tg, "vat", len(bpy.context.scene.objects))
