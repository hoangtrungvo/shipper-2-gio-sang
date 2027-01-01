# Con ma bò của Shipper. Chạy: blender -b -P dung_ma_bo.py
# Ra: mo_hinh/ma_bo.glb (clip "dung", "bo"; hai mái tóc "toc" khi đứng, "toc_bo" khi bò) + mo_hinh/ma_bo.blend
import os, sys, math, random, bpy
from mathutils import Vector, Matrix, Quaternion

DAY = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(DAY, "ma_goc.py"), encoding="utf-8").read()
src = src[:src.index("os.makedirs(TX, exist_ok=True)")]
# giữ mái tóc thành vật riêng để đổi theo dáng
src = src.replace("tat = obs + ao + [toc]", "tat = obs + ao\n    toc.name = 'toc'\n    toc.parent = khung")
src = src.replace('    chuyen_dong(c, khung, than)\n    bpy.ops.export_scene.gltf', '    hoan_tat(c, khung, than, toc)\n    return\n    bpy.ops.export_scene.gltf')
__file__ = os.path.join(DAY, "ma_goc.py")
exec(compile(src, "ma_goc", "exec"))

_may_ao = may_ao


def may_ao(c, than, khung, moc3, la_than):
    """giữ đùi và cẳng chân: bò thì tà áo hở ra, xóa đi là chân rời khỏi người."""
    ao, bo = _may_ao(c, than, khung, moc3, la_than)
    ds = doc_trong_so(than, khung)
    chan = {i for i, d in enumerate(ds) if d and max(d, key=d.get).startswith(("thigh", "calf")) and la_than[i]}
    return ao, [i for i in bo if i not in chan]


CAU_HINH = dict(MA["ma"], ten="ma_bo", tay=1.2, ngon=1.55, nang=0.05, ha_nghi=0.12, nghieng=28)
CAU_HINH["ao"] = dict(CAU_HINH["ao"], gau=0.52, mau=(0.55, 0.55, 0.50))
CAU_HINH["toc"] = dict(CAU_HINH["toc"], dai=(0.65, 0.98), so=750)
MA = {"ma_bo": CAU_HINH}
N = 32                      # số khung một chu kỳ bò (30 hình/giây)
TRUOC = Vector((0, -1, 0))


def cap_nhat():
    bpy.context.view_layer.update()


def xoay_quanh_goc(pb, q):
    d = pb.head.copy()
    pb.matrix = Matrix.Translation(d) @ q.to_matrix().to_4x4() @ Matrix.Translation(-d) @ pb.matrix
    cap_nhat()


def huong_ve(pb, con, dich):
    """xoay pb để đầu xương con chỉ về điểm dich."""
    xoay_quanh_goc(pb, (con.head - pb.head).normalized().rotation_difference((dich - pb.head).normalized()))


def hai_khuc(p, tren, duoi, cuoi, dich, cuc):
    a, b, c = p[tren], p[duoi], p[cuoi]
    l1 = (b.head - a.head).length; l2 = (c.head - b.head).length
    d = dich - a.head
    r = min(max(d.length, abs(l1 - l2) + 1e-3), (l1 + l2) * 0.999)
    u = d.normalized()
    v = (cuc - u * cuc.dot(u)).normalized()
    x = (l1 * l1 - l2 * l2 + r * r) / (2 * r)
    khuyu = a.head + u * x + v * math.sqrt(max(l1 * l1 - x * x, 0))
    huong_ve(a, b, khuyu)
    huong_ve(b, c, a.head + u * r)


def nhip(t, pha):
    """một chi: (vị trí dọc -1..1 theo hướng tới, độ nhấc 0..1). Chống lâu, vung giật nhanh."""
    t = (t + pha) % 1.0
    if t < 0.72:
        return 1 - 2 * t / 0.72, 0.0
    s = (t - 0.72) / 0.28
    s = s * s * (3 - 2 * s)
    return -1 + 2 * s, math.sin(math.pi * s)


