# Dựng ma bằng MPFB. Chạy: blender -b -P dung_ma.py [-- ma ma_ba ma_dan_ong ma_be]
# Ra: mo_hinh/ma*.glb (gốc giữa hai bàn chân, quay mặt như khach_nu, clip "dung"/"tien"/"vo")
#     anh_mau/soi_<ten>_*.png (ảnh soi), tex/ma/ (texture trung gian).
import bpy, addon_utils, bmesh, os, sys, math, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TX = os.path.join(GOC, "tex", "ma")

# mốc trên ảnh mặt (px/1024): mắt T, mắt P, đuôi mắt, đầu mắt, chóp mũi, cánh mũi, giữa môi, mép, đáy môi, cằm, má, đỉnh trán, mày, hàm
def moc(mat_y, mx, duoi, dau, mui, canh, moi_, mep, moiduoi, cam, ma_, tran, may, ham):
    g = 511
    return [(mx, mat_y), (1022 - mx, mat_y), (duoi[0], duoi[1]), (1022 - duoi[0], duoi[1]), (dau[0], dau[1]), (1022 - dau[0], dau[1]),
            (g, mui), (canh[0], canh[1]), (1022 - canh[0], canh[1]), (g, moi_), (mep[0], mep[1]), (1022 - mep[0], mep[1]), (g, moiduoi), (g, cam),
            (ma_[0], ma_[1]), (1022 - ma_[0], ma_[1]), (g, tran), (may[0], may[1]), (1022 - may[0], may[1]), (ham[0], ham[1]), (1022 - ham[0], ham[1])]

# cùng các mốc đó trên ảnh chiếu thẳng 0.26 m của đầu mẫu -> tìm chỉ số đỉnh (cấu trúc lưới MPFB giống nhau mọi người)
MOC_MAU = [(399, 482), (624, 482), (352, 478), (672, 478), (442, 494), (580, 494), (511, 605), (458, 635), (564, 635), (511, 733), (434, 733), (589, 733),
           (511, 775), (511, 868), (250, 490), (772, 490), (511, 200), (400, 440), (622, 440), (295, 700), (728, 700)]

MA = {
    "ma": dict(rang_giam=0.2, anh="ta_ma_mat", gioi=0.0, tuoi=0.56, nang=0.12, co=0.3, cao=0.6, da="young_asian_female", chieu_cao=1.62,
               rang=True, tay=1.14, ngon=1.45, gu=0.0, mo_mat=1.0, ha=1.5, ha_nghi=0.045, cuoi=0.0, nghieng=24, cui=8,
               moc=moc(371, 301, (212, 385), (403, 398), 610, (405, 640), 825, (345, 828), 895, 1045, (78, 410), 80, (300, 270), (135, 760)),
               toc=dict(mau=(0.022, 0.02, 0.02), so=700, dai=(0.55, 0.86), rong=0.015, che="nua"),
               ao=dict(kieu="vay", gau=0.20, le=0.012, loe=1.0, tay=1.55, mau=(0.60, 0.585, 0.52), ban=1.0, uot=1.0)),
    "ma_ba": dict(anh="ta_ma_ba_mat", gioi=0.0, tuoi=0.98, nang=0.18, co=0.2, cao=0.35, da="old_asian_female", chieu_cao=1.38,
                  rang=False, tay=1.10, ngon=1.3, gu=1.0, mo_mat=0.6, ha=1.25, ha_nghi=0.22, cuoi=1.6, nghieng=-14, cui=0,
                  moc=moc(417, 304, (228, 422), (385, 435), 665, (395, 690), 857, (345, 860), 895, 1040, (70, 420), 80, (300, 330), (125, 770)),
                  toc=dict(mau=(0.50, 0.49, 0.46), so=500, dai=(0.28, 0.62), rong=0.017, che="roi"),
                  ao=dict(kieu="vay", gau=0.16, le=0.016, loe=1.08, tay=1.8, mau=(0.23, 0.20, 0.18), ban=1.0, uot=0.2)),
    "ma_dan_ong": dict(anh="ta_ma_ong_mat", gioi=1.0, tuoi=0.6, nang=0.86, co=0.35, cao=0.55, da="middleage_asian_male", chieu_cao=1.70,
                       rang=True, tay=1.04, ngon=1.08, gu=0.25, mo_mat=0.0, ha=1.35, ha_nghi=0.30, cuoi=0.0, nghieng=-30, cui=22,
                       moc=moc(427, 350, (285, 430), (415, 435), 595, (420, 625), 772, (388, 775), 830, 955, (168, 430), 110, (340, 350), (210, 750)),
                       toc=dict(mau=(0.025, 0.025, 0.022), so=420, dai=(0.05, 0.15), rong=0.012, che="ngan"),
                       ao=dict(kieu="somi", gau=0.82, le=0.024, loe=1.0, tay=1.9, mau=(0.50, 0.55, 0.54), ban=0.8, uot=1.6)),
    "ma_be": dict(anh="ta_ma_be_mat", gioi=0.0, tuoi=0.19, nang=0.4, co=0.3, cao=0.5, da="young_asian_female", chieu_cao=1.14,
                  rang=True, tay=1.0, ngon=1.05, gu=0.0, mo_mat=0.7, ha=1.3, ha_nghi=0.0, cuoi=0.0, nghieng=17, cui=14,
                  moc=moc(499, 358, (292, 505), (418, 512), 650, (430, 680), 812, (405, 820), 858, 978, (180, 500), 200, (355, 420), (240, 760)),
                  toc=dict(mau=(0.02, 0.018, 0.018), so=450, dai=(0.26, 0.44), rong=0.019, che="kin"),
                  ao=dict(kieu="vay", gau=0.20, le=0.010, loe=1.15, tay=1.35, mau=(0.72, 0.72, 0.68), ban=0.45, uot=0.3)),
}

TAY_NGON = ("thumb", "index", "middle", "ring", "pinky")


# ---------------------------------------------------------------- ảnh & nhiễu
def doc(im):
    W, H = im.size
    px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px)
    return px.reshape(H, W, 4)


def luu_anh(ten, px, jpg=False):
    H, W = px.shape[:2]
    im = bpy.data.images.new(ten, W, H, alpha=not jpg)
    im.pixels.foreach_set(np.ascontiguousarray(np.clip(px, 0, 1), np.float32).ravel())
    im.file_format = "JPEG" if jpg else "PNG"
    im.filepath_raw = os.path.join(TX, ten + (".jpg" if jpg else ".png"))
    im.save()
    bpy.data.images.remove(im)
    return bpy.data.images.load(os.path.join(TX, ten + (".jpg" if jpg else ".png")))


def bam(i, j, k):
    n = (i * 374761393 + j * 668265263 + k * 2147483647) & 0x7fffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff
    return (n & 0xffff).astype(np.float32) / 65535.0


def nhieu(p, f):
    q = p * f
    i = np.floor(q).astype(np.int64); t = (q - i).astype(np.float32); t = t * t * (3 - 2 * t)
    ra = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (t[..., 0] if dx else 1 - t[..., 0]) * (t[..., 1] if dy else 1 - t[..., 1]) * (t[..., 2] if dz else 1 - t[..., 2])
                ra = ra + w * bam(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz)
    return ra


def fbm(p, f, n=4):
    return sum(nhieu(p + 7.3 * o, f * 2 ** o) * 0.5 ** o for o in range(n)) / (2 - 0.5 ** (n - 1))


