# Bộ dựng người: exec() trong script đã có sẵn đồ nghề của dung_pho.py (vl, hop, ong, cau, moi, parts, gop).
# Mặt quay về -Y, gốc ở chân.
from mathutils import noise

MAT_TR = vl("ng_long_trang", (0.78, 0.76, 0.72), 0.25)
CON_NGUOI = vl("ng_con_nguoi", (0.04, 0.02, 0.015), 0.15)
MOI_ = vl("ng_moi", (0.48, 0.2, 0.18), 0.45)
NUT_AO = vl("ng_nut", (0.72, 0.7, 0.62), 0.35)
DEP_NG = vl("ng_dep", (0.12, 0.07, 0.05), 0.6)


def loft(ds, mat_, n=18, nep=0.0, pha=0.0, kin=(True, True)):
    """ds = [(tâm, rx, ry)]: mặt ống đi qua các tiết diện elip; nep = biên độ nếp vải."""
    bm = bmesh.new()
    vong = []
    P = [Vector(d[0]) for d in ds]
    for i, (p, rx, ry) in enumerate(ds):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        ngang = Vector((1, 0, 0)) - t * t.x
        ngang = ngang.normalized() if ngang.length > 1e-4 else Vector((0, 0, 1))
        truoc = t.cross(ngang).normalized()
        v = []
        for k in range(n):
            a = k / n * 2 * math.pi
            r = 1.0 + nep * math.sin(5 * a + i * 2.1 + pha) + nep * 0.6 * math.sin(9 * a - i * 3.3)
            v.append(bm.verts.new(P[i] + ngang * math.cos(a) * rx * r + truoc * math.sin(a) * ry * r))
        vong.append(v)
    for i in range(len(vong) - 1):
        for k in range(n):
            bm.faces.new((vong[i][k], vong[i][(k + 1) % n], vong[i + 1][(k + 1) % n], vong[i + 1][k]))
    if kin[0]:
        bm.faces.new(vong[0][::-1])
    if kin[1]:
        bm.faces.new(vong[-1])
    ob = moi("lo", bm, mat_)
    for f in ob.data.polygons:
        f.use_smooth = True
    return ob


def day_(ds, k=3):
    """chia mịn chuỗi tiết diện (Catmull-Rom) cho nếp vải và khớp mềm."""
    ra = []
    for i in range(len(ds) - 1):
        a, b, c, d = ds[max(i - 1, 0)], ds[i], ds[i + 1], ds[min(i + 2, len(ds) - 1)]
        for j in range(k):
            t = j / k
            def cr(p0, p1, p2, p3):
                return 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)
            ra.append((cr(*[Vector(x[0]) for x in (a, b, c, d)]), cr(a[1], b[1], c[1], d[1]), cr(a[2], b[2], c[2], d[2])))
    ra.append((Vector(ds[-1][0]), ds[-1][1], ds[-1][2]))
    return ra


def _g(x, z, cx, cz, sx, sz):
    return math.exp(-(((x - cx) / sx) ** 2 + ((z - cz) / sz) ** 2))


def _mat_truoc(x, z):
    """độ nhô thêm của mặt (về phía -Y) tại (x, z) so với khối trứng."""
    d = 0.022 * _g(x, z, 0, -0.014, 0.013, 0.014) + 0.012 * _g(x, z, 0, 0.006, 0.009, 0.026)      # mũi
    d += 0.006 * _g(x, z, 0.012, -0.018, 0.007, 0.007) + 0.006 * _g(x, z, -0.012, -0.018, 0.007, 0.007)
    for s in (-1, 1):
        d -= 0.014 * _g(x, z, s * 0.034, 0.016, 0.019, 0.014)      # hốc mắt
        d += 0.004 * _g(x, z, s * 0.05, -0.012, 0.022, 0.018)      # gò má
    d += 0.007 * _g(x, z, 0, 0.042, 0.06, 0.011)                   # gờ mày
    d += 0.009 * _g(x, z, 0, -0.092, 0.025, 0.016)                 # cằm
    d -= 0.004 * _g(x, z, 0, -0.047, 0.025, 0.004)                 # khe miệng
    return d


