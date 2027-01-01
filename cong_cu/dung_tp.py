# Đồ thành phố: sạp chợ, cây, mộ, cầu, cao ốc, biển neon... Chạy: blender -b -P dung_tp.py
import os
DAY = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(DAY, "dung_pho.py"), encoding="utf-8").read()
__file__ = os.path.join(DAY, "dung_pho.py")
exec(src[:src.index("# ---------- nhà ống")])

BAT = vl("bat_do", (0.55, 0.10, 0.08), 0.8)
BAT_T = vl("bat_trang", (0.65, 0.62, 0.52), 0.85)
NHUA_V = vl("nhua_vang", (0.65, 0.42, 0.06), 0.45)
NHUA_D = vl("nhua_do2", (0.55, 0.07, 0.06), 0.45)
NHUA_X = vl("nhua_duong", (0.07, 0.22, 0.45), 0.45)
DA = vl("da_mo", (0.52, 0.54, 0.52), 0.8)
DA_T = vl("da_toi", (0.24, 0.26, 0.25), 0.9)
THAN = vl("than_cay", (0.16, 0.12, 0.08), 0.95)
GI = vl("gi_cau", (0.26, 0.13, 0.07), 0.65, 0.5)
BONG = vl("bong_den", (1.0, 0.68, 0.3), 0.4, phat=6.0)
LUA = vl("lua", (1.0, 0.45, 0.08), 0.8, phat=5.0)
HOA = vl("hoa", (0.75, 0.10, 0.25), 0.7)
HOA_V = vl("hoa_v", (0.9, 0.55, 0.05), 0.7)
NGOI = vl("cua_so", (0.9, 0.7, 0.38), 0.5, phat=1.4)
TUONG_T = vl("toa", (0.13, 0.15, 0.19), 0.85)

# sạp chợ đêm (mặt bán hàng quay về -Y)
for x in (-1.3, 1.3):
    for y in (-0.5, 0.7):
        ong((x, y, 0), (x, y, 2.35 if y > 0 else 2.05), 0.025, SAT, canh=6)
for i in range(9):
    hop((0.3, 1.55, 0.025), (-1.2 + i * 0.3, 0.05, 2.2), BAT if i % 2 else BAT_T, rx=math.radians(14))
hop((2.5, 0.8, 0.08), (0, 0.15, 0.86), GO, 0.01)
hop((2.46, 0.05, 0.55), (0, -0.24, 0.52), vl("bat_phu", (0.10, 0.16, 0.22), 0.95))
for i in range(14):
    x, y = rng.uniform(-1.05, 1.05), rng.uniform(-0.1, 0.4)
    hop((rng.uniform(0.15, 0.3), 0.18, rng.uniform(0.08, 0.28)), (x, y, 1.0), [NHUA_V, NHUA_D, NHUA_X, BAT_T, GO][i % 5], 0.025, rz=rng.uniform(-0.4, 0.4))
for x in (-0.7, 0.5):
    ong((x, -0.35, 2.0), (x, -0.35, 1.78), 0.004, NHUA, canh=4)
    cau((x, -0.35, 1.72), 0.065, BONG, phan=2)
for i, (x, y) in enumerate(((-0.9, -0.75), (0.15, -0.85), (0.95, -0.7))):
    m = [NHUA_D, NHUA_X, NHUA_V][i]
    hop((0.28, 0.28, 0.04), (x, y, 0.30), m, 0.012)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ong((x + sx * 0.10, y + sy * 0.10, 0.29), (x + sx * 0.15, y + sy * 0.15, 0), 0.015, m, canh=5)
for i in range(3):
    hop((0.45, 0.35, 0.22), (1.55, 0.1, 0.11 + i * 0.23), [GO, NHUA_X, GO][i], 0.02, rz=rng.uniform(-0.2, 0.2))
gop("sap")


def tan(tam, r, n, mat_):
    for _ in range(n):
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.6))).normalized() * rng.uniform(0.2, 1.0) * r
        cau(Vector(tam) + d, r * rng.uniform(0.22, 0.38), mat_, 1, 1, 0.7, phan=1)


# cây vỉa hè
ong((0, 0, 0), (0.1, 0.05, 2.8), 0.16, THAN, r2=0.11, canh=8)
for a, b in (((0.1, 0.05, 2.5), (-0.9, 0.3, 4.0)), ((0.1, 0.05, 2.7), (1.0, -0.4, 4.2)), ((0.1, 0.05, 2.8), (0.2, 0.5, 4.7))):
    ong(a, b, 0.09, THAN, r2=0.03, canh=6)
    tan(b, 1.15, 38, LA)