def muot(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tps(nguon, dich):
    nguon = np.asarray(nguon, float); dich = np.asarray(dich, float)
    K = lambda a, b: (lambda r: r * np.log(r + 1e-12))(((a[:, None] - b[None]) ** 2).sum(-1))
    n = len(nguon); P = np.c_[np.ones(n), nguon]
    A = np.zeros((n + 3, n + 3)); A[:n, :n] = K(nguon, nguon) + np.eye(n) * 2e-5; A[:n, n:] = P; A[n:, :n] = P.T
    w = np.linalg.solve(A, np.r_[dich, np.zeros((3, 2))])
    return lambda q: K(np.asarray(q, float), nguon) @ w[:n] + np.c_[np.ones(len(q)), q] @ w[n:]


# ---------------------------------------------------------------- vật liệu
def vat_lieu(ten, mau=(1, 1, 1), anh=None, nham=0.6, alpha=False, phat=0.0, hai_mat=False, spec=0.5):
    m = bpy.data.materials.new(ten); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*mau, 1); b.inputs["Roughness"].default_value = nham
    b.inputs["Specular IOR Level"].default_value = spec
    if anh:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = anh
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if alpha:                                   # glTF alphaMode MASK
            r = nt.nodes.new("ShaderNodeMath"); r.operation = "GREATER_THAN"; r.inputs[1].default_value = 0.4
            nt.links.new(t.outputs["Alpha"], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Alpha"])
        if phat:
            nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = phat
    m.use_backface_culling = not hai_mat
    return m


def luoi(ten, verts, faces, uvs=None, mat_=None):
    me = bpy.data.meshes.new(ten)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if uvs is not None:
        lop = me.uv_layers.new(name="UVMap")
        li = 0
        for p in me.polygons:
            for vi in p.vertices:
                lop.data[li].uv = uvs[vi] if len(uvs) == len(verts) else uvs[li]
                li += 1
    for p in me.polygons:
        p.use_smooth = True
    if mat_:
        me.materials.append(mat_)
    ob = bpy.data.objects.new(ten, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def gan_trong_so(ob, khung, ds):
    """ds: list theo đỉnh của {xương: trọng số}."""
    nhom = {}
    for i, d in enumerate(ds):
        s = sum(d.values()) or 1
        for b, w in d.items():
            if w / s > 0.005:
                if b not in nhom:
                    nhom[b] = ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)
                nhom[b].add([i], w / s, "REPLACE")
    ob.modifiers.new("xuong", "ARMATURE").object = khung


# ---------------------------------------------------------------- thân người
def tao_nguoi(c):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
    from bl_ext.blender_org.mpfb.services.humanservice import HumanService
    from bl_ext.blender_org.mpfb.services.targetservice import TargetService
    from bl_ext.blender_org.mpfb.services.assetservice import AssetService
    macro = TargetService.get_default_macro_info_dict()
    macro.update({"gender": c["gioi"], "age": c["tuoi"], "weight": c["nang"], "muscle": c["co"], "height": c["cao"]})
    macro["race"] = {"asian": 1.0, "african": 0.0, "caucasian": 0.0}
    than = HumanService.create_human(macro_detail_dict=macro)
    khung = HumanService.add_builtin_rig(than, "game_engine")
    do = {}
    ds = [("eyes", "low-poly", "Eyes"), ("tongue", "tongue01", "Tongue")] + ([("teeth", "teeth_base", "Teeth")] if c["rang"] else [])
    for kieu, ten_, loai in ds:
        p = AssetService.find_asset_absolute_path("%s/%s.mhclo" % (ten_, ten_), kieu)
        truoc = set(bpy.data.objects)
        HumanService.add_mhclo_asset(p, than, asset_type=loai, subdiv_levels=0, material_type="GAMEENGINE")
        do[loai] = [o for o in bpy.data.objects if o not in truoc and o.type == "MESH"][0]
    goc_t = bpy.utils.user_resource("EXTENSIONS") + "/blender_org/mpfb/data/targets/expression/units/asian/"
    TargetService.bake_targets(than)

    def dich(ten_, w):
        k = TargetService.load_target(than, goc_t + ten_ + ".target.gz", weight=w, name=ten_)
        return k
    if c["mo_mat"]:
        dich("eye-left-opened-up", c["mo_mat"]); dich("eye-right-opened-up", c["mo_mat"])
    if c["cuoi"]:
        dich("mouth-corner-puller", c["cuoi"]); dich("mouth-elevation", c["cuoi"] * 0.35)
    TargetService.bake_targets(than)
    dich("mouth-open", 0.0)
    kb = than.data.shape_keys.key_blocks
    nen = np.array([d.co for d in kb[0].data]); mo_ = np.array([d.co for d in kb["mouth-open"].data]) - nen
    than.shape_key_clear()
    skin = AssetService.find_asset_absolute_path("%s/%s.mhmat" % (c["da"], c["da"]), "skins")
    anh_da = None
    if skin:
        thu_muc = os.path.dirname(skin)
        for dong in open(skin, encoding="utf-8", errors="ignore"):
            if dong.startswith("diffuseTexture"):
                anh_da = os.path.join(thu_muc, dong.split()[1])
    print("KQ da", c["da"], anh_da)

    co_than = [i for i, g in enumerate(than.vertex_groups) if g.name == "body"][0]
    la_than = np.array([any(g.group == co_than for g in v.groups) for v in than.data.vertices])
    for o in [than] + list(do.values()):
        for md in list(o.modifiers):
            o.modifiers.remove(md)
    for o in do.values():
        if o.data.shape_keys:
            o.shape_key_clear()
    return than, khung, do, mo_, la_than, anh_da


def doc_trong_so(ob, khung):
    xuong = {b.name for b in khung.data.bones}
    ten = [g.name for g in ob.vertex_groups]
    return [{ten[g.group]: g.weight for g in v.groups if ten[g.group] in xuong and g.weight > 0} for v in ob.data.vertices]


def tu_the_goc(c, khung, obs, mo_than):
    """hạ tay, kéo dài tay/ngón, còng lưng rồi lấy làm tư thế gốc. Trả về độ lệch há miệng đã xoay theo."""
    than = obs[0]
    for o in obs:
        o.modifiers.new("xuong", "ARMATURE").object = khung
    # khoá hình tạm để độ lệch há miệng đi theo tư thế
    than.shape_key_add(name="Basis", from_mix=False)
    bpy.context.view_layer.objects.active = khung
    bpy.ops.object.mode_set(mode="EDIT")
    for b in khung.data.edit_bones:
        if b.name.startswith("hand_"):
            b.inherit_scale = "NONE"
    bpy.ops.object.mode_set(mode="POSE")
    pb = khung.pose.bones

    def xoay_the_gioi(ten, q):
        x = pb[ten]; d = x.head.copy()
        x.matrix = Matrix.Translation(d) @ q.to_matrix().to_4x4() @ Matrix.Translation(-d) @ x.matrix
        bpy.context.view_layer.update()
    if c["gu"]:
        g = c["gu"]
        for ten, a in (("spine_01", 14), ("spine_02", 20), ("spine_03", 18), ("neck_01", -16), ("head", -30)):
            xoay_the_gioi(ten, Quaternion((1, 0, 0), math.radians(a * g)))
        for ten, a in (("thigh_l", -10), ("thigh_r", -10), ("calf_l", 20), ("calf_r", 20), ("foot_l", -10), ("foot_r", -10)):
            xoay_the_gioi(ten, Quaternion((1, 0, 0), math.radians(a * g)))
    for ben, x in (("l", 0.15), ("r", -0.15)):
        for ten, huong in (("upperarm_", Vector((x, 0.01, -1))), ("lowerarm_", Vector((x * 0.55, -0.10 - 0.15 * c["gu"], -1)))):
            xg = pb[ten + ben]
            xoay_the_gioi(ten + ben, (xg.tail - xg.head).normalized().rotation_difference(huong.normalized()))
        pb["upperarm_" + ben].scale = (1, 1 + (c["tay"] - 1) * 0.6, 1)
        pb["lowerarm_" + ben].scale = (0.9, c["tay"] / (1 + (c["tay"] - 1) * 0.6) * (1 + (c["tay"] - 1) * 0.4), 0.9)
        if c["ngon"] > 1.1:
            pb["hand_" + ben].scale = (0.86, 1.08, 0.86)
        for f in TAY_NGON:
            n = c["ngon"] if f != "thumb" else 1 + (c["ngon"] - 1) * 0.5
            pb["%s_01_%s" % (f, ben)].scale = (0.9 if n > 1.1 else 1, n, 0.9 if n > 1.1 else 1)
            for dot, cong in (("_02_", 14), ("_03_", 20)):          # ngón quắp nhẹ
                ngon = pb[f + dot + ben]
                ngon.rotation_mode = "QUATERNION"
                if f != "thumb":
                    ngon.rotation_quaternion = Quaternion((1, 0, 0), math.radians(cong if c["ngon"] > 1.1 else cong * 0.5))
    bpy.context.view_layer.update()
    bpy.ops.object.mode_set(mode="OBJECT")

    def nuong(o, lech=None):
        if o.data.shape_keys:
            o.shape_key_clear()
        co0 = np.array([v.co for v in o.data.vertices])
        dg = bpy.context.evaluated_depsgraph_get()
        e = o.evaluated_get(dg).data
        kq = np.array([v.co for v in e.vertices])
        lech_moi = None
        if lech is not None:
            for v, p in zip(o.data.vertices, co0 + lech):
                v.co = p
            o.data.update()
            dg = bpy.context.evaluated_depsgraph_get()
            lech_moi = np.array([v.co for v in o.evaluated_get(dg).data.vertices]) - kq
        for v, p in zip(o.data.vertices, kq):
            v.co = p
        o.modifiers.clear()
        return lech_moi
    than.shape_key_clear()
    lech = nuong(than, mo_than)
    for o in obs[1:]:
        nuong(o)
    bpy.context.view_layer.objects.active = khung
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.armature_apply()
    bpy.ops.object.mode_set(mode="OBJECT")
    return lech


def chuan_co(c, khung, obs, lech, la_than):
    z = [v.co.z for v, l in zip(obs[0].data.vertices, la_than) if l]
    z0, z1 = min(z), max(z)
    s = c["chieu_cao"] / (z1 - z0)
    M = Matrix.Scale(s, 4) @ Matrix.Translation((0, 0, -z0))
    for o in obs:
        o.data.transform(M @ o.matrix_world)
        o.parent = None; o.matrix_world = Matrix.Identity(4)
    khung.data.transform(M @ khung.matrix_world); khung.matrix_world = Matrix.Identity(4)
    return lech * s, s


# ---------------------------------------------------------------- da, mặt
def mat_va_da(c, than, do, moc3, anh_da, la_than):
    anh = bpy.data.images.load(os.path.join(GOC, "anh_mau", c["anh"] + ".jpg"))
    F = doc(anh)[::-1].copy()                                   # hàng 0 = trên
    H, W = F.shape[:2]
    P = np.array(c["moc"], float) * W / 1024
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    pos = np.stack([xx / W, yy / H, np.zeros_like(xx)], -1)

    def tron(t, rx, ry):
        return np.sqrt(((xx - t[0]) / rx) ** 2 + ((yy - t[1]) / ry) ** 2)
    # tông da = trung vị hai má
    mau = np.median(np.concatenate([F[int(y) - 25:int(y) + 25, int(x) - 25:int(x) + 25, :3].reshape(-1, 3)
                                    for x, y in ((P[19][0] + 70, P[6][1]), (P[20][0] - 70, P[6][1]))]), axis=0)
    rm = (P[1][0] - P[0][0])                                     # khoảng cách hai mắt
    ten = c["anh"]
    be = "be" in ten
    for i in (0, 1):                                            # hốc mắt sâu tối
        d = tron((P[i][0], P[i][1] + rm * 0.03), rm * 0.40, rm * 0.30)
        vong = muot(0.28, 0.55, d) * (1 - muot(0.6, 1.25, d))
        F[..., :3] *= 1 - vong[..., None] * (np.array([0.50, 0.62, 0.56]) * (0.75 if be else 1.0))
        mi = 1 - muot(0.10, 0.42, tron(P[i], rm * 0.27, rm * 0.135))
        if "ong" not in ten and "ba" not in ten:               # con ngươi nhỏ (hoặc đen đặc) trừng thẳng
            r = np.sqrt((xx - P[i][0]) ** 2 + (yy - P[i][1]) ** 2)
            if be:
                F[..., :3] *= 1 - ((1 - muot(rm * 0.085, rm * 0.11, r)) * 0.9)[..., None]
            else:
                trong = (1 - muot(rm * 0.078, rm * 0.095, r))[..., None]
                F[..., :3] = F[..., :3] * (1 - trong) + np.array([0.72, 0.73, 0.70], np.float32) * trong
                dong = (1 - muot(rm * 0.018, rm * 0.028, r))[..., None]
                F[..., :3] *= 1 - dong * 0.97
                vien = (muot(rm * 0.064, rm * 0.078, r) * (1 - muot(rm * 0.085, rm * 0.1, r)))[..., None]
                F[..., :3] *= 1 - vien * 0.55
    if not be:                                                  # môi tím, nứt
        d = tron((P[9][0], (P[9][1] + P[12][1]) / 2 - rm * 0.02), (P[11][0] - P[10][0]) * 0.58, rm * 0.19)
        m = (1 - muot(0.7, 1.15, d))[..., None]
        F[..., :3] = F[..., :3] * (1 - m) + F[..., :3] * np.array([0.60, 0.44, 0.58], np.float32) * m
        nut = muot(0.80, 0.93, 1 - np.abs(nhieu(pos * np.array([90.0, 22.0, 1.0]), 1.0) - 0.5) * 2)
        F[..., :3] *= 1 - (nut * m[..., 0] * 0.55)[..., None]
    lum = F[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32)
    k = 0.10 if be else 0.22
    F[..., :3] = F[..., :3] * (1 - k) + lum[..., None] * k
    F[..., :3] = np.clip((F[..., :3] - 0.45) * (1.08 if be else 1.2) + 0.45, 0, 1)
    mau2 = np.median(F[int(P[6][1]) - 20:int(P[6][1]) + 20, int(P[19][0] + 40):int(P[19][0] + 110), :3].reshape(-1, 3), axis=0)
    mau = mau2
    # phai viền về màu da thân, đỉnh trán về màu chân tóc
    cx = 511 * W / 1024; cy = (P[0][1] + P[9][1]) / 2
    d = tron((cx, cy), (P[15][0] - P[14][0]) * 0.50, (P[13][1] - P[16][1]) * 0.64)
    ra = muot(0.82, 1.02, d + (fbm(pos, 30.0) - 0.5) * 0.15)[..., None]
    F[..., :3] = F[..., :3] * (1 - ra) + (mau * (0.85 + 0.3 * fbm(pos, 14.0))[..., None]) * ra
    goc_toc = np.array(c["toc"]["mau"], np.float32) * (0.8 if "ba" in ten else 1.0)
    tr = (1 - muot(P[16][1] - rm * 0.12, P[16][1] + rm * 0.14, yy + (fbm(pos, 40.0) - 0.5) * rm * 0.14))[..., None]
    F[..., :3] = F[..., :3] * (1 - tr) + goc_toc * tr
    F[..., 3] = 1
    anh_mat = luu_anh(c["ten"] + "_mat", F[::-1])

    # --- da thân theo UV gốc ---
    me = than.data
    me.calc_loop_triangles()
    N = 1024
    uvl = me.uv_layers.active.data
    co = np.array([v.co for v in me.vertices]); no = np.array([v.normal for v in me.vertices])
    vp = np.zeros((N, N, 3), np.float32); co_px = np.zeros((N, N), bool)
    for t in me.loop_triangles:
        if not all(la_than[i] for i in t.vertices):
            continue
        uv = np.array([uvl[l].uv for l in t.loops]) * N - 0.5
        lo = np.maximum(np.floor(uv.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(uv.max(0) + 1).astype(int), N - 1)
        if (hi < lo).any():
            continue
        gx, gy = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
        a, b, cc = uv
        den = (b[1] - cc[1]) * (a[0] - cc[0]) + (cc[0] - b[0]) * (a[1] - cc[1])
        if abs(den) < 1e-9:
            continue
        w0 = ((b[1] - cc[1]) * (gx - cc[0]) + (cc[0] - b[0]) * (gy - cc[1])) / den
        w1 = ((cc[1] - a[1]) * (gx - cc[0]) + (a[0] - cc[0]) * (gy - cc[1])) / den
        w2 = 1 - w0 - w1
        e = 1.2 / math.sqrt(abs(den))
        m = (w0 > -e) & (w1 > -e) & (w2 > -e)
        p = w0[..., None] * co[t.vertices[0]] + w1[..., None] * co[t.vertices[1]] + w2[..., None] * co[t.vertices[2]]
        vp[gy[m], gx[m]] = p[m]; co_px[gy[m], gx[m]] = True
    det = 1.0
    if anh_da:
        im = bpy.data.images.load(anh_da)
        im.scale(N, N)
        a = doc(im)[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32)
        det = np.clip(a / np.median(a[co_px]), 0.7, 1.18)[..., None]
    rgb = np.ones((N, N, 3), np.float32) * mau
    rgb *= det
    rgb *= (0.78 + 0.44 * fbm(vp, 22.0))[..., None]
    bam_ = muot(0.52, 0.70, fbm(vp + 3.1, 9.0))[..., None]
    rgb *= 1 - bam_ * np.array([0.22, 0.28, 0.16], np.float32)
    q = vp + (np.stack([fbm(vp + 1, 30.0, 3), fbm(vp + 2, 30.0, 3), fbm(vp + 4, 30.0, 3)], -1) - 0.5) * 0.045
    gan = muot(0.90, 0.985, 1 - np.abs(nhieu(q, 34.0) - 0.5) * 2) * muot(0.35, 0.6, fbm(vp + 9, 7.0))
    rgb *= 1 - (gan * (0.2 if be else 0.6))[..., None] * np.array([0.85, 0.7, 0.45], np.float32)
    # móng bẩn: đầu ngón tay & chân
    ds = doc_trong_so(than, c["khung"])
    for ben in "lr":
        for f in TAY_NGON:
            g = "%s_03_%s" % (f, ben)
            ids = [i for i, d in enumerate(ds) if d.get(g, 0) > 0.5 and la_than[i]]
            if not ids:
                continue
            dau = np.array(c["khung"].data.bones[g].head_local)
            xa = max(ids, key=lambda i: np.linalg.norm(co[i] - dau))
            dist = np.linalg.norm(vp - co[xa].astype(np.float32), axis=-1)
            L = float(np.linalg.norm(co[xa] - dau))
            mong = (1 - muot(L * 0.42, L * 0.75, dist))[..., None] * (0.55 if be else 0.95)
            rgb = rgb * (1 - mong) + np.array([0.075, 0.055, 0.035], np.float32) * mong
            ban = ((1 - muot(L, L * 2.6, dist)) * muot(0.4, 0.65, fbm(vp, 120.0)) * (0.3 if be else 0.7))[..., None]
            rgb *= 1 - ban * np.array([0.5, 0.6, 0.7], np.float32)
    ban_chan = ((1 - muot(0.01, 0.12, vp[..., 2])) * muot(0.35, 0.65, fbm(vp, 35.0)))[..., None]
    rgb *= 1 - ban_chan * np.array([0.55, 0.62, 0.7], np.float32)
    # chân tóc trên da đầu
    z_toc, y_dau = moc3[16][2], (moc3[14][1] + moc3[15][1]) / 2
    z_mat, z_mieng = moc3[0][2], moc3[9][2]
    nen_z = z_toc + (fbm(vp, 90.0) - 0.5) * 0.02
    sau = muot(y_dau - 0.005, y_dau + 0.02, vp[..., 1])
    nguong = nen_z - (nen_z - z_mieng) * sau
    toc = (muot(nguong - 0.008, nguong + 0.012, vp[..., 2]) * (vp[..., 2] > z_mieng - 0.02))[..., None]
    rgb = rgb * (1 - toc) + goc_toc * (0.7 + 0.6 * nhieu(vp, 400.0))[..., None] * toc
    # hốc mắt kéo ra da quanh
    for i in (0, 1):
        dist = np.linalg.norm(vp - np.array(moc3[i], np.float32), axis=-1) / (np.linalg.norm(np.subtract(moc3[0], moc3[1])) * 0.55)
        rgb *= 1 - ((1 - muot(0.35, 1.0, dist)) * (0.4 if be else 0.6))[..., None]
    for _ in range(6):                                          # nới mép đảo UV
        for truc, b in ((0, 1), (0, -1), (1, 1), (1, -1)):
            moi_ = ~co_px & np.roll(co_px, b, truc)
            rgb[moi_] = np.roll(rgb, b, truc)[moi_]; co_px |= moi_
    anh_than = luu_anh(c["ten"] + "_da", np.dstack([rgb, np.ones((N, N))]))

    # --- vật liệu & UV mặt ---
    nham = 0.4 if "ong" in ten else 0.48
    m_da = vat_lieu("da", anh=anh_than, nham=nham + 0.1, spec=0.18)
    m_mat = vat_lieu("mat", anh=anh_mat, nham=nham, spec=0.35)
    m_hong = vat_lieu("hong", (0.022, 0.006, 0.006), nham=0.5, spec=0.2)
    me.materials.clear()
    for m in (m_da, m_mat, m_hong):
        me.materials.append(m)
    pts = [(p[0], p[2]) for p in moc3]
    chieu = tps(pts, np.array(c["moc"], float) / 1024)
    uvq = chieu(co[:, [0, 2]])
    uv = me.uv_layers.active.data
    x_max = max(abs(moc3[14][0]), abs(moc3[15][0]))
    z_cam = moc3[13][2]
    y_mieng = min(moc3[9][1], moc3[12][1])
    bvh = BVHTree.FromPolygons([tuple(p) for p in co], [list(p.vertices) for p in me.polygons if all(la_than[i] for i in p.vertices)])
    so_mat = so_hong = 0
    for p in me.polygons:
        t = p.center; n = p.normal
        trong_mieng = abs(t.x) < abs(moc3[11][0] - moc3[10][0]) * 0.62 and abs(t.z - z_mieng) < 0.022 and t.y > y_mieng + 0.008 and t.y < y_mieng + 0.06 \
            and bvh.ray_cast(t + Vector((0, -0.0008, 0)), Vector((0, -1, 0)), 0.2)[0] is not None
        if trong_mieng:
            p.material_index = 2; so_hong += 1
        elif z_cam - 0.006 < t.z < z_toc + 0.022 and abs(t.x) < x_max * 1.04 and n.y < -0.12 and t.y < y_dau + 0.005:
            p.material_index = 1; so_mat += 1
            for li in p.loop_indices:
                u = uvq[me.loops[li].vertex_index]
                uv[li].uv = (min(max(u[0], 0.004), 0.996), min(max(1 - u[1], 0.004), 0.996))
        else:
            p.material_index = 0
    print("KQ mat", so_mat, "hong", so_hong, "tong da", mau)
    # mắt
    e = do["Eyes"].data
    co_e = np.array([v.co for v in e.vertices])
    ue = chieu(co_e[:, [0, 2]])
    lop = e.uv_layers.active.data
    for p in e.polygons:
        for li in p.loop_indices:
            u = ue[e.loops[li].vertex_index]
            lop[li].uv = (u[0], 1 - u[1])
    e.materials.clear()
    e.materials.append(vat_lieu("tronmat", anh=anh_mat, nham=0.08, phat=0.10 if be else 0.22))
    if "Teeth" in do:
        do["Teeth"].data.materials.clear()
        do["Teeth"].data.materials.append(vat_lieu("rang", (0.11, 0.095, 0.065), nham=0.3))
    do["Tongue"].data.materials.clear()
    do["Tongue"].data.materials.append(vat_lieu("luoi_", (0.018, 0.004, 0.007), nham=0.75, spec=0.05))
    return mau


# ---------------------------------------------------------------- há miệng
def ha_mieng(c, than, do, lech, moc3, s):
    k = c["ha"]
    co = np.array([v.co for v in than.data.vertices])
    n = np.linalg.norm(lech, axis=1); n /= n.max()
    z_m = moc3[9][2]
    tai = Vector((0, (moc3[14][1] + moc3[15][1]) / 2 + 0.01, (moc3[0][2] + z_m) / 2))      # trục hàm
    R = Matrix.Rotation(math.radians(9 * k), 3, "X")
    them = np.zeros_like(co)
    for i in np.nonzero(n > 0.02)[0]:
        v = Vector(co[i])
        w = min(1.0, n[i] * 1.6) * float(muot(z_m + 0.006, z_m - 0.004, v.z) if v.z < z_m + 0.01 else 0)
        them[i] = (R @ (v - tai) + tai - v) * w
    delta = lech * k + them
    delta[:, 0] += np.where(n > 0.02, -co[:, 0] * np.clip(n * 1.5, 0, 1) * 0.10, 0)          # miệng dài hẹp
    cam = delta[np.argmin(((co - np.array(moc3[13])) ** 2).sum(1))]
    than.shape_key_add(name="Basis", from_mix=False)
    khoa = than.shape_key_add(name="ha", from_mix=False)
    for i, d in enumerate(delta):
        khoa.data[i].co = Vector(co[i] + d)
    duoi = delta[np.argmin(((co - np.array(moc3[12])) ** 2).sum(1))]
    for loai in ("Teeth", "Tongue"):
        if loai not in do:
            continue
        o = do[loai]
        o.shape_key_add(name="Basis", from_mix=False)
        kk = o.shape_key_add(name="ha", from_mix=False)
        for i, v in enumerate(o.data.vertices):
            if loai == "Tongue" or v.co.z < z_m:
                w = 1.0 if v.co.y < tai.y - 0.04 else 0.6
                kk.data[i].co = v.co + Vector(duoi) * w * (0.85 if loai == "Teeth" else 0.55) + Vector((0, 0.04 if loai == "Tongue" else 0, -0.008 if loai == "Tongue" else 0))
    print("KQ ha mieng cam xuong", cam, "moi duoi", duoi)


# ---------------------------------------------------------------- áo
def tex_ao(c):
    N = 1024
    a = c["ao"]
    v, u = np.mgrid[0:N, 0:N].astype(np.float32) / N                  # v=0 là gấu (hàng đầu của Blender)
    p = np.stack([np.cos(u * 6.2832) * 0.3, np.sin(u * 6.2832) * 0.3, v * 1.2], -1)
    rgb = np.ones((N, N, 3), np.float32) * np.array(a["mau"], np.float32)
    rgb *= (0.86 + 0.28 * fbm(p, 9.0))[..., None]
    rgb *= (0.93 + 0.14 * nhieu(p * np.array([1, 1, 0.12], np.float32), 160.0))[..., None]          # thớ vải
    vet = muot(0.50, 0.66, fbm(p + 4, 6.0, 5))
    vien = muot(0.475, 0.50, fbm(p + 4, 6.0, 5)) * (1 - muot(0.50, 0.53, fbm(p + 4, 6.0, 5)))
    rgb *= 1 - (vet * 0.40 * a["ban"])[..., None] * np.array([0.45, 0.62, 0.85], np.float32)
    rgb *= 1 - (vien * 0.15 * a["ban"])[..., None] * np.array([0.6, 0.75, 1.0], np.float32)
    gau = (1 - muot(0.02, 0.38, v + (fbm(p, 14.0) - 0.5) * 0.3)) * a["ban"]
    rgb = rgb * (1 - gau[..., None] * 0.82) + np.array([0.10, 0.075, 0.045], np.float32) * gau[..., None] * 0.82
    cham = muot(0.73, 0.80, fbm(p + 11, 34.0))
    rgb *= 1 - (cham * 0.45 * a["ban"])[..., None]
    uot = muot(0.48, 0.68, fbm(p * np.array([1, 1, 0.22], np.float32) + 8, 15.0)) * muot(0.2, 1.0, v) + muot(0.8, 0.97, v)
    rgb *= 1 - (np.clip(uot, 0, 1) * 0.30 * a["uot"])[..., None]
    alpha = np.ones((N, N), np.float32)
    rach = 0.015 + 0.075 * fbm(p, 30.0) ** 2 + 0.07 * muot(0.55, 0.8, fbm(p + 2, 11.0))
    alpha[v < rach * (1.0 if a["kieu"] == "vay" else 0.6)] = 0
    alpha[(fbm(p + 21, 26.0) > 0.73) & (v < 0.3)] = 0
    return luu_anh(c["ten"] + "_ao", np.dstack([rgb, alpha]))


def tron_vong(a, r=2):
    return sum(np.roll(a, i) for i in range(-r, r + 1)) / (2 * r + 1)


def may_ao(c, than, khung, moc3, la_than):
    a = c["ao"]; S = 56
    b = khung.data.bones
    co = np.array([v.co for v in than.data.vertices])
    ds = doc_trong_so(than, khung)
    dom = [max(d, key=d.get) if d else "" for d in ds]
    tay_ = [("lowerarm" in n or "hand" in n or n.split("_")[0] in TAY_NGON) for n in dom]
    than_ids = np.array([i for i in range(len(co)) if la_than[i] and not tay_[i] and dom[i] not in ("head",)])
    vai_x = abs(b["upperarm_l"].head_local.x)
    than_ids = np.array([i for i in than_ids if not (dom[i].startswith("upperarm") and abs(co[i][0]) > vai_x + 0.012)])
    z_co = b["neck_01"].head_local.z - 0.012
    gau = a["gau"] * c["chieu_cao"] / 1.62 if a["kieu"] == "vay" else b["pelvis"].head_local.z - 0.04
    nL = 46 if a["kieu"] == "vay" else 24
    zs = np.linspace(z_co + 0.022, gau, nL)
    th = np.linspace(0, 2 * math.pi, S, endpoint=False)
    dirs = np.stack([np.cos(th), np.sin(th)], 1)
    TC = co[than_ids]
    rings, truoc_r, truoc_c = [], None, None
    z_nguc = b["spine_03"].head_local.z
    for li, z in enumerate(zs):
        m = np.abs(TC[:, 2] - z) < 0.028
        sel = TC[m][:, :2]
        if len(sel) > 4:
            cen = (sel.min(0) + sel.max(0)) / 2
        else:
            cen = truoc_c
        if truoc_c is not None:
            cen = truoc_c * 0.5 + cen * 0.5 if len(sel) > 4 else truoc_c
        if len(sel) > 4:
            q = sel - cen
            r = np.zeros(S)
            goc_ = np.arctan2(q[:, 1], q[:, 0]) % (2 * math.pi)
            for i in range(S):
                dg = np.abs((goc_ - th[i] + math.pi) % (2 * math.pi) - math.pi)
                proj = q[dg < 1.0] @ dirs[i] if (dg < 1.0).any() else np.array([0.0])
                r[i] = np.percentile(np.linalg.norm(q[dg < 0.2], axis=1), 98) if (dg < 0.2).sum() > 1 else max(proj.max(), 0.02)
            r = tron_vong(r, 2) + a["le"]
        else:
            r = truoc_r.copy()
        if truoc_r is not None and z < z_nguc:
            r = np.maximum(r, truoc_r * (a["loe"] ** 0.05) * (0.992 if a["kieu"] == "vay" else 0.975))
        rings.append((cen.copy(), r * {0: 0.78, 1: 0.88, 2: 0.95}.get(li, 1.0), z)); truoc_r, truoc_c = r, cen.copy()
    verts, uvs = [], []
    h_tong = zs[0] - gau
    for li, (cen, r, z) in enumerate(rings):
        sau = max(0.0, (z_nguc - z) / (z_nguc - gau))
        for i in range(S + 1):
            j = i % S
            t = th[j]
            nep = (0.075 * math.sin(t * 9 + z * 5) + 0.05 * math.sin(t * 15 - z * 11 + 2) + 0.03 * math.sin(t * 5 + z * 23)) * sau
            nhan = 0.014 * math.sin(t * 7 + z * 61) * math.sin(t * 3 - z * 37)
            rr = r[j] * (1 + nep * (1.0 if a["kieu"] == "vay" else 0.35) + nhan)
            verts.append((cen[0] + dirs[j][0] * rr, cen[1] + dirs[j][1] * rr, z))
            uvs.append((i / S, (z - gau) / h_tong))
    W = S + 1
    faces = [(l * W + i, (l + 1) * W + i, (l + 1) * W + i + 1, l * W + i + 1) for l in range(nL - 1) for i in range(S)]
    anh = tex_ao(c)
    m_ao = vat_lieu("vai", anh=anh, nham=0.55 if a["uot"] > 1 else 0.82, alpha=True, hai_mat=True, spec=0.3)
    ob = luoi("ao", verts, faces, uvs, m_ao)
    # trọng số
    kd = KDTree(len(than_ids))
    for i, vi in enumerate(than_ids):
        kd.insert(Vector(co[vi]), i)
    kd.balance()
    hong = b["pelvis"].head_local.z + 0.02
    goi = b["calf_l"].head_local.z
    W_ = []
    for p in verts:
        p = Vector(p)
        if p.z > hong:
            d = {}
            for _, i, kc in kd.find_n(p, 8):
                for bn, w in ds[than_ids[i]].items():
                    if not (bn.startswith("thigh") or bn.startswith("upperarm")):
                        d[bn] = d.get(bn, 0) + w / (kc + 0.02)
            d = d or {"spine_02": 1}
            tong = sum(d.values())
            m_ = 1 - float(muot(hong, hong + 0.22, p.z))
            d = {k_: w_ / tong * (1 - m_) for k_, w_ in d.items()}
            d["pelvis"] = d.get("pelvis", 0) + m_
            W_.append(d)
        else:
            t = min(1.0, (hong - p.z) / (hong - goi))
            trai = float(muot(-0.09, 0.09, p.x))
            chan = 0.85 * t ** 0.8
            d = {"pelvis": 1 - chan, "thigh_l": chan * trai, "thigh_r": chan * (1 - trai)}
            if p.z < goi:
                u = min(1.0, (goi - p.z) / 0.3) * 0.55
                d = {"pelvis": 1 - chan, "thigh_l": chan * trai * (1 - u), "thigh_r": chan * (1 - trai) * (1 - u),
                     "calf_l": chan * trai * u, "calf_r": chan * (1 - trai) * u}
            W_.append(d)
    gan_trong_so(ob, khung, W_)
    out = [ob]
    # tay áo
    for ben in "lr":
        p0 = b["upperarm_" + ben].head_local.copy(); p1 = b["lowerarm_" + ben].head_local.copy(); p2 = b["hand_" + ben].head_local.copy()
        duong = [p0 + (p0 - p1).normalized() * 0.008 + Vector((-p0.x * 0.18, 0, -0.022)), p0.lerp(p1, 0.12), p0.lerp(p1, 0.4), p0.lerp(p1, 0.7), p0.lerp(p1, 0.92),
                 p1, p1.lerp(p2, 0.12), p1.lerp(p2, 0.35), p1.lerp(p2, 0.6), p1.lerp(p2, 0.85)]
        sodot = [0, 0.12, 0.4, 0.7, 0.92, 1.0, 1.12, 1.35, 1.6, 1.85]
        giu = [i for i in range(len(duong)) if sodot[i] <= a["tay"]]
        duong = [duong[i] for i in giu]
        ids = [i for i in range(len(co)) if la_than[i] and dom[i].endswith("_" + ben) and ("arm" in dom[i])]
        T = co[ids]
        K = 14
        V, U, Wt = [], [], []
        r_truoc = 0.05
        for li, p in enumerate(duong):
            d = (duong[min(li + 1, len(duong) - 1)] - duong[max(li - 1, 0)]).normalized()
            q = T - np.array(p)
            dd = q @ np.array(d)
            gan = q[np.abs(dd) < 0.035]
            r = np.percentile(np.linalg.norm(gan - np.outer(gan @ np.array(d), d), axis=1), 90) if len(gan) > 3 else r_truoc
            r_truoc = r = min(r, 0.075)
            r += a["le"] + (0.004 if li < 5 else 0.004 + 0.012 * (li - 4) / 5) - (0.024 if li == 0 else 0.008 if li == 1 else 0)
            e1 = d.orthogonal().normalized()
            if li:
                e1 = (e_truoc - d * e_truoc.dot(d)).normalized()
            e_truoc = e1; e2 = d.cross(e1)
            sd = sodot[giu[li]]
            for i in range(K + 1):
                t = 2 * math.pi * (i % K) / K
                rr = r * (1 + 0.07 * math.sin(t * 4 + li * 2.3))
                diem = p + (e1 * math.cos(t) + e2 * math.sin(t)) * rr
                V.append(diem)
                U.append((i / K * 0.25 + (0.1 if ben == "l" else 0.6), 0.9 - 0.9 * li / (len(duong) - 1)))
                w = float(muot(0.8, 1.2, sd))
                wd = {"upperarm_" + ben: 1 - w, "lowerarm_" + ben: w}
                if li == 0:
                    wd = {"upperarm_" + ben: 0.4, "clavicle_" + ben: 0.6}
                Wt.append(wd)
        WW = K + 1
        F = [(l * WW + i, l * WW + i + 1, (l + 1) * WW + i + 1, (l + 1) * WW + i) for l in range(len(duong) - 1) for i in range(K)]
        o = luoi("tayao_" + ben, V, F, U, m_ao)
        gan_trong_so(o, khung, Wt)
        out.append(o)
    # quần
    if a["kieu"] == "somi":
        o = than.copy(); o.data = than.data.copy(); o.name = "quan"
        bpy.context.scene.collection.objects.link(o)
        if o.data.shape_keys:
            o.shape_key_clear()
        z_tren = b["pelvis"].head_local.z + 0.045
        gau_q = b["foot_l"].head_local.z + 0.04
        bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bm.normal_update()
        bo = [v for v in bm.verts if not (la_than[v.index] and gau_q < v.co.z < z_tren and not tay_[v.index] and not dom[v.index].startswith("upperarm"))]
        for v in bm.verts:
            v.co += v.normal * (0.014 + 0.016 * float(muot(z_tren - 0.15, z_tren - 0.45, v.co.z)) + 0.005 * math.sin(v.co.z * 70 + v.co.x * 40))
        bmesh.ops.delete(bm, geom=bo, context="VERTS")
        bm.to_mesh(o.data); bm.free()
        o.data.materials.clear(); o.data.materials.append(vat_lieu("quan", (0.028, 0.025, 0.02), nham=0.85, spec=0.12, hai_mat=True))
        for p in o.data.polygons:
            p.material_index = 0
        o.modifiers.new("xuong", "ARMATURE").object = khung
        out.append(o)

    # bỏ phần thân bị áo che (và toàn bộ lưới phụ trợ)
    z_vai = z_co - 0.05 * c["chieu_cao"] / 1.62
    bo = []
    for i in range(len(co)):
        n = dom[i]; z = co[i][2]
        if not la_than[i]:
            bo.append(i)
        elif n.startswith("thigh") or n in ("pelvis",) or n.startswith("spine") or n.startswith("breast") or n.startswith("clavicle"):
            trong_quan = a["kieu"] == "somi"
            if z < z_vai or trong_quan and z < b["pelvis"].head_local.z:
                bo.append(i)
        elif n.startswith("upperarm"):
            bo.append(i)
        elif n.startswith("calf") and (a["kieu"] == "somi" and z > b["foot_l"].head_local.z + 0.08 or a["kieu"] == "vay" and z > gau + 0.16):
            bo.append(i)
    return out, bo


def xoa_dinh(ob, ids):
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in ids], context="VERTS")
    bm.to_mesh(ob.data); bm.free()


