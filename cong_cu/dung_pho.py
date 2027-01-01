# Đồ phố hẻm đêm và đầu xe máy. Chạy: blender -b -P dung_pho.py
# Blender +Y = phía trước (Godot -Z). Mỗi món là một vật tên riêng, gốc ở chân món đó.
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
rng = random.Random(3)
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
        t.image = bpy.data.images.load(os.path.join(GOC, "tex", "pho", anh + ".jpg"))
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if phat:
            nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
    elif phat:
        b.inputs["Emission Color"].default_value = (*lin, 1)
    b.inputs["Emission Strength"].default_value = phat
    VL[ten] = m
    return m


SAT = vl("sat", (0.14, 0.12, 0.11), 0.5, 0.7)
CROM = vl("crom", (0.62, 0.64, 0.66), 0.25, 0.9)
NHUA = vl("nhua", (0.05, 0.05, 0.055), 0.45)
CAO_SU = vl("caosu", (0.03, 0.03, 0.03), 0.9)
TUONG = vl("tuongxam", (0.30, 0.28, 0.24), 0.95)
GO = vl("go", (0.22, 0.14, 0.09), 0.7)
AO = vl("aoxanh", (0.05, 0.38, 0.20), 0.75)
GANG = vl("gang", (0.07, 0.07, 0.08), 0.6)
DO_XE = vl("sonxe", (0.38, 0.05, 0.05), 0.25, 0.4)
XANH_XE = vl("sonxanh", (0.07, 0.14, 0.24), 0.25, 0.4)
BAC = vl("bac", (0.55, 0.57, 0.6), 0.4, 0.6)
LA = vl("la", (0.07, 0.16, 0.06), 0.8)
SANG_V = vl("sangvang", (1.0, 0.72, 0.38), 0.5, phat=4.0)

parts = []


def moi(ten, bm, mat_):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(ten); bm.to_mesh(me); bm.free()
    me.materials.append(mat_)
    ob = bpy.data.objects.new(ten, me); bpy.context.scene.collection.objects.link(ob)
    parts.append(ob)
    return ob


def hop(co, o, mat_, vat=0.0, rx=0.0, ry=0.0, rz=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=co, verts=bm.verts)
    if vat:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=vat, segments=3, affect="EDGES", profile=0.6)
    M = Matrix.Translation(o) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")
    bm.transform(M)
    return moi("k", bm, mat_)


def ong(a, b, r, mat_, r2=None, canh=12):
    a, b = Vector(a), Vector(b)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=canh, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length)
    M = Matrix.Translation((a + b) / 2) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4()
    bm.transform(M)
    return moi("o", bm, mat_)


def cau(o, r, mat_, sx=1, sy=1, sz=1, phan=3):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=phan, radius=r)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.translate(bm, vec=o, verts=bm.verts)
    return moi("c", bm, mat_)


