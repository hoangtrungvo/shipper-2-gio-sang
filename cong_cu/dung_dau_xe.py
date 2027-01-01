# Đầu xe + tay người lái bản chi tiết. Chạy: blender -b -P dung_dau_xe.py  -> mo_hinh/dau_xe.glb
import os
DAY = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(DAY, "dung_pho.py"), encoding="utf-8").read()
__file__ = os.path.join(DAY, "dung_pho.py")
exec(src[:src.index("# ---------- nhà ống")])
from mathutils import noise
TEX = os.path.join(GOC, "tex_game", "that")


def vt(ten, mau, nham, kim=0.0, phap=None, manh=1.0, anh=None, phat=0.0, lap=1.0):
    m = vl(ten, mau, nham, kim, phat=phat)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    def tx(f, mau_):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, f))
        if not mau_:
            t.image.colorspace_settings.name = "Non-Color"
        return t
    if phap:
        t = tx(phap, False); nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = manh
        nt.links.new(t.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    if anh:
        t = tx(anh, True); nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if phat:
            nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
    return m


SON = vt("son_do", (0.42, 0.035, 0.04), 0.16, 0.45)
NHUA2 = vt("nhua_san", (0.055, 0.055, 0.06), 0.55, phap="da_n.png", manh=0.5)
BONG_ = vt("nhua_bong", (0.035, 0.035, 0.04), 0.18)
INOX = vt("inox", (0.72, 0.74, 0.76), 0.18, 1.0)
NHOM = vt("nhom_mo", (0.5, 0.51, 0.53), 0.45, 0.9)
DA_ = vt("da_gang", (0.15, 0.135, 0.13), 0.38, phap="da_n.png", manh=1.0)
VAI = vt("vai_ao", (0.045, 0.34, 0.19), 0.72, phap="vai_n.png", manh=1.0)
BO = vt("bo_tay", (0.03, 0.14, 0.09), 0.9, phap="vai_n.png", manh=1.0)
PQ = vt("phan_quang", (0.78, 0.8, 0.74), 0.25, 0.3, phat=0.25)
NUOC = vt("giot_nuoc", (0.55, 0.6, 0.68), 0.02, 1.0)
MATDH = vt("mat_dong_ho", (1, 1, 1), 0.5, anh="dong_ho.png", phat=0.32)
MANDT = vt("man_dt", (1, 1, 1), 0.08, anh="dien_thoai.png", phat=0.75)
KINH_DEN = vt("den_bao", (0.1, 0.6, 0.25), 0.2, phat=1.5)
CAM = vt("nut_cam", (0.9, 0.35, 0.03), 0.3)
DO = vt("nut_do", (0.6, 0.04, 0.03), 0.3)


def xoay_mat(o, rx=0.0, rz=0.0):
    return Matrix.Translation(o) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(rx, 4, "X")


def duong(diem, r, mat_, canh=10, doan=10, nep=0.0, hat=0.0, uv_lap=(3.0, 8.0), dau=True):
    """ống uốn mượt qua các điểm; r là số hoặc list; nep = độ sâu nếp vải."""
    P = [Vector(p) for p in diem]
    rs = r if isinstance(r, (list, tuple)) else [r] * len(P)
    P2 = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    tam, bk = [], []
    for i in range(1, len(P2) - 2):
        for j in range(doan + (1 if i == len(P2) - 3 else 0)):
            t = j / doan
            p0, p1, p2, p3 = P2[i - 1], P2[i], P2[i + 1], P2[i + 2]
            tam.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t * t * t))
            bk.append(rs[i - 1] * (1 - t) + rs[i] * t)
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
    vong = []
    tr = Vector((0, 0, 1))
    for k, c in enumerate(tam):
        d = (tam[min(k + 1, len(tam) - 1)] - tam[max(k - 1, 0)]).normalized()
        a = (tr - d * tr.dot(d))
        if a.length < 1e-3:
            a = Vector((1, 0, 0)) - d * d.x
        a.normalize(); tr = a; b = d.cross(a)
        v = []
        for i in range(canh):
            g = i / canh * math.tau
            h = a * math.cos(g) + b * math.sin(g)
            s = 1.0
            if nep:
                f = k / len(tam)
                don = math.exp(-((f - 0.5) / 0.17) ** 2) + 0.35        # dồn nếp ở khuỷu
                s += nep * don * (math.sin(k * 1.15 + 2.2 * math.sin(g * 2 + k * 0.21)) * 0.6 + noise.noise(c * 38 + h * 1.7))
            if hat:
                s += hat * noise.noise((c + h * bk[k]) * 160)
            v.append(bm.verts.new(c + h * bk[k] * s))
        vong.append(v)
    for k in range(len(vong) - 1):
        for i in range(canh):
            f = bm.faces.new((vong[k][i], vong[k][(i + 1) % canh], vong[k + 1][(i + 1) % canh], vong[k + 1][i]))
            for lp, (ii, kk) in zip(f.loops, ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))):
                lp[uv].uv = (ii / canh * uv_lap[0], kk / len(vong) * uv_lap[1])
    if dau:
        bm.faces.new(vong[0][::-1]); bm.faces.new(vong[-1])
    return moi("d", bm, mat_)


