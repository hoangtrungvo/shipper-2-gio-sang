# Quái, ma và người khuya. Chạy: blender -b -P dung_quai.py -> mo_hinh/quai.glb
import os
DAY = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(DAY, "dung_pho.py"), encoding="utf-8").read()
__file__ = os.path.join(DAY, "dung_pho.py")
exec(src[:src.index("# ---------- nhà ống")])

DA = vl("da", (0.62, 0.45, 0.34), 0.6)
DA_CH = vl("da_chet", (0.48, 0.54, 0.5), 0.55)
TOC = vl("toc", (0.02, 0.02, 0.025), 0.35)
BAC_TOC = vl("toc_bac", (0.6, 0.6, 0.62), 0.5)
RUOT = vl("ruot", (0.42, 0.05, 0.07), 0.18)
MAT_DO = vl("mat_do", (1.0, 0.08, 0.02), 0.4, phat=9.0)
TRANG = vl("trang_mat", (0.95, 0.97, 0.9), 0.4, phat=2.5)
LONG = vl("long_cho", (0.015, 0.015, 0.018), 0.7)
AO_TR = vl("ao_trang", (0.6, 0.62, 0.6), 0.8)
AO_NAU = vl("ao_nau", (0.28, 0.17, 0.1), 0.85)
AO_XANH = vl("ao_lam", (0.08, 0.18, 0.34), 0.8)
AO_DO = vl("ao_do", (0.5, 0.07, 0.06), 0.8)
QUAN = vl("quan", (0.05, 0.05, 0.07), 0.85)
GIAY_D = vl("giay_do", (0.75, 0.06, 0.08), 0.9, phat=0.25)
GIAY_V = vl("giay_vang", (0.85, 0.6, 0.08), 0.9, phat=0.25)
GIAY_T = vl("giay_trang", (0.88, 0.85, 0.76), 0.9, phat=0.2)
GIAY_X = vl("giay_xanh", (0.08, 0.35, 0.6), 0.9, phat=0.25)
NON = vl("non_la", (0.62, 0.5, 0.25), 0.9)


exec(open(os.path.join(DAY, "nguoi_3d.py"), encoding="utf-8").read())


def muot(tu, mat_, voxel=0.018, dec=0.3):
    """đúc các mảnh từ vị trí `tu` thành một khối mịn."""
    bpy.ops.object.select_all(action="DESELECT")
    ds = parts[tu:]
    for o in ds:
        o.select_set(True)
    bpy.context.view_layer.objects.active = ds[0]
    if len(ds) > 1:
        bpy.ops.object.join()
    o = ds[0]
    del parts[tu + 1:]
    for ten, kieu in (("r", "REMESH"), ("s", "SMOOTH"), ("d", "DECIMATE")):
        m = o.modifiers.new(ten, kieu)
        if kieu == "REMESH":
            m.mode = "VOXEL"; m.voxel_size = voxel
        elif kieu == "SMOOTH":
            m.iterations = 5; m.factor = 0.6
        else:
            m.ratio = dec
        bpy.ops.object.modifier_apply(modifier=ten)
    o.data.materials.clear(); o.data.materials.append(mat_)
    for p in o.data.polygons:
        p.material_index = 0; p.use_smooth = True


def khuc(ds, r, mat_, **kw):
    """chuỗi ống + khớp tròn qua các điểm, đúc mịn."""
    tu = len(parts)
    rs = r if isinstance(r, list) else [r] * len(ds)
    for i in range(len(ds) - 1):
        ong(ds[i], ds[i + 1], rs[i], mat_, r2=rs[i + 1], canh=14)
    for p, rr in zip(ds, rs):
        cau(p, rr, mat_, phan=2)
    muot(tu, mat_, **kw)


def nguoi(ten, ao, quan=QUAN, nghieng=0.0, cao=1.0, dau_=True, toc=TOC, da=DA, ngoi=False, kieu="ngan", tay=None, ngan=False, gia=False):
    d = than_nguoi(ao, da, quan, nghieng, cao, ngoi, tay, ngan)
    if dau_:
        khuon_mat(d, da, toc, kieu, gia=gia)
    else:
        ong((d[0], d[1], d[2] - 0.12), (d[0], d[1], d[2] - 0.08), 0.046, RUOT, canh=18)
        ong((d[0], d[1], d[2] - 0.09), (d[0], d[1], d[2] - 0.05), 0.014, GIAY_T, canh=8)
        for i in range(9):
            x, y = d[0] + rng.uniform(-0.03, 0.03), d[1] + rng.uniform(-0.04, 0.0)
            ong((x, y - 0.02, d[2] - 0.09), (x * 1.3, y - 0.06, d[2] - rng.uniform(0.18, 0.34)), 0.007, RUOT, r2=0.002, canh=5)
    return d