gop("cay")
# cây đa
for i in range(11):
    a = i * 0.57
    ong((math.cos(a) * rng.uniform(0.25, 0.7), math.sin(a) * rng.uniform(0.25, 0.7), 0), (math.cos(a) * 0.25, math.sin(a) * 0.25, 3.4), rng.uniform(0.09, 0.22), THAN, r2=0.08, canh=7)
for i in range(6):
    a = i * 1.05
    b = (math.cos(a) * 2.6, math.sin(a) * 2.6, rng.uniform(4.4, 5.6))
    ong((0, 0, 3.0), b, 0.18, THAN, r2=0.05, canh=7)
    tan(b, 1.7, 34, vl("la_da", (0.035, 0.09, 0.045), 0.9))
    for j in range(5):
        x, y = b[0] * rng.uniform(0.3, 0.95), b[1] * rng.uniform(0.3, 0.95)
        ong((x, y, b[2] - 0.5), (x + rng.uniform(-0.1, 0.1), y, rng.uniform(0.3, 2.4)), 0.014, THAN, canh=4)
hop((0.5, 0.3, 0.06), (0, -1.0, 0.5), GO, 0.01)
for x in (-0.12, 0, 0.12):
    ong((x, -1.0, 0.5), (x, -1.0, 0.85), 0.006, BAT, canh=4)
    cau((x, -1.0, 0.86), 0.012, LUA, phan=1)
gop("cay_da")
# mộ
for kieu in (0, 1):
    hop((1.1, 1.9, 0.18), (0, 0, 0.09), DA_T, 0.02)
    hop((0.9, 1.6, 0.22), (0, 0, 0.29), DA, 0.03)
    if kieu == 0:
        hop((0.8, 0.14, 0.9), (0, 0.75, 0.85), DA, 0.03)
        ong((-0.4, 0.75, 1.3), (0.4, 0.75, 1.3), 0.11, DA)
    else:
        hop((1.0, 0.2, 0.7), (0, 0.75, 0.75), DA, 0.02)
        hop((1.2, 0.36, 0.1), (0, 0.75, 1.15), DA_T, 0.02)
        for x in (-0.55, 0.55):
            ong((x, 0.75, 0.4), (x, 0.75, 1.5), 0.06, DA)
            cau((x, 0.75, 1.55), 0.09, DA, phan=2)
    hop((0.32, 0.02, 0.42), (0, 0.66, 0.9), DA_T, 0.01)
    ong((0, -0.55, 0.4), (0, -0.55, 0.52), 0.09, GO, r2=0.11)
    for i in range(5):
        x, y = rng.uniform(-0.05, 0.05), -0.55 + rng.uniform(-0.05, 0.05)
        ong((x, y, 0.5), (x, y, 0.75), 0.004, BAT, canh=4)
        cau((x, y, 0.755), 0.008, LUA, phan=1)
    gop("mo_%d" % kieu)
# nhịp cầu 12 m (dọc Y), hai bên ±4.6
for x in (-4.6, 4.6):
    for z in (0.25, 1.0):
        hop((0.1, 12, 0.08), (x, 0, z), GI)
    for i in range(13):
        hop((0.07, 0.07, 1.0), (x, -6 + i, 0.5), GI)
    xx = x * 1.07
    hop((0.3, 12, 0.3), (xx, 0, 0.15), GI, 0.03)
    hop((0.26, 12, 0.26), (xx, 0, 5.2), GI, 0.03)
    for y in (-6, -2, 2):
        ong((xx, y, 0), (xx, y, 5.2), 0.11, GI, canh=6)
        ong((xx, y, 0.2), (xx, y + 4, 5.1), 0.08, GI, canh=6)
        ong((xx, y + 4, 0.2), (xx, y, 5.1), 0.08, GI, canh=6)
for y in (-6, 0):
    hop((9.9, 0.18, 0.22), (0, y, 5.25), GI)
gop("cau")
# cao ốc có ô cửa sáng lác đác
for k in (0, 1):
    w, d, h = (9, 8, 24) if k == 0 else (12, 8, 17)
    hop((w, d, h), (0, 0, h / 2), TUONG_T, 0.08)
    for z in range(2, h - 1, 3):
        for i in range(int(w / 1.5)):
            x = -w / 2 + 0.9 + i * 1.5
            for y in (-d / 2 - 0.01, d / 2 + 0.01):
                hop((0.8, 0.02, 1.1), (x, y, z), NGOI if rng.random() < 0.13 else NHUA)
        for i in range(int(d / 1.6)):
            y = -d / 2 + 0.9 + i * 1.6
            for x in (-w / 2 - 0.01, w / 2 + 0.01):
                hop((0.02, 0.8, 1.1), (x, y, z), NGOI if rng.random() < 0.13 else NHUA)
    ong((1, 1, h), (1, 1, h + 3), 0.08, SAT)
    cau((1, 1, h + 3), 0.12, LUA, phan=1)
    gop("cao_oc_%d" % k)