def pose_bo(c, khung, f):
    p = khung.pose.bones
    for pb in p:
        pb.matrix_basis = Matrix.Identity(4)
    cap_nhat()
    t = f / N
    lac = math.sin(2 * math.pi * t)
    # hông nằm ngang, thấp, bụng úp xuống
    hong = Vector((0.035 * lac, 0.22, 0.40 + 0.025 * math.sin(4 * math.pi * t)))
    q = Quaternion((0, 0, 1), math.radians(9 * lac)) @ Quaternion((1, 0, 0), math.radians(96))
    m = q.to_matrix().to_4x4() @ p["pelvis"].bone.matrix_local.to_3x3().to_4x4()
    m.translation = hong
    p["pelvis"].matrix = m
    cap_nhat()
    for ten, a in (("spine_01", -8), ("spine_02", -6), ("spine_03", -4)):
        xoay_quanh_goc(p[ten], Quaternion((1, 0, 0), math.radians(a)))
        xoay_quanh_goc(p[ten], Quaternion((0, 0, 1), math.radians(-6 * lac)))
    # cổ vặn ngược: mặt nhìn thẳng tới nhưng lộn đầu xuống
    giat = bac(f, [(0, 0), (9, 0), (10, 1), (13, 1), (14, 0), (24, 0), (25, -0.7), (28, 0)])
    for ten, goc_do, ngang in (("neck_01", 95, 0.5), ("head", 172 + 16 * giat, 1.0)):
        xg = p[ten]
        dung_ = xg.bone.matrix_local.to_quaternion()
        qq = Quaternion(TRUOC, math.radians(goc_do)) @ Quaternion((1, 0, 0), math.radians((1 - ngang) * 45 - 6)) @ dung_
        mm = qq.to_matrix().to_4x4(); mm.translation = xg.head.copy()
        xg.matrix = mm
        cap_nhat()
    # bốn chi: khuỷu và gối nhô cao hơn lưng
    buoc = 0.2
    for ben, x in (("l", 1), ("r", -1)):
        doc_, nhac = nhip(t, 0.0 if ben == "l" else 0.5)
        tay_ = Vector((x * 0.42, -0.42 - doc_ * buoc, 0.035 + nhac * 0.17))
        hai_khuc(p, "upperarm_" + ben, "lowerarm_" + ben, "hand_" + ben, tay_, Vector((x * 0.75, 0.25, 1.0)))
        huong_ve(p["hand_" + ben], p["middle_01_" + ben], p["hand_" + ben].head + Vector((x * 0.25, -1.0, -0.25 + nhac * -0.5)))
        doc_, nhac = nhip(t, 0.52 if ben == "l" else 0.02)
        chan = Vector((x * 0.40, 0.42 - doc_ * buoc, 0.085 + nhac * 0.17))
        hai_khuc(p, "thigh_" + ben, "calf_" + ben, "foot_" + ben, chan, Vector((x * 1.0, -0.35, 1.0)))
        ban = p["foot_" + ben]
        con = p["ball_" + ben]
        huong_ve(ban, con, ban.head + Vector((x * 0.35, -0.75, -0.6)))


def khoa_khung(khung, f):
    for pb in khung.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=f)
        if pb.name == "pelvis":
            pb.keyframe_insert("location", frame=f)


def toc_bo(c, khung, than, toc):
    """mái tóc riêng cho dáng bò: mọc từ da đầu ở đúng tư thế bò, rủ theo trọng lực xuống sàn."""
    pose_bo(c, khung, 0)
    p = khung.pose.bones["head"]
    D = p.matrix @ p.bone.matrix_local.inverted()        # đứng -> đang bò
    nhom = than.vertex_groups["head"].index
    me = than.data
    dau = {v.index for v in me.vertices if any(g.group == nhom and g.weight > 0.9 for g in v.groups)}
    z = [me.vertices[i].co.z for i in dau]; y = [me.vertices[i].co.y for i in dau]
    z0, z1 = min(z), max(z); y0, y1 = min(y), max(y)
    ung = []
    for poly in me.polygons:
        if not all(i in dau for i in poly.vertices):
            continue
        t = poly.center
        sau = (t.y - y0) / (y1 - y0)
        cao = (t.z - z0) / (z1 - z0)
        if cao > 0.80 or (sau > 0.5 and cao > 0.35):
            ung.append((t.copy(), poly.normal.copy(), poly.area))
    rng = random.Random(3)
    tam = D @ (sum((me.vertices[i].co for i in dau), Vector()) / len(dau))
    V, F, UV = [], [], []
    S = 12
    lui = D.inverted()
    for _ in range(620):
        g, n, _a = rng.choices(ung, weights=[u[2] for u in ung])[0]
        goc_ = g + Vector((rng.gauss(0, 0.006), rng.gauss(0, 0.006), rng.gauss(0, 0.004)))
        pt = D @ goc_ + (D.to_3x3() @ n) * 0.006
        ra = pt - tam; ra.z = 0
        ra = ra.normalized() if ra.length > 1e-4 else Vector((1, 0, 0))
        dai = rng.uniform(0.45, 0.85); buoc = dai / S
        d = (D.to_3x3() @ n).normalized()
        duong = [pt.copy()]
        for i in range(S):
            d = (d * 0.35 + Vector((0, 0, -1)) * 0.65 + ra * (0.10 if i < 3 else 0.0)).normalized()
            pt = pt + d * buoc
            if pt.z < 0.008:
                pt.z = 0.008 + rng.random() * 0.004
                d.z = 0
                d = (d + ra * 0.6).normalized()
            duong.append(pt.copy())
        cot = rng.choice((0, 1, 2, 2))
        u0, u1 = cot / 4 + 0.004, (cot + 1) / 4 - 0.004
        k0 = len(V)
        rong = 0.016 * rng.uniform(0.6, 1.3)
        for i, q in enumerate(duong):
            s = i / S
            dd = (duong[min(i + 1, S)] - duong[max(i - 1, 0)]).normalized()
            ng = dd.cross(ra)
            ng = ng.normalized() if ng.length > 0.2 else dd.cross(Vector((0, -1, 0))).normalized()
            w = rong * (0.55 + 0.45 * min(1, s * 3)) * (1 - 0.55 * s * s)
            for j, sg in enumerate((-1, 1)):
                V.append(lui @ (q + ng * (w / 2 * sg))); UV.append((u1 if j else u0, 1 - s * 0.99))
        for i in range(S):
            a = k0 + i * 2
            F.append((a, a + 1, a + 3, a + 2))
    ob = luoi("toc_bo", V, F, UV, toc.data.materials[0])
    gan_trong_so(ob, khung, [{"head": 1}] * len(V))
    ob.parent = khung
    return ob