# ---- người khuya
d = nguoi("ba_gia", AO_NAU, toc=BAC_TOC, ngoi=True, kieu="bui", gia=True)
for i in range(30):
    hop((0.07, 0.11, 0.003), (rng.uniform(-0.25, 0.25), -0.75 + rng.uniform(-0.2, 0.2), 0.02 + rng.random() * 0.05), GIAY_V, rz=rng.random() * 3)
for i in range(9):
    x, y = rng.gauss(0, 0.07), -0.75 + rng.gauss(0, 0.07)
    ong((x, y, 0.03), (x, y, rng.uniform(0.15, 0.4)), 0.035, vl("lua_q", (1.0, 0.45, 0.06), 0.8, phat=6.0), r2=0.0, canh=5)
gop("ba_gia")
d = nguoi("ong_say", AO_TR, nghieng=0.16, ngan=True, tay=[None, ((0.34, -0.03, 1.1), (0.4, -0.12, 0.9))])
ong((0.42, -0.15, 0.72), (0.42, -0.15, 0.94), 0.034, vl("chai", (0.05, 0.28, 0.1), 0.1))
gop("ong_say")
d = nguoi("be_ve_so", AO_DO, cao=0.64, ngan=True, tay=[None, ((0.2, -0.04, 0.72), (0.18, -0.2, 0.76))])
ong((d[0], d[1], d[2] + 0.07), (d[0], d[1], d[2] + 0.2), 0.24, NON, r2=0.01, canh=24)
for i in range(7):
    hop((0.07, 0.004, 0.15), (0.14 + i * 0.022, -0.27 - i * 0.003, 0.82), GIAY_T if i % 2 else GIAY_V, ry=(i - 3) * 0.13)
gop("be_ve_so")
d = nguoi("xe_om", AO_XANH, ngoi=True, nghieng=0.03)
hop((0.34, 0.95, 0.22), (0, 0.05, 0.36), vl("xeom", (0.1, 0.1, 0.12), 0.3), 0.08)
for y in (-0.55, 0.6):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.25, minor_radius=0.065, location=(0, y, 0.3), rotation=(0, math.pi / 2, 0))
    o = bpy.context.object; o.data.materials.append(CAO_SU); parts.append(o)
cau((d[0], d[1], d[2] + 0.04), 0.14, vl("non_bh", (0.1, 0.35, 0.2), 0.2), 1, 1.05, 0.8)
gop("xe_om")
d = nguoi("chi_ganh", AO_NAU, kieu="bui", tay=[((-0.32, -0.02, 1.2), (-0.42, -0.02, 1.4)), ((0.32, -0.02, 1.2), (0.42, -0.02, 1.4))])
ong((d[0], d[1], d[2] + 0.06), (d[0], d[1], d[2] + 0.22), 0.28, NON, r2=0.01, canh=24)
ong((-0.9, 0.03, 1.43), (0.9, 0.03, 1.43), 0.022, GO)
for s in (-1, 1):
    ong((s * 0.85, 0, 1.4), (s * 0.85, 0, 0.6), 0.006, SAT)
    ong((s * 0.85, 0, 0.4), (s * 0.85, 0, 0.6), 0.2, GO, r2=0.28, canh=18)
    for i in range(12):
        cau((s * 0.85 + rng.uniform(-0.17, 0.17), rng.uniform(-0.17, 0.17), 0.62), 0.07, vl("trai", (0.85, 0.45, 0.05), 0.5), phan=2)
gop("chi_ganh")
# ---- quái, ma
nguoi("khong_dau", AO_TR, dau_=False, da=DA_CH)
gop("khong_dau")
# ma lai: cái đầu bay kéo theo ruột
khuon_mat((0, 0, 0), DA_CH, TOC, "dai", MAT_DO)
for i in range(70):
    a, r = rng.uniform(0, 6.28), rng.uniform(0.05, 0.12)
    p0 = Vector((math.cos(a) * r, math.sin(a) * r * 0.7 + 0.03, 0.08))
    p1 = p0 * 1.5 + Vector((0, 0.08, -0.15))
    p2 = p1 + Vector((rng.uniform(-0.08, 0.08), rng.uniform(0, 0.2), -rng.uniform(0.15, 0.45)))
    if math.sin(a) > -0.5:
        ong(p0, p1, 0.007, TOC, r2=0.005, canh=5); ong(p1, p2, 0.005, TOC, r2=0.001, canh=5)
for k in range(3):
    p = Vector((rng.uniform(-0.03, 0.03), 0, -0.1))
    ds = [tuple(p)]
    for i in range(8):
        p = p + Vector((rng.uniform(-0.09, 0.09), rng.uniform(-0.02, 0.07), -rng.uniform(0.04, 0.09)))
        ds.append(tuple(p))
    khuc(ds, 0.028 - k * 0.006, RUOT, voxel=0.009, dec=0.4)