def khuon_mat(o, da, toc=None, kieu="ngan", mat_mau=None, gia=False):
    ox, oy, oz = o
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=44, v_segments=34, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co.x * 0.088, v.co.y * 0.102, v.co.z * 0.118
        if z < -0.03:
            x *= 1.0 - min(0.38, (-0.03 - z) * 4.0)          # hàm thon
        if y < 0:
            y -= _mat_truoc(x, z) * min(1.0, -y / 0.05)
        v.co = (ox + x, oy + y, oz + z)
    ob = moi("dau", bm, da)
    for f in ob.data.polygons:
        f.use_smooth = True

    def mat_y(x, z):
        k = max(0.0, 1 - (x / 0.088) ** 2 - (z / 0.118) ** 2)
        return oy - 0.102 * math.sqrt(k) - _mat_truoc(x, z)

    for s in (-1, 1):
        ex, ez = s * 0.034, 0.016
        ey = mat_y(ex, ez) + 0.006
        cau((ox + ex, ey, oz + ez), 0.0105, mat_mau or MAT_TR, 1.25, 0.8, 0.8, phan=3)
        if not mat_mau:
            cau((ox + ex, ey - 0.0082, oz + ez), 0.0052, CON_NGUOI, 1, 0.5, 1, phan=2)
        loft([((ox + ex - 0.016, ey - 0.008, oz + ez + 0.006), 0.0025, 0.0025),       # mí mắt
              ((ox + ex, ey - 0.0105, oz + ez + 0.0095), 0.003, 0.003),
              ((ox + ex + 0.016, ey - 0.008, oz + ez + 0.006), 0.0025, 0.0025)], da, n=6)
        if toc:
            loft([((ox + s * x, mat_y(s * x, z) - 0.001, oz + z), r, r) for x, z, r in
                  ((0.012, 0.038, 0.002), (0.033, 0.045, 0.0034), (0.054, 0.039, 0.0012))], toc, n=5)
        cau((ox + s * 0.088, oy + 0.008, oz + 0.0), 0.022, da, 0.4, 0.75, 1.25, phan=3)      # tai
        cau((ox + s * 0.094, oy + 0.006, oz + 0.0), 0.01, MOI_, 0.25, 0.6, 1.1, phan=2)
    for z, r in ((-0.04, 0.0036), (-0.055, 0.0042)):
        loft([((ox + x, mat_y(x, z) - 0.0005 + abs(x) * 0.06, oz + z + (0.002 if x == 0 else 0)), rr, rr)
              for x, rr in ((-0.024, 0.001), (-0.01, r), (0, r * 0.85), (0.01, r), (0.024, 0.001))], MOI_, n=8)
    if gia:
        for z in (0.062, 0.074):
            loft([((ox + x, mat_y(x, z) + 0.0008, oz + z), 0.0012, 0.0012) for x in (-0.04, -0.015, 0.015, 0.04)], MOI_, n=4)
    if not toc:
        return
    # tóc: vỏ ôm đầu, chừa mặt
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=30, radius=1.0)
    bo = [v for v in bm.verts if v.co.y < -0.35 and v.co.z < 0.66 - 0.12 * abs(v.co.x) or v.co.z < -0.42]
    bmesh.ops.delete(bm, geom=bo, context="VERTS")
    for v in bm.verts:
        n = v.co.copy()
        g = 1.0 + 0.03 * noise.noise(n * 9.0) + 0.018 * math.sin(math.atan2(n.y, n.x) * 30 + n.z * 6)
        v.co = (ox + n.x * 0.097 * g, oy + 0.006 + n.y * 0.11 * g, oz + 0.004 + n.z * 0.126 * g)
    ob = moi("toc", bm, toc)
    for f in ob.data.polygons:
        f.use_smooth = True
    if kieu == "bui":
        cau((ox, oy + 0.115, oz - 0.02), 0.052, toc, 1, 0.85, 0.9, phan=3)
        ong((ox - 0.07, oy + 0.12, oz + 0.0), (ox + 0.07, oy + 0.13, oz - 0.035), 0.004, GO, canh=5)
    if kieu == "dai":
        for i in range(46):
            a = -0.5 + i / 45 * (math.pi + 1.0)
            x, y = math.cos(a) * 0.092, math.sin(a) * 0.1
            r = rng.uniform(0.008, 0.016)
            loft(day_([((ox + x, oy + y, oz + 0.03), r, r * 0.4),
                       ((ox + x * 1.15, oy + y * 1.1 + 0.015, oz - 0.14), r, r * 0.4),
                       ((ox + x * 1.05 + rng.uniform(-0.03, 0.03), oy + y * 1.0 + 0.03, oz - rng.uniform(0.3, 0.52)), 0.002, 0.001)], 3), toc, n=6)