def dia_anh(tam, phap, len_, r, mat_, n=48, chu_nhat=None):
    """mặt phẳng dán ảnh (đĩa hoặc chữ nhật rộng x cao)."""
    tam, phap, len_ = Vector(tam), Vector(phap).normalized(), Vector(len_).normalized()
    ngang = len_.cross(phap).normalized()
    len_ = phap.cross(ngang).normalized()
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
    if chu_nhat:
        w, h = chu_nhat
        diem = [(-w / 2, -h / 2, 0, 0), (w / 2, -h / 2, 1, 0), (w / 2, h / 2, 1, 1), (-w / 2, h / 2, 0, 1)]
    else:
        diem = [(math.cos(i / n * math.tau) * r, math.sin(i / n * math.tau) * r, 0.5 + math.cos(i / n * math.tau) / 2, 0.5 + math.sin(i / n * math.tau) / 2) for i in range(n)]
    f = bm.faces.new([bm.verts.new(tam + ngang * p[0] + len_ * p[1]) for p in diem])
    for lp, p in zip(f.loops, diem):
        lp[uv].uv = (p[2], p[3])
    ob = moi("a", bm, mat_)
    ob.data.update()
    if ob.data.polygons[0].normal.dot(phap) < 0:
        ob.data.flip_normals()
    return ob


def duc_lien(tu, mat_, voxel=0.0032, muot=6):
    """đúc mấy mảnh chồng nhau thành một khối liền (găng tay)."""
    bpy.ops.object.select_all(action="DESELECT")
    ds = parts[tu:]
    for o in ds:
        o.select_set(True)
    bpy.context.view_layer.objects.active = ds[0]
    bpy.ops.object.join()
    o = ds[0]
    del parts[tu + 1:]
    m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voxel
    s = o.modifiers.new("s", "SMOOTH"); s.iterations = muot; s.factor = 0.6
    bpy.ops.object.modifier_apply(modifier="r"); bpy.ops.object.modifier_apply(modifier="s")
    d = o.modifiers.new("d", "DECIMATE"); d.ratio = 0.35
    bpy.ops.object.modifier_apply(modifier="d")
    o.data.materials.clear(); o.data.materials.append(mat_)
    while o.data.uv_layers:
        o.data.uv_layers.remove(o.data.uv_layers[0])
    uv = o.data.uv_layers.new(name="UVMap")
    for p in o.data.polygons:
        p.material_index = 0
        for li in p.loop_indices:
            co = o.data.vertices[o.data.loops[li].vertex_index].co
            uv.data[li].uv = (co.x * 14 + co.z * 5, co.y * 14 + co.z * 9)


# ---- yếm, đầu đèn, dè
hop((0.40, 0.28, 0.16), (0, 0.63, 0.925), SON, 0.075)
hop((0.25, 0.2, 0.06), (0, 0.66, 1.005), SON, 0.028, rx=math.radians(-8))
hop((0.31, 0.15, 0.052), (0, 0.55, 1.022), NHUA2, 0.02, rx=math.radians(20))
hop((0.30, 0.012, 0.012), (0, 0.50, 0.985), INOX, 0.004)
hop((0.34, 0.12, 0.30), (0, 0.52, 0.80), SON, 0.055, rx=math.radians(-14))
hop((0.16, 0.012, 0.15), (0, 0.452, 0.815), NHUA2, 0.005, rx=math.radians(-14))
hop((0.21, 0.36, 0.22), (0, 0.82, 0.77), SON, 0.1)
for s in (-1, 1):
    hop((0.085, 0.06, 0.035), (s * 0.165, 0.735, 0.955), vt("xinhan", (0.95, 0.45, 0.03), 0.12, phat=0.5), 0.015)
    ong((s * 0.05, 0.72, 0.4), (s * 0.08, 0.6, 0.9), 0.022, INOX)