# biển neon dọc
for k, (s, mau) in enumerate((("KARAOKE", (1.0, 0.15, 0.55)), ("NHÀ NGHỈ", (0.1, 0.85, 1.0)), ("CẦM ĐỒ", (1.0, 0.75, 0.1)), ("HỦ TIẾU", (0.25, 1.0, 0.35)))):
    m = vl("neon%d" % k, mau, 0.4, phat=3.5)
    h = len(s) * 0.4 + 0.3
    hop((0.62, 0.1, h), (0, 0, 2.8 + h / 2), NHUA, 0.03)
    for i, c in enumerate(s):
        if c != " ":
            chu(c, (0, -0.07, 2.8 + h - 0.35 - i * 0.4), 0.36, m)
    for x in (-0.33, 0.33):
        hop((0.025, 0.03, h), (x, -0.05, 2.8 + h / 2), m)
    ong((0, 0.05, 3.4), (0, 0.6, 3.4), 0.025, SAT)
    gop("neon_%d" % k)
# đèn giao thông chớp vàng
ong((0, 0, 0), (0, 0, 3.6), 0.07, SAT)
hop((0.34, 0.26, 0.9), (0, 0, 3.6), NHUA, 0.04)
for i, m in enumerate((vl("den_r", (0.25, 0.03, 0.02), 0.4), vl("den_g", (1.0, 0.7, 0.05), 0.4, phat=5.0), vl("den_x", (0.02, 0.18, 0.06), 0.4))):
    cau((0, -0.14, 3.87 - i * 0.27), 0.095, m, 1, 0.35, 1, phan=2)
gop("den_gt")
# đống vàng mã đang cháy
for i in range(60):
    hop((0.09, 0.14, 0.004), (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 0.01 + rng.random() * 0.05), vl("vang_ma", (0.62, 0.46, 0.14), 0.6), rz=rng.uniform(0, 3), rx=rng.uniform(-0.3, 0.3))
for i in range(16):
    x, y = rng.gauss(0, 0.13), rng.gauss(0, 0.13)
    h = rng.uniform(0.12, 0.45)
    ong((x, y, 0.03), (x + rng.uniform(-0.06, 0.06), y, h), 0.05, LUA, r2=0.0, canh=5)
for x in (-0.65, 0.65):
    ong((x, 0, 0), (x, 0, 0.14), 0.07, GO, r2=0.09)
    for j in range(3):
        ong((x + j * 0.02 - 0.02, 0, 0.1), (x + j * 0.02 - 0.02, 0, 0.42), 0.004, BAT, canh=4)
gop("vang_ma")
# bồn hoa dải phân cách
hop((1.0, 3.0, 0.3), (0, 0, 0.15), DA, 0.05)
for i in range(150):
    cau((rng.uniform(-0.4, 0.4), rng.uniform(-1.35, 1.35), rng.uniform(0.3, 0.48)), 0.07, HOA if i % 3 else HOA_V, phan=1)
for i in range(60):
    cau((rng.uniform(-0.42, 0.42), rng.uniform(-1.4, 1.4), 0.3), 0.1, LA, 1, 1, 0.5, phan=1)
gop("bon_hoa")
# dây bóng đèn ngang đường (rộng 10)
for i in range(20):
    x = -5 + i * 0.5
    z = 3.9 - 0.55 * (1 - (x / 5) ** 2)
    z2 = 3.9 - 0.55 * (1 - ((x + 0.5) / 5) ** 2)
    ong((x, 0, z), (x + 0.5, 0, z2), 0.008, NHUA, canh=4)
    if i % 3 == 1:
        cau((x, 0, z - 0.1), 0.055, BONG, phan=2)
gop("day_den")

bpy.ops.export_scene.gltf(filepath=os.path.join(GOC, "mo_hinh", "tp.glb"), export_format="GLB", export_image_format="AUTO")
for i, o in enumerate(bpy.context.scene.objects):
    o.location = (i % 6 * 14.0, i // 6 * 20.0, 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(GOC, "blender", "thanh_pho.blend"))
print("KQ", [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in bpy.context.scene.objects])