def ban_tay(co_tay, huong, ben, da, dai=1.0):
    co_tay, h = Vector(co_tay), Vector(huong).normalized()
    ngang = h.cross(Vector((0, -1, 0)))
    ngang = ngang.normalized() if ngang.length > 1e-4 else Vector((1, 0, 0))
    long_ = ngang.cross(h).normalized()
    giua = co_tay + h * 0.04
    loft([(co_tay, 0.026, 0.018), (giua, 0.036, 0.017), (co_tay + h * 0.08, 0.034, 0.013)], da, n=10)
    for i in range(4):
        goc = co_tay + h * 0.078 + ngang * (i - 1.5) * 0.0175
        d = (0.048, 0.056, 0.054, 0.042)[i if ben > 0 else 3 - i] * dai
        g1 = goc + h * d * 0.55 - long_ * 0.006
        g2 = g1 + h * d * 0.45 - long_ * 0.016
        loft([(goc, 0.0095, 0.0095), (g1, 0.0085, 0.0085), (g2, 0.005, 0.005)], da, n=7)
    goc = co_tay + h * 0.025 - ngang * ben * 0.028
    g1 = goc + h * 0.028 - ngang * ben * 0.022 - long_ * 0.008
    loft([(goc, 0.015, 0.013), (g1, 0.011, 0.01), (g1 + h * 0.028, 0.006, 0.006)], da, n=7)


def chan_dep(mat_dat, da):
    x, y, z = mat_dat
    loft([((x, y + 0.05, z + 0.075), 0.034, 0.04), ((x, y + 0.01, z + 0.05), 0.04, 0.038),
          ((x, y - 0.06, z + 0.035), 0.047, 0.024), ((x, y - 0.115, z + 0.028), 0.042, 0.015)], da, n=12)
    hop((0.115, 0.255, 0.028), (x, y - 0.032, z + 0.014), DEP_NG, 0.012)
    for s in (-1, 1):
        ong((x + s * 0.052, y - 0.03, z + 0.03), (x, y - 0.095, z + 0.052), 0.008, DEP_NG, canh=6)