# ---- cụm đồng hồ
N = Vector((0, -0.41, 0.91))
T = Vector((0, 0.522, 1.075))
ong(T - N * 0.05, T + N * 0.006, 0.089, NHUA2, r2=0.092, canh=48)
bpy.ops.mesh.primitive_torus_add(major_radius=0.083, minor_radius=0.0075, major_segments=48, minor_segments=8, location=T + N * 0.008, rotation=(math.asin(0.41), 0, 0))
o = bpy.context.object; o.data.materials.append(INOX); parts.append(o)
dia_anh(T + N * 0.0068, N, (0, 0.91, 0.41), 0.078, MATDH)
for x, m in ((-0.108, KINH_DEN), (0.108, CAM)):
    cau((x, 0.525, 1.062), 0.011, m, 1, 1, 0.6)
    ong((x, 0.53, 1.045), (x, 0.525, 1.06), 0.014, INOX)
# ổ khóa, chìa, móc khóa
ong((-0.115, 0.50, 1.0), (-0.115, 0.485, 1.03), 0.02, INOX, canh=20)
hop((0.006, 0.022, 0.03), (-0.115, 0.478, 1.048), INOX, 0.002, rx=math.radians(-22))
duong([(-0.115, 0.47, 1.055), (-0.13, 0.455, 1.03), (-0.128, 0.45, 0.99)], 0.0022, INOX, canh=6)
hop((0.03, 0.008, 0.045), (-0.128, 0.447, 0.965), DO, 0.006, rz=0.3)
# ---- ghi đông, cùm công tắc, tay nắm, tay thắng, gương, dây
for s in (-1, 1):
    duong([(0, 0.58, 0.99), (s * 0.12, 0.585, 1.005), (s * 0.23, 0.53, 1.033), (s * 0.31, 0.50, 1.035)], 0.0165, INOX, canh=12)
    duong([(s * 0.295, 0.502, 1.035), (s * 0.44, 0.50, 1.035)], 0.021, vt("cao_su_nam", (0.045, 0.045, 0.048), 0.8, phap="da_n.png"), canh=16)
    for i in range(9):
        x = s * (0.31 + i * 0.015)
        ong((x - s * 0.003, 0.501, 1.035), (x + s * 0.003, 0.501, 1.035), 0.0228, CAO_SU, canh=16)
    ong((s * 0.438, 0.50, 1.035), (s * 0.452, 0.50, 1.035), 0.024, INOX, canh=20)
    hop((0.06, 0.056, 0.052), (s * 0.262, 0.522, 1.035), BONG_, 0.018)
    cau((s * 0.262, 0.492, 1.05), 0.009, DO if s > 0 else CAM, 1, 0.6, 1)
    hop((0.022, 0.01, 0.008), (s * 0.262, 0.494, 1.022), NHOM, 0.003)
    duong([(s * 0.27, 0.552, 1.035), (s * 0.31, 0.578, 1.033), (s * 0.37, 0.575, 1.028), (s * 0.425, 0.562, 1.024)], [0.008, 0.0075, 0.006, 0.0055], INOX, canh=8)
    cau((s * 0.427, 0.561, 1.024), 0.0085, INOX)
    duong([(s * 0.235, 0.54, 1.052), (s * 0.28, 0.575, 1.12), (s * 0.365, 0.612, 1.225)], [0.0085, 0.007, 0.0065], INOX, canh=8)
    ong((s * 0.235, 0.54, 1.045), (s * 0.235, 0.54, 1.068), 0.012, BONG_)
    gx = Matrix.Translation((s * 0.385, 0.618, 1.265)) @ Matrix.Rotation(s * math.radians(-18), 4, "Z")
    o = cau((0, 0, 0), 1.0, BONG_, 0.098, 0.022, 0.061, phan=4); o.data.transform(gx)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.055, major_segments=40, minor_segments=8)
    o = bpy.context.object
    o.data.transform(gx @ Matrix.Translation((0, -0.019, 0)) @ Matrix.Diagonal((0.087, 0.055, 0.052, 1)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    o.matrix_world = Matrix(); o.data.materials.append(INOX); parts.append(o)
    duong([(s * 0.255, 0.545, 1.015), (s * 0.20, 0.64, 1.02), (s * 0.10, 0.68, 0.96), (s * 0.07, 0.66, 0.85)], 0.0048, BONG_, canh=6)
    duong([(s * 0.27, 0.56, 1.04), (s * 0.17, 0.66, 1.05), (s * 0.06, 0.70, 0.98)], 0.0035, BONG_, canh=6)
# ---- tay người lái
for s in (-1, 1):
    tu = len(parts)
    cau((s * 0.355, 0.478, 1.064), 0.036, DA_, 1.4, 1.05, 0.72)
    for i in range(4):
        x = s * (0.318 + i * 0.0255)
        r = (0.0128, 0.0136, 0.0132, 0.0115)[i]
        d = [(x, 0.478, 1.062), (x, 0.508, 1.068), (x, 0.531, 1.046), (x, 0.526, 1.016), (x, 0.508, 1.006)]
        duong(d, [r * 1.12, r * 1.08, r, r * 0.92, r * 0.78], DA_, canh=10, doan=5)
        cau(d[-1], r * 0.78, DA_)
    duong([(s * 0.335, 0.462, 1.05), (s * 0.30, 0.482, 1.035), (s * 0.30, 0.505, 1.008), (s * 0.325, 0.517, 1.004)], [0.021, 0.017, 0.0135, 0.0115], DA_, doan=6)
    cau((s * 0.325, 0.517, 1.004), 0.0115, DA_)
    duong([(s * 0.355, 0.475, 1.058), (s * 0.348, 0.43, 1.058), (s * 0.342, 0.385, 1.06)], [0.04, 0.032, 0.036], DA_)
    duc_lien(tu, DA_)
    for i in range(4):
        x = s * (0.318 + i * 0.0255)
        hop((0.017, 0.022, 0.008), (x, 0.507, 1.0805), NHUA2, 0.004, rx=math.radians(-6))
    duong([(s * 0.318, 0.452, 1.089), (s * 0.352, 0.458, 1.094), (s * 0.388, 0.45, 1.086)], 0.004, PQ, canh=6)
    duong([(s * 0.343, 0.40, 1.06), (s * 0.341, 0.372, 1.061)], [0.043, 0.046], NHUA2, canh=24, doan=2)       # dán quai găng
    duong([(s * 0.342, 0.38, 1.06), (s * 0.338, 0.335, 1.061)], [0.051, 0.055], BO, canh=28, doan=5, hat=0.05)   # bo tay áo
    duong([(s * 0.338, 0.345, 1.061), (s * 0.326, 0.24, 1.062), (s * 0.31, 0.15, 1.072), (s * 0.27, 0.05, 1.15), (s * 0.23, -0.05, 1.24)],
          [0.057, 0.064, 0.071, 0.078, 0.085], VAI, canh=36, doan=16, nep=0.085, dau=False)
    duong([(s * 0.334, 0.30, 1.062), (s * 0.3315, 0.278, 1.0625)], 0.0655, PQ, canh=36, doan=2, dau=False)
# ---- điện thoại trên giá kẹp
duong([(0.075, 0.565, 1.02), (0.095, 0.535, 1.06), (0.12, 0.505, 1.11)], 0.008, BONG_)
cau((0.12, 0.506, 1.108), 0.016, BONG_)
P = Vector((0.125, 0.495, 1.15))
Rx = Matrix.Rotation(math.radians(-28), 4, "X")
Nd, Ud = Rx @ Vector((0, -1, 0)), Rx @ Vector((0, 0, 1))
hop((0.090, 0.012, 0.164), P, BONG_, 0.0055, rx=math.radians(-28))
dia_anh(P + Nd * 0.0064, Nd, Ud, 0, MANDT, chu_nhat=(0.081, 0.151))
for sx in (-1, 1):
    for sz in (-1, 1):
        hop((0.014, 0.022, 0.02), P + Vector((sx * 0.045, 0, 0)) + Ud * sz * 0.066 + Nd * 0.002, NHOM, 0.004, rx=math.radians(-28))
# ---- giọt mưa đọng trên sơn
bpy.context.view_layer.update()
son = [o for o in parts if o.data.materials[0] in (SON, BONG_)]
mat = [(o, p) for o in son for p in o.data.polygons if p.normal.z > 0.35]
tong = sum(p.area for _, p in mat)
for o, p in rng.choices(mat, weights=[p.area for _, p in mat], k=230):
    v = [o.data.vertices[i].co for i in p.vertices]
    w = [rng.random() for _ in v]
    c = sum((vv * ww for vv, ww in zip(v, w)), Vector()) / sum(w)
    r = rng.uniform(0.0011, 0.0034)
    cau(o.matrix_world @ c, r, NUOC, 1, 1, 0.55, phan=1)

# bo mịn: cạnh gấp hơn 42° thì giữ sắc
for o in parts:
    bm = bmesh.new(); bm.from_mesh(o.data)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(42))
    bm.to_mesh(o.data); bm.free()
gop("dau_xe")
bpy.ops.export_scene.gltf(filepath=os.path.join(GOC, "mo_hinh", "dau_xe.glb"), export_format="GLB", export_image_format="AUTO", export_tangents=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(GOC, "blender", "dau_xe.blend"))
print("KQ tam giac", sum(len(p.vertices) - 2 for p in bpy.context.scene.objects[0].data.polygons))