def chu(s, o, co, mat_, ngang=True):
    cu = bpy.data.curves.new("chu", "FONT"); cu.body = s; cu.size = co; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0.01
    ob = bpy.data.objects.new("chu", cu); bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    me.transform(Matrix.Translation(o) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    me.materials.clear(); me.materials.append(mat_)
    n = bpy.data.objects.new("chu", me); bpy.context.scene.collection.objects.link(n)
    parts.append(n)


def gop(ten):
    """gom các mảnh vừa tạo thành một vật tên `ten`."""
    global parts
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        if not o.data.uv_layers:
            o.data.uv_layers.new(name="UVMap")
        o.data.uv_layers[0].name = "UVMap"
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    parts[0].name = ten
    parts = []


# ---------- nhà ống: mặt tiền quay về -Y (người ngoài đường nhìn vào +Y), rộng 4, cao theo kiểu
BIEN = [("TẠP HÓA CÔ BA", (0.75, 0.12, 0.08)), ("PHỞ GÕ ĐÊM", (0.9, 0.55, 0.1)), ("SỬA XE 24/24", (0.1, 0.45, 0.75)), ("NHÀ TRỌ", (0.15, 0.6, 0.3))]
for k in range(4):
    cao = (6.4, 7.2, 5.8, 6.8)[k]
    # mặt tiền dán ảnh
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((-2, 0, 0), (2, 0, 0), (2, 0, cao), (-2, 0, cao))]
    f = bm.faces.new(v)
    uv = bm.loops.layers.uv.new("UVMap")
    for lp, t in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = t
    me = bpy.data.meshes.new("mt"); bm.to_mesh(me); bm.free()
    me.materials.append(vl("nha%d" % k, anh="nha%d" % k, nham=0.85, phat=0.10))
    mt = bpy.data.objects.new("mt", me); bpy.context.scene.collection.objects.link(mt); parts.append(mt)
    hop((4, 3.0, cao), (0, 1.52, cao / 2), TUONG)
    hop((4.06, 0.3, 0.22), (0, -0.05, cao - 0.05), TUONG, 0.02)
    # mái hiên tôn, ban công, máy lạnh, ống nước
    hop((3.5, 0.8, 0.05), (0, -0.38, 2.85), SAT, rx=math.radians(16))
    for x in (-1.6, 1.6):
        ong((x, -0.02, 2.5), (x, -0.7, 2.72), 0.02, SAT)
    hop((2.7, 0.55, 0.1), (0, -0.28, 3.25 + k % 2 * 0.15), TUONG, 0.02)
    for i in range(17):
        x = -1.3 + i * 0.1625
        ong((x, -0.53, 3.3 + k % 2 * 0.15), (x, -0.53, 4.1 + k % 2 * 0.15), 0.012, SAT, canh=6)
    hop((2.72, 0.05, 0.06), (0, -0.53, 4.12 + k % 2 * 0.15), SAT)
    ax = (1.5, -1.5)[k % 2]
    hop((0.75, 0.3, 0.5), (ax, -0.17, 4.7), BAC, 0.05)
    ong((ax - 0.1, -0.33, 4.7), (ax - 0.1, -0.34, 4.7), 0.18, NHUA, canh=20)
    ong((-1.93, -0.07, 0), (-1.93, -0.07, cao - 0.3), 0.05, SAT)
    for i in range(3):
        x = rng.uniform(-1.0, 1.0)
        ong((x, -0.4, 3.31), (x, -0.4, 3.55), 0.1, GO, r2=0.14)
        for j in range(7):
            cau((x + rng.uniform(-0.15, 0.15), -0.4 + rng.uniform(-0.1, 0.1), 3.65 + rng.uniform(0, 0.25)), 0.09, LA, 1, 0.8, 0.6, phan=1)
    # biển hiệu
    ten, mau = BIEN[k]
    hop((2.8, 0.09, 0.5), (0, -0.12, 2.5), vl("bien%d" % k, mau, 0.5, phat=0.35 if k in (0, 1) else 0.08), 0.015)
    chu(ten, (0, -0.18, 2.5), 0.27, vl("chubien", (0.95, 0.92, 0.82), 0.5, phat=0.7))
    gop("nha_%d" % k)

# ---------- cột điện với búi dây, đèn đường
ong((0, 0, 0), (0, 0, 7.5), 0.14, TUONG, r2=0.09)
for z in (6.2, 6.7, 7.2):
    hop((1.1, 0.07, 0.07), (0, 0, z), SAT)
for i in range(22):
    z = rng.uniform(5.2, 6.4)
    a = rng.uniform(0, 6.28)
    ong((0.13 * math.cos(a), 0.13 * math.sin(a), z), (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), z + rng.uniform(-0.6, 0.6)), 0.012, NHUA, canh=5)
hop((0.25, 0.2, 0.45), (0, -0.17, 3.2), BAC, 0.03)
ong((0, 0, 5.0), (0.9, 0, 5.3), 0.03, SAT)
hop((0.42, 0.2, 0.12), (1.0, 0, 5.3), SAT, 0.04)
hop((0.3, 0.14, 0.03), (1.02, 0, 5.23), SANG_V)
gop("cot_dien")