# ---------------------------------------------------------------- tóc
def tex_toc(c):
    W, H = 1024, 1024
    rng = np.random.default_rng(5)
    alpha = np.zeros((H, W), np.float32); sang = np.zeros((H, W), np.float32)
    rows = np.arange(H); t = rows / H                        # t=0 đỉnh ảnh (Blender hàng 0 là đáy) -> ngọn
    for cot in range(4):
        x0 = cot * 256
        for s in range(46 if cot < 3 else 18):
            x = x0 + 128 + rng.normal(0, 48)
            x = min(max(x, x0 + 8), x0 + 247)
            dich = x0 + 128 + (x - x0 - 128) * rng.uniform(0.15, 1.0)
            day = rng.uniform(0.7, 2.0)
            het = rng.uniform(0.0, 0.45)                     # ngọn so le
            pha, bien = rng.uniform(0, 6.28), rng.uniform(1, 7)
            g = rng.uniform(0.35, 1.0) * (2.2 if rng.random() < 0.06 else 1.0)
            xs = x + (dich - x) * (1 - t) ** 2 + np.sin(t * 9 + pha) * bien
            rong = day * np.clip((t - het) / 0.3, 0, 1)
            for d in range(-4, 5):
                cx = np.round(xs).astype(int) + d
                m = (cx >= x0 + 2) & (cx < x0 + 254) & (rong > 0.15)
                a = np.clip(rong - np.abs(cx - xs) + 0.5, 0, 1)
                np.maximum.at(alpha, (rows[m], cx[m]), a[m])
                sang[rows[m], cx[m]] = np.where(a[m] > 0.4, g, sang[rows[m], cx[m]])
    mau = np.array(c["toc"]["mau"], np.float32)
    rgb = mau * (0.55 + 0.9 * sang)[..., None]
    rgb[alpha < 0.1] = mau
    return luu_anh(c["ten"] + "_toc", np.dstack([rgb, alpha]))