cau((0.01, 0.01, -0.22), 0.06, RUOT, 1, 0.8, 1.2)
gop("ma_lai")
# hình nhân giấy
for s in (-1, 1):
    ong((s * 0.1, 0, 0), (s * 0.08, 0, 0.6), 0.04, GIAY_X, r2=0.06, canh=6)
ong((0, 0, 0.55), (0, 0, 1.35), 0.27, GIAY_D, r2=0.13, canh=8)
for s in (-1, 1):
    ong((s * 0.12, 0, 1.28), (s * 0.55, 0, 0.95), 0.07, GIAY_D, r2=0.1, canh=6)
    hop((0.06, 0.02, 0.1), (s * 0.59, 0, 0.9), GIAY_T)
hop((0.3, 0.04, 0.08), (0, -0.16, 0.95), GIAY_V)
cau((0, 0, 1.55), 0.17, GIAY_T, 0.9, 0.7, 1.15)
for s in (-1, 1):
    cau((s * 0.06, -0.115, 1.59), 0.018, TOC, 1, 0.4, 1)
    cau((s * 0.085, -0.108, 1.52), 0.032, GIAY_D, 1, 0.25, 1)
hop((0.07, 0.02, 0.02), (0, -0.12, 1.47), GIAY_D)
ong((0, 0, 1.68), (0, 0, 1.85), 0.15, TOC, r2=0.1, canh=8)
gop("hinh_nhan")
# chó mực mắt đỏ
khuc([(0, 0.38, 0.55), (0, 0.05, 0.6), (0, -0.25, 0.66)], [0.16, 0.18, 0.22], LONG)
for x in (-0.14, 0.14):
    for y in (-0.25, 0.36):
        khuc([(x, y, 0.55), (x * 1.1, y + 0.08, 0.3), (x * 1.1, y - 0.02, 0.04)], [0.08, 0.045, 0.035], LONG)
khuc([(0, -0.3, 0.72), (0, -0.52, 0.86), (0, -0.72, 0.8)], [0.13, 0.11, 0.05], LONG)
for x in (-0.07, 0.07):
    ong((x, -0.47, 0.93), (x * 1.7, -0.44, 1.14), 0.045, LONG, r2=0.0, canh=6)
    cau((x * 0.75, -0.62, 0.88), 0.022, MAT_DO, phan=2)
khuc([(0, 0.46, 0.62), (0, 0.66, 0.8), (0, 0.72, 1.0)], [0.05, 0.035, 0.02], LONG)
for i in range(7):
    ong((-0.06 + i * 0.02, -0.68, 0.76), (-0.06 + i * 0.02, -0.69, 0.72), 0.008, TRANG, r2=0.0, canh=4)
gop("cho_ma")
# bóng đen hai mắt sáng: gầy trơ, tay dài quá gối
for sd in (-1, 1):
    loft(day_([((sd * 0.07, 0, 1.15), 0.07, 0.06), ((sd * 0.13, -0.03, 0.62), 0.032, 0.035), ((sd * 0.1, 0.02, 0.35), 0.035, 0.03), ((sd * 0.15, -0.02, 0.02), 0.02, 0.03)], 4), LONG, n=12, nep=0.12)
loft(day_([((0, 0, 1.12), 0.1, 0.07), ((0, 0.02, 1.42), 0.06, 0.045), ((0, -0.01, 1.68), 0.15, 0.09), ((0, -0.02, 1.88), 0.19, 0.07), ((0, -0.05, 1.98), 0.04, 0.04), ((0, -0.08, 2.08), 0.028, 0.028)], 5), LONG, n=24, nep=0.07)
for i in range(7):
    z = 1.5 + i * 0.05
    for sd in (-1, 1):
        loft([((sd * 0.01, -0.07, z + 0.02), 0.01, 0.008), ((sd * 0.09, -0.075, z), 0.008, 0.007), ((sd * 0.13, -0.03, z - 0.03), 0.004, 0.004)], LONG, n=5)
for sd in (-1, 1):
    khuyu, co = (sd * 0.34, 0.02, 1.34), (sd * 0.36, -0.06, 0.66)
    loft(day_([((sd * 0.17, -0.02, 1.86), 0.05, 0.05), (khuyu, 0.022, 0.022), (co, 0.014, 0.012)], 5), LONG, n=10, nep=0.15)
    ban_tay(co, (sd * 0.02, -0.01, -1), sd, LONG, 3.2)
khuon_mat((0, -0.09, 2.17), LONG)
for sd in (-1, 1):
    cau((sd * 0.034, -0.185, 2.186), 0.012, TRANG, phan=2)
gop("bong_den")

to_bui()
bpy.ops.export_scene.gltf(filepath=os.path.join(GOC, "mo_hinh", "quai.glb"), export_format="GLB", export_vertex_color="ACTIVE")
for i, o in enumerate(bpy.context.scene.objects):
    o.location = (i * 2.2, 0, 1.2 if o.name == "ma_lai" else 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(GOC, "blender", "quai.blend"))
print("KQ", [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in bpy.context.scene.objects])