# ---------- xe máy dựng lề (dọc theo Y)
def xe_may(ten, son):
    for y in (-0.62, 0.62):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.27, minor_radius=0.065, location=(0, y, 0.33), rotation=(0, math.pi / 2, 0))
        o = bpy.context.object; o.data.materials.append(CAO_SU); parts.append(o)
        ong((-0.06, y, 0.33), (0.06, y, 0.33), 0.09, CROM)
        for i in range(8):
            g = i * math.pi / 4
            ong((0, y, 0.33), (0, y + math.cos(g) * 0.24, 0.33 + math.sin(g) * 0.24), 0.008, CROM, canh=5)
        hop((0.16, 0.5, 0.05), (0, y, 0.66), son, 0.02, rx=math.radians(8 if y < 0 else -8))
    hop((0.26, 0.75, 0.30), (0, -0.22, 0.62), son, 0.1)
    hop((0.24, 0.68, 0.12), (0, -0.28, 0.82), NHUA, 0.05)
    hop((0.20, 0.34, 0.24), (0, 0.06, 0.38), SAT, 0.06)
    hop((0.30, 0.18, 0.62), (0, 0.36, 0.66), son, 0.08, rx=math.radians(-20))
    for x in (-0.09, 0.09):
        ong((x, 0.62, 0.33), (x * 0.8, 0.43, 0.98), 0.028, CROM)
    hop((0.28, 0.2, 0.18), (0, 0.46, 1.0), son, 0.07)
    cau((0, 0.56, 1.0), 0.07, vl("phaden", (0.75, 0.75, 0.7), 0.15, 0.6), 1.1, 0.6, 0.9)
    ong((-0.34, 0.4, 1.05), (0.34, 0.4, 1.05), 0.018, SAT)
    for x in (-0.3, 0.3):
        ong((x, 0.4, 1.06), (x * 1.15, 0.38, 1.22), 0.008, CROM, canh=5)
        cau((x * 1.15, 0.38, 1.25), 0.055, CROM, 1.2, 0.4, 0.8)
    ong((0.16, -0.1, 0.36), (0.18, -0.85, 0.42), 0.045, CROM, r2=0.06)
    gop(ten)


xe_may("xe_do", DO_XE)
xe_may("xe_xanh", XANH_XE)

# ---------- thùng rác, đống bao
ong((0, 0, 0.05), (0, 0, 0.85), 0.26, vl("thung", (0.08, 0.28, 0.16), 0.7), r2=0.32, canh=18)
ong((0, 0, 0.85), (0, 0, 0.93), 0.34, NHUA, canh=18)
for i in range(4):
    cau((rng.uniform(-0.55, 0.55), rng.uniform(-0.3, 0.3), 0.17), 0.24, NHUA, 1, 0.9, 0.75)
gop("thung_rac")

# ---------- cổng chung cư ở cuối hẻm
for x in (-2.6, 2.6):
    hop((1.2, 0.8, 6.5), (x, 0, 3.25), TUONG, 0.05)
hop((6.4, 0.8, 1.6), (0, 0, 5.4), TUONG, 0.05)
hop((3.6, 0.1, 0.9), (0, -0.45, 5.4), vl("biencc", (0.08, 0.10, 0.12), 0.6))
chu("CHUNG CƯ 13/4", (0, -0.52, 5.4), 0.42, vl("chucc", (0.95, 0.25, 0.15), 0.5, phat=2.0))
for i in range(21):
    x = -2.0 + i * 0.2
    if abs(x) > 0.9:
        ong((x, 0.1, 0), (x, 0.1, 4.6), 0.028, SAT, canh=8)
for z in (0.4, 2.4, 4.4):
    for x in (-1.5, 1.5):
        hop((1.1, 0.06, 0.08), (x, 0.1, z), SAT)
hop((4.0, 0.1, 4.6), (0, 2.6, 2.3), vl("toi", (0.02, 0.02, 0.025), 1.0))
hop((0.5, 0.06, 0.12), (0, -0.4, 4.45), SANG_V)
gop("cong")