def lam_toc(c, than, khung, ao, moc3):
    t = c["toc"]; rng = random.Random(11)
    me = than.data
    b = khung.data.bones
    z_toc = moc3[16][2]; z_mat = moc3[0][2]; z_m = moc3[9][2]
    y_dau = (moc3[14][1] + moc3[15][1]) / 2
    verts = [v.co.copy() for v in me.vertices]
    polys = [list(p.vertices) for p in me.polygons]
    for o in ao:
        k = len(verts)
        verts += [v.co.copy() for v in o.data.vertices]
        polys += [[i + k for i in p.vertices] for p in o.data.polygons]
    bvh = BVHTree.FromPolygons(verts, polys)
    # chân tóc
    me.calc_loop_triangles()
    tam, dien = [], []
    for tr in me.loop_triangles:
        p = [me.vertices[i].co for i in tr.vertices]
        g = (p[0] + p[1] + p[2]) / 3
        truoc = g.y < y_dau - 0.01
        nguong = z_toc - 0.006 if truoc else (z_mat - 0.01 if g.y < y_dau + 0.03 else z_m + 0.005)
        if g.z > nguong and tr.material_index != 2:
            tam.append((p, tr.normal.copy())); dien.append(tr.area)
    tren = max(v.z for p, n in tam for v in p)
    cx = 0.0
    mat_P = Vector(moc3[0]); mat_T = Vector(moc3[1])
    nua_rong = abs(moc3[15][0] - moc3[14][0]) / 2
    V, F, UV, W = [], [], [], []
    anh = tex_toc(c)
    m = vat_lieu("toc", anh=anh, nham=0.48 if t["mau"][0] < 0.1 else 0.65, alpha=True, hai_mat=True, spec=0.12)
    cao = c["chieu_cao"] / 1.62

    def lay():
        p, n = rng.choices(tam, weights=dien)[0]
        a, bb = rng.random(), rng.random()
        if a + bb > 1:
            a, bb = 1 - a, 1 - bb
        return p[0] + (p[1] - p[0]) * a + (p[2] - p[0]) * bb, n

    def mot_dai(goc_, n, dai, rong, lop, cum, ngoi):
        che = t["che"]
        S = 10 if che != "ngan" else 4
        buoc = dai / S
        p = goc_ + n * 0.002
        x_ben = 1 if goc_.x > ngoi else -1
        truoc_dau = goc_.y < y_dau + 0.01 and goc_.z > z_mat + 0.02
        duong = [p.copy()]
        tiep = Vector((x_ben * 0.6, -0.25, 0.0))
        if che == "roi":
            tiep = Vector((x_ben * rng.uniform(0.2, 1), rng.uniform(-0.7, 0.3), rng.uniform(0, 0.15)))
        if che == "ngan":
            tiep = Vector((rng.uniform(-0.3, 0.3), -0.8, -0.2))
        if truoc_dau and che == "nua" and x_ben > 0:
            tiep = Vector((0.15, -1.0, 0.0))
        if che == "kin" and goc_.y < y_dau + 0.035:
            tiep = Vector((x_ben * 0.15, -1.0, 0.0))
        d = (tiep - n * tiep.dot(n)).normalized()
        le = 0.004 + lop * 0.013 * cao
        for i in range(S):
            s = (i + 1) / S
            trong = Vector((0, 0, -1))
            d = (d * (0.55 if i < 2 else 0.35) + trong * (0.45 if i < 2 else 0.65))
            if che == "roi":
                d += Vector((math.sin(i * 0.8 + cum), math.cos(i * 0.6 + cum * 2), 0)) * 0.07
            if che == "ngan":
                d = d * 0.6 + trong * 0.1
            d.normalize()
            q = p + d * buoc
            # che mặt theo kiểu
            gan_mat = q.z > z_m - 0.09 and q.z < z_toc + 0.01 and q.y < y_dau - 0.015
            if che == "nua" and gan_mat:
                if x_ben < 0:
                    mep = -nua_rong * (1.02 if q.z > z_m else 0.75)
                    q.x = min(q.x, q.x * 0.4 + (mep - 0.006) * 0.6) if q.x > mep else q.x
                elif truoc_dau:
                    dich_x = mat_T.x * (0.45 + 1.2 * (cum % 7) / 7)
                    q.x += (dich_x - q.x) * 0.35
            elif che == "kin" and gan_mat and goc_.y < y_dau + 0.035:
                if goc_.y < y_dau + 0.01 or abs(q.x) < nua_rong:
                    xt = nua_rong * (((cum * 0.618) % 1) * 2 - 1)
                    if abs(xt - mat_P.x) < 0.025:                        # chừa khe cho đúng một con mắt
                        xt = mat_P.x + math.copysign(0.025 + 0.006 * (cum % 3), xt - mat_P.x)
                    q.x += (xt - q.x) * 0.3
            elif che == "ngan" or che == "roi":
                pass
            elif gan_mat and abs(q.x) < nua_rong * 0.9 and goc_.y > y_dau:
                q.x = math.copysign(nua_rong, goc_.x or 1)
            loc, nn, _, kc = bvh.find_nearest(q)
            if loc is not None:
                ra = (q - loc).dot(nn)
                can = le * min(1.0, 0.25 + s * 2.2)
                if ra < can and kc < 0.09:
                    q = q + nn * (can - ra)
            d = (q - p).normalized() if (q - p).length > 1e-5 else trong
            p = q
            duong.append(p.copy())
        cot = rng.choice((0, 1, 2, 2, 3 if che == "roi" else 0))
        u0, u1 = cot / 4 + 0.004, (cot + 1) / 4 - 0.004
        k0 = len(V)
        for i, p in enumerate(duong):
            s = i / S
            dd = (duong[min(i + 1, S)] - duong[max(i - 1, 0)]).normalized()
            loc, nn, _, _ = bvh.find_nearest(p)
            ngang = dd.cross(nn)
            if ngang.length < 0.2:
                ngang = dd.cross(Vector((0, -1, 0)))
            ngang.normalize()
            w = rong * (0.55 + 0.45 * min(1, s * 3)) * (1 - 0.55 * s ** 2)
            for j, dau in enumerate((-1, 1)):
                diem = p + ngang * (w / 2 * dau)
                V.append(diem); UV.append((u1 if j else u0, 1 - s * 0.99))
                z = diem.z
                z_cam = moc3[13][2]
                if z > z_cam - 0.02:
                    W.append({"head": 1})
                else:
                    u = min(1.0, (z_cam - 0.02 - z) / (0.14 * cao))
                    v = float(muot(z_cam - 0.3 * cao, z_cam - 0.18 * cao, z))
                    W.append({"head": 1 - u, "neck_01": u * (1 - u) * 1.5, "spine_03": u * v, "spine_02": u * (1 - v)})
        for i in range(S):
            a = k0 + i * 2
            F.append((a, a + 1, a + 3, a + 2))

    so = 0
    cum = 0
    S_toc = 10 if t["che"] != "ngan" else 4
    while so < t["so"]:
        goc_, n = lay()
        dai = rng.uniform(*t["dai"]) * cao
        lop = rng.random()
        cum += 1
        for _ in range(rng.randint(2, 5)):
            g2 = goc_ + Vector((rng.gauss(0, 0.006), rng.gauss(0, 0.006), rng.gauss(0, 0.003)))
            mot_dai(g2, n, dai * rng.uniform(0.8, 1.05), t["rong"] * cao * rng.uniform(0.6, 1.3), lop, cum, 0.012 if t["che"] == "nua" else 0.0)
            so += 1
    dinh = [(p, n_, d_) for (p, n_), d_ in zip(tam, dien) if p[0].z > z_toc + 0.012]
    for i in range(t.get("phu", 110) if t["che"] != "ngan" else 0):     # lớp phủ đỉnh đầu
        p, n_, _ = rng.choices(dinh, weights=[x[2] for x in dinh])[0]
        g2 = (p[0] + p[1] + p[2]) / 3 + Vector((rng.gauss(0, 0.008), rng.gauss(0, 0.008), 0))
        mot_dai(g2, n_, rng.uniform(0.16, 0.3) * cao, 0.022 * cao, 0.1, i, 0.012 if t["che"] == "nua" else 0.0)
    if t["che"] in ("nua", "kin", "roi"):                       # lọn con rủ trước mặt
        for i in range({"nua": 16, "roi": 7, "kin": 60}[t["che"]]):
            x = rng.uniform(-0.02, nua_rong * 0.9) if t["che"] == "nua" else rng.uniform(-nua_rong * 0.9, nua_rong * 0.9)
            if t["che"] == "kin" and abs(x - mat_P.x) < 0.023:
                continue
            hit = bvh.ray_cast(Vector((x, moc3[6][1] - 0.01, tren + 0.3)), Vector((0, 0, -1)))
            if hit[0] is None:
                hit = bvh.ray_cast(Vector((x, y_dau - 0.05, tren + 0.3)), Vector((0, 0, -1)))
            if hit[0] is not None and hit[0].z > z_toc - 0.02:
                mot_dai(hit[0], hit[1], rng.uniform(*t["dai"]) * cao * 0.8, (0.004 if t["che"] == "nua" else (0.007 if t["che"] == "roi" else 0.016)), 0.5, i, 0.012 if t["che"] == "nua" else 0.0)
    ob = luoi("toc", V, F, UV, m)
    ob.shape_key_add(name="Basis", from_mix=False)
    kh = ob.shape_key_add(name="ha", from_mix=False)
    for i, v in enumerate(ob.data.vertices):
        q = v.co.copy()
        if q.y < y_dau - 0.02:
            wz = float(muot(z_m - 0.32 * cao, z_m - 0.1 * cao, q.z) * (1 - muot(z_mat + 0.01, z_toc + 0.02, q.z)))
            if t["che"] == "kin":
                wz = float(muot(z_m - 0.25 * cao, z_m - 0.08 * cao, q.z) * (1 - muot(z_m + 0.01, z_mat + 0.01, q.z)))
            mep = nua_rong * (0.74 + 0.4 * ((i // (2 * (S_toc + 1))) % 13) / 13)
            if wz > 0 and abs(q.x) < mep:
                q.x += (math.copysign(mep, q.x or 1) - q.x) * wz * (0.45 if t["che"] == "kin" else 0.95)
        kh.data[i].co = q
    gan_trong_so(ob, khung, W)
    return ob


# ---------------------------------------------------------------- chuyển động
def dat_pose(khung, goc_, dich):
    """goc_: {xương: [(trục thế giới, độ), ...]}, dich: (x,y,z) thế giới cho pelvis."""
    for pb in khung.pose.bones:
        R = pb.bone.matrix_local.to_quaternion()
        q = Quaternion()
        for truc, a in goc_.get(pb.name, []):
            q = Quaternion(truc, math.radians(a)) @ q
        pb.rotation_quaternion = R.inverted() @ q @ R
        pb.location = R.inverted() @ Vector(dich) if pb.name == "pelvis" else Vector()


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def them(g, ten, truc, a):
    g.setdefault(ten, []).append((truc, a))


def nen_tu_the(c, g):
    them(g, "neck_01", Y, c["nghieng"] * 0.55); them(g, "head", Y, c["nghieng"] * 0.75)
    them(g, "neck_01", X, c["cui"] * 0.6); them(g, "head", X, c["cui"] * 0.4)
    them(g, "head", Z, -c["nghieng"] * 0.25)


def bac(t, moc_):
    """nội suy bậc thang có bật nhanh giữa các mốc [(khung, giá trị)]."""
    v = moc_[0][1]
    for (f0, a), (f1, b) in zip(moc_, moc_[1:]):
        if f0 <= t <= f1:
            return a + (b - a) * float(muot(0, 1, (t - f0) / max(f1 - f0, 1e-6)))
        if t > f1:
            v = b
    return v


def pose_dung(c, f):
    g = {}; nen_tu_the(c, g)
    s = math.sin(2 * math.pi * f / 120); s2 = math.sin(4 * math.pi * f / 120 + 1)
    them(g, "spine_01", Y, 1.4 * s); them(g, "spine_02", X, 0.9 * s2); them(g, "spine_03", Y, -0.8 * s)
    j = bac(f, [(0, 0), (36, 0), (38, 1), (41, 0.8), (43, 0), (84, 0), (86, -0.6), (88, 0.9), (90, -0.3), (94, 0)])
    them(g, "head", Y, 17 * j); them(g, "head", Z, 11 * j); them(g, "neck_01", X, -5 * j)
    them(g, "clavicle_l", Y, -7 * max(j, 0))
    for i, ben in enumerate("lr"):
        them(g, "upperarm_" + ben, X, 1.2 * s2 * (1 - 2 * i))
        k = bac(f, [(0, 0), (60 + i * 5, 0), (62 + i * 5, 1), (64 + i * 5, 0)])
        for n in ("index", "middle", "ring", "pinky"):
            them(g, "%s_01_%s" % (n, ben), Y, 14 * k * (1 - 2 * i))
    tho = 0.06 * max(0, s2) + 0.5 * max(0, j)
    return g, (0.006 * s, 0, 0), c["ha_nghi"] + tho * 0.15


def pose_tien(c, f):
    T = 48
    buoc = [0, 0, 0, 0.12, 0.2, 0.2, 0.2, 0.42, 0.5, 0.5, 0.5, 0.5, 0.6, 0.72, 0.72, 0.72, 0.9, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
    ph = buoc[(f % T) // 2]
    g = {}; nen_tu_the(c, g)
    a = math.sin(2 * math.pi * ph); co_ = math.cos(2 * math.pi * ph)
    them(g, "spine_01", X, 7); them(g, "spine_02", X, 5 + 3 * abs(a)); them(g, "spine_02", Y, 6 * a); them(g, "spine_03", Z, 5 * co_)
    them(g, "thigh_l", X, -20 * a); them(g, "calf_l", X, 26 * max(0, co_)); them(g, "foot_l", X, 20 * a - 26 * max(0, co_))
    them(g, "thigh_r", X, 9 * a); them(g, "calf_r", X, 8 * max(0, -co_)); them(g, "foot_r", X, -9 * a - 8 * max(0, -co_)); them(g, "thigh_r", Z, -8)
    them(g, "upperarm_l", X, -18 - 9 * a); them(g, "lowerarm_l", X, -16)
    them(g, "upperarm_r", X, 5 * a - 3); them(g, "lowerarm_r", X, -4 - 6 * max(0, co_))
    j = bac(f % T, [(0, 0), (15, 0), (16, 1), (21, 1), (23, 0), (34, 0), (35, -0.7), (38, 0)])
    them(g, "head", Y, 15 * j); them(g, "head", Z, -9 * j); them(g, "head", X, -6)
    return g, (0.02 * a, 0, -0.022 * abs(a) * c["chieu_cao"] / 1.62), c["ha_nghi"] + 0.06 * max(0, j)


def pose_vo(c, f):
    g = {}; nen_tu_the(c, g)
    lao = bac(f, [(0, 0), (7, -0.10), (13, 1.08), (17, 1.0)])
    run_ = math.sin(f * 2.7) * (1 if f > 14 else 0)
    k = max(lao, 0)
    for ten in ("neck_01", "head"):          # giật thẳng cổ rồi chúi mặt tới
        them(g, ten, Y, -c["nghieng"] * (0.5 if ten == "neck_01" else 0.65) * k)
    them(g, "spine_01", X, 14 * lao); them(g, "spine_02", X, 11 * lao); them(g, "spine_03", X, 7 * lao)
    them(g, "neck_01", X, -12 * lao - c["cui"] * 0.6 * k); them(g, "head", X, -19 * lao - c["cui"] * 0.4 * k)
    them(g, "head", Y, 4 * run_); them(g, "head", Z, 3 * math.sin(f * 1.9) * k)
    for i, ben in enumerate("lr"):
        s = 1 - 2 * i
        tre = bac(f, [(0, 0), (8 + i * 2, 0), (14 + i * 2, 1.06), (17 + i * 2, 1.0)])
        them(g, "upperarm_" + ben, X, (-72 - 14 * i - 3 * run_ + 25 * c["gu"]) * tre)
        them(g, "upperarm_" + ben, Z, -s * 9 * tre)
        them(g, "lowerarm_" + ben, X, -20 * tre)
        them(g, "hand_" + ben, X, 18 * tre)
        for n in ("index", "middle", "ring", "pinky"):
            them(g, "%s_01_%s" % (n, ben), Y, s * 13 * tre * {"index": -0.6, "middle": 0, "ring": 0.6, "pinky": 1.2}[n])
    them(g, "thigh_l", X, -32 * k); them(g, "calf_l", X, 24 * k); them(g, "foot_l", X, 8 * k)
    them(g, "thigh_r", X, 14 * k); them(g, "foot_r", X, -8 * k)
    h = c["chieu_cao"] / 1.62
    ha = bac(f, [(0, c["ha_nghi"]), (8, c["ha_nghi"]), (12, 1.0), (40, 1.0)])
    return g, (0.004 * run_, -0.34 * lao * h, -0.05 * k * h), ha


CLIP = (("dung", 120, pose_dung), ("tien", 48, pose_tien), ("vo", 40, pose_vo))


def chuyen_dong(c, khung, than):
    bpy.context.scene.render.fps = 30
    for pb in khung.pose.bones:
        pb.rotation_mode = "QUATERNION"
    khung.animation_data_create()
    key = than.data.shape_keys
    key.animation_data_create()
    for ten, n, ham in CLIP:
        act = bpy.data.actions.new(ten); khung.animation_data.action = act
        act2 = bpy.data.actions.new(ten + "_mieng"); key.animation_data.action = act2
        for f in range(n + 1):
            g, d, ha = ham(c, f % n if ten != "vo" else f)
            dat_pose(khung, g, d)
            for pb in khung.pose.bones:
                pb.keyframe_insert("rotation_quaternion", frame=f)
                if pb.name == "pelvis":
                    pb.keyframe_insert("location", frame=f)
            key.key_blocks["ha"].value = ha
            key.key_blocks["ha"].keyframe_insert("value", frame=f)
        for dt, a in ((khung.animation_data, act), (key.animation_data, act2)):
            tr = dt.nla_tracks.new(); tr.name = ten
            tr.strips.new(ten, 0, a)
            tr.mute = True
            dt.action = None
    dat_pose(khung, {}, (0, 0, 0)); key.key_blocks["ha"].value = 0


# ---------------------------------------------------------------- ảnh soi
def soi(c, khung, than):
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.view_settings.look = "None"
    s.render.image_settings.file_format = "PNG"
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    nen = w.node_tree.nodes["Background"]
    den = []

    def bat(ds):
        for o in den:
            bpy.data.objects.remove(o)
        den.clear()
        for vt, tam, e, mau, r in ds:
            l = bpy.data.objects.new("den", bpy.data.lights.new("den", "AREA")); s.collection.objects.link(l)
            l.data.energy = e; l.data.size = r; l.data.color = mau
            l.location = vt
            l.rotation_euler = (tam - Vector(vt)).to_track_quat("-Z", "Y").to_euler()
            den.append(l)

    def chup(ten, clip, f, goc_, xa, lens, res, sang):
        g, d, ha = dict((a, h) for a, _, h in CLIP)[clip](c, f)
        dat_pose(khung, g, d); than.data.shape_keys.key_blocks["ha"].value = ha
        bpy.context.view_layer.update()
        dau = khung.matrix_world @ khung.pose.bones["head"].head
        H = c["chieu_cao"]
        if goc_ == "mat":
            tam = dau + Vector((0, 0, 0.055 * H / 1.62))
            cam.location = tam + Vector((0.06, -xa, -0.07))
        else:
            tam = Vector((0, 0, H * 0.52))
            cam.location = Vector((xa * math.sin(goc_), -xa * math.cos(goc_), H * 0.62))
        cam.data.lens = lens
        cam.rotation_euler = (tam - cam.location).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = res
        if sang == "do":
            nen.inputs["Color"].default_value = (0.004, 0.001, 0.001, 1)
            bat([((0.5, tam.y - 0.55, tam.z + 0.55), tam, 7.0, (1, 0.09, 0.05), 0.25), ((-0.9, tam.y + 0.5, tam.z + 0.2), tam, 9.0, (0.35, 0.02, 0.02), 0.5),
                 ((-0.3, tam.y - 1.2, tam.z - 0.5), tam, 3.5, (0.5, 0.55, 0.7), 0.6)])
        else:
            nen.inputs["Color"].default_value = (0.06, 0.065, 0.07, 1)
            bat([((-0.9, tam.y - 1.3, tam.z + 0.6), tam, 30, (1, 0.96, 0.9), 0.7), ((1.3, tam.y - 0.7, tam.z), tam, 9, (0.7, 0.8, 1), 1.0),
                 ((0.6, tam.y + 0.9, tam.z + 0.7), tam, 25, (0.8, 0.85, 1), 0.6)])
        s.render.filepath = os.path.join(GOC, "anh_mau", "soi_%s_%s.png" % (c["ten"], ten))
        bpy.ops.render.render(write_still=True)

    xa = 2.9 * c["chieu_cao"] / 1.62
    chup("mat", "dung", 0, "mat", 0.72, 85, (600, 750), "thuong")
    chup("mat_do", "dung", 39, "mat", 0.72, 85, (600, 750), "do")
    chup("vo_do", "vo", 24, "mat", 0.80, 70, (600, 750), "do")
    chup("toan", "dung", 0, 0.0, xa, 55, (500, 900), "thuong")
    chup("toan_do", "dung", 0, 0.12, xa, 55, (500, 900), "do")
    chup("nghieng", "tien", 8, 1.15, xa, 55, (500, 900), "thuong")
    chup("vo_toan", "vo", 24, 0.55, xa, 50, (700, 900), "thuong")
    dat_pose(khung, {}, (0, 0, 0)); than.data.shape_keys.key_blocks["ha"].value = 0


def dung(ten):
    c = dict(MA[ten], ten=ten)
    than, khung, do, mo_than, la_than, anh_da = tao_nguoi(c)
    obs = [than] + list(do.values())
    lech = tu_the_goc(c, khung, obs, mo_than)
    lech, ty_le = chuan_co(c, khung, obs, lech, la_than)
    c["khung"] = khung
    # mốc mặt: chỉ số đỉnh lấy từ người mẫu (ma/moc.npy)
    idx = np.load(os.path.join(TX, "moc.npy"))
    moc3 = [tuple(than.data.vertices[int(i)].co) for i in idx]
    mat_va_da(c, than, do, moc3, anh_da, la_than)
    ha_mieng(c, than, do, lech, moc3, ty_le)
    if "Teeth" in do:
        o = do["Teeth"]
        kk = o.data.shape_keys.key_blocks["ha"]
        xuong_ = np.array([k_.co - v.co for k_, v in zip(kk.data, o.data.vertices)])
        o.shape_key_clear()
        md = o.modifiers.new("giam", "DECIMATE"); md.ratio = c.get("rang_giam", 0.2)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier="giam")
        o.shape_key_add(name="Basis", from_mix=False)
        kk = o.shape_key_add(name="ha", from_mix=False)
        d_ = Vector(xuong_[np.argmax(np.linalg.norm(xuong_, axis=1))])
        for i, v in enumerate(o.data.vertices):
            if v.co.z < moc3[9][2]:
                kk.data[i].co = v.co + d_ * (1.0 if v.co.y < moc3[9][1] + 0.035 else 0.65)
    ds = doc_trong_so(than, khung)
    ao, bo = may_ao(c, than, khung, moc3, la_than)
    xoa_dinh(than, bo)
    toc = lam_toc(c, than, khung, ao, moc3)
    for o in obs:
        if o != than:
            gan = o.vertex_groups
            o.vertex_groups.clear()
            gan_trong_so(o, khung, [{"head": 1}] * len(o.data.vertices))
        else:
            o.modifiers.new("xuong", "ARMATURE").object = khung
    # gộp một lưới
    for o in bpy.context.scene.objects:
        o.select_set(False)
    tat = obs + ao + [toc]
    for o in tat:
        if o.data.uv_layers:
            o.data.uv_layers.active.name = "UVMap"
            for lp in [l.name for l in o.data.uv_layers if l.name != "UVMap"]:
                o.data.uv_layers.remove(o.data.uv_layers[lp])
        o.select_set(True)
    dem = [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in tat]
    bpy.context.view_layer.objects.active = than
    bpy.ops.object.join()
    than.name = ten
    for md in list(than.modifiers):
        than.modifiers.remove(md)
    than.parent = khung
    than.modifiers.new("xuong", "ARMATURE").object = khung
    khung.name = "xuong_" + ten
    print("KQ phan", [(o_, n_) for o_, n_ in dem])
    tg = sum(len(p.vertices) - 2 for p in than.data.polygons)
    z = [v.co.z for v in than.data.vertices]
    print("KQ", ten, "tam giac", tg, "cao", min(z), max(z))
    chuyen_dong(c, khung, than)
    bpy.ops.export_scene.gltf(filepath=os.path.join(GOC, "mo_hinh", ten + ".glb"), export_format="GLB", export_apply=False,
                              export_morph=True, export_animations=True, export_animation_mode="NLA_TRACKS", export_morph_animation=True,
                              export_force_sampling=True, export_image_format="AUTO", export_def_bones=False)
    soi(c, khung, than)


def tim_moc():
    """tìm chỉ số đỉnh của các mốc mặt trên người mẫu nữ."""
    c = dict(MA["ma"], tuoi=0.55, nang=0.2, cao=0.55, mo_mat=0.0, da="middleage_asian_female", rang=False)
    than, khung, do, mo_, la_than, _ = tao_nguoi(c)
    co = np.array([v.co for v in than.data.vertices])
    top = co[la_than, 2].max(); cz = top - 0.115; s = 0.26 / 1024
    idx = []
    for px, py in MOC_MAU:
        x, z = (px - 512) * s, cz + (512 - py) * s
        d = np.hypot(co[:, 0] - x, co[:, 2] - z)
        ung = np.nonzero(la_than & (d < max(d[la_than].min() * 1.3, 0.004)))[0]
        idx.append(ung[np.argmin(co[ung, 1])])
    np.save(os.path.join(TX, "moc.npy"), np.array(idx))


os.makedirs(TX, exist_ok=True)
if not os.path.exists(os.path.join(TX, "moc.npy")):
    tim_moc()
chon = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(MA)
for t_ in chon:
    dung(t_)