def hoan_tat(c, khung, than, toc):
    sc = bpy.context.scene
    sc.render.fps = 30
    for pb in khung.pose.bones:
        pb.rotation_mode = "QUATERNION"
    moi_toc = toc_bo(c, khung, than, toc)
    khung.animation_data_create()
    key = than.data.shape_keys
    key.animation_data_create()
    for ten, n in (("dung", 120), ("bo", N)):
        act = bpy.data.actions.new(ten); khung.animation_data.action = act
        act2 = bpy.data.actions.new(ten + "_mieng"); key.animation_data.action = act2
        for f in range(n + 1):
            if ten == "dung":
                g, d, ha = pose_dung(c, f % n)
                for pb in khung.pose.bones:
                    pb.matrix_basis = Matrix.Identity(4)
                dat_pose(khung, g, d)
            else:
                pose_bo(c, khung, f % n)
                ha = 0.55 + 0.35 * math.sin(2 * math.pi * f / n * 3)
            khoa_khung(khung, f)
            key.key_blocks["ha"].value = ha
            key.key_blocks["ha"].keyframe_insert("value", frame=f)
        for dt, a in ((khung.animation_data, act), (key.animation_data, act2)):
            tr = dt.nla_tracks.new(); tr.name = ten
            tr.strips.new(ten, 0, a); tr.mute = True
            dt.action = None
    for pb in khung.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    key.key_blocks["ha"].value = 0
    cap_nhat()
    bpy.ops.export_scene.gltf(filepath=os.path.join(GOC, "mo_hinh", "ma_bo.glb"), export_format="GLB", export_apply=False,
                              export_morph=True, export_animations=True, export_animation_mode="NLA_TRACKS", export_morph_animation=True,
                              export_force_sampling=True, export_image_format="AUTO", export_def_bones=False)
    # file .blend để mở xem: sẵn clip bò, bấm phím cách là chạy
    for dt in (khung.animation_data, key.animation_data):
        dt.action = dt.nla_tracks["bo"].strips[0].action
        if dt.action.slots:
            dt.action_slot = dt.action.slots[0]
    sc.frame_start, sc.frame_end = 0, N - 1
    toc.hide_viewport = toc.hide_render = True
    sc.frame_set(0)
    den = bpy.data.lights.new("den", "AREA"); den.energy = 45; den.size = 1.2
    d1 = bpy.data.objects.new("den", den); sc.collection.objects.link(d1); d1.location = (-1.2, -1.8, 1.8)
    d1.rotation_euler = (Vector((0, -0.2, 0.4)) - d1.location).to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.06, 0.07, 1)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 50
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 800, 600
    for ten, vt, khung_hinh in (("truoc", (0.25, -2.4, 0.75), 0), ("ngang", (2.6, -0.2, 0.8), 0), ("cheo", (1.5, -1.9, 1.2), 25)):
        sc.frame_set(khung_hinh)
        cam.location = vt
        cam.rotation_euler = (Vector((0, -0.1, 0.38)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(GOC, "anh_mau", "soi_bo_%s.png" % ten)
        bpy.ops.render.render(write_still=True)
    sc.frame_set(0)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(GOC, "blender", "ma_bo.blend"))
    print("KQ xong", sum(len(p.vertices) - 2 for p in than.data.polygons))


GOC = os.path.dirname(DAY)
TX = os.path.join(GOC, "tex", "ma")
dung("ma_bo")