# ---------- đầu xe nhìn từ yên (gốc = mặt đường ngay dưới người lái)
hop((0.40, 0.30, 0.17), (0, 0.62, 0.93), DO_XE, 0.07)                      # ốp đầu đèn
hop((0.30, 0.16, 0.05), (0, 0.55, 1.03), NHUA, 0.015, rx=math.radians(20))
ong((0, 0.54, 1.035), (0, 0.522, 1.075), 0.088, CROM, canh=28)             # đồng hồ
ong((0, 0.522, 1.075), (0, 0.5185, 1.083), 0.076, vl("matdh", (0.75, 0.74, 0.66), 0.5, phat=0.5), canh=28)
for i in range(13):
    g = math.radians(210 - i * 20)
    u = Vector((math.cos(g), math.sin(g) * 0.906, math.sin(g) * 0.42))
    t = Vector((0, 0.5175, 1.085))
    ong(t + u * 0.056, t + u * 0.07, 0.0022, NHUA, canh=5)
hop((0.22, 0.34, 0.24), (0, 0.80, 0.78), DO_XE, 0.09)                      # dè trước
cau((0, 0.80, 0.93), 0.07, vl("phaden2", (1.0, 0.95, 0.8), 0.2, phat=2.0), 1.4, 0.6, 0.6)
for s in (-1, 1):
    ong((s * 0.12, 0.6, 1.0), (s * 0.30, 0.52, 1.035), 0.017, CROM)
    ong((s * 0.30, 0.52, 1.035), (s * 0.43, 0.50, 1.035), 0.024, CAO_SU)      # tay nắm
    ong((s * 0.27, 0.58, 1.035), (s * 0.41, 0.575, 1.025), 0.006, CROM)      # tay thắng
    hop((0.07, 0.06, 0.05), (s * 0.255, 0.53, 1.035), NHUA, 0.012)
    ong((s * 0.24, 0.545, 1.05), (s * 0.365, 0.60, 1.235), 0.007, CROM)      # chân gương
    hop((0.17, 0.03, 0.10), (s * 0.385, 0.615, 1.265), NHUA, 0.04, rz=s * math.radians(-18))
    # tay: găng đen nắm ghi đông, tay áo khoác xanh
    cau((s * 0.355, 0.495, 1.052), 0.048, GANG, 1.15, 0.95, 0.75)
    for i in range(4):
        x = s * (0.322 + i * 0.026)
        ong((x, 0.49, 1.085), (x, 0.535, 1.062), 0.0135, GANG)
        ong((x, 0.535, 1.062), (x, 0.528, 1.015), 0.0125, GANG)
        cau((x, 0.535, 1.062), 0.0135, GANG)
    ong((s * 0.315, 0.485, 1.04), (s * 0.30, 0.525, 1.01), 0.018, GANG)
    ong((s * 0.355, 0.47, 1.05), (s * 0.34, 0.38, 1.055), 0.036, GANG, r2=0.043)
    ong((s * 0.34, 0.39, 1.055), (s * 0.31, 0.16, 1.07), 0.052, AO, r2=0.066)
    ong((s * 0.31, 0.16, 1.07), (s * 0.235, -0.04, 1.23), 0.066, AO, r2=0.08)
    cau((s * 0.31, 0.16, 1.07), 0.067, AO)
    ong((s * 0.338, 0.37, 1.056), (s * 0.336, 0.355, 1.057), 0.056, vl("phanquang", (0.75, 0.78, 0.7), 0.3, phat=0.4))
# điện thoại kẹp giữa
ong((0.085, 0.56, 1.03), (0.12, 0.50, 1.115), 0.008, NHUA)
hop((0.088, 0.012, 0.16), (0.125, 0.495, 1.15), NHUA, 0.006, rx=math.radians(-28))
gop("dau_xe")

bpy.ops.export_scene.gltf(filepath=os.path.join(GOC, "mo_hinh", "pho.glb"), export_format="GLB", export_image_format="AUTO")
bpy.ops.file.pack_all()
# bày cho dễ xem trong Blender
for i, o in enumerate(bpy.context.scene.objects):
    o.location = (i * 5.0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(GOC, "blender", "pho.blend"))
print("KQ", [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in bpy.context.scene.objects])