def than_nguoi(ao, da, quan, nghieng=0.0, cao=1.0, ngoi=False, tay=None, ngan=False, dai_ao=False):
    """dựng thân, tay, chân; trả về tâm cổ trên vai. tay = [(khuỷu, cổ tay)] trái, phải (bỏ trống thì buông)."""
    hz = 0.47 if ngoi else 0.9 * cao
    nx = nghieng
    c = cao if cao < 1 else 1.0
    for s in (-1, 1):
        if ngoi:
            hang, goi, cc = (s * 0.085, 0.02, hz), (s * 0.135, -0.36, hz + 0.03), (s * 0.135, -0.36, 0.09)
        else:
            hang, goi, cc = (s * 0.085, 0, hz), (s * 0.1, -0.012, hz * 0.52), (s * 0.11, 0.0, 0.09)
        giua = tuple((Vector(goi) + Vector(cc)) / 2)
        loft(day_([(hang, 0.09 * c, 0.095 * c), (tuple((Vector(hang) + Vector(goi)) / 2), 0.075 * c, 0.08 * c),
                   (goi, 0.06 * c, 0.062 * c), (giua, 0.06 * c, 0.065 * c), (cc, 0.052 * c, 0.052 * c)], 4), quan, n=18, nep=0.05, pha=s)
        chan_dep((cc[0], cc[1], 0.0), da)
    lung = 0.52 * cao
    vai_z = hz + lung
    P = lambda t, dy=0.0: (nx * t, dy, hz + lung * t)
    gau = -0.3 if dai_ao else -0.09
    than = [((0, 0, hz + lung * gau), 0.194, 0.142), (P(0.02), 0.172, 0.122), (P(0.28), 0.126, 0.094), (P(0.55, -0.008), 0.152, 0.116),
            (P(0.78, -0.006), 0.172, 0.11), (P(0.93), 0.17, 0.09), (P(1.02), 0.09, 0.072), (P(1.06), 0.056, 0.055)]
    loft(day_([(p, rx * c, ry * c) for p, rx, ry in than], 5), ao, n=30, nep=0.035, kin=(True, True))
    loft([(P(1.035), 0.062, 0.062), (P(1.085), 0.052, 0.052)], ao, n=18, kin=(False, False))       # cổ áo
    for i in range(4):
        t = 0.2 + i * 0.2
        ry = (0.1, 0.108, 0.122, 0.112)[i] * c
        cau((nx * t, -ry - 0.002, hz + lung * t), 0.009, NUT_AO, 1, 0.5, 1, phan=2)
    hop((0.075 * c, 0.008, 0.07 * c), (nx * 0.62 - 0.07 * c, -0.118 * c, hz + lung * 0.6), ao, 0.004)       # túi áo
    loft([(P(1.0), 0.042 * c, 0.042 * c), ((nx * 1.1, -0.01, vai_z + 0.12 * cao), 0.039 * c, 0.04 * c)], da, n=14)
    for i, s in enumerate((-1, 1)):
        vai = Vector((nx * 0.95 + s * 0.146 * c, -0.004, vai_z - 0.066))
        if tay and tay[i]:
            khuyu, co = Vector(tay[i][0]), Vector(tay[i][1])
        elif ngoi:
            khuyu = Vector((nx + s * 0.22, -0.06, hz + 0.2))
            co = Vector((nx + s * 0.17, -0.27, hz + 0.13))
        else:
            khuyu = Vector((vai.x + s * 0.06, 0.01, vai.z - 0.27 * cao))
            co = Vector((vai.x + s * 0.082, -0.035, vai.z - 0.52 * cao))
        ra = (khuyu - vai).normalized()
        cuoi = vai.lerp(khuyu, 0.75) if ngan else khuyu.lerp(co, 0.82)
        cau(tuple(vai), 0.062 * c, ao, 1.0, 1.0, 0.92, phan=3)      # bọc khớp vai
        duong = [(vai, 0.06 * c, 0.062 * c), (vai.lerp(khuyu, 0.5), 0.049 * c, 0.05 * c)]
        duong += [(cuoi, 0.044 * c, 0.044 * c)] if ngan else [(khuyu, 0.043 * c, 0.043 * c), (cuoi, 0.036 * c, 0.036 * c)]
        loft(day_(duong, 4), ao, n=16, nep=0.06, pha=s * 2)
        dau_tay = cuoi if ngan else khuyu.lerp(co, 0.75)
        qua = [(dau_tay, 0.032 * c, 0.03 * c)] + ([(khuyu, 0.031 * c, 0.031 * c)] if ngan else []) + [(co, 0.025 * c, 0.019 * c)]
        loft(day_(qua, 3), da, n=12)
        ban_tay(co, co - khuyu, s, da, c)
    return (nx * 1.15, -0.018, vai_z + 0.2 * cao)


def to_bui(manh=1.0):
    """tô màu đỉnh cho mọi món: mặt úp tối hơn, chân lấm bụi, loang nhẹ — đỡ phẳng như nhựa."""
    for ob in bpy.context.scene.objects:
        me = ob.data
        a = me.color_attributes.get("bui") or me.color_attributes.new("bui", "FLOAT_COLOR", "POINT")
        nor = [v.normal.copy() for v in me.vertices]
        for i, v in enumerate(me.vertices):
            p = v.co
            k = 0.86 + 0.14 * nor[i].z + 0.22 * noise.noise(p * 7.0) * 0.5 + 0.1 * noise.noise(p * 40.0) * 0.5
            k -= 0.28 * max(0.0, 1.0 - p.z / 0.45)
            k = max(0.45, min(1.05, 1.0 - (1.0 - k) * manh))
            a.data[i].color = (k, k * 0.985, k * 0.955, 1.0)
        me.color_attributes.active_color = a
